# Build notes

How the three deliverables are built, and the gotchas hit along the way.

## The study page

`report/study.Rmd` renders to `study.html`, a self-contained page with six tabs:
Findings, Watchlist, The translator, Evaluation, Validation, Appendix.

```
cd report
Rscript -e 'rmarkdown::render("study.Rmd")'
```

**Tab mechanics.** A vanilla JS chunk at the bottom of the Rmd converts each
`div.section.level1` into a panel. The lede title must stay a raw `<h1>` inside
`.lede`, not a markdown header, or pandoc makes it an extra tab. A plot hook wraps
figures in `<div class="fig">` so they escape the 68-character text measure.

**The live calculator.** The translation equations are written into the page as
`window.CHT_EQ`, and a small script projects a hitter at every level from inputs typed
on the page.

### The v8 restyle (Oct 7, 2026)

The published page in `docs/index.html` carries the v8 look, and `report/study.Rmd`
renders it. The stylesheet is `report/study.css`. The layout pass that rebuilds each
tab onto the rail grid is the `railpass` chunk at the end of the Rmd.

**One typeface.** Archivo, variable, worked across its width axis: 62 for data and
labels, 70 to 78 inside tables, 100 for running text, 112 to 118 for display. No
second family anywhere.

**The font is embedded in the stylesheet, not linked.** The variable Archivo was subset
to latin, converted to woff2 and base64'd into one `@font-face` with
`font-stretch: 62% 125%`, so the full width axis survives. 86 KB. With
`self_contained: true`, an `@import` of Google Fonts made pandoc inline every subset
and the page went to 10.1 MB. Embedding the latin subset brought it to 1.84 MB.

**Layout** is an asymmetric grid. A 132px rail on the left carries exhibit numbers,
source files and margin notes. The main column carries prose, tables and figures.
Below 860px the rail folds above the thing it annotates.

**`rail.js`** is appended to the Rmd as a `results='asis'` chunk. It recurses through
pandoc's nested section divs, wraps each block in a rail and body pair, moves a
figure's `.fignote` and a table's `<caption>` into the rail, and numbers them by tab.
It skips the calculator's output table.

**Accent is oxblood `#8C2F23`** (`#B8412F` at mark weight), the color old record books
were printed in. To change it, set `--acc` and `--accb` in `study.css` and `acc` and
`accb` in the Rmd setup chunk. Nothing else names a color directly.

**Trait palette** `TCOL`: K% `#A33522`, ISO `#1A6DA8`, BB% `#2F7A33`, OBP `#B08410`.
Checked with a color-vision validator: worst adjacent pair delta-E 8.1 under
protanopia, all above 3:1 on white.

**Color collisions found and fixed.** Aliasing the old gold and brick to the new
accent silently broke three scales: two traits in the stabilization chart became the
same color, a pale gold survived in two stacked bars, and two figure subtitles still
said "gold markers." Worth remembering as a class of bug.

**Dark mode was dropped on purpose.** The figures are raster PNGs and cannot follow a
theme. Reversible if the figures ever move to SVG.

**Fonts on a fresh machine.** Archivo is not in apt. Download the variable TTF from the
Google Fonts repo and generate static instances with `fontTools.varLib.instancer` at
width 62 and 100, weights 400 and 700, named "Archivo CHT" and "Archivo CHT Cond".
Figures render through `dev = "ragg_png"`, and a font guard falls back to `sans` so a
render never fails over a typeface. The page itself needs none of this, since its font
is embedded.

**Publishing.** The hosted version of the page adds one supplemental stylesheet for
safe areas and narrow screens. For GitHub Pages, `docs/index.html` is served as is.

## The deck

`deck/build_deck.js` (pptxgenjs, `LAYOUT_WIDE` 13.33 x 7.5) builds
`deck/college_hitter_translation.pptx`. 15 slides, speaker notes on every one, sized
for a 10 to 15 minute slot. Charts are native PowerPoint objects, so they can be
edited. Still in the original black and gold.

```
cd deck
npm install pptxgenjs
node build_deck.js
```

The output path at the bottom of the script points at the original workspace and needs
changing before it runs.

**pptxgenjs gotchas:**

- Negative-value bar charts collide the data label with the category label. Fix:
  `catAxisLabelPos: 'low'`.
- `addText` boxes are vertically centered by default. A numeral in a short box beside a
  body in a taller box drifts. Give both the same `h`.
- Stacked bars must use `dataLabelPosition: 'ctr'`. `outEnd` corrupts the file.
- Standardize on one left margin. Content at `x: 0.7`, full-width bands `w: 11.93`.

**QA loop.** Build, validate, convert to PDF with LibreOffice, rasterize with
`pdftoppm`, then read every slide image fresh. It caught real defects on both passes.

## The one-page brief

`deck/brief.html`, printed by `deck/topdf.js` with headless Chromium to
`deck/college_hitter_translation_brief.pdf`. US Letter, exactly one page.

```js
page.pdf({ format: 'Letter', printBackground: true,
           margin: { top: 0, right: 0, bottom: 0, left: 0 } })
```

Built as HTML rather than through a document tool because the default document styles
could not carry the palette and spilled to two pages. The page is at its height limit.
Any addition needs a trim somewhere else, and the page count is the check.

## What did not survive

The original workspace was lost on Oct 7, 2026. Recovered from the Sep 13 bundle and the
published page. Not recovered:

- `watchlist_backtest.py` and its per-hitter output. The back-test tables are in
  `report/data/` from the published record, and `verify_findings.R` does not yet
  rebuild them.
- The v8 changes to `study.Rmd` (the theme function, the `rail.js` chunk, the color
  rewiring).
- The 16-slide deck with the back-test slide. The deck here is the 15-slide Sep 13
  version.
- The scripts that pulled the raw data, and the raw data itself.
