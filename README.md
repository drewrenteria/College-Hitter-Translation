# College Hitter Translation

Which college hitting traits carry over to professional offense, and by how much.

Built on public data only: 1,714 drafted college hitters from eight mature draft classes
(2012 to 2015, 2017, 2018, 2021, 2022), followed through every level from Single-A to the
majors.

**[Open the study &rarr;](https://drewrenteria.github.io/college-hitter-translation/)**

Six tabs: findings, the 2027 watchlist, the translator with a working calculator,
evaluation, validation, and an appendix. One self-contained page, no install, no
account. It is also committed here as [`docs/index.html`](docs/index.html) and rebuilds
from [`report/study.Rmd`](report/study.Rmd).

[![The study page, Findings tab](screenshots/01-findings.png)](https://drewrenteria.github.io/college-hitter-translation/)
*The Findings tab. Each headline result was validated on draft classes the equations never saw.*

---

## Summary

**Contact travels. Almost nothing else does.** At Double-A, a hitter keeps about 75% of
his college strikeout rate relative to the league, but only 30% of his walk rate and
roughly 22 to 24% of his power and on-base.

**The college line cannot see most of what is missing in power.** About 59% of the
attainable power signal at Double-A is not in the box score. A short college season
accounts for 14 points of that. The other 45 points are information a stat line never
carries.

**Draft position picks up part of that gap, and it looks like contact quality.** Early
picks out-hit their own college power line, in 7 of 8 draft classes. On public Statcast
data, exit velocity absorbs the draft-position effect when both are in the model.

**Schedule strength matters for contact and on-base, not power.** A top-third schedule is
worth about 52 points of college OBP. Power carries no schedule effect above A-ball, and
the A-ball effect looks like assignment rather than performance.

**Published hit rates mix scouting with opportunity.** Holding college and professional
performance constant, the 150th pick still gets about 10% fewer career plate appearances
than the 50th. Comparing hitters on equal runway roughly doubles the late-round hit rate.

## Takeaways

- **Trust college strikeout rate.** It keeps three quarters of its edge at Double-A.
- **Discount college on-base and power hard.** A 70-point college on-base gap is worth
  about 17 points at Double-A.
- **Adjust contact and on-base for schedule below Triple-A. Do not adjust power for
  conference above A-ball.**
- **Treat the equations as a population tool.** The slopes are well estimated, but an
  individual projection is noisy. Shrink extreme projections about 13% toward the mean.
- **Keep the college record at about one third of the weight once a full pro season
  exists.** Don't throw it out, and don't weight it equally.
- **Compare late-round hit rates on equal runway.** Otherwise the comparison measures
  promotion policy, not scouting.

## The translator

Type in a college line and the schedule it came against, and the page returns the line
that profile has historically produced at each level, with the expected miss on an
individual hitter. The equations are also in
[`report/translate.R`](report/translate.R) and
[`report/data/translation_equations.csv`](report/data/translation_equations.csv).

![The translator calculator](screenshots/02-translator.png)
*The live calculator on the translator tab. The last column is the expected miss on one hitter.*

## The 2027 watchlist

A dated, frozen list of 1,213 college hitters eligible for the 2027 draft, ranked by
projected Double-A offense and split into tiers (A 25, B 50, C 75). It was fixed on
**2026-09-10** with a grading rule written down in advance. The full list is
[`report/data/watchlist_2027.csv`](report/data/watchlist_2027.csv).

![The 2027 watchlist](screenshots/03-watchlist.png)
*The watchlist tab: tier summary and the top of the list, dated before any of these hitters were drafted.*

- **Checkpoint one, July 2027.** Rank correlation between tier and draft selection.
- **Checkpoint two, around 2031.** Projected versus actual Double-A offense.

The same procedure, rebuilt for the 2023 to 2026 drafts, put listed hitters in the draft
at 22.5% against 5.4% for everyone else (odds ratio 5.09, 4 of 4 classes). That measures
agreement with the industry, not correctness. Checkpoint two is the real test.

The list will not be changed after the fact.

## Check the numbers

```
cd report
Rscript verify_findings.R
```

Base R, no packages. Rebuilds the headline results from the flat files in
`report/data/`: the translation equations, held-out class validation, calibration, the
draft-position result, the college-versus-pro weighting rule, the 7-of-7 tier
separation check, the attenuation decomposition, the Statcast check, the schedule
adjustment, the in-season reliability curve and the runway analysis. It also re-derives
the watchlist back test from the published counts. If a number there does not match the
page, the page is wrong.

## What is in this repo

| Folder | Contents |
|---|---|
| `docs/` | The study page as published |
| `report/` | Study source (`study.Rmd`), the translator (`translate.R`), the verifier, and the data behind every table and figure |
| `pipeline/` | Analysis scripts, in run order below |
| `research/` | Methods and results in full, data sources, build notes, next steps |
| `screenshots/` | The images in this README |

Pipeline run order: `rebuild_v3` → `ceiling` → `update_test` → `export_v3` → `offindex`
→ `sos_recent` → `watchlist27` → `multiplicity` → `attenuation` → `savant_mechanism` →
`competition_adjust` → `stabilise_curve` → `opportunity`. `prospects` and
`rank_vs_pick` are side analyses.

## What is not here yet

The original working environment was lost in October 2026. The source here was rebuilt
in December from a September 13 snapshot and the published page, so `report/study.Rmd`
now renders the page as published. Two gaps remain:

- **The raw data and the scripts that pulled it.** The pipeline scripts expect those
  pulls and still carry the original file paths, so they document the method but do not
  run end to end yet. Raw data will not be redistributed. The rebuilt pull scripts will
  fetch it from the original sources.
- **An independent rebuild of the watchlist back test.** Its summary tables are in
  `report/data/`, and `verify_findings.R` re-derives the rates and the odds ratio from
  those counts. That catches a transcription error between the pipeline and the page. It
  does not recompute the back test from the draft records.

See [`research/next-steps.md`](research/next-steps.md).

## Data sources

- College batting: octonion (2012 to 2015), baseballr-data play-by-play (2017),
  ryansalsbury (2018), CollegeBaseballStatsPackage (2021 to 2026)
- College schedules: sportsdataverse (2012 to 2023), rebuilt from box scores (2024 to 2026)
- Draft results, prospect boards and professional stats: MLB Stats API
- Exit velocity and bat tracking: Baseball Savant

2016 is not included. Neither a season file nor play-by-play exists for it. No club or
proprietary data is used anywhere.

## Author

Andrew Renteria
