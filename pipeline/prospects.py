"""The draft prospect lists, which carry the two things the watchlist was missing.

The published draft results only describe players who were selected. The prospect
endpoint on the MLB Stats API is a different list: every player the league had on
its draft board that year, drafted or not, roughly 2,300 to 3,100 names a season.

Two fields on it matter here.

  birthDate, on essentially every record. Draft age is one of the stronger
  separators in this study and the watchlist had none, because date of birth is
  not published for undrafted college players anywhere else.

  schoolClass, the class the league itself records. The watchlist had been
  inferring class from first appearance in the season files, which checked out
  against the 2026 draft only about half the time. This replaces a guess with a
  published field.

A third field is worth testing on its own. Every prospect carries a pre-draft
rank, which is a scouting opinion formed before any team acts on it. Draft
position mixes evaluation with signability and bonus pool strategy. Rank does
not, so it is a cleaner instrument for the question of what evaluators see.
"""
import pandas as pd, numpy as np, json, glob, os, re, unicodedata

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

rows = []
for p in sorted(glob.glob('/root/cht2/raw/prospects/*.json')):
    y = int(os.path.basename(p)[:4])
    d = json.load(open(p))
    for x in d.get('prospects', []):
        per = x.get('person') or {}
        sch = x.get('school') or {}
        rows.append({
            'year': y,
            'mlbam': per.get('id'),
            'name': per.get('fullName'),
            'nk': nkey(per.get('fullName')),
            'dob': per.get('birthDate'),
            'school': sch.get('name'),
            'tk': tkey(sch.get('name')),
            'school_class': sch.get('schoolClass'),
            'rank': x.get('rank'),
            'pick': x.get('pickNumber'),
            'is_drafted': bool(x.get('isDrafted')),
            'pos': (per.get('primaryPosition') or {}).get('abbreviation'),
            'bats': (per.get('batSide') or {}).get('code'),
            'height': per.get('height'),
            'weight': per.get('weight'),
        })
P = pd.DataFrame(rows)
P['dob'] = pd.to_datetime(P.dob, errors='coerce')
# draft age, measured at the July draft of that year
P['draft_age'] = ((pd.to_datetime(P.year.astype(str) + '-07-15') - P.dob)
                  .dt.days / 365.25).round(2)
P['is_college'] = P.school_class.astype(str).str.contains('4YR|JC|2YR', na=False)
P['is_4yr'] = P.school_class.astype(str).str.startswith('4YR')

print('=== PROSPECT LISTS PULLED ===')
print(P.groupby('year').agg(prospects=('nk', 'size'), drafted=('is_drafted', 'sum'),
                            four_year=('is_4yr', 'sum'),
                            has_dob=('dob', lambda s: s.notna().sum()),
                            has_rank=('rank', lambda s: (s > 0).sum())).to_string())

print('\n=== CLASS LABELS, FOUR YEAR COLLEGE, 2026 ===')
c = P[(P.year == 2026) & P.is_4yr]
print(c.school_class.value_counts().to_string())
print(f'\nmedian draft age by class:')
print(c.groupby('school_class').draft_age.median().round(2).to_string())

P.to_parquet('/root/cht2/work/prospects.parquet', index=False)
print(f'\nwritten: work/prospects.parquet  ({len(P):,} rows)')

# --- how many of the current watchlist can be matched? ----------------------
W = pd.read_csv('/root/cht2/rport/data/watchlist_2027.csv')
W['nk'] = W.name.map(nkey)
W['tk'] = W.team.map(tkey)
p26 = P[(P.year == 2026) & P.is_4yr][['nk', 'tk', 'school_class', 'draft_age',
                                      'rank', 'is_drafted', 'pos', 'bats',
                                      'height', 'weight', 'mlbam']]

m_both = W.merge(p26, on=['nk', 'tk'], how='left')
hit_both = m_both.school_class.notna().mean()
m_name = W.merge(p26.drop_duplicates('nk').drop(columns='tk'), on='nk', how='left')
hit_name = m_name.school_class.notna().mean()
print('\n=== CAN THE WATCHLIST BE MATCHED TO THE PROSPECT LIST? ===')
print(f'  matched on name and school: {hit_both:.1%}')
print(f'  matched on name alone:      {hit_name:.1%}')

M = m_both.copy()
fill = M.school_class.isna()
M.loc[fill, ['school_class', 'draft_age', 'rank', 'is_drafted', 'pos',
             'bats', 'height', 'weight', 'mlbam']] = \
    m_name.loc[fill, ['school_class', 'draft_age', 'rank', 'is_drafted', 'pos',
                      'bats', 'height', 'weight', 'mlbam']].values
print(f'  combined:                   {M.school_class.notna().mean():.1%}')

print('\n=== WHAT THE PUBLISHED CLASS SAYS ABOUT THE INFERRED ONE ===')
ok = M.dropna(subset=['school_class'])
print(pd.crosstab(ok.inferred, ok.school_class).to_string())

print('\n=== DRAFT AGE, NOW AVAILABLE ===')
a = M.draft_age.dropna()
print(f'  hitters with an age: {len(a):,} of {len(M):,}')
print(f'  p10 {a.quantile(.10):.1f}   median {a.median():.1f}   p90 {a.quantile(.90):.1f}')
M.to_parquet('/root/cht2/work/watchlist_enriched.parquet', index=False)
print('\nwritten: work/watchlist_enriched.parquet')
