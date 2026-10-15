"""How much of the missing signal is absent information, and how much is a noisy ruler?

The signal-ceiling work in this study accounts for sampling noise in the
PROFESSIONAL line: a hitter's pro record is finite, so part of it is coin flips,
which caps how well any predictor could correlate with it.

It does not account for sampling noise on the COLLEGE side. A college season is
about 250 plate appearances, and the study's own in-season stabilisation work
shows the college measures are far from perfectly reliable at that length.

So the observed correlation is attenuated twice, once by each side:

    r_observed = r_talent x sqrt(reliability_college) x sqrt(reliability_pro)

Undoing the college half separates two very different claims. One is that the
information is not in a box score at all, which no amount of measurement fixes.
The other is that the information is there and the ruler is short, which better
measurement does fix. The study has been reporting them as one number.
"""
import pandas as pd, numpy as np

OUT = '/root/cht2/rport/data'
S = pd.read_csv(f'{OUT}/signal_share.csv')
R = pd.read_csv(f'{OUT}/reliability.csv')

# reliability.csv labels the traits in words; map to the study's codes
LAB = {'Isolated power': 'ISO', 'Strikeout rate': 'K%',
       'Walk rate': 'BB%', 'On-base': 'OBP'}
R['trait'] = R.trait.map(LAB)
rel_col = dict(zip(R.trait, R.repeats_at))
pa_stab = dict(zip(R.trait, R.pa_to_stabilise))

rows = []
for _, r in S.iterrows():
    rc = rel_col.get(r.trait)
    if rc is None or not np.isfinite(r.corr_oos):
        continue
    # r_observed = r_talent * sqrt(rel_college) * sqrt(rel_pro)
    r_talent = r.corr_oos / (np.sqrt(rc) * np.sqrt(r.reliability))
    # what a PERFECT college measure of the same trait would correlate with the
    # observed pro line: the pro-side ceiling still applies, the college one does not
    r_perfect = r_talent * np.sqrt(r.reliability)
    rows.append({
        'trait': r.trait, 'level': r.level, 'n': int(r.n),
        'pa_to_stabilise': pa_stab[r.trait],
        'rel_college': round(rc, 3),
        'rel_pro': round(r.reliability, 3),
        'ceiling': round(r.ceiling, 3),
        'corr_oos': round(r.corr_oos, 3),
        'corr_perfect_college': round(r_perfect, 3),
        'r_talent': round(min(r_talent, 1.0), 3),
        'share_now': round(100 * r.corr_oos / r.ceiling, 1),
        'share_perfect': round(100 * min(r_perfect / r.ceiling, 1.0), 1),
    })

A = pd.DataFrame(rows)
A['gap_total'] = (100 - A.share_now).round(1)          # the study's "missing" figure
A['gap_measurement'] = (A.share_perfect - A.share_now).round(1)
A['gap_information'] = (100 - A.share_perfect).round(1)
A.to_csv(f'{OUT}/attenuation.csv', index=False)

print("=== TWO SOURCES OF LOSS, NOT ONE ===")
print("share of the knowable signal the college line reaches, and what it would")
print("reach if the college measure itself carried no sampling noise.\n")
print(f"{'trait':<6}{'level':<6}{'college rel':>12}{'now':>8}{'if perfect':>12}"
      f"{'noisy ruler':>13}{'absent info':>13}")
for lv in ['A', 'AA', 'MLB']:
    for tr in ['K%', 'BB%', 'ISO', 'OBP']:
        s = A[(A.trait == tr) & (A.level == lv)]
        if not len(s): continue
        x = s.iloc[0]
        print(f"{tr:<6}{lv:<6}{x.rel_college:>12.3f}{x.share_now:>7.1f}%"
              f"{x.share_perfect:>11.1f}%{x.gap_measurement:>12.1f}%{x.gap_information:>12.1f}%")
    print()

print("=== THE HEADLINE, RESTATED ===")
i = A[(A.trait == 'ISO') & (A.level == 'AA')].iloc[0]
o = A[(A.trait == 'OBP') & (A.level == 'AA')].iloc[0]
print(f"POWER at Double-A: {i.gap_total:.0f}% of the knowable signal is missing.")
print(f"  {i.gap_measurement:.0f} points are a noisy ruler. A college season of isolated power")
print(f"  repeats at only {i.rel_college:.3f}, so part of the gap is measurement, not absence.")
print(f"  {i.gap_information:.0f} points are information a box score genuinely does not carry.")
print(f"\nON-BASE at Double-A: {o.gap_total:.0f}% missing, but college on-base repeats at only")
print(f"  {o.rel_college:.3f} and needs {o.pa_to_stabilise:.0f} plate appearances to stabilise, more than")
print(f"  a college hitter gets in a season. {o.gap_measurement:.0f} of those points are the ruler.")
print(f"\nwritten: data/attenuation.csv")
