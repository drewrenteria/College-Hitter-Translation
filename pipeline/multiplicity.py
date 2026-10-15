"""How many tests were run, and do the findings survive that count?

Every study that runs enough tests will produce something that clears p < 0.05 by
accident. This project ran a lot of tests. Reporting a graveyard of null results
is a partial defence, but it is not an accounting, because the graveyard lists
the tests that failed rather than the number of chances each surviving finding
had to succeed.

Two things happen here.

  1. A census. Every hypothesis test that appears anywhere in the study is
     collected with its p value, and the Benjamini-Hochberg procedure is applied
     across the whole set. A finding that survives that is not an artifact of
     having looked many times.

  2. A placebo test on the headline result. Draft position is shuffled within
     draft class and the whole residual regression is rerun a thousand times.
     If the real effect sits inside the shuffled distribution, it is noise. If it
     sits outside, the specification did not manufacture it.
"""
import pandas as pd, numpy as np, json
import statsmodels.api as sm

OUT = '/root/cht2/rport/data'
A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
RS = pd.read_parquet('/root/cht2/work/resid_v3.parquet')

# --- 1. the census ----------------------------------------------------------
tests = []
def add(family, label, p):
    if p is not None and np.isfinite(p):
        tests.append({'family': family, 'test': label, 'p': float(p)})

SCH = pd.read_csv(f'{OUT}/schedule_effect.csv')
for r in SCH.itertuples():
    add('Schedule strength', f'{r.trait} at {r.level}', r.p)

SCTL = pd.read_csv(f'{OUT}/scout_controls.csv')
for r in SCTL.itertuples():
    add('Draft position, control sets', r.test, r.p)

SSTD = pd.read_csv(f'{OUT}/scout_std.csv')
for r in SSTD.itertuples():
    add('Draft position, by trait', r.trait, r.p)

SLVL = pd.read_csv(f'{OUT}/eye_by_level.csv')
for r in SLVL.itertuples():
    add('Draft position, by level', r.level, r.p)

SCLS = pd.read_csv(f'{OUT}/scout_class.csv')
for r in SCLS.itertuples():
    add('Draft position, by class', str(r.year), r.p)

STG = pd.read_csv(f'{OUT}/stage_split.csv')
for r in STG.itertuples():
    add('Stage split', f'{r.trait}, opportunity', r.stage1_p)
    add('Stage split', f'{r.trait}, production', r.stage2_p)

MNY = pd.read_csv(f'{OUT}/scout_money.csv')
add('Draft position, control sets', 'bonus over slot', float(MNY.over_slot_p.iloc[0]))

T = pd.DataFrame(tests).sort_values('p').reset_index(drop=True)
m = len(T)
T['rank'] = np.arange(1, m + 1)
T['bh_threshold'] = 0.05 * T['rank'] / m
T['survives_bh'] = T.p <= T.bh_threshold
# BH is a step-up procedure: everything below the largest passing rank survives
if T.survives_bh.any():
    cut = T.loc[T.survives_bh, 'rank'].max()
    T['survives_bh'] = T['rank'] <= cut
T['q'] = (T.p * m / T['rank']).clip(upper=1.0)
T['q'] = T['q'][::-1].cummin()[::-1].round(4)

print('=== TEST CENSUS ===')
print(f'hypothesis tests reported anywhere in the study: {m}')
print(f'clearing p < 0.05 on their own: {int((T.p < 0.05).sum())}')
print(f'expected false positives at p < 0.05 if nothing were real: {0.05*m:.1f}')
print(f'surviving Benjamini-Hochberg at a 5 percent false discovery rate: '
      f'{int(T.survives_bh.sum())}\n')
print(f"{'family':<32}{'test':<24}{'p':>10}{'q':>9}  survives")
for r in T.itertuples():
    if r.p < 0.10 or r.survives_bh:
        print(f"{r.family:<32}{r.test:<24}{r.p:>10.5f}{r.q:>9.4f}"
              f"  {'yes' if r.survives_bh else 'no'}")

T.round(5).to_csv(f'{OUT}/multiplicity.csv', index=False)

# --- 2. the placebo test ----------------------------------------------------
print('\n=== PLACEBO TEST ON THE DRAFT POSITION FINDING ===')
print('shuffle draft position within class, rerun the whole controlled')
print('regression, repeat 1000 times, and see where the real effect lands.\n')

G = (RS[(RS.trait == 'ISO') & (RS.level.isin(['A', 'A+', 'AA']))]
     .merge(A[['mlbam', 'sos_pct']], on='mlbam', how='left')
     .dropna(subset=['resid', 'log_pick', 'draft_age', 'pf', 'col_pa', 'sos_pct'])
     .copy())
CTRL = ['log_pick', 'draft_age', 'sos_pct', 'pf', 'col_pa']
step = np.log(150) - np.log(50)

def effect(df, pick_col='log_pick'):
    X = df[[pick_col] + [c for c in CTRL if c != 'log_pick']].astype(float)
    m_ = sm.OLS(df.resid.astype(float), sm.add_constant(X)).fit()
    return float(m_.params[pick_col] * step)

real = effect(G)
rng = np.random.default_rng(20260910)
null = np.empty(1000)
for i in range(1000):
    g = G.copy()
    g['log_pick'] = (g.groupby('draft_year')['log_pick']
                       .transform(lambda s: rng.permutation(s.values)))
    null[i] = effect(g)

more_extreme = int((null <= real).sum())
print(f'  real controlled effect: {real:+.5f} ISO per 100 picks')
print(f'  shuffled effects: mean {null.mean():+.5f}, SD {null.std():.5f}')
print(f'  shuffled runs at least as negative as the real one: {more_extreme} of 1000')
print(f'  placebo p value: {(more_extreme + 1) / 1001:.4f}')
print(f'  the real effect sits {abs((real - null.mean()) / null.std()):.1f} '
      f'standard deviations outside the shuffled distribution')

pd.DataFrame({'null_effect': null}).to_csv(f'{OUT}/placebo_null.csv', index=False)
json.dump({'n_tests': int(m),
           'n_p05': int((T.p < 0.05).sum()),
           'expected_false': round(0.05 * m, 1),
           'n_bh': int(T.survives_bh.sum()),
           'placebo_real': round(real, 5),
           'placebo_mean': round(float(null.mean()), 5),
           'placebo_sd': round(float(null.std()), 5),
           'placebo_p': round((more_extreme + 1) / 1001, 4),
           'placebo_z': round(float(abs((real - null.mean()) / null.std())), 2)},
          open('/root/cht2/out/multiplicity.json', 'w'), indent=1)
print('\nwritten: out/multiplicity.json, data/multiplicity.csv, data/placebo_null.csv')
