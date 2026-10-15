const pptxgen = require('pptxgenjs');

// ---- palette: Pirates black and gold --------------------------------------
const BLK = '18181B', GOLD = 'FDB827', DGOLD = 'A87400';
const WHT = 'FFFFFF', INK = '14110E', MUT = '6E665A', RULE = 'E0D9CB';
const STEEL = '15618F', GREY = '8B8377', BRICK = '9E3B2C';
const CREAM = 'F9F7F2', CREAM2 = 'F7F4EC', DIM = 'BFBAB2', DIM2 = '8B8377';

const H = 'Cambria', B = 'Calibri';

const p = new pptxgen();
p.layout = 'LAYOUT_WIDE';               // 13.33 x 7.5
p.author = 'Andrew Renteria';
p.title = 'College Hitter Translation';
p.subject = 'How college hitting statistics convert to professional performance';

const W = 13.33, M = 0.7;

// ---- helpers ---------------------------------------------------------------
function titleOn(s, txt, sub) {
  s.addText(txt, { x: M, y: 0.45, w: W - 2 * M, h: 0.6, isTextBox: true,
    fontFace: H, fontSize: 32, bold: true, color: INK, margin: 0 });
  if (sub) s.addText(sub, { x: M, y: 1.08, w: W - 2 * M, h: 0.4, isTextBox: true,
    fontFace: B, fontSize: 14, color: MUT, margin: 0 });
}

function titleDark(s, txt, sub) {
  s.addText(txt, { x: M, y: 0.45, w: W - 2 * M, h: 0.6, isTextBox: true,
    fontFace: H, fontSize: 32, bold: true, color: WHT, margin: 0 });
  if (sub) s.addText(sub, { x: M, y: 1.08, w: W - 2 * M, h: 0.4, isTextBox: true,
    fontFace: B, fontSize: 14, color: DIM, margin: 0 });
}

function stat(s, x, y, w, num, lab, col, dark) {
  s.addText(num, { x, y, w, h: 0.62, isTextBox: true, fontFace: B, fontSize: 40,
    bold: true, color: col || DGOLD, margin: 0 });
  s.addText(lab, { x, y: y + 0.66, w, h: 0.8, isTextBox: true, fontFace: B,
    fontSize: 12.5, color: dark ? DIM : MUT, margin: 0 });
}

function kicker(s, x, y, w, txt, dark) {
  s.addText(txt, { x, y, w, h: 0.32, isTextBox: true, fontFace: B, fontSize: 12.5,
    bold: true, color: dark ? GOLD : DGOLD, margin: 0, charSpacing: 0.6 });
}

let s;

// ===========================================================================
// 1. TITLE
// ===========================================================================
s = p.addSlide();
s.background = { color: BLK };
s.addText('College Hitter Translation', {
  x: M, y: 2.0, w: 11, h: 0.9, isTextBox: true,
  fontFace: H, fontSize: 46, bold: true, color: WHT, margin: 0 });
s.addText('What a college bat is actually worth', {
  x: M, y: 2.95, w: 11, h: 0.6, isTextBox: true,
  fontFace: H, fontSize: 26, color: GOLD, margin: 0, italic: true });
s.addText('Contact travels. Almost nothing else does. This study measures how much of each college hitting trait survives the jump, scores itself on draft classes it never saw, and states what a draft room should do differently.',
  { x: M, y: 3.85, w: 8.6, h: 1.0, isTextBox: true,
    fontFace: B, fontSize: 15, color: DIM, margin: 0 });
s.addText('1,714 drafted college hitters   ·   8 draft classes, 2012 to 2022   ·   public data only',
  { x: M, y: 5.1, w: 11, h: 0.4, isTextBox: true,
    fontFace: B, fontSize: 14, color: DIM2, margin: 0 });
s.addText('Andrew Renteria', {
  x: M, y: 6.35, w: 6, h: 0.35, isTextBox: true,
  fontFace: B, fontSize: 13, bold: true, color: WHT, margin: 0 });
s.addText('September 2026', {
  x: M, y: 6.7, w: 6, h: 0.3, isTextBox: true,
  fontFace: B, fontSize: 11.5, color: DIM2, margin: 0 });
s.addNotes('Every number here comes from public records. NCAA season stats and play-by-play, the MLB Stats API, Baseball Savant. No club data anywhere, so this is shareable. About twelve minutes, and I would rather be stopped than talk through it.');

// ===========================================================================
// 2. THE QUESTION
// ===========================================================================
s = p.addSlide();
titleOn(s, 'The question', 'Stated the way it comes up in a draft room');

s.addShape(p.ShapeType.rect, { x: M, y: 1.75, w: 7.2, h: 2.0, fill: { color: CREAM2 } });
s.addText('A college hitter posts a .420 on-base percentage. How much of that is the hitter, and how much of it is the schedule, the park, and 280 plate appearances?',
  { x: 1.0, y: 1.98, w: 6.6, h: 1.6, isTextBox: true, fontFace: H, fontSize: 21,
    italic: true, color: INK, margin: 0 });

const framing = [
  ['Every draft room answers this already.',
   'Usually with a conference adjustment held in someone’s head, and rarely with a number anyone has scored.'],
  ['The public answer is thin.',
   'A slash line, a conference label, and a sense that the SEC is harder. None of it is sized, and none of it carries an error band.'],
  ['This study measures the conversion directly.',
   'Eight draft classes, four traits, five levels. Every equation is fit on seven classes and graded on the eighth.'],
];
framing.forEach((f, i) => {
  const y = 4.0 + i * 1.02;
  s.addText(f[0], { x: M, y, w: 7.2, h: 0.3, isTextBox: true, fontFace: B,
    fontSize: 14, bold: true, color: INK, margin: 0 });
  s.addText(f[1], { x: M, y: y + 0.32, w: 7.2, h: 0.6, isTextBox: true, fontFace: B,
    fontSize: 12.5, color: MUT, margin: 0 });
});

s.addShape(p.ShapeType.rect, { x: 8.5, y: 1.75, w: 4.13, h: 5.25, fill: { color: BLK } });
kicker(s, 8.85, 2.0, 3.6, 'WHERE THIS GOES', true);
const road = [
  ['1', 'What travels', 'and what does not'],
  ['2', 'One hitter', 'the arithmetic, start to finish'],
  ['3', 'What is missing', 'and who can see it'],
  ['4', 'What failed', 'the tests that did not work'],
  ['5', 'What to do', 'five changes, and a dated watchlist'],
];
road.forEach((r, i) => {
  const y = 2.55 + i * 0.86;
  s.addText(r[0], { x: 8.85, y, w: 0.45, h: 0.4, isTextBox: true, fontFace: B,
    fontSize: 20, bold: true, color: GOLD, margin: 0 });
  s.addText(r[1], { x: 9.38, y: y + 0.03, w: 3.1, h: 0.3, isTextBox: true,
    fontFace: B, fontSize: 14, bold: true, color: WHT, margin: 0 });
  s.addText(r[2], { x: 9.38, y: y + 0.33, w: 3.1, h: 0.3, isTextBox: true,
    fontFace: B, fontSize: 11.5, color: DIM, margin: 0 });
});
s.addNotes('The point of this slide is that the question is not novel. Everyone answers it. What is missing publicly is a number with an error band that has been scored on data it never saw. That is the whole contribution.');

// ===========================================================================
// 3. HOW IT WAS BUILT
// ===========================================================================
s = p.addSlide();
titleOn(s, 'How it was built',
  'Every drafted four-year college hitter, matched to his full professional record at each level');

s.addChart(p.ChartType.bar, [
  { name: 'Drafted college hitters',
    labels: ['2012','2013','2014','2015','2017','2018','2021','2022'],
    values: [241, 210, 217, 266, 149, 297, 162, 172] },
], { x: 0.7, y: 1.8, w: 5.25, h: 2.75,
  chartColors: [DGOLD],
  showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0',
  dataLabelFontFace: B, dataLabelFontSize: 11, dataLabelColor: INK,
  catAxisLabelColor: INK, valAxisLabelColor: MUT,
  catAxisLabelFontFace: B, catAxisLabelFontSize: 11.5,
  valAxisLabelFontFace: B, valAxisLabelFontSize: 10,
  valAxisMaxVal: 340, valAxisMinVal: 0, valAxisMajorUnit: 100,
  valGridLine: { color: RULE, size: 1 }, catGridLine: { style: 'none' },
  showLegend: false, showTitle: false, barGapWidthPct: 45 });
s.addText('1,714 hitters in all. 2016, 2019 and 2020 are absent: the 2020 draft was five rounds, and the surrounding classes lose comparable play-by-play coverage.',
  { x: 0.7, y: 4.66, w: 5.25, h: 0.8, isTextBox: true, fontFace: B, fontSize: 11.5,
    color: MUT, margin: 0 });

kicker(s, 6.83, 1.82, 5.8, 'THE FIVE STEPS');
const steps = [
  ['Measure the college line.', 'Four traits: strikeout rate, walk rate, on-base percentage, isolated power.'],
  ['Grade the schedule.', 'NCAA RPI logic on every team season, rebuilt from box scores where the published files stop.'],
  ['Regress on the professional line.', 'At each level, on the hitter’s full record there, not his first partial season.'],
  ['Hold out a draft class.', 'Fit on seven, project the eighth. Repeat for all eight.'],
  ['Attach an error band.', 'From the residual spread on the held-out classes, not the fitted ones.'],
];
steps.forEach((t, i) => {
  const y = 2.28 + i * 0.63;
  s.addText(String(i + 1), { x: 6.83, y: y + 0.02, w: 0.35, h: 0.55, isTextBox: true,
    fontFace: B, fontSize: 15, bold: true, color: GOLD, margin: 0 });
  s.addText([
    { text: t[0] + ' ', options: { bold: true, color: INK } },
    { text: t[1], options: { color: MUT } },
  ], { x: 7.26, y: y + 0.02, w: 5.37, h: 0.55, isTextBox: true, fontFace: B,
    fontSize: 12.5, margin: 0 });
});

s.addShape(p.ShapeType.rect, { x: 6.83, y: 5.6, w: 5.8, h: 1.4, fill: { color: BLK } });
kicker(s, 7.08, 5.76, 5.3, 'THE DOUBLE-A EQUATIONS, IN FULL', true);
s.addText([
  { text: 'ISO  = .093 + .221 x college ISO', options: { color: WHT, breakLine: true } },
  { text: 'K%   = 13.45 + .750 x college K%  -  2.00 x schedule', options: { color: WHT, breakLine: true } },
  { text: 'OBP  = .221 + .236 x college OBP  +  .017 x schedule', options: { color: WHT, breakLine: true } },
  { text: 'BB%  = 6.45 + .303 x college BB%', options: { color: WHT } },
], { x: 7.08, y: 6.0, w: 5.3, h: 0.85, isTextBox: true, fontFace: 'Courier New',
  fontSize: 9.5, margin: 0, lineSpacingMultiple: 1.12 });

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.6, w: 5.8, h: 1.4, fill: { color: CREAM2 } });
s.addText([
  { text: 'Why the target changed. ', options: { bold: true, color: INK } },
  { text: 'An earlier version predicted a hitter’s first season at each level. That is mostly sampling noise. Switching to his full record at the level raised the major league power correlation from .187 to .422.',
    options: { color: '3A342C' } },
], { x: 0.95, y: 5.78, w: 5.3, h: 1.05, isTextBox: true, fontFace: B, fontSize: 11.5,
  margin: 0 });
s.addNotes('Schedule is entered as a percentile of Division I strength, so the coefficient is the effect of moving from the weakest slate to the strongest. The equations are deliberately small. A multivariate version using all four college traits gained 2.6 percent and was not worth the opacity.');

// ===========================================================================
// 4. THE CENTRAL RESULT
// ===========================================================================
s = p.addSlide();
titleOn(s, 'Contact travels. Almost nothing else does.',
  'Share of a college edge that is still present at each professional level');

s.addChart(p.ChartType.line, [
  { name: 'K%',  labels: ['A','A+','AA','AAA','MLB'], values: [0.798, 0.832, 0.750, 0.629, 0.707] },
  { name: 'BB%', labels: ['A','A+','AA','AAA','MLB'], values: [0.418, 0.372, 0.303, 0.278, 0.220] },
  { name: 'OBP', labels: ['A','A+','AA','AAA','MLB'], values: [0.262, 0.258, 0.236, 0.183, 0.116] },
  { name: 'ISO', labels: ['A','A+','AA','AAA','MLB'], values: [0.268, 0.272, 0.221, 0.250, 0.175] },
], { x: 0.6, y: 1.75, w: 7.5, h: 5.0,
  chartColors: [DGOLD, GREY, BRICK, STEEL],
  lineDataSymbol: 'circle', lineDataSymbolSize: 7, lineSize: 3,
  showLegend: true, legendPos: 't', legendFontFace: B, legendFontSize: 12,
  valAxisMaxVal: 0.9, valAxisMinVal: 0,
  valAxisLabelFormatCode: '0%',
  catAxisLabelColor: INK, valAxisLabelColor: MUT,
  catAxisLabelFontFace: B, valAxisLabelFontFace: B,
  catAxisLabelFontSize: 13, valAxisLabelFontSize: 12,
  valGridLine: { color: RULE, size: 1 }, catGridLine: { style: 'none' },
  showTitle: false });

stat(s, 8.45, 2.0, 4.2, '75%', 'of a college strikeout rate edge survives to Double-A');
stat(s, 8.45, 3.5, 4.2, '22%', 'of a college power edge survives');
stat(s, 8.45, 5.0, 4.2, '24%', 'of a college on-base edge survives');
s.addText('Outside of contact, roughly a quarter of a college edge comes back.',
  { x: 8.45, y: 6.3, w: 4.2, h: 0.7, isTextBox: true, fontFace: B, fontSize: 13,
    bold: true, color: INK, margin: 0 });
s.addNotes('The slope of each equation is the share retained. This is the central result and it is a measurement, not a forecast. A 70 point college on-base gap is about 17 points at Double-A. Very few processes discount that far. One caveat worth saying out loud: this is not a cross-trait ranking of which tool is most predictive, because a slope mixes signal with the scale of each statistic.');

// ===========================================================================
// 5. ONE HITTER, START TO FINISH
// ===========================================================================
s = p.addSlide();
titleOn(s, 'One hitter, start to finish',
  'Brooks Lee, Cal Poly, 2022, eighth overall. Projected by equations fit on the other seven classes.');

s.addShape(p.ShapeType.rect, { x: M, y: 1.72, w: 11.93, h: 0.75, fill: { color: CREAM2 } });
s.addText([
  { text: 'The college line.  ', options: { bold: true, color: INK } },
  { text: '286 plate appearances  ·  .462 on-base  ·  .664 slugging  ·  .306 isolated power  ·  16.1% walks  ·  9.8% strikeouts  ·  36th percentile schedule',
    options: { color: '3A342C' } },
], { x: 1.0, y: 1.92, w: 11.3, h: 0.4, isTextBox: true, fontFace: B, fontSize: 13.5,
  margin: 0 });

const wexHead = [
  { x: 3.3,  w: 2.6, t: 'College' },
  { x: 6.0,  w: 3.9, t: 'Projected to Double-A' },
  { x: 10.0, w: 2.6, t: 'What happened at Double-A' },
];
wexHead.forEach(c => {
  s.addText(c.t, { x: c.x, y: 2.72, w: c.w, h: 0.55, isTextBox: true,
    fontFace: B, fontSize: 12, bold: true, color: DGOLD, margin: 0 });
});
const wex = [
  ['Isolated power', '.306', '.165  give or take .048', '.179'],
  ['Strikeout rate', '9.8%', '19.9%  give or take 5.0', '16.0%'],
  ['On-base pct',    '.462', '.338  give or take .036', '.365'],
];
wex.forEach((r, i) => {
  const y = 3.35 + i * 0.85;
  s.addShape(p.ShapeType.rect, { x: 0.7, y: y - 0.12, w: 11.93, h: 0.72,
    fill: { color: i % 2 === 0 ? CREAM : 'FFFFFF' } });
  s.addText(r[0], { x: 0.95, y, w: 2.4, h: 0.45, isTextBox: true, fontFace: B,
    fontSize: 14, bold: true, color: INK, margin: 0 });
  s.addText(r[1], { x: 3.3, y, w: 2.6, h: 0.45, isTextBox: true, fontFace: B,
    fontSize: 16, color: MUT, margin: 0 });
  s.addText(r[2], { x: 6.0, y, w: 3.9, h: 0.45, isTextBox: true, fontFace: B,
    fontSize: 16, bold: true, color: DGOLD, margin: 0 });
  s.addText(r[3], { x: 10.0, y, w: 2.6, h: 0.45, isTextBox: true, fontFace: B,
    fontSize: 16, bold: true, color: INK, margin: 0 });
});

s.addShape(p.ShapeType.rect, { x: 0.7, y: 6.0, w: 5.8, h: 0.95, fill: { color: CREAM2 } });
s.addText([
  { text: 'The schedule step is real. ', options: { bold: true, color: INK } },
  { text: 'Against a top-third slate the identical line projects 21 points higher on on-base and about a point better on strikeout rate. Power is unchanged either way.',
    options: { color: '3A342C' } },
], { x: 0.95, y: 6.14, w: 5.3, h: 0.75, isTextBox: true, fontFace: B, fontSize: 11.5,
  margin: 0 });

s.addShape(p.ShapeType.rect, { x: 6.83, y: 6.0, w: 5.8, h: 0.95, fill: { color: BLK } });
s.addText([
  { text: 'What this does not prove. ', options: { bold: true, color: GOLD } },
  { text: 'Three calls inside the band is what should happen about two thirds of the time by construction. The case is here to make the arithmetic concrete. The evidence is six slides from now.',
    options: { color: DIM } },
], { x: 7.08, y: 6.14, w: 5.3, h: 0.75, isTextBox: true, fontFace: B, fontSize: 11.5,
  margin: 0 });
s.addNotes('Walk through the arithmetic out loud on one row. The .306 isolated power times the .221 retention slope plus the .093 intercept gives .165. That is the whole model on that trait. If someone in the room thinks .165 is too harsh, the validation slide is where that argument gets settled.');

// ===========================================================================
// 6. HOW MUCH IT IS WORTH USING
// ===========================================================================
s = p.addSlide();
titleOn(s, 'How much of the projection error it actually removes',
  'Versus assigning every hitter the league average. Measured on draft classes the equations never saw.');

s.addChart(p.ChartType.bar, [
  { name: 'Skill score', labels: ['Strikeout rate','Walk rate','Isolated power','On-base pct'],
    values: [21.0, 8.3, 6.6, 4.1] },
], { x: 0.58, y: 1.8, w: 7.67, h: 3.3, barDir: 'bar',
  chartColors: [DGOLD, GREY, STEEL, BRICK], varyColors: true,
  showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.0"%"',
  dataLabelFontFace: B, dataLabelFontSize: 13, dataLabelColor: INK,
  catAxisLabelColor: INK, valAxisLabelColor: MUT,
  catAxisLabelFontFace: B, catAxisLabelFontSize: 13,
  valAxisLabelFontFace: B, valAxisLabelFontSize: 11,
  valAxisMaxVal: 25, valAxisMinVal: 0, valAxisMajorUnit: 5,
  valGridLine: { color: RULE, size: 1 },
  catGridLine: { style: 'none' }, showLegend: false, showTitle: false,
  barGapWidthPct: 45 });

kicker(s, 8.5, 1.82, 4.2, 'THE TRAP IN THIS CHART');
s.addText('A skill score is not a batting average of the model. Four percent of the error removed on on-base is a small number that is still worth having, because the alternative in most rooms is a number with no error accounting at all.',
  { x: 8.5, y: 2.25, w: 4.2, h: 1.5, isTextBox: true, fontFace: B, fontSize: 13,
    color: MUT, margin: 0 });
stat(s, 8.5, 3.78, 4.2, '0.866',
  'Calibration slope on Double-A power. Extreme projections run about 13 percent hot and need shrinking.');

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.35, w: 11.93, h: 1.55, fill: { color: CREAM2 } });
s.addText([
  { text: 'Two different claims, and they should not be confused.\n',
    options: { bold: true, fontSize: 15, color: INK, breakLine: true } },
  { text: 'The slope is measured well. ', options: { bold: true, fontSize: 13.5, color: INK } },
  { text: 'It is fit on 765 hitters at Double-A and it is stable across held-out classes. A club can act on it.\n',
    options: { fontSize: 13.5, color: INK, breakLine: true } },
  { text: 'The individual projection is noisy. ', options: { bold: true, fontSize: 13.5, color: INK } },
  { text: 'A single hitter can miss badly while the equation stays correct. This is a population tool.',
    options: { fontSize: 13.5, color: INK } },
], { x: 0.95, y: 5.5, w: 11.43, h: 1.25, isTextBox: true, fontFace: B, margin: 0 });
s.addNotes('Skill score is the honest sizing. Strikeout rate is a real tool. College on-base removes four percent of the error at Double-A and none at the major league level. That is the single most surprising number in the study, and the one most likely to get an argument.');

// ===========================================================================
// 7. ABOVE DOUBLE-A
// ===========================================================================
s = p.addSlide();
titleOn(s, 'Above Double-A, and why this deck mostly stops there',
  'The study runs all five levels. Two things happen higher up that are worth saying out loud.');

const lx = [4.55, 6.6, 8.65, 10.7], lw = 1.93;
['Single-A', 'Double-A', 'Triple-A', 'Majors'].forEach((l, i) => {
  s.addText(l, { x: lx[i], y: 1.82, w: lw, h: 0.3, isTextBox: true, fontFace: B,
    fontSize: 12.5, bold: true, color: DGOLD, margin: 0, align: 'center' });
  s.addText(['904', '765', '464', '196'][i] + ' hitters', { x: lx[i], y: 2.12, w: lw,
    h: 0.26, isTextBox: true, fontFace: B, fontSize: 10, color: GREY, margin: 0,
    align: 'center' });
});
const lvl = [
  ['Strikeout rate', ['26.1', '21.0', '15.8', '14.3'], 3],
  ['Walk rate',      ['11.4', '8.3', '8.1', '6.1'],    3],
  ['Isolated power', ['10.7', '6.6', '6.5', '5.2'],    3],
  ['On-base pct',    ['4.1', '4.1', '2.5', '-0.3'],    3],
];
lvl.forEach((row, r) => {
  const y = 2.55 + r * 0.72;
  s.addText(row[0], { x: 0.7, y: y + 0.09, w: 3.5, h: 0.4, isTextBox: true,
    fontFace: B, fontSize: 13.5, bold: true, color: INK, margin: 0, align: 'right' });
  row[1].forEach((v, c) => {
    const dead = parseFloat(v) <= 0;
    s.addShape(p.ShapeType.rect, { x: lx[c], y, w: lw, h: 0.56,
      fill: { color: dead ? BLK : CREAM } });
    s.addText(v + '%', { x: lx[c], y: y + 0.12, w: lw, h: 0.32, isTextBox: true,
      fontFace: B, fontSize: 13.5, bold: dead, color: dead ? GOLD : INK,
      margin: 0, align: 'center' });
  });
});
s.addText('Share of the projection error removed, out of sample, at each level.',
  { x: 4.5, y: 5.5, w: 8.1, h: 0.3, isTextBox: true, fontFace: B, fontSize: 11,
    color: MUT, margin: 0 });

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.9, w: 5.8, h: 1.1, fill: { color: BLK } });
s.addText([
  { text: 'College on-base does not reach the majors at all. ', options: { bold: true, color: GOLD } },
  { text: 'Correlation .04, calibration slope .21, skill score below zero. It is worse than assigning every hitter the league average.',
    options: { color: DIM } },
], { x: 0.95, y: 6.06, w: 5.3, h: 0.85, isTextBox: true, fontFace: B, fontSize: 12,
  margin: 0 });

s.addShape(p.ShapeType.rect, { x: 6.83, y: 5.9, w: 5.8, h: 1.1, fill: { color: CREAM2 } });
s.addText([
  { text: 'Read the top row with suspicion. ', options: { bold: true, color: INK } },
  { text: 'Contact retention rises from .667 at Triple-A to .819 in the majors. That is not contact becoming easier to predict. It is hitters whose contact did not hold never getting there.',
    options: { color: '3A342C' } },
], { x: 7.08, y: 6.06, w: 5.3, h: 0.85, isTextBox: true, fontFace: B, fontSize: 12,
  margin: 0 });
s.addNotes('Two honest caveats in one slide. First, only 11 percent of the drafted pool reaches the majors, so fitting a translation there means selecting on a consequence of the thing being predicted. That is why the recommendations are stated at Double-A. Second, the on-base result is the most striking number in the study and I would rather present it than have it found.');

// ===========================================================================
// 8. THE SIGNAL CEILING
// ===========================================================================
s = p.addSlide();
titleOn(s, 'What the stat line cannot see, and what is just a short ruler',
  'The missing signal splits in two, and only one half is a measurement problem');

s.addChart(p.ChartType.bar, [
  { name: 'Captured by the college line', labels: ['Strikeout rate','Walk rate','Isolated power','On-base pct'],
    values: [63.1, 44.2, 40.8, 35.0] },
  { name: 'Recoverable by measuring college better', labels: ['Strikeout rate','Walk rate','Isolated power','On-base pct'],
    values: [15.7, 20.8, 14.1, 23.7] },
  { name: 'Information a box score does not carry', labels: ['Strikeout rate','Walk rate','Isolated power','On-base pct'],
    values: [21.2, 35.0, 45.1, 41.3] },
], { x: 0.7, y: 1.85, w: 7.2, h: 3.5, barDir: 'bar', barGrouping: 'percentStacked',
  chartColors: [DGOLD, 'D9C48A', 'E3DDD1'],
  showValue: true, dataLabelPosition: 'ctr', dataLabelFormatCode: '0"%"',
  dataLabelFontFace: B, dataLabelFontSize: 12, dataLabelColor: INK,
  catAxisLabelColor: INK, catAxisLabelFontFace: B, catAxisLabelFontSize: 13,
  valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' },
  showLegend: true, legendPos: 'b', legendFontFace: B, legendFontSize: 12,
  showTitle: false, barGapWidthPct: 45 });

s.addShape(p.ShapeType.rect, { x: 8.3, y: 1.85, w: 4.33, h: 3.38, fill: { color: BLK } });
s.addText('14 of 59', { x: 8.65, y: 2.15, w: 3.8, h: 0.85, isTextBox: true,
  fontFace: B, fontSize: 40, bold: true, color: GOLD, margin: 0 });
s.addText('of the missing power points are not absent information. They are a noisy ruler: a college season of isolated power repeats at only .553.',
  { x: 8.65, y: 3.0, w: 3.8, h: 1.3, isTextBox: true, fontFace: B, fontSize: 13.5,
    color: WHT, margin: 0 });
s.addText('That half is buyable. The other 45 points are not.',
  { x: 8.65, y: 4.42, w: 3.75, h: 0.6, isTextBox: true, fontFace: B, fontSize: 12.5,
    italic: true, color: DIM, margin: 0 });

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.6, w: 11.93, h: 1.3, fill: { color: CREAM2 } });
s.addText([
  { text: 'Both sides of the measurement are noisy, and the study had only counted one. ', options: { bold: true, color: INK } },
  { text: 'A professional line is finite, so part of it is coin flips, and that caps how well anything could predict it. A college season is finite too: isolated power repeats at .553 and on-base at .355, against the 449 plate appearances on-base needs to stabilise. Undoing the college half separates a gap that better measurement closes from a gap that it never will.',
    options: { color: '3A342C' } },
], { x: 0.95, y: 5.78, w: 11.43, h: 1.0, isTextBox: true, fontFace: B, fontSize: 12.5,
  margin: 0 });
s.addNotes('This slide reframes the modest skill scores. The college line is not failing to read power. There is a hard ceiling and the line captures 41 percent of what is under it. The remaining 59 percent is knowable, just not from a box score. Ball-tracking is the obvious candidate, which is the ask at the end.');

// ===========================================================================
// 8. DRAFT POSITION
// ===========================================================================
s = p.addSlide();
titleOn(s, 'Draft position picks up part of what is missing',
  'Regress the translator’s errors on where the hitter was actually selected');

s.addChart(p.ChartType.bar, [
  { name: 'Effect of moving from pick 50 to pick 150',
    labels: ['Isolated power','On-base pct','Strikeout rate','Walk rate'],
    values: [-0.089, -0.060, -0.023, 0.024] },
], { x: 0.6, y: 1.85, w: 6.8, h: 2.9, barDir: 'bar',
  chartColors: [DGOLD], catAxisLabelPos: 'low',
  showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.000',
  dataLabelFontFace: B, dataLabelFontSize: 12, dataLabelColor: INK,
  catAxisLabelColor: INK, valAxisLabelColor: MUT,
  catAxisLabelFontFace: B, catAxisLabelFontSize: 12.5,
  valAxisLabelFontFace: B, valAxisLabelFontSize: 10,
  valAxisMinVal: -0.12, valAxisMaxVal: 0.06, valAxisMajorUnit: 0.03,
  valGridLine: { color: RULE, size: 1 }, catGridLine: { style: 'none' },
  showLegend: false, showTitle: false, barGapWidthPct: 45 });
s.addText('Measured in standard deviations of the translator’s miss. Negative means the earlier pick beat his own college-based projection. Significant for power (p < .0001) and on-base (p = .007). Nothing on walk or strikeout rate.',
  { x: 0.7, y: 4.85, w: 6.6, h: 0.8, isTextBox: true, fontFace: B, fontSize: 11.5,
    color: MUT, margin: 0 });

kicker(s, 7.9, 1.85, 4.73, 'HOW HARD IT WAS PUSHED');
const robust = [
  ['Seven control sets', 'Draft age, schedule faced, home park, playing time, age at level, then all of them together. The effect moves from −.0055 to −.0043 and never loses significance.'],
  ['Eight draft classes', 'Negative in seven of eight. The single positive class, 2012, is not significant.'],
  ['One thousand shuffled drafts', 'Draft position permuted within class and the whole regression rerun. Zero of 1,000 reproduced the real effect.'],
];
robust.forEach((r, i) => {
  const y = 2.32 + i * 1.15;
  s.addText(r[0], { x: 7.9, y, w: 4.73, h: 0.3, isTextBox: true, fontFace: B,
    fontSize: 13.5, bold: true, color: INK, margin: 0 });
  s.addText(r[1], { x: 7.9, y: y + 0.32, w: 4.73, h: 0.8, isTextBox: true, fontFace: B,
    fontSize: 11.5, color: MUT, margin: 0 });
});

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.85, w: 11.93, h: 1.1, fill: { color: BLK } });
s.addText([
  { text: 'The limit, stated plainly. ', options: { bold: true, color: GOLD } },
  { text: 'Draft position is not a pure evaluation. It mixes scouting opinion with signability, bonus pool strategy, medicals and organisational need. This result sizes the information that sits outside the college stat line. It does not attribute that information to the eye, and it says nothing about any individual hitter.',
    options: { color: DIM } },
], { x: 0.95, y: 6.02, w: 11.43, h: 0.85, isTextBox: true, fontFace: B, fontSize: 12.5,
  margin: 0 });
s.addNotes('This is the most novel finding in the study. The first 20 selections beat their own college-based projection by about .023 of isolated power. I also tried the published pre-draft board rank as a cleaner instrument and it failed on its own terms: 342 observations, .86 collinear with pick, walk rate the wrong sign. In the graveyard, not the findings.\n\nIF ASKED WHAT THE DRAFT SLOT IS ACTUALLY CARRYING: twelve seasons of public Statcast say it is bat-to-ball quality. The power residual correlates with career exit velocity at every minor league level, .24 to .40. At Double-A, draft position and age explain 3.4 percent of the miss, exit velocity and age explain 9.8, and entered together exit velocity holds at p under .00001 while draft position falls to p = .28. The physical measurement absorbs the draft slot. Full section is in the What scouting adds tab. Caveats: it is a diagnosis not a projection, and it runs on the 277 hitters who reached the majors.');

// ===========================================================================
// 9. SCHEDULE STRENGTH
// ===========================================================================
s = p.addSlide();
titleOn(s, 'Schedule strength matters, but not for what it gets used for',
  'Where a schedule term earns its place, by trait and by level');

const gx = [3.55, 5.85, 8.15, 10.45], gw = 2.15;
['Single-A', 'High-A', 'Double-A', 'Triple-A'].forEach((l, i) => {
  s.addText(l, { x: gx[i], y: 1.9, w: gw, h: 0.35, isTextBox: true, fontFace: B,
    fontSize: 13, bold: true, color: DGOLD, margin: 0, align: 'center' });
});
const grid = [
  ['Strikeout rate', ['.0004', '<.0001', '.011', '.053'], [1, 1, 1, 0]],
  ['On-base pct',    ['.039', '.0023', '.0019', '.228'], [1, 1, 1, 0]],
  ['Isolated power', ['.0047', '.078', '.284', '.897'], [1, 0, 0, 0]],
  ['Walk rate',      ['.104', '.349', '.100', '.522'], [0, 0, 0, 0]],
];
grid.forEach((row, r) => {
  const y = 2.25 + r * 0.72;
  s.addText(row[0], { x: 0.7, y: y + 0.1, w: 2.7, h: 0.4, isTextBox: true,
    fontFace: B, fontSize: 14, bold: true, color: INK, margin: 0, align: 'right' });
  row[1].forEach((pv, c) => {
    const on = row[2][c] === 1;
    s.addShape(p.ShapeType.rect, { x: gx[c], y, w: gw, h: 0.56,
      fill: { color: on ? 'F3E3BE' : CREAM } });
    s.addText(pv, { x: gx[c], y: y + 0.14, w: gw, h: 0.35, isTextBox: true,
      fontFace: B, fontSize: 13.5, bold: on, color: on ? INK : '5A5349',
      margin: 0, align: 'center' });
  });
});
s.addText('p value on the schedule term in each equation. Shaded cells clear .05.',
  { x: 3.55, y: 5.32, w: 7.0, h: 0.3, isTextBox: true, fontFace: B, fontSize: 11,
    color: MUT, margin: 0 });

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.95, w: 5.8, h: 1.0, fill: { color: CREAM2 } });
s.addText([
  { text: 'What a top-third slate is worth. ', options: { bold: true, color: INK } },
  { text: 'About 1.9 points of college strikeout rate and 52 points of college on-base, against a bottom-third slate. That is the adjustment, sized.',
    options: { color: '3A342C' } },
], { x: 0.95, y: 6.1, w: 5.3, h: 0.75, isTextBox: true, fontFace: B, fontSize: 11.5,
  margin: 0 });

s.addShape(p.ShapeType.rect, { x: 6.83, y: 5.95, w: 5.8, h: 1.0, fill: { color: BLK } });
s.addText([
  { text: 'The counterintuitive half. ', options: { bold: true, color: GOLD } },
  { text: 'Power carries no schedule term above A-ball. A .300 isolated power in the Big South translates like a .300 in the SEC. Conference discounts on power are costing somebody a player.',
    options: { color: DIM } },
], { x: 7.08, y: 6.1, w: 5.3, h: 0.75, isTextBox: true, fontFace: B, fontSize: 11.5,
  margin: 0 });
s.addNotes('Schedule strength was rebuilt from box scores for 2024 through 2026 because the NCAA published schedule files stop at 2023. The reconstruction was validated by year-over-year stability across the method boundary: r = .608, inside the .53 to .68 range you get within either method. Triple-A is where every schedule effect dies, which makes sense: by then the sample of professional competition dominates.');

// ===========================================================================
// 10. WHAT DID NOT WORK
// ===========================================================================
s = p.addSlide();
s.background = { color: BLK };
titleDark(s, 'What did not work',
  'Published in full, because a study that only reports its successes is not evidence');

const dead = [
  ['Multi-season trajectory',
   'Career line, prior season, year-over-year change, volatility, career-year flag. Baseline 0.715. Nothing improved it.'],
  ['College park factors',
   '2,717 team-season park factors built from home and road scoring. Signs flip across levels and the error does not move.'],
  ['Play-by-play contact detail',
   'Swinging versus looking strikeouts, swing rate, whiff per swing. No better than season strikeout rate. Whiff per swing at p = 0.84.'],
  ['Reliability-weighted shrinkage',
   'Shrink each trait toward the mean in proportion to its noise. Minus 0.004 in discrimination. Probability it helps: 0.06.'],
  ['Trait persistence ranking',
   'The raw ranking turned out to be a measurement-noise ranking. Corrected for reliability, all four traits persist at 0.70 to 0.89.'],
  ['Pre-draft board rank',
   'A cleaner instrument than draft position in principle. 342 usable observations, .86 collinear with pick, walk rate the wrong sign. Not publishable.'],
];
dead.forEach((d, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.7 + col * 6.13, y = 1.85 + row * 1.68;
  s.addShape(p.ShapeType.rect, { x, y, w: 5.8, h: 1.35, fill: { color: '25252A' } });
  s.addText(d[0], { x: x + 0.28, y: y + 0.17, w: 5.25, h: 0.32, isTextBox: true,
    fontFace: B, fontSize: 13.5, bold: true, color: GOLD, margin: 0 });
  s.addText(d[1], { x: x + 0.28, y: y + 0.53, w: 5.25, h: 0.75, isTextBox: true,
    fontFace: B, fontSize: 11.5, color: DIM, margin: 0 });
});
s.addText('Two more sit in the study: a multivariate translator worth 2.6 percent, and listed weight, excluded because professional weight is refreshed mid-career.',
  { x: 0.7, y: 6.72, w: 11.93, h: 0.3, isTextBox: true, fontFace: B, fontSize: 11.5,
    italic: true, color: DIM2, margin: 0 });
s.addNotes('This is the slide I would want to be asked about. The trait persistence one is the most instructive: my first version ranked which college trait carries over best, and the ranking was almost entirely an artifact of how precisely each trait is measured. Once disattenuated, the ranking collapsed. I killed the finding rather than publish it.');

// ===========================================================================
// 11. WHY BELIEVE IT
// ===========================================================================
s = p.addSlide();
titleOn(s, 'Why believe it', 'Every draft class was held out in turn and projected by equations fit without it');

s.addChart(p.ChartType.bar, [
  { name: 'Projected gap', labels: ['2012','2013','2014','2015','2018','2021','2022'],
    values: [25.5, 27.1, 20.1, 23.2, 20.0, 22.0, 19.8] },
  { name: 'Actual gap',    labels: ['2012','2013','2014','2015','2018','2021','2022'],
    values: [16.6, 23.2, 19.0, 15.6, 11.6, 20.8, 27.1] },
], { x: 0.7, y: 1.85, w: 7.2, h: 3.4,
  chartColors: [DGOLD, STEEL],
  showValue: false,
  catAxisLabelColor: INK, valAxisLabelColor: MUT,
  catAxisLabelFontFace: B, catAxisLabelFontSize: 12,
  valAxisLabelFontFace: B, valAxisLabelFontSize: 11,
  valGridLine: { color: RULE, size: 1 }, catGridLine: { style: 'none' },
  showLegend: true, legendPos: 't', legendFontFace: B, legendFontSize: 12,
  showTitle: false, barGapWidthPct: 40 });
s.addText('Top projected quartile minus bottom quartile, Double-A offensive index. 7 of 7 gradeable classes had the top quartile ahead. Pooled, 115.4 against 96.0, p = 1.1e-11.',
  { x: 0.7, y: 5.32, w: 7.2, h: 0.6, isTextBox: true, fontFace: B, fontSize: 11.5,
    color: MUT, margin: 0 });
s.addText('A base R script with no packages rebuilds every headline number in this deck independently from the results files.',
  { x: 0.7, y: 6.0, w: 7.2, h: 0.6, isTextBox: true, fontFace: B, fontSize: 11.5,
    italic: true, color: MUT, margin: 0 });

stat(s, 8.4, 1.95, 4.23, '1.03x', 'worst case: realized error versus the error the tool advertises, across all 20 trait and level pairs');
stat(s, 8.4, 3.65, 4.23, '30 of 51', 'hypothesis tests in the study survive a 5% false discovery rate applied across all of them at once');
stat(s, 8.4, 5.35, 4.23, '0 of 1,000', 'shuffled drafts reproduced the draft position result. It sits 4.3 SD outside the placebo distribution');
s.addNotes('Three separate defences. Held-out class validation, a full multiplicity census rather than a selective one, and a permutation test on the headline result. 51 tests in total, 31 clear .05 on their own, 2.6 would be expected false if nothing were real, 30 survive Benjamini-Hochberg. That accounting is published, not summarized.');

// ===========================================================================
// 12. THE RECOMMENDATION
// ===========================================================================
s = p.addSlide();
titleOn(s, 'What to do with this',
  'Five changes a draft room could make on Monday');

const recs = [
  ['1', 'Discount college on-base hard',
   'A 70 point college on-base gap is about 17 points at Double-A. Very few processes discount that far.'],
  ['2', 'Adjust contact and on-base for schedule, below Triple-A only',
   'A top-third slate is worth about 1.9 points of college strikeout rate and 52 points of college on-base. Nothing survives at Triple-A.'],
  ['3', 'Stop discounting power for conference',
   'No schedule effect on power at any level above A-ball. A .300 isolated power in the Big South translates like a .300 in the SEC.'],
  ['4', 'Weight an amateur record at roughly one third once a full pro season exists',
   'The college line never goes to zero. Using both beats either alone in all eight trait and transition pairs tested.'],
  ['5', 'Quote a range, not a number',
   'Residual SD is .048 on Double-A power. Extreme projections should be shrunk about 13 percent toward the middle.'],
];
recs.forEach((r, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.7 + col * 6.13, y = 1.7 + row * 1.78;
  s.addShape(p.ShapeType.rect, { x, y, w: 5.8, h: 1.48, fill: { color: CREAM } });
  s.addText(r[0], { x: x + 0.22, y: y + 0.18, w: 0.55, h: 0.5, isTextBox: true,
    fontFace: B, fontSize: 28, bold: true, color: DGOLD, margin: 0 });
  s.addText(r[1], { x: x + 0.85, y: y + 0.16, w: 4.8, h: 0.5, isTextBox: true,
    fontFace: B, fontSize: 13.5, bold: true, color: INK, margin: 0 });
  s.addText(r[2], { x: x + 0.85, y: y + 0.63, w: 4.8, h: 0.78, isTextBox: true,
    fontFace: B, fontSize: 11.5, color: '3A342C', margin: 0 });
});
s.addShape(p.ShapeType.rect, { x: 6.83, y: 5.26, w: 5.8, h: 1.48, fill: { color: BLK } });
s.addText('The one line to remember', { x: 7.08, y: 5.45, w: 5.3, h: 0.35,
  isTextBox: true, fontFace: B, fontSize: 12, bold: true, color: GOLD, margin: 0 });
s.addText('A college stat line is a real measurement that has to be discounted hard, not a forecast of what a hitter becomes.',
  { x: 7.08, y: 5.83, w: 5.3, h: 0.85, isTextBox: true, fontFace: B, fontSize: 13.5,
    color: WHT, margin: 0 });
s.addNotes('This is the slide that matters. Everything else supports these five lines. The on-base schedule adjustment is the biggest single recommendation and the most likely to get pushback.');

// ===========================================================================
// 13. THE WATCHLIST
// ===========================================================================
s = p.addSlide();
titleOn(s, 'A list that can be graded',
  '1,213 college hitters projected to a Double-A offensive index, dated 10 September 2026 and frozen');

s.addTable([
  [{ text: '#', options: { bold: true, color: DGOLD } },
   { text: 'Hitter', options: { bold: true, color: DGOLD } },
   { text: 'School', options: { bold: true, color: DGOLD } },
   { text: 'OBP', options: { bold: true, color: DGOLD, align: 'right' } },
   { text: 'ISO', options: { bold: true, color: DGOLD, align: 'right' } },
   { text: 'K%', options: { bold: true, color: DGOLD, align: 'right' } },
   { text: 'Proj. index', options: { bold: true, color: DGOLD, align: 'right' } }],
  ...[
    ['1', 'Landon Hairston', 'Arizona St.', '.509', '.460', '9.3', '124.4'],
    ['2', 'Tague Davis', 'Louisville', '.443', '.494', '25.6', '119.9'],
    ['3', 'Blake Primrose', 'Saint Joseph’s', '.506', '.464', '20.9', '119.3'],
    ['4', 'Jorsixt Jimenez', 'Tennessee Tech', '.483', '.416', '16.0', '117.2'],
    ['5', 'Gavin Kelly', 'West Virginia', '.477', '.343', '14.8', '115.5'],
    ['6', 'Quinton Coats', 'Cincinnati', '.430', '.399', '27.8', '113.5'],
    ['7', 'John Paul Head', 'UAB', '.457', '.382', '17.8', '113.3'],
    ['8', 'Eli Stephens', 'Mercer', '.476', '.374', '24.2', '113.1'],
  ].map(r => r.map((c, i) => (i >= 3
    ? { text: c, options: { align: 'right', bold: i === 6 } }
    : { text: c }))),
], { x: 0.7, y: 1.8, w: 7.4, colW: [0.4, 2.0, 1.9, 0.75, 0.75, 0.7, 0.9],
  rowH: 0.33, fontFace: B, fontSize: 11.5, color: INK, valign: 'middle',
  border: { type: 'solid', color: RULE, pt: 0.5 },
  fill: { color: 'FFFFFF' }, align: 'left', margin: [2, 5, 2, 5] });
s.addText('League average index is 100. The full list, the tier assignments and a scouting question per hitter are published on the study page.',
  { x: 0.7, y: 5.0, w: 7.4, h: 0.5, isTextBox: true, fontFace: B, fontSize: 11,
    color: MUT, margin: 0 });

kicker(s, 8.4, 1.82, 4.23, 'THE TIERS');
const tiers2 = [['Tier A', '25', '111.6'], ['Tier B', '50', '104.9'],
                ['Tier C', '75', '100.4'], ['The rest', '1,063', '86.4']];
s.addText([
  { text: 'Tier'.padEnd(12) + 'n'.padEnd(9) + 'Mean index',
    options: { fontSize: 12.5, color: GREY, breakLine: true } },
].concat(tiers2.map((t, i) => ({
  text: t[0].padEnd(12) + t[1].padEnd(9) + t[2],
  options: { fontSize: 12.5, color: INK, bold: i === 0, breakLine: i < tiers2.length - 1 },
}))), { x: 8.4, y: 2.25, w: 4.3, h: 1.3, isTextBox: true, fontFace: 'Courier New',
  margin: 0, lineSpacingMultiple: 1.25 });

s.addShape(p.ShapeType.rect, { x: 8.4, y: 3.88, w: 4.23, h: 1.55, fill: { color: CREAM2 } });
s.addText('Why a frozen list is the point', { x: 8.65, y: 4.03, w: 3.75, h: 0.3,
  isTextBox: true, fontFace: B, fontSize: 12.5, bold: true, color: INK, margin: 0 });
s.addText('Anything can be backfit to history. A dated list with the grading rule written in advance cannot. This one is either right or it is not, and there is no version of it that gets quietly revised later.',
  { x: 8.65, y: 4.37, w: 3.75, h: 1.0, isTextBox: true, fontFace: B, fontSize: 11.5,
    color: '3A342C', margin: 0 });

s.addShape(p.ShapeType.rect, { x: 0.7, y: 5.75, w: 11.93, h: 1.2, fill: { color: BLK } });
s.addText([
  { text: 'The credibility mechanism. ', options: { bold: true, color: GOLD } },
  { text: 'The same tiering procedure, applied to the completed classes, separated the top and bottom quartile in 7 of 7 gradeable ones. The forward list is the same procedure with nothing known. First checkpoint is the July 2027 draft: do the higher tiers get taken earlier? Final checkpoint is around 2031, against actual Double-A performance.',
    options: { color: DIM } },
], { x: 0.95, y: 5.92, w: 11.43, h: 0.95, isTextBox: true, fontFace: B, fontSize: 12.5,
  margin: 0 });
s.addNotes('Nineteen of these are what the study calls sleepers: hitters the model likes who carry no published industry rank. Those are the interesting ones, because that is where a public model can actually disagree with a board rather than agree with it expensively.');

// ===========================================================================
// 14. WHAT IS NEXT
// ===========================================================================
s = p.addSlide();
s.background = { color: BLK };
titleDark(s, 'What is next', 'One thing I can do alone, and one thing I cannot');

s.addShape(p.ShapeType.rect, { x: M, y: 1.75, w: 5.8, h: 4.2, fill: { color: '25252A' } });
kicker(s, 1.0, 2.0, 5.3, 'ALONE, AND ALREADY RUNNING', true);
s.addText([
  { text: 'The public study stays public.\n',
    options: { fontSize: 15, bold: true, color: WHT, breakLine: true } },
  { text: 'Published in R on my own domain, every figure traced to a results file, every headline number independently rebuilt by a base R script with no packages.\n\n',
    options: { fontSize: 13, color: DIM, breakLine: true } },
  { text: 'The 2027 list is dated and frozen.\n',
    options: { fontSize: 15, bold: true, color: WHT, breakLine: true } },
  { text: 'Scored first against the July 2027 draft, then against actual Double-A performance around 2031. The grading rule is already written down.',
    options: { fontSize: 13, color: DIM } },
], { x: 1.0, y: 2.45, w: 5.3, h: 3.3, isTextBox: true, fontFace: B, margin: 0 });

s.addShape(p.ShapeType.rect, { x: 6.83, y: 1.75, w: 5.8, h: 4.2, fill: { color: '25252A' } });
kicker(s, 7.13, 2.0, 5.2, 'THE ONE THING PUBLIC DATA CANNOT DO', true);
s.addText([
  { text: '59 percent of the knowable power signal is missing from a college stat line, and there is no public ball-tracking on college seasons.\n\n',
    options: { fontSize: 13, color: WHT, breakLine: true } },
  { text: 'The ask is small.\n',
    options: { fontSize: 15, bold: true, color: GOLD, breakLine: true } },
  { text: 'One row per drafted college hitter, 2021 to 2025: batted-ball count, average exit velocity, 90th percentile exit velocity, hard-hit count, and bat speed where it exists. Not max exit velocity, which is an order statistic and rises with playing time.\n\n',
    options: { fontSize: 13, color: DIM, breakLine: true } },
  { text: 'That file tests the 14 recoverable points directly. It would stay internal, which keeps the public version clean.',
    options: { fontSize: 13, color: DIM } },
], { x: 7.13, y: 2.45, w: 5.2, h: 3.3, isTextBox: true, fontFace: B, margin: 0 });

s.addText('Built entirely on public records. NCAA season statistics and play-by-play, the MLB Stats API, Baseball Savant. No club or proprietary data anywhere in the study.',
  { x: M, y: 6.18, w: 11.93, h: 0.5, isTextBox: true, fontFace: B, fontSize: 12,
    italic: true, color: DIM2, margin: 0 });
s.addText('ANDREW RENTERIA   ·   SEPTEMBER 2026', { x: M, y: 6.7, w: 11.93, h: 0.3,
  isTextBox: true, fontFace: B, fontSize: 10.5, color: '7A736A', margin: 0,
  charSpacing: 1.2 });
s.addNotes('Close on the ask. The public version stays shareable and is the portfolio piece. The tracking extension becomes an internal memo.\n\nWHY THE ASK IS SPECIFICALLY EXIT VELOCITY: the study does not just size the missing power signal, it identifies it. Public Statcast shows the translator\u2019s miss lines up with measured contact quality at every level, and that exit velocity absorbs draft position when both are entered together. So the request is not a hunch about what might help. It is the direct measurement of the thing the residual is already pointing at.\n\nIf the answer is no, the study still stands on what it has, and I would rather hear where the argument is weakest.');

p.writeFile({ fileName: '/root/cht2/deck/college_hitter_translation.pptx' })
 .then(f => console.log('wrote', f));
