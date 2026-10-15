# Data sources

What the study uses, what was probed and rejected, and what to collect next. Written so
nobody repeats the search.

## What the study uses

| Data | Source | Years |
|---|---|---|
| College batting | octonion | 2012 to 2015 |
| College batting | rebuilt from baseballr-data play-by-play | 2017 |
| College batting | ryansalsbury | 2018 |
| College batting | CollegeBaseballStatsPackage | 2021 to 2026 |
| College schedules | sportsdataverse | 2012 to 2023 |
| College schedules | rebuilt from box scores (validated, r = 0.608 across the method boundary) | 2024 to 2026 |
| Draft results, prospect boards, pro stats | MLB Stats API | |
| Exit velocity, bat tracking | Baseball Savant | 2015 to 2026, bat tracking 2023 to 2026 |

2016 has neither a season file nor play-by-play, so it is out.

No club or proprietary data is used anywhere.

---

## MLB Stats API: the draft prospects endpoint

`https://statsapi.mlb.com/api/v1/draft/prospects/{year}?limit=5000`

This is not the draft results endpoint. It is the league's full pre-draft board: every
player under consideration that year, drafted or not. Parsed by `pipeline/prospects.py`
(18,536 rows).

| Year | Prospects | Drafted | 4-yr college | Has DOB | Board rank published |
|---|---:|---:|---:|---:|---:|
| 2018 | 2,253 | 1,376 | 297 | 2,253 | 274 |
| 2021 | 3,140 | 763 | 2,058 | 3,137 | 338 |
| 2022 | 3,033 | 738 | 1,887 | 3,031 | 320 |
| 2023 | 2,699 | 669 | 1,769 | 2,695 | 279 |
| 2024 | 2,654 | 636 | 1,916 | 2,651 | 217 |
| 2025 | 2,420 | 615 | 1,682 | 2,419 | 250 |
| 2026 | 2,337 | 613 | 1,605 | 2,321 | 250 |

2019 and 2020 return nothing useful. 2012 to 2017 are effectively empty.

**Fields that matter:**

- `person.birthDate`. Present on about 99.9% of records, including undrafted players.
  The only public date of birth for undrafted college hitters.
- `school.schoolClass`. The league's own class label (4YR JR, 4YR SR and so on).
  Replaces the first-appearance inference, which was only about 43% accurate.
- `rank`. Pre-draft board position. Only the top 250 to 340 get one, so it is heavily
  selected, but it is a pure evaluation, free of signability and bonus pool strategy.
- `isDrafted`, `isPass`, `pos`, `bats`, `height`, `weight`.

**Name matcher validated.** 2026 four-year college draftees matched against the 2026
season panel: 95.3% of position players match, 3.9% of pitchers (who are correctly
absent from a hitter panel).

**What it gives the watchlist today.** The 2026 board covers players eligible in 2026,
and the watchlist is players not taken in 2026, so only the returning-undrafted slice
overlaps: 200 of the watchlist hitters get a published class and a real draft age,
including 34 of the top 100. Median draft age 22.3.

**Full coverage arrives when the 2027 board publishes, around spring 2027.** That fixes
both stated weaknesses of the watchlist (no age, inferred eligibility) for the whole
list. The highest-value scheduled upgrade.

**Age already in the study is confirmed correct.** Published DOB against the draft
ages in the panel: r = 1.000, mean absolute difference 0.11 years (n = 342).

---

## College tracking data: not public

There is no public Hawk-Eye or TrackMan on college regular seasons. Probed the Savant
draft combine, minors and prospect leaderboards and the level parameters on the working
leaderboard. All return 404 or silently return MLB data.

**What is public and works:**

- `baseballsavant.mlb.com/leaderboard/statcast?type=batter&year=YYYY&min=q&csv=true`
  (MLB only)
- `baseballsavant.mlb.com/leaderboard/bat-tracking?type=batter&year=YYYY&csv=true`
  (MLB only)

**MLB Draft Combine.** The only public amateur tracking source. Baseball America
publishes the tables and they parse cleanly. 2025 has 96 hitters with average, median
and max EV, launch angle and projected distance. Earlier years are not retrievable at
that URL pattern.

**Verdict: the test is underpowered until roughly 2028.** Does combine EV beat college
ISO at predicting professional power? Today that would have maybe 40 to 80 usable
college hitters. Collect each year as it publishes, pre-register the test now, and run
it when the 2022 to 2024 combine cohorts have Double-A records.

## Cape Cod League

TrackMan data exists but is distributed commercially. Conventional wood-bat stat lines
are public at capecodleague.com/stats and are worth collecting for the aluminum versus
wood question, which is a natural experiment on the study's core question and appears
to be unpublished.
