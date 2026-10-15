"""How much of the available signal is the translator actually capturing?

Two separate limits sit on top of a projection like this and they get confused
constantly.

The first is how much of the pro number is skill rather than sampling. A hitter's
isolated power over 150 plate appearances is mostly a small sample. No projection
can correlate with the noise part, so there is a hard ceiling on any correlation
against that target, and it is well below 1.

The second is how much of the skill part the college line can see.

This script separates them. For each level it estimates the sampling variance of
the pro rate analytically from the player's own denominators, backs out the share
of observed variance that is real, and reports the highest correlation any
projection could achieve against that target. Then it refits the translator
against a larger, less noisy version of the same target and reports how close it
gets.

If the tool is already near the ceiling, more modelling is wasted effort and the
honest answer is that the college line has been fully read. If it is not, there
is room.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm
import scipy.stats as ss

A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
pro = pd.read_parquet('/root/cht2/work/pro_seasons.parquet')
pro = pro[pro.season <= 2025].copy()
pro = pro.merge(A[['mlbam', 'draft_year']], on='mlbam', how='inner')
pro = pro[pro.season >= pro.draft_year]

LEVELS = ['A', 'A+', 'AA', 'AAA', 'MLB']
CLASSES = sorted(A.draft_year.unique())
CNT = ['pa', 'ab', 'h', 'b2', 'b3', 'hr', 'bb', 'so', 'hbp', 'sf']

# --- career line at each level, not just the first look ----------------------
car = (pro[pro.level.isin(LEVELS)]
       .groupby(['mlbam', 'level'], as_index=False)[CNT].sum())
car['xb'] = car.b2 + 2 * car.b3 + 3 * car.hr          # extra bases
car['iso'] = car.xb / car.ab.replace(0, np.nan)
car['obp'] = (car.h + car.bb + car.hbp) / (car.ab + car.bb + car.hbp + car.sf).replace(0, np.nan)
car['bb_pct'] = 100 * car.bb / car.pa.replace(0, np.nan)
car['k_pct'] = 100 * car.so / car.pa.replace(0, np.nan)

# --- analytic sampling variance of each rate --------------------------------
# rates over n trials: var = p(1-p)/n. isolated power is a weighted count over
# at bats, so its per trial variance comes off the extra base distribution.
def samp_var(g, trait):
    if trait == 'BB%':
        p = g.bb / g.pa; return 1e4 * p * (1 - p) / g.pa
    if trait == 'K%':
        p = g.so / g.pa; return 1e4 * p * (1 - p) / g.pa
    if trait == 'OBP':
        n = g.ab + g.bb + g.hbp + g.sf
        p = (g.h + g.bb + g.hbp) / n; return p * (1 - p) / n
    if trait == 'ISO':
        # E[x] and E[x^2] for extra bases per at bat, x in {0,1,2,3}
        n = g.ab
        e1 = (g.b2 + 2 * g.b3 + 3 * g.hr) / n
        e2 = (g.b2 + 4 * g.b3 + 9 * g.hr) / n
        return (e2 - e1 ** 2) / n
    raise ValueError(trait)

TRAITS = {'ISO': 'iso', 'BB%': 'bb_pct', 'K%': 'k_pct', 'OBP': 'obp'}
OWN = {'ISO': 'col_iso', 'BB%': 'col_bb_pct', 'K%': 'col_k_pct', 'OBP': 'col_obp'}
USE_SOS = {'ISO': False, 'BB%': False, 'K%': True, 'OBP': True}

# minimum sample at the level. 150 is what the study used on a single season.
# 300 across a career at the level is a materially cleaner target.
MINPA = {'first150': 150, 'career300': 300}

print('=== HOW NOISY IS THE TARGET, AND WHAT DOES THAT CAP THE CORRELATION AT? ===')
print('reliability is the share of observed spread that is skill rather than sampling.')
print('ceiling is the highest correlation any projection could reach against it.\n')
print(f"{'trait':<6}{'level':<6}{'n':>6}{'median PA':>11}{'reliability':>13}{'ceiling':>10}")

rel_rows = []
for trait, col in TRAITS.items():
    for lv in LEVELS:
        g = car[(car.level == lv) & (car.pa >= 300)].dropna(subset=[col])
        g = g[g.ab > 0]
        if len(g) < 80:
            continue
        obs = float(np.var(g[col], ddof=1))
        sv = float(np.mean(samp_var(g, trait)))
        rel = max(0.0, min(1.0, 1 - sv / obs))
        rel_rows.append({'trait': trait, 'level': lv, 'n': int(len(g)),
                         'median_pa': int(g.pa.median()),
                         'reliability': round(rel, 3),
                         'ceiling': round(float(np.sqrt(rel)), 3)})
        print(f"{trait:<6}{lv:<6}{len(g):>6}{int(g.pa.median()):>11}"
              f"{rel:>13.3f}{np.sqrt(rel):>10.3f}")

# --- refit the translator against the career target and compare --------------
def loco(trait, lv, target, minpa, source):
    col = TRAITS[trait]
    cols = [OWN[trait]] + (['sos_pct'] if USE_SOS[trait] else [])
    g = (source[(source.level == lv) & (source.pa >= minpa)][['mlbam', col, 'pa']]
         .merge(A[['mlbam', 'draft_year'] + cols], on='mlbam')
         .dropna(subset=[col] + cols))
    if len(g) < 100:
        return None
    oof = np.full(len(g), np.nan); nai = np.full(len(g), np.nan)
    for y in CLASSES:
        tr = (g.draft_year != y).values; te = ~tr
        if te.sum() < 5 or tr.sum() < 60:
            continue
        m = sm.OLS(g.loc[tr, col].astype(float),
                   sm.add_constant(g.loc[tr, cols].astype(float))).fit()
        X = sm.add_constant(g.loc[te, cols].astype(float), has_constant='add')
        oof[te] = m.predict(X); nai[te] = g.loc[tr, col].astype(float).mean()
    ok = ~np.isnan(oof)
    if ok.sum() < 80:
        return None
    act = g.loc[ok, col].astype(float).values
    e_m = float(np.sqrt(np.mean((act - oof[ok]) ** 2)))
    e_n = float(np.sqrt(np.mean((act - nai[ok]) ** 2)))
    return {'n': int(ok.sum()), 'corr': float(ss.pearsonr(oof[ok], act)[0]),
            'skill': 100 * (1 - e_m / e_n), 'median_pa': int(g.loc[ok, 'pa'].median())}

# first substantial look, the definition the study currently uses
first = (pro[pro.pa >= 150].sort_values(['mlbam', 'level', 'season'])
            .groupby(['mlbam', 'level'], as_index=False).first())
first['xb'] = first.b2 + 2 * first.b3 + 3 * first.hr
first['iso'] = first.xb / first.ab.replace(0, np.nan)
first['obp'] = (first.h + first.bb + first.hbp) / (
    first.ab + first.bb + first.hbp + first.sf).replace(0, np.nan)
first['bb_pct'] = 100 * first.bb / first.pa.replace(0, np.nan)
first['k_pct'] = 100 * first.so / first.pa.replace(0, np.nan)

print('\n=== DOES A CLEANER TARGET CHANGE THE ANSWER? ===')
print('left: first season at the level with 150+ PA. right: everything he did at')
print('the level, 300+ PA. same equations, same held out classes.\n')
print(f"{'trait':<6}{'level':<6}{'first look':>22}{'career line':>22}")
print(f"{'':<12}{'n':>6}{'corr':>8}{'skill':>8}{'n':>8}{'corr':>8}{'skill':>8}")
cmp_rows = []
for trait in TRAITS:
    for lv in ['A', 'AA', 'MLB']:
        a = loco(trait, lv, TRAITS[trait], 150, first)
        b = loco(trait, lv, TRAITS[trait], 300, car.assign(level=car.level))
        if a is None or b is None:
            continue
        cmp_rows.append({'trait': trait, 'level': lv,
                         'n_first': a['n'], 'corr_first': round(a['corr'], 3),
                         'skill_first': round(a['skill'], 2),
                         'n_career': b['n'], 'corr_career': round(b['corr'], 3),
                         'skill_career': round(b['skill'], 2),
                         'median_pa_career': b['median_pa']})
        print(f"{trait:<6}{lv:<6}{a['n']:>6}{a['corr']:>8.3f}{a['skill']:>8.1f}"
              f"{b['n']:>8}{b['corr']:>8.3f}{b['skill']:>8.1f}")

# --- share of the achievable signal captured --------------------------------
R = {(r['trait'], r['level']): r for r in rel_rows}
print('\n=== SHARE OF THE ACHIEVABLE SIGNAL THE COLLEGE LINE CAPTURES ===')
print('achieved correlation against the career target, over the ceiling that')
print('target allows. 100 percent would mean the college line is fully read.\n')
print(f"{'trait':<6}{'level':<6}{'achieved':>11}{'ceiling':>10}{'share':>9}")
share_rows = []
for c in cmp_rows:
    k = (c['trait'], c['level'])
    if k not in R:
        continue
    ceil = R[k]['ceiling']
    if ceil <= 0:
        continue
    sh = 100 * c['corr_career'] / ceil
    share_rows.append({'trait': c['trait'], 'level': c['level'],
                       'achieved': c['corr_career'], 'ceiling': ceil,
                       'share_pct': round(float(sh), 1)})
    print(f"{c['trait']:<6}{c['level']:<6}{c['corr_career']:>11.3f}{ceil:>10.3f}{sh:>8.1f}%")

json.dump({'reliability': rel_rows, 'target_compare': cmp_rows, 'share': share_rows},
          open('/root/cht2/out/ceiling.json', 'w'), indent=1)
print('\nwritten: out/ceiling.json')
