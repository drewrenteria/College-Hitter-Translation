"""How fast should the college line get overwritten once pro numbers arrive?

The persistence result on its own is close to circular. Two residuals built off
the same college input will correlate simply because the same player is in both
and the same input error is in both.

The question that is not circular, and is the one a club actually faces: given a
hitter's college line and his first professional look at A ball, how much does
each one contribute to what he becomes at Double-A?

Fit both on seven draft classes and score the eighth. Compare three models.

  1. college line only, which is the translator as published
  2. the A ball line only
  3. both together

Report standardized weights so the two inputs can be compared directly, and
report out of sample error so the gain is real rather than fitted.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm
import scipy.stats as ss

A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
RS = pd.read_parquet('/root/cht2/work/resid_v3.parquet')
CLASSES = sorted(A.draft_year.unique())

OWN = {'ISO': 'col_iso', 'BB%': 'col_bb_pct', 'K%': 'col_k_pct', 'OBP': 'col_obp'}
USE_SOS = {'ISO': False, 'BB%': False, 'K%': True, 'OBP': True}

def build(trait, lo, hi):
    a = RS[(RS.trait == trait) & (RS.level == lo)][['mlbam', 'actual']].rename(
        columns={'actual': 'low'})
    b = RS[(RS.trait == trait) & (RS.level == hi)][['mlbam', 'actual', 'draft_year']].rename(
        columns={'actual': 'high'})
    cols = [OWN[trait]] + (['sos_pct'] if USE_SOS[trait] else [])
    return (a.merge(b, on='mlbam')
              .merge(A[['mlbam'] + cols], on='mlbam')
              .dropna())

def loco(g, xs, y='high'):
    oof = np.full(len(g), np.nan); nai = np.full(len(g), np.nan)
    for yr in CLASSES:
        tr = (g.draft_year != yr).values; te = ~tr
        if te.sum() < 5 or tr.sum() < 60:
            continue
        m = sm.OLS(g.loc[tr, y].astype(float),
                   sm.add_constant(g.loc[tr, xs].astype(float))).fit()
        oof[te] = m.predict(sm.add_constant(g.loc[te, xs].astype(float),
                                            has_constant='add'))
        nai[te] = g.loc[tr, y].astype(float).mean()
    ok = ~np.isnan(oof)
    if ok.sum() < 60:
        return None
    act = g.loc[ok, y].astype(float).values
    e_m = float(np.sqrt(np.mean((act - oof[ok]) ** 2)))
    e_n = float(np.sqrt(np.mean((act - nai[ok]) ** 2)))
    return {'n': int(ok.sum()), 'rmse': e_m,
            'skill': 100 * (1 - e_m / e_n),
            'corr': float(ss.pearsonr(oof[ok], act)[0])}

def betas(g, xs, y='high'):
    z = g[xs + [y]].astype(float)
    z = (z - z.mean()) / z.std(ddof=0)
    m = sm.OLS(z[y], sm.add_constant(z[xs])).fit()
    return {k: float(v) for k, v in m.params.items() if k != 'const'}

PAIRS = [('A', 'AA'), ('AA', 'MLB')]
print('=== ONCE THE FIRST PRO LOOK EXISTS, WHAT IS THE COLLEGE LINE WORTH? ===')
print('out of sample skill against the higher level, three specifications.\n')
rows = []
for lo, hi in PAIRS:
    print(f'--- projecting {hi} from {lo} ---')
    print(f"{'trait':<6}{'n':>6}{'college':>10}{f'{lo} line':>10}{'both':>10}"
          f"{'college beta':>15}{f'{lo} beta':>12}")
    for trait in OWN:
        g = build(trait, lo, hi)
        if len(g) < 120:
            continue
        cols = [OWN[trait]] + (['sos_pct'] if USE_SOS[trait] else [])
        r_c = loco(g, cols)
        r_l = loco(g, ['low'])
        r_b = loco(g, cols + ['low'])
        if not (r_c and r_l and r_b):
            continue
        bt = betas(g, [OWN[trait], 'low'])
        rows.append({'trait': trait, 'from': lo, 'to': hi, 'n': r_c['n'],
                     'skill_college': round(r_c['skill'], 2),
                     'skill_low': round(r_l['skill'], 2),
                     'skill_both': round(r_b['skill'], 2),
                     'beta_college': round(bt[OWN[trait]], 3),
                     'beta_low': round(bt['low'], 3)})
        print(f"{trait:<6}{r_c['n']:>6}{r_c['skill']:>9.1f}%{r_l['skill']:>9.1f}%"
              f"{r_b['skill']:>9.1f}%{bt[OWN[trait]]:>15.3f}{bt['low']:>12.3f}")
    print()

print('=== READ ===')
for r in rows:
    share = abs(r['beta_college']) / (abs(r['beta_college']) + abs(r['beta_low']))
    print(f"  {r['trait']:<5} {r['from']}->{r['to']:<5} college holds "
          f"{100*share:>4.0f}% of the combined weight; "
          f"adding the {r['from']} line moves skill "
          f"{r['skill_college']:.1f}% -> {r['skill_both']:.1f}%")

json.dump(rows, open('/root/cht2/out/update_test.json', 'w'), indent=1)
pd.DataFrame(rows).to_csv('/root/cht2/rport/data/update_test.csv', index=False)
print('\nwritten: out/update_test.json')
