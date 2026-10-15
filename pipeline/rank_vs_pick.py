"""A cleaner instrument for what evaluators see.

Part 2 of the study shows that draft position predicts the translator's power
residual: early selections out hit their own college line. The stated limit on
that result is that draft position is not a pure evaluation. It mixes the
scouting opinion with signability, bonus pool strategy and organisational need,
so the finding sizes the information without attributing it.

The prospect lists carry a pre-draft rank, which is the league's published board
position before any team acts. It is an evaluation and nothing else. No money, no
leverage, no pool math.

So the same test runs twice, once on draft position and once on rank, and then
with both entered together. If rank carries the effect and survives alongside
pick, the information is evaluative rather than transactional. If pick survives
alongside rank, something other than evaluation is in it.
"""
import pandas as pd, numpy as np, json, re, unicodedata
import statsmodels.api as sm

def nkey(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b', ' ', s)
    s = re.sub(r'[^a-z ]', ' ', s)
    return ' '.join(s.split())

A = pd.read_parquet('/root/cht2/work/full_drafted8.parquet')
RS = pd.read_parquet('/root/cht2/work/resid_v3.parquet')
P = pd.read_parquet('/root/cht2/work/prospects.parquet')

# rank is only meaningful where the league actually published a board
P = P[(P['rank'].notna()) & (P['rank'] > 0)].copy()
P['nk'] = P.name.map(nkey)
P = (P.sort_values('rank').drop_duplicates(['year', 'nk'])
       [['year', 'nk', 'rank', 'draft_age', 'school_class']]
       .rename(columns={'year': 'draft_year', 'draft_age': 'dob_age',
                        'rank': 'board_rank'}))

print('=== BOARD COVERAGE OF THE STUDY SAMPLE ===')
print(f"{'class':<8}{'drafted hitters':>17}{'with a board rank':>20}{'share':>9}")
A['nk'] = A.name.map(nkey)
M = A.merge(P, on=['draft_year', 'nk'], how='left')
for y in sorted(A.draft_year.unique()):
    s = M[M.draft_year == y]
    print(f"{int(y):<8}{len(s):>17}{s.board_rank.notna().sum():>20}"
          f"{s.board_rank.notna().mean():>9.1%}")
usable = sorted(M.groupby('draft_year').board_rank.apply(lambda s: s.notna().sum())
                 .pipe(lambda s: s[s >= 40]).index.tolist())
print(f'\nclasses with enough board coverage to test: {usable}')

M['log_rank'] = np.log(M.board_rank.clip(lower=1))
G = (RS[(RS.trait == 'ISO') & (RS.level.isin(['A', 'A+', 'AA']))]
     .merge(M[['mlbam', 'board_rank', 'log_rank', 'dob_age']], on='mlbam', how='left')
     .merge(A[['mlbam', 'sos_pct']], on='mlbam', how='left'))
G = G[G.draft_year.isin(usable)]
B = G.dropna(subset=['resid', 'log_pick', 'log_rank', 'draft_age', 'pf',
                     'col_pa', 'sos_pct']).copy()
print(f'player-level observations with both a pick and a board rank: {len(B):,}')
print(f'correlation between log pick and log board rank: '
      f'{B.log_pick.corr(B.log_rank):.3f}')

CTRL = ['draft_age', 'sos_pct', 'pf', 'col_pa']
step = np.log(150) - np.log(50)

def run(cols, lab):
    m = sm.OLS(B.resid.astype(float),
               sm.add_constant(B[cols + CTRL].astype(float))).fit()
    out = {'spec': lab, 'n': int(len(B))}
    for c in cols:
        out[f'{c}_effect'] = round(float(m.params[c] * step), 5)
        out[f'{c}_p'] = round(float(m.pvalues[c]), 5)
    return out, m

r1, _ = run(['log_pick'], 'draft position alone')
r2, _ = run(['log_rank'], 'board rank alone')
r3, _ = run(['log_pick', 'log_rank'], 'both together')

print('\n=== WHICH INSTRUMENT CARRIES THE POWER RESIDUAL? ===')
print('effect of moving 50th to 150th on that scale, controlled, in ISO.\n')
print(f"{'specification':<26}{'pick effect':>14}{'p':>10}{'rank effect':>14}{'p':>10}")
print(f"{r1['spec']:<26}{r1['log_pick_effect']:>+14.5f}{r1['log_pick_p']:>10.4f}"
      f"{'-':>14}{'-':>10}")
print(f"{r2['spec']:<26}{'-':>14}{'-':>10}"
      f"{r2['log_rank_effect']:>+14.5f}{r2['log_rank_p']:>10.4f}")
print(f"{r3['spec']:<26}{r3['log_pick_effect']:>+14.5f}{r3['log_pick_p']:>10.4f}"
      f"{r3['log_rank_effect']:>+14.5f}{r3['log_rank_p']:>10.4f}")

# same question on the other three traits, standardized
print('\n=== ALL FOUR TRAITS, BOARD RANK, ON ONE SCALE ===')
print(f"{'trait':<7}{'n':>7}{'effect (SD of miss)':>22}{'p':>10}")
std = []
for tr in ['ISO', 'OBP', 'BB%', 'K%']:
    d = (RS[(RS.trait == tr) & (RS.level.isin(['A', 'A+', 'AA']))]
         .merge(M[['mlbam', 'log_rank']], on='mlbam', how='left')
         .merge(A[['mlbam', 'sos_pct']], on='mlbam', how='left'))
    d = d[d.draft_year.isin(usable)].dropna(
        subset=['resid', 'log_rank', 'draft_age', 'pf', 'col_pa', 'sos_pct'])
    sd = float(d.resid.std())
    m = sm.OLS(d.resid.astype(float) / sd,
               sm.add_constant(d[['log_rank'] + CTRL].astype(float))).fit()
    e = float(m.params['log_rank'] * step)
    std.append({'trait': tr, 'n': int(len(d)), 'effect_sd': round(e, 4),
                'p': round(float(m.pvalues['log_rank']), 5)})
    print(f"{tr:<7}{len(d):>7}{e:>+22.3f}{m.pvalues['log_rank']:>10.4f}")

# does a published date of birth beat the one already in the study?
print('\n=== AGE: PUBLISHED DATE OF BIRTH VERSUS THE ONE ALREADY IN USE ===')
ages = B.dropna(subset=['dob_age', 'draft_age'])
print(f'  n = {len(ages):,}, correlation {ages.dob_age.corr(ages.draft_age):.3f}, '
      f'mean absolute difference {np.abs(ages.dob_age - ages.draft_age).mean():.2f} years')

json.dump({'coverage': M.groupby('draft_year').board_rank
                        .apply(lambda s: int(s.notna().sum())).to_dict(),
           'usable_classes': [int(x) for x in usable],
           'n': int(len(B)),
           'pick_rank_corr': round(float(B.log_pick.corr(B.log_rank)), 3),
           'pick_alone': r1, 'rank_alone': r2, 'both': r3, 'by_trait': std},
          open('/root/cht2/out/rank_vs_pick.json', 'w'), indent=1)
pd.DataFrame([r1, r2, r3]).to_csv('/root/cht2/rport/data/rank_vs_pick.csv', index=False)
pd.DataFrame(std).to_csv('/root/cht2/rport/data/rank_by_trait.csv', index=False)
print('\nwritten: out/rank_vs_pick.json')
