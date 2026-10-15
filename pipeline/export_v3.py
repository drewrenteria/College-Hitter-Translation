"""Regenerate every report file that depends on the target definition.

The target changed from a hitter's first season at a level to his whole line at
that level. Everything downstream of that has to be rebuilt from the same
residuals so the study cannot end up quoting two different samples in two
different tables.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm

OUT = '/root/cht2/rport/data'
A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
RS = pd.read_parquet('/root/cht2/work/resid_v3.parquet')
EQ = pd.read_csv(f'{OUT}/translation_equations.csv')

# --- projected against actual, for the calibration picture ------------------
for tr, tag in [('ISO', 'iso'), ('K%', 'k')]:
    RS[(RS.trait == tr) & (RS.level == 'AA')][
        ['name', 'col_team', 'draft_year', 'proj', 'actual']].to_csv(
        f'{OUT}/oos_points_{tag}_aa.csv', index=False)

# --- power residual by draft slot -------------------------------------------
G = RS[(RS.trait == 'ISO') & (RS.level.isin(['A', 'A+', 'AA']))].dropna(subset=['pick', 'resid'])
bins = [(1, 20), (21, 50), (51, 100), (101, 200), (201, 400), (401, 800), (801, 99999)]
rows = []
for lo, hi in bins:
    d = G[(G.pick >= lo) & (G.pick <= hi)]
    if len(d) < 20:
        continue
    m = float(d.resid.mean()); se = float(d.resid.std() / np.sqrt(len(d)))
    rows.append({'bucket': f'{lo}-{hi}' if hi < 99999 else f'{lo}+', 'lo': lo, 'hi': hi,
                 'n': int(len(d)), 'mean_resid': round(m, 5),
                 'lo95': round(m - 1.96 * se, 5), 'hi95': round(m + 1.96 * se, 5)})
pd.DataFrame(rows).to_csv(f'{OUT}/power_by_pick.csv', index=False)

# --- the six ways of trying to kill it --------------------------------------
step = np.log(150) - np.log(50)
def fit(df, cols):
    d = df.dropna(subset=cols + ['resid'])
    m = sm.OLS(d.resid.astype(float), sm.add_constant(d[cols].astype(float))).fit()
    return (float(m.params['log_pick'] * step), float(m.pvalues['log_pick']), int(len(d)))

G2 = G.merge(A[['mlbam', 'sos_pct', 'signing_bonus', 'slot']], on='mlbam', how='left')
ctl = []
for cols, lab in [(['log_pick'], 'raw'),
                  (['log_pick', 'draft_age'], '+ draft age'),
                  (['log_pick', 'sos_pct'], '+ schedule faced'),
                  (['log_pick', 'pf'], '+ home park'),
                  (['log_pick', 'col_pa'], '+ college playing time'),
                  (['log_pick', 'age_at_level'], '+ age at the level'),
                  (['log_pick', 'draft_age', 'sos_pct', 'pf', 'col_pa'], '+ all of them')]:
    e, p, n = fit(G2, cols)
    ctl.append({'test': lab, 'effect_50_to_150': round(e, 4), 'p': round(p, 5), 'n': n})
pd.DataFrame(ctl).to_csv(f'{OUT}/scout_controls.csv', index=False)

# --- one class at a time ----------------------------------------------------
cls = []
for y in sorted(G.draft_year.unique()):
    d = G[G.draft_year == y].dropna(subset=['log_pick', 'resid'])
    if len(d) < 40:
        continue
    m = sm.OLS(d.resid.astype(float), sm.add_constant(d[['log_pick']].astype(float))).fit()
    cls.append({'year': int(y), 'n': int(len(d)),
                'effect': round(float(m.params['log_pick'] * step), 4),
                'p': round(float(m.pvalues['log_pick']), 5)})
pd.DataFrame(cls).to_csv(f'{OUT}/scout_class.csv', index=False)

# --- all four traits on one scale -------------------------------------------
P = RS[RS.level.isin(['A', 'A+', 'AA'])].merge(A[['mlbam', 'sos_pct']], on='mlbam', how='left')
CTRL = ['log_pick', 'draft_age', 'sos_pct', 'pf', 'col_pa']
std = []
for tr in ['ISO', 'OBP', 'BB%', 'K%']:
    d = P[P.trait == tr].dropna(subset=['resid'] + CTRL)
    sd = float(d.resid.std())
    m = sm.OLS((d.resid.astype(float) / sd),
               sm.add_constant(d[CTRL].astype(float))).fit()
    std.append({'trait': tr, 'n': int(len(d)), 'sd_of_miss': round(sd, 4),
                'effect_sd': round(float(m.params['log_pick'] * step), 4),
                'p': round(float(m.pvalues['log_pick']), 5)})
pd.DataFrame(std).to_csv(f'{OUT}/scout_std.csv', index=False)

# --- money ------------------------------------------------------------------
M = G2[G2.draft_year >= 2018].copy()
M['over_slot'] = (M.signing_bonus - M.slot) / M.slot.replace(0, np.nan)
M = M.replace([np.inf, -np.inf], np.nan).dropna(subset=['over_slot', 'resid', 'draft_age'])
if len(M) >= 100:
    m = sm.OLS(M.resid.astype(float),
               sm.add_constant(M[['over_slot', 'log_pick', 'draft_age']].astype(float))).fit()
    pd.DataFrame([{'n': int(len(M)),
                   'over_slot_coef': round(float(m.params['over_slot']), 4),
                   'over_slot_p': round(float(m.pvalues['over_slot']), 4),
                   'pick_effect': round(float(m.params['log_pick'] * step), 4),
                   'pick_p': round(float(m.pvalues['log_pick']), 4)}]).to_csv(
        f'{OUT}/scout_money.csv', index=False)

# --- schedule strength, refit on the new target -----------------------------
sch = []
for tr, cc in [('ISO', 'col_iso'), ('BB%', 'col_bb_pct'), ('K%', 'col_k_pct'),
               ('OBP', 'col_obp')]:
    for lv in ['A', 'A+', 'AA', 'AAA']:
        d = RS[(RS.trait == tr) & (RS.level == lv)][['mlbam', 'actual']].merge(
            A[['mlbam', cc, 'sos_pct']], on='mlbam').dropna()
        if len(d) < 100:
            continue
        b = sm.OLS(d.actual.astype(float), sm.add_constant(d[[cc]].astype(float))).fit()
        s = sm.OLS(d.actual.astype(float),
                   sm.add_constant(d[[cc, 'sos_pct']].astype(float))).fit()
        sch.append({'trait': tr, 'level': lv, 'n': int(len(d)),
                    'rmse_base': round(float(np.sqrt(np.mean(b.resid ** 2))), 4),
                    'rmse_sos': round(float(np.sqrt(np.mean(s.resid ** 2))), 4),
                    'sos_coef': round(float(s.params['sos_pct']), 4),
                    'p': round(float(s.pvalues['sos_pct']), 5),
                    'adjr2_gain': round(float(s.rsquared_adj - b.rsquared_adj), 4)})
S = pd.DataFrame(sch)
S.to_csv(f'{OUT}/schedule_effect.csv', index=False)

conv = []
for tr in ['K%', 'OBP']:
    r = EQ[(EQ.trait == tr) & (EQ.level == 'AA')].iloc[0]
    conv.append({'trait': tr, 'level': 'AA',
                 'pro_points': round(abs(r.sos_coef * 0.7), 4),
                 'college_points': round(abs(r.sos_coef * 0.7 / r.college_coef), 4)})
pd.DataFrame(conv).to_csv(f'{OUT}/schedule_conversion.csv', index=False)

# --- the demo and the misses ------------------------------------------------
def wide(level, klass=None):
    d = RS[RS.level == level]
    if klass:
        d = d[d.draft_year == klass]
    w = d.pivot_table(index=['mlbam', 'name', 'col_team', 'draft_year', 'pick'],
                      columns='trait', values=['proj', 'actual']).reset_index()
    w.columns = [c[0] if not c[1] else f"{'p' if c[0]=='proj' else 'a'}_{c[1]}"
                 for c in w.columns]
    return w.dropna(subset=['p_ISO', 'a_ISO', 'p_K%', 'a_K%', 'p_OBP', 'a_OBP'])

d22 = wide('AA', 2022).sort_values('pick').head(14)
d22.to_csv(f'{OUT}/demo_2022_aa.csv', index=False)
dml = wide('MLB').sort_values('pick').head(14)
dml.to_csv(f'{OUT}/demo_mlb.csv', index=False)

mi = RS[(RS.trait == 'ISO') & (RS.level == 'AA')].merge(
    A[['mlbam', 'col_iso']], on='mlbam').copy()
mi['abserr'] = mi.resid.abs()
top = pd.concat([mi.nlargest(7, 'resid'), mi.nsmallest(7, 'resid')])
top['dir'] = np.where(top.resid > 0, 'under', 'over')
top[['name', 'col_team', 'col_iso', 'proj', 'actual', 'dir']].rename(
    columns={'proj': 'p_ISO', 'actual': 'a_ISO'}).to_csv(f'{OUT}/misses.csv', index=False)

# --- reliability ceiling ----------------------------------------------------
C = json.load(open('/root/cht2/out/ceiling.json'))
pd.DataFrame(C['reliability']).to_csv(f'{OUT}/reliability_pro.csv', index=False)
OO = pd.read_csv(f'{OUT}/oos_validation.csv')
sh = OO.merge(pd.DataFrame(C['reliability'])[['trait', 'level', 'reliability', 'ceiling']],
              on=['trait', 'level'], how='inner')
sh['share_pct'] = (100 * sh.corr_oos / sh.ceiling).round(1)
sh[['trait', 'level', 'n', 'corr_oos', 'reliability', 'ceiling', 'share_pct']].to_csv(
    f'{OUT}/signal_share.csv', index=False)

# --- the mlb sample size artifact -------------------------------------------
pd.DataFrame(C['target_compare']).to_csv(f'{OUT}/target_compare.csv', index=False)

print('regenerated:')
for f in ['oos_points_iso_aa.csv', 'power_by_pick.csv', 'scout_controls.csv',
          'scout_class.csv', 'scout_std.csv', 'scout_money.csv', 'schedule_effect.csv',
          'schedule_conversion.csv', 'demo_2022_aa.csv', 'demo_mlb.csv', 'misses.csv',
          'reliability_pro.csv', 'signal_share.csv', 'target_compare.csv']:
    print('  ', f)
