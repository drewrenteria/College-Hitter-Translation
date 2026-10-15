"""What is the information the college stat line misses on power?

The study sizes the gap. It says 45 percent of the attainable power signal at
Double-A is information a box score does not carry, and never says what that
information is.

Statcast can answer it. Take the translator's power residual, which is exactly
what the college line failed to predict, and ask whether it lines up with how
hard the hitter actually strikes the ball in the major leagues.

This is a diagnosis, not a projection. Exit velocity here is measured after the
fact, so it cannot be used prospectively and this is not a claim that college
tracking would have caught it. It identifies the shape of the missing signal,
which is what turns a request for tracking data into an argument.
"""
import pandas as pd, numpy as np
import statsmodels.api as sm

OUT = '/root/cht2/rport/data'
S = pd.read_parquet('/root/cht2/work/savant_statcast.parquet')
B = pd.read_parquet('/root/cht2/work/savant_battrack.parquet')
RS = pd.read_parquet('/root/cht2/work/resid_v3.parquet')
A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')

# career-level Statcast, weighted by batted balls, so a hitter is one row
S = S[S.attempts >= 10].copy()
def wm(g, c):
    v, w = g[c], g.attempts
    m = v.notna()
    return np.average(v[m], weights=w[m]) if m.any() else np.nan
car = (S.groupby('player_id')
         .apply(lambda g: pd.Series({
             'bbe': int(g.attempts.sum()),
             'seasons': int(g.season.nunique()),
             'avg_ev': wm(g, 'avg_hit_speed'),
             'ev50': wm(g, 'ev50'),
             'hard_hit_pct': wm(g, 'ev95percent'),
             'barrel_pct': wm(g, 'brl_percent'),
             'avg_la': wm(g, 'avg_hit_angle'),
         }), include_groups=False)
         .reset_index().rename(columns={'player_id': 'mlbam'}))

bt = (B.groupby('id').apply(lambda g: pd.Series({
        'bat_speed': np.average(g.avg_bat_speed, weights=g.swings_competitive),
        'squared_up': np.average(g.squared_up_per_swing, weights=g.swings_competitive),
      }), include_groups=False).reset_index().rename(columns={'id': 'mlbam'}))
car = car.merge(bt, on='mlbam', how='left')
car.to_parquet('/root/cht2/work/savant_career.parquet', index=False)
print(f"career Statcast built: {len(car):,} hitters, {car.bat_speed.notna().sum():,} with bat speed")

rows = []
print("\n=== DOES THE TRANSLATOR'S MISS LINE UP WITH HOW HARD HE HITS IT? ===")
print("power residual at each level against career Statcast measures.\n")
print(f"{'level':<7}{'n':>5}{'avg EV':>9}{'hard-hit%':>11}{'barrel%':>10}{'bat speed':>11}")
for lv in ['A', 'A+', 'AA', 'AAA', 'MLB']:
    d = (RS[(RS.trait == 'ISO') & (RS.level == lv)]
         .dropna(subset=['resid']).merge(car, on='mlbam', how='inner'))
    if len(d) < 30: continue
    r = {c: d.resid.corr(d[c]) for c in
         ['avg_ev', 'hard_hit_pct', 'barrel_pct', 'bat_speed']}
    bs = d.bat_speed.notna().sum()
    print(f"{lv:<7}{len(d):>5}{r['avg_ev']:>+9.3f}{r['hard_hit_pct']:>+11.3f}"
          f"{r['barrel_pct']:>+10.3f}" + (f"{r['bat_speed']:>+11.3f}" if bs >= 30 else f"{'-':>11}"))
    rows.append({'level': lv, 'n': len(d), 'n_bat_speed': int(bs),
                 **{k: round(float(v), 3) for k, v in r.items()}})

# how much of the EV signal does the college line already carry?
d = (RS[(RS.trait == 'ISO') & (RS.level == 'MLB')]
     .dropna(subset=['resid', 'proj']).merge(car, on='mlbam', how='inner'))
d['actual'] = d.proj + d.resid
print("\n=== HOW MUCH OF THE EXIT-VELOCITY SIGNAL IS ALREADY IN THE COLLEGE LINE? ===")
for c, lab in [('actual', 'actual MLB isolated power'),
               ('proj', 'the college-based projection'),
               ('resid', 'the residual, what the college line missed')]:
    print(f"  corr({lab:<42}, career avg EV) = {d[c].corr(d.avg_ev):+.3f}")
print(f"  n = {len(d)}")

# does EV explain the residual once draft position is already in the model?
g = d.dropna(subset=['log_pick', 'draft_age', 'avg_ev'])
X0 = sm.add_constant(g[['log_pick', 'draft_age']].astype(float))
X1 = sm.add_constant(g[['log_pick', 'draft_age', 'avg_ev']].astype(float))
m0 = sm.OLS(g.resid.astype(float), X0).fit()
m1 = sm.OLS(g.resid.astype(float), X1).fit()
print(f"\n=== DOES EXIT VELOCITY BEAT DRAFT POSITION AT EXPLAINING THE MISS? ===")
print(f"  draft position + age alone      : R2 {m0.rsquared:.3f}")
print(f"  + career exit velocity          : R2 {m1.rsquared:.3f}  "
      f"(EV p = {m1.pvalues['avg_ev']:.2e})")
print(f"  exit velocity adds              : {m1.rsquared - m0.rsquared:+.3f} of R2, n = {len(g)}")

pd.DataFrame(rows).to_csv(f'{OUT}/savant_mechanism.csv', index=False)
pd.DataFrame([{'measure': k, 'corr_avg_ev': round(float(d[k].corr(d.avg_ev)), 3)}
              for k in ['actual', 'proj', 'resid']] +
             [{'measure': 'n', 'corr_avg_ev': len(d)},
              {'measure': 'r2_pick_age', 'corr_avg_ev': round(m0.rsquared, 3)},
              {'measure': 'r2_pick_age_ev', 'corr_avg_ev': round(m1.rsquared, 3)}]
            ).to_csv(f'{OUT}/savant_decomp.csv', index=False)
print(f"\nwritten: data/savant_mechanism.csv, data/savant_decomp.csv")
