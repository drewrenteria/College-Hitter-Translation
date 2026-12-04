# Changelog

**Dec 4, 2026.** Source brought up to the published page. `report/study.Rmd` had
been the Sep 13 file: no v8 restyle, no watchlist back test section, and the old
tab behaviour. Rendering it would have overwritten the published page with a
September one. Rebuilt it so the repo reproduces `docs/index.html` from source,
and fixed four defects along the way.

- Two literal `<U+2014>` escapes were printing as visible text in the Statcast
  specification table. Cause was an em dash in R source mangling on a non-UTF-8
  Windows locale. The file is now pure ASCII, so it cannot recur.
- The index equation table mixed five, four and two decimal places. One
  precision per column now.
- Sixteen false-discovery-rate cells read `0.0000` where `<0.0001` was meant.
- Clicking a tab threw the reader back to the masthead. It now lands on the tab
  bar, and does nothing when the bar is still on screen.

`verify_findings.R` gained a watchlist back test section. It re-derives every
reported rate, odds ratio and p value from the published counts, and says in
the file why that is narrower than the other checks: the player-level file
behind the back test is not in this repository. The claim on the study page was
narrowed to match.

**Oct 15, 2026.** README screenshots and a decisions section. Fixed the page header,
where a later style rule removed the title band's top padding.

**v8, Oct 7, 2026.** Study page restyle: one typeface (Archivo, embedded), asymmetric
grid with a margin rail, oxblood accent, rebuilt summary blocks. Page size down from
2.1 MB to 1.84 MB. Content unchanged.

**v7, Sep 19, 2026.** Watchlist back test. The list procedure rebuilt for the 2023 to
2026 drafts and graded against checkpoint one: listed hitters drafted at 22.5% against
5.4%, odds ratio 5.09, 4 of 4 classes.

**v6, Sep 13, 2026.** Attenuation decomposition, the Statcast mechanism check, the
competition adjustment, the in-season stabilization curve, and the opportunity
analysis. Deck at 15 slides. `verify_findings.R` extended to cover all of it.

**v5, Sep 12, 2026.** Deck and one-page brief built. Quartile back test (7 of 7).

**Sep 11, 2026.** Prospect board endpoint found. Board-rank test run and not adopted.

**Sep 10, 2026.** 2027 watchlist frozen with a grading rule fixed in advance.
Multiplicity census and permutation placebo.

**Aug to Sep 2026.** Full reconstruction from an earlier build. Target changed from
player success to trait translation, and from first season at a level to full record.
