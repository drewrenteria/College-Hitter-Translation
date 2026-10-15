"""Rebuild the translator on a better measured target, and run two new tests.

Change of definition. The previous version projected a hitter's first season at a
level with 150 or more plate appearances. A single season of 150 plate
appearances is a small sample, and a projection cannot correlate with the part of
a small sample that is noise. This version projects everything he did at the
level, with the same 150 plate appearance floor applied to the career total. It
is the same players, slightly more of them, and a target with materially less
sampling error in it.

Then two questions the earlier version did not ask.

  1. Does the scouting information in draft position survive the climb, or is it
     a low minors effect that washes out.
  2. Is beating your own translation a repeatable trait. If a hitter outperforms
     his projected line at A ball, does he do it again at Double-A. If he does,
     early professional performance relative to expectation is worth something on
     its own, and it can be sized.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm
import scipy.stats as ss

A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
pro = pd.read_parquet('/root/cht2/work/pro_seasons.parquet')
pro = pro[pro.season <= 2025].merge(A[['mlbam', 'draft_year']], on='mlbam', how='inner')
pro = pro[pro.season >= pro.draft_year]

LEVELS = ['A', 'A+', 'AA', 'AAA', 'MLB']
CLASSES = sorted(A.draft_year.unique())
CNT = ['pa', 'ab', 'h', 'b2', 'b3', 'hr', 'bb', 'so', 'hbp', 'sf']
MIN_PA = 150

car = (pro[pro.level.isin(LEVELS)].groupby(['mlbam', 'level'], as_index=False)[CNT].sum())
car = car[car.pa >= MIN_PA].copy()
car['iso'] = (car.b2 + 2 * car.b3 + 3 * car.hr) / car.ab.replace(0, np.nan)
car['obp'] = (car.h + car.bb + car.hbp) / (car.ab + car.bb + car.hbp + car.sf).replace(0, np.nan)
car['bb_pct'] = 100 * car.bb / car.pa.replace(0, np.nan)
car['k_pct'] = 100 * car.so / car.pa.replace(0, np.nan)
age = pro.groupby(['mlbam', 'level'], as_index=False).age.min().rename(
    columns={'age': 'age_at_level'})
car = car.merge(age, on=['mlbam', 'level'], how='left')

TRAITS = {'ISO': 'iso', 'BB%': 'bb_pct', 'K%': 'k_pct', 'OBP': 'obp'}
OWN = {'ISO': 'col_iso', 'BB%': 'col_bb_pct', 'K%': 'col_k_pct', 'OBP': 'col_obp'}
USE_SOS = {'ISO': False, 'BB%': False, 'K%': True, 'OBP': True}
DEC = {'ISO': 4, 'BB%': 4, 'K%': 4, 'OBP': 4}

def panel(trait, lv):
    col = TRAITS[trait]
    cols = [OWN[trait]] + (['sos_pct'] if USE_SOS[trait] else [])
    g = (car[car.level == lv][['mlbam', col, 'pa', 'age_at_level']]
         .merge(A[['mlbam', 'name', 'col_team', 'draft_year', 'pick', 'log_pick',
                   'draft_age', 'pf', 'col_pa'] + cols], on='mlbam')
         .dropna(subset=[col] + cols))
    return g, col, cols

# --- fitted equations -------------------------------------------------------
eq_rows, oos_rows, resid = [], [], []
for trait in TRAITS:
    for lv in LEVELS:
        g, col, cols = panel(trait, lv)
        if len(g) < 80:
            continue
        m = sm.OLS(g[col].astype(float), sm.add_constant(g[cols].astype(float))).fit()
        eq_rows.append({'trait': trait, 'level': lv, 'n': int(len(g)),
                        'intercept': round(float(m.params['const']), 5),
                        'rmse': round(float(np.sqrt(np.mean(m.resid ** 2))), 4),
                        'schedule_adjusted': USE_SOS[trait],
                        'college_coef': round(float(m.params[OWN[trait]]), 5),
                        'sos_coef': round(float(m.params['sos_pct']), 5)
                                    if USE_SOS[trait] else np.nan})
        # leave one class out
        oof = np.full(len(g), np.nan); nai = np.full(len(g), np.nan)
        for y in CLASSES:
            tr = (g.draft_year != y).values; te = ~tr
            if te.sum() < 5 or tr.sum() < 60:
                continue
            f = sm.OLS(g.loc[tr, col].astype(float),
                       sm.add_constant(g.loc[tr, cols].astype(float))).fit()
            oof[te] = f.predict(sm.add_constant(g.loc[te, cols].astype(float),
                                                has_constant='add'))
            nai[te] = g.loc[tr, col].astype(float).mean()
        ok = ~np.isnan(oof)
        if ok.sum() < 60:
            continue
        act = g.loc[ok, col].astype(float).values
        e_m = float(np.sqrt(np.mean((act - oof[ok]) ** 2)))
        e_n = float(np.sqrt(np.mean((act - nai[ok]) ** 2)))
        e_i = float(np.sqrt(np.mean(m.resid ** 2)))
        cal = sm.OLS(act, sm.add_constant(oof[ok])).fit()
        oos_rows.append({'trait': trait, 'level': lv, 'n': int(ok.sum()),
                         'corr_oos': round(float(ss.pearsonr(oof[ok], act)[0]), 3),
                         'rmse_in': round(e_i, 4), 'rmse_oos': round(e_m, 4),
                         'inflation': round(e_m / e_i, 3),
                         'bias': round(float(np.mean(oof[ok] - act)), 4),
                         'rmse_naive': round(e_n, 4),
                         'skill_pct': round(100 * (1 - e_m / e_n), 2),
                         'calibration': round(float(cal.params[1]), 3),
                         'median_pa': int(g.loc[ok, 'pa'].median())})
        b = g.loc[ok].copy()
        b['proj'] = oof[ok]; b['actual'] = act
        b['resid'] = b.actual - b.proj
        b['trait'] = trait; b['level'] = lv
        resid.append(b[['mlbam', 'name', 'col_team', 'draft_year', 'pick', 'log_pick',
                        'draft_age', 'age_at_level', 'pf', 'col_pa', 'pa',
                        'trait', 'level', 'proj', 'actual', 'resid']])

EQ = pd.DataFrame(eq_rows).sort_values(['trait', 'level'])
OO = pd.DataFrame(oos_rows)
RS = pd.concat(resid, ignore_index=True)
RS.to_parquet('/root/cht2/work/resid_v3.parquet', index=False)

print('=== TRANSLATOR ON THE CAREER LINE AT EACH LEVEL ===')
print(f"{'trait':<6}{'level':<6}{'n':>6}{'med PA':>8}{'slope':>9}{'corr':>8}"
      f"{'infl':>7}{'skill':>8}{'calib':>8}")
for t in TRAITS:
    for _, r in OO[OO.trait == t].iterrows():
        sl = EQ.college_coef[(EQ.trait == t) & (EQ.level == r.level)].iloc[0]
        print(f"{t:<6}{r.level:<6}{int(r.n):>6}{int(r.median_pa):>8}{sl:>9.3f}"
              f"{r.corr_oos:>8.3f}{r.inflation:>7.3f}{r.skill_pct:>8.1f}{r.calibration:>8.3f}")
    print()

# --- does the draft slot effect survive the climb? --------------------------
print('=== DOES THE DRAFT SLOT EFFECT ON POWER SURVIVE THE CLIMB? ===')
print('effect of moving the 50th pick to the 150th pick, in ISO, controlled.\n')
print(f"{'level':<8}{'n':>7}{'effect':>11}{'p':>10}")
CTRL = ['log_pick', 'draft_age', 'pf', 'col_pa']
step = np.log(150) - np.log(50)
lvl_rows = []
for lv in LEVELS:
    d = RS[(RS.trait == 'ISO') & (RS.level == lv)].dropna(subset=['resid'] + CTRL)
    if len(d) < 100:
        continue
    m = sm.OLS(d.resid.astype(float), sm.add_constant(d[CTRL].astype(float))).fit()
    e = float(m.params['log_pick'] * step)
    lvl_rows.append({'level': lv, 'n': int(len(d)), 'effect': round(e, 4),
                     'p': round(float(m.pvalues['log_pick']), 4)})
    print(f"{lv:<8}{len(d):>7}{e:>+11.4f}{m.pvalues['log_pick']:>10.4f}")

# --- is beating your translation repeatable? --------------------------------
print('\n=== IS BEATING YOUR OWN TRANSLATION A REPEATABLE TRAIT? ===')
print('a hitter who out performs his projected line at one level. does he do it')
print('again at the next one, and does it beat what his college line already said?\n')
print(f"{'trait':<6}{'from':<6}{'to':<6}{'n':>6}{'r':>8}{'carry':>9}{'p':>10}")
pers_rows = []
for trait in TRAITS:
    for a, b in [('A', 'A+'), ('A+', 'AA'), ('AA', 'AAA'), ('AAA', 'MLB'), ('A', 'AA')]:
        x = RS[(RS.trait == trait) & (RS.level == a)][['mlbam', 'resid', 'proj']]
        y = RS[(RS.trait == trait) & (RS.level == b)][['mlbam', 'resid']]
        j = x.merge(y, on='mlbam', suffixes=('_from', '_to')).dropna()
        if len(j) < 60:
            continue
        r = float(ss.pearsonr(j.resid_from, j.resid_to)[0])
        m = sm.OLS(j.resid_to.astype(float),
                   sm.add_constant(j[['resid_from']].astype(float))).fit()
        pers_rows.append({'trait': trait, 'from': a, 'to': b, 'n': int(len(j)),
                          'r': round(r, 3), 'carry': round(float(m.params['resid_from']), 3),
                          'p': round(float(m.pvalues['resid_from']), 5)})
        print(f"{trait:<6}{a:<6}{b:<6}{len(j):>6}{r:>8.3f}{m.params['resid_from']:>9.3f}"
              f"{m.pvalues['resid_from']:>10.5f}")
    print()

json.dump({'equations': EQ.to_dict('records'), 'oos': OO.to_dict('records'),
           'eye_by_level': lvl_rows, 'persistence': pers_rows,
           'min_pa': MIN_PA},
          open('/root/cht2/out/rebuild_v3.json', 'w'), indent=1)
EQ.to_csv('/root/cht2/rport/data/translation_equations.csv', index=False)
OO.to_csv('/root/cht2/rport/data/oos_validation.csv', index=False)
OO[['trait', 'level', 'n', 'rmse_oos', 'rmse_naive', 'skill_pct', 'corr_oos']].rename(
    columns={'rmse_oos': 'rmse_model', 'corr_oos': 'corr'}).to_csv(
    '/root/cht2/rport/data/skill.csv', index=False)
pd.DataFrame(lvl_rows).to_csv('/root/cht2/rport/data/eye_by_level.csv', index=False)
pd.DataFrame(pers_rows).to_csv('/root/cht2/rport/data/persistence.csv', index=False)
print('written: out/rebuild_v3.json and the report csv files')
