"""A single number to rank a college bat by, and its translation equation.

The four trait equations answer four separate questions. A watchlist needs one
ordering, so this adds a fifth quantity: an offensive index, OPS+ in shape,
scaled so 100 is the league average hitter that season.

    index = 100 * (OBP / lgOBP + SLG / lgSLG - 1)

It is computed the same way on both sides. In college it uses that season's
Division I averages, in professional baseball that level and season's averages,
which is what the pro season file already carries. Then it gets the same
treatment as every other trait: fit on seven draft classes, project the eighth,
report error inflation and skill against a league-average baseline.

Ranking on a projected index is a choice worth stating. It weights on-base and
slugging the way OPS does, which overweights on-base relative to its run value
and ignores baserunning and defense entirely. It is a bat ordering, not a player
ordering.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm
import scipy.stats as ss

# --- college league baselines, per season -----------------------------------
P = pd.read_parquet('/root/cht2/work/college_panel_raw.parquet')
q = P[P.pa >= 50].dropna(subset=['obp', 'slg'])
lg = (q.groupby('year')
        .apply(lambda d: pd.Series({
            'lg_obp': np.average(d.obp, weights=d.pa),
            'lg_slg': np.average(d.slg, weights=d.pa),
            'n': len(d)}), include_groups=False)
        .reset_index())
print('=== COLLEGE LEAGUE BASELINES ===')
print(lg.round(4).to_string(index=False))
lg.to_parquet('/root/cht2/work/college_league.parquet', index=False)

def oindex(obp, slg, year, tab):
    m = tab.set_index('year')
    lo = m.lg_obp.reindex(year).values
    ls = m.lg_slg.reindex(year).values
    return 100 * (obp / lo + slg / ls - 1)

# --- attach to the drafted sample -------------------------------------------
A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
A['col_off'] = oindex(A.col_obp.values, A.col_slg.values, A.draft_year.values, lg)
print(f"\ndrafted sample college index: median {np.nanmedian(A.col_off):.0f}, "
      f"p10 {np.nanpercentile(A.col_off.dropna(),10):.0f}, "
      f"p90 {np.nanpercentile(A.col_off.dropna(),90):.0f}")

# --- the pro side, career line at each level --------------------------------
pro = pd.read_parquet('/root/cht2/work/pro_seasons.parquet')
pro = pro[pro.season <= 2025].merge(A[['mlbam', 'draft_year']], on='mlbam', how='inner')
pro = pro[pro.season >= pro.draft_year]
LEVELS = ['A', 'A+', 'AA', 'AAA', 'MLB']
pro = pro[pro.level.isin(LEVELS)].copy()

# league rates come with the pro file, weight them by the player's own PA
pro['w_obp'] = pro.lg_obp * pro.pa
pro['w_slg'] = pro.lg_slg * pro.pa
g = (pro.groupby(['mlbam', 'level'], as_index=False)
        .agg(pa=('pa', 'sum'), ab=('ab', 'sum'), h=('h', 'sum'), b2=('b2', 'sum'),
             b3=('b3', 'sum'), hr=('hr', 'sum'), bb=('bb', 'sum'),
             hbp=('hbp', 'sum'), sf=('sf', 'sum'),
             w_obp=('w_obp', 'sum'), w_slg=('w_slg', 'sum')))
g = g[(g.pa >= 150) & (g.ab > 0)].copy()
g['obp'] = (g.h + g.bb + g.hbp) / (g.ab + g.bb + g.hbp + g.sf)
g['tb'] = g.h + g.b2 + 2 * g.b3 + 3 * g.hr
g['slg'] = g.tb / g.ab
g['lg_obp'] = g.w_obp / g.pa
g['lg_slg'] = g.w_slg / g.pa
g['off'] = 100 * (g.obp / g.lg_obp + g.slg / g.lg_slg - 1)

CLASSES = sorted(A.draft_year.unique())
print('\n=== TRANSLATING THE INDEX ===')
print(f"{'level':<6}{'n':>6}{'slope':>9}{'intercept':>11}{'resid SD':>10}"
      f"{'corr':>8}{'infl':>7}{'skill':>8}{'calib':>8}")
rows, resid = [], []
for lv in LEVELS:
    d = (g[g.level == lv][['mlbam', 'off', 'pa']]
         .merge(A[['mlbam', 'name', 'col_team', 'draft_year', 'pick', 'log_pick',
                   'col_off', 'sos_pct']], on='mlbam').dropna())
    if len(d) < 80:
        continue
    cols = ['col_off', 'sos_pct']
    m = sm.OLS(d.off.astype(float), sm.add_constant(d[cols].astype(float))).fit()
    oof = np.full(len(d), np.nan); nai = np.full(len(d), np.nan)
    for y in CLASSES:
        tr = (d.draft_year != y).values; te = ~tr
        if te.sum() < 5 or tr.sum() < 60:
            continue
        f = sm.OLS(d.loc[tr, 'off'].astype(float),
                   sm.add_constant(d.loc[tr, cols].astype(float))).fit()
        oof[te] = f.predict(sm.add_constant(d.loc[te, cols].astype(float),
                                            has_constant='add'))
        nai[te] = d.loc[tr, 'off'].astype(float).mean()
    ok = ~np.isnan(oof)
    act = d.loc[ok, 'off'].astype(float).values
    e_m = float(np.sqrt(np.mean((act - oof[ok]) ** 2)))
    e_n = float(np.sqrt(np.mean((act - nai[ok]) ** 2)))
    e_i = float(np.sqrt(np.mean(m.resid ** 2)))
    cal = sm.OLS(act, sm.add_constant(oof[ok])).fit()
    rows.append({'trait': 'Index', 'level': lv, 'n': int(ok.sum()),
                 'intercept': round(float(m.params['const']), 4),
                 'college_coef': round(float(m.params['col_off']), 5),
                 'sos_coef': round(float(m.params['sos_pct']), 4),
                 'rmse': round(e_i, 2), 'rmse_oos': round(e_m, 2),
                 'rmse_naive': round(e_n, 2),
                 'corr_oos': round(float(ss.pearsonr(oof[ok], act)[0]), 3),
                 'inflation': round(e_m / e_i, 3),
                 'skill_pct': round(100 * (1 - e_m / e_n), 2),
                 'calibration': round(float(cal.params[1]), 3),
                 'schedule_adjusted': True,
                 'level_mean': round(float(d.off.mean()), 1),
                 'level_sd': round(float(d.off.std()), 1)})
    r = rows[-1]
    print(f"{lv:<6}{r['n']:>6}{r['college_coef']:>9.3f}{r['intercept']:>11.1f}"
          f"{r['rmse']:>10.1f}{r['corr_oos']:>8.3f}{r['inflation']:>7.3f}"
          f"{r['skill_pct']:>8.1f}{r['calibration']:>8.3f}")
    b = d.loc[ok].copy(); b['proj'] = oof[ok]; b['actual'] = act
    b['level'] = lv
    resid.append(b[['mlbam', 'name', 'col_team', 'draft_year', 'pick',
                    'col_off', 'level', 'proj', 'actual']])

E = pd.DataFrame(rows)
E.to_csv('/root/cht2/rport/data/index_equations.csv', index=False)
R = pd.concat(resid, ignore_index=True)
R.to_parquet('/root/cht2/work/index_resid.parquet', index=False)

# the AA distribution, used to state a projection as a percentile
aa = g[g.level == 'AA'].off.dropna()
dist = {'level': 'AA', 'n': int(len(aa)),
        'p10': round(float(aa.quantile(.10)), 1),
        'p25': round(float(aa.quantile(.25)), 1),
        'p50': round(float(aa.median()), 1),
        'p75': round(float(aa.quantile(.75)), 1),
        'p90': round(float(aa.quantile(.90)), 1)}
print('\nDouble-A index distribution among these hitters:', dist)
json.dump({'equations': rows, 'aa_dist': dist,
           'league': lg.round(5).to_dict('records')},
          open('/root/cht2/out/offindex.json', 'w'), indent=1)
aa.to_frame('off').to_csv('/root/cht2/rport/data/aa_index_dist.csv', index=False)
print('written: out/offindex.json, data/index_equations.csv')
