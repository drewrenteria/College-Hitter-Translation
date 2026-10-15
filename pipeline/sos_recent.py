"""Schedule strength for seasons after the schedule files stop.

The NCAA schedule dumps this project used run through 2023. The box score files
run through 2026. A box score carries both team names and both run totals, which
is everything the RPI formula needs, so the schedule can be rebuilt from the box
scores instead.

The method is the one already in use: NCAA RPI is 0.25*WP + 0.50*OWP + 0.25*OOWP
with location weighted records, a road win counting 1.3 and a home win 0.7.
SOS is the opposition part, (2*OWP + OOWP)/3.

Before trusting the rebuilt seasons, the same reconstruction is run on 2021,
2022 and 2023, where the original schedule files also exist, and the two are
compared. If they agree the later seasons can be used.
"""
import pandas as pd, numpy as np, glob, re, unicodedata, os
from collections import defaultdict

def tkey(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = s.replace('&', 'and').replace('.', '').replace("'", '').replace('-', ' ')
    s = re.sub(r'\b(university|univ|of|the|college)\b', ' ', s)
    s = re.sub(r'\bst\b', 'state', s)
    return ' '.join(s.split())

def games_from_box(year):
    p = f'/tmp/bdata/ncaa/team_stats/parquet/ncaa_baseball_team_stats_{year}.parquet'
    if not os.path.exists(p):
        return None
    d = pd.read_parquet(p, columns=['contest_id', 'stat', 'period', 'away_team',
                                    'away_value', 'home_team', 'home_value'])
    d = d[(d.stat == 'R') & (d.period == 'total')]
    d = d.dropna(subset=['home_team', 'away_team'])
    d['hs'] = pd.to_numeric(d.home_value, errors='coerce')
    d['ascore'] = pd.to_numeric(d.away_value, errors='coerce')
    d = d.dropna(subset=['hs', 'ascore'])
    d = d[d['hs'] != d['ascore']]
    d = d.drop_duplicates(subset='contest_id')
    return d[['home_team', 'away_team', 'hs', 'ascore']].reset_index(drop=True)

def rpi(g):
    """g: home_team, away_team, hs, ascore. Per-team WP, OWP, OOWP, RPI, SOS."""
    hw, hl = defaultdict(float), defaultdict(float)
    aw, al = defaultdict(float), defaultdict(float)
    raw = defaultdict(list)          # opponent list, unweighted, for OWP
    for h, a, hs, asc in g.itertuples(index=False):
        h, a = tkey(h), tkey(a)
        if not h or not a or h == a:
            continue
        if hs > asc:
            hw[h] += 0.7; al[a] += 0.7
        else:
            hl[h] += 1.3; aw[a] += 1.3
        raw[h].append((a, 1 if hs > asc else 0))
        raw[a].append((h, 1 if asc > hs else 0))
    teams = sorted(set(list(hw) + list(hl) + list(aw) + list(al)))
    # weighted win percentage
    wp = {}
    for t in teams:
        w = hw[t] + aw[t]; l = hl[t] + al[t]
        wp[t] = w / (w + l) if (w + l) > 0 else np.nan
    # opponents win percentage, games against the rated team removed, unweighted
    tot = {t: (sum(x[1] for x in raw[t]), len(raw[t])) for t in teams}
    owp = {}
    for t in teams:
        vals = []
        for opp, res in raw[t]:
            w, n = tot.get(opp, (0, 0))
            w2 = w - (1 - res); n2 = n - 1        # remove this meeting
            if n2 > 0:
                vals.append(w2 / n2)
        owp[t] = float(np.mean(vals)) if vals else np.nan
    oowp = {}
    for t in teams:
        vals = [owp.get(opp) for opp, _ in raw[t] if not pd.isna(owp.get(opp, np.nan))]
        oowp[t] = float(np.mean(vals)) if vals else np.nan
    out = pd.DataFrame({'team_k': teams})
    out['games'] = [len(raw[t]) for t in teams]
    out['WP'] = [wp[t] for t in teams]
    out['OWP'] = [owp[t] for t in teams]
    out['OOWP'] = [oowp[t] for t in teams]
    out['RPI'] = 0.25 * out.WP + 0.50 * out.OWP + 0.25 * out.OOWP
    out['SOS'] = (2 * out.OWP + out.OOWP) / 3
    return out

# --- validate the reconstruction against the seasons that have both ----------
OLD = pd.read_parquet('/root/cht2/work/team_sos.parquet')
print('=== DOES THE BOX SCORE REBUILD MATCH THE SCHEDULE FILES? ===')
print(f"{'year':<7}{'teams':>7}{'RPI r':>9}{'SOS r':>9}{'median WP':>12}")
for y in [2021, 2022, 2023]:
    g = games_from_box(y)
    if g is None or len(g) < 5000:
        print(f'  {y}: no box scores'); continue
    n = rpi(g); n['year'] = y
    o = OLD[OLD.year == y][['team_k', 'RPI', 'SOS']]
    m = n.merge(o, on='team_k', suffixes=('_new', '_old')).dropna()
    print(f"{y:<7}{len(m):>7}{m.RPI_new.corr(m.RPI_old):>9.3f}"
          f"{m.SOS_new.corr(m.SOS_old):>9.3f}{n.WP.median():>12.3f}")

# --- build the seasons the schedule files do not cover -----------------------
rows = []
for y in [2024, 2025, 2026]:
    g = games_from_box(y)
    if g is None:
        continue
    n = rpi(g); n['year'] = y
    n = n[n.games >= 20]
    rows.append(n)
    print(f'\n{y}: {len(n)} teams, median WP {n.WP.median():.3f}, '
          f'RPI p10 {n.RPI.quantile(.10):.3f} p90 {n.RPI.quantile(.90):.3f}')
    top = n.nlargest(8, 'SOS').team_k.tolist()
    print('  toughest schedules:', ', '.join(top))

if rows:
    N = pd.concat(rows, ignore_index=True)
    N.to_parquet('/root/cht2/work/team_sos_recent.parquet', index=False)
    print('\nwritten: work/team_sos_recent.parquet')
