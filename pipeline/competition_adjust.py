"""A schedule-adjusted college offensive metric, standing on its own.

The decision this serves is the one scouts argue about constantly: how seriously
to take a big line in a small conference.

IDENTIFICATION, WHICH IS THE WHOLE PROBLEM. The obvious way to build this is to
regress college offense on schedule strength across the college panel. That is
wrong, and badly so. Better programs play tougher schedules AND recruit better
hitters, so the coefficient mixes the adjustment with talent. Run naively it
comes out POSITIVE, implying a harder schedule raises a hitter's line, which is
backwards.

The fix is to anchor on professional outcomes instead. Among hitters who went on
to the same professional performance, how does the college line vary with the
schedule faced? That coefficient is the adjustment, and the translator's index
equations already estimate it because they carry a schedule term.

    pro_index = intercept + b_college * college_index + b_sched * schedule

Holding the professional outcome fixed, a unit of schedule is worth
b_sched / b_college college index points. That ratio is the adjustment.
"""
import pandas as pd, numpy as np

W = '/root/cht2/work'; OUT = '/root/cht2/rport/data'
IXE = pd.read_csv(f'{OUT}/index_equations.csv')
V   = pd.read_parquet(f'{W}/index_resid.parquet')
A   = pd.read_parquet(f'{W}/full_drafted8.parquet')

print("=== WHAT A SCHEDULE IS WORTH, IN COLLEGE INDEX POINTS ===")
print("from the pro-anchored equations: b_schedule / b_college, per unit of")
print("schedule percentile, which is the full weakest-to-strongest range.\n")
print(f"{'level':<7}{'n':>6}{'b_college':>12}{'b_schedule':>13}{'college points':>17}")
conv = {}
for r in IXE.itertuples():
    if r.level == 'MLB':          # n=180 and the schedule term flips sign, not usable
        continue
    pts = r.sos_coef / r.college_coef
    conv[r.level] = pts
    print(f"{r.level:<7}{int(r.n):>6}{r.college_coef:>12.4f}{r.sos_coef:>13.4f}{pts:>17.1f}")
K = conv['AA']
print(f"\nThe Double-A figure is the one to quote: a hitter on the strongest slate")
print(f"needs about {K:.0f} fewer college index points to project the same, against")
print(f"a hitter on the weakest. Roughly {K/4:.0f} points per quartile of schedule.")

# --- build the adjusted metric ----------------------------------------------
sos = A[['mlbam', 'sos_pct']].dropna()
d = V.merge(sos, on='mlbam', how='inner')
ref = 0.5                                   # a median Division I slate
d['col_off_adj'] = d.col_off + K * (d.sos_pct - ref)
d['delta'] = d.col_off_adj - d.col_off

aa = d[d.level == 'AA'].dropna(subset=['col_off', 'col_off_adj', 'actual']).copy()
print(f"\n=== HOW MUCH IT MOVES PEOPLE (Double-A sample, n={len(aa):,}) ===")
print(f"  p05 {aa.delta.quantile(.05):+.1f}   median {aa.delta.median():+.1f}"
      f"   p95 {aa.delta.quantile(.95):+.1f} index points")
print(f"  the raw and adjusted rankings correlate at {aa.col_off.corr(aa.col_off_adj):.3f},")
print(f"  so this reorders the board at the margin rather than rewriting it.")

# --- does it predict better, on classes the fit never saw? ------------------
def loco(frame, xcol):
    out = []
    for y in sorted(frame.draft_year.unique()):
        tr, te = frame[frame.draft_year != y], frame[frame.draft_year == y]
        if len(te) < 15 or len(tr) < 60: continue
        b = np.polyfit(tr[xcol], tr.actual, 1)
        p = np.polyval(b, te[xcol])
        out.append(pd.DataFrame({'y': y, 'pred': p, 'act': te.actual.values}))
    r = pd.concat(out)
    rmse = float(np.sqrt(((r.act - r.pred) ** 2).mean()))
    naive = float(np.sqrt(((r.act - r.act.mean()) ** 2).mean()))
    return float(r.act.corr(r.pred)), rmse, 100 * (1 - (rmse / naive) ** 2), len(r)

print("\n=== HELD-OUT CLASS TEST: DOES THE ADJUSTMENT EARN ITS PLACE? ===")
print("each draft class projected by a fit that never saw it, target is the")
print("hitter's Double-A offensive index.\n")
print(f"{'college input':<34}{'corr':>8}{'RMSE':>9}{'skill %':>10}")
rows = []
for col, lab in [('col_off', 'raw offensive index'),
                 ('col_off_adj', 'schedule-adjusted index')]:
    c, rm, sk, n = loco(aa, col)
    print(f"{lab:<34}{c:>8.3f}{rm:>9.2f}{sk:>10.2f}")
    rows.append({'input': lab, 'n': n, 'corr_oos': round(c, 3),
                 'rmse_oos': round(rm, 2), 'skill_pct': round(sk, 2)})
gain = rows[1]['skill_pct'] - rows[0]['skill_pct']
print(f"\nadjusting is worth {gain:+.2f} points of skill score out of sample.")

# --- the false-positive claim -----------------------------------------------
print("\n=== DOES IT ATTACK THE FALSE POSITIVES? ===")
print("take hitters in the top quartile of the RAW college index who then landed")
print("in the bottom half at Double-A. were they on soft schedules?\n")
hi = aa[aa.col_off >= aa.col_off.quantile(.75)]
bust = hi[hi.actual <= aa.actual.median()]
good = hi[hi.actual > aa.actual.median()]
print(f"  top-quartile college bats: {len(hi):,}")
print(f"    who landed below the Double-A median: {len(bust):,}")
print(f"    who landed above:                     {len(good):,}")
print(f"\n  mean schedule percentile, the ones who failed : {bust.sos_pct.mean():.3f}")
print(f"  mean schedule percentile, the ones who did not: {good.sos_pct.mean():.3f}")
from scipy import stats
t, p = stats.ttest_ind(bust.sos_pct, good.sos_pct, equal_var=False)
print(f"  difference {bust.sos_pct.mean()-good.sos_pct.mean():+.3f}, p = {p:.4f}")
print(f"\n  mean adjustment applied, the ones who failed  : {bust.delta.mean():+.1f} points")
print(f"  mean adjustment applied, the ones who did not : {good.delta.mean():+.1f} points")

pd.DataFrame(rows).to_csv(f'{OUT}/competition_test.csv', index=False)
pd.DataFrame([{'level': k, 'college_points_per_schedule_unit': round(v, 1)}
              for k, v in conv.items()]).to_csv(f'{OUT}/competition_conv.csv', index=False)
aa[['mlbam','name','col_team','draft_year','pick','sos_pct','col_off','col_off_adj','delta','actual']] \
  .round(3).to_csv(f'{OUT}/competition_examples.csv', index=False)
print(f"\nwritten: competition_conv.csv, competition_test.csv, competition_examples.csv")
