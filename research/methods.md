# Methods and results

The full record of how the study was built and what it found. The study page
(`docs/index.html`) is the polished version. This is the working version, with the
numbers, the files they come from, and the reasoning behind the choices.

## The question

Which college hitting traits translate to professional offense, and by how much.

The reframe that mattered: early versions measured **player success**, which is
saturated with selection. The current version measures **trait translation**, which
only requires that the hitter played.

## Sample and target

Eight mature draft classes: 2012 to 2015, 2017, 2018, 2021 and 2022.
**1,714 drafted college hitters.** 2016 is excluded because neither a season file nor
play-by-play exists for it.

A hitter's line at a level is his **complete record at that level**, with a 150 PA
minimum on the career total, not his first season there. Switching from first season
to full record lifted the MLB isolated power correlation from .187 to .422.

Reaching each level: A 904, A+ 958, AA 765, AAA 464, MLB 196.

---

## 1. The translator

`pro = intercept + slope x college [+ schedule term]`

Files: `report/data/translation_equations.csv`, `report/translate.R`, and the live
calculator on the study page.

**Retention at Double-A** (the slope): K% 0.750, BB% 0.303, OBP 0.236, ISO 0.221.

**Validation.** Leave one class out, 20 trait-by-level pairs. Every equation is fit on
seven classes and graded on the eighth. Worst error inflation **1.03** (OBP at MLB,
1.028), median 1.01. Double-A power calibration slope **0.866**, so extreme
projections should be pulled toward the middle.

**Skill score** (error removed against guessing the league average, out of sample):

| Trait | A | AA | MLB |
|---|---|---|---|
| K% | 26.1 | 21.0 | 14.3 |
| BB% | 11.4 | 8.3 | 6.1 |
| ISO | 10.7 | 6.6 | 5.2 |
| OBP | 4.1 | 4.1 | **-0.3** |

**Signal ceiling.** Reliability is estimated analytically from each hitter's own
denominators. The maximum attainable correlation is the square root of reliability.
Share of the ceiling captured at Double-A: K% 63%, BB% 44%, ISO 41%, OBP 35%.

### The attenuation decomposition

`pipeline/attenuation.py` writes `report/data/attenuation.csv`.

The ceiling work only corrects for sampling noise in the **professional** line. A
college season is also short. `reliability.csv` measures how well each college rate
repeats: ISO .553, K% .641, BB% .461, **OBP .355** (OBP needs 449 PA to stabilize
against the roughly 250 a hitter gets).

`r_observed = r_talent x sqrt(rel_college) x sqrt(rel_pro)`

Undoing the college half splits the missing signal into a gap better measurement
closes and a gap it never will. At Double-A:

| Trait | Missing | Measurement error | Absent from the box score |
|---|---|---|---|
| Power | 59% | 14 | 45 |
| On-base | 65% | 24 | 41 |
| Walk rate | 56% | 21 | 35 |
| Contact | 37% | 16 | 21 |

A perfect college power measure would reach 55% of the ceiling rather than 41%.

This changes the diagnosis, not the projections. The equations and error bands are
unchanged, because a hitter's actual college line is what a draft room has. It also
sizes what better measurement is worth before anyone pays for it.

### The offensive index

`index = 100 x (OBP/lgOBP + SLG/lgSLG - 1)`, computed the same way on both sides.

Double-A equation: slope 0.259, intercept 55.4, residual SD 25.0, correlation 0.327,
inflation 1.003, skill 5.6%.

---

## 2. What draft position adds

Translator residuals regressed on draft slot. Early picks out-hit their own college
power line.

- All controls together: **-0.0043 ISO per 100 picks, p < 0.0001**.
- Picks 1 to 20 beat projection by +0.023 ISO.
- **7 of 8 classes** show the same sign.
- Bonus over slot is not significant.

Standardized to a common scale: **ISO -0.089 (p < 0.0001)**, OBP -0.060 (p = 0.0071),
BB% +0.024 (p = 0.28), K% -0.023 (p = 0.30). The published claim: largest in power, a
smaller same-direction effect on on-base, nothing on walk or strikeout rate.

### The Statcast mechanism check

`pipeline/savant_mechanism.py`. Entirely public data.

The study sizes the gap: 45% of the attainable power signal at Double-A is not in the
box score. This names what that information is. The translator's residual is exactly
what the college line failed to predict, and exit velocity is a direct physical
measurement, so comparing the two identifies the missing signal.

Pulled from Baseball Savant: the Statcast leaderboard 2015 to 2026 (7,602
hitter-seasons, 1,956 hitters) and bat tracking 2023 to 2026 (868 hitter-seasons, 388
hitters). Collapsed to one row per hitter, weighted by batted balls.

A minor-league residual and a career MLB exit velocity are different measurements on
different populations, so the correlation is not mechanical.

| Level | n | Avg EV | Hard-hit% | Barrel% |
|---|---|---|---|---|
| A | 158 | +0.307 | +0.321 | +0.280 |
| A+ | 237 | +0.239 | +0.275 | +0.306 |
| AA | 277 | +0.281 | +0.263 | +0.304 |
| AAA | 270 | +0.397 | +0.461 | +0.410 |

**The headline: exit velocity absorbs draft position.** At Double-A, on the 277
hitters carrying both:

| Specification | R squared | Draft position | Exit velocity |
|---|---|---|---|
| Draft position and age | 0.034 | p = 0.088 | |
| Later exit velocity and age | 0.098 | | p = 2.9e-06 |
| **Both together** | **0.102** | **p = 0.28** | **p = 7.4e-06** |

Entered together, the physical measurement holds and the draft slot does not. A
meaningful share of what draft order carries is bat-to-ball quality.

Three limits, all stated on the page:

1. **Diagnosis, not projection.** EV is measured in the majors, after the fact.
2. **Survivors only.** Statcast exists only for hitters who reached the majors, so the
   Double-A comparison runs on 277 of 765. Draft position is weaker here than in the
   full sample for that reason, not because the main result failed.
3. **Bat speed is thin.** Bat tracking starts in 2023, so only 72 hitters at Double-A
   carry it.

**Numbers deliberately not published.** At the MLB level the residual and EV correlate
at +0.580, barrel at +0.720, and R squared jumps from 0.019 to 0.367. Those are partly
definitional, because MLB isolated power and MLB exit velocity come from the same
batted balls. Only the minor-league rows are reported.

### Opportunity versus talent

`pipeline/opportunity.py`.

A self-audit first. The main panel carries a 500 PA floor, keeping 1,187 of 1,714
drafted hitters. That is right for measuring translation and wrong for measuring a hit
rate, and the two get quoted as if they came from the same place. This analysis runs on
the full drafted set.

**Runway by round:**

| Round | Hitters | Median pro PA | % under 500 | % reaching AA | Naive hit rate |
|---|---|---|---|---|---|
| 1-2 | 136 | 2,086 | 2.2 | 95.6 | 56.6% |
| 3-5 | 176 | 1,718 | 1.1 | 92.0 | 34.1% |
| 6-10 | 330 | 1,138 | 18.2 | 67.3 | 16.7% |
| 11-20 | 507 | 867 | 28.6 | 52.3 | 12.8% |
| 21+ | 565 | 426 | 56.1 | 33.1 | 5.7% |

**Draft position buys runway.** Change in career pro PA, 50th pick to 150th:

| Specification | n | Effect | p |
|---|---|---|---|
| Draft position alone | 1,714 | -46.6% | 2.9e-73 |
| + draft age | 1,714 | -43.5% | 3.2e-57 |
| + college line | 1,679 | -38.2% | 8.2e-36 |
| **+ how he actually hit as a pro** | 948 | **-9.5%** | 3e-06 |

Holding the college line and actual professional performance constant, the 150th pick
still gets about 10% fewer plate appearances.

**What that does to a hit rate** (500 PA runway):

| Group | Drafted | Given 500+ PA | Naive | Among tested |
|---|---|---|---|---|
| Rounds 1-5 | 312 | 307 | 43.9% | 44.6% |
| Rounds 6-15 | 601 | 494 | 16.1% | 19.6% |
| **Rounds 16+** | 801 | 386 | **6.9%** | **14.2%** |
| All | 1,714 | 1,187 | 16.9% | 24.3% |

The late-round hit rate roughly doubles. The early rounds barely move because they all
get the runway. So the headline early-versus-late gap is substantially a sorting
artifact. A club comparing its own late-round hit rate to its early-round hit rate
without this correction is measuring its promotion policy and calling it scouting.

Two caveats on the page. It does not say late-round hitters are as good. And it does
not establish misallocation, since clubs know things about bonus commitments and
roster spots that are not in this data.

---

## 3. College line versus the first professional look

`pipeline/update_test.py`.

**The college line keeps roughly a quarter to a third of the combined weight once a
full-season pro record exists, and never goes to zero.** Both inputs together beat
either alone in all eight trait-by-transition pairs. Practical rule: about 1/3
college, 2/3 pro.

---

## 4. The 2027 watchlist

`pipeline/watchlist27.py` writes `report/data/watchlist_2027.csv`, `as_of` 2026-09-10.

**1,213 hitters.** Tiers: A 25 (mean projected index 111.6), B 50 (104.9), C 75 (100.4),
the rest 1,063 (86.4).

**Quartile back test.** The same tiering on classes with known outcomes: **7 of 7** had
the projected top quartile ahead at Double-A. Pooled 115.4 against 96.0 (n = 171 and
176, p = 1.1e-11).

### The watchlist back test

The forward list cannot be graded until July 2027. The **procedure** can be graded now.
For each of the 2023 to 2026 drafts the list was rebuilt from the prior college season
alone, using exactly what `watchlist27.py` uses: 150 PA minimum, hitters not already
drafted, a first-appearance eligibility screen, the same schedule adjustment, the same
Double-A index equation, and the same tier cuts at 25, 75 and 150. Then checkpoint one
of the published grading rule was applied as written.

| Target draft | Listed drafted | Rest drafted | Odds ratio | p | Tier vs pick |
|---|---|---|---|---|---|
| 2023 | 28.7% | 5.9% | 6.41 | 1.5e-15 | +0.274 |
| 2024 | 24.7% | 5.4% | 5.71 | 7.5e-13 | +0.325 |
| 2025 | 19.3% | 5.1% | 4.43 | 1.2e-08 | +0.264 |
| 2026 | 17.3% | 5.2% | 3.85 | 5.6e-07 | +0.393 |

Pooled on counts: listed **135 of 600 = 22.5%** against **299 of 5,543 = 5.4%**, odds
ratio **5.09**, p = 9.6e-39. 4 of 4 classes have the list ahead, and 4 of 4 are
significant on their own.

Pooled by tier, monotone in both rate and timing: A 35.0% (median pick 61), B 21.0%
(155), C 19.3% (194), not listed 5.4% (266).

**The honest framing, which is on the page.** This is retrospective, not a prediction.
It was built with the outcome known. What keeps it informative is that nothing was
chosen after looking: the equation was fit on 2012 to 2022, all four target classes sit
outside it, and the procedure, tier cuts and grading rule were fixed first. It scores
**agreement with the industry, not correctness**. Clubs have the body, the swing, the
medicals and signability. Checkpoint two is untouched by this.

### The grading rule, fixed in advance

Do not change it.

- **Checkpoint one, July 2027.** Rank correlation between tier and draft selection. The
  back test sets the bar at +0.26 to +0.39, so a pass means repeating that rather than
  clearing zero.
- **Checkpoint two, around 2031.** Projected versus actual correlation (benchmark
  0.33), top minus bottom quartile (about 19 points), realized inflation (threshold
  1.15).

**Stated weaknesses:** eligibility is inferred (class inference is only about 43%
accurate), there is no age for undrafted players, 2026 schedule strength is
reconstructed, and the list orders bats only.

---

## Other results that held up

**Schedule strength affects contact and on-base, and decays with level.** K% and OBP
are significant below Triple-A, nothing at Triple-A, and BB% never. A top-third slate
is worth about 1.9 points of college K% and **52 points of college OBP**. ISO only
matters at A-ball. **Do not discount power for conference.**

**The competition adjustment** (`pipeline/competition_adjust.py`). Regressing college
offense on schedule strength across the college panel returns a positive coefficient,
as if a harder slate raised a hitter's line. It does not. Better programs play tougher
schedules and recruit better hitters, so that coefficient is mostly talent. The fix is
to anchor on professional outcomes: the index equations already carry a schedule term,
so `b_schedule / b_college` converts it to college units.

| Level | b_college | b_schedule | College index points, full schedule range |
|---|---|---|---|
| A | 0.2124 | 10.59 | 49.9 |
| A+ | 0.2702 | 13.54 | 50.1 |
| **AA** | 0.2595 | 13.61 | **52.4** |
| AAA | 0.1960 | 4.98 | 25.4 |

About 13 index points per quartile of schedule at Double-A. Held-out index skill rose
from 9.50% to 10.88%.

**College OBP does not stabilize in-season.** K% 0.641 (138 PA), ISO 0.553 (200), BB%
0.461 (289), OBP 0.355 (**449**). A college hitter gets about 250 PA a year.

**When a spring line becomes worth reacting to** (`pipeline/stabilise_curve.py`).
`reliability(n) = n / (n + n0)`, with n0 the published stabilization point. A regular
gets about 16.7 PA a week.

| Trait | Early March (67 PA) | Early April (134 PA) | End of season (250 PA) |
|---|---|---|---|
| Strikeout rate | 0.33 | 0.49 | 0.64 |
| Isolated power | 0.25 | 0.40 | 0.56 |
| Walk rate | 0.19 | 0.32 | 0.46 |
| On-base | 0.13 | 0.23 | 0.36 |

Contact is the only trait worth reacting to in April, and even it is barely half real.
The analytic route returns n0 of about 45 PA for strikeout rate against the published
138. It is too optimistic because roughly 23 to 25% of between-hitter variance in
college is team-season environment, not talent. The curve uses the split-half numbers.

**College-to-pro costs 9 to 25% more than a routine promotion within the minors.**

**Strikeout rate predicts opportunity, not production.** A collider artifact was
corrected here.

## Tests that returned nothing

- Multi-season college trajectory.
- Reliability-weighted shrinkage.
- College park factors.
- Play-by-play contact detail.
- Competition effects beyond draft position.
- Trait-persistence ranking. The raw ranking was a measurement-noise ranking. Corrected
  for reliability, all four traits persist at 0.70 to 0.89.
- A richer four-trait translator. 2.6% gain, rejected as not worth the opacity.
- The old first-season target definition.
- **Pre-draft board rank** (`pipeline/rank_vs_pick.py`). n = 342 across three classes,
  correlated 0.863 with pick, and BB% came out significant with the wrong sign.
  Directionally consistent with the draft-position result, not independent
  confirmation. Revisit when the 2023 to 2025 classes mature.
- **The false-positive-as-competition hypothesis.** Among top-quartile college bats,
  the ones landing below the Double-A median faced a mean schedule of .684 against .703
  for the ones who did not, p = 0.61. The failures were not on soft schedules.

## Multiple testing and the placebo

`pipeline/multiplicity.py`. 51 tests in the census, 30 survive Benjamini-Hochberg.
A 1,000-run permutation placebo on the headline draft-position result: 0 of 1,000
shuffles reach the observed effect, which sits 4.3 SD out.
