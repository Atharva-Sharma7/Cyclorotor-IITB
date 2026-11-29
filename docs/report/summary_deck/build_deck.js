// CycloDrone-M2 Stage 2 summary deck (1_CycloDrone-M2_Summary.pptx), 29 Nov 2026.
// Source: docs/report/SUMMARY_PPT_BRIEF.md (cad-v21_3 d0b47c3), numbers exactly as written there and in
// cad/v21_3/design_point_v21_3.json; links from docs/report/EVIDENCE_LINKS.md. Images: docs/report/ppt_assets/.
// Factual wording agreed with Atharva on 29 Nov (REPORT_STYLE boundaries): slide 7 uncertainty caveat, slide 8 both
// tailwind flow states, slide 10 open items, slide 11 crosswind drive exceedance, slide 16 repository root.
// Build (from the repository root, after npm install in this folder):
//   node docs/report/summary_deck/build_deck.js
// ASSETS_DIR: the 11 images (default docs/report/ppt_assets, on cad-v21_3 and main after the merge).
// DECK_OUT: the output file (default docs/report/1_CycloDrone-M2_Summary.pptx).
// Then postprocess.js writes the theme colours and keeps one copy of each identical image.
// Check: python docs/report/summary_deck/check_deck.py docs/report/1_CycloDrone-M2_Summary.pptx --assets <ASSETS_DIR>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyThemeColors, dedupeMedia } = require("./postprocess");

const OUT = process.env.DECK_OUT || path.join(__dirname, "..", "1_CycloDrone-M2_Summary.pptx");
const ASSETS = process.env.ASSETS_DIR || path.join(__dirname, "..", "ppt_assets");
const A = (f) => path.join(ASSETS, f);

// ---------------------------------------------------------------- theme (dark, matching the repo animations)
const HEX = { bg: "0D1117", card: "161B22", line: "30363D", text: "E6EDF3", muted: "8B949E",
  blue: "58A6FF", orange: "F0883E", green: "3FB950", red: "F85149", purple: "D2A8FF", sky: "79C0FF" };
const THEME = {
  name: "CycloDrone Dark", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: HEX.text, lt1: HEX.bg, dk2: HEX.muted, lt2: HEX.card, accent1: HEX.blue, accent2: HEX.orange,
    accent3: HEX.green, accent4: HEX.red, accent5: HEX.purple, accent6: HEX.sky, hlink: HEX.blue, folHlink: HEX.purple },
};

// ---------------------------------------------------------------- evidence links (EVIDENCE_LINKS.md)
const L = {
  pack: "https://drive.google.com/drive/folders/1Yf2KuEzN20y1UnuLH4Pfy44ckcNuJeG1",
  index: "https://drive.google.com/file/d/1p7RT8pE-uoJE_gSVSeZm4dCUbFaC6cJE/view",
  repo: "https://github.com/Atharva-Sharma7/Cyclorotor-IITB",
  dp: "https://drive.google.com/file/d/1FHcphVrw3ufCzlRLweIP-5z8lVQ7QLbI/view",
  revs: "https://drive.google.com/file/d/1GXq-rOHeXk4IYyI8PiKSoVawBovHiDx9/view",
  of: "https://drive.google.com/file/d/1AwKQAtoIi8kEXpwCablQFxARFLFhjuGK/view",
  flhover: "https://drive.google.com/file/d/17peP3QvVQz5Oi-8VYT77wkFRie-Rm3Wt/view",
  cmp: "https://drive.google.com/file/d/1wl-5ISNyK2ogDOPWlacsAxgi0Bm8gK7l/view",
  wind: "https://drive.google.com/drive/folders/1aBGfqbxo1dum3x6KYza4TOdTtso0ZJGc",
  fe: "https://drive.google.com/drive/folders/1rSeaQq3jjndIJVUwM2MWHxC0lXh1xX1F",
  plan: "https://drive.google.com/file/d/1eWjd68yWEGYT-Hvg5MAFw2rQAiqanq1X/view",
  bom: "https://drive.google.com/file/d/1aOO5NGGWocu-pYHqmLFCjt8jhdkPlctI/view",
  step: "https://drive.google.com/file/d/1ZXGThdhlGR429PL1CoDh11q-f0fOnAeD/view",
  mass: "https://drive.google.com/file/d/1LDFLpMZwW7J4TA8XVa5voG2Ytluv0Xhp/view",
  s01: "https://drive.google.com/file/d/1zu4575yfFJHR-Qjlp3r4w8FkgG6QKrXs/view",
  s05: "https://drive.google.com/file/d/1SxQK8GqROz7A8a_MPaexL9HR8ike-kJk/view",
  s06: "https://drive.google.com/file/d/1YHAA8xEAxlOD49wGYiZ1jS2hOroNJBXy/view",
  // GitHub copies on main of files the Drive pack does not hold (Atharva, 30 Nov; open signed out)
  unum: "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/cfd/results/unum_v21_3.txt",
  drive: "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/docs/report/drive_margin_wind_v21_3.md",
  results: "https://github.com/Atharva-Sharma7/Cyclorotor-IITB/blob/main/tools/fea/rerun_2026_11_26/RESULTS_v21_3.md",
};

// ---------------------------------------------------------------- helpers
function imgSize(p) {
  const b = fs.readFileSync(p);
  if (b.slice(1, 4).toString() === "PNG") return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
  if (b.slice(0, 3).toString() === "GIF") return { w: b.readUInt16LE(6), h: b.readUInt16LE(8) };
  throw new Error("unknown image type " + p);
}
// A number and its unit or % never break across lines: the space becomes U+00A0 (check_deck.py, check "nbsp").
const NBSP_RE = /(\d) (?=(?:%|N|g|mm|rpm|s|A|W|MPa|m\/s)(?![A-Za-z]))/g;
const nbsp = (s) => (typeof s === "string" ? s.replace(NBSP_RE, "$1 ") : s);
// Every slide applies nbsp() to its text runs, chart series names, category labels and chart/axis titles.
function withNbsp(slide) {
  const addText = slide.addText.bind(slide);
  slide.addText = (text, opts) =>
    addText(Array.isArray(text) ? text.map((run) => Object.assign({}, run, { text: nbsp(run.text) })) : nbsp(text), opts);
  const addChart = slide.addChart.bind(slide);
  slide.addChart = (type, data, opts) => {
    const series = data.map((d) => Object.assign({}, d, { name: nbsp(d.name) }, d.labels ? { labels: d.labels.map(nbsp) } : {}));
    const o = Object.assign({}, opts);
    for (const k of ["title", "catAxisTitle", "valAxisTitle"]) if (o[k]) o[k] = nbsp(o[k]);
    return addChart(type, series, o);
  };
  return slide;
}
function fitImage(slide, file, x, y, w, h, opts = {}) {
  const s = imgSize(A(file));
  const r = Math.min(w / s.w, h / s.h);
  const iw = s.w * r, ih = s.h * r;
  slide.addImage({ path: A(file), x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih,
    altText: opts.alt || file, objectName: opts.name || file });
}
// Show only part of a picture: keep = {l, r, t, b} are the fractions of the full image where the kept part starts
// and ends (left to right, top to bottom); the kept part is fitted into the box x, y, w, h and centred.
function cropImage(slide, file, x, y, w, h, keep, opts = {}) {
  const s = imgSize(A(file));
  const kw = s.w * (keep.r - keep.l), kh = s.h * (keep.b - keep.t);
  const scale = Math.min(w / kw, h / kh); // inches per pixel
  const dw = kw * scale, dh = kh * scale;
  slide.addImage({ path: A(file), x: x + (w - dw) / 2, y: y + (h - dh) / 2, w: s.w * scale, h: s.h * scale,
    sizing: { type: "crop", x: s.w * keep.l * scale, y: s.h * keep.t * scale, w: dw, h: dh },
    altText: opts.alt || file, objectName: opts.name || file });
}
function card(slide, x, y, w, h, name) {
  slide.addShape("roundRect", { x, y, w, h, fill: { color: HEX.card }, line: { color: HEX.line, width: 0.75 },
    rectRadius: 0.08, objectName: name || "card" });
}
function bigNumber(slide, x, y, w, value, label, color, name) {
  slide.addText([
    { text: value, options: { fontSize: 44, bold: true, color, breakLine: true } },
    { text: label, options: { fontSize: 14, color: HEX.muted } },
  ], { x, y, w, h: 1.35, margin: 0, valign: "top", isTextBox: true, objectName: name || "big number" });
}
function evidence(slide, links) {
  const runs = [{ text: "Evidence: ", options: { color: HEX.muted } }];
  links.forEach(([label, url], i) => {
    if (i) runs.push({ text: "  ·  ", options: { color: HEX.muted } });
    runs.push({ text: label, options: { color: HEX.blue, hyperlink: { url, tooltip: url } } });
  });
  slide.addText(runs, { x: 0.5, y: 6.98, w: 10.6, h: 0.32, fontSize: 11, margin: 0, valign: "middle",
    isTextBox: true, objectName: "evidence" });
}
const AX = (extra = {}) => Object.assign({
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  titleFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  valGridLine: { color: HEX.line, size: 0.5 }, catGridLine: { style: "none" },
  catAxisLineColor: HEX.line, valAxisLineColor: HEX.line,
  dataLabelColor: HEX.text, dataLabelFontSize: 11, titleColor: HEX.text, titleFontSize: 13,
  legendColor: HEX.text, legendFontSize: 11,
}, extra);

// ---------------------------------------------------------------- deck
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";                       // 13.33 x 7.5 in
pres.author = "Team VAYU CRAFT";
pres.title = "CycloDrone-M2 Stage 2 summary";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "TITLE",
  background: { color: HEX.bg },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 4.4, w: 12.1, h: 1.45, fontSize: 40,
      bold: true, color: C.text1, align: "left", valign: "top" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 6.0, w: 12.1, h: 0.6, fontSize: 16,
      color: C.text2, align: "left", valign: "top" }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: HEX.bg },
  margin: [0.5, 0.5, 0.6, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 12.33, h: 0.85, fontSize: 30,
      bold: true, color: C.text1, align: "left", valign: "middle" }, text: "" } },
    { text: { text: "CycloDrone-M2 · Stage 2", options: { x: 9.6, y: 6.98, w: 2.7, h: 0.32, fontSize: 10,
      color: C.text2, align: "right", valign: "middle", margin: 0 } } },
  ],
  slideNumber: { x: 12.4, y: 6.98, w: 0.45, h: 0.32, fontSize: 10, color: HEX.muted, align: "right" },
});

const S = (section, master = "CONTENT") => withNbsp(pres.addSlide({ masterName: master, sectionTitle: section }));

// ===== 1. Title
pres.addSection({ title: "Opening" });
let s = S("Opening", "TITLE");
fitImage(s, "s01_cyclorotor_3d.gif", 3.2, 0.35, 6.9, 4.05, { alt: "Animated 3D view of the CycloDrone-M2 rotor", name: "rotor animation" });
s.addText("CycloDrone-M2: a build-ready cyclorotor propulsion module", { placeholder: "title" });
s.addText("Team VAYU CRAFT · TM-68617291604 · IIT Bombay PUSHPAK Grand Challenge 2026 · CycloProp Stage 2", { placeholder: "body" });
s.addNotes("Four blades, pitching once per revolution, driven by a four-bar from a single eccentric. Everything you see moves exactly as the CAD model does.");

// ===== 2. Requirements
pres.addSection({ title: "Requirement and design" });
s = S("Requirement and design");
s.addText("Every requirement is met with margin", { placeholder: "title" });
bigNumber(s, 0.5, 1.45, 3.9, "14.84 N", "thrust (target ≥ 10 N): +48 %", HEX.blue, "thrust");
bigNumber(s, 0.5, 2.95, 3.9, "T/W 2.797", "target > 2.5: +12 % (low edge 2.607)", HEX.green, "T/W");
bigNumber(s, 0.5, 4.45, 3.9, "360°", "thrust vectoring, no tilting parts", HEX.orange, "vectoring");
card(s, 4.6, 1.45, 3.95, 5.2, "thrust chart card");
s.addChart(pres.charts.BAR, [{ name: "Thrust (N)", labels: ["Target", "Achieved, central", "Achieved, low edge"], values: [10, 14.84, 13.83] }],
  AX({ x: 4.75, y: 1.6, w: 3.65, h: 4.9, barDir: "col", chartColors: [HEX.muted, HEX.blue, HEX.sky], showValue: true,
    dataLabelPosition: "outEnd", dataLabelFormatCode: "General", showLegend: false, showTitle: true, title: "Thrust (N)",
    valAxisMinVal: 0, valAxisMaxVal: 18, catAxisLabelFontSize: 10, objectName: "thrust chart" }));
card(s, 8.85, 1.45, 3.98, 5.2, "T/W chart card");
s.addChart(pres.charts.BAR, [{ name: "T/W", labels: ["Target", "Achieved, central", "Achieved, low edge"], values: [2.5, 2.797, 2.607] }],
  AX({ x: 9.0, y: 1.6, w: 3.68, h: 4.9, barDir: "col", chartColors: [HEX.muted, HEX.green, "7EE787"], showValue: true,
    dataLabelPosition: "outEnd", showLegend: false, showTitle: true, title: "Thrust-to-weight", valAxisMinVal: 0, valAxisMaxVal: 3.2,
    dataLabelFormatCode: "General", catAxisLabelFontSize: 10, objectName: "T/W chart" }));
evidence(s, [["design_point_v21_3.json", L.dp]]);
s.addNotes("Both headline requirements are met with margin. Thrust 14.84 N is the central prediction at 2485 rpm, the low end of the governed 2495 ± 10 rpm (band 13.83-15.88 N); even the low edge of the band, 13.83 N, is well above the 10 N target. Thrust-to-weight 2.797 central and 2.607 at the low edge against the > 2.5 requirement, for the expected build mass of 540.9 g. Vectoring is 360 degrees by rotating the eccentric, with no tilting parts.");

// ===== 3. Module
s = S("Requirement and design");
s.addText("One compact module: rotor, linkage, vectoring and drive", { placeholder: "title" });
card(s, 0.5, 1.4, 7.9, 5.3, "drawing card");
// cropped to the two section views and the vehicle-interface note: no border, no title block (brief: "crop to the views")
cropImage(s, "drawing_01_general_arrangement.png", 0.6, 1.5, 7.7, 5.1, { l: 0.026, r: 0.88, t: 0.145, b: 0.829 },
  { alt: "Drawing sheet 01, general arrangement of the CycloDrone-M2 module: sections A-A and B-B", name: "drawing 01" });
card(s, 8.7, 1.4, 4.13, 5.3, "spec card");
s.addText([
  { text: "Rotor", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "4 blades NACA 0015, chord 70, span 250, R 110 mm", options: { breakLine: true } },
  { text: "Speed", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "2495 ± 10 rpm, governed", options: { breakLine: true } },
  { text: "Mass", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "530.8 g CAD / 540.9 g build", options: { breakLine: true } },
  { text: "Drive", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "V2812 KV925 + Gates 2MGT 5.5 : 1 belt", options: { breakLine: true } },
  { text: "Vectoring", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "Pololu #5200 gearmotor", options: { breakLine: true } },
  { text: "Shaft", options: { bold: true, color: HEX.blue, breakLine: true } },
  { text: "CFRP shaft on an SKF 61804 pair" },
], { x: 8.95, y: 1.6, w: 3.7, h: 4.9, fontSize: 14, color: HEX.text, valign: "top", margin: 0, paraSpaceAfter: 3,
  isTextBox: true, objectName: "spec column" });
evidence(s, [["sheet 01, general arrangement", L.s01], ["STEP model", L.step]]);
s.addNotes("The load path: rotor, then the CFRP shaft, the bearing cartridge, the frame, and the six M3 bolts of the vehicle interface. The module is 530.8 g in CAD and 540.9 g expected as built.");

// ===== 4. Kinematics
s = S("Requirement and design");
s.addText("A four-bar turns one eccentric into the whole pitch schedule", { placeholder: "title" });
card(s, 0.5, 1.4, 5.2, 5.3, "animation card");
fitImage(s, "s04_cyclorotor_top_view_vectoring.gif", 0.6, 1.5, 5.0, 5.1, { alt: "Animated top view: blade pitch over a revolution, then 360-degree vectoring", name: "kinematics animation" });
card(s, 6.0, 1.4, 6.83, 5.3, "pitch chart card");
const az = [0, 30, 60, 90, 120, 150, 165, 180, 210, 240, 270, 300, 330, 345, 360];
const pitch = [45.1, 33.5, 14.3, -3.9, -17.9, -25.8, -27.1, -26.4, -19.3, -6.0, 10.6, 27.8, 41.6, 45.2, 45.1];
s.addChart(pres.charts.SCATTER, [{ name: "Azimuth (°)", values: az }, { name: "Blade pitch (°)", values: pitch }],
  AX({ x: 6.15, y: 1.55, w: 6.5, h: 4.15, chartColors: [HEX.orange], lineSize: 2.5, lineDataSymbol: "circle",
    lineDataSymbolSize: 6, showLegend: false, showTitle: true, title: "Blade pitch over one revolution (CAD four-bar, e 14 mm)",
    valAxisMinVal: -40, valAxisMaxVal: 60, valAxisCrossesAt: -40, catAxisMinVal: 0, catAxisMaxVal: 360, catAxisMajorUnit: 30,
    catAxisTitle: "Azimuth (°)", showCatAxisTitle: true, catAxisTitleColor: HEX.muted,
    catAxisTitleFontSize: 11, valAxisTitle: "Pitch (°)", showValAxisTitle: true, valAxisTitleColor: HEX.muted, valAxisTitleFontSize: 11,
    objectName: "pitch chart" }));
s.addText("+45.70° / −27.13°  ·  crank 25 mm  ·  rod 115.08 mm  ·  eccentric 14 mm", { x: 6.2, y: 5.85, w: 6.45, h: 0.6,
  fontSize: 14, bold: true, color: HEX.text, margin: 0, valign: "middle", isTextBox: true, objectName: "kinematics callout" });
evidence(s, [["sheet 05, crank and pitch rod", L.s05]]);
s.addNotes("Rotating the eccentric with the turntable rotates the whole pitch schedule, so the thrust vectors through 360 degrees with no tilting parts. The schedule runs from +45.70 to -27.13 degrees with a 25 mm crank, 115.08 mm rods and a 14 mm eccentric.");

// ===== 5. Workflow
s = S("Requirement and design");
s.addText("A margin-based workflow with one source of truth", { placeholder: "title" });
const steps = [
  ["Requirements", "5 × 5 risk matrix"],
  ["Pareto trade study + constrained optimisation", "Pareto front · constrained design optimisation · one-factor-at-a-time study"],
  ["Parametric CAD, single source of truth", "digital-mock-up collision sweep"],
  ["Two-code CFD", "URANS k-ω SST · Grid Convergence Index · RSS uncertainty budget (ASME V&V 20 style)"],
  ["FE + modal + balancing", "critical-plane Goodman · Campbell / Dunkerley / Rayleigh · ISO 21940-11 balancing"],
  ["Drive and control check", "PD / PI control"],
  ["DFMA + costed BOM", "ISO 286 fits"],
  ["Build package", "9 drawing sheets · STEP · assembly plan"],
];
const bw = 2.75, bh = 1.0, gx = 0.43, x0 = 0.5, ys = [1.55, 4.15];
steps.forEach(([head, methods], i) => {
  const row = Math.floor(i / 4), col = i % 4;
  const x = x0 + col * (bw + gx), y = ys[row];
  s.addShape("roundRect", { x, y, w: bw, h: bh, fill: { color: HEX.card }, line: { color: i === 2 ? HEX.blue : HEX.line, width: i === 2 ? 1.5 : 0.75 },
    rectRadius: 0.08, objectName: "step " + (i + 1) });
  s.addText(head, { x: x + 0.1, y, w: bw - 0.2, h: bh, fontSize: 14, bold: true, color: HEX.text, align: "center", valign: "middle",
    margin: 0, isTextBox: true, objectName: "step text " + (i + 1) });
  s.addText(methods, { x, y: y + bh + 0.08, w: bw, h: 1.0, fontSize: 11, color: HEX.muted, align: "center", valign: "top",
    margin: 0, isTextBox: true, objectName: "methods " + (i + 1) });
  if (col < 3) s.addShape("rightArrow", { x: x + bw + 0.07, y: y + bh / 2 - 0.13, w: gx - 0.14, h: 0.26, fill: { color: HEX.blue },
    line: { color: HEX.blue, width: 0 }, objectName: "arrow " + (i + 1) });
});
s.addShape("line", { x: x0 + 3 * (bw + gx) + bw / 2, y: ys[0] + bh + 1.05, w: 0, h: 0.35, line: { color: HEX.blue, width: 1.5 }, objectName: "wrap line 1" });
s.addShape("line", { x: x0 + bw / 2, y: ys[0] + bh + 1.4, w: 3 * (bw + gx), h: 0, line: { color: HEX.blue, width: 1.5 }, objectName: "wrap line 2" });
s.addShape("line", { x: x0 + bw / 2, y: ys[0] + bh + 1.4, w: 0, h: 0.2, line: { color: HEX.blue, width: 1.5, endArrowType: "triangle" }, objectName: "wrap line 3" });
evidence(s, [["index of the evidence pack", L.index], ["project repository", L.repo]]);
s.addNotes("Methods named as in METHODS_NAMED.md; only methods actually used. The parametric CAD is the single source of truth: every model, mesh and drawing is generated from it.");

// ===== 6. Two codes
pres.addSection({ title: "Aerodynamics" });
s = S("Aerodynamics");
s.addText("Two independent CFD codes agree within 0.4 %", { placeholder: "title" });
bigNumber(s, 0.5, 1.45, 4.2, "−0.4 %", "OpenFOAM 15.61 N vs Fluent 15.68 N, hover at 2495 rpm, 2D", HEX.green, "two-code number");
const th = (t) => ({ text: nbsp(t), options: { bold: true, color: HEX.text, fill: { color: HEX.card } } });
const td = (t) => ({ text: nbsp(t), options: { color: HEX.text } });
s.addTable([
  [th(""), th("OpenFOAM 14"), th("Ansys Fluent 2026 R1")],
  [td("Model"), td("2D URANS, k-ω SST"), td("2D URANS, k-ω SST")],
  [td("Motion"), td("rotating cage + 4 pitching zones, sliding interfaces"), td("sliding mesh, pitch law in a UDF")],
  [td("Mesh"), td("248,194 cells (O-grid)"), td("247,990 cells")],
  [td("Time step"), td("adaptive, Courant ≤ 12"), td("1° per step")],
], { x: 0.5, y: 3.15, w: 6.6, colW: [1.25, 2.75, 2.6], fontSize: 12, fontFace: "Calibri", border: { type: "solid", pt: 0.75, color: HEX.line },
  fill: { color: HEX.bg }, valign: "middle", rowH: 0.62, objectName: "code comparison table" });
card(s, 7.4, 1.4, 5.43, 5.3, "contour card");
fitImage(s, "s06_pressure_contour_case3.png", 7.5, 1.5, 5.23, 4.7, { alt: "Fluent pressure field around the rotor, wind case T2", name: "pressure contour" });
s.addText("Fluent pressure field, wind case T2 (2 m/s)", { x: 7.5, y: 6.25, w: 5.23, h: 0.35, fontSize: 11, color: HEX.muted,
  align: "center", margin: 0, isTextBox: true, objectName: "contour caption" });
evidence(s, [["OpenFOAM hover", L.of], ["Fluent hover", L.flhover]]);
s.addNotes("Two independent codes with different meshing, motion and time-stepping approaches predict the same hover thrust within 0.4 %: OpenFOAM 15.61 N against Fluent 15.68 N, 2D, at 2495 rpm.");

// ===== 7. Uncertainty
s = S("Aerodynamics");
s.addText("The thrust prediction is converged: 1.58 % numerical uncertainty", { placeholder: "title" });
card(s, 0.5, 1.4, 5.3, 4.62, "budget card");
s.addChart(pres.charts.BAR, [{ name: "Uncertainty (%)", labels: ["Statistics", "Grid", "Time step", "Outer iterations", "RSS total"], values: [0.25, 1.56, 0.11, 0.0, 1.58] }],
  AX({ x: 0.65, y: 1.55, w: 5.0, h: 4.32, barDir: "col", chartColors: [HEX.muted, HEX.muted, HEX.muted, HEX.muted, HEX.blue],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", showLegend: false, showTitle: true,
    title: "Thrust uncertainty budget (%)", valAxisMinVal: 0, valAxisMaxVal: 2, catAxisLabelFontSize: 10, objectName: "budget chart" }));
card(s, 6.05, 1.4, 6.78, 4.62, "settling card");
const revs = [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const thr = [12.898, 12.974, 13.021, 13.049, 13.069, 13.249, 13.315, 13.262, 13.369, 13.28, 13.188, 13.183];
s.addChart(pres.charts.LINE, [
  { name: "Thrust per revolution (N, 2D)", labels: revs.map(String), values: thr },
  { name: "Settled mean, revs 13-20", labels: revs.map(String), values: revs.map((r) => (r >= 13 ? 13.239 : null)) },
], AX({ x: 6.2, y: 1.55, w: 6.48, h: 4.32, chartColors: [HEX.blue, HEX.green], lineSize: 2.25, lineDataSymbol: "circle",
  lineDataSymbolSize: 5, showLegend: true, legendPos: "b", showTitle: true, title: "20-revolution production run",
  valAxisMinVal: 12.8, valAxisMaxVal: 13.5, valAxisLabelFormatCode: "0.0", catAxisTitle: "Revolution", showCatAxisTitle: true,
  catAxisTitleColor: HEX.muted, catAxisTitleFontSize: 11, objectName: "settling chart" }));
s.addText([
  { text: "Settled mean (revs 13-20) 13.239 N · drift +0.04 %/rev · affinity-law scaling checked within 0.5 %", options: { color: HEX.text, breakLine: true } },
  { text: "Grid term from two grids; 2.6 % is the conservative alternative. Power: the production mesh reads about 5 % low, so the power band carries +5 %.", options: { color: HEX.muted, fontSize: 11 } },
], { x: 0.5, y: 6.2, w: 12.33, h: 0.7, fontSize: 13, margin: 0, valign: "top", isTextBox: true, objectName: "uncertainty notes" });
evidence(s, [["revs_9_20.txt", L.revs], ["unum_v21_3.txt", L.unum]]);
s.addNotes("Numerical uncertainty 1.58 % on thrust: statistics, grid, time step and iterations combined by RSS. The production run was extended to 20 revolutions until the drift settled; the settled mean over revolutions 13-20 is used. The grid term comes from two grids, so 1.58 % is what two grids allow; with the conservative 2.6 % the band would be 13.69-16.04 N (T/W low edge 2.580 at 540.9 g). For power, the production mesh reads about 5 % low against the finer mesh, so the power band carries +5 %.");

// ===== 8. Wind study
s = S("Aerodynamics");
s.addText("The rotor was simulated in wind from every direction", { placeholder: "title" });
card(s, 0.5, 1.4, 6.9, 5.3, "wind chart card");
// brief order, top to bottom (a bar chart draws the first category at the bottom, so the list is reversed);
// T4 is drawn in both flow states (orange): on the thrust axis +27.2 %, matched to OpenFOAM -38.0 % (slide 9)
const wind = [["H2 · 2 m/s head", -11.1], ["H4 · 4 m/s head", -15.9], ["T2 · 2 m/s tail", 2.2], ["T4 · 4 m/s tail, on the thrust axis", 27.2],
  ["T4m · 4 m/s tail, matched set-up", -38.0], ["C+4 · 4 m/s cross (+n)", 113.5], ["C−4 · 4 m/s cross (−n)", -13.1],
  ["O+45 · 4 m/s oblique", 50.9], ["O−45 · 4 m/s oblique", -16.7]].reverse();
const windColor = wind.map(([k, v]) => (k.startsWith("T4") ? HEX.orange : v < 0 ? HEX.red : HEX.blue));
s.addChart(pres.charts.BAR, [{ name: "Thrust vs hover (%)", labels: wind.map((w) => w[0]), values: wind.map((w) => w[1]) }],
  AX({ x: 0.6, y: 1.5, w: 6.7, h: 5.1, barDir: "bar", chartColors: windColor, showValue: true, catAxisLabelPos: "low",
    dataLabelPosition: "outEnd", dataLabelFormatCode: "+0.0;−0.0", showLegend: false, showTitle: true, title: "Thrust against hover (%), Fluent, 2D",
    valAxisMinVal: -60, valAxisMaxVal: 140, catAxisLabelFontSize: 10, objectName: "wind chart" }));
card(s, 7.65, 1.4, 5.18, 3.05, "velocity card");
fitImage(s, "s08_velocity_Cplus4.png", 7.75, 1.5, 2.45, 2.45, { alt: "Velocity field, crosswind C+4", name: "C+4 velocity" });
fitImage(s, "s08_velocity_Cminus4.png", 10.28, 1.5, 2.45, 2.45, { alt: "Velocity field, crosswind C-4", name: "C-4 velocity" });
s.addText("C+4", { x: 7.75, y: 3.98, w: 2.45, h: 0.35, fontSize: 11, color: HEX.muted, align: "center", margin: 0, isTextBox: true, objectName: "C+4 caption" });
s.addText("C−4", { x: 10.28, y: 3.98, w: 2.45, h: 0.35, fontSize: 11, color: HEX.muted, align: "center", margin: 0, isTextBox: true, objectName: "C-4 caption" });
s.addText([
  { text: "The rotor turns one way, so wind on the advancing side boosts thrust: a rotation-direction asymmetry predicted from C±4 and confirmed by O+45.", options: { breakLine: true } },
  { text: "Orange: a 4 m/s tailwind is descent-like and state-sensitive, from −38 to +27 % (slide 9).", options: { color: HEX.muted, fontSize: 12 } },
], { x: 7.65, y: 4.65, w: 5.18, h: 2.05, fontSize: 14, color: HEX.text, margin: 0, valign: "top", isTextBox: true, objectName: "wind callout" });
evidence(s, [["Fluent wind study, all cases", L.wind], ["descent check", L.cmp]]);
s.addNotes("Nine Fluent cases and two OpenFOAM cases cover eight wind directions; only the far-field boundary changes between cases (a controlled-variable study). The 4 m/s tailwind is descent-like: with the wind exactly on the thrust axis Fluent reaches a second flow state at +27.2 %, while the set-up matched to OpenFOAM (11.5 degrees off the axis) gives -38 %, and OpenFOAM gives -42 % (slide 9).");

// ===== 9. Descent regime
s = S("Aerodynamics");
s.addText("Both codes identify the one regime to avoid", { placeholder: "title" });
bigNumber(s, 0.5, 1.45, 2.6, "−38 %", "Fluent, matched set-up", HEX.orange, "Fluent descent");
bigNumber(s, 3.2, 1.45, 2.6, "−42 %", "OpenFOAM", HEX.orange, "OpenFOAM descent");
s.addText([
  { text: "Slow axial descent near 4 m/s: the 2D analogue of helicopter vortex-ring state (V/v_h ≈ 0.36).", options: { breakLine: true } },
  { text: "Kept outside the operating envelope; T/W stays above 1.5 even there.", options: { breakLine: true } },
  { text: "A second flow state (wind exactly on the thrust axis) reached +27 % and was still rising, so the regime is state-sensitive.", options: { color: HEX.muted, fontSize: 12 } },
], { x: 0.5, y: 3.1, w: 5.6, h: 3.5, fontSize: 15, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 8, isTextBox: true, objectName: "descent text" });
card(s, 6.35, 1.4, 6.48, 5.3, "wake card");
fitImage(s, "s09_descent_wake_farfield.png", 6.45, 1.5, 6.28, 4.75, { alt: "Fluent velocity field in descent-like wind: the wake held ahead of the rotor", name: "descent wake" });
s.addText("Fluent, matched set-up: the wake is held ahead of the rotor", { x: 6.45, y: 6.28, w: 6.28, h: 0.35, fontSize: 11, color: HEX.muted,
  align: "center", margin: 0, isTextBox: true, objectName: "wake caption" });
evidence(s, [["two-code comparison", L.cmp], ["OpenFOAM wind cases", L.of]]);
s.addNotes("Like every rotorcraft, the envelope excludes slow descent in its own wake; two codes agree on where that is: -38 % (Fluent, matched set-up) and -42 % (OpenFOAM) thrust against hover, revolutions 11-12. Even at -42 %, T/W stays above 1.5 (2.607 and 2.797 x 0.58; a 2D relative change applied to the whole vehicle). A second flow state, with the wind exactly on the thrust axis and a different start-up, reached +27 % and was still rising, so the regime is state-sensitive.");

// ===== 10. Structures
pres.addSection({ title: "Structures and drive" });
s = S("Structures and drive");
s.addText("FE confirms the main load path; four items go to the next phase", { placeholder: "title" });
const t10 = [["Cross-pin hole, fatigue after a bond failure (12 mm ring)", "3.29", "1.5"], ["Cross-pin joint, static (spar bearing)", "2.54", "1.5"],
  ["Eccentric pin (clamped)", "2.88", "1.5"], ["Turntable insert", "2.07", "1.5"], ["Crank bore edge (10 mm width; conservative)", "1.80", "1.5"],
  ["Blade spar root", "2.02", "2.0"], ["Pitch rods, buckling", "3.13", "—"]];
s.addTable([[th("Part"), th("Factor"), th("Target")]].concat(t10.map(([a, b, c]) => [td(a), { text: b, options: { bold: true, color: HEX.green } }, td(c)])),
  { x: 0.5, y: 1.4, w: 6.3, colW: [4.4, 0.95, 0.95], fontSize: 12, fontFace: "Calibri", border: { type: "solid", pt: 0.75, color: HEX.line },
    fill: { color: HEX.bg }, valign: "middle", rowH: 0.42, objectName: "FE table" });
s.addText([
  { text: "Next phase", options: { bold: true, color: HEX.orange, breakLine: true } },
  { text: "Crank pin: 2.88 / 2.74 (design / bound) with Kf 1; the design case meets 1.5 if the press-fit fretting factor is 1.9 or less", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "Blade spar at the lower bushing: analytical estimate 1.68 vs 2.0; FE of that section", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "Rotor modes: Python modal model with Dunkerley / Rayleigh bounds; FE cross-check", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "Eccentric limit speed: met with 15-30 N/µm bearing seats; 30 rpm short with 7.5 N/µm seats and not met with +25 % compliance; pre-set trimmed on the rig", options: { bullet: { indent: 14 } } },
], { x: 0.5, y: 4.95, w: 6.3, h: 1.95, fontSize: 11, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 2, isTextBox: true, objectName: "next phase list" });
card(s, 7.05, 1.4, 5.78, 5.3, "Goodman card");
// the maps show the design case (the crank map for the slip-fit model); the table quotes the bound case
fitImage(s, "s10_goodman_crank.png", 7.15, 1.5, 5.58, 2.25, { alt: "Goodman factor map of the crank, slip fit, design case", name: "Goodman crank" });
s.addText("Crank Goodman map: slip fit, design case (table: as-drawn press fit, bound case)", { x: 7.15, y: 3.8, w: 5.58, h: 0.38, fontSize: 10, color: HEX.muted,
  align: "center", valign: "top", margin: 0, isTextBox: true, objectName: "crank caption" });
fitImage(s, "s10_goodman_insert.png", 7.15, 4.22, 5.58, 2.08, { alt: "Goodman factor map of the turntable insert, design case", name: "Goodman insert" });
s.addText("Turntable insert Goodman map: design case (table: bound case)", { x: 7.15, y: 6.32, w: 5.58, h: 0.3, fontSize: 10, color: HEX.muted,
  align: "center", margin: 0, isTextBox: true, objectName: "insert caption" });
evidence(s, [["FE results (RESULTS_v21_3.md)", L.results], ["FE fatigue maps", L.fe]]);
s.addNotes("Gmsh + CalculiX, two or three mesh levels per part, critical-plane Goodman read 0.5 mm from every singular line, worst of ten instants per revolution. The cross-pin fatigue check after a bond failure uses a bearing-load FE model over the whole revolution: 3.29 bound / 3.42 design against 1.5 with the 12 mm crank. The two Goodman maps show the design case (the crank map for the slip-fit model); the table quotes the bound case for the crank (as-drawn press fit) and the insert. Four items carry a next step: the crank pin's press-fit fretting factor (2.88 / 2.74 with Kf 1; the design case meets 1.5 if that factor is 1.9 or less), an FE check of the blade spar at the lower bushing (analytical estimate 1.68 against 2.0), an FE cross-check of the rotor modes, and the eccentric limit speed (met with 15-30 N/µm bearing seats, 30 rpm short with 7.5 N/µm seats and the 14.4 mm trim, not met with +25 % compliance); the pre-set is trimmed on the rig at first build.");

// ===== 11. Drive
s = S("Structures and drive");
s.addText("The drive runs inside its maker ratings at the central prediction", { placeholder: "title" });
card(s, 0.5, 1.4, 7.6, 5.3, "drive chart card");
// brief order, top to bottom (reversed for the bar chart); values from docs/report/drive_margin_wind_v21_3.md
const drv = [["Hover, central", 75], ["Hover, +5 % grid allowance", 79], ["Wind H2, H4, T2, C−4, O−45: 26-68 %", 68], ["Tailwind T4", 92]].reverse();
s.addChart(pres.charts.BAR, [{ name: "Motor current (% of the 41.4 A peak rating)", labels: drv.map((d) => d[0]), values: drv.map((d) => d[1]) }],
  AX({ x: 0.6, y: 1.5, w: 7.4, h: 5.1, barDir: "bar", chartColors: [HEX.green],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0\" %\"", showLegend: false, showTitle: true,
    title: "Motor current, % of the 41.4 A peak rating (100 % = peak)", valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 20,
    catAxisLabelFontSize: 11, objectName: "drive chart" }));
s.addText([
  { text: "Vectoring: 90° step to 90 % in 0.87 s (PD control, encoder)", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "Speed governor holds 2495 rpm within 2.5-4.7 rpm for ±10 % torque steps", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "Belt factor 1.66", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "Limit: at the full setting in a 4 m/s crosswind or oblique wind on the advancing side, the motor would exceed its peak rating (up to 171 %, C+4). The operating envelope holds the setting below full rated speed in such winds.", options: { bullet: { indent: 16 }, color: HEX.muted } },
], { x: 8.35, y: 1.5, w: 4.48, h: 5.1, fontSize: 14, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 8, isTextBox: true, objectName: "drive notes" });
evidence(s, [["drive margin (drive_margin_wind_v21_3.md)", L.drive], ["design point", L.dp]]);
s.addNotes("At hover the motor draws 75 % of its 41.4 A peak rating (read as a 10 s rating), 79 % with the +5 % grid allowance on power; the belt factor 1.66 is also at the central power. At the pessimistic edge of the prediction band the motor reaches its peak rating: about 107 % of the 41.4 A peak, 112 % with the +5 % grid allowance. Wind cases H2, H4, T2, C-4 and O-45 need 26-68 %; the 4 m/s tailwind needs 92 %. At the full rated setting, a 4 m/s crosswind or oblique wind on the advancing side (C+4, O+45) needs more than the motor's peak rating (up to 171 %, C+4 with the grid allowance), with thrust far above hover; the operating envelope holds the setting below full rated speed in such winds. Source: docs/report/drive_margin_wind_v21_3.md.");

// ===== 12. CAD
pres.addSection({ title: "Build" });
s = S("Build");
s.addText("112 parts, zero interferences over a full revolution", { placeholder: "title" });
// landscape sheets in cards sized to them, centred in the content band 1.4-6.7 in
const shY = 1.95, shH = 4.2;
card(s, 0.5, shY, 4.6, shH, "drawing 05 card");
fitImage(s, "drawing_05_crank_rod.png", 0.6, shY + 0.1, 4.4, shH - 0.6, { alt: "Drawing sheet 05, crank, pitch rod and cross-pin", name: "drawing 05" });
s.addText("Sheet 05: crank, pitch rod and cross-pin", { x: 0.6, y: shY + shH - 0.45, w: 4.4, h: 0.35, fontSize: 11, color: HEX.muted, align: "center", margin: 0, isTextBox: true, objectName: "sheet 05 caption" });
card(s, 5.3, shY, 4.6, shH, "drawing 06 card");
fitImage(s, "drawing_06_turntable_insert.png", 5.4, shY + 0.1, 4.4, shH - 0.6, { alt: "Drawing sheet 06, turntable and insert", name: "drawing 06" });
s.addText("Sheet 06: turntable and insert", { x: 5.4, y: shY + shH - 0.45, w: 4.4, h: 0.35, fontSize: 11, color: HEX.muted, align: "center", margin: 0, isTextBox: true, objectName: "sheet 06 caption" });
bigNumber(s, 10.15, shY, 2.7, "0", "collisions at 36 rotor angles × 8 turntable angles", HEX.green, "collisions");
s.addText([
  { text: "Parametric AutoLISP model", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "9 drawing sheets (8 drawings and a parts list)", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "STEP, 115 bodies", options: { bullet: { indent: 14 }, breakLine: true } },
  { text: "Two-plane balance: static unbalance 0", options: { bullet: { indent: 14 } } },
], { x: 10.15, y: shY + 1.75, w: 2.7, h: 2.45, fontSize: 13, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true, objectName: "CAD facts" });
evidence(s, [["STEP model", L.step], ["sheet 05", L.s05], ["sheet 06", L.s06]]);
s.addNotes("The CAD is generated from source, so every number is reproducible. 112 solids; a collision sweep at 36 rotor angles and 8 turntable angles finds no interference; nine drawing sheets (eight drawings and a parts list); STEP export with 115 bodies.");

// ===== 13. DFMA
s = S("Build");
s.addText("Designed to be built: few unique parts, simple processes", { placeholder: "title" });
card(s, 0.5, 1.4, 6.6, 5.3, "mass card");
const mc = [["Composite made in house", 122.8], ["CFRP tube and strip", 109.2], ["Machined metal", 97.8], ["PA-CF printed", 18.0], ["Bought as supplied", 147.3], ["Purchased, not modelled", 35.7]];
s.addChart(pres.charts.DOUGHNUT, [{ name: "Mass by class (g)", labels: mc.map((m) => m[0]), values: mc.map((m) => m[1]) }],
  AX({ x: 0.6, y: 1.5, w: 6.4, h: 5.1, chartColors: [HEX.blue, HEX.sky, HEX.orange, HEX.purple, HEX.green, HEX.muted], holeSize: 55,
    showValue: true, showPercent: false, dataLabelFormatCode: "0.0", dataLabelColor: HEX.bg, dataLabelFontSize: 11, dataLabelFontBold: true,
    showLegend: true, legendPos: "r", showTitle: true, title: "Mass by class (g), total 530.8 g CAD", objectName: "mass chart" }));
bigNumber(s, 7.4, 1.45, 5.43, "530.8 g", "module mass in CAD (540.9 g expected as built)", HEX.blue, "CAD mass");
s.addText([
  { text: "Identical blades, spars, cranks and rods", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "Both spiders from one CNC program", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "ISO 286 fits", options: { bullet: { indent: 16 }, breakLine: true } },
  { text: "Jigs for rod length (±0.05 mm) and crank angle", options: { bullet: { indent: 16 } } },
], { x: 7.4, y: 3.2, w: 5.43, h: 3.4, fontSize: 16, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 10, isTextBox: true, objectName: "DFMA facts" });
evidence(s, [["manufacturing and assembly plan", L.plan], ["bill of materials", L.bom]]);
s.addNotes("Mass by class from the CAD and the bill of materials: 530.8 g in CAD. Repeated parts and shared programmes keep the number of unique processes small.");

// ===== 14. Cost and schedule
s = S("Build");
s.addText("Rs 90,347 and five weeks to the first module", { placeholder: "title" });
bigNumber(s, 0.5, 1.45, 3.6, "Rs 90,347", "first module", HEX.blue, "first module cost");
bigNumber(s, 0.5, 3.0, 3.6, "Rs 52,646", "per module in a batch of 5", HEX.green, "batch cost");
bigNumber(s, 0.5, 4.55, 3.6, "5 weeks", "from the go-ahead to the spin programme", HEX.orange, "build time");
card(s, 4.4, 1.4, 8.43, 5.3, "Gantt card");
const gt = [["W1: orders, CNC RFQ, prints, mould", 0, 1], ["W2-3: panels, blades, machined parts, sub-assemblies", 1, 2],
  ["W4: bench test, final assembly, tap test, balancing", 3, 1], ["W5: spin programme and thrust measurements", 4, 1]];
s.addChart(pres.charts.BAR, [
  { name: "start", labels: gt.map((g) => g[0]), values: gt.map((g) => g[1]) },
  { name: "weeks", labels: gt.map((g) => g[0]), values: gt.map((g) => g[2]) },
], AX({ x: 4.5, y: 1.5, w: 8.23, h: 5.1, barDir: "bar", barGrouping: "stacked", chartColors: [HEX.card, HEX.blue], showValue: false,
  showLegend: false, showTitle: true, title: "Build plan, weeks from the go-ahead", valAxisMinVal: 0, valAxisMaxVal: 5, valAxisMajorUnit: 1,
  catAxisOrientation: "maxMin", catAxisLabelFontSize: 10, valGridLine: { style: "none" }, objectName: "Gantt chart" }));
evidence(s, [["manufacturing and assembly plan", L.plan], ["bill of materials", L.bom]]);
s.addNotes("Long-lead items (belt, gearmotor, bearings, ESC, motor) are ordered in week 1. Prototype Rs 90,347; Rs 52,646 per module in a batch of five.");

// ===== 15. Mass headroom
s = S("Build");
s.addText("23 g of weight headroom before T/W reaches 2.5", { placeholder: "title" });
card(s, 0.5, 1.4, 8.8, 5.3, "headroom card");
// the brief's six masses, then two extra x entries at 540.9 g that carry only the "Expected build" marker:
// a vertical segment from 2.35 to 3.05 (plot geometry, not a claim); the other series are blank there
const mx = [500, 520, 540.9, 550, 564, 580, 540.9, 540.9];
const curve = (v) => v.concat([null, null]);
s.addChart(pres.charts.SCATTER, [
  { name: "Mass (g)", values: mx },
  { name: "T/W, central", values: curve([3.027, 2.910, 2.797, 2.751, 2.683, 2.609]) },
  { name: "T/W, low edge", values: curve([2.821, 2.712, 2.607, 2.564, 2.500, 2.431]) },
  { name: "Requirement 2.5", values: curve([2.5, 2.5, 2.5, 2.5, 2.5, 2.5]) },
  { name: "Expected build 540.9 g", values: [null, null, null, null, null, null, 2.35, 3.05] },
], AX({ x: 0.6, y: 1.5, w: 8.6, h: 5.1, chartColors: [HEX.blue, HEX.green, HEX.red, HEX.orange], lineSize: 2.25, lineDataSymbol: "circle", lineDataSymbolSize: 6,
  showLegend: true, legendPos: "b", showTitle: true, title: "T/W against build mass", valAxisMinVal: 2.3, valAxisMaxVal: 3.1,
  valAxisLabelFormatCode: "0.0", catAxisMinVal: 490, catAxisMaxVal: 590, showCatAxisTitle: true, catAxisTitle: "Build mass (g)",
  catAxisTitleColor: HEX.muted, catAxisTitleFontSize: 11, objectName: "headroom chart" }));
bigNumber(s, 9.6, 1.45, 3.2, "540.9 g", "expected build", HEX.blue, "build mass");
bigNumber(s, 9.6, 3.0, 3.2, "564 g", "where the low edge reaches T/W 2.5", HEX.orange, "limit mass");
bigNumber(s, 9.6, 4.55, 3.2, "23 g", "headroom", HEX.green, "headroom");
evidence(s, [["design point", L.dp], ["mass breakdown", L.mass]]);
s.addNotes("At the expected build of 540.9 g, T/W is 2.797 central and 2.607 at the low edge. The low edge reaches the 2.5 requirement at 564 g, so the build has 23 g of headroom.");

// ===== 16. Close
pres.addSection({ title: "Close" });
s = S("Close");
s.addText("Build-ready, traceable and reproducible", { placeholder: "title" });
s.addText("The CycloDrone-M2 module is build-ready: complete CAD, drawings, costed BOM and assembly plan, every requirement predicted to be met with margin, confirmed by two CFD codes, a converged uncertainty study, an 8-case wind study and FE of the main load path.",
  { x: 0.5, y: 1.45, w: 7.6, h: 1.9, fontSize: 18, color: HEX.text, margin: 0, valign: "top", isTextBox: true, objectName: "build-ready statement" });
s.addText([
  { text: "Evidence pack (Google Drive)", options: { color: HEX.blue, hyperlink: { url: L.pack, tooltip: L.pack }, bullet: { indent: 16 }, breakLine: true } },
  { text: "Project repository (GitHub)", options: { color: HEX.blue, hyperlink: { url: L.repo, tooltip: L.repo }, bullet: { indent: 16 }, breakLine: true } },
  { text: "3_Project_Files/ in this zip: run python tools/verify_stage2.py to re-check every headline number (10 of 10 pass)", options: { bullet: { indent: 16 } } },
], { x: 0.5, y: 3.65, w: 7.6, h: 2.6, fontSize: 16, color: HEX.text, margin: 0, valign: "top", paraSpaceAfter: 10, isTextBox: true, objectName: "links" });
card(s, 8.4, 2.3, 4.43, 3.45, "rotor card");
fitImage(s, "s01_cyclorotor_3d.gif", 8.5, 2.4, 4.23, 3.25, { alt: "Animated 3D view of the CycloDrone-M2 rotor", name: "rotor animation small" });
s.addNotes("The package is complete: CAD, drawings, costed bill of materials and assembly plan. Every headline number can be re-checked from the files: tools/verify_stage2.py passes 10 of 10.");

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyThemeColors(OUT, THEME);
  const removed = await dedupeMedia(OUT);
  console.log("wrote", OUT, removed.length ? `(duplicate media removed: ${removed.join(", ")})` : "");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
