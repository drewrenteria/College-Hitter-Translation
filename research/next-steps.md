# Next steps

In rough priority order.

## Scheduled

1. **Spring 2027: pull the 2027 prospect board** when it publishes and rerun
   `watchlist27.py` with real ages and published class. This fixes both stated
   weaknesses of the watchlist. Publish it as a dated revision. The Sep 10 list stays
   frozen.
2. **July 2027: score checkpoint one** of the grading rule. The back test sets the bar:
   the list should beat the pool by roughly 4 times and the tier-versus-pick
   correlation should land near +0.3.
3. **Around 2031: score checkpoint two**, projected against actual Double-A offense.

## Rebuild

4. **Restore the raw data pulls** so the pipeline runs end to end from public sources.
5. **Rebuild `watchlist_backtest.py`** and extend `verify_findings.R` to cover the back
   test again.
6. **Port the v8 restyle into `study.Rmd`** so the source renders what is published.
7. **Bring the deck and one-pager into the v8 look**, and add the back-test slide.

## Unrun analysis

8. **Transfers, for a within-player schedule test.** About 1,065 hitters with 100+ PA in
   consecutive years at different schools, 569 of them moving 25+ schedule-percentile
   points. Turns the schedule finding from between-player to within-player, the
   strongest available test of the most contested recommendation. Highest-value unrun
   analysis.
9. **Draft-time height and weight** from the prospect boards. About 600 hitters across
   three of eight classes, so appendix material.
10. **Cape Cod and wood-bat summer leagues.** Public, uncollected, and appears
    unpublished. The only item that could carry a study of its own.
11. **Board rank versus draft position** once the 2023 to 2025 classes mature, which
    roughly triples the sample.
12. **MLB Draft Combine exit velocity.** Collect each year and pre-register the test.
    Run it when the 2022 to 2024 cohorts have Double-A records.

## Open decisions

- How prominently to lead with the 52-point on-base schedule adjustment.
- Whether simple charts move from ggplot PNG to inline SVG. SVG would be sharp at any
  zoom and would let dark mode come back. ggplot keeps every figure generated from
  data.
