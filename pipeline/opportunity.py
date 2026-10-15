"""Was he a bad evaluation, or was he never given the runway?

A 12th rounder who got 250 professional plate appearances and was released did
not fail the same test as a 2nd rounder who hit .210 across two full seasons.
One was evaluated. The other was sorted.

Every hit rate the industry quotes conflates the two, and so does part of this
study: the main analysis panel carries a 500 plate appearance floor, which means
every translation number in it is already measured among hitters who were given
a runway. That is the right choice for measuring translation and the wrong one
for measuring hit rates, so this runs on the full drafted population instead.

  Stage 1. Does draft round buy professional opportunity, holding both the
           college line and the actual professional performance constant?
  Stage 2. How many hitters were released before the question could be asked,
           and what does that do to a hit rate?
"""
import pandas as pd, numpy as np
import statsmodels.api as sm

W = '/root/cht2/work'; OUT = '/root/cht2/rport/data'
F = pd.read_parquet(f'{W}/full_drafted8.parquet').copy()
F['rd'] = pd.to_numeric(F['round'].astype(str).str.extract(r'(\d+)')[0], errors='coerce')
F.loc[F['round'].astype(str).str.startswith('C'), 'rd'] = 1.5
F = F.dropna(subset=['rd', 'total_pro_pa']).copy()
F['log_pick'] = np.log(F.pick.clip(lower=1))
F['log_pa'] = np.log(F.total_pro_pa.clip(lower=1))
step = np.log(150) - np.log(50)

print(f"=== THE FULL DRAFTED POPULATION, NOT THE ANALYSIS PANEL ===")
print(f"drafted college hitters: {len(F):,}")
print(f"the study's main panel applies a 500 PA floor and keeps "
      f"{int((F.total_pro_pa >= 500).sum()):,} of them.")
print(f"so {int((F.total_pro_pa < 500).sum()):,} hitters, "
      f"{(F.total_pro_pa < 500).mean():.0%} of the draft class, are invisible to every")
print(f"translation number in the study. that is correct for measuring translation")
print(f"and wrong for measuring a hit rate.\n")

print("=== HOW MUCH RUNWAY DOES EACH ROUND GET? ===")
b = F.assign(grp=pd.cut(F.rd, [0, 2, 5, 10, 20, 50],
                        labels=['rounds 1-2', '3-5', '6-10', '11-20', '21+']))
t = b.groupby('grp', observed=True).agg(
        hitters=('total_pro_pa', 'size'),
        median_pa=('total_pro_pa', 'median'),
        pct_under_500=('total_pro_pa', lambda s: 100 * (s < 500).mean()),
        pct_under_250=('total_pro_pa', lambda s: 100 * (s < 250).mean()),
        reached_AA=('upper_pa', lambda s: 100 * (s > 0).mean()),
        positive=('positive', lambda s: 100 * s.mean()))
print(t.round(1).to_string())

print("\n=== STAGE 1: DOES ROUND BUY RUNWAY, HOLDING PERFORMANCE CONSTANT? ===")
print("outcome is log career professional plate appearances. the effect shown is")
print("moving from the 50th pick to the 150th.\n")
perf = ['z_obp', 'z_iso', 'z_k_pct']
specs = [(['log_pick'], 'draft position alone'),
         (['log_pick', 'draft_age'], '+ draft age'),
         (['log_pick', 'draft_age'] + perf, '+ what he did in college'),
         (['log_pick', 'draft_age'] + perf + ['upper_index'],
          '+ how he actually hit as a pro')]
rows = []
for cols, lab in specs:
    d = F.dropna(subset=cols + ['log_pa'])
    m = sm.OLS(d.log_pa.astype(float), sm.add_constant(d[cols].astype(float))).fit()
    eff = float(m.params['log_pick'] * step)
    pct = 100 * (np.exp(eff) - 1)
    print(f"  {lab:<34} n={len(d):>5}  {pct:>+7.1f}% of the PA   p={m.pvalues['log_pick']:.2g}")
    rows.append({'spec': lab, 'n': int(len(d)), 'effect_log_pa': round(eff, 4),
                 'pct_change_pa': round(pct, 1), 'p': float(m.pvalues['log_pick'])})
print("\n  negative means the later pick gets less runway for the same hitter")
print("  and the same professional production.")

print("\n=== STAGE 2: WHO WAS NEVER GIVEN THE TEST? ===")
for RUNWAY in (250, 500):
    F['tested'] = F.total_pro_pa >= RUNWAY
    print(f"\ncounting a hitter as tested only once he clears {RUNWAY} professional PA:\n")
    print(f"{'':<16}{'drafted':>10}{'tested':>9}{'never':>8}{'naive hit':>12}{'among tested':>15}{'gap':>8}")
    out = []
    for lab, sub in [('rounds 1-5', F[F.rd <= 5]), ('rounds 6-15', F[(F.rd > 5) & (F.rd <= 15)]),
                     ('rounds 16+', F[F.rd > 15]), ('all', F)]:
        n, tt = len(sub), int(sub.tested.sum())
        naive = 100 * sub.positive.mean()
        among = 100 * sub[sub.tested].positive.mean() if tt else np.nan
        print(f"{lab:<16}{n:>10}{tt:>9}{n-tt:>8}{naive:>11.1f}%{among:>14.1f}%{among-naive:>+8.1f}")
        out.append({'runway_pa': RUNWAY, 'group': lab, 'drafted': n, 'tested': tt,
                    'naive_hit_pct': round(naive, 1), 'tested_hit_pct': round(among, 1)})
    pd.DataFrame(out).to_csv(f'{OUT}/opportunity_hit_{RUNWAY}.csv', index=False)

print("\n=== WHAT THAT DOES TO THE LATE-ROUND VERDICT ===")
F['tested'] = F.total_pro_pa >= 500
late = F[F.rd > 15]
print(f"  a 16th-round-or-later college hitter has a {100*late.positive.mean():.1f}% naive hit rate.")
print(f"  {100*(1-late.tested.mean()):.0f}% of them never reached 500 professional plate appearances.")
print(f"  among the ones who did, the hit rate is {100*late[late.tested].positive.mean():.1f}%.")
print(f"  the gap is not evaluation. it is sorting.")

pd.DataFrame(rows).to_csv(f'{OUT}/opportunity_runway.csv', index=False)
t.round(1).to_csv(f'{OUT}/opportunity_rounds.csv')
print("\nwritten: opportunity_rounds.csv, opportunity_runway.csv, opportunity_hit_250/500.csv")
