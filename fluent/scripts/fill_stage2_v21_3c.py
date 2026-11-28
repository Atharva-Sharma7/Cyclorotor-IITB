"""Fill the official Stage 2 template (incoming\\Stage2_Template_from_user.docx) for CycloDrone-M2, CAD v21.3.
Copy of fill_stage2.py (v21.1 report, kept unchanged) updated 27-11-2026 to CAD v21.3 from branch cad-v21_3
(clone at D:\\CYCLOROTOR_CLAUDE\\Cyclorotor-IITB): design_point_v21_3.json, cad/v21_2/CHANGES.md,
cad/v21_3/CHANGES.md, docs/report/v21_3_report_updates.md, docs/report/Stage2_two_reports_conflicts.md
(Atharva's task list A3). Fluent runs are unchanged (same rotor geometry); they were run at 2480 rpm and are
quoted at their own speed, with the rpm-scaled values shown next to the v21.3 design numbers."""
import copy
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

sys.path.insert(0, str(Path(__file__).parent))
from docx_helpers import set_cell, shade

ROOT = Path(r"D:\CYCLOROTOR_CLAUDE")
TPL = ROOT / "incoming" / "Stage2_Template_from_user.docx"
OUT = ROOT / "fluent" / "results" / "Stage2_CycloProp_Report_VAYU_CRAFT_v21_3c.docx"
assert not OUT.exists(), "refusing to overwrite %s" % OUT
DRW = ROOT / "Cyclorotor-IITB" / "cad" / "drawings" / "CycloDrone-M2_RevV21.3"
OLD = ROOT / "tools" / "tmp" / "old_media"
FIG = ROOT / "fluent" / "results" / "report_figs"
FLOW = ROOT / "fluent" / "runs" / "F2_2480rpm_current_design" / "3_flow_pictures"
RES = ROOT / "fluent" / "results"
dp = json.loads((ROOT / "Cyclorotor-IITB/cad/v21_3/design_point_v21_3.json").read_text())

# ---------------- v21.3 power chain at 2495 rpm (OpenFOAM report section 8; cad/v21_2/CHANGES.md section 4) ----------
P2D_A, P2D_P = 217.34, 43.20            # Fluent F2ext, 2480 rpm, revolutions 11-12, W (2D x 0.25 m)
PC, PLO, PHI = 411.0, 265.0, 586.0      # shaft W at 2495 rpm, band
PEL, PEL_HI = 541, 771                  # / 0.95 belt / 0.80 motor + ESC (battery side)
IC, IH = 30.3, 42.8                     # motor PHASE (winding) current, A
IB, IBH = 25.8, 36.7                    # BATTERY (DC bus) current at 21 V, A: P_el / 21 V [CALC]
QM_C, QM_H = 0.30, 0.43                 # motor torque, N m (cad/v21_3/CHANGES.md item 7)
QR_C, QR_H = 1.573, 2.243               # rotor torque, N m = P / (2495 rpm)
SF_C, SF_H = 1.66, 1.16                 # belt 0.500 N m rating / motor torque

doc = Document(TPL)
BODY = doc.paragraphs[14].style
T = doc.tables
fig_no = [0]


def nextfig():
    fig_no[0] += 1
    return fig_no[0]


def ucells(row):
    out, seen = [], set()
    for c in row.cells:
        if id(c._tc) not in seen:
            seen.add(id(c._tc))
            out.append(c)
    return out


def fill_row(table, r, values, start=1, size=8.5):
    cells = ucells(table.rows[r])
    for k, v in enumerate(values):
        set_cell(cells[start + k], v, size=size)


def ensure_rows(table, n):
    while len(table.rows) < n:
        new = copy.deepcopy(table.rows[-1]._tr)
        table._tbl.append(new)
    return table


def new_par(text="", size=10, bold=False, italic=False, align=None, after=4):
    p = doc.add_paragraph(style=BODY)
    for i, seg in enumerate(str(text).split("**")):
        if seg:
            r = p.add_run(seg)
            r.bold = bold or i % 2 == 1
            r.italic = italic
            r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    return p


def pic_par(paths, width_cm):
    p = doc.add_paragraph(style=BODY)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for path in paths:
        p.add_run().add_picture(str(path), width=Cm(width_cm))
    p.paragraph_format.keep_with_next = True
    return p


def cap_par(text):
    return new_par(text, size=8.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def new_table(rows, widths, size=8.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = T[3].style
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j)
            set_cell(c, v, bold=(i == 0), size=size)
            c.width = Cm(widths[j])
            if i == 0:
                shade(c)
    return t


class After:
    """insert blocks in order after an anchor element"""

    def __init__(self, anchor):
        self.el = anchor._p if hasattr(anchor, "_p") else anchor._tbl

    def add(self, block):
        el = block._p if hasattr(block, "_p") else block._tbl
        self.el.addnext(el)
        self.el = el
        return block

    def par(self, *a, **k):
        return self.add(new_par(*a, **k))

    def bullets(self, items, size=10):
        for it in items:
            self.par("• " + it, size=size, after=2)

    def fig(self, paths, width, caption):
        self.add(pic_par(paths, width))
        return self.add(cap_par("Figure %d. %s" % (nextfig(), caption)))

    def table(self, rows, widths, size=8.5):
        t = self.add(new_table(rows, widths, size))
        self.par("", after=2)
        return t


def cell_pics(cell, paths, width, caption):
    set_cell(cell, "")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for path in paths:
        p.add_run().add_picture(str(path), width=Cm(width))
    c = cell.add_paragraph()
    r = c.add_run("Figure %d. %s" % (nextfig(), caption))
    r.italic, r.font.size = True, Pt(8.5)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def placeholder_pics(par, paths, width):
    for r in list(par.runs):
        r._r.getparent().remove(r._r)
    for ch in list(par._p):
        if ch.tag.endswith("}r") or ch.tag.endswith("}hyperlink"):
            par._p.remove(ch)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for path in paths:
        par.add_run().add_picture(str(path), width=Cm(width))


P = doc.paragraphs  # indexes from the template map (fixed before any insertion)
anchors = {k: P[k] for k in (14, 18, 21, 32, 33, 36, 38, 42, 54, 55, 61, 65, 72, 80, 84, 85, 86, 94)}

# =============================== Team information ===============================
for r, v in ((1, "TM-68617291604"), (2, "VAYU CRAFT"), (3, ""), (4, "CycloDrone-M2 (CAD Rev V21.3, 27 Nov 2026; Fluent CFD 20–26 Nov 2026)")):
    set_cell(ucells(T[0].rows[r])[1], v, size=10)

# =============================== 1. Executive summary ===============================
a = After(anchors[14])
a.par("**The design.** CycloDrone-M2 is a four-blade cyclorotor module: a drum of blades spinning about a horizontal "
      "axis while each blade pitches once per turn. A four-bar linkage on one offset pin sets the pitch "
      "(+45.7° / −27.1°). A small gearmotor turns that pin on a turntable, which steers the thrust through 360° at "
      "constant magnitude. Rotor speed governed at 2495 ± 10 rpm (2485–2505 rpm). Module mass 525.6 g from the CAD "
      "solids and catalogue parts; 535.7 g expected build.")
a.par("**What changed from Stage 1.** Higher-fidelity tools replaced the first-cut estimates: a calibrated rotor model, "
      "2D unsteady CFD in two independent codes, FEA of the load-carrying parts, and a parametric CAD model. Their "
      "results set a larger rotor (Ø220 mm, 70 mm chord, NACA 0015), four blades, a 45°/27° pitch schedule, a lower "
      "speed (2495 rpm instead of 4000 rpm) and named, sized drive parts.")
a.par("**Confidence.** Predicted thrust 14.58 N at 2485 rpm, the lowest governed speed (band 13.14–16.11 N), +46 % "
      "over the 10 N requirement. T/W 2.775 central and 2.501 at the lower edge of the band, against the official 2.5. "
      "The lower edge sits on the 2.5 line, so build mass is controlled to the gram (§10).")
a.bullets([
    "Two independent CFD codes agree on the 2D rotor: Ansys Fluent and OpenFOAM, thrust within 0.7 % and power within 3.4 %.",
    "A finer time step changes the Fluent result by under 2 %.",
    "Five Fluent design studies confirm the chosen offset, chord, blade count and pivot position.",
    "The Fluent design point re-run at 2485 rpm (28 Nov) gives 14.84 N: +1.8 % on the design value."])
a.par("**Revision note (27 Nov): CAD v21.3.** This report is built on CAD v21.3, after the 22 Nov design audit.")
a.bullets([
    "The rotor's aerodynamic geometry is unchanged (blades, radius, span, pivot, crank, rod, offset, shaft), so the "
    "Fluent mesh, motion UDF and every Fluent result stay valid.",
    "Changed: governed speed 2495 ± 10 rpm (was 2480 ± 25); mass 525.6 g CAD / 535.7 g expected build (was 505.1 g); "
    "2.0 mm rods, equal 27.5 mm crank pins, igus iglidur X pivot bushings, a clamped eccentric pin, axial location of "
    "the rotor, a gearmotor mount, mounting holes and the vehicle interface.",
    "Structure and drive numbers follow the audit: spar fatigue 2.52; the vibration margin and the crank pin-exit "
    "edge are not yet established; motor current 30.3 A central and 42.8 A at the high-power edge (Sections 7, 8).",
    "The motor thermal test (BT-11) and the rotor modal tap test (BT-5b) are the gates before any spin."])
exec_rows = [
    ("220 (blade pivot circle); blade sweep Ø ≈ 304", "§3; drawing 01 [CAD]"),
    ("250 (blade span); module 331.8 × 312.5 × 454.5", "§3; drawing 01 (v21.3) [CAD]"),
    ("4", "§2; Fluent blade-count study: 5 blades −5.6 % FM, +34 g (§5) [CFD]"),
    ("70", "§2; Fluent chord study: 60 mm −10.6 % thrust (§5) [CFD]"),
    ("NACA 0015 (10.5 mm thick), pivot at 25 % chord", "§2; Fluent pivot study: 33 % gives −6.2 % thrust (§5) [CFD][FT]"),
    ("0–2505 (governed 2495 ± 10, watchdog 2515); 10 N from 1976–2191", "§5 (Figure 5); cad/v21_2/CHANGES.md fix 1 [CFD][CALC]"),
    ("+45.7 / −27.1 (first harmonic 35.5) at 14 mm offset", "§6 (Figure 12); Fluent offset study 13/14/15 mm [CAD][CFD]"),
    ("360 (continuous)", "§6 (Figure 13) [CALC]"),
    ("14.58 at 2485 rpm (band 13.14–16.11); Fluent 14.84 computed at 2485 rpm", "§5; design_point_v21_3.json [CFD][CALC]"),
    ("411 at 2495 rpm (band 265–586), incl. blade pitching power; Fluent 406 computed at 2495 rpm", "§5, §8; OpenFOAM report §8 [CFD][CALC]"),
    ("≈ 541 (≈ 771 at the high-power edge), battery side: 25.8 A (36.7 A) at 21 V",
     "§8 power and current chain: 411 W ÷ 0.95 belt ÷ 0.80 motor + ESC; 541 W ÷ 21 V [CALC]"),
    ("0.5357 expected build (CAD 0.5256)", "design_point_v21_3.json; cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv, 108 solids [CAD]"),
    ("2.775 design value; 2.501 at the lower edge of the band", "14.58 N and 13.14 N ÷ (0.5357 kg × 9.80665) [CALC]"),
    ("CFRP composites (moulded blades, sandwich spiders and plates, CFRP shaft) + CNC aluminium + PA-CF prints",
     "§9; DFMA tables"),
]
set_cell(ucells(T[3].rows[1])[1], exec_rows[0][0], size=8.5)
set_cell(ucells(T[3].rows[1])[3], exec_rows[0][1], size=8.5)
for i, (v, ev) in enumerate(exec_rows[1:]):
    set_cell(ucells(T[4].rows[i])[1], v, size=8.5)
    set_cell(ucells(T[4].rows[i])[3], ev, size=8.5)

a = After(anchors[18])
anchors[18].text = ""
anchors[18].add_run("Top three reasons why the design is considered build-ready:").bold = True
a.par("(1) **Defined in CAD and built in AutoCAD.** Every part is in a parametric CAD model (v21.3): 108 solids, "
      "0 static overlaps and 0 collisions over 8 turntable angles × 36 rotor angles, nine dimensioned drawing sheets, "
      "a vehicle interface (6 × M3) and an itemised bill of materials orderable from India (prototype Rs 90,347, "
      "with 11 lines still to quote).")
a.par("(2) **Predicted performance, independently cross-checked.**")
a.bullets(["14.58 N and T/W 2.775 at 2485 rpm, the lowest governed speed.",
           "Fluent and OpenFOAM agree within 0.7 % on thrust.",
           "Even the low edge of the band gives 13.14 N, +31.4 % over 10 N."])
a.par("(3) **Design audited and corrected.** An independent audit (22 Nov) and the AutoCAD checklist (27 Nov) found "
      "and fixed real build problems: rod buckling (rods 1.5 → 2.0 mm, SF 3.13), unequal crank pins (now equal, "
      "no balance masses), pivot-bushing p·v (iglidur X, greased), an unclamped eccentric pin, no rotor axial "
      "location and an unsupported gearmotor. Each fix is in the CAD, the drawings and the BOM.")
p = a.par("Top three remaining uncertainties or risks:", bold=True)
a.par("(1) **T/W at the lower edge is on the 2.5 line.** 2.501 at 535.7 g leaves ≈ 0.3 g. The 2D→3D thrust factor "
      "(band low edge 13.14 N) and the build mass both feed it; the thrust stand (BT-7) and goods-in weighing (BT-2) "
      "settle it.")
a.par("(2) **Motor current.** 30.3 A central is 73 % of the 41.4 A peak rating (read as 10 s); at the high-power edge "
      "of the prediction band 42.8 A is 103 %.")
a.bullets(["BT-11 measures the motor's continuous capability before the first spin.",
           "If T-Motor confirms the 41.4 A figure is a 60 s rating, the high edge is a 60 s peak, not a 10 s one."])
a.par("(3) **Structural and vibration margins not yet established.** The rotor's 10 % mode separation is not met in "
      "the 26 Nov model, and the crank pin-exit edge is being re-run in FE. A modal tap test (BT-5b) must come before "
      "any spin; the crank fix (boss and bonded hub) is drawn only if the FE confirms it.")
a.par("Requirement and design margins (values rounded against the design; FOS = factor of safety):", bold=True)
a.table([
    ["Requirement / check", "Limit", "Design value", "Margin"],
    ["Thrust (official ≥ 10 N): design / low edge", "≥ 10 N", "14.58 / 13.14 N at 2485 rpm", "+45.8 % / +31.4 %"],
    ["T/W (official > 2.5): design / lower edge", "> 2.5", "2.775 / 2.501", "+11.0 % / +0.04 %"],
    ["Module mass for T/W 2.5 at the low edge", "≤ 536.0 g", "535.7 g expected build (525.6 g CAD)", "≈ 0.3 g"],
    ["Motor phase current vs maker peak 41.4 A (read as 10 s): design / high-power edge", "≤ 41.4 A", "30.3 / 42.8 A (73 % / 103 %)", "+27 % / −3 %: gate BT-11"],
    ["ESC current (BLITZ E55, 55 A continuous; motor-side)", "≤ 55 A", "55 % / 78 %", "+45 % / +22 %"],
    ["Battery (DC) current at 21 V: design / high edge (bench supply 40 A)", "≤ 40 A", "25.8 / 36.7 A", "+35 % / +8 %"],
    ["Belt (Gates 2MGT 12 mm, 0.500 N·m at the motor pulley): design / high edge", "factor ≥ 1", "1.66 / 1.16", "+66 % / +16 %"],
    ["Steering actuator (Pololu #5200): mean vs max-efficiency 1.0 kg·cm; peak vs gearbox 2.5 kg·cm", "≥ 1", "mean 0.80 / peak 1.61 kg·cm (pivot friction μ 0.09)", "1.24× (2.41× without friction) / 1.56×"],
    ["90° steering step to 90 % (6 V supply)", "≤ 1.0 s", "0.87 s", "+13 %"],
    ["Main bearings 61804: L10 / s0 at peak load †", "≥ 500 h / ≥ 1.5", "10 050 h / 5.01", "20× / 3.3×"],
    ["Shaft 20 × 17.5 CFRP (FOS) †", "≥ 2.0", "3.06", "+53 %"],
    ["Blade spar with root plug: static † / fatigue (audit-corrected)", "≥ 2.0 / ≥ 1.5", "2.28 / 2.52", "+14 % / +68 %"],
    ["Crank 7075: arm † / pin-exit edge", "≥ 1.5", "≥ 4.2 / not established", "+180 % / FE re-run in progress"],
    ["Rods 2.0 mm (buckling, pinned ends, 47.6 N) / frame struts †", "≥ 2.0", "3.13 / 2.25", "+57 % / +12.5 %"],
    ["Vibration separation (1P–4P), 2485–2505 rpm", "≥ 10 %", "not met in the 26 Nov model (2P: 0.3–8.7 %)", "open: tap test BT-5b before any spin"],
    ["Offset-growth limit speed (+25 % compliance, 115.08 mm rod)", "≥ 1.1 × 2505 = 2756 rpm", "2621–2672 rpm", "not met: 113.5 mm rod under study"],
], [6.2, 3.0, 4.2, 3.6])
a.par("† From the final-geometry FEA of v21.1 at 2490 rpm; the re-run on the 26 Nov load set (CalculiX) is in progress. "
      "Sources: design_point_v21_3.json; cad/v21_3/CHANGES.md; docs/research/steering_sim/README.md; "
      "tools/fea/rerun_2026_11_26/ (modes, crank_pin_insert, limit_speed).", size=8.5, italic=True)
a.par("Open items and how each is closed (also in §10 and the risk register):", bold=True)
OPEN = [
    ["Open item", "Status now", "How it closes"],
    ["Motor continuous (thermal) capability", "Selected. 30.3 A phase current central = 73 % of the 41.4 A peak rating "
     "(read as 10 s; one retailer lists 60 s); 42.8 A (103 %) at the high-power edge", "BT-11 thermal bench (gate before "
     "the first spin); datasheet asked from T-Motor. Fallbacks in build_test_plan.md: a cooling shroud, a lower speed or "
     "the back-up motor, which all cost T/W margin (the V3115 package, +40–45 g, would take the low edge below 2.5)"],
    ["T/W at the lower edge", "2.501 at 535.7 g expected build: ≈ 0.3 g spare to 536.0 g", "BT-2 weigh-in gate per part; "
     "the gearmotor-cradle allowance in the 14.5 g build estimate is now in the CAD; releasing it adds spare mass (its size is not yet recorded)"],
    ["Absolute thrust and power (2D → 3D factor)", "Predicted with a band (13.14–16.11 N at 2485 rpm, 265–586 W at 2495 rpm); not yet measured",
     "BT-7 thrust stand: thrust and shaft power against speed; calibrates k_T and k_P"],
    ["Numerical uncertainty of the CFD", "Verified 20–26 Nov: Fluent vs OpenFOAM −0.7 % thrust / −3.4 % power; "
     "time step halved: 0.8 % / 1.9 %. Fluent design point re-run at 2485 rpm: 14.84 N (+1.8 %); 2495 rpm: 406 W shaft (-1.3 %)",
     "Closed for design use (verification); validation stays with BT-7"],
    ["Rotor vibration margin", "Not met in the 26 Nov model: first forward whirl 80–96 Hz against 2P 83.2 Hz; 3P / 4P cage "
     "modes cannot be placed by analysis", "Specify the shaft-tube lay-up (G ≥ 15 GPa); modal tap test BT-5b before any spin; "
     "BT-6 run-up with order tracking"],
    ["Crank pin-exit edge and crank-to-spar bond", "Not established: fail screening as drawn; boss (2–3.5 mm) and bonded "
     "hub fixes sized", "CalculiX re-run; fixes drawn only if FE confirms; crank-pin coupon (BT-3)"],
    ["Eccentric limit speed", "2621–2672 rpm with the 115.08 mm rod against 2756 rpm needed", "113.5 mm rod in CFD "
     "(OpenFOAM, started 26 Nov); static pull test and stepwise trim on the rig"],
    ["Thrust direction offset φ₀", "CFD: 9–10° from the design axis in both codes; physical budget ±1.14° RSS after calibration",
     "BT-8 vectoring sweep; φ₀ stored in the controller"],
    ["Working offset pre-set", "11.0–11.6 mm static (nominal 11.3) for e_eff 14.0–14.4 mm at 2495 rpm", "Static pull test, then "
     "stepwise trim on the spin rig (BT-6); M3 × 12 stop reaches e 10.0"],
    ["Composite and bond properties", "Typical values used in FEA", "BT-3 coupons: lap shear, insert pull-out, sandwich bend, boss"],
    ["Purchased-part masses", "Motor 76.0 g in CAD (78.6 g listed with leads); #5200 ≈ 11 g", "BT-2 goods-in weighing; ledger and T/W updated"],
]
a.table(OPEN, [4.2, 6.6, 6.2])

# =============================== 2. Stage 1 baseline and evolution ===============================
a = After(anchors[21])
a.par("Stage 1 (CycloDrone-M1) set the concept Stage 2 keeps: one offset point drives the cyclic pitch of all blades, "
      "and one slow actuator turns that point to steer the thrust through 360° at constant speed.")
a.par("**How Stage 2 refined the estimates.**")
a.bullets([
    "Thrust. Our calibrated rotor model adds the air drawn through the rotor. At 4000 rpm this inflow is about 15°, so "
    "the ±20° pitch gives only about ±5.6° of effective blade angle. The Stage 1 geometry therefore makes 5.6–5.8 N, "
    "not 11.4 N, and needs about 5300 rpm for 10 N.",
    "Rotor size and pitch. A larger rotor with the measured-optimum pitch (+45.7° / −27.1°) needs 1960–2050 rpm for "
    "10 N in the same model, at 12 % less power.",
    "Structure. At 4000 rpm each blade pulls outward with about 105 N. A 6 mm-thick NACA 0012 cannot hold a spar of that "
    "strength, so Stage 2 uses a 10.5 mm-thick NACA 0015 with an 8 × 6.4 mm carbon tube.",
    "Mass. Stage 1 estimated 239 g from typical part masses. Stage 2 takes every mass from CAD solids and catalogue "
    "parts: 525.6 g in CAD v21.3, 535.7 g expected build, T/W 2.775.",
    "Final geometry. Ansys Fluent design studies at 2480 rpm (20–25 Nov) confirmed the 14 mm offset, 70 mm "
    "chord, four blades and 25 % pivot (§5, Figure 4)."])
evo = [
    ("150 mm", "220 mm", "Yes", "Larger rotor reaches 10 N at 1960–2050 rpm instead of 3240–3380 rpm; blade acceleration ≈ 880 g → ≈ 470 g; room for a strong spar [CALC]"),
    ("280 mm", "250 mm", "Yes", "Balances blade and frame mass against the wider chord; flow area still grows 0.042 → 0.055 m² [CALC]"),
    ("3", "4", "Yes", "11 % lower speed for 10 N; symmetric linkage forces. Fluent: 5 blades give +1.1 % thrust for +7.6 % power and +34 g [FT][CFD]"),
    ("50 mm, NACA 0012", "70 mm, NACA 0015, pivot 25 % chord", "Yes", "Houses the 8 × 6.4 spar. Fluent: 60 mm chord −10.6 % thrust; 33 % pivot −6.2 % thrust [FT][CFD]"),
    ("4000 rpm", "governed 2495 ± 10 rpm (2485–2505)", "Yes", "Lowest speed that holds T/W 2.5 at the low edge; blade acceleration 1342 g → ≈ 766 g [CFD][CALC]"),
    ("±20° sinusoid, mean 0", "four-bar: +45.7° / −27.1° (first harmonic 35.5°)", "Yes", "Measured optimum class; Fluent offset study: 14 mm best FM incl. pitching (13 mm fails T/W, 15 mm −3.7 % FM) [FT][CFD]"),
    ("eccentric ring with push-rods; linear actuator", "exact four-bar on one eccentric pin; turntable turned 360° by a gearmotor", "Refined", "Ball-bearing pin joints carry load both ways at 41.3 Hz; rotary turntable gives continuous steering [CALC]"),
    ("≈ 270 KV direct-drive motor; micro linear actuator", "T-Motor V2812 KV925 + 5.5 : 1 belt + BLITZ E55; Pololu #5200 380:1 + 4.53 : 1 gear", "Yes", "Sized on the CFD duty: 1.57 N·m at 2495 rpm (2.24 N·m high-power edge); actuator mean 1.24×, gearbox 1.56× [M][CALC]"),
    ("11.4 N at 4000 rpm", "14.58 N at 2485 rpm (band 13.14–16.11 N)", "Yes (method)", "Calibrated model and two-code 2D CFD replace the fixed lift coefficient [CFD][CALC]"),
    ("158.8 W shaft / 196.6 W electrical", "411 W shaft / ≈ 541 W electrical at 2495 rpm (25.8 A battery at 21 V)", "Yes", "CFD aero + blade pitching power, 3D factor, 10 % mechanical losses [CFD][CALC]"),
]
for i, (s1, s2, ch, why) in enumerate(evo):
    fill_row(T[5], i + 1, [s1, s2, ch, why])
for i, row in enumerate([("0.239 kg", "0.5357 kg expected build (0.5256 kg CAD v21.3)", "Yes", "Mass from CAD volumes and real parts, plus audited build items [CAD][M]"),
                         ("4.87", "2.775 at 14.58 N (2.501 at the low edge)", "Yes", "Expected build mass and production-CFD thrust at 2485 rpm [CALC]"),
                         ("CF spar + foam blades; Al end discs; Al Ø4 shaft", "CFRP torsion-box blades; CFRP sandwich spiders and plates; CFRP 20 × 17.5 shaft; CNC Al; PA-CF prints", "Yes", "Stiffness per gram for the FEA load cases: spar bending, frame sway, resonance [FEA]")]):
    fill_row(T[6], i, list(row))
a = After(T[6])
a.fig([OLD / "image4.png"], 16.0, "Design evolution from Stage 1 to CAD v21.1: mass, T/W and the analysis behind each step. "
      "v21.3 then adds the audit fixes: 525.6 g CAD, 535.7 g expected build, T/W 2.775 / 2.501 (§1, §9).")

ensure_rows(T[7], 6)
for i, row in enumerate([
    ("1. Air density 1.225 kg/m³ (ISA sea level)", "Retained", "Standard design condition; the CFD uses 1.2 kg/m³ (2 % lower, conservative); tests correct to measured density", "CFD set-up §5; test plan"),
    ("2. Lift coefficient 0.9 and thrust factor 0.5", "Revised", "Rotor inflow (≈ 15° at 4000 rpm) cuts the Stage 1 geometry to 5.6–5.8 N; Stage 2 uses the calibrated model (±5 %) and 2D CFD in two codes", "stage1_vs_stage2.md; §5"),
    ("3. Profile drag coefficient 0.03", "Revised", "Cyclic pitching raises profile drag; CFD resolves it. Stage 2 rotor FM (3D) ≈ 0.50", "§5; CFD_results_v18.md"),
    ("4. Motor 85 %, ESC 95 %, 10 % mechanical loss", "Retained (values updated)", "Motor + ESC ≈ 80 %, belt 95 %, 10 % losses → 411 W shaft, ≈ 541 W electrical at 2495 rpm", "§8"),
    ("5. Component masses are first estimates", "Completed as planned", "Replaced by CAD solids, catalogue masses and an itemised ledger: 239 g → 525.6 g CAD, 535.7 g expected build", "cyclorotor_v21_3_mass_breakdown.csv; BOM_v21_3.csv"),
]):
    fill_row(T[7], i + 1, list(row), start=0)

ensure_rows(T[8], 7)
for i, row in enumerate([
    ("1. Check the lift coefficient and thrust factor (BEMT, CFD or test)", "Calibrated rotor model; 2D CFD in OpenFOAM and Ansys Fluent; Stage 1 geometry re-run", "Stage 1 geometry 5.6–5.8 N at 4000 rpm. Stage 2: 2D CFD 15.62 N at 2485 rpm (Fluent, fine step, computed) → 14.84 N in 3D; design value 14.58 N; two codes within 0.7 %", "Absolute value measured on the thrust stand (BT-7)"),
    ("2. Detail the cam/ring geometry and confirm the waveform", "Exact four-bar solution; CAD clearance sweeps; pitch logged in CFD every step", "+45.7° / −27.1°; no collisions; transmission angle 74.8–144°; Fluent pitch error 0.0000°", "Rod length matched to ±0.05 mm"),
    ("3. FEA of blade, hub and end discs", "CalculiX models of the load-carrying parts; final-geometry runs at 2490 rpm; independent audit 22 Nov; re-run on the 26 Nov load set in progress", "Spar 2.28 (fatigue 2.52, audit-corrected), shaft 3.06, crank arm ≥ 4.2; crank pin-exit edge not established", "FE re-run; coupon tests confirm composite properties"),
    ("4. Confirm motor, ESC and actuator from datasheets", "Six motors, several ESCs and actuators compared at the CFD duty; actuator time simulation", "V2812 KV925 on 6S, 5.5 : 1 belt; BLITZ E55; Pololu #5200 380:1: mean 1.24×, gearbox 1.56×, 90° in 0.87 s", "Motor continuous current (BT-11)"),
    ("5. Vibration and balance needs", "Campbell diagram and frame modes; two-plane balance check from the CAD", "10 % separation not met in the 26 Nov model; balance G6.3 (rod-stack couple 0.14 g per plane booked); blades matched ±0.02 g", "Tap test BT-5b, then run-up BT-6"),
    ("6. Bearing life under combined loads", "ISO 281 with FEA loads incl. the steady linkage force", "61804 pair 70 mm apart: L10 10 050 h, s0 5.01", "Wear rig BT-3"),
]):
    fill_row(T[8], i + 1, list(row), start=0)

# =============================== 3. Requirements and architecture ===============================
for i, (tt, st) in enumerate([
    ("14.58 N rated (team ≥ 12.5 N)", "Predicted to meet (CFD): 14.58 N at 2485 rpm, 13.14 N at the low edge (+31.4 %); 10 N from 1976–2191 rpm"),
    ("T/W ≥ 2.75 (team; official > 2.5)", "Central 2.775 meets both (+11.0 % over 2.5, +0.9 % over 2.75). Lower edge 2.501: on the official 2.5 line, 9.1 % under the 2.75 team target"),
    ("4-blade cyclorotor, four-bar cyclic pitch", "Verified in CAD and the linkage solver: +45.7° / −27.1°; reproduced exactly in the CFD motion"),
    ("360° direction control at constant thrust", "Linkage geometry verified: direction follows the turntable 1 : 1; actuator mean 1.24× and gearbox 1.56×; 90° in 0.87 s; steering accuracy measured in BT-8"),
    ("CAD, CFD, FEA and kinematics linked and reproducible", "Verified: scripts, automated tests, AutoCAD build checks (0 overlaps, 0 collisions), independent audit, two-code CFD"),
    ("Parts available in India; team processes plus outsourced CNC", "Planned: ≈ 45 h of team work for the first module; prototype Rs 90,347 + 11 lines to quote"),
]):
    fill_row(T[9], i + 1, [tt, st], start=2)
a = After(anchors[32])
a.par("Figure 2 labels the main parts.")
a.bullets([
    "Rotor: four NACA 0015 blades (chord 70 mm, span 250 mm) on 8 × 6.4 mm CFRP spars at 110 mm radius. Two sandwich "
    "spiders (CFRP skins on a foam core) carry the blades and are bonded to aluminium hubs on a 20 × 17.5 mm CFRP shaft.",
    "Pitch control: each spar carries a 25 mm aluminium crank, bonded and pinned, and turns in greased igus iglidur X "
    "flange bushings (XFM-0810-08). A 115.08 mm, 2.0 mm-thick CFRP rod joins each crank, through an equal 27.5 mm crank "
    "pin, to one hardened Ø4 mm eccentric pin.",
    "Thrust steering: the eccentric pin is clamped (collar, M3 tail, captive nut) in a slotted aluminium insert "
    "(offset 10–16 mm) in a printed 68-tooth turntable on a 6800 bearing. A Pololu #5200 380:1 gearmotor with encoder, "
    "held in a bonded cradle in the lower plate, turns it through a 15-tooth pinion (4.53 : 1).",
    "Drive and bearings: a T-Motor V2812 on the upper plate drives an 88-tooth shaft pulley through a 12 mm 2MGT belt "
    "from a hubless 16-tooth pulley (5.5 : 1). Two SKF 61804 bearings sit 70 mm apart in an aluminium cartridge, and "
    "the rotor hangs from them; the upper bearing locates the rotor axially, the lower one floats.",
    "Frame and mounting: two sandwich side plates, three CFRP standoffs and three CFRP struts on bonded spigots. The "
    "module bolts to the vehicle at six M3 points at the standoff ends."])
placeholder_pics(anchors[33], [OLD / "image5.png"], 13.5)
After(anchors[33]).add(cap_par("Figure %d. Module architecture with labelled parts (AutoCAD Mechanical 2027; image of CAD "
                               "Rev V21.1 — the v21.3 changes are inside the frame and linkage, see drawings 01–09)." % nextfig()))

# =============================== 4. Methodology ===============================
cell_pics(T[10].rows[0].cells[0], [OLD / "image6.png"], 15.5,
          "Design workflow: the tools, what flows between them and the feedback loops that changed the design.")
for i, row in enumerate([
    ("Python: tools/cyclo/vectoring.py (exact four-bar, link loads, thrust direction)", "radius, crank, rod, offset, turntable angle, blade inertia", "pitch vs azimuth, rates, link and pin loads, steering map", "Equals the CAD pitch range exactly; 44 automated tests; Fluent UDF pitch error 0.0000°"),
    ("Ansys Fluent 2026 R1 and OpenFOAM v14: 2D URANS, wall-resolved, exact pitch law; LOM-1 rotor model", "geometry, pitch law, rpm, air density", "thrust, power incl. blade pitching, direction, blade loads, design studies", "Two codes within 0.7 % (thrust) / 3.4 % (power); time step halved: < 2 %; rpm scaling within 1.4 %"),
    ("Gmsh + CalculiX 2.23: beam and solid models, gyroscopic modes", "CAD geometry; spin, thrust, torque, linkage and belt loads", "stresses, deflections, modes, bearing loads, stiffness", "Beam vs hand formula 0.3 %; force balance 2 %; boss sub-model at 3 mesh levels"),
    ("CAD mass function and itemised ledger", "CAD solids, densities, catalogue masses", "module and rotating mass, T/W, margin", "AutoCAD mass equals the CSV ledger and the BOM column (525.63 vs 525.6 g)"),
    ("Motor, belt and bearing (ISO 281) calculations; maker ratings", "speed, torque (CFD), battery voltage, ratios", "motor phase and battery current, belt safety factor, bearing life", "Motor maker test point within 5 % of the rated torque"),
    ("Process plan, fits (ISO 286), jigs, BOM", "CAD parts, suppliers, tolerances from sensitivity", "process per part, assembly order, cost", "Every CAD solid has a BOM line"),
]):
    fill_row(T[10], i + 2, list(row))
a = After(anchors[38])
for t_ in [
    "**1. Aerodynamics → speed → structure.** CFD set the rated speed (2290 rpm, then 2480 rpm in the final margin "
    "study, then 2495 ± 10 rpm governed so the low edge holds T/W 2.5). FEA found a spider mode near the "
    "blade-passing frequency; a thicker spider core (4 → 6 mm, +1.1 g) moved it 30 % away. The 26 Nov rotor model "
    "shows the 10 % separation is still not met, so a modal tap test comes before any spin.",
    "**2. Aerodynamics → design geometry.** Five Fluent design studies at 2480 rpm compared offset, chord, blade count and "
    "pivot position on thrust, total power and FM, with the linkage moment. They fixed e = 14 mm, 70 mm chord, four "
    "blades and a 25 % pivot (Figure 4).",
    "**3. Aerodynamics → powertrain.** The CFD duty sets the drive: 411 W and 1.57 N·m at 2495 rpm, 2.24 N·m at the "
    "high-power edge. That duty fixed the 5.5 : 1 belt ratio and the 12 mm belt width (factor 1.66 / 1.16 on the "
    "maker's rating). The blade pitching power found in Fluent (43 W, 2D) is part of the duty, so the motor phase "
    "current is 30.3 A and the motor thermal test BT-11 is the gate before the first spin.",
    "**4. Kinematics → structure → kinematics.** The linkage model found a steady force on the eccentric pin: 31.6 N at "
    "2290 rpm, ≈ 37 N at 2480 rpm. FEA showed its effect on the bearings, which moved 70 mm apart, and on the frame "
    "flex that opens the working offset. Struts, the 20 × 17.5 shaft and an 11.0–11.6 mm static pre-set, trimmed on the "
    "rig, give the working 14.0–14.4 mm at 2495 rpm. The rod-buckling check moved the rods from 1.5 to 2.0 mm.",
    "**5. Structure and powertrain → mass → T/W.** Every change is booked in the mass ledger: 525.6 g in CAD, 535.7 g "
    "expected build. The audit fixes added mass, so five cuts outside the stiffness chain (−4.7 g) brought the low-edge "
    "T/W back to 2.501."]:
    a.par(t_)

# =============================== 5. Aerodynamics ===============================
a = After(anchors[42])
a.par("Approach in one line: the mid-span section of the rotor is solved as 2D unsteady CFD with the exact four-bar "
      "pitch history, in two independent codes. The 2D forces are scaled to the 250 mm span and corrected to 3D with a "
      "published factor band, and a calibrated low-order model gives fast cross-checks.")
for i, v in enumerate([
    "2D URANS (k-ω SST) of the rotor mid-span section with the exact four-bar pitch history on a wall-resolved O-grid, "
    "solved in **two independent codes** (Ansys Fluent and OpenFOAM). 2D forces × 250 mm span; 3D factor band from "
    "published 2D/3D cyclorotor results [5], cross-checked against measured FM [4]. LOM-1 (calibrated momentum + "
    "blade-element model) for sweeps.",
    "**Ansys Fluent 2026 R1 Student**: 2D double precision, pressure-based coupled solver, second-order implicit time, "
    "sliding mesh, compiled UDF cyclo_motion.c (four-bar solved every step). Used for the design studies, the design "
    "point and the code check. **OpenFOAM Foundation v14** (foamRun incompressibleFluid, PIMPLE), used for the "
    "production run and screening. Gmsh 4.15 meshes; Python post-processing (post_cyclo.py, post_forces.py); LOM-1 in "
    "tools/cyclo.",
    "4 × NACA 0015, chord 70 mm, pivot radius 110 mm, span 250 mm, pivot 25 % chord. Four-bar: crank 25 mm, rod "
    "115.08 mm, offset 14 mm → +45.7° / −27.1°. Variants studied in Fluent: offset 13 and 15 mm, chord 60 mm, "
    "5 blades, pivot 33 % chord. End frames enter through the 3D factor.",
    "Air ρ 1.2 kg/m³ (2 % below ISA, conservative), μ 1.8 × 10⁻⁵ Pa·s; hover in still air; far field at 20 R. Fluent "
    "design point and studies at 2480 rpm (tip 28.6 m/s, chord Re ≈ 1.3 × 10⁵), scaled by rpm² / rpm³ to the v21.3 "
    "speeds (thrust 2485, power 2495 rpm; same geometry); code check at 2284 rpm; screening at 1880 rpm. O-grid "
    "248 k cells, first cell 2 × 10⁻⁵ m (y⁺ ≈ 1). Fluent: 1° per step × 8 iterations (studies), 0.5° × 12 (design "
    "point); 12 revolutions; time-weighted mean of revolutions 11–12.",
    "**Verification (numerics):**\n"
    "• Code to code: Fluent vs OpenFOAM at 2284 rpm, thrust −0.7 %, power −3.4 %, direction 1.6°.\n"
    "• Time step: halving it (1° → 0.5°) changes thrust 0.8 % and total power 1.9 %.\n"
    "• Speed scaling: within 1.4 % of rpm² / rpm³.\n"
    "• Cycle convergence: last-revolution change 0.46 % (Fluent) / 0.04 % (OpenFOAM).\n"
    "• Blades equal within 2 %; pitch error 0.0000° every step.\n"
    "• The v21.3 band carries the OpenFOAM two-grid numerical uncertainty: 4.9 % thrust, 24.2 % power.\n"
    "**Validation (vs measured data):** level check only (FM among measured cyclorotors [2, 4]). The thrust stand "
    "BT-7 calibrates the 3D factor.",
    "A 2D section carries no tip vortices or end-frame effects, so the 3D step uses a factor band: thrust 0.90–1.00, "
    "power 1.15–1.55. The flow is modelled fully turbulent, and URANS approximates deep dynamic stall. The band is "
    "carried through every design number, and the thrust stand calibrates it.",
]):
    set_cell(ucells(T[12].rows[i])[1], v, size=8.5)

ensure_rows(T[13], 13)
MATRIX = [
    ("OF-B0", "1880", "e 14 mm (+45.7/−27.1°)", "OpenFOAM 2D URANS, wall functions, 109 k", "screening baseline", "8.40 N (2D), 101.9 W, FM 0.66"),
    ("OF-E15/E16", "1880", "e 15 / 16 mm", "as above", "offset screening", "9.59 N / 9.49 N; e 16 at stall onset"),
    ("OF-P1", "2284", "e 14 mm", "OpenFOAM, wall-resolved O-grid 248 k, y⁺ ≈ 1, 12 rev", "production run", "13.01 N, 178.8 W aero, 80.9°"),
    ("FL-F1", "2284", "e 14 mm", "Fluent, same mesh layout, 1°/step", "code-to-code check", "12.92 N (−0.7 %), 172.6 W (−3.4 %), 79.3°"),
    ("FL-A13", "2480", "e 13 mm (+42.0/−24.8°)", "Fluent, 1°/step, 12 rev", "offset study", "13.03 N, 209.0 W total, FM 0.619"),
    ("FL-A14", "2480", "e 14 mm", "Fluent, 1°/step, 12 rev", "design baseline", "15.39 N, 265.5 W total, FM 0.626"),
    ("FL-A15", "2480", "e 15 mm (+49.7/−29.5°)", "Fluent, 1°/step, 12 rev", "offset study", "17.53 N, 335.1 W total, FM 0.603"),
    ("FL-B60", "2480", "e 14, chord 60 mm", "Fluent, 1°/step, 12 rev", "chord study", "13.75 N, 219.4 W, FM 0.640"),
    ("FL-C5", "2480", "e 14, 5 blades", "Fluent, 1°/step, 12 rev", "blade-count study", "15.55 N, 285.6 W, FM 0.591"),
    ("FL-P33", "2480", "e 14, pivot 33 % chord", "Fluent, 1°/step, 9.5 rev", "pivot study", "14.30 N, 240.7 W, FM 0.619 (rev 8–9)"),
    ("FL-F2ext", "2480", "e 14 mm (final)", "Fluent, 0.5°/step × 12 it, 12 rev", "design point + time-step check", "15.27 N, 217.3 W aero + 43.2 W pitching, FM 0.630"),
    ("L1", "1500–3000", "offset 8–16 mm, turntable 0–360°", "LOM-1, 2 calibrations", "speed / offset sweeps, steering map", "thrust and power vs speed and offset"),
]
for i, row in enumerate(MATRIX):
    fill_row(T[13], i + 1, list(row), start=0, size=8)
a = After(T[13])
a.par("Thrust and power values are 2D (×0.25 m span). 'Total' power = aerodynamic power Mz × Ω + blade pitching "
      "power. FM includes the pitching power except for the OpenFOAM rows.", size=8.5, italic=True)
a.fig([FIG / "D1_design_studies.png"], 16.5, "Fluent design studies at 2480 rpm (within 0.6 % of the v21.3 speeds, "
      "so the ranking holds). The final geometry (blue) "
      "has the best FM among the options that keep the thrust margin. A 13 mm offset fails T/W, a 15 mm offset and "
      "5 blades cost efficiency, the 60 mm chord loses 11 % thrust, and a 33 % pivot loses 6 % thrust.")

for i, v in enumerate([
    "Design point 2485 rpm, the lowest governed speed: **14.58 N** central, band **13.14–16.11 N** "
    "(design_point_v21_3.json: 2D CFD × 3D factor, two-grid uncertainty 4.9 %). Fluent re-run at 2485 rpm (run A2_2485, fine step "
    "0.5°, restarted from F2ext; last-revolution change 0.28 %): 15.62 N (2D) → **14.84 N** at k_T 0.95, +1.8 %. 10 N needs 1976–2191 rpm "
    "(Figures 5, 10).",
    "Power at the 2495 rpm set-point: **411 W shaft** central, band 265–586 W (k_P 1.15–1.55, two-grid uncertainty "
    "24.2 %). Fluent re-run at 2495 rpm (run A2_2495, computed; last-revolution change 0.16 %): aerodynamic 225.8 W + "
    "blade pitching 44.6 W = 270.3 W (2D) × k_P 1.35 ÷ 0.90 (10 % mechanical) → 406 W, 1.3 % below the design basis. Electrical ≈ **541 W** at "
    "the battery (belt 0.95, motor + ESC 0.80), i.e. **25.8 A at 21 V**; motor phase current 30.3 A (full chain in "
    "Section 8). The blade pitching power is part of every power number.",
    "Each blade's force peaks at ≈ 26 N (2D-equivalent) once per turn, with all four blades on the same trace. The "
    "aerodynamic pitching moment about the pivot peaks at 0.33 N·m per blade, which loads the crank and rod. The spin "
    "load (≈ 194 N per blade at 2480 rpm) still dominates the spar.",
    "Fluent: air speed, vorticity, pressure coefficient, blade pressure and y⁺ at 2480 rpm; force per blade against "
    "azimuth; convergence (Figure 6). OpenFOAM equivalents in CFD_results_v18.md §3.4.",
    "Speed: thrust ∝ rpm² and power ∝ rpm³ within 1.4 % (Fluent 2284 vs 2480 rpm). The Fluent studies at 2480 rpm "
    "(Figure 4):\n"
    "• Offset 13 / 14 / 15 mm: 13.03 / 15.39 / 17.53 N; FM 0.619 / 0.626 / 0.603.\n"
    "• Chord 60 mm: −10.6 % thrust.\n"
    "• 5 blades: +7.6 % power, −5.6 % FM.\n"
    "• Pivot 33 %: −6.2 % thrust and a −33 % linkage moment.\n"
    "• Time step 1° → 0.5°: < 2 %.",
    "Verification: two independent CFD codes agree (0.7 % thrust, 3.4 % power). The result is time-step independent "
    "(< 2 %), cycle-converged, wall-resolved and blade-periodic. This shows the 2D equations are solved reliably; it "
    "does not show the 3D number matches the real rotor.\n"
    "Validation: FM sits among measured cyclorotors (a level check). The 3D band is carried through every design "
    "number: at its low edge the module still makes 13.14 N (+31.4 %), T/W 2.501. The thrust stand BT-7 calibrates it. "
    "The Fluent design point was re-run at 2485 rpm (thrust, computed); the 2495 rpm run gives the power (computed, 406 W shaft).",
]):
    set_cell(ucells(T[14].rows[i + 1])[1], v, size=8.5)
cell_pics(T[14].rows[7].cells[0], [FIG / "A1_thrust_power_vs_rpm_v21_3.png"], 16.0,
          "Left: 3D thrust against rotor speed (v21.3 design band, 14.58 N at 2485 rpm) with the Fluent and OpenFOAM "
          "points (× k_T 0.95) at the speeds they were run. Right: shaft power against speed (411 W at 2495 rpm, blade "
          "pitching included) with the Fluent design point. Grey: governed band 2485–2505 rpm.")
cell_pics(T[14].rows[8].cells[0], [FLOW / "04_vorticity.png", FLOW / "03_pressure_coefficient.png"], 7.9,
          "Ansys Fluent at 2480 rpm (one instant): vorticity (left) and pressure coefficient (right). The force per "
          "blade against azimuth and the convergence history are in Figure 7.")
a = After(T[14])
a.fig([RES / "F2ext_plots.png"], 15.5, "Fluent design-point run (0.5° steps, 12 revolutions). Panels: total thrust "
      "per step with per-revolution means; force on each blade over the last revolution; aerodynamic power; blade-1 "
      "pitch error against the four-bar target (0.0000°).")
a.par("**Where the codes and models agree and differ.** All rows below are at 2284 rpm, offset 14 mm, 2D-equivalent:")
a.bullets(["Fluent and OpenFOAM agree within 0.7 % on thrust and 3.4 % on power.",
           "Two OpenFOAM near-wall treatments agree within 5 % on thrust.",
           "LOM-1 predicts 9–21 % less thrust and 38–78 % more power than the CFD. Its quasi-steady drag model has "
           "no unsteady lift, so the design uses the CFD and keeps LOM-1 as a lower bound."])
a.par("Both codes put the thrust 9–10° from the design axis. The controller stores this as the offset φ₀ and "
      "calibrates it on the stand.")
a.table([
    ["Method (2284 rpm, e 14 mm)", "Thrust (N)", "Aero power (W)", "Direction"],
    ["Ansys Fluent F1 (sliding mesh, UDF motion)", "12.92", "172.6", "79.3°"],
    ["OpenFOAM production (O-grid, wall-resolved)", "13.01", "178.8", "80.9°"],
    ["OpenFOAM wall functions, 1880 rpm scaled by rpm² / rpm³", "12.4", "182.7", "89.5°"],
    ["LOM-1 optimistic / conservative", "11.8 / 10.3", "246.2 / 318.4", "≈ 105°"],
], [7.8, 2.6, 3.0, 2.4])
a.fig([FIG / "C1_fluent_vs_openfoam.png"], 16.0, "Code-to-code check at 2284 rpm: thrust per revolution in Fluent and "
      "OpenFOAM (left) and the differences over revolutions 11–12 (right). Full write-up: CFD_Code_Comparison_"
      "OpenFOAM_vs_Fluent.docx.")
a.fig([FIG / "C3_time_step_check.png"], 16.0, "Time-step check at 2480 rpm: 0.5° vs 1° per step.")
a.fig([OLD / "image13.png"], 11.0, "Thrust against rotor speed with the offset–speed coupling (13 Nov study, 12.4 mm "
      "pre-set, design_margin_study.md §9.7); 10 N needs 1976–2191 rpm. With the 26 Nov loads the static pre-set is "
      "11.0–11.6 mm, trimmed on the rig to e_eff 14.0–14.4 mm at 2495 rpm.")

# =============================== 6. Kinematics ===============================
a = After(anchors[54])
a.par("Each blade has its own four-bar linkage (Figure 11).")
a.bullets(["The blade pivots on its spar at 110 mm radius.",
           "A 25 mm crank on the spar is joined by a 115.08 mm rod to one pin shared by all four rods.",
           "The pin sits 14 mm off the rotor axis, so the pivot-to-pin distance changes once per turn.",
           "This rocks the crank and gives the blade pitch +45.7° / −27.1° (Figure 12).",
           "The CFD drove the blades with this exact law (pitch error 0.0000° every step)."])
a.par("**Steering.** Turning the pin about the rotor axis (turntable angle ε) shifts every blade's pitch cycle by the "
      "same angle. The thrust turns with it, one degree for one degree, at constant magnitude (Figure 13). The offset "
      "is set on the ground in a 10–16 mm slot. The static pre-set is 11.0–11.6 mm (nominal 11.3), trimmed on the rig so "
      "that rotor and frame flex give the working 14.0–14.4 mm at 2495 rpm; an M3 × 12 stop screw holds it.")
placeholder_pics(anchors[55], [OLD / "image14.png", OLD / "image15.png"], 7.9)
After(anchors[55]).add(cap_par("Figure %d. Left: linkage layout at 14 mm offset from the closure equation (pitch "
                               "+45.70° / −27.13°, identical to the CAD). Right: the CAD pitch mechanism with cranks, "
                               "rods, ball-bearing rod eyes, the pin in the slotted insert, turntable and gearmotor." % nextfig()))
for i, (v, ev) in enumerate([
    ("5.7–6.5", "Mean pitch over the 10–16 mm slot (+0.15° per mm); 6.13° at 14 mm. Rods 2.0 mm, fixed and bonded, length set in a jig to ±0.05 mm (±0.14°) [CALC]"),
    ("24.7–41.5", "First-harmonic amplitude over the slot; 35.5° at the working 14 mm (+45.7 / −27.1°) [CALC]"),
    ("0–360", "Continuous turntable rotation; encoder ≈ 20 670 counts per turntable turn (0.017°); magnetic index for homing [M][CAD]"),
    ("88.0", "Pin travel per full turntable turn at 14 mm offset; ±180° steering = ±815° at the gearmotor (4.53 : 1) [CALC]"),
    ("−0.304 ± 0.303 N·m", "Turntable torque at 2505 rpm with pivot friction μ 0.09 (−0.157 ± 0.297 without), 26 Nov load set. Gearmotor: mean 0.80 kg·cm vs max-efficiency 1.0 → 1.24× (2.41× without friction); peak 1.61 vs gearbox 2.5 kg·cm → 1.56× [CALC][M]"),
    ("360", "Direction = turntable angle + fixed offset φ₀ (identity of the rigid linkage, verified to 10⁻¹²); φ₀ ≈ 9–10° in both CFD codes; physical budget ±1.14° RSS after calibration [CALC][CFD]"),
    ("90° in 0.87 s", "Time simulation with the 4P load: 90° step to 90 % in 0.87 s at 6 V (1.11 s at 5 V, so a regulated 6.0 V supply); thrust magnitude through rotor speed at 2–5 Hz (steering_sim) [M][CALC]"),
]):
    set_cell(ucells(T[15].rows[i + 1])[1], v, size=8.5)
    set_cell(ucells(T[15].rows[i + 1])[3], ev, size=8.5)
for i, row in enumerate([
    ("Turntable angle ε (gearmotor position command, 4.53 : 1)", "Eccentric pin rotates about the rotor axis; every blade's schedule shifts in azimuth", "Direction φ_T = ε + φ₀; |T| unchanged", "dφ_T/dε = 1 (exact); 360°; 90° in 0.87 s (Figure 13)"),
    ("Rotor speed Ω (BLITZ E55 telemetry, PI governor on the Pico 2)", "Blade speed ΩR; working offset grows with Ω (≈ 11.3 → 14.0–14.4 mm at 2495 rpm)", "|T| = 14.58 N at 2485 rpm (band 13.14–16.11 N); direction unchanged", "Governor holds 2495 rpm within 2.5–4.7 rpm for ±10 % torque steps; band ±10 rpm (Figure 10)"),
    ("Slot offset e (ground adjustment 10–16 mm, trimmed on the rig)", "Pitch amplitude 24.7–41.5°; rod length fixed (bonded, jig ±0.05 mm)", "|T| at a given rpm; blade matching (±0.05 mm → ±0.14°)", "Fluent offset study 13/14/15 mm (Figure 4)"),
]):
    fill_row(T[16], i + 1, list(row), start=0)
cell_pics(T[16].rows[4].cells[0], [OLD / "image16.png", OLD / "image17.png"], 7.9,
          "Pitch against rotor azimuth: the four blades at 14 mm offset (left) and the effect of the offset (right).")
cell_pics(T[16].rows[5].cells[0], [OLD / "image18.png"], 9.0,
          "Thrust steering: the rotor along its axis at turntable angles 0/90/180/270° from the linkage solver; "
          "the CAD at the same angles follows.")
c = T[16].rows[5].cells[0]
pp = c.add_paragraph()
pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for k in (19, 20, 21, 22):
    pp.add_run().add_picture(str(OLD / ("image%d.png" % k)), width=Cm(3.6))
a = After(anchors[61])
a.par("The actuator load comes from a moment balance of each blade assembly.")
a.bullets(["The four rod forces add up at the pin to a turntable torque that ripples four times per turn: "
           "−0.304 ± 0.303 N·m with pivot friction (μ 0.09) and −0.157 ± 0.297 N·m without it, at 2505 rpm "
           "(26 Nov load set, which includes the CFD blade pitching moment).",
           "At 167 Hz the ripple is far above the actuator bandwidth; the gearmotor's reflected inertia limits the "
           "turntable motion to 0.0005–0.0027°. So the motor current follows the mean load, and the gear teeth carry the peak.",
           "Mean demand 0.80 kg·cm with friction (0.42 without) against Pololu's maximum-efficiency torque of 1.0 kg·cm: "
           "1.24× (2.41×). Peak 1.61 kg·cm against the gearbox's 2.5 kg·cm instantaneous limit: 1.56×. The gearmotor "
           "works inside every Pololu limit.",
           "Response (time simulation, PD control on the 12-count encoder): a 90° step against the load reaches 90 % in "
           "0.87 s at 6 V, inside the 1.0 s target; at 5 V it takes 1.11 s, so the DRV8838 runs from a regulated 6.0 V. "
           "Holding current 0.08–0.21 A; final error ≤ 0.2°.",
           "Backlash: without friction the load torque changes sign four times per turn, so a light torsion spring "
           "(≈ 0.15–0.2 N·m) biases the turntable onto one gear flank."])
a.par("**Control law.** It is simple because, in the linkage geometry, the thrust direction equals the turntable angle "
      "plus a fixed offset φ₀.")
a.bullets(["Both CFD codes place the thrust 9–10° from the design axis. The controller starts with that φ₀ and stores "
           "the value measured on the stand at three speeds (Figure 14).",
           "The direction error budget is ±1.14° RSS (±2.11° worst case) after calibration, set mainly by gearmotor "
           "backlash and homing. BT-8 measures it."])
a.fig([OLD / "image23.png"], 11.5, "Control logic: turntable command = desired direction − φ₀(rpm); speed command "
      "from the thrust map with the governor at 2495 ± 10 rpm (watchdog 2515 rpm); index homing.")

# =============================== 7. Structure ===============================
for i, v in enumerate([
    "Blade (3D solid: skin, foam core, spar); rotor and shaft (beam model with gyroscopic modes); spider bosses (refined "
    "3D sub-models); frame with struts and motor pad; crank and Ø4 crank pin; eccentric pin and turntable insert; rods "
    "and struts (buckling); bearings (ISO 281).",
    "Spin, pitch acceleration and air loads on each blade; thrust; steady linkage force (≈ 37 N at 2480 rpm, 60 N "
    "design); belt pull; 3 g sideways on the frame.\n"
    "• Rotor torque in the FEA was 1.32 / 1.64 N·m. The v21.3 duty is 1.57 / 2.24 N·m at 2495 rpm. The shaft torsional "
    "shear at 2.24 N·m is about 3.5 MPa, small next to the linkage-force bending that sizes the shaft.\n"
    "• Blade, crank, crank pin and modes were run on the v21.1 final geometry at 2490 rpm (25 load steps); the other "
    "parts were scaled by speed squared. An independent audit (22 Nov) corrected the load set; the re-run on the "
    "26 Nov load set at 2505 rpm (CalculiX, plus Python screening and a rotor modal model) is in progress.",
    "Rotor on the two 61804 bearings as springs of 7.5–15 N/µm (bearing + frame, assumed; 4.1–30 N/µm in the 26 Nov "
    "modal check); torque reacted at the pulley; spar held at the crank; spider bonded at the hub; frame bolted at both plates.",
    "Woven CFRP 60 GPa, CFRP tube 110 GPa, foam 36 MPa (Evonik), PA-CF 3.86 GPa / 92 MPa (Bambu), aluminium 6061-T6 "
    "and 7075-T6, hardened steel dowel; composite strengths halved for screening.",
    "Blade 60 758 nodes (quadratic wedges); spider-boss sub-model at three mesh levels (point stress within 6 %); crank "
    "32 162; frame plate layered solid 36 k; rotor and frame beam models. Checks: beam vs hand formula 0.3 %, reactions "
    "vs force balance 2 %.",
    "CFRP 300 MPa static, 150 MPa at holes and in fatigue; Tsai–Wu > 1.5; aluminium fatigue by Goodman; bearing L10 "
    "≥ 500 h, s0 ≥ 1.5; vibration modes ≥ 10 % from the excitation at the rated speed; FOS targets: composites ≥ 2, "
    "metals ≥ 1.5.",
]):
    set_cell(ucells(T[17].rows[i + 1])[1], v, size=8.5)
for i, row in enumerate([
    ("Spin + pitch acceleration + air load", "Spar with root plug 65.9 MPa mid-span (root 44.7 MPa); skin ≈ 40 MPa", "Tip twist 0.58°", "Spar 2.28 (fatigue 2.52, audit-corrected); skin 3.75", "Closed CFRP skin; 20 mm CF root plug bonded in the spar; 8 bonded spar stop rings"),
    ("60 N design linkage force + belt + torque", "≈ 49 MPa at peak load; 65 MPa at 60 N", "—", "3.06 (3.72 vs 240 MPa)", "20 × 17.5 CFRP; bearings 70 mm apart (L10 10 050 h)"),
    ("Blade boss load at speed", "Point stress lower ≈ 45 MPa, upper ≤ 57 MPa (worst case)", "—", "3.32 / 2.61 (4.4 bonded)", "Doubler on the lower bosses; bonded bushings"),
    ("Rotor reactions + belt + 3 g", "Plate / pad / strut 11 / 25 / 25 MPa", "Pad tilt 0.21°", "2.25 (strut buckling)", "Three CFRP struts; pad bonded round the cartridge"),
    ("Rod force −34.3 … +20.1 N + spin (v21.1); rods up to 47.6 N compression (26 Nov)", "Crank 79.0 MPa static; crank pin 118 MPa", "Pin tip 0.13 mm", "Crank arm ≥ 4.2; pin-exit edge and crank pin not established (FE re-run); rods 3.13 (2.0 mm, buckling)", "7075-T6 crank with Ø4 H7 hole; plain 27.5 mm pins with bonded retainers; 2.0 mm CFRP rods; ball-bearing rod eyes"),
]):
    fill_row(T[19], i, list(row))
cell_pics(T[19].rows[5].cells[0], [OLD / "image24.png", OLD / "image25.png"], 7.9,
          "Von Mises stress (CalculiX): blade skin (left) and crank with the Ø4 pin (right). Further plots follow.")
c = T[19].rows[5].cells[0]
pp = c.add_paragraph()
pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for k in (26, 27):
    pp.add_run().add_picture(str(OLD / ("image%d.png" % k)), width=Cm(7.9))
a = After(anchors[72])
a.par("**Status after the 22 Nov audit.** Final-geometry FEA of CAD v21.1 (2490 rpm) with the audit corrections; the "
      "re-run on the 26 Nov load set is in progress. Not every part is yet shown to meet its target:")
a.bullets(["Blade spar 2.28 against the 150 MPa screen; fatigue 2.52 after the audit correction (target 1.5). The root "
           "plug lowers the root stress from 74.1 to 44.7 MPa.",
           "Crank arm ≥ 4.2.",
           "Rods: 2.0 mm quasi-isotropic CFRP, buckling factor 3.13 at 47.6 N with pinned ends (was 1.32 for 1.5 mm).",
           "Pivot bushings: igus XFM-0810-08 (iglidur X, 8 mm long), greased: p·v margin 1.31 on the peak; dry they fail, "
           "so they stay greased."])
a.par("Scaled from runs at 2290–2400 rpm (v21.1): shaft 3.06, bearings L10 10 050 h, spider bosses 3.32 / 2.61, "
      "eccentric pin 3.46, struts 2.25. Blade tip twist is 0.58°, under the 1° limit.")
a.par("**Not yet established, each with a defined next step:**")
a.bullets(["Rotor vibration: the 10 % separation target is not met in any case of the 26 Nov model (first forward "
           "whirl 80–96 Hz against 2P = 83.2 Hz; 3P / 4P cage modes 3–9 %). Moving the speed band does not help. "
           "Next: specify the shaft-tube lay-up (G ≥ 15 GPa), a modal tap test BT-5b before any spin, then BT-6.",
           "Crank pin-exit edge and crank-to-spar bond: fail screening as drawn (0.67–0.95 and 0.78). Fixes are sized "
           "(a 2–3.5 mm boss with a slip fit and Loctite 648; a bonded Ø10 hub) and drawn only if the CalculiX run "
           "confirms them. Crank-pin coupon in BT-3.",
           "Eccentric limit speed: 2621–2672 rpm with the 115.08 mm rod against 2756 rpm needed. A 113.5 mm rod is in "
           "CFD; the pre-set is measured by a static pull test and trimmed stepwise on the rig."])
a.par("**Design changes made because of the FEA and the audit:**")
a.bullets(["Shaft 10 × 8 → 20 × 17.5 mm, and bearings 6802 → 61804, 70 mm apart; upper bearing locating, lower floating.",
           "Solid → sandwich plates and spiders; spider core 4 → 6 mm.",
           "Three frame struts on bonded spigots and a bonded motor pad.",
           "Ø4 crank pins, all 27.5 mm, and a 10 × 4.5 crank with a Ø4 H7 hole; rods 1.5 → 2.0 mm.",
           "Spar root plugs and spar stop rings.",
           "Clamped eccentric pin (collar, M3 tail, captive nut); static pre-set 11.0–11.6 mm."])
a.fig([OLD / "image28.png", OLD / "image29.png"], 7.9, "Left: beam model of the rotor cage at 2480 rpm. Right: frame "
      "with the three struts (von Mises).")
a.fig([OLD / "image30.png", OLD / "image31.png"], 7.9, "Left: speed window of the 20 × 17.5 shaft over the "
      "bearing-stiffness range (v21.1 model; the 26 Nov model does not meet 10 %, see text). Right: working offset "
      "against speed with the 13 Nov loads (12.4 mm pre-set); with the 26 Nov loads the pre-set is 11.0–11.6 mm.")

# =============================== 8. Powertrain ===============================
for i, row in enumerate([
    ("T-Motor Velox V2812 KV925, 6S", "41.4 A peak (read as 10 s)", "76.0 g", f"At 2495 rpm: phase current {IC} A central (73 % of the peak rating), {IH} A (103 %) at the high-power edge; motor 13 720 rpm, {QM_C:.2f} / {QM_H:.2f} N·m. Thermal capability is the open item (BT-11). Pulley bonded to the bell face + Loctite 638 on the M5 stub: ≈ 5 N·m capacity"),
    ("iFlight BLITZ E55 (55 A continuous, BLHeli_32)", "55 A", "5.7 g", f"Motor-side (phase) current 55 % of rating at the design point, 78 % at the high-power edge; battery side {IB} / {IBH} A; eRPM telemetry for the governor"),
    ("6S LiPo, 21.0 V under load (end of pack); bench supply ≥ 40 A", "21 V", "—", f"Electrical input ≈ {PEL} W = 21 V × {IB} A battery current at the design point ({PEL_HI} W, {IBH} A at the high edge); throttle 78–95 % central for 0.05–0.17 Ω; outside the module mass (official module list)"),
    ("Pololu #5200 380:1 micro gearmotor + 12 CPR encoder + DRV8838 at 6.0 V; 68T/15T (4.53 : 1)", "1.0 kg·cm max-efficiency; 2.5 kg·cm gearbox", "≈ 11 g", "Continuous 360° turntable; mean 0.80 kg·cm → 1.24×; peak 1.61 kg·cm → 1.56× on the gearbox; 90° in 0.87 s"),
]):
    fill_row(T[20], i + 1, list(row))
for i, row in enumerate([
    ("2 × SKF 61804-2RS1, 70 mm apart (upper locating, lower floating); 6800 turntable bearing; ball-bearing rod eyes; igus XFM-0810-08 iglidur X pivots, greased", "L10 10 050 h (v21.1 loads)", "—", "Steady linkage force, not thrust, sizes them: s0 5.01; re-check on the 26 Nov load set"),
    ("Raspberry Pi Pico 2 (RP2350) + magnetic index sensor", "RP2350", "3 g", "PI speed governor 2495 ± 10 rpm, gearmotor position loop (1 kHz PD), homing"),
]):
    cells = ucells(T[21].rows[i])
    for k, v in enumerate(row):
        set_cell(cells[k + 1], v, size=8.5)
for i, (v, basis) in enumerate([
    (f"{PC:.0f} at 2495 rpm (band {PLO:.0f}–{PHI:.0f})", "v21.3 basis (OpenFOAM report §8), incl. blade pitching power; Fluent computed at 2495 rpm: 270.3 W (2D) × k_P 1.35 ÷ 0.90 = 406 W [CFD][CALC]"),
    (f"≈ {PEL} ({PEL_HI} high edge)", f"Battery side: {PC:.0f} W ÷ 0.95 belt ÷ 0.80 motor + ESC = {PEL} W = 21 V × {IB} A ({IBH} A high edge) [CALC]"),
    (f"{IH} phase / {IBH} battery", f"Motor phase (winding) current Q_motor / Kt + 1 A at the high-power edge; design point {IC} A phase, {IB} A battery at 21 V. ESC rated 55 A (motor-side) [CALC]"),
    ("+27 / −3", "Phase current against the maker's 41.4 A peak rating, read as 10 s (one retailer lists 60 s): 73 % central, 103 % at the high-power edge. No continuous rating is published; BT-11 sets it (open item)"),
    ("+24 (1.24×)", "Mean demand 0.80 kg·cm vs max-efficiency 1.0 kg·cm (2.41× without pivot friction); peak 1.61 vs gearbox 2.5 kg·cm: 1.56× [CALC][M]"),
    ("0.0240", "ESC 5.7 + actuator 11.3 + index sensor 1 + wiring 6 g (CAD mass breakdown); Pico 2 off-module"),
]):
    cells = ucells(T[21].rows[i + 3])
    set_cell(cells[1], v, size=8.5)
    set_cell(cells[3], basis, size=8.5)
cell_pics(T[21].rows[9].cells[0], [FIG / "A2_power_signal_flow_v21_3.png"], 15.5,
          "Power and signal flow of the module at the v21.3 duty, 2495 rpm (design point / high-power edge).")
a = After(T[21])
a.par("**Drive checked against the makers' ratings** at the central power (411 W at 2495 rpm) and at the high-power "
      "edge of the prediction band (586 W, the most pessimistic CFD and 3D-factor combination):")
a.table([
    ["Part", "Maker rating", "Central", "High-power edge", "Within the rating?"],
    ["Motor T-Motor V2812 KV925", "41.4 A peak (read as 10 s; one retailer lists 60 s)", "30.3 A (73 %)", "42.8 A (103 %)", "Central: yes. High edge: at the peak rating"],
    ["ESC iFlight BLITZ E55", "55 A continuous", "55 %", "78 %", "Yes"],
    ["Belt Gates 2MGT 12 mm", "0.500 N·m at the motor pulley", "factor 1.66", "factor 1.16", "Yes"],
    ["Battery 6S at 21.0 V (end of pack)", "throttle ≤ 100 %", "78–95 %", "81–105 %", "Yes, except the high edge with 0.17 Ω ESC + wiring"],
    ["Gearmotor Pololu #5200", "1.0 kg·cm max-efficiency, 2.5 kg·cm gearbox", "mean 0.80", "peak 1.61", "Yes"],
], [3.4, 4.2, 2.4, 2.6, 4.4], size=8.5)
a.bullets(["Only the motor at the pessimistic edge of the band reaches its peak rating; at the central prediction it "
           "runs at 73 %.",
           "Throttle against ESC + wiring resistance at 21.0 V: central 78 / 85 / 95 % for 0.05 / 0.10 / 0.17 Ω; high "
           "edge 81 / 91 / 105 % (docs/research/steering_sim/README.md).",
           "Motor pulley: the 16T pulley sits on the 5 mm / M5 propeller stub, bonded to the bell face with Loctite 638 "
           "on the face and the thread: ≈ 5 N·m against 0.43 N·m at the high edge, independent of the thread hand.",
           "Battery current 25.8 A at 21 V (36.7 A at the high edge), inside the 40 A bench supply."])
a.par("**Power and current chain (design point, 2495 rpm; high-power edge in brackets).** Two currents appear in this "
      "report and they are not interchangeable:")
a.bullets(["**Motor phase current**, I_ph: the current in the motor windings (DC-equivalent). It sets the motor "
           "torque and heating, so it is compared with the motor rating and the ESC rating.",
           "**Battery current**, I_b: the DC current drawn from the 6S pack. It sets the battery and supply load and "
           "satisfies P_el = V × I_b."])
a.table([
    ["Step", "Relation", "Design point", "High-power edge"],
    ["1. Rotor shaft power, 3D (aero + blade pitching)", "v21.3 basis (OpenFOAM report §8); Fluent computed at 2495 rpm: 406 W", "411 W", "586 W"],
    ["2. Rotor torque", "P ÷ ω_rotor, ω = 261.3 rad/s (2495 rpm)", "1.573 N·m", "2.243 N·m"],
    ["3. Motor output power", "÷ 0.95 belt", "432.6 W", "616.8 W"],
    ["4. Motor torque", "÷ ω_motor, ω = 1437.0 rad/s (13 720 rpm, 5.5 : 1)", "0.301 N·m", "0.429 N·m"],
    ["5. Motor phase current I_ph", "Q ÷ Kt + I0; Kt = 60/(2π·925) = 0.01032 N·m/A, I0 = 1 A (quoted basis 30.3 / 42.8 A)", "30.2 A", "42.6 A"],
    ["6. Electrical power at the battery P_el", "÷ 0.80 (motor ≈ 0.84 × ESC 0.95)", "541 W", "771 W"],
    ["7. Battery current I_b at 21 V (end of pack)", "P_el ÷ 21 V", "25.8 A", "36.7 A"],
    ["   Battery current at 22.2 V (nominal)", "P_el ÷ 22.2 V", "24.4 A", "34.7 A"],
    ["8. Check: average motor voltage and duty", "P_el × 0.95 ÷ I_ph; ÷ 21 V", "17.0 V; 81 %", "17.1 V; 81 %"],
    ["9. Check: battery current from the phase current", "I_b = I_ph × duty ÷ η_ESC = 30.3 × 0.808 ÷ 0.95", "25.8 A", "36.7 A"],
], [5.0, 6.4, 2.6, 2.6], size=8.5)
a.par("Why 21 V × 30.3 A (636 W) is not the input power: the ESC works as a step-down converter. It applies an average "
      "of ≈ 17.0 V to the motor (back-EMF 14.8 V at 13 720 rpm plus the winding drop), so the winding current is "
      "higher than the battery current by 1/duty. Power is conserved through the ESC: 21 V × 25.8 A × 0.95 ≈ "
      "17.0 V × 30.3 A ≈ 514 W into the motor, of which 433 W leaves the motor shaft (motor loss ≈ 81 W; implied winding "
      "resistance ≈ 70 mΩ, typical for this motor class, to be measured in BT-11). The maker's 41.4 A rating "
      "was taken at full throttle (1013 W ÷ 41.4 A ≈ 24.5 V), where duty ≈ 1 and phase and battery current are equal, "
      "so comparing the phase current with it is the correct thermal comparison. BT-7 / BT-11 log both currents "
      "(ESC telemetry for phase, INA226 shunt for battery).", size=10)
a.par("**How the motor question closes.** The motor thermal bench BT-11 is the gate before any spin, and the motor "
      "datasheet is requested from T-Motor (10 s or 60 s peak). The drive is kept: the only package found that "
      "covers the high-power edge with margin (T-Motor V3115 900KV, a larger ESC and a wider belt) adds about 40–45 g, "
      "which would take the low-edge T/W below 2.5. If the V2812 runs hot in BT-11:")
for s in ["Rung 1: a rotor-wake cooling shroud (+2–3 g), then re-test.",
          "Rung 2: a lower governed speed or the back-up motor (build_test_plan.md); both cost T/W margin and are "
          "re-checked against the 2.5 line before flight."]:
    a.par("• " + s, size=10, after=2)

# =============================== 9. DFMA ===============================
for i, row in enumerate([
    ("Foam + CFRP", "Hot-wire foam core, two 93 g/m² carbon plies over the 8 × 6.4 spar, closed mould, vacuum bag, 60 °C post-cure", "Profile ±0.2; spar on 25 % chord ±0.1; set of 4 matched ±0.02 g", "Fabric and epoxy: TNT Ecomp, IndiaMART; mould printed in-house"),
    ("CFRP sandwich", "Foam-core panel, vacuum-bagged, CNC-routed, potted inserts; CFRP standoffs and struts bolted", "Standoffs matched ±0.05; plates parallel within 0.2", "Carbonmatrix (IndiaMART); routing Karkhana.io"),
    ("CFRP tube", "Roll-wrapped 20 × 17.5, cut and lapped; aluminium cartridge with both seats turned in one set-up", "Journal 20 −0.005/−0.025; seats coaxial 0.01 over 70 mm", "TNT Ecomp; SKF 61804 via Moglix"),
    ("Al 6061-T6", "CNC-turned hubs; both spiders cut by one program, bonded in the rotor jig", "Pivot circle R 110 ±0.05; spiders coaxial 0.05", "Local CNC (1–2 weeks); igus India bushings"),
    ("PA-CF, Al, steel", "Printed 68T turntable with turned Al insert and 10–16 mm slot; turned, hardened Ø4 eccentric pin (Ø7 collar, M3 tail) clamped by a captive DIN 562 nut; M3 × 12 stop; 6800 bearing; 7075 pinion; bonded PA-CF gearmotor cradle", "Gear centre distance 33.2 +0.05/+0.10 (set in the cradle slots); seat Ø19 M7", "In-house printer; pin turned locally; Pololu imported"),
    ("7075, CFRP", "Cranks CNC-milled four at a time with a Ø4 H7 hole; plain 27.5 mm crank pins with bonded retainer collars; 2.0 mm CFRP rods with bonded eyes, reamed, bearings bonded in a length jig", "Crank 25.00 ±0.02; rod 115.08 ±0.05 (0.1 mm = 0.27° pitch)", "Karkhana.io or local CNC"),
]):
    fill_row(T[23], i, list(row))
a = After(anchors[84])
a.par("Six sub-assemblies are built and checked separately:")
a.bullets(["SA1: blades.", "SA2: rotor cage, built in a jig.", "SA3: linkage.",
           "SA4: upper plate with the cartridge and motor.", "SA5: lower plate with the turntable and gearmotor.",
           "SA6: standoffs."])
a.par("Final assembly goes top-down, so the rotor hangs from its bearings as in operation (Figures 19–22).")
a.par("**Steps that need care:**")
a.bullets(["matching blade masses to ±0.02 g (no per-blade ballast; the rotor is balanced as a whole to G6.3);",
           "closing the upper spider over the spars in the jig (the spars cannot be slid through both spiders), then "
           "bonding the spar stop rings with each blade at mid-play;",
           "stacking the four rod-eye bearings on the pin in order;",
           "bearing setting: upper 61804 locating between the cartridge lip and the strut-collar tabs, lower floating, "
           "inner-ring stack trapped by the two axial rings;",
           "fitting the cartridge from the top and bonding and bolting the lower lug ring;",
           "trimming the eccentric pre-set on the rig after the static pull test."])
a.par("Each step has a jig or gauge. Acceptance: pitch +45.7° / −27.1° ±0.5° at four turntable angles, run-out "
      "≤ 0.1 mm, balance grade G6.3.")
placeholder_pics(anchors[85], [OLD / "image33.png"], 6.5)
a = After(anchors[85])
a.add(cap_par("Figure %d. Exploded view of the module (CAD)." % nextfig()))
a.fig([OLD / "image34.png"], 15.0, "Assembly sequence SA1–SA6, final assembly and checks.")
a.fig([OLD / "image35.png"], 15.0, "Assembly steps in CAD.")
a.fig([OLD / "image36.png"], 9.0, "Drive end in half-section: bearing pair 70 mm apart in the cartridge, pulleys, plate "
      "and motor riser.")
a = After(anchors[86])
for t_ in ["**Fewer unique parts.** Both spiders come from one CNC program and both side plates from one panel. The four "
           "blades, spars, cranks and rods are identical. One pin drives all four rods, so a single actuator steers the "
           "thrust.",
           "**Tolerances where they matter.** The linkage sensitivity (2.7° of mean pitch per mm of rod) sets the rod "
           "jig at ±0.05 mm. Tight tolerances are kept only where they control pitch, balance or bearing life; "
           "elsewhere ±0.1–0.2 mm.",
           "**Lower risk by design.** Hardened Ø4 pins; an aluminium insert in the printed turntable; ball-bearing rod "
           "eyes; greased iglidur X pivot bushings; plain, equal crank pins with bonded retainers; a clamped eccentric "
           "pin; rods fixed and bonded at one length; six M3 vehicle points at the stiffest frame nodes.",
           "**Mass and cost.** Mass reductions paid for the stiffer shaft and bearings and for the audit fixes: 525.6 g "
           "in CAD, 535.7 g expected build. Prototype Rs 90,347 with 11 lines still to quote (no prices invented); "
           "Rs 52,646 per module in a batch of five; ≈ 45 h of team work for the first module. The +Rs 5,108 over "
           "v21.1 is mainly the real igus X bushings (8 × Rs 714.54)."]:
    a.par(t_)
a.par("**Design changes from the CAD review** (22 Nov audit, 26–27 Nov checks; cad/v21_3/CHANGES.md):", bold=True)
a.table([
    ["Finding", "Change in CAD v21.3", "Mass"],
    ["Gearmotor bolted to nothing; 10 mm shaft 7.6 mm short of the pinion", "Lower-plate tab with a window; gearbox face flush with the plate top; bonded PA-CF cradle with backlash slots; pinion hub (Pololu drawing 0J949)", "+2.8 g"],
    ["One-piece cartridge could not be fitted (lugs above and below the plate)", "Lower pad lug made a separate bonded and bolted 6061 ring; fit checked by AutoCAD intersection", "+0.9 g"],
    ["M4 clamp nut did not fit anywhere; plain dowel", "Clamped turned pin with a captive square nut; boss 4 mm; lower stack 1.5 mm lower", "+0.6 g"],
    ["Rotor axially located only by retaining compound", "Inner-ring stack trapped between the spider and the pulley by two thin rings; upper 61804 locating (lips), lower floating", "+2.5 g"],
    ["Spars could slide 5.5 mm (rod tilt 1.7°)", "8 bonded stop rings; end play 0.2 mm", "+0.8 g"],
    ["No mounting holes or vehicle interface; 20 overlapping joints", "6 × M3 vehicle points at the standoff ends; all plate holes; strut spigot joints", "−0.2 g"],
    ["Pre-set 12.4 too large; stop could not reach it", "Pre-set 11.0–11.6 trimmed on the rig; M3 × 12 stop reaches e 10.0", "+0.1 g"],
    ["No retainer on the crank-pin bearings; bushing not a real part; no crank hole", "Bonded pin collars; igus XFM-0810-08; Ø4 H7 hole", "−1.4 g"],
    ["Mass growth", "Five cuts outside the stiffness chain (cradle, tab, spigot bore, pulley hub, collar tabs)", "−4.7 g"],
], [5.2, 9.2, 1.6], size=8)
a.par("Net: CAD 524.2 → 525.6 g (+1.4 g) for a model that can be assembled, with every interface drawn. Earlier in "
      "v21.2/v21.3: bearing spacer +6.36 g, panel film adhesive +7.2 g, 2.0 mm rods +1.92 g, equal crank pins +3.55 g.",
      size=9.5)
a.fig([OLD / "image37.png", OLD / "image38.png"], 7.9, "Mass history to CAD v21.1 against the 2.625 T/W floor (left) and "
      "v21.1 prototype cost by category (right). v21.3: 525.6 g CAD, 535.7 g expected build, Rs 90,347.")

# =============================== 10. Build-ready package ===============================
pkg = [("Yes", "cad/v21_3/cyclorotor_v21_3.dwg / .stp / .SAT; parametric source cyclorotor_v21_3.lsp; 108 solids, 0 overlaps, 0 collisions; mass breakdown CSV; CHANGES.md"),
       ("Yes (9 sheets)", "cad/drawings/CycloDrone-M2_RevV21.3/ (01 general arrangement … 09 parts list, 64 rows); Figures 24–27"),
       ("Yes", "fluent/ (journals, UDF, meshes, results, report_figs); CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx; "
               "OpenFOAM cfd/og_prod, CFD_results_v18.md; design_margin_study.md")]
for i, (y, f) in enumerate(pkg):
    set_cell(ucells(T[24].rows[i + 1])[1], y, size=8.5)
    set_cell(ucells(T[24].rows[i + 1])[2], f, size=8.5)
for i, (y, f) in enumerate([
    ("Partly (re-run on the 26 Nov load set in progress)", "FEA_template_tables.md, FEA_report_v19_netload.md, tools/fea/, tools/fea/rerun_2026_11_26/, figures/fea_template/"),
    ("Yes", "kinematics_vectoring_report.md, tools/cyclo/vectoring.py, tools/cyclo/steering_sim.py, tools/tests/, fluent/udf/cyclo_motion.c"),
    ("Yes", "docs/research/BOM_v21_3.csv (prototype Rs 90,347; 11 lines to quote, listed); mass ledger"),
    ("Yes", "manufacturing_assembly_plan.md, DFMA_template_tables.md"),
    ("Yes", "risk_register.md; top risks in §10 below"),
    ("Yes", "§1 margins table; readiness table below"),
]):
    set_cell(ucells(T[25].rows[i])[1], y, size=8.5)
    set_cell(ucells(T[25].rows[i])[2], f, size=8.5)
for i, (v, ev) in enumerate([
    ("Predicted yes (CFD): 14.58 N at 2485 rpm (+46 %); 13.14 N at the low edge (+31 %); two codes within 0.7 %", "§5; design_point_v21_3.json; Figures 5, 8"),
    ("Predicted yes: 2.775 design (+11.0 %); 2.501 at the lower edge, on the 2.5 line (≈ 0.3 g spare); 535.7 g expected build", "§1; design_point_v21_3.json"),
    ("Partly: spar 2.28 (fatigue 2.52), rods 3.13, crank arm ≥ 4.2; vibration margin and crank pin-exit edge not yet established (tap test BT-5b, FE re-run)", "§7"),
    ("Within the makers' ratings except the motor at the high-power edge (42.8 A, 103 % of the peak rating; 30.3 A, 73 % central): gate BT-11. Actuator mean 1.24×, gearbox 1.56×, 90° in 0.87 s; belt 1.66 / 1.16; ESC 55 / 78 %", "§8"),
    ("Yes: motor in Indian stock; ESC, gearmotor and belt imported in 2–3 weeks; igus X bushings ready to ship; standard bearings local", "BOM_v21_3.csv"),
    ("Yes: ≈ 45 h of team work plus 5–7 days of outsourced CNC; prototype Rs 90,347 + 11 lines to quote", "manufacturing_assembly_plan.md"),
]):
    set_cell(ucells(T[25].rows[i + 7])[1], v, size=8.5)
    set_cell(ucells(T[25].rows[i + 7])[2], ev, size=8.5)
a = After(anchors[94])
a.par("CycloDrone-M2 makes a predicted 14.58 N at 2485 rpm, its lowest governed speed. Two independent CFD codes "
      "support the number, and it holds under a finer time step.")
a.bullets(["It steers its thrust through 360° with one small gearmotor, by a geometric rule verified numerically; "
           "a 90° step takes 0.87 s.",
           "Its T/W is 2.775 as the design value and 2.501 at the lower edge of the modelled band, with the mass taken "
           "from CAD v21.3 and an audited build estimate (535.7 g). The lower edge sits on the 2.5 line, so mass is "
           "controlled part by part.",
           "An independent audit and an AutoCAD build check turned up real build problems; each is fixed in CAD v21.3, "
           "which has no overlaps and no collisions.",
           "Some structural margins are not yet established (rotor vibration, crank pin-exit edge, eccentric limit "
           "speed). Each has a defined analysis or test with a pass criterion: the modal tap test BT-5b and the motor "
           "thermal test BT-11 gate any spin.",
           "The design is ready for a funded prototype build of the parts, with spin testing gated by those results."])
a.par("Top risks by residual score (risk_register.md; L × S = likelihood × severity):", bold=True)
a.table([
    ["ID", "Risk", "Before → residual", "Mitigation", "Status"],
    ["R2", "Motor continuous current (phase current 30.3 A central, 42.8 A high edge = 103 % of the peak rating)", "4×4 → 3×3", "BT-11 thermal bench; governor; ESC current limit; cooling shroud; datasheet from T-Motor", "Open (gate BT-11)"],
    ["R1", "Mass growth during the build (≈ 0.3 g headroom to T/W 2.5 at the low edge)", "4×5 → 3×4", "Weigh-in gate per part (BT-2); cradle allowance to release; 113.5 mm rod (LOM-1: +8 % thrust; CFD running)", "Open, monitored"],
    ["R-vib", "Rotor modes inside the 10 % band (2P, 3P, 4P)", "4×4 → 3×3", "Shaft-tube lay-up G ≥ 15 GPa; modal tap test BT-5b before any spin; spider tuning", "Open (gate BT-5b)"],
    ["R17", "CFD 2D → 3D uncertainty (end losses)", "3×4 → 2×3", "Band carried in every number; two-code 2D verified; BT-7 calibrates k_T, k_P", "Open until BT-7"],
    ["R4", "Absolute aerodynamic prediction", "4×4 → 2×2", "Fluent vs OpenFOAM within 0.7 % / 3.4 %; time step < 2 %; design studies", "Verified (numerics)"],
    ["R15", "Disbond: skin–core, spar–bushing, hub–spider", "3×4 → 2×3", "Refined boss sub-models; coupons in BT-3", "Bonds open"],
    ["R21", "Composite properties are handbook values", "3×4 → 2×3", "Coupons (BT-3) → FEA re-check", "Open"],
], [1.2, 5.0, 2.2, 6.0, 2.6])
a.par("Build and test plan (build_test_plan.md; each test gates the next):", bold=True)
a.table([
    ["Phase (weeks)", "Test", "Purpose", "Pass criterion / gate"],
    ["P0 (−2 → 0)", "BT-1", "Release drawings; order long-lead parts", "Orders placed; firmware limits issued"],
    ["P1 (0 → 4)", "BT-2", "Goods-in weighing of every part", "Module projected ≤ 535.7 g (hard 536.0 g for T/W 2.5 at the low edge)"],
    ["P2 (0 → 5)", "BT-4", "Thrust/torque rig and safety cell; governor", "Calibration ≤ 0.5 % FS; trips pass; governor holds ±10 rpm"],
    ["P3 (2 → 6)", "BT-3, BT-11", "Coupons (incl. crank pin, Loctite slip fit, film-adhesive peel); motor thermal bench at 30–43 A", "Bonds SF ≥ 1.5; motor case ≤ 80 °C, winding ≤ 100 °C"],
    ["P4–P5 (3 → 8)", "BT-5, BT-5b", "Make blades, spiders, plates; assemble; modal tap test of the rotor", "Pitch within ±1°; mass ≤ 535.7 g; balance G6.3; modes ≥ 10 % from 1P–4P"],
    ["P6 (8 → 10)", "BT-6", "Spin test in the guard (after BT-5b); static pull test; offset trim", "e_eff 14.0–14.4 mm at 2495 rpm; run-up with order tracking"],
    ["P7 (10 → 12)", "BT-7", "Thrust and shaft power vs speed", "≥ 10 N; k_T and k_P calibrated against the CFD"],
    ["P8 (12 → 13.5)", "BT-8", "Vectoring sweep 0–360°", "φ₀ measured; direction error within budget"],
    ["P9–P10 (13.5 → 17)", "BT-9, BT-10", "Endurance; repeat days", "Validation report; risks re-scored"],
], [2.6, 2.0, 6.0, 6.4])
a.par("Key drawings (all nine sheets are in the drawing set):", bold=True)
a.fig([DRW / "CycloDrone-M2_RevV21.3_01_general_arrangement.png"], 15.0, "Drawing 01 (Rev v21.3), general "
      "arrangement: envelope 331.8 × 312.5 × 454.5 mm, 525.6 g, vehicle interface 6 × M3, 2495 rpm governed.")
a.fig([DRW / "CycloDrone-M2_RevV21.3_06_turntable_insert.png"], 15.0, "Drawing 06 (Rev v21.3), turntable with the "
      "slotted aluminium insert, clamped eccentric pin, M3 × 12 stop and gearmotor cradle.")
a.fig([DRW / "CycloDrone-M2_RevV21.3_08_bearing_cartridge.png"], 15.0, "Drawing 08 (Rev v21.3), bearing cartridge: "
      "bearings 70 mm apart, separate lower lug ring, locating and floating bearings.")
a.fig([DRW / "CycloDrone-M2_RevV21.3_09_parts_list.png"], 15.0, "Drawing 09 (Rev v21.3), parts list (64 rows from the CAD).")

# =============================== 11. References and tools ===============================
REFS = [
    ("IIT Bombay PUSHPAK, CycloProp: Advanced UAV Propulsion Challenge (official page)", "https://www.aero.iitb.ac.in/pushpak", "Requirements: ≥ 10 N, T/W > 2.5, vectoring, CAE evidence"),
    ("Benedict, M., Fundamental Understanding of the Cycloidal-Rotor Concept for MAV Applications, PhD thesis, UMD, 2010", "https://drum.lib.umd.edu/handle/1903/11257", "Pitch 45°/25°, pivot 25 %, NACA 0015, blade count; LOM-1 calibration; test method"),
    ("Benedict, Jarugumilli, Chopra, Effect of Rotor Geometry and Blade Kinematics on Cycloidal Rotor Hover Performance, J. Aircraft, 2013", "doi:10.2514/1.C031461", "c/R optimum 0.5–0.8 → chord 70 mm"),
    ("Li, Hu, Zhang, Sun et al., Hovering efficiency optimization of the cycloidal propeller with end plates, arXiv:2512.24258, 2025", "doi:10.48550/arXiv.2512.24258", "Measured FM 0.54–0.72; FM level check"),
    ("Dekterev et al., Effects of end faces design on parameters of cycloidal rotor, J. Phys. Conf. Ser. 1105, 2018", "doi:10.1088/1742-6596/1105/1/012029", "2D→3D ratios → k_T 0.90–1.00, k_P 1.15–1.55"),
    ("Irwin, Toal, Krishna, A Low-Fidelity Method for Aerofoil Shape Optimisation for Curvilinear Blade Kinematics, 2026", "doi:10.48550/arXiv.2608.20951", "Single-streamtube inflow: basis of LOM-1"),
    ("Irwin, Toal, Krishna, The Role of Dynamic Stall in Aerofoil Shape Optimisation for Curvilinear Blade Kinematics, 2026", "doi:10.48550/arXiv.2603.08277", "URANS method; limits of 2D CFD"),
    ("Parsons, E., Investigation and Characterization of a Cycloidal Rotor for Application to a MAV, MS thesis, UMD, 2005", "http://hdl.handle.net/1903/3068", "Four-bar validation (±0.4°); test-rig lessons"),
    ("Benedict, Runco, Coleman, Cycloidal rotor micro-air vehicle, US Patent 11,591,084 B2, 2023", "https://patents.google.com/patent/US11591084", "Servo-rotated eccentric for vectoring"),
    ("Halder, Benedict, Role of Blade Flexibility on Cycloidal Rotor Hover Performance, J. Aircraft, 2018", "doi:10.2514/1.C034712", "Torsionally stiff blade → closed CFRP skin"),
    ("Menter, F. R., Two-equation eddy-viscosity turbulence models for engineering applications, AIAA J. 32(8), 1994", "doi:10.2514/3.12149", "k-ω SST turbulence model in both CFD codes"),
    ("Ansys Fluent 2026 R1 (Student); Fluent User's Guide: sliding meshes, user-defined zone motion", "https://www.ansys.com/academic/students", "Design studies, design point, code check"),
    ("OpenFOAM Foundation v14", "https://openfoam.org", "Production and screening CFD"),
    ("Geuzaine, C., Remacle, J.-F., Gmsh, Int. J. Numer. Meth. Eng. 79(11), 2009", "doi:10.1002/nme.2579", "CFD and FEA meshes"),
    ("Dhondt, G., CalculiX CrunchiX 2.23", "http://www.calculix.de", "FEA (static, modal, gyroscopic)"),
    ("T-Motor Velox V2812 KV925 data", "https://www.ligpower.com/product/v2812-fpv-motor.html", "Motor: 78.6 g, 6S, 41.4 A peak (listed as 10 s; one retailer lists 60 s)"),
    ("iFlight BLITZ E55 Single 55A ESC", "https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779", "55 A, telemetry for the rpm loop"),
    ("Pololu #5200 380:1 micro metal gearmotor with encoder; DRV8838 driver", "https://www.pololu.com/product/5198/specs", "Actuator torque basis (max-efficiency point)"),
    ("Gates, Light Power & Precision Drive Manual (PowerGrip GT3 2MGT)", "gates.com light-power-and-precision-manual.pdf", "Belt rating 0.500 N·m at 13 640 rpm, 12 mm"),
    ("SKF 61804-2RS1 (C 4.03 kN, C0 2.32 kN); ISO 281", "SKF catalogue 17000", "Bearing life L10, s0"),
    ("Team VAYU CRAFT, CycloDrone-M1 Stage 1 report, 27 Sep 2026", "Supplementary folder 01_report/", "Stage 1 baseline (§2)"),
]
ensure_rows(T[26], len(REFS) + 1)
for i, (ref, link, use) in enumerate(REFS):
    fill_row(T[26], i + 1, [str(i + 1), ref, link, use], start=0, size=8)
TOOLS = [
    ("AutoCAD Mechanical 2027 + AutoLISP", "Parametric 3D CAD, mass, clearance sweeps, drawings, STEP", "Whole model (108 solids, v21.3) generated by script", "Built and checked in AutoCAD 27 Nov; parameter and material audits clean; 0 static overlaps; 0 collisions over 8 × 36 positions; pitch equal to the Python solver"),
    ("Ansys Fluent 2026 R1 Student", "2D URANS: design studies, design point, code check", "8 runs (≈ 4 h each) with a compiled motion UDF", "Pitch error 0.0000° every step; independent recalculation from raw force files (0.0002 %); vs OpenFOAM 0.7 % / 3.4 %"),
    ("OpenFOAM v14", "2D URANS production and screening", "4 cases", "Cycle convergence 0.04 %; checkMesh OK; y⁺ 1.0–1.3"),
    ("Gmsh 4.15 / CalculiX 2.23", "Meshes; beam and solid FEA, modes", "Scripted decks", "Beam vs hand formula 0.3 %; force balance 2 %"),
    ("Python 3 (numpy, scipy, matplotlib, pytest)", "Rotor model, kinematics, sizing, actuator time simulation, post-processing, figures", "Core of the analysis chain", "Automated tests pass; kinematics equals the CAD solver to 2 × 10⁻¹⁵ rad"),
    ("Claude Code (Anthropic AI assistant)", "Scripts, solver runs and post-processing, literature and catalogue search, the 22 Nov design audit, drafting this report", "Extensive, under team direction", "Every number traced to a source file; independent recalculations; team review of all results and decisions"),
    ("ChatGPT (OpenAI)", "Review of an earlier draft of the report", "Limited: draft review", "Suggestions checked by the team against the source files before use"),
]
ensure_rows(T[27], len(TOOLS) + 1)
for i, row in enumerate(TOOLS):
    fill_row(T[27], i + 1, list(row), start=0, size=8)
for r, v in ((1, "TM-68617291604"), (2, ""), (3, "")):
    set_cell(ucells(T[28].rows[r])[1], v, size=10)

doc.save(OUT)
print("wrote", OUT, "figures", fig_no[0])
