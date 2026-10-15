"""The forward looking list: college hitters the equations like, published now.

A study that only looks backward can always be accused of fitting the past. The
answer is to state predictions before the outcomes exist, in public, with the
grading rule fixed in advance.

Who is on it. Hitters who played the 2026 Division I season with a real workload
and were not selected in the 2023 through 2026 drafts. That is a deliberately
loose definition. The 2026 season file carries no class field, so exact draft
eligibility cannot be established from public data, and inferring class from
first appearance is only about half accurate against the 2026 draft because of
transfers, junior college arrivals and redshirts. Rather than pretend to a
precise eligibility screen, the list covers everyone still in school and the
grading rule scores whoever is eventually selected.

What the number is. The projected Double-A offensive index, an OPS+ shaped scale
where 100 is the level average, produced by the same equation the rest of the
study validates on held out draft classes.

How to read it. The individual projection is imprecise by construction: the
residual standard deviation is roughly the same size as the spread between
hitters. So this is published as tiers rather than as a rank order, and the
grading rule below tests tiers rather than individuals.
"""
import pandas as pd, numpy as np, json, glob, re, unicodedata, os
from collections import defaultdict

def nkey(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b', ' ', s)
    s = re.sub(r'[^a-z ]', ' ', s)
    return ' '.join(s.split())

def tkey(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = s.replace('&', 'and').replace('.', '').replace("'", '').replace('-', ' ')
    s = re.sub(r'\b(university|univ|of|the|college)\b', ' ', s)
    s = re.sub(r'\bst\b', 'state', s)
    return ' '.join(s.split())

# --- who was already drafted ------------------------------------------------
drafted, dclass = set(), {}
for p in sorted(glob.glob('/root/cht2/raw/draft/*.json')):
    y = int(os.path.basename(p)[:4])
    if y < 2023:
        continue
    d = json.load(open(p))
    for rd in d.get('drafts', {}).get('rounds', []):
        for pk in rd.get('picks', []):
            per = pk.get('person') or {}
            sch = pk.get('school') or {}
            nm = nkey(per.get('fullName'))
            if not nm:
                continue
            drafted.add(nm)
            drafted.add((nm, tkey(sch.get('name'))))
            if y == 2026 and sch.get('schoolClass'):
                dclass[(nm, tkey(sch.get('name')))] = sch['schoolClass']
print(f'draftees 2023-2026 on file: {len([x for x in drafted if isinstance(x, str)]):,}')

# --- the college panel ------------------------------------------------------
P = pd.read_parquet('/root/cht2/work/college_panel_raw.parquet')
P['nk'] = P.name.map(nkey)
P['tk'] = P.team.map(tkey)

# first season a player appears, within the continuous 2021-2026 window
W = P[P.year >= 2021]
first = W.groupby(['nk', 'tk'], as_index=False).year.min().rename(columns={'year': 'first_yr'})
first_any = W.groupby('nk', as_index=False).year.min().rename(columns={'year': 'first_any'})

# --- check the class inference against the 2026 draft ------------------------
chk = []
for (nm, tk), cl in dclass.items():
    r = first[(first.nk == nm) & (first.tk == tk)]
    if len(r):
        chk.append({'schoolClass': cl, 'first_yr': int(r.first_yr.iloc[0])})
C = pd.DataFrame(chk)
if len(C):
    print(f'\n=== CLASS INFERENCE CHECK, 2026 DRAFTEES (n={len(C)}) ===')
    print('first season in this data, by the class the league published\n')
    t = (C.groupby('schoolClass').first_yr
           .value_counts().unstack(fill_value=0).sort_index())
    print(t.to_string())
    jr = C[C.schoolClass.str.contains('JR', na=False)]
    if len(jr):
        print(f"\njuniors first appearing in 2024: "
              f"{100*(jr.first_yr == 2024).mean():.0f}% "
              f"(the expected pattern for a true junior)")

# --- the 2027 eligible pool -------------------------------------------------
MIN_PA = 150
Y = P[(P.year == 2026) & (P.pa >= MIN_PA)].copy()
print(f'\n2026 hitters with {MIN_PA}+ PA: {len(Y):,}')
Y = Y.merge(first, on=['nk', 'tk'], how='left').merge(first_any, on='nk', how='left')
Y['first_yr'] = Y.first_yr.fillna(Y.first_any).fillna(2026)

Y['was_drafted'] = Y.nk.isin({x for x in drafted if isinstance(x, str)})
print(f'  already drafted 2023-2026: {int(Y.was_drafted.sum()):,}')
Y = Y[~Y.was_drafted]

# first season 2026 means a 2026 freshman, who is not eligible until 2028
Y['inferred'] = np.where(Y.first_yr >= 2026, 'freshman in 2026',
                 np.where(Y.first_yr == 2025, 'sophomore in 2026',
                 np.where(Y.first_yr == 2024, 'junior in 2026', 'senior or older')))
print('\ninferred standing after the 2026 season:')
print(Y.inferred.value_counts().to_string())

E = Y[Y.first_yr <= 2025].copy()
print(f'\nstill in school, likely eligible in 2027 or 2028: {len(E):,}')

# --- schedule strength ------------------------------------------------------
S = pd.read_parquet('/root/cht2/work/team_sos_recent.parquet')
S = S[S.year == 2026][['team_k', 'SOS']].rename(columns={'team_k': 'tk'})
S['sos_pct'] = S.SOS.rank(pct=True)
E = E.merge(S, on='tk', how='left')
print(f'schedule strength matched: {E.sos_pct.notna().mean():.1%}')
E = E.dropna(subset=['sos_pct', 'obp', 'slg', 'iso', 'bb_pct', 'k_pct'])
print(f'complete rows: {len(E):,}')

# --- project ----------------------------------------------------------------
LG = pd.read_parquet('/root/cht2/work/college_league.parquet')
l26 = LG[LG.year == 2026].iloc[0]
E['col_off'] = 100 * (E.obp / l26.lg_obp + E.slg / l26.lg_slg - 1)

EQ = pd.read_csv('/root/cht2/rport/data/translation_equations.csv')
IX = pd.read_csv('/root/cht2/rport/data/index_equations.csv')

def proj(trait, lv, x, sos):
    r = EQ[(EQ.trait == trait) & (EQ.level == lv)].iloc[0]
    v = r.intercept + r.college_coef * x
    if bool(r.schedule_adjusted):
        v = v + r.sos_coef * sos
    return v

ix = IX[IX.level == 'AA'].iloc[0]
E['p_index'] = ix.intercept + ix.college_coef * E.col_off + ix.sos_coef * E.sos_pct
E['p_iso'] = proj('ISO', 'AA', E.iso, E.sos_pct)
E['p_k']   = proj('K%',  'AA', E.k_pct, E.sos_pct)
E['p_obp'] = proj('OBP', 'AA', E.obp, E.sos_pct)
E['p_bb']  = proj('BB%', 'AA', E.bb_pct, E.sos_pct)

# percentile of the projection against hitters who actually reached Double-A
AAD = pd.read_csv('/root/cht2/rport/data/aa_index_dist.csv').off.values
E['index_pctile'] = [float((AAD < v).mean() * 100) for v in E.p_index]

E = E.sort_values('p_index', ascending=False).reset_index(drop=True)
E['rank'] = np.arange(1, len(E) + 1)
n = len(E)
E['tier'] = pd.cut(E['rank'], bins=[0, 25, 75, 150, n], labels=['A', 'B', 'C', 'rest'],
                   include_lowest=True)

# contact flag, using the trait the study found carries the most signal
kmed = float(E.k_pct.median())
E['contact'] = np.where(E.k_pct <= np.percentile(E.k_pct, 25), 'plus',
               np.where(E.k_pct <= kmed, 'solid',
               np.where(E.k_pct <= np.percentile(E.k_pct, 75), 'fringe', 'risk')))
E['small_conf'] = E.sos_pct < 0.40
# hitters the equations like whose schedule gives them no help
E['sleeper'] = (E['rank'] <= 200) & (E.sos_pct < 0.35)

print('\n=== TOP 25 BY PROJECTED DOUBLE-A INDEX ===')
print(f"{'#':>3} {'player':<24}{'school':<22}{'PA':>5}{'OPS':>7}{'SOS':>6}"
      f"{'proj':>7}{'pct':>6}{'projK':>7}")
for r in E.head(25).itertuples():
    print(f"{r.rank:>3} {r.name[:23]:<24}{r.team[:21]:<22}{int(r.pa):>5}"
          f"{r.obp + r.slg:>7.3f}{r.sos_pct:>6.2f}{r.p_index:>7.0f}"
          f"{r.index_pctile:>6.0f}{r.p_k:>7.1f}")

print('\n=== TIER SUMMARY ===')
print(f"{'tier':<6}{'n':>5}{'mean college OPS':>19}{'mean proj index':>18}{'mean proj K%':>15}")
for t in ['A', 'B', 'C', 'rest']:
    d = E[E.tier == t]
    if not len(d):
        continue
    print(f"{t:<6}{len(d):>5}{(d.obp + d.slg).mean():>19.3f}"
          f"{d.p_index.mean():>18.1f}{d.p_k.mean():>15.1f}")

gap = E[E.tier == 'A'].p_index.mean() - E[E.tier == 'rest'].p_index.mean()
sd = float(IX[IX.level == 'AA'].rmse.iloc[0])
se_a = sd / np.sqrt(len(E[E.tier == 'A'])); se_d = sd / np.sqrt(50)
se = float(np.sqrt(se_a ** 2 + se_d ** 2))
print(f"\nprojected tier A minus the rest: {gap:.1f} index points")
print(f"residual SD {sd:.0f}, standard error on that difference {se:.1f}")
print(f"so the test can detect the gap if it is real: {gap/se:.1f} standard errors")

print('\n=== HITTERS THE EQUATIONS LIKE AGAINST A WEAK SCHEDULE ===')
print('projected inside the top 200 while facing a bottom third slate. the')
print('schedule penalty is already applied, so these are net of it.\n')
print(f"{'#':>4} {'player':<24}{'school':<22}{'SOS':>6}{'proj':>7}{'projK':>7}")
for r in E[E.sleeper].head(12).itertuples():
    print(f"{r.rank:>4} {r.name[:23]:<24}{r.team[:21]:<22}{r.sos_pct:>6.2f}"
          f"{r.p_index:>7.0f}{r.p_k:>7.1f}")

out = E[['rank', 'tier', 'name', 'team', 'pa', 'obp', 'slg', 'iso', 'bb_pct',
         'k_pct', 'sos_pct', 'col_off', 'p_index', 'index_pctile', 'p_iso',
         'p_k', 'p_obp', 'p_bb', 'contact', 'small_conf', 'sleeper',
         'inferred']].copy()
out['as_of'] = '2026-09-10'
out.round(4).to_csv('/root/cht2/rport/data/watchlist_2027.csv', index=False)

meta = {'as_of': '2026-09-10', 'pool': int(len(E)), 'min_pa': MIN_PA,
        'n_sleeper': int(E.sleeper.sum()),
        'class_check_n': int(len(C)),
        'class_check_acc': round(float((jr.first_yr == 2024).mean()), 3) if len(C) and len(jr) else None,
        'resid_sd': sd, 'tier_gap': round(float(gap), 1), 'tier_se': round(se, 1),
        'aa_index_sd': float(pd.read_csv('/root/cht2/rport/data/aa_index_dist.csv').off.std()),
        'tiers': [{'tier': t, 'n': int((E.tier == t).sum()),
                   'mean_proj': round(float(E[E.tier == t].p_index.mean()), 1),
                   'mean_projk': round(float(E[E.tier == t].p_k.mean()), 1)}
                  for t in ['A', 'B', 'C', 'rest']]}
json.dump(meta, open('/root/cht2/out/watchlist_2027.json', 'w'), indent=1)
print('\nwritten: data/watchlist_2027.csv, out/watchlist_2027.json')
