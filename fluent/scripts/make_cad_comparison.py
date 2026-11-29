"""CAD v21.1 -> v21.3 comparison and CFD impact (27-11-2026). Writes NEW files only:
fluent\\results\\CAD_v21_1_vs_v21_3_comparison.docx and .md. Sources: the cad-v21_3 clone
(cad/v21_2/CHANGES.md, cad/v21_3/CHANGES.md, design_point_v21_3.json, the two mass ledgers via
cad_v21_1_vs_v21_3_mass_diff.csv) and the Fluent results in fluent\\results."""
import csv
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RES = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results")
OUT_DOCX = RES / "CAD_v21_1_vs_v21_3_comparison.docx"
OUT_MD = RES / "CAD_v21_1_vs_v21_3_comparison.md"
for p in (OUT_DOCX, OUT_MD):
    assert not p.exists(), "refusing to overwrite %s" % p

TITLE = "CycloDrone-M2: CAD v21.1 → v21.3 comparison and effect on the CFD results"
INTRO = ("Prepared 27 Nov 2026 from branch cad-v21_3 (latest commit 7927bf2). Old = CAD v21.1 rev 6, the basis of the "
         "Fluent report of 27 Nov. New = CAD v21.3, built and checked in AutoCAD on 27 Nov. Nothing in the old report, "
         "runs or figures was changed; this is a new file.")

BOTTOM = [
    "The rotor's aerodynamic shape is identical: 4 × NACA 0015, chord 70 mm, radius 110 mm, span 250 mm, pivot at "
    "25 % chord, crank 25 mm, rod 115.08 mm (pin centres), offset 14 mm, shaft Ø20 × 17.5. The pitch schedule is "
    "unchanged at +45.70° / −27.13°.",
    "So every Fluent run stays valid: the same mesh, the same UDF and the same pitch law apply to v21.3.",
    "What changed is the speed (2480 ± 25 → 2495 ± 10 rpm, thrust quoted at 2485 rpm), the mass (505.1 g → 525.6 g CAD, "
    "535.7 g expected build) and parts outside the blade section (linkage, bearings, frame, drive details).",
    "Rescaled by rpm² / rpm³, the Fluent design point gives 14.57 N at 2485 rpm, 0.1 % from the v21.3 design value "
    "of 14.58 N, and 398 W shaft at 2495 rpm, 3.2 % below the v21.3 basis of 411 W. The A2 re-runs at 2485 and "
    "2495 rpm will replace these scaled numbers.",
]

GEOM = [
    ["Rotor parameter (CAD source)", "v21.1", "v21.3", "Used in the CFD?"],
    ["Blades, aerofoil, thickness (C211_N, C211_T)", "4 × NACA 0015 (t/c 0.15)", "same", "Yes: mesh"],
    ["Pivot radius R (C211_R)", "110.0 mm", "same", "Yes: mesh"],
    ["Chord (C211_C)", "70.0 mm", "same", "Yes: mesh"],
    ["Span (C211_SPAN)", "250.0 mm", "same", "Yes: 2D → 3D scaling"],
    ["Pivot position (C211_PIV)", "25 % chord", "same", "Yes: UDF"],
    ["Crank / rod / offset (C211_CRANK, C211_ROD, C211_ECC)", "25.0 / 115.08 / 14.0 mm", "same", "Yes: UDF pitch law"],
    ["Pitch range", "+45.70° / −27.13°", "same", "Yes: UDF"],
    ["Spar (C211_SPAR_RO / RI)", "Ø8 × 6.4 mm", "same", "No (inside the blade)"],
    ["Shaft (C211_SHAFT_RO / RI)", "Ø20 × 17.5 mm CFRP", "same", "No"],
]

OPS = [
    ["Item", "v21.1 (old report)", "v21.3", "Source in cad-v21_3"],
    ["Rotor speed", "2480 ± 25 rpm (governor cap)", "2495 ± 10 rpm governed (2485–2505), watchdog 2515", "cad/v21_2/CHANGES.md §3 fix 1"],
    ["Speed for thrust and T/W", "2480 rpm", "2485 rpm (lowest governed speed); power at 2495 rpm", "design_point_v21_3.json"],
    ["Module mass", "505.1 g (CAD solids + catalogue parts)", "525.6 g CAD; 535.7 g expected build", "cyclorotor_v21_3_mass_breakdown.csv; design_point_v21_3.json"],
    ["Rotating mass", "216.4 g", "227.2 g", "mass breakdown CSV"],
    ["Thrust, central / low edge", "14.55 / 13.09 N at 2480 rpm", "14.58 / 13.14 N at 2485 rpm", "design_point_v21_3.json"],
    ["T/W, central / low edge", "2.937 / 2.642", "2.775 / 2.501", "design_point_v21_3.json"],
    ["Mass limit for low-edge T/W 2.5", "—", "≈ 536.0 g (0.3 g spare)", "13.14 N ÷ (2.5 × 9.80665)"],
    ["Eccentric static pre-set", "12.4 mm", "11.0–11.6 mm (nominal 11.3), trimmed on the rig", "cad/v21_3/CHANGES.md items 8–9"],
    ["Working offset at speed", "14.0 mm at 2480 rpm", "e_eff 14.0–14.4 mm at 2495 rpm (trim gate)", "cad/v21_2/CHANGES.md §3 fix 2"],
    ["Envelope", "331.8 × 312.5 × 465.6 mm", "331.8 × 312.5 × 454.5 mm", "cad/v21_3/CHANGES.md item 3"],
    ["CAD solids / static overlaps", "83 / not reported", "108 / 0 (0 collisions over 8 × 36 positions)", "cad/v21_3/CHANGES.md"],
    ["Drawings", "v21.1, 9 sheets", "v21.3, 9 sheets", "cad/drawings/CycloDrone-M2_RevV21.3/"],
    ["BOM, prototype", "Rs 85,239", "Rs 90,347 + 11 lines to quote", "docs/research/BOM_v21_3.csv"],
]

CHANGES = [
    ["#", "Change", "v21.1", "v21.3", "Why", "Mass", "In the CFD?"],
    ["1", "Bearing inner-ring spacer", "none modelled", "stepped Al 6061 spacer, 6.36 g", "bearing pair spacing (v21.2)", "+6.36 g", "No"],
    ["2", "Panel adhesive", "not booked", "100 g/m² epoxy film, 7.2 g", "real panel build (v21.2)", "+7.2 g", "No"],
    ["3", "Rods", "1.5 mm CFRP, “±1 mm adjustable”", "2.0 mm QI CFRP, fixed, bonded", "buckling SF 1.32 → 3.13 at 47.6 N", "+1.92 g", "No (pin-centre length unchanged)"],
    ["4", "Crank pins", "threaded, 11/16/21/26 mm", "plain, all 27.5 mm, bonded retainer collars", "full bearing width; equal masses, no balance masses", "+3.55 g (+0.26 g collars)", "No"],
    ["5", "Pivot bushings", "iglidur J (not an igus part)", "igus XFM-0810-08, iglidur X, greased", "p·v: J failed; X 1.31× greased on the peak", "−1.11 g", "No"],
    ["6", "Crank", "no pin hole", "Ø4 H7 hole", "real fit (audit A07-006)", "−0.63 g", "No"],
    ["7", "Gearmotor mount", "hung under the plate, unsupported", "plate tab + window, bonded PA-CF cradle, pinion hub", "it was bolted to nothing; shaft did not reach the pinion", "+1.78 g cradle; −0.79 g shaft", "No"],
    ["8", "Bearing cartridge", "one piece, could not be fitted", "separate bonded and bolted lower lug ring", "assembly", "+1.53 g ring; −0.20 g", "No"],
    ["9", "Eccentric pin", "plain dowel; M4 nut did not fit", "turned pin, Ø7 collar, M3 tail, captive DIN 562 nut", "clamp carries the moment", "+0.36 g pin; +0.33 g nut", "No (same pin axis)"],
    ["10", "Rotor axial location", "retaining compound only", "two Al rings trap the inner-ring stack; upper 61804 locating, lower floating", "audit H20", "+0.67 g", "No"],
    ["11", "Spar axial stops", "spar could slide 5.5 mm", "8 bonded stop rings, end play 0.2 mm", "rod tilt 1.7° → 0.06°", "+0.72 g", "No"],
    ["12", "Vehicle interface and frame joints", "no mounting holes; 20 overlapping joints", "6 × M3 points; all plate holes; strut spigot joints; standoff plugs", "buildable frame", "−0.2 g net", "No"],
    ["13", "Eccentric stop", "M3 × 10 set screw (reach e 10.35)", "M3 × 12 (reach e 10.0)", "pre-set now 11.0–11.6 mm", "+0.09 g", "No"],
    ["14", "Mass recovery", "—", "cradle, tab, spigot bore, 88T pulley hub, collar tabs", "offset the fixes", "−4.70 g", "No"],
]

CFD_IMPACT = [
    ["Fluent result (old report)", "Still valid?", "Effect of v21.3", "Action"],
    ["Design point FL-F2ext, 2480 rpm, 0.5° × 12 it", "Yes: same geometry, mesh, UDF and pitch law",
     "Speed only. Scaled: 15.33 N 2D → 14.57 N 3D at 2485 rpm (−0.1 % vs 14.58 N); 265.3 W 2D (221.3 aero + 44.0 pitching) → 398 W shaft at 2495 rpm (−3.2 % vs 411 W)",
     "A2: re-run at 2485 and 2495 rpm, same settings"],
    ["Design studies (offset, chord, blades, pivot) at 2480 rpm", "Yes", "They compare options at one speed; a 0.6 % speed change does not change the ranking", "Keep as they are"],
    ["Code-to-code check, 2284 rpm (Fluent vs OpenFOAM)", "Yes", "Independent of the design speed and of the mass", "Keep"],
    ["Time-step check (1° vs 0.5°)", "Yes", "Numerical check; geometry unchanged", "Keep"],
    ["Speed scaling (rpm² / rpm³ within 1.4 %)", "Yes", "This is what justifies the rescaling above", "Keep"],
    ["Wind run W3 (3 m/s, 2480 rpm)", "Yes", "Speed differs by 0.6 %; the wind was along the thrust axis (updraft case)", "Re-label only"],
    ["FM and the force-direction offset φ₀ (9–10°)", "Yes", "Both depend on shape, pitch law and speed only", "Keep"],
]

NOT_IN_CFD = [
    "The changed parts (rods, crank pins, bushings, retainers, spar stops, cartridge, frame, drive) sit outside the 2D "
    "blade section. They change mass, structure and assembly, not the blade aerodynamics. Their small blockage was "
    "never in the 2D CFD; it is covered by the 3D factor band (k_T 0.90–1.00, k_P 1.15–1.55), which is unchanged.",
    "The eccentric pre-set changed (12.4 → 11.0–11.6 mm static), but it is set so that the working offset is "
    "14.0–14.4 mm at 2495 rpm. The CFD ran at exactly 14.0 mm, the bottom of that window, so for thrust it is the "
    "conservative end.",
    "Mass changes T/W, not thrust: 14.58 N ÷ (0.5357 kg × 9.80665) = 2.775; 13.14 N ÷ the same = 2.501.",
]

STILL_OPEN = [
    "Low-edge T/W 2.501 is on the 2.5 line (≈ 0.3 g spare to 536.0 g). Every gram added at build must be weighed against it.",
    "Rotor vibration: the 10 % separation is not met in the 26 Nov model; a modal tap test (BT-5b) must come before any spin "
    "(tools/fea/rerun_2026_11_26/modes/README.md).",
    "Crank pin-exit edge and crank-to-spar bond: fail screening as drawn; FE re-run in progress (cad/v21_3/CHANGES.md items 8–9, 13–14).",
    "Eccentric limit speed with the 115.08 mm rod: 2621–2672 rpm against 2756 rpm needed; a 113.5 mm rod is being checked in "
    "OpenFOAM (cad/v21_3/CHANGES.md item 6). If adopted, the rod length — and so the pitch law — changes, and the Fluent "
    "design point would need a new run.",
    "Motor at the high-power edge: 42.8 A, 103 % of the 41.4 A peak rating (read as 10 s). BT-11 decides.",
]


def load_parts():
    rows = []
    for r in csv.DictReader(open(RES / "cad_v21_1_vs_v21_3_mass_diff.csv", encoding="utf-8")):
        if r["status"] in ("total row", "same"):
            continue
        if abs(float(r["change_g"])) >= 0.3:
            rows.append([r["part"], r["v21_1_g"], r["v21_3_g"], r["change_g"], r["status"]])
    return rows


PARTS = [["Part (ledger row)", "v21.1 (g)", "v21.3 (g)", "Change (g)", "Status"]] + load_parts()
TOT = [
    ["Mass", "v21.1 (g)", "v21.3 (g)", "Change (g)"],
    ["CAD solids (geometric)", "476.6", "490.0", "+13.4"],
    ["Purchased parts", "28.5", "35.7", "+7.2 (panel film adhesive)"],
    ["Module total (CAD)", "505.1", "525.6", "+20.5"],
    ["Rotating", "216.4", "227.2", "+10.8"],
    ["Expected build (estimated build items + 0.3 g balance)", "—", "535.7", "basis of T/W"],
]


# ------------------------------ docx ------------------------------
def shade(cell, color="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), color)
    tcPr.append(s)


doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(10)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(1.8)
    s.top_margin = s.bottom_margin = Cm(1.6)


def para(text, size=10, bold=False, italic=False, after=4):
    p = doc.add_paragraph()
    for i, seg in enumerate(text.split("**")):
        if seg:
            r = p.add_run(seg)
            r.bold, r.italic, r.font.size = bold or i % 2 == 1, italic, Pt(size)
    p.paragraph_format.space_after = Pt(after)
    return p


def head(text, lvl=1):
    h = doc.add_heading(text, level=lvl)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    return h


def table(rows, widths, size=8.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            r = c.paragraphs[0].add_run(str(v))
            r.font.size, r.bold = Pt(size), i == 0
            c.width = Cm(widths[j])
            if i == 0:
                shade(c)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def bullets(items):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(it).font.size = Pt(10)
        p.paragraph_format.space_after = Pt(2)


t = doc.add_heading(TITLE, level=0)
for r in t.runs:
    r.font.size = Pt(18)
para(INTRO, italic=True, size=9)
head("1. Bottom line")
bullets(BOTTOM)
head("2. Rotor geometry: unchanged")
table(GEOM, [5.6, 4.2, 2.0, 3.6])
para("Checked in the CAD sources cad/v21_2/cyclorotor_v21_2.lsp (v21.1 rotor + spacer) and cad/v21_3/cyclorotor_v21_3.lsp, "
     "parameter lines 101–104 and 136. The AutoCAD build of 27 Nov reports the same pitch range.", size=8.5, italic=True)
head("3. Operating point and headline numbers")
table(OPS, [3.4, 3.9, 5.0, 4.6])
head("4. Major CAD changes v21.1 → v21.3")
table(CHANGES, [0.6, 2.4, 2.6, 3.4, 3.4, 1.9, 2.1], size=8)
para("Items 1–2 came with v21.2 (22 Nov); 3–5 are the 25 Nov audit fixes (v21.3 start, 524.2 g); 6–14 are the 27 Nov "
     "AutoCAD checklist items. Sources: cad/v21_2/CHANGES.md, cad/v21_3/CHANGES.md.", size=8.5, italic=True)
head("5. Mass, part by part")
table(TOT, [7.0, 2.4, 2.4, 4.6])
para("Parts whose mass changed by 0.3 g or more (full list of 68 rows in cad_v21_1_vs_v21_3_mass_diff.csv; 15 parts, "
     "including the blades, main shaft, main bearings and motor, are unchanged):", size=9.5)
table(PARTS, [5.8, 2.2, 2.2, 2.2, 2.4])
head("6. Does this change the CFD results?")
para("**No re-meshing and no UDF change is needed.** The CFD sees only the blade shape, the pitch law and the speed. "
     "Shape and pitch law are identical; the speed changes by +0.2 % (thrust, 2485 rpm) and +0.6 % (power, 2495 rpm).")
table(CFD_IMPACT, [4.0, 2.8, 6.6, 3.4])
para("**Why the other changes do not reach the CFD:**", size=10)
bullets(NOT_IN_CFD)
head("7. Still open in v21.3 (affects the report, not the CFD)")
bullets(STILL_OPEN)
doc.save(OUT_DOCX)


# ------------------------------ markdown ------------------------------
def md_table(rows):
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows[1:]]
    return "\n".join(out)


md = ["# " + TITLE, "", "_" + INTRO + "_", "", "## 1. Bottom line", ""] + ["- " + b for b in BOTTOM] + [
    "", "## 2. Rotor geometry: unchanged", "", md_table(GEOM), "", "## 3. Operating point and headline numbers", "",
    md_table(OPS), "", "## 4. Major CAD changes v21.1 → v21.3", "", md_table(CHANGES), "", "## 5. Mass, part by part", "",
    md_table(TOT), "", md_table(PARTS), "", "## 6. Does this change the CFD results?", "",
    "**No re-meshing and no UDF change is needed.** Shape and pitch law are identical; only the speed changes.", "",
    md_table(CFD_IMPACT), ""] + ["- " + b for b in NOT_IN_CFD] + ["", "## 7. Still open in v21.3", ""] + [
    "- " + b for b in STILL_OPEN] + [""]
OUT_MD.write_text("\n".join(md), encoding="utf-8")
print("wrote", OUT_DOCX, OUT_MD, "part rows", len(PARTS) - 1)
