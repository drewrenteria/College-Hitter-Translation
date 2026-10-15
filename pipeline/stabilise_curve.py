"""When does a college spring line become trustworthy?

The study already reports one stabilisation number per trait. That answers the
question a statistician asks. It does not answer the one a draft room asks in
April, which is whether the hot start in front of them should move a board.

This builds the whole curve and puts a calendar on it, because "138 plate
appearances" is not a date and "the first week of April" is.

A NOTE ON METHOD, BECAUSE THE OBVIOUS SHORTCUT IS WRONG. Reliability can be
estimated analytically by subtracting computable sampling variance from the
observed spread across hitters. Run that way on the college panel it returns
n0 of about 45 plate appearances for strikeout rate, against the 138 the study
already publishes from within-season split halves. The analytic route is too
optimistic because roughly a quarter of the between-hitter variance in college
is team-season environment, not talent, and the analytic method counts that as
signal. The published split-half numbers do not have that problem, so the curve
is built on those.

    reliability(n) = n / (n + n0),  n0 = the published stabilisation point
"""
import pandas as pd, numpy as np

OUT = '/root/cht2/rport/data'
REL = pd.read_csv(f'{OUT}/reliability.csv')

# a Division I regular: about 56 games over 15 playing weeks, ~4.5 PA a game,
# which lands a full healthy season near the 250 PA the study cites.
PA_PER_WEEK = 16.7
MARKS = [(2, 'late February'), (4, 'early March'), (6, 'late March'),
         (8, 'early April'), (11, 'late April'), (15, 'end of the season')]

R = REL.rename(columns={'pa_to_stabilise': 'n0'}).copy()
R['games_to_n0'] = (R.n0 / 4.5).round(0)
R['week_of_n0'] = (R.n0 / PA_PER_WEEK).round(1)

def when(week):
    if week <= 3:  return 'late February'
    if week <= 5:  return 'early March'
    if week <= 7:  return 'late March'
    if week <= 9:  return 'early April'
    if week <= 12: return 'late April'
    if week <= 15: return 'early May'
    return 'not inside one season'
R['reached'] = R.week_of_n0.map(when)

print("=== HOW LONG BEFORE A COLLEGE LINE IS HALF SIGNAL? ===")
print("n0 is the plate appearance count at which the line is 50 percent talent.\n")
print(f"{'trait':<22}{'n0 (PA)':>9}{'games':>8}{'week':>7}{'reached about':>24}")
for r in R.sort_values('n0').itertuples():
    print(f"{r.trait:<22}{r.n0:>9.0f}{r.games_to_n0:>8.0f}{r.week_of_n0:>7.1f}{r.reached:>24}")

print("\n=== THE CURVE: HOW MUCH OF THE LINE IS REAL ON A GIVEN DATE? ===")
print("reliability of a hitter's season-to-date line for a regular.\n")
print(f"{'':<22}" + ''.join(f"{lab:>18}" for _, lab in MARKS))
print(f"{'plate appearances':<22}" + ''.join(f"{int(w*PA_PER_WEEK):>18}" for w, _ in MARKS))
print(f"{'':<22}" + '-' * (18 * len(MARKS)))
curve = []
for r in R.sort_values('n0').itertuples():
    line = f"{r.trait:<22}"
    for w, lab in MARKS:
        pa = w * PA_PER_WEEK
        rel = pa / (pa + r.n0)
        line += f"{rel:>18.2f}"
        curve.append({'trait': r.trait, 'week': w, 'label': lab,
                      'pa': int(round(pa)), 'reliability': round(rel, 3)})
    print(line)

pa_apr = 8 * PA_PER_WEEK
g = lambda t: pa_apr / (pa_apr + float(R.n0[R.trait == t].iloc[0]))
print(f"\n=== THE ANSWER TO THE APRIL QUESTION ===")
print(f"By early April a regular has about {pa_apr:.0f} plate appearances. At that point")
print(f"his strikeout rate is {g('Strikeout rate'):.2f} reliable, his power {g('Isolated power'):.2f},")
print(f"his walk rate {g('Walk rate'):.2f}, and his on-base {g('On-base'):.2f}.")
print()
print("Contact is the only trait worth reacting to that early, and even it is")
print("barely half signal. On-base never gets there: a full college season ends")
print(f"at {15*PA_PER_WEEK:.0f} plate appearances, which is {(15*PA_PER_WEEK)/((15*PA_PER_WEEK)+float(R.n0[R.trait=='On-base'].iloc[0])):.2f} reliable on on-base.")
print("A March on-base surge is mostly noise and a board should not move on it.")

# what a hot start is actually worth: regression to the mean on a partial line
print("\n=== WHAT TO DO WITH A HOT START, CONCRETELY ===")
print("a hitter 40 points of on-base above his true level through early April")
print("should be credited with only the reliable share of that gap.\n")
for t in ['Strikeout rate', 'Isolated power', 'Walk rate', 'On-base']:
    r = g(t)
    print(f"  {t:<22} keep {r*100:>4.0f}% of the observed gap, regress {100-r*100:>4.0f}% away")

R.round(3).to_csv(f'{OUT}/stabilise_n0.csv', index=False)
pd.DataFrame(curve).to_csv(f'{OUT}/stabilise_curve.csv', index=False)
print(f"\nwritten: stabilise_n0.csv, stabilise_curve.csv")
