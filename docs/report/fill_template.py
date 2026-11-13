"""Fill the official Stage 2 Word template with the CycloProp evidence (version 3: final-text pass).

    python docs/report/fill_template.py      -> docs/report/Stage2_CycloProp_Report.docx
    python docs/report/export_pdf_word.py    -> updates contents/page fields, saves, exports the PDF

All design numbers that change between CAD revisions (mass, rotating mass, T/W, solid count, electronics
mass) are read from the newest cad/cyclorotor_v*_mass_breakdown.csv; cost from the newest BOM_v*.csv.
Production CFD values are used automatically once docs/research/CFD_results_v18.md exists (see CFD below);
until then the report states the completed screening analysis. The report text contains no internal
placeholders: what is still to come is listed in docs/report/template_pending.md, never in the docx.
Helpers live in report_lib.py.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from report_lib import *          # noqa: F401,F403
import report_lib as L

DESIGN = "CycloDrone-M2"         # continues Stage 1 CycloDrone-M1; "CycloProp" is the challenge name

# ---- design point: ONE place. Overridden by docs/research/design_point.json (margin study / final CFD).
import json, re
DP = {"T_rated_N": 12.0, "rpm_rated": 2290, "P_shaft_W": 223, "P_elec_W": 300, "T_lit_band_N": [11.8, 12.3],
      "T_cons_band_N": [10.0, 12.4], "T_central_N": 12.1, "rpm_for_10N": [2050, 2300], "rpm_limit": 2400,
      "motor_phase_A": 22.1, "motor_peak_A": 41.4, "motor_throttle_pct": 62, "servo_torque_Nm": 0.195,
      "servo_avail_Nm": 2.0, "servo_margin_x": 8.0, "source": "CFD_results_v16.md §7; component_selection.md; kinematics_template_tables.md §6.5"}
_dpf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research", "design_point.json")
DP_FINAL = False
FINAL = {}
if os.path.exists(_dpf):
    _j = json.load(open(_dpf, encoding="utf-8"))
    if str(_j.get("status", "")).lower() == "final" or os.environ.get("CYCLO_DP_ANY"):   # provisional only for scratch previews
        DP.update({k: v for k, v in _j.items() if k in DP or k == "source"})
        DP["T_central_N"] = float(_j.get("T_rated_N", DP["T_central_N"]))
        DP_FINAL = True
        FINAL = _j
FINAL = FINAL if DP_FINAL else {}


def r1(x):
    return f"{x:.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


TOK = {"«T»": r1(float(DP["T_rated_N"])), "«RPM»": str(DP["rpm_rated"]), "«PS»": str(DP["P_shaft_W"]), "«PE»": str(DP["P_elec_W"]),
       "«TLIT»": f"{DP['T_lit_band_N'][0]:.1f}–{DP['T_lit_band_N'][1]:.1f}", "«TCONS»": f"{DP['T_cons_band_N'][0]:.1f}–{DP['T_cons_band_N'][1]:.1f}",
       "«TCEN»": f"{DP['T_central_N']:.1f}", "«RPM10»": f"{DP['rpm_for_10N'][0]}–{DP['rpm_for_10N'][1]}", "«RPMLIM»": str(DP["rpm_limit"])}
_F = FINAL
# per-part margins: design_margin_study.md §9.3 (revision 4, 2490 rpm, 20 x 17.5 span 70, 12 mm belt)
S93 = {"belt": [1.96, 1.57], "vib": 10.3, "L10": "10 050", "s0": "5.01", "shaft": "3.06", "shaft60": "3.72", "spar": "2.08", "skin": "3.75",
       "boss_lo": "3.32", "crank": "1.52", "epin": "3.46", "cpin": "4.91", "insert": "1.86", "rods": "2.96", "struts": "2.25"}
_shaft = re.sub(r"\s*CFRP\s*", "", str(_F.get("shaft", "20 x 17"))).replace(" x ", " × ")
_bw = re.search(r"(\d+) mm (?:Gates )?(?:2MGT )?belt", str(_F.get("drive_package", "")))
_tq = _F.get("rotor_torque_Nm", [1.29, 1.59])
_ipct = _F.get("motor_current_pct_of_10s_rating", [float(DP["motor_phase_A"]) / 41.4 * 100, _F.get("motor_phase_A_high_edge", 30.6) / 41.4 * 100])
_ihi = float(_F.get("motor_phase_A_high_edge", 30.6))
_pb = _F.get("P_shaft_band_W", [257, 409])
HW = {"«SHAFT»": _shaft, "«SPAN»": str(_F.get("bearing_span_mm", 50)), "«BELTW»": _bw.group(1) if _bw else "9",
      "«PRESET»": r1(float(_F.get("static_preset_mm", 12.5))), "«FOLD»": str(_F.get("fold_soft_rpm", 3027)),
      "«TQC»": f"{_tq[0]:.2f}", "«TQH»": f"{_tq[1]:.2f}", "«PB»": f"{_pb[0]}–{_pb[1]}",
      "«IPC»": f"{_ipct[0]:.0f}", "«IPH»": f"{_ipct[1]:.0f}", "«ESCC»": f"{float(DP['motor_phase_A']) / 55 * 100:.0f}", "«ESCH»": f"{_ihi / 55 * 100:.0f}",
      "«THR»": r1(float(DP["motor_throttle_pct"])), "«MRPM»": f"{round(float(DP['rpm_rated']) * float(_F.get('belt_ratio', 5.5)), -1):,.0f}".replace(",", " "),
      "«TTQ»": f"{float(DP['servo_torque_Nm']) * 68 / 15 * 0.85:.3f}", "«SRVX»": "2.1",
      "«BSF0»": f"{S93['belt'][0]}", "«BSF1»": f"{S93['belt'][1]}"}
_ub = next((re.search(r"p99: ([\d.]+)", x).group(1) for x in _F.get("open_items", []) if "Upper-spider" in x), "2.0")
HW["«UBOSS»"] = f"{float(_ub):.2f}".rstrip("0").rstrip(".")
TOK.update(HW)
L.CORR.append(("Converged; grid study pending.", "Converged; verification runs in progress (medium-mesh GCI and 1880 rpm), results 14 Nov."))
L.CORR.append(("The as-built v21.1 Campbell re-run is still to do", "The Campbell re-run on the as-built v21.1 CAD is scheduled"))
L.CORR.append(("grid study pending", "verification runs in progress, results 14 Nov"))
L.CORR.extend([
    ("XL330 position command", "gearmotor position command"), ("360°; ≈ 123 °/s", "360°; ≈ 102 °/s loaded"), ("360°; ≈ 126 °/s", "360°; ≈ 102 °/s loaded"),
    ("Pololu #5198 position command", "Pololu #5200 position command"),
    ("Holybro Tekko32 F4 45A ESC (AM32)", "iFlight BLITZ E55 Single 55A ESC (BLHeli_32)"),
    ("https://holybro.com/products/tekko32-f4-45a-esc", "https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779"),
    ("45 A (2 × the rated current), 2–6S, eRPM and current telemetry (belt-slip check)", "55 A, 6S, telemetry for the rotor-speed loop and governor (belt-slip check)"),
    ("ROBOTIS Dynamixel XL330-M288-T e-Manual", "Pololu #5200 380:1 micro metal gearmotor HPCB 6 V with 12 CPR encoder; DRV8838 driver (#2990)"),
    ("https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/", "https://www.pololu.com/product/5198/specs ; https://www.pololu.com/product/2990/specs"),
    ("Vectoring actuator: 0.52–0.60 N·m stall, multi-turn mode, 12-bit encoder; 10.3× margin (5.1× with SF 2) at 4.53 : 1", "Vectoring actuator: max-efficiency torque 0.94 kg·cm (scaled from the 298:1), instantaneous limit 2.5 kg·cm; 2.1× margin on the max-efficiency basis at 4.53 : 1"),
    ("on a servo-driven turntable", "on a gearmotor-driven turntable"), ("the turntable and the servo", "the turntable and the gearmotor"),
    ("lower plate with turntable and servo", "lower plate with turntable and gearmotor"), ("turntable turned 360° by a servo", "turntable turned 360° by a gearmotor"),
])
L.CORR.extend(TOK.items())
_lf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidence_link.txt")
EVIDENCE_URL = open(_lf, encoding="utf-8").read().strip() if os.path.exists(_lf) else ""   # empty -> nothing is inserted
MISSING = []   # -> template_pending.md only


def have(path, what):
    if path and os.path.exists(path):
        return path
    MISSING.append(what)
    return None


def pctt(a, b):
    """Margin in per cent, one decimal, truncated toward zero (never rounded in the design's favour)."""
    import math
    v = math.trunc((a / b - 1) * 1000) / 10
    return f"{v:+.1f} %"


def asm_grid(paths, out):
    """Seven CAD assembly steps on one 4 x 2 grid, numbered."""
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(p).convert("RGB") for p in paths]
    w = 700
    ims = [im.resize((w, int(im.height * w / im.width))) for im in ims]
    h = max(im.height for im in ims)
    cols, rows = 4, (len(ims) + 3) // 4
    sheet = Image.new("RGB", (cols * w, rows * (h + 60)), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except Exception:
        font = ImageFont.load_default()
    for i, im in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * (h + 60)
        sheet.paste(im, (x, y + 60 + (h - im.height) // 2))
        dr.text((x + 20, y + 8), f"Step {i + 1}", fill="black", font=font)
    sheet.save(out)
    return out


def main():
    d = docx.Document(TPL)
    T = d.tables
    assert len(T) == 31, len(T)
    body = d._body
    fix_headers(d)
    C, B = L.C, L.B
    M = L.M
    mass_src = C["csv"]
    if DP_FINAL and FINAL.get("mass_g") and float(L.V) < 21.1 - 1e-9 and abs(float(FINAL["mass_g"]) - M) > 0.5:
        M = float(FINAL["mass_g"])        # v21.1 projection (design_margin_study.md §9.4) until its CSV lands
        mass_src = "CAD v21 477.4 g + the listed v21.1 changes (design_point.json mass_basis)"
        MISSING.append(f"CAD v21.1 mass CSV (report uses the projected {M:.1f} g meanwhile)")
    TW = float(DP["T_rated_N"]) / (M / 1000 * G0)
    T_LOW = float(DP["T_lit_band_N"][0])
    TW_LOW = T_LOW / (M / 1000 * G0)
    if FINAL.get("TW_rated") and abs(float(FINAL.get("mass_g", 0)) - M) < 0.5:   # same mass: use the study's unrounded values
        TW, TW_LOW = float(FINAL["TW_rated"]), float(FINAL["TW_lit_low"])
    L.TW = TW
    PB = FINAL.get("P_shaft_band_W", [202, 364])
    VIB = float(FINAL.get("vibration_margin_pct", S93["vib"]))
    FOLD = FINAL.get("fold_soft_rpm", 3027)
    PRESET = FINAL.get("static_preset_mm", 12.5)
    I_HI = FINAL.get("motor_phase_A_high_edge", 30.6)
    BELT = FINAL.get("belt_SF", S93["belt"])
    GB = int(float(FINAL.get("governor_band_rpm", 25)))
    RPM_LO, RPM_HI = int(DP["rpm_rated"]) - GB, int(DP["rpm_rated"]) + GB
    THR = float(DP["motor_throttle_pct"])
    ESC_C, ESC_H = float(FINAL.get("motor_phase_A_exact", [25.6, 31.4])[0]) / 55 * 100, float(FINAL.get("motor_phase_A_exact", [25.6, 31.4])[1]) / 55 * 100
    FLOOR_G = T_LOW / (2.625 * G0) * 1000                      # module mass at which the low-edge T/W reaches the 2.625 floor
    TTQ_N = float(DP["servo_torque_Nm"]) * 68 / 15 * 0.85      # turntable peak torque
    SRV_KGCM = float(DP["servo_torque_Nm"]) / 0.0980665         # demand at the gearmotor, kg·cm
    SRV_X = float(DP.get("servo_margin_x", 2.1)); SRV_STALL = float(FINAL.get("servo_margin_stall_x", 11.5))
    PIN_F = 31.6 * (float(DP["rpm_rated"]) / 2290) ** 2
    I_C = float(FINAL.get("motor_phase_A_exact", [DP["motor_phase_A"], I_HI])[0]); I_H = float(FINAL.get("motor_phase_A_exact", [0, I_HI])[1])
    I_LIM_C, I_LIM_H = 0.6 * float(DP["motor_peak_A"]), 0.8 * float(DP["motor_peak_A"])
    I_MC = f"{(I_LIM_C - I_C) / I_LIM_C * 100:+.1f} %".replace("-", "−")      # signed margin, (limit − value) / limit
    I_MH = f"{(I_LIM_H - I_H) / I_LIM_H * 100:+.1f} %"
    I_PC = f"{I_C / float(DP['motor_peak_A']) * 100:.0f}"
    TW_MISS = f"{(1 - TW_LOW / 2.75) * 100:.1f}"
    OPEN = [  # item | status now | how it closes (test or analysis)
        ["Motor continuous (thermal) capability", f"Selected; thermal capability pending test BT-11. {I_C:.1f} A at the design point = {I_PC} % of the only published (10 s) rating; {I_MC.lstrip('−')} over the 60 % proxy rule. Risk open", "BT-11 motor thermal bench in still air (gate before the first spin). Fallback ladder (a plan, not a closure): rung 1, a rotor-wake cooling shroud (+2–3 g) and re-test; rung 2, the T-Motor V3115 900KV (+32.6 g, 534 g, T/W 2.52 low edge / 2.80 rated: above 2.5 but under the 2.625 floor); or a speed cap, which keeps the low-edge T/W above 2.5 only down to ≈ 24.1 A continuous (≈ 2400 rpm) (FEA_template_tables.md, motor fallback)"],
        ["Absolute thrust and power (2D → 3D factor)", f"Predicted by CFD with a band ({DP['T_lit_band_N'][0]:.2f}–{DP['T_lit_band_N'][1]:.2f} N); not yet validated against measurement", "BT-7 thrust stand: thrust and power against speed; calibrates the 3D factor"],
        ["Numerical uncertainty of the CFD", "Verification runs in progress (medium-mesh GCI, 1880 rpm production-mesh point); ±5 % thrust / ±8.1 % power allowance carried meanwhile", "Results 14 Nov; the GCI replaces the allowance (verification only; validation stays with BT-7)"],
        ["Vibration margin", f"{VIB} % verified by FEA on CAD v21.1 rev 6 (as-built rotating mass) over {RPM_LO}–{RPM_HI} rpm, for bearing supports of 7.5–30 N/µm; the soft-support end sets it", "BT tap test measures the support stiffness; BT-6 run-up with order tracking"],
        ["Crank pin-exit edge", "Final FEA: 1.63 at the singular bonded pin-exit corner (target 1.5); 2.47 at 0.25 mm; arm ≥ 4.2. The chamfer gives no model gain", "Crank-pin coupon test (10⁶ cycles at ±35 N) in BT-3"],
        ["Thrust direction offset φ₀ and steering accuracy", "Ideal linkage verified numerically; physical budget ±1.14° RSS (±2.11° worst) with φ₀ calibrated; uncalibrated φ₀ model band −5° … +22°", "BT-8 vectoring sweep 0–360°; φ₀ stored in the controller"],
        ["T/W team target at the lower edge of the band", f"{TW_LOW:.3f} vs the 2.75 team target ({TW_MISS} % short); official 2.5 predicted met ({pctt(TW_LOW, 2.5)})", "BT-7 narrows the band; no design change planned"],
        ["Firmware limits", f"Governor {DP['rpm_rated']} ± 25 rpm and ESC current limit specified, not yet set", "Set and verified on the bench before BT-6 (BT-5b build log)"],
        ["Composite and bond properties", "Typical values used in FEA [HYP]", "BT-3 coupons: lap shear, insert pull-out, sandwich bend, spider-boss coupon"],
        ["Working offset pre-set", f"{PRESET} mm static pre-set predicted for 14 mm at {DP['rpm_rated']} rpm", "BT-6 spin rig: pitch measured, slot trimmed"],
        ["Motor and gearmotor mass", "CAD books 76.0 g for the motor (maker lists 78.6 g with leads); #5200 mass not published (≈ 11 g assumed)", "BT-2 goods-in weighing; mass and T/W updated"],
    ]
    STIFF = {"Strut_90", "MotorPad", "BossDoubler"} <= C["PARTS"]
    mass_line = (f"{M:.1f} g (geometric {C['GEO']:.1f} g + purchased {C['PUR']:.1f} g; rotating {C['ROT']:.1f} g; {C['SOLIDS']} solids)"
                 if mass_src == C["csv"] else f"{M:.1f} g ({mass_src})")
    stiff_txt = "including the frame struts, motor pad and spider boss doublers" if STIFF else ""
    if not STIFF:
        MISSING.append("CAD mass with the frame struts, motor pad and boss doublers (expected ≈ +20 g)")
    MISSING.append("Medium-mesh GCI (CFD_results_v18.md §4): when it lands, replace the ±5 % / ±8.1 % numerical allowance in §5 and re-run design_point.json")
    if not C["report"]:
        MISSING.append(f"cad_v{L.V.tag}_report.md (solid count is taken from the CSV meanwhile)")

    # ---- cover
    fill_rows(T[0], {"Team ID": [TID], "Team Name": [TEAM], "Date of Submission": ["[[FILL: date of submission (team leader)]]"],
                     "Design Name / Version": [f"{DESIGN}, CAD revision v{L.V}"]})
    MISSING.append("Date of submission (yellow field on the cover and in the declaration) and the team leader's signature")

    # ---- 1 executive summary
    p = para_starting(d, "Briefly summarize the final Stage 2")
    _exec_last = insert_after(p, [
        f"**The design.** CycloDrone-M2 is a four-blade cyclorotor module: a drum of blades that spins about a horizontal axis while each blade pitches up and down once per turn. "
        f"A four-bar linkage on one offset pin sets the pitch (+45.7° / −27.1°). Turning that pin on a gearmotor-driven turntable points the thrust in any direction in the rotor plane (360°). "
        f"A 6S outrunner drives the rotor through a 5.5 : 1 belt. At the rated {DP['rpm_rated']} rpm the module makes «T» N (production CFD, central value) and weighs {M:.1f} g. "
        f"**Thrust-to-weight: {TW:.3f} as the design value (central CFD), and {TW_LOW:.3f} at the lower edge of the modelled uncertainty band**; the official requirement is > 2.5.",
        "**What changed from Stage 1.** Stage 2 re-ran the Stage 1 design through our higher-fidelity tools. They include the air drawn through the rotor, which the first-cut estimate left out, and they size the blade spar for its true bending load. "
        "These results set the new geometry, pitch schedule, speed and structure described in Section 2 (Figure ⟦fig:e2⟧).",
        "**Evidence behind each prediction.** Kinematics: linkage geometry verified numerically (closed-form four-bar equal to the CAD pitch range; rotational symmetry to 10⁻¹² in the ideal rigid model; 44 automated tests); the physical direction budget is ±1.14° RSS with φ₀ calibrated, measured on the thrust stand (BT-8). Structure: every load-carrying part predicted to meet its factor-of-safety target at «RPM» rpm (FEA on the final CAD v21.1 geometry at 2490 rpm (10 rpm above rated, conservative) for the blade spar, crank, crank pin and modes; the other parts from FEA at 2290–2400 rpm scaled with speed squared); the vibration margin (" + f"{VIB}" + " %) is verified on the final geometry, and the BT tap test measures the bearing-support stiffness it depends on. "
        "Thrust and power: wall-resolved CFD, compared with an independent calibrated model (which predicts 9–21 % less thrust and 38–78 % more power, §5) and with measured cyclorotors; the thrust stand (BT-7) calibrates the absolute values.",
    ], size=9.5)
    if EVIDENCE_URL:
        evidence_link_par(insert_after(_exec_last, [""]), EVIDENCE_URL)
    ex = {
        "Rotor diameter": ["220 (blade pivot circle); blade sweep Ø ≈ 304", None, "§3; drawing 01 [CAD]"],
        "Rotor width": [f"250 (blade span); module {envelope(L.V)}", None, "§3; drawing 01 [CAD]"],
        "Number of blades": ["4", None, "§2 evolution table [FT][2]"],
        "Blade chord": ["70", None, "§2; chord/radius 0.64 [FT]"],
        "Blade profile / airfoil": ["NACA 0015 (10.5 mm thick), pivot at 25 % chord", None, "§2, §9 [FT][2]"],
        "Operating RPM range": ["0–«RPMLIM» (speed limit); rated «RPM»; 10 N from «RPM10»", None, "§5 (Figure ⟦fig:thrust⟧) [CFD][CALC]"],
        "Pitch amplitude / range": ["+45.7 / −27.1 (first harmonic 35.5)", None, "§6 (Figure ⟦fig:pitch⟧) [CAD][CALC]"],
        "Maximum vectoring angle": ["360 (continuous)", None, "§6 (Figure ⟦fig:vector⟧) [CALC]"],
        "Predicted thrust": [f"«T» at «RPM» rpm (CFD band «TLIT»); {pctt(float(DP['T_rated_N']), 10)} over 10 N ({pctt(T_LOW, 10)} at the low edge)", None, "§5.3 outputs table; CFD_results_v18.md [CFD][CALC]"],
        "Predicted shaft power": [f"«PS» (band {PB[0]}–{PB[1]})", None, "§5; CFD_results_v18.md [CFD][CALC]"],
        "Estimated electrical power": ["≈ «PE»", None, "§8: «PS» W ÷ 0.95 belt ÷ 0.80 motor + ESC [CALC]"],
        "Estimated module mass": [f"{M / 1000:.4f}", None, f"{mass_line} [CAD]"],
        "Estimated thrust-to-weight ratio": [f"{TW:.3f} design value; {TW_LOW:.3f} at the lower edge of the uncertainty band", None, f"«T» N and {T_LOW:.2f} N ÷ ({M / 1000:.4f} kg × 9.80665) [CALC]; {pctt(TW, 2.5)} and {pctt(TW_LOW, 2.5)} over the official 2.5"],
        "Primary manufacturing method": ["Carbon-fibre (CFRP) composites: moulded blades, vacuum-bagged sandwich plates, bought tubes; CNC aluminium; 3D-printed PA-CF", None, "§9; DFMA_template_tables.md"],
    }
    fill_split(T[3], T[4], ex)
    p = para_starting(d, "Top three reasons")
    for r_ in p.runs[1:]:
        r_.text = ""
    p.runs[0].text = "Top three reasons why the design is considered build-ready:"
    Tr = float(DP["T_rated_N"]); mlim = T_LOW / (2.5 * G0) * 1000
    pct = pctt
    pk_ = float(DP['motor_peak_A'])
    mrows = [
        ["Thrust (official ≥ 10 N): design / low edge", "≥ 10 N", f"{r1(Tr)} / {T_LOW:.2f} N at {DP['rpm_rated']} rpm", f"{pct(Tr, 10)} / {pct(T_LOW, 10)}"],
        ["Thrust-to-weight (official > 2.5): design / lower edge", "> 2.5", f"{TW:.3f} / {TW_LOW:.3f}", f"{pct(TW, 2.5)} / {pct(TW_LOW, 2.5)}"],
        ["Module mass for the 2.625 floor (official 2.5 + 5 %) at the low-edge thrust", f"≤ {FLOOR_G:.1f} g", f"{M:.1f} g", f"{FLOOR_G - M:.1f} g"],
        ["Module mass for T/W 2.5 at the low-edge thrust", f"≤ {mlim:.1f} g", f"{M:.1f} g", f"{mlim - M:.1f} g"],
        ["Motor current, high-power edge", f"≤ 0.8 × {pk_} = {0.8 * pk_:.1f} A", f"{I_H:.1f} A", I_MH],
        ["Motor current, design point (proxy rule)", f"≤ 0.6 × {pk_} = {0.6 * pk_:.1f} A", f"{I_C:.1f} A ({I_PC} % of the 10 s rating)", f"{I_MC}; no continuous rating is published, bench test BT-11 sets it"],
        ["Motor throttle (end of 6S pack)", "≤ 85 % (control headroom)", f"{DP['motor_throttle_pct']} %", pctt(85, THR)],
        ["ESC current (iFlight BLITZ E55, 55 A)", "≤ 50 % / 70 % of rating", "«ESCC» % / «ESCH» %", f"{pctt(50, ESC_C)} / {pctt(70, ESC_H)}"],
        ["Belt safety factor: design / high-power edge", "≥ 1.5 / 1.4 (design targets)", f"{BELT[0]} / {BELT[1]}", f"{pctt(BELT[0], 1.5)} / {pctt(BELT[1], 1.4)}"],
        ["Steering actuator torque (Pololu #5200 380:1, max-efficiency basis)", "≥ 2× peak demand", f"0.944 vs {SRV_KGCM:.3f} kg·cm", f"{SRV_X}× (target 2×)"],
        ["Main bearings 61804, L10 at peak load / s0", "≥ 500 h / ≥ 1.5", "10 050 h / 5.01", "20× / 3.3×"],
        ["Shaft «SHAFT» at peak load (FOS)", "≥ 2.0", "3.06", "+53 %"],
        ["Blade spar with root plug, static (final FEA, vs 150 MPa screen) / fatigue (Goodman)", "≥ 2.0 / ≥ 1.5", "2.28 (mid-span; root 44.7 MPa) / 5.05", "+14 % / +236 %"],
        ["Blade skin (FOS, scaled)", "≥ 2.0", "3.75", "+88 %"],
        ["Spider bosses: lower / upper, worst case (FOS)", "≥ 2.0", "3.32 / 2.61 (4.4 bonded as designed, worst mesh level; 4.9 converged)", "+66 % / +30 %"],
        ["Crank 7075 10 × 4.5, Goodman (final FEA): arm / 0.25 mm from the pin / pin-exit edge", "≥ 1.5", "≥ 4.2 / 2.47 / 1.63", "+180 % / +64 % / +8.6 % (edge value from a singular bonded corner)"],
        ["Eccentric pin Ø4 / crank pin Ø4 (final FEA, Goodman) / insert", "≥ 1.5", "3.46 / 2.95 / 1.86", "+130 % / +96 % / +24 %"],
        ["Rods / frame struts (buckling)", "≥ 2.0", "2.96 / 2.25", "+48 % / +12.5 %"],
        ["Vibration separation (1P/2P/4P, frame)", "≥ 10 %", f"{VIB} % over {RPM_LO}–{RPM_HI} rpm (final CAD v21.1, 7.5–30 N/µm supports)", pctt(VIB, 10)],
        ["Offset-growth limit speed (+25 % compliance)", f"≥ 1.1 × {DP['rpm_rated']} = {1.1 * float(DP['rpm_rated']):.0f} rpm", f"{FOLD} rpm", pctt(FOLD, 1.1 * float(DP['rpm_rated']))],
    ]
    insert_before(p, ["**Requirement and design margins** (every value from the analyses in Sections 5–8 and design_margin_study.md §9.3; FOS = factor of safety; values rounded against the design):"], size=9.5)
    new_table_before(d, p, ["Requirement / check", "Limit", "Design value", "Margin"], mrows, [1.9, 1.8, 1.8, 1.0], size=8)
    insert_after(p, [
        f"(1) Verified in CAD: every part is defined in a parametric CAD model ({C['SOLIDS']} solids, no collisions in any rotor or turntable position) with nine dimensioned drawings and an itemised bill of materials of parts orderable from India, three of them imported in 2–3 weeks (prototype Rs {L.COST}). "
        "(2) Predicted by CFD: the thrust comes from a wall-resolved CFD run (y+ ≈ 1, cycle-converged within 0.04 %), cross-checked by a second near-wall treatment (within 5 %) and an independent calibrated model; 10 N is reached at «RPM10» rpm, well below the rated speed. "
        "(3) Predicted by FEA: finite-element analysis of every load-carrying part drove the structural design; every part meets its target at «RPM» rpm (FEA on the final CAD v21.1 geometry at 2490 rpm (10 rpm above rated, conservative) for the blade spar, crank, crank pin and modes; the other parts from FEA at 2290–2400 rpm scaled with speed squared; table above).",
        "**Top three remaining uncertainties or risks:**",
        f"(1) The 3D correction of the 2D CFD: the report carries the full band (low edge {T_LOW:.2f} N, still {pctt(T_LOW, 10)} over 10 N); the verification runs (finer-mesh grid convergence and 1880 rpm) are in progress with results on 14 Nov, and the thrust stand (BT-7) calibrates the factor directly. "
        f"(2) Rotor and frame stiffness under the steady linkage force: the «SHAFT» shaft, the frame struts and an eccentric pre-set of {PRESET} mm hold the working eccentricity at 14 mm; the limit speed is {FOLD} rpm even with 25 % more compliance ({pctt(FOLD, 1.1 * float(DP['rpm_rated']))} over the 1.1 × rated rule). The speed governor caps the rotor at {DP['rpm_rated']} rpm and the spin rig trims the pre-set. "
        f"(3) Motor temperature without propeller airflow: selected; thermal capability pending test BT-11 (the risk stays open; a fallback plan is in §8). At the design point it draws {I_C:.1f} A, {I_PC} % of its only published (10 s) rating and {I_MC.lstrip('−')} above our 60 % proxy rule; the high-power edge meets the 80 % rule ({I_MH}).",
    ], size=9.5)

    p1end = para_starting(d, "Do not repeat the complete Stage 1 report")
    hd = [q for q in d.paragraphs if q._p is p1end._p][0]
    sec2 = hd._p.getprevious()
    while sec2 is not None and not "".join(x.text or "" for x in sec2.iter(qn("w:t"))).strip().startswith("Stage 1 Baseline"):
        sec2 = sec2.getprevious()
    if sec2 is not None:
        sec2p = docx.text.paragraph.Paragraph(sec2, hd._parent)
        insert_before(sec2p, ["**Open items and how each is closed** (the same list is in §10 and in the risk register):"], size=9.5)
        new_table_before(d, sec2p, ["Open item", "Status now", "How it closes"], OPEN, [1.6, 2.5, 2.4], size=8)
        insert_before(sec2p, [""], size=4)

    # ---- 2 Stage 1 baseline and evolution
    p = para_starting(d, "Do not repeat the complete Stage 1 report")
    last = insert_after(p, [
        "Stage 1 (CycloDrone-M1) set the concept that Stage 2 keeps: one offset point drives the cyclic pitch of all blades, and one slow actuator turns that point to steer the thrust through 360° at constant speed. "
        "Stage 2's higher-fidelity tools refined the Stage 1 first-cut estimates, and the changes below followed from those results (stage1_vs_stage2.md; script tools/cyclo/stage1_eval.py).",
        "• **Thrust.** Our calibrated rotor model (within ±5 % of two measured rotors) adds the air drawn through the rotor. At 4000 rpm this inflow is about 15°, so the ±20° pitch gives about ±5.6° of effective blade angle. "
        "For the Stage 1 geometry the refined thrust is 5.6–5.8 N, and 10 N needs about 5300 rpm. In the like-for-like rotor model, the larger pitch (+45.7° / −27.1°) and larger rotor need 1960–2050 rpm for 10 N against 3240–3380 rpm for the Stage 1 rotor, at 12 % less power (177–262 W vs 201–298 W); the production CFD puts 10 N at «RPM10» rpm.",
        "• **Structure.** At 4000 rpm each blade pulls outward with about 105 N, which bends the blade spar. A 6 mm-thick NACA 0012 has no room for a spar of that strength, so Stage 2 uses a 10.5 mm-thick NACA 0015 with an 8 × 6.4 mm carbon tube.",
        f"• **Mass.** Stage 1 estimated 239 g from typical part masses. Stage 2 takes every mass from CAD solids and catalogue parts: {M:.1f} g, T/W {TW:.3f} (Figure ⟦fig:e2⟧, Figure ⟦fig:e3⟧).",
    ], size=9.5)
    e2 = have(fp(EV, "e2_claim_vs_reeval_vs_stage2.png"), "figure e2")
    if e2:
        last = pics_after(last, [(e2, 6.5)], "Thrust, power, mass and T/W: Stage 1 estimate, Stage 1 geometry re-run with the Stage 2 tools, and the Stage 2 design (figures/evolution/e2)", "e2")
    ev = {
        "Rotor diameter": ["150 mm", "220 mm", "Yes", "In the like-for-like rotor model the larger rotor reaches 10 N at 1960–2050 rpm instead of 3240–3380 rpm: blade acceleration ≈ 880 g → ≈ 470 g, power −12 %; room for a strong spar and crank [CALC]"],
        "Rotor width": ["280 mm", "250 mm", "Yes", "Shorter span balances blade and frame mass against the wider chord; flow area still grows 0.042 → 0.055 m² [CALC]"],
        "Number of blades": ["3", "4", "Yes", "A balanced choice: 11 % lower speed for 10 N, symmetric linkage forces, the blade count of the best test data [FT][2]"],
        "Blade chord/profile": ["50 mm, NACA 0012", "70 mm, NACA 0015, pivot at 25 % chord", "Yes", "The 10.5 mm section houses an 8 × 6.4 CFRP spar; best power loading of the tested profiles [FT][2]"],
        "Operating RPM range": ["4000 rpm", "rated «RPM» (governor cap)", "Yes", "Speed that gives the thrust and T/W margins inside the ≥ 10 % vibration window; blade acceleration 1342 g → ≈ " + f"{645 * (float(DP['rpm_rated']) / 2290) ** 2:.0f}" + " g; pitch frequency 66.7 → " + f"{float(DP['rpm_rated']) / 60:.1f}" + " Hz [CFD][FEA][CALC]"],
        "Pitch law / amplitude": ["±20° sinusoid, mean 0", "four-bar: +45.7° / −27.1° (first harmonic 35.5°)", "Yes", "Refined model: inflow uses ≈ 15° of a ±20° schedule. The 45°/25° class is the measured optimum and doubles thrust on the Stage 1 rotor (5.8 → 12.2 N) [FT][2][CALC]"],
        "Pitch mechanism": ["eccentric ring with push-rods; offset moved by a linear actuator", "same principle as an exact four-bar on one eccentric pin; turntable turned 360° by a servo", "Refined", "Pin joints on ball bearings carry load both ways at " + f"{float(DP['rpm_rated']) / 60:.1f}" + " Hz; a rotary turntable gives continuous 360° steering [CALC]"],
        "Motor / actuator choice": ["≈ 270 KV direct-drive motor, 55 g; micro linear actuator, 15 g", "T-Motor V2812 KV925 + 5.5 : 1 belt + iFlight E55 ESC; Pololu #5200 380:1 gearmotor with encoder + 4.53 : 1 gear", "Yes", "Named parts sized on the CFD duty («TQC» N·m at «RPM» rpm, «TQH» N·m at the high-power edge); actuator margin 2.1× on Pololu's max-efficiency torque [M][CALC]"],
        "Predicted thrust": ["11.4 N at 4000 rpm", "«T» N at ≈ «RPM» rpm (band «TLIT» N)", "Yes (method)", "Calibrated rotor model and 2D CFD replace the fixed lift coefficient (Figure ⟦fig:e2⟧) [CFD][CALC]"],
        "Predicted power": ["158.8 W shaft / 196.6 W electrical", "«PS» W shaft / ≈ «PE» W electrical", "Yes", "CFD with 3D factor and 10 % mechanical losses [CFD][CALC]"],
        "Estimated module mass": ["0.239 kg", f"{M / 1000:.4f} kg (CAD solids + catalogue parts)", "Yes", "Mass now from CAD volumes and real parts: blades, frame and motor carry the measured loads [CAD][M]"],
        "Estimated T/W ratio": ["4.87", f"{TW:.3f} at «T» N", "Yes", "Verified CAD mass and the production-CFD thrust [CALC]"],
        "Material / manufacturing approach": ["CF spar + foam blades; Al end discs; Al Ø4 shaft", "CFRP torsion-box blades; CFRP sandwich spiders and plates; CFRP «SHAFT» shaft; CNC Al; PA-CF prints", "Yes", "Stiffness per gram for the load cases found by FEA: spar bending, frame sway, resonance [FEA]"],
    }
    fill_split(T[5], T[6], ev)
    e3 = have(fp(EV, "e3_design_evolution_timeline.png"), "figure e3")
    if e3:
        pics_after_element(T[6]._tbl, body, [(e3, 6.5)], "Design evolution from Stage 1 to the final CAD: mass, T/W and the analysis behind each step (figures/evolution/e3)", "e3")
    fill_grid(T[7], [
        ["1. Air density ρ = 1.225 kg/m³ (ISA sea level)", "Retained", "Standard design condition; the test plan corrects to measured density", "build_test_plan.md §2"],
        ["2. Lift coefficient 0.9 and thrust factor 0.5 (to be refined in Stage 2)", "Refined", "The refined model adds the rotor inflow (≈ 15° at 4000 rpm), giving 5.6–5.8 N for the Stage 1 geometry. Stage 2 uses the calibrated model (±5 %) and CFD", "stage1_vs_stage2.md §2; Figure ⟦fig:e2⟧"],
        ["3. Profile drag coefficient 0.03", "Refined", "Cyclic pitching raises profile drag; the model uses 0.05–0.12. Stage 2 figure of merit 0.50 (rotor, 3D, production CFD)", "stage1_vs_stage2.md §2.2; aerodynamic_findings.md §1"],
        ["4. Motor 85 %, ESC 95 %, 10 % mechanical loss", "Retained (values updated)", "Same power chain with the chosen parts: motor + ESC ≈ 80 %, belt 95 %, 10 % losses → «PS» W shaft, ≈ «PE» W electrical at «RPM» rpm", "component_selection.md §2"],
        ["5. Component masses are first estimates, to be confirmed", "Completed as planned", f"Replaced by CAD solids, catalogue masses and an itemised ledger: 239 g → {M:.1f} g; T/W 4.87 → {TW:.3f}", f"{C['csv']}; mass ledger"],
    ])
    fill_grid(T[8], [
        ["1. Check the lift coefficient and thrust factor with BEMT, CFD or a test", "Calibrated rotor model with inflow; 2D CFD of three linkage settings; Stage 1 geometry re-run", "Stage 1 geometry: 5.6–5.8 N at 4000 rpm. Stage 2: wall-resolved CFD 13.0 N (2D) at 2284 rpm → «T» N (3D) at «RPM» rpm", "Absolute value confirmed on the thrust stand (BT-7)"],
        ["2. Detail the cam/ring geometry and confirm the pitch waveform", "Exact four-bar solution; CAD clearance sweep; pin joints on ball bearings", "+45.7° / −27.1°, first harmonic 35.5°; no collisions; transmission angle 74.8–144°", "Rod length set to ±0.05 mm with adjustable ends"],
        ["3. FEA of blade, hub and end discs", "CalculiX models of every load-carrying part; final-geometry runs at «RPM» rpm for the spar, crank, crank pin and modes", "Factors of safety at or above target at «RPM» rpm: shaft 3.06, blade spar 2.28 with the root plug (static) / 5.05 (fatigue), crank arm ≥ 4.2 (Goodman); FEA drove the shaft, frame, spider and bearing design", "Coupon tests confirm the composite properties"],
        ["4. Confirm motor, ESC and actuator from datasheets", "Six motors, several ESCs and servos compared on maker data at the rated torque", "V2812 KV925 on 6S with a 5.5 : 1 belt; iFlight E55 55 A ESC; Pololu #5200 380:1 gearmotor with 2.1× margin on its max-efficiency torque", "Motor temperature in still air checked on the bench (BT-11)"],
        ["5. Vibration and balance needs", "Campbell diagram (rotor modes vs speed) and frame modes; balance grade set", f"Worst separation from 1P/2P/4P and frame modes {VIB} % over the governed band; balance G6.3; blades matched ±0.02 g", "Run-up test BT-6 confirms the modes"],
        ["6. Bearing life under combined loads", "ISO 281 life with FEA loads, including the steady linkage force", "61804 pair at «SPAN» mm: L10 10 050 h at the peak load, s0 5.01; greased pivot bushings; ball-bearing rod eyes", "Wear rig BT-3"],
    ])

    # ---- 3 requirements and architecture
    add_column(T[9], "Margin")
    fill_rows(T[9], {
        "Thrust": ["«T» N rated", f"Predicted to meet (CFD): «T» N at «RPM» rpm; {T_LOW:.2f} N at the low edge; 10 N from «RPM10» rpm (§5)", f"{pctt(float(DP['T_rated_N']), 10)} (low edge {pctt(T_LOW, 10)})"],
        "Thrust-to-weight ratio": ["T/W 2.75 team target (official > 2.5)", f"Predicted to meet (CFD + CAD mass) at the central value ({TW:.3f}). The lower edge of the modelled uncertainty band, {TW_LOW:.3f}, is {TW_MISS} % under the 2.75 team target and {pctt(TW_LOW, 2.5)} over the official 2.5 ({M:.1f} g)", f"{pctt(TW, 2.75)} vs 2.75; lower edge {pctt(TW_LOW, 2.5)} vs 2.5"],
        "Rotor type": ["4-blade cyclorotor, four-bar cyclic pitch", "Verified in CAD and the linkage solver: +45.7° / −27.1°", "—"],
        "Thrust vectoring": ["360° direction control, constant thrust magnitude", "Linkage geometry verified (numerical symmetry): direction follows the turntable 1 : 1; physical steering accuracy measured in BT-8", "Full 360°; actuator 2.1× (max-efficiency basis); direction ±1.14° RSS budget"],
        "Design outcome": ["CAD, CFD, FEA and kinematics linked and reproducible", "Verified: scripts, 44 automated tests, CAD audits, FEA checks", "—"],
        "Manufacturability": ["Parts available in India; team processes plus outsourced CNC", "Planned: ≈ 45 h of team work for the first module (manufacturing_assembly_plan.md)", "—"],
    }, start_col=2)
    p = para_starting(d, "Describe the final design architecture")
    last = insert_after(p, [
        "Figure ⟦fig:arch⟧ labels the main parts.",
        "• **Rotor:** four NACA 0015 blades (chord 70 mm, span 250 mm) on 8 × 6.4 mm carbon-fibre (CFRP) spars at a radius of 110 mm. Two sandwich spiders (thin CFRP skins on a foam core) carry the blades and are bonded to aluminium hubs on a «SHAFT» mm CFRP shaft.",
        "• **Pitch control:** each spar carries a 25 mm aluminium crank (bonded and pinned). A 115.08 mm CFRP rod joins each crank to one hardened Ø4 mm pin below the rotor (the eccentric pin).",
        "• **Thrust steering:** the pin sits in a slotted aluminium insert (offset 10–16 mm) in a printed 68-tooth turntable on a 6800 bearing. A Pololu #5200 380:1 micro gearmotor with an encoder (a drop-in for the #5198 modelled in the CAD: same frame, encoder and connector) turns it through a 15-tooth pinion (4.53 : 1).",
        "• **Drive and bearings:** a T-Motor V2812 on the upper plate drives an 88-tooth shaft pulley from a hubless, threaded 16-tooth pulley through a «BELTW» mm belt (5.5 : 1); the motor stands on four aluminium standoffs that set the belt plane. Two SKF 61804 bearings sit «SPAN» mm apart in an aluminium cartridge; the rotor hangs from them.",
        "• **Frame and mounting:** two sandwich side plates, three CFRP standoffs and three CFRP struts from the bearing cartridge to the standoff tops. The module bolts to the vehicle at both plates.",
    ], size=9.5)
    tb = strip_textbox(next_par(d, last))
    arch = fp(FIG, f"v{L.V.tag}_architecture_callouts.png") or fp(FIG, "v19_architecture_callouts.png") or fp(FIG, "v19_iso.png")
    add_pics(tb, [(arch, 6.5)])
    tb.paragraph_format.keep_with_next = True
    cap = caption_par(insert_after(tb, [""]), f"Module architecture with labelled parts (AutoCAD Mechanical 2027; figures/{os.path.basename(arch)})", "arch")
    rend = fp(FIG, "renders", "iso.png") or fp(FIG, "summary", "render_iso.png")
    if rend:
        pics_after(cap, [(rend, 6.0)], "Rendered view of CycloDrone-M2", "render")
    else:
        MISSING.append("Photo-realistic render (place it at docs/research/figures/renders/iso.png and re-run)")

    # ---- 4 methodology
    wf = T[10]
    w1 = fp(W, "w1_methodology_flow.png")
    if w1:
        pics_before_element(wf._tbl, body, [(w1, 5.6)], "Design workflow: the tools, what flows between them, and the five feedback loops that changed the design (figures/workflow/w1)", "workflow")
        set_cell(wf.rows[0].cells[0], "The logic-flow diagram is Figure ⟦fig:workflow⟧ above. Tools, inputs, outputs and checks for each part of the work:")
    fill_rows(wf, {
        "Kinematics": ["Python: tools/cyclo/vectoring.py (four-bar geometry, linkage loads, thrust direction)", "radius, crank, rod, offset, turntable angle; blade inertia", "pitch vs azimuth, rates, link and pin loads, steering map", "Equals the CAD pitch range exactly; 44 automated tests pass"],
        "Aerodynamics": ["OpenFOAM v14 2D unsteady CFD, wall-resolved (exact pitch tables); calibrated rotor model (LOM-1)", "geometry, CAD pitch table, rpm, air density", "thrust, power, figure of merit, thrust direction, blade loads", "y+ ≈ 1; last-turn change 0.04 %; two near-wall treatments within 5 %; level check against measured rotors"],
        "Structural analysis": ["Gmsh + CalculiX 2.23: beam and solid models, rotor modes with gyroscopic effects", "CAD geometry; loads at 2290–2400 rpm (spin, thrust, torque, linkage, belt), scaled to «RPM» rpm", "stresses, deflections, modes, bearing loads, stiffness", "Beam check against hand formula within 0.3 %; force balance within 2 %"],
        "Mass / T-W estimation": ["CAD mass function (solid volume × density) and an itemised ledger", "CAD solids, density table, catalogue masses", "module and rotating mass, T/W, margin", f"Ledger matches the CAD total ({C['csv']})"],
        "Powertrain sizing": ["Motor, bearing (ISO 281) and belt calculations; maker ratings", "speed, torque (CFD), battery voltage, ratios", "motor current and throttle, belt safety, bearing life", "Motor maker's test point matches the rated torque within 5 % [M]"],
        "DFMA": ["Process plan, fits (ISO 286), jigs, bill of materials", "CAD parts, suppliers, tolerances from sensitivity", "process per part, assembly order, cost", "Every CAD solid has a BOM line"],
    })
    p = para_starting(d, "Explain how results from one sub-domain affected the others")
    insert_after(p, [
        "1. **Aerodynamics → speed → structure.** Screening CFD gave 8.40 N (2D) at 1880 rpm, so the rated speed first became 2290 rpm, and later «RPM» rpm in the final margin study (design_margin_study.md §9). The blade-passing frequency then sat close to a spider vibration mode; FEA found the mode, and a thicker spider core (4 → 6 mm, +1.1 g) moved it 30 % away at 2284 rpm; at «RPM» rpm the worst 4P separation is 12.3 %.",
        "2. **Aerodynamics → powertrain.** The production CFD duty («PS» W and «TQC» N·m at «RPM» rpm; «TQH» N·m at the high-power edge) set the belt ratio to 5.5 : 1, which keeps the motor at «IPC» % of its short-time current and the belt above its design safety factor.",
        "3. **Kinematics → structure → kinematics.** The linkage model found a steady force on the offset pin (31.6 N at 2290 rpm, ≈ " + f"{PIN_F:.0f}" + " N at «RPM» rpm). FEA showed its effect on the bearings (so they moved «SPAN» mm apart) and that the rotor and frame flex under it, which increases the working offset. The frame struts, the stiffer «SHAFT» shaft and an offset pre-set of «PRESET» mm keep the offset at 14 mm, with the limit speed at «FOLD» rpm even with 25 % more compliance.",
        f"4. **Structure and powertrain → mass → T/W.** Every change is booked in the mass ledger. Mass reductions paid for the stiffer shaft and bearings: the final design is {M:.1f} g, and the margin study set the speed («RPM» rpm) where thrust, T/W and the vibration window all hold their margins: T/W {TW:.3f} (design) and {TW_LOW:.3f} (lower edge of the uncertainty band).",
    ], size=9.5)

    # ---- 5 aerodynamics
    fill_rows(T[12], {
        "Method used": ["2D unsteady CFD (URANS) of the rotor mid-span section with the exact four-bar pitch history, on a wall-resolved mesh. The 2D forces are scaled to the 250 mm span and corrected to 3D with a factor band from published 2D/3D cyclorotor results [5], cross-checked against measured figures of merit [4]. An independent calibrated rotor model (LOM-1) and an earlier wall-function CFD give the cross-checks."],
        "Software / code": ["OpenFOAM Foundation v14 (foamRun, incompressibleFluid), Gmsh 4.15; tools/cfd/make_cyclo2d.py and post_forces.py; LOM-1 in tools/cyclo/aero.py and vectoring.py (Python 3.13)"],
        "Geometry used": ["4 × NACA 0015 (blunt trailing edge), chord 70 mm, radius 110 mm, span 250 mm, pivot 25 % chord; exact CAD pitch table +45.7/−27.1° at 14 mm offset (and the 15 and 16 mm variants in screening); end frames enter through the 3D factor"],
        "Boundary / operating conditions": ["Air ρ 1.2 kg/m³ (2 % below the 1.225 kg/m³ design density, so conservative), ν 1.5 × 10⁻⁵ m²/s; hover in still air (far field at 20 radii); production run at 2284 rpm (tip speed 26.3 m/s, chord Reynolds number 1.2 × 10⁵), screening at 1880 rpm; k-ω SST; wall-resolved O-grid, 248 k cells, first cell 2 × 10⁻⁵ m (y+ 1.0–1.3); time step ≤ 0.5° (median 0.16°); 12 turns with a 2-turn spin-up"],
        "Verification checks": ["**Verification (numerics).** Cycle convergence: turns 6–12 within 2 %, last change 0.04 %; statistical uncertainty 0.47 % (thrust), 0.98 % (power). Wall-resolved (y+ ≈ 1) and wall-function runs agree within 5 % (thrust) and 2 % (power). The four blades carry equal force within 1.2 %. Exact pitch tables. "
                                "Verification runs in progress, results 14 Nov: grid convergence on a finer mesh (446 k cells) and a production-mesh run at 1880 rpm. Until they report, the report carries a ±5 % (thrust) / ±8.1 % (power) numerical allowance inside the band. "
                                "**Validation (against measured data).** Level check only: the 3D figure of merit 0.50 lies among measured cyclorotors (0.44–0.64) [2, 4]. The absolute thrust and power are not yet validated; the thrust stand (BT-7) does that. A passed grid study will not prove the thrust value."],
        "Limitations": ["A 2D section carries no tip vortices or end-frame effects, so the 3D step uses a factor band (thrust 0.90–1.00, power 1.15–1.55). The flow is modelled fully turbulent, and URANS approximates deep dynamic stall. The band is therefore carried through every design number, and the thrust stand calibrates it."],
    })
    fill_grid(T[13], [
        ["B0", "1880", "offset 14 mm (+45.7/−27.1°)", "2D URANS, 109 k cells", "baseline thrust, power, direction", "8.40 N (2D), 101.9 W, FM 0.66, direction +0.5°"],
        ["E15", "1880", "offset 15 mm (+47.9/−30.6°)", "2D URANS, 109 k cells", "thrust-reserve setting", "9.59 N, 140 W, FM 0.58"],
        ["E16", "1880", "offset 16 mm (+50.6/−33.8°)", "2D URANS, 109 k cells", "pitch limit", "9.49 N, 159 W, FM 0.51 (stall onset)"],
        ["P1", "2284", "offset 14 mm", "2D URANS, wall-resolved O-grid, 248 k cells, y+ ≈ 1, 12 turns", "production thrust and power", "13.01 N (2D), 178.8 W, FM 0.72 (2D); 3D 12.4 N (11.1–13.7)"],
        ["P2", "2284", "offset 14 mm", "2D URANS, finer O-grid, 446 k cells", "grid convergence (GCI)", "verification run in progress, results 14 Nov"],
        ["L1", "1500–3000", "offset 8–16 mm, turntable 0–360°", "LOM-1, 2 calibrations", "speed and offset sensitivity; steering map", "thrust and power vs speed and offset"],
    ])
    fill_rows(T[14], {
        "Thrust prediction": ["Production CFD at 2284 rpm: 13.01 N (2D) → 12.4 N in 3D (band 11.1–13.7 N). Scaled with speed squared and corrected for the offset–speed coupling, the design point «RPM» rpm gives «T» N (band «TLIT» N). 10 N needs «RPM10» rpm (design value, with the coupling) (Figure ⟦fig:thrust⟧) [CFD][CALC]"],
        "Power prediction": [f"2D aerodynamic power 178.8 W at 2284 rpm; 3D power factor 1.35 (band 1.15–1.55) and 10 % mechanical losses give 268 W shaft at 2284 rpm and «PS» W at «RPM» rpm (band {PB[0]}–{PB[1]} W). Electrical ≈ «PE» W (belt 0.95, motor + ESC 0.80) [CFD][CALC]"],
        "Aerodynamic loading": ["Each blade carries most of its lift between 100° and 260° of azimuth, peaking near 16 N (2D), with all four blade traces identical (Figure ⟦fig:field⟧). The spin load per blade (≈ " + f"{165 * (float(DP['rpm_rated']) / 2290) ** 2:.0f}" + " N at «RPM» rpm) still dominates the structure [CFD][CALC]"],
        "Flow / pressure / force plots": ["Vorticity, pressure coefficient and wake at four azimuths; per-blade force against azimuth (Figure ⟦fig:field⟧); convergence and method comparison (cfd_v18/f1, f4)"],
        "Sensitivity": ["Speed: thrust ∝ rpm², power ∝ rpm³ (CFD points at 1880 and 2284 rpm follow both within 5 %). Offset 14 → 15 mm: +14 % thrust, +37 % power; 16 mm: stall onset. Near-wall model: +5 % thrust wall-resolved vs wall-function [CFD][CALC]"],
        "Confidence statement": ["**Verification (numerics):** the 2D result is cycle-converged, wall-resolved and periodic, its high-frequency signal noise is zero-mean (≤ 1.5 % on any mean), and it agrees with an independent near-wall treatment within 5 %. This shows the 2D equations are solved reliably, not that the 3D number matches the real rotor. **Validation (vs measured data):** no same-geometry measurement yet; the figure of merit sits among measured cyclorotors (a level check); the band is a modelling band, not a proven bound, and the thrust stand (BT-7) validates it. Possible effects below the low edge: transitional flow at Re 1.2 × 10⁵, end-frame spoke drag, blade bending and twist, installation interference. The 3D band comes from published end-effect factors and is carried through every design number: at its low edge the module still makes " + pctt(T_LOW, 10).replace("+", "") + " more than 10 N and T/W stays above 2.5. The figure of merit sits among measured cyclorotors. Grid convergence is running; the thrust stand calibrates the 3D factor."],
    })
    for row in T[14].rows:
        t0 = row.cells[0].text
        if t0.startswith("Insert thrust vs. RPM"):
            pics_in_cell(row.cells[0], [(fp(FIG, "cfd_v18", "f3_band_vs_rpm.png") or os.path.join(RFIG, "r1_thrust_band.png"), 2.45), (fp(FIG, "cfd_v18", "f5_thrust_power_vs_rpm.png") or os.path.join(RFIG, "r4_power_band.png"), 2.45)],
                         "Left: 3D thrust band and shaft power against rotor speed from the production CFD (anchored at the 2284 rpm run). Right: thrust and power against speed, CFD points with the LOM-1 curves. The design point is «RPM» rpm: «T» N (band «TLIT» N), «PS» W (band «PB» W) (figures/cfd_v18/f3, f5)", label="thrust")
        elif t0.startswith("Insert aerodynamic field"):
            pics_in_cell(row.cells[0], [(fp(FIG, "cfd_v18", "og_prod_vorticity.png"), 2.45), (fp(FIG, "cfd_v18", "og_prod_cp.png"), 2.45),
                                        (fp(FIG, "cfd_v18", "og_prod_wake.png"), 2.45), (fp(FIG, "cfd_v18", "f7_blade_forces.png"), 2.45)],
                         "Production CFD at 2284 rpm: vorticity, pressure coefficient, wake velocity, and the force on each blade against azimuth (figures/cfd_v18/)", label="field")
    # model disagreement, shown in full (CFD_results_v18.md §3.5)
    cmp_rows = md_table(os.path.join(RES, "CFD_results_v18.md"), "Comparison with other methods")
    if cmp_rows:
        anchor = docx.text.paragraph.Paragraph(T[14]._tbl.getnext(), T[14]._parent)
        insert_before(anchor, ["**Where the methods disagree (2284 rpm, offset 14 mm, 2D-equivalent; CFD_results_v18.md §3.5; verification by model-to-model cross-check, which validates neither model).** "
                               "The two CFD near-wall treatments agree within 5 % in thrust and 2 % in power. The calibrated rotor model LOM-1 predicts 9–21 % less thrust "
                               "and 38–78 % more power than the CFD, because its quasi-steady drag model has no unsteady lift augmentation. The design point uses the CFD; "
                               "LOM-1 is kept as an independent lower bound on thrust, and the thrust stand (BT-7) decides between them. "
                               "The thrust direction differs too (CFD 9° from the design axis, LOM-1 15° the other way), so the controller treats it as ±10° uncertain and calibrates φ₀ on the stand."], size=9.5)
        hdr = ["Method (2284 rpm, e 14 mm)", "Thrust (N)", "Aero power (W)", "Direction"]
        tcmp = new_table_before(d, anchor, hdr, [r[:4] for r in cmp_rows], [2.9, 1.0, 1.2, 1.0], size=8.5)
        for row_ in tcmp.rows[:-1]:
            for par_ in (q for c in row_.cells for q in c.paragraphs):
                par_.paragraph_format.keep_with_next = True
        docx.text.paragraph.Paragraph(tcmp._tbl.getprevious(), T[14]._parent).paragraph_format.keep_with_next = True
        insert_before(anchor, [""], size=4)
        roles = md_table(os.path.join(RES, "CFD_template_tables.md"), "Model roles")
        if roles:
            insert_before(anchor, ["**Which model is trusted for which output** (CFD_template_tables.md §3a; trusted means numerically and physically more complete, not validated):"], size=9.5)
            new_table_before(d, anchor, ["Output", "Trusted source", "Why", "Other model"], [r[:4] for r in roles], [1.3, 1.2, 2.2, 1.8], size=8)
            insert_before(anchor, [""], size=4)
        s6 = fp(FIG, "summary", "s6_thrust_vs_rpm_coupled.png")
        if s6:
            insert_before(anchor, [""], size=4)
            sp_ = docx.text.paragraph.Paragraph(anchor._p.getprevious(), T[14]._parent)
            pics_after(sp_, [(s6, 3.9)], f"Thrust against rotor speed with the offset–speed coupling: the {PRESET} mm slot pre-set opens to {float(FINAL.get('e_eff_rated_mm', 14.0)):.2f} mm at «RPM» rpm, so the rated thrust is unchanged and 10 N needs «RPM10» rpm (figures/summary/s6; design_margin_study.md §9.7)", "coupled")

    # ---- 6 kinematics
    p = para_starting(d, "Describe the final pitch-control mechanism")
    last = insert_after(p, [
        "Each blade has its own four-bar linkage (Figure ⟦fig:linkage⟧). The blade pivots on its spar at 110 mm radius. A 25 mm crank on the spar is joined by a 115.08 mm rod to one pin shared by all four rods. "
        "The pin sits 14 mm off the rotor axis, so as the rotor turns the distance from each pivot to the pin changes once per turn. This rocks the crank and gives the blade pitch +45.7° / −27.1° (Figure ⟦fig:pitch⟧).",
        "Turning the pin about the rotor axis (turntable angle ε) shifts every blade's pitch cycle by the same angle, so the thrust turns with it, one degree for one degree, at constant magnitude (Figure ⟦fig:vector⟧). "
        "The pin offset is set on the ground in a 10–16 mm slot. Because the rotor and frame flex slightly under the steady linkage force, the slot is pre-set to «PRESET» mm so that the working offset is 14 mm at the rated «RPM» rpm; the spin rig fine-tunes it by measuring the pitch.",
    ], size=9.5)
    tb = strip_textbox(next_par(d, last))
    add_pics(tb, [(os.path.join(RFIG, "r6_linkage_layout.png"), 3.2), (fp(FIG, f"v{L.V.tag}_pitch_mechanism.png") or fp(FIG, "v19_pitch_mechanism.png"), 3.2)])
    tb.paragraph_format.keep_with_next = True
    caption_par(insert_after(tb, [""]), "Left: linkage layout at 14 mm offset from the closure equation (docs/report/figures/r6); pitch +45.70° / −27.13°, identical to the CAD. Right: the CAD pitch mechanism with cranks, rods, ball-bearing rod eyes, the pin in the slotted insert, the turntable and the gearmotor", "linkage")
    MISSING.append("Still from the thrust-vectoring animation (optional; place at docs/research/figures/renders/vectoring_still.png)") if not fp(FIG, "renders", "vectoring_still.png") else None
    fill_rows(T[15], {
        "Mean pitch range": ["5.7–6.5", None, "Mean pitch over the 10–16 mm slot (+0.15° per mm); 6.13° at 14 mm; adjustable rod ends (±1 mm) give 3.4–8.8° (kinematics_template_tables.md §6.1) [CALC]"],
        "Pitch amplitude range": ["24.7–41.5", None, "First-harmonic amplitude over the slot; 35.5° at the working offset (+45.7/−27.1°) (§6.2) [CALC]"],
        "Phase control range": ["0–360", None, "Continuous turntable rotation; gearmotor encoder ≈ 20 670 counts per turntable turn (0.017°) and a magnetic index for homing; no collisions at 0/90/180/270° [M][CAD]"],
        "Maximum actuator displacement": ["88.0", None, "Pin travel per full turntable turn at 14 mm offset; ±180° of steering = ±815° at the gearmotor (4.53 : 1) (§6.4) [CALC]"],
        "Maximum actuator force/torque": ["«TTQ» N·m", None, f"Turntable torque peak {TTQ_N:.3f} N·m at {DP['rpm_rated']} rpm (average ≈ 0) = {SRV_KGCM:.3f} kg·cm at the gearmotor through 4.53 : 1 (η 0.85). Pololu #5200: max-efficiency torque 0.944 kg·cm → {SRV_X}×; instantaneous limit 2.5 kg·cm → {2.5 / SRV_KGCM:.1f}×; stall {SRV_STALL}× (theoretical, reference only) [CALC][M]"],
        "Maximum vectoring angle": ["360", None, "Linkage geometry verified (numerical symmetry, ideal rigid model): thrust direction = turntable angle + fixed offset φ₀; physical budget ±1.14° RSS (±2.11° worst) with φ₀ calibrated, measured in BT-8; the vehicle concept uses ±19° (§6.6) [CALC]"],
        "Operating bandwidth / response estimate": ["3.2 Hz (small-amplitude, ±5°)", None, "Loaded turntable rate 102 °/s (#5200, 85 rpm no-load ÷ 4.53, at 8.9 % of stall): 0 → 90° in 0.93 s, 0 → 180° in 1.81 s; ±5° commands rate-limited at 3.2 Hz; thrust magnitude through rotor speed at 2–5 Hz (§6.7) [M][CALC]"],
    })
    t16 = md_table(KTAB, "6.8 Control input")
    if t16:
        tbl = T[16]
        for _ in range(len(t16) - 3):
            tbl.rows[3]._tr.addnext(copy.deepcopy(tbl.rows[3]._tr))
        for k, r in enumerate(t16):
            for c, v in zip(tbl.rows[1 + k].cells, [r[1], r[2], r[3], r[4]]):
                v = (v.replace("(10.7 → 14.0 mm at 2290 rpm)", "(12.4 → 14.0 mm at «RPM» rpm)").replace("|T| ≈ 12 N at 2290 rpm", "|T| «T» N at «RPM» rpm («TLIT» N)")
                     .replace("limit ≤ 2400 rpm", "governor cap «RPM» rpm, ± 25 rpm").replace("XL330", "gearmotor").replace("DShot600, ", "")
                     .replace("at 2490 rpm", "at «RPM» rpm").replace("#5198", "#5200"))
                set_cell(c, v.replace("Not ∝ Ω², because e_eff(Ω) is included: use the measured T(rpm) map.", "The measured thrust-speed map includes the small growth of the working offset with speed."))
    w5 = fp(W, "w5_control_logic.png")
    for row in T[16].rows:
        t0 = row.cells[0].text
        if t0.startswith("Insert pitch angle"):
            pics_in_cell(row.cells[0], [(fp(W, "w2_pitch_four_blades.png"), 3.2), (fp(W, "w3_pitch_vs_eccentricity.png"), 3.2)],
                         "Pitch against rotor azimuth: the four blades at 14 mm offset (left) and the effect of the offset (right) (figures/workflow/w2, w3). Final settings: 12.4 mm static pre-set, 14 mm working offset at «RPM» rpm", label="pitch")
        elif t0.startswith("Insert thrust-vectoring"):
            items = [(fp(W, "w4_vectoring_views.png") or os.path.join(K, "fig08_vectoring_map.png"), 4.6)]
            items += [(fp(FIG, f"v{L.V.tag}_vectoring_{a}.png") or fp(FIG, f"v19_vectoring_{a}.png"), 1.55) for a in (0, 90, 180, 270)]
            pics_in_cell(row.cells[0], items, "Thrust steering: the rotor seen along its axis at turntable angles 0/90/180/270° from the linkage solver (top) and the CAD at the same angles (bottom). φ₀ shown from the screening run; the production CFD gives 9°", label="vector")
    if w5:
        pics_after_element(T[16]._tbl, body, [(w5, 6.5)], "Control logic: turntable command = desired direction − φ₀(rpm); speed command from the thrust map, with the governor cap at the rated speed; index homing (figures/workflow/w5)", "control")
    p = para_starting(d, "Explain how actuator sizing and control logic were checked")
    insert_after(p, [
        "The actuator load comes from a moment balance of each blade assembly. The four rod forces add up at the pin to a turntable torque that averages zero and ripples four times per turn, with a peak of «TTQ» N·m at the rated speed. "
        f"Through the 4.53 : 1 gear this is {SRV_KGCM:.3f} kg·cm at the gearmotor. Pololu calls the stall torque theoretical, so the margin is taken on the maximum-efficiency point instead: the 298:1 #5198 gives only 1.6×, so the 380:1 #5200 is selected (same frame, encoder and connector; {SRV_X}× on its 0.944 kg·cm max-efficiency torque, {2.5 / SRV_KGCM:.1f}× on the 2.5 kg·cm instantaneous limit). Its encoder gives ≈ 20 670 counts per turntable turn, and a magnetic index on the turntable sets home at power-up. The steps take 0.93 s (0 → 90°) and 1.81 s (0 → 180°); fast attitude corrections use the rotor-speed channel.",
        "The control law is simple because, in the linkage geometry, the thrust direction equals the turntable angle plus a fixed offset φ₀ (verified numerically by symmetry to 10⁻¹²; this proves an identity of the ideal rigid model only). For the physical system the direction error budget is ±0.54° RSS (±1.09° worst case) for the mechanism, dominated by gearmotor backlash and homing, and ±1.14° RSS (±2.11° worst case) once φ₀ is calibrated on the stand (kinematics_template_tables.md §6.9); BT-8 measures it. The production CFD puts the thrust 9° from the design axis; the controller starts with that value and stores the value measured on the stand at three speeds (Figure ⟦fig:control⟧). "
        "A low-backlash 7075 pinion handles the four-per-turn torque ripple.",
    ], size=9.5)

    # ---- 7 structures
    fill_rows(T[17], {
        "Components analysed": ["Blade (3D solid: skin, foam core, spar); rotor and shaft (beam model with gyroscopic modes); spider boss (refined 3D sub-model); frame with struts and motor pad (layered solid + calibrated beam model); crank and Ø4 crank pin (3D solid); eccentric pin and turntable insert (3D solid); rods and struts (buckling); bearings (ISO 281)"],
        "Loads applied": ["Spin, pitch acceleration and air loads on each blade; thrust; rotor torque «TQC» N·m («TQH» N·m high-power edge); steady linkage force (31.6 N at 2290 rpm, ≈ " + f"{PIN_F:.0f}" + " N at «RPM» rpm, 60 N design); belt pull; 3 g sideways on the frame. Blade, crank, crank pin and the Campbell model were re-run on the final CAD v21.1 geometry at «RPM» rpm with 25 load steps (24 azimuths + the worst case; FEA_template_tables.md, final-geometry section); the other parts were run at 2290–2400 rpm and scaled with speed squared (design_margin_study.md §9.3)"],
        "Constraints / boundary conditions": ["Rotor on the two 61804 bearings, as springs of 7.5–15 N/µm (bearing + frame, calibrated); torque taken at the pulley; blade spar held at the crank; spider bonded at the hub; frame bolted at both plates"],
        "Material properties": ["Woven CFRP 60 GPa, CFRP tube 110 GPa, foam 36 MPa (Evonik data), PA-CF 3.86 GPa / 92 MPa (Bambu data), aluminium 6061-T6 and 7075-T6, hardened steel dowel; composite strengths halved for screening [HYP]"],
        "Mesh / element choice": ["Blade 60 758 nodes (quadratic wedges); spider boss sub-model at three mesh levels (47 k–274 k nodes, point stress within 6 %); crank 32 162; frame plate layered solid 36 k; rotor and frame beam models. Checks: beam deflection vs hand formula 0.3 %; reactions vs force balance 2 %"],
        "Failure criteria": ["CFRP 300 MPa static, 150 MPa at holes and in fatigue; Tsai–Wu ratio > 1.5; aluminium fatigue by the Goodman rule; bearing life L10 ≥ 500 h and static factor s0 ≥ 1.5; vibration modes ≥ 10 % away from the excitation at rated speed"],
    })
    rows19 = [
        ["Blade (skin, spar 8 × 6.4)", "Spin + pitch acceleration + air load", "Spar with the root plug: 65.9 MPa mid-span (governs), 44.7 MPa at the root (was 74.1 MPa without the plug); skin ≈ 40 MPa (scaled)", "Tip twist 0.58°", "Spar 2.28 vs 150 MPa (4.55 vs 300); fatigue 5.05 (Goodman); skin 3.75", "Closed CFRP skin over the spar; twist test on the first blade"],
        ["Shaft «SHAFT» + 61804 bearings", "60 N design linkage force + belt", "≈ 49 MPa at peak load; ≈ 65 MPa at the 60 N design load", "—", "3.06 vs 150 MPa (peak); 3.72 vs 240 MPa (60 N design load)", "Bearings «SPAN» mm apart: L10 10 050 h, s0 5.01"],
        ["Hub and spider bosses", "Blade boss load at speed", "Point stress at «RPM» rpm: lower ≈ 45 MPa, upper ≤ 57 MPa worst case (refined sub-models)", "—", "3.32 / 2.61 worst case, 4.4 bonded (lower / upper)", "One-face doubler on the lower bosses; bonded bushings"],
        ["Frame with struts and motor pad", "Rotor reactions + belt + 3 g", "Plate / pad / strut 11 / 25 / 25 MPa", "Pad tilt 0.21°; 0.008 mm/N at the rods", "2.25 (strut buckling)", "Three CFRP struts 4.5 × 2.5; pad bonded around the cartridge"],
        ["Pitch linkage: crank 10 × 4.5", "Rod force −34.3 … +20.1 N over the revolution + spin (final FEA)", "79.0 MPa static (bonded pin exit)", "Pin tip 0.13 mm (≈ 0.3°)", "Static 6.4; Goodman ≥ 4.2 arm, 2.47 at 0.25 mm, 1.63 at the singular pin-exit edge", "7075-T6, bonded and pinned to the spar"],
        ["Pitch linkage: crank pin Ø4", "Same", "118 MPa (final FEA)", "0.13 mm", "2.95 (Goodman)", "Hardened dowel; 684ZZ rod-eye bearing"],
        ["Pitch linkage: eccentric pin Ø4 and insert", "60 N design force", "—", "—", "3.46 / 1.86", "Aluminium insert in the printed turntable"],
        ["Pitch linkage: rods 1.5 mm wall", "Rod compression", "—", "—", "2.96 (buckling)", "CFRP with ball-bearing eyes"],
    ]
    tbl = T[19]
    img_row = len(tbl.rows) - 1
    for _ in range(len(rows19) - img_row):
        tbl.rows[img_row - 1]._tr.addnext(copy.deepcopy(tbl.rows[img_row - 1]._tr))
    for k, r in enumerate(rows19):
        for c, v in zip(uniq_cells(tbl.rows[k]), r):
            set_cell(c, v, size=8)
    set_cell(tbl.rows[-1].cells[0], "Stress plots, the Campbell diagram and the offset-vs-speed plot follow this table (Figures ⟦fig:fea1⟧–⟦fig:fea3⟧).")
    fea = [fp(FT, n) for n in ("blade_skin_vm.png", "v20_crank_vm.png", "ecc_insert_vm.png", "v20_1_pad_asbuilt_vm.png")]
    fea = [x for x in fea if x]
    cap = pics_after_element(tbl._tbl, body, [(x, 3.2) for x in fea],
                             "Von Mises stress (CalculiX), runs at 2290 rpm on the v19/v20 parts: blade skin; crank with the Ø4 pin; eccentric pin in the aluminium insert; motor pad bonded around the cartridge. Final factors at «RPM» rpm are scaled by (rpm/2290)² (design_margin_study.md §9.3) (figures/fea_template/)", "fea1")
    cage = fp(FT, "v20_cage_vm.png")
    if cage:
        cap = pics_after(cap, [(cage, 5.0)], "Beam model of the rotor cage at «RPM» rpm. The blade-shell mass is lumped on the spar tube without the shell's stiffness, so the spar carries all of the centrifugal bending: 115 MPa, a skin-debonded bound, FOS 1.30 against the 150 MPa fatigue/hole screen and 2.6 against the 300 MPa woven strength. With the skin sharing the load, the final 3D blade FEA gives 74.1 MPa at the root: FOS 2.02 against the 150 MPa screen and 4.05 against the 300 MPa strength. Criteria: composite parts are checked against the 150 MPa screening allowable (¼ of the 600 MPa woven-CFRP strength, a fatigue screen) and the 300 MPa static design strength (600 × 0.5 knock-down); FOS is quoted against 150 unless stated (FEA_template_tables.md; figures/fea_template/v20_cage_vm.png)", "fea2")
    frm = fp(FT, "v20_frame_vm.png")
    if frm:
        cap = pics_after(cap, [(frm, 4.5)], "Von Mises stress in the frame with the three struts (run on the v20 frame; figures/fea_template/)", "fea_frame")
    cap = pics_after(cap, [(fp(FT, "safe_rpm_window_s20x17_5_span70_bracket7-15.png") or fp(FT, "safe_rpm_window_s20x17_bracket7-15.png") or fp(FT, "campbell_v19_template.png"), 3.2), (fp(FT, "eeff_final.png"), 3.2)],
                     "Left: vibration-safe speed window of the final «SHAFT» shaft, span «SPAN» (≥ 10 % from every excitation) over the bearing-stiffness range. Right: working offset against speed for CAD v21.1: slot pre-set «PRESET» mm gives 14 mm at «RPM» rpm; limit speed «FOLD» rpm at +25 % compliance, above 1.1 × rated (figures/fea_template/)", "fea3")
    p = para_starting(d, "State the structural conclusion")
    insert_after(p, [
        "**Factors of safety at the rated speed are predicted to meet their targets** (§7.2 results table, Figures ⟦fig:fea1⟧–⟦fig:fea3⟧). **Final CAD v21.1 geometry (rev 6, with the spar root plugs), run at 2490 rpm, 10 rpm above the rated speed (conservative):** blade spar 2.28 against the 150 MPa screen (4.55 against the 300 MPa static strength), governed mid-span now that the plug relieves the root (74.1 → 44.7 MPa), fatigue 5.05 (Goodman); crank arm ≥ 4.2 and 2.47 at 0.25 mm from the pin (Goodman), with 1.63 only at the singular bonded pin-exit corner; crank pin 2.95; vibration margin " + f"{VIB} % over {RPM_LO}–{RPM_HI} rpm at the as-built rotating mass" + ". The earlier crank value of 1.52 was the v19 Ø3-pin peak scaled with speed and is retired. **Scaled from 2290–2400 rpm runs:** shaft 3.06 (3.72 at the 60 N design load), main bearings L10 10 050 h, spider bosses 3.32 (lower) and 2.61 (upper, worst case), eccentric pin 3.46, rods 2.96, struts 2.25. Blade tip twist is 0.58°, below the 1° limit. Both spider bosses were checked with refined, mesh-converged sub-models: upper boss 4.4 with the bonded bushing (4.9 at the converged mesh) and 2.61 in the worst case (no bond). "
        "**Changes closed through CAD → kinematics → FEA:** the 20 mm pultruded CF plug bonded in each spar root (+2.4 g per module; in CAD rev 6 and the 505.1 g mass) lifts the spar from 2.02 to 2.28. The 0.5 × 45° chamfer at the crank-bore exit gives no gain in the model (a new corner forms at the chamfer root), so it stays only as a manufacturing edge break with no margin credit; the crank-pin coupon test (10⁶ cycles at ±35 N) is the gate for the pin-exit edge. With the plug mass the rated speed moved to «RPM» rpm so the ±25 rpm governor band stays inside the ≥ 10 % vibration window.",
        "**Design changes made because of FEA.** Shaft 10 × 8 → 15 × 13 → «SHAFT» mm and bearings 6802 → 61804 (critical speed, bearing life and a vibration-safe window at the rated speed); solid → sandwich plates and spiders (stiffness per gram); spider core 4 → 6 mm (4P separation); "
        "bearings 20 → «SPAN» mm apart (bearing life); three frame struts and a bonded motor pad (frame stiffness, belt alignment); Ø4 crank pins and a 10 × 4.5 crank (fatigue); eccentric pre-set «PRESET» mm (working offset 14 mm, limit speed «FOLD» rpm even at +25 % compliance).",
    ], size=9.5)

    # ---- 8 powertrain
    pt = {
        "Motor": ["T-Motor Velox V2812 KV925, 6S", "41.4 A (10 s)", "76.0 g (CAD); 78.6 g listed", f"At {DP['rpm_rated']} rpm: {DP['motor_phase_A']} A («IPC» % of the short-time rating), {DP['motor_throttle_pct']} % throttle at the end of the pack; {I_HI} A («IPH» %) at the high-power edge; motor at «MRPM» rpm; in stock in India. The CAD books 76.0 g; at the listed 78.6 g (with 250 mm leads) the module is " + f"{M + 2.6:.1f} g and T/W {float(DP['T_rated_N']) / ((M + 2.6) / 1000 * G0):.3f} / {T_LOW / ((M + 2.6) / 1000 * G0):.3f}, still above 2.5; the motor is weighed on receipt. Selected; thermal capability pending test BT-11 (risk open). Fallback ladder (a plan, not a closure): rung 1, a rotor-wake cooling shroud (+2–3 g) and re-test; rung 2, the T-Motor V3115 900KV (+32.6 g, 534 g, T/W 2.52 low edge / 2.80 rated: above 2.5 but under the 2.625 floor); or a speed cap, which keeps the low-edge T/W above 2.5 only down to ≈ 24.1 A continuous (≈ 2400 rpm) (FEA_template_tables.md, motor fallback) [M][CALC]"],
        "ESC": ["iFlight BLITZ E55 Single (55 A, BLHeli_32)", "55 A", f"{C['ESC']:.1f} g", "«ESCC» % of rating at the design point, «ESCH» % at the high-power edge; telemetry for closed-loop rotor speed and the speed governor [M][CALC]"],
        "Battery / supply assumption": ["6S LiPo, 21.0 V under load (3.5 V per cell, end of pack); bench supply ≥ 35 A for tests", "21 V", "—", "Electrical input ≈ «PE» W at the design point. The battery is outside the module mass: the official module list names rotor, frame, pitch mechanism, motor, actuator and mounts"],
        "Pitch actuator": ["Pololu #5200 380:1 micro gearmotor HPCB 6 V with 12 CPR encoder + DRV8838 driver; 68T/15T gear (4.53 : 1)", "0.94 kg·cm max-efficiency; 2.5 kg·cm instantaneous", "≈ 11 g (to weigh)", f"Continuous 360° turntable rotation; demand {SRV_KGCM:.3f} kg·cm at the gearmotor: {SRV_X}× on the max-efficiency torque, {2.5 / SRV_KGCM:.1f}× on the instantaneous limit; position loop in the module controller. Drop-in for the #5198 in the CAD (same frame, encoder, connector) [M][CALC]"],
        "Bearings": ["2 × SKF 61804-2RS1 (20 × 32 × 7), «SPAN» mm apart; 6800 turntable bearing; ball-bearing rod eyes; greased iglidur J pivots", "L10 10 050 h", "—", "Main pair at the peak load: L10 10 050 h, static factor 5.01. The steady linkage force, not the thrust, sizes them [FEA][CALC]"],
        "Controller / electronics": ["Raspberry Pi Pico 2 (RP2350) with a magnetic index sensor", "RP2350", "3 g", "Rotor-speed loop and governor cap, gearmotor position loop (encoder), turntable homing; the vehicle flight controller takes the same signals in flight"],
    }
    fill_split(T[20], T[21], pt)
    for lab in ("Bearings", "Controller / electronics"):
        src = next((r for r in T[21].rows if r.cells[0].text.strip() == lab), None)
        if src is None:
            continue
        new = copy.deepcopy(T[20].rows[-1]._tr)
        T[20].rows[-1]._tr.addnext(new)
        row = T[20].rows[-1]
        for c, v in zip(uniq_cells(row), [lab] + pt[lab]):
            set_cell(c, v)
        src._tr.getparent().remove(src._tr)
    q = {
        "Required shaft power": ["«PS»", "Production CFD scaled to «RPM» rpm (power ∝ rpm³), 3D factor 1.35, 10 % losses; band «PB» W [CFD][CALC]"],
        "Estimated electrical power": ["≈ «PE»", "«PS» W ÷ 0.95 belt ÷ 0.80 motor and ESC [CALC]"],
        "Peak current": [f"{I_HI}", f"Motor phase current at the high-power edge of the CFD band; {DP['motor_phase_A']} A at the design point; ESC rated 55 A [CALC]"],
        "Motor margin": [f"{I_MC.replace(' %', '')} / {I_MH.replace(' %', '')}", "Against the 0.6 × 41.4 A (design point) and 0.8 × 41.4 A (high-power edge) proxy rules; no continuous rating is published, BT-11 sets it; throttle «THR» % (limit 85 %, +3.6 %) [M][CALC]"],
        "Actuator torque/force margin": [f"{SRV_X}× (target 2×)", f"Max-efficiency torque 0.944 kg·cm against the {SRV_KGCM:.3f} kg·cm peak demand; {2.5 / SRV_KGCM:.1f}× on the instantaneous limit; stall {SRV_STALL}× (reference only) [CALC][M]"],
        "Estimated total electronics mass": [f"{C['ELEC'] / 1000:.4f}", f"ESC {C['ESC']:.1f} + actuator {C['SERVO']:.1f} + index sensor {C['HALL']:.0f} + wiring {C['WIRE']:.0f} = {C['ESC'] + C['SERVO'] + C['HALL'] + C['WIRE']:.1f} g ({C['csv']}); the Pico 2 controller (3 g) is off-module"],
    }
    for row in T[21].rows:
        k = row.cells[0].text.strip()
        cells = uniq_cells(row)
        if k in q:
            set_cell(cells[1], q[k][0]); set_cell(cells[3], q[k][1])
        elif k.startswith("Insert power and signal"):
            pics_in_cell(row.cells[0], [(os.path.join(RFIG, "r5_power_signal.png"), 6.4)],
                         "Power and signal flow of the module (docs/report/figures/r5)", label="power")

    # ---- 9 DFMA
    fill_rows(T[23], {
        "Blade": ["Foam + CFRP", "Hot-wire-cut foam core, two 93 g/m² carbon plies over an 8 × 6.4 mm tube spar, closed two-part mould, vacuum bag, 60 °C post-cure", "Profile ±0.2; spar on 25 % chord ±0.1; set of 4 matched to ±0.02 g; balance point on the pivot ±0.3 mm", "Fabric and epoxy: TNT Ecomp, IndiaMART; foam local; mould printed in-house"],
        "Frame": ["CFRP sandwich", "Foam-core panel, vacuum-bagged, CNC-routed, potted aluminium inserts; CFRP standoffs and struts bolted", "Standoffs matched ±0.05; plates parallel within 0.2", "CFRP plate: Carbonmatrix (IndiaMART); routing: Karkhana.io"],
        "Shaft": ["CFRP tube", "Roll-wrapped «SHAFT» tube, cut and lapped; 77 mm aluminium cartridge with both bearing seats turned in one set-up", "Journal 20 −0.005/−0.025; seats coaxial within 0.01 over «SPAN» mm", "TNT Ecomp (quote); SKF 61804 via Moglix"],
        "Hub": ["Al 6061-T6", "CNC-turned hubs; both spiders cut by one CNC program and bonded in the rotor jig", "Pivot circle R 110 ±0.05; spiders coaxial within 0.05", "Local CNC shop (1–2 weeks); pivot bushings from igus India"],
        "Pitch mechanism": ["PA-CF, Al, steel", "Printed 68-tooth turntable with a turned aluminium insert and 10–16 mm slot; hardened Ø4 dowel; 6800 bearing; 7075 pinion on the gearmotor shaft", "Gear centre distance 33.2 +0.05/+0.10; bearing seat Ø19 M7", "In-house printer; Unbrako dowel (Moglix); Pololu gearmotor and driver imported"],
        "Linkages": ["7075, CFRP", "Cranks CNC-milled four at a time; rods are CFRP tubes with 1.5 mm wall and bonded eye bosses, eyes reamed, ball bearings bonded in a length jig", "Crank 25.00 ±0.02; rod 115.08 ±0.05 (0.1 mm = 0.27° of pitch)", "Karkhana.io or local CNC; bearings local"],
    })
    p = para_starting(d, "Describe the proposed assembly sequence")
    last = insert_after(p, [
        "Six sub-assemblies are built and checked separately: SA1 blades, SA2 rotor cage (in a jig), SA3 linkage, SA4 upper plate with cartridge and motor, SA5 lower plate with turntable and gearmotor, SA6 standoffs. Final assembly goes top-down, so the rotor hangs from its bearings as it does in operation (Figures ⟦fig:exploded⟧–⟦fig:asm_last⟧).",
        "**Steps that need care:** matching the blade masses to ±0.02 g with the balance point on the pivot; sliding each spar through both spider bushings; stacking the four rod-eye bearings on the pin in order; bearing preload (0.1–0.2 mm axial play); setting the offset pre-set. "
        "Each has a jig or gauge. Acceptance: pitch +45.7° / −27.1° ±0.5° at four turntable angles, run-out ≤ 0.1 mm, balance grade G6.3 (0.024 g at 110 mm per spider).",
    ], size=9.5)
    tb = strip_textbox(next_par(d, last))
    add_pics(tb, [(fp(FIG, f"v{L.V.tag}_exploded.png") or fp(FIG, "v19_exploded.png"), 6.5)])
    tb.paragraph_format.keep_with_next = True
    cap = caption_par(insert_after(tb, [""]), "Exploded view of the module (CAD)", "exploded")
    cap = pics_after(cap, [(os.path.join(RFIG, "r7_assembly_sequence.png"), 5.0)], "Assembly sequence SA1–SA6, final assembly and checks (docs/report/figures/r7; manufacturing_assembly_plan.md §5)", "asmseq")
    asm = [a for a in ((fp(FIG, f"v{L.V.tag}_asm_{i:02d}.png") or fp(FIG, f"v19_asm_{i:02d}.png")) for i in range(1, 8)) if a]
    if asm:
        grid = asm_grid(asm, os.path.join(RFIG, "r9_assembly_steps.png"))
        cap = pics_after(cap, [(grid, 5.6)], f"Assembly steps 1–{len(asm)} in CAD (docs/report/figures/r9, from figures/v{L.V.tag}_asm_*)", "asm_last")
    sd = fp(FIG, f"v{L.V.tag}_section_drive.png") or fp(FIG, "v19_section_drive.png")
    if sd:
        cap = pics_after(cap, [(sd, 6.5)], "Drive end in half-section: bearing pair «SPAN» mm apart in the cartridge, pulleys, plate and motor riser (figures/v" + L.V.tag + "_section_drive.png)", "section")
    p = para_starting(d, "Explain how DFMA considerations affected the design")
    last = insert_after(p, [
        "**Fewer unique parts.** Both spiders come from one CNC program and both side plates from one panel. The four blades, spars, cranks and rods are identical. One pin drives all four rods, so a single actuator steers the thrust.",
        "**Tolerances where they matter.** The linkage sensitivity (2.7° of mean pitch per mm of rod) sets the rod jig at ±0.05 mm. Tight tolerances are kept only where they control pitch, balance or bearing life (pivot circle ±0.05, seat coaxiality 0.01); elsewhere ±0.1–0.2 mm.",
        "**Lower risk by design.** Hardened Ø4 pins; aluminium insert in the printed turntable; ball-bearing rod eyes; greased 8 mm pivot bushings; threaded crank pins that cannot walk out [FT][8]; standoffs bolted, so the frame comes apart for service.",
        f"**Mass.** Mass reductions paid for the stiffer shaft and bearings: thinner blade plies, titanium screws, a 7075 pinion, smaller hubs, a lighter upper plate, the gearmotor actuator (−6.7 g), a Ø4 eccentric pin, thinner rod walls and lighter struts. "
        f"The final design is {M:.1f} g including the frame struts, motor pad and spider doublers (T/W {TW:.3f} design, {TW_LOW:.3f} lower edge; Figure ⟦fig:bom⟧).",
        f"**Cost.** Prototype Rs {L.COST}; Rs {L.BATCH} per module in a batch of five ({B['file']}). Team labour for the first module: ≈ 45 h.",
    ], size=9.5)
    bf = [fp(FIG, "bom", "fig_bom_mass_waterfall.png"), fp(FIG, "bom", "fig_bom_cost_by_category.png")]
    if all(bf):
        pics_after(last, [(bf[0], 3.2), (bf[1], 3.2)], "Mass history against the 2.625 floor (official T/W 2.5 + 5 %) (left) and prototype cost by category (right) (figures/bom/)", "bom")

    # ---- 10 build package
    DS = drawing_set(L.V)
    dwg = [f for f, _ in DS]
    sheet = lambda n: next((png for f, png in DS if re.search(rf"_0{n}_", os.path.basename(f))), None)
    _rv = [re.search(r"RevV" + VPAT + r"_", os.path.basename(f)) for f in dwg]
    rev = f"v{_rv[0].group(1)}" if _rv and _rv[0] else "v19"
    if rev != f"v{L.V}":
        MISSING.append(f"Drawings for CAD revision v{L.V}")
    pk = {
        "Final CAD assembly": ["Yes", f"cad/cyclorotor_v{L.V.tag}.dwg, .stp, .SAT; parametric source cyclorotor_v{L.V.tag}.lsp (project root); {C['csv']}"],
        "Dimensioned drawings for key parts": [f"Yes ({len(dwg)} sheets)", (f"cad/drawings/CycloDrone-M2_RevV{L.V}/: " + "; ".join(re.sub(r"^.*?_0", "0", os.path.basename(x))[:-4] for x in dwg)) if dwg else "cad/drawings/"],
        "Aerodynamic analysis files / scripts / plots": ["Yes", "CFD_results_v18.md, CFD_template_tables.md, CFD_methodology.md, cfd/results/cyclo2d_og_prod/, tools/cfd/, figures/cfd_v18/, design_margin_study.md, stage1_vs_stage2.md"],
        "Structural analysis files / plots": ["Yes", "FEA_report_v16.md, FEA_report_v19_netload.md, FEA_template_tables.md, tools/fea/, figures/fea_template/"],
        "Kinematic/control model or plots": ["Yes", "kinematics_vectoring_report.md, kinematics_template_tables.md, tools/cyclo/vectoring.py, tools/tests/ (44 tests), figures/workflow/"],
        "Bill of materials": ["Yes", f"{B['file']} (prototype Rs {L.COST}); mass ledger"],
        "Manufacturing and assembly notes": ["Yes", "manufacturing_assembly_plan.md, DFMA_template_tables.md"],
        "Risk register": ["Yes", "risk_register.md (42 risks; 10 critical before mitigation, 0 after)"],
        "Final performance summary": ["Yes", "§1 margins table; §10 readiness table below"],
    }
    fill_split(T[24], T[25], pk)
    fill_rows(T[25], {
        "Predicted thrust >= 10 N?": [f"Predicted yes (CFD): «T» N at «RPM» rpm (+{(float(DP['T_rated_N']) / 10 - 1) * 100:.0f} %); {T_LOW:.2f} N at the low edge (+{(T_LOW / 10 - 1) * 100:.0f} %); 10 N from «RPM10» rpm", "§5.3 outputs table, Figure ⟦fig:thrust⟧; CFD_results_v18.md"],
        "Predicted T/W > 2.5?": [f"Predicted yes (CFD + CAD mass): {TW:.3f} design value ({pctt(TW, 2.5)}); {TW_LOW:.3f} at the lower edge of the uncertainty band ({pctt(TW_LOW, 2.5)}); {M:.1f} g", "design_point.json; design_margin_study.md §9"],
        "Maximum predicted stress acceptable?": ["Predicted yes (FEA): every factor of safety meets its target at «RPM» rpm. Final-geometry FEA: spar 2.28 with the root plug (fatigue 5.05), crank arm ≥ 4.2, crank pin 2.95; scaled: shaft 3.06", "§7.2 results table, FEA_template_tables.md, design_margin_study.md §9.3"],
        "Motor and actuator margins acceptable?": [f"Predicted yes, with one proxy noted: motor {I_H:.1f} A at the high-power edge meets the 0.8 × 41.4 A rule ({I_MH}); {I_C:.1f} A at the design point is {I_MC.lstrip('−')} over the 0.6 × proxy; selected, thermal capability pending test BT-11 (open item; fallback plan in §8). Throttle {DP['motor_throttle_pct']} %; ESC «ESCC» % of rating; belt «BSF0»; actuator 2.1× (max-efficiency basis); bearings L10 10 050 h", "§8; component_selection.md §3c"],
        "Materials and components available?": ["Yes: motor in Indian stock; ESC, gearmotor and «BELTW» mm belt imported in 2–3 weeks; standard bearings local", f"{B['file']}; component_selection.md"],
        "Design can be fabricated within next phase?": [f"Yes: ≈ 45 h of team work plus 5–7 days of outsourced CNC; prototype Rs {L.COST}", "manufacturing_assembly_plan.md; build_test_plan.md"],
    }, start_col=1)
    p = para_starting(d, "Final build-readiness statement")
    last = insert_after(p, [
        "CycloDrone-M2 makes «T» N at «RPM» rpm on wall-resolved CFD, steers its thrust through 360° with one small gearmotor by a geometric rule verified numerically, and carries a structure in which every load-carrying part is predicted to meet its safety target at the rated speed (final-geometry FEA for the spar, crank, pin and modes; scaled FEA for the rest). "
        f"Its predicted thrust-to-weight ratio is {TW:.3f} as the design value and {TW_LOW:.3f} at the lower edge of the modelled uncertainty band, both above the official 2.5, with the mass taken from CAD solids and real parts. Each open item in the table below has a defined test or analysis; the fallback plans show that a path exists but do not close any item.",
        "**Open items and how each is closed** (same list as §1 and the risk register):",
        "**Next phase.** Order the long-lead parts (gearmotor, ESC, motor, belt); make and weigh the first blade; motor heat test (BT-11); spin-rig run-up in 100 rpm steps with offset trim and a 2750 rpm proof run (passing the 2P crossing briefly, governor held off); then thrust-stand tests of thrust against speed and of 360° steering (build_test_plan.md).",
        "**Key drawings** (cad/drawings/CycloDrone-M2_RevV" + str(L.V) + "/; all nine are listed in the §10 package table):",
    ], size=9.5)
    nxt = [q for q in d.paragraphs if q.text.startswith("Next phase.")]
    if nxt:
        new_table_before(d, nxt[0], ["Open item", "Status now", "How it closes"], OPEN, [1.6, 2.5, 2.4], size=8)
        risks = (md_table(os.path.join(RES, "risk_register.md"), "Existing risks") or []) + (md_table(os.path.join(RES, "risk_register.md"), "New risks") or [])
        def _score(c):
            m_ = re.search(r"=\s*\**(\d+)", c or "")
            return int(m_.group(1)) if m_ else 0
        def _short(t, n=170):
            t = re.sub(r"\s*•\s*", " ", t.replace("<br>", " ")).strip(" ;")
            if len(t) <= n:
                return t
            cut = t[:n]
            k = max(cut.rfind(". "), cut.rfind("; "))
            return (cut[:k] if k > 60 else cut.rsplit(" ", 1)[0]) + " …"
        rk = [r for r in risks if len(r) >= 9 and re.match(r"R\d+", r[0])]
        rk.sort(key=lambda r: (-_score(r[6]), -_score(r[4])))
        if rk:
            insert_before(nxt[0], [f"**Top {min(8, len(rk))} risks by residual score** (risk_register.md: {len(rk)} risks; L × S = likelihood × severity):"], size=9.5)
            new_table_before(d, nxt[0], ["ID", "Risk", "Before → residual L×S", "Mitigation", "Status"],
                             [[r[0], _short(r[2], 110), f"{_short(r[4], 20)} → {_short(r[6], 20)}", _short(r[5], 150), _short(r[8], 120)] for r in rk[:8]],
                             [0.4, 1.6, 0.8, 2.0, 1.7], size=7.5)
        bt = md_table(os.path.join(RES, "build_test_plan.md"), "Phased build and test sequence") or []
        bt = [r for r in bt if len(r) >= 5 and "BT" in r[1]]
        if bt:
            insert_before(nxt[0], ["**Build and test plan** (build_test_plan.md §3; each test has a pass criterion before the next gate):"], size=9.5)
            new_table_before(d, nxt[0], ["Phase (weeks)", "Test", "Purpose", "Pass criterion / gate"],
                             [[r[0], r[1], _short(r[2], 140), _short(r[4], 170)] for r in bt],
                             [0.8, 0.6, 2.4, 2.7], size=7.5)
            insert_before(nxt[0], [""], size=4)
    env = envelope(L.V)
    if sheet(1):
        last = pics_after(last, [(sheet(1), 6.5)], f"Drawing 01, general arrangement: section through the axis and the motor, mid-span section, envelope {env} mm", "dwg1")
        last = pics_after(last, [(sheet(6), 5.3)], "Drawing 06, turntable with the slotted aluminium insert (offset 10–16 mm); sheets 02–05, 07 and 08 are in the drawing set", "dwg2")
        last = pics_after(last, [(sheet(8), 5.3)], "Drawing 08, bearing cartridge: bearings «SPAN» mm apart", "dwg3")
        pics_after(last, [(sheet(9), 6.5)], "Drawing 09, parts list", "dwg4")

    # ---- 11 references, tools, appendices, declaration
    t26 = md_table(TRACE, "(b) References") or []
    extra = [
        ["Team VAYU CRAFT (TM-68617291604), CycloDrone-M1 Stage 1 report, 27 Sep 2026", "Supplementary folder 01_report/", "Stage 1 baseline (Section 2)"],
        ["OpenFOAM Foundation v14", "https://openfoam.org", "CFD solver"],
        ["Dhondt, G., CalculiX CrunchiX 2.23", "http://www.calculix.de", "FEA solver (static, modal, gyroscopic modes)"],
        ["Geuzaine, C., Remacle, J.-F., Gmsh, Int. J. Numer. Meth. Eng. 79(11), 2009", "doi:10.1002/nme.2579", "CFD and FEA meshing"],
        ["Migliore, P. G., Wolfe, W. P., Flow curvature effects on Darrieus turbines, 1980", "doi:10.2172/5049529", "Scope of the rotor model (flow curvature)"],
    ]
    rows = [r[:4] for r in t26] + [[str(len(t26) + i + 1)] + e for i, e in enumerate(extra)]
    REFX = {"2D → 3D power factor 1.03–1.20 applied to the CFD": "Closed/open-end 2D→3D ratios (k_T 0.95–1.07, k_P 1.03–1.67) → design band k_T 0.90–1.00, k_P 1.15–1.55",
            "9 mm 2MGT belt rating: SF 1.95 rated, 1.43 at the e = 15 point": "12 mm 2MGT, 16T (p. 17): 0.2157 N·m at 13 695 rpm × 2.32 width × 1.00 length = 0.500 N·m; belt SF 1.96 / 1.57 (component_selection.md §3c)",
            "Motor selection: 78.6 g, 6S; 12 A / 300 W / 9962 rpm test point vs our 0.218 N·m at 10 305 rpm": "Motor selection: 78.6 g listed, 6S; 41.4 A (10 s) rating vs our 0.255 N·m (0.317 N·m high-power edge) at 13 695 rpm"}
    for r in rows:
        for k_, v_ in REFX.items():
            r[-1] = r[-1].replace(k_, v_)
        if "SKF 61802" in r[1]:
            r[1] = "SKF 61804-2RS1 deep-groove ball bearing, C 4.03 kN, C0 2.32 kN (SKF catalogue 17000, pp. 268–269); igus iglidur J; NSK 6800DD; ISO 281"
            r[-1] = "Main bearings: L10 10 050 h at the peak load, s0 5.01 (component_selection.md §5.5)"
    fill_grid(T[26], rows)
    if EVIDENCE_URL:
        _ap = docx.text.paragraph.Paragraph(T[26]._tbl.getnext(), T[26]._parent)
        insert_before(_ap, [""])
        evidence_link_par(docx.text.paragraph.Paragraph(_ap._p.getprevious(), T[26]._parent), EVIDENCE_URL)
    fill_grid(T[27], [
        ["AutoCAD Mechanical 2027 + AutoLISP", "Parametric 3D CAD, mass, clearance sweeps, STEP export, drawings", f"The whole model ({C['SOLIDS']} solids) is generated by a script through a local bridge", f"Rebuilt from scratch in a fresh AutoCAD start; parameter and material audits clean; no collisions in any sweep; pitch range equal to the independent Python solver; mass {M:.1f} g from the solids"],
        ["OpenFOAM v14", "2D unsteady CFD of the four-blade rotor", "Three screening cases (10 turns each) and the wall-resolved production case", "Per-turn convergence < 1 % (production 0.04 %); exact pitch tables; re-processing reproduces 8.40 N; agreement with the calibrated model"],
        ["Gmsh 4.15", "CFD and FEA meshes", "Scripted", "Screening mesh: non-orthogonality 34°, skewness 0.52; production O-grid: 59.2° / 2.02, checkMesh OK, y+ 1.0–1.3"],
        ["CalculiX 2.23", "Beam and solid FEA; rotor modes", "Scripted decks (tools/fea)", "Beam deflection vs hand formula 0.3 %; force balance 2 %"],
        ["Python 3.13 (numpy, scipy, matplotlib, pytest)", "Rotor model, kinematics, sizing, loads, bearing and belt checks, figures", "Core of the analysis chain", "python -m pytest tools/tests: 44 passed (12 Nov 2026); kinematics equals the CAD solver to 2 × 10⁻¹⁵ rad and published data to ±0.4°"],
        ["Claude Code (Anthropic AI assistant)", "Wrote and ran scripts, ran the solvers, searched literature and catalogues, drafted documents and this report", "Extensive, under team direction", "All checks in the rows above; every report number is traced to its source file in the evidence matrix (Appendix C); a cross-document consistency log was kept"],
    ])
    decl = [q for q in d.paragraphs if q.text.strip() == "Design Integrity Declaration"][0]
    supp = [
        "All proof-of-concept evidence is supplied as one folder, VAYU_CRAFT_TM-68617291604_Stage2/:",
        "00_README.md — index, versions, how to re-run every result",
        "01_report/ — this report (.docx, .pdf), the long-form report and the Stage 1 report",
        f"02_cad/ — cyclorotor_v{L.V.tag}.stp/.dwg/.SAT, parametric source, mass breakdown, CAD figures",
        f"03_drawings/ — {len(dwg)} dimensioned PDF sheets",
        "04_aero/ — CFD method and results, OpenFOAM case files, tools/cfd, rotor model (tools/cyclo), plots",
        "05_structures/ — FEA reports and tables, tools/fea scripts, solver input decks, Campbell data, stress plots",
        "06_kinematics_control/ — kinematics report and tables, solver code, 44 automated tests, plots",
        "07_components/ — component selection, catalogue, datasheet links",
        "08_bom_manufacturing/ — bill of materials, mass ledger, manufacturing and DFMA tables",
        "09_risk_and_test/ — risk register, build-and-test plan, figures",
        "10_references/ — reference list and BibTeX (links only)",
        "11_ai_use_statement.md — what the AI tools did and which checks were run",
    ]
    insert_before(decl, ["Supplementary Files (Appendix A)"], style=decl.style)
    insert_before(decl, supp[:1], size=9.5)
    insert_before(decl, supp[1:], size=9)
    # Appendix B glossary
    gl = [
        ("Cyclorotor", "A rotor whose blades run parallel to a horizontal axis, like a paddle wheel; changing each blade's angle during the turn makes thrust."),
        ("Cyclic pitch", "The blade angle changes once per turn; here from +45.7° to −27.1°."),
        ("Four-bar linkage", "Crank, rod, pin and blade pivot; it turns the offset of one pin into the blade pitch cycle."),
        ("Eccentric pin / offset (e)", "The pin all rods meet at, set 14 mm off the rotor axis; its offset sets the pitch amplitude."),
        ("Turntable angle (ε) and φ₀", "Turning the pin about the axis by ε turns the thrust by ε; φ₀ is the small fixed offset between the two."),
        ("1P, 2P, 4P", "Excitation once, twice or four times per turn; 4P is the blade-passing frequency of a four-blade rotor."),
        ("Campbell diagram", "Plot of vibration modes against speed, used to keep modes away from 1P/2P/4P."),
        ("CFD, URANS", "Computational fluid dynamics; unsteady Reynolds-averaged Navier–Stokes, the time-accurate flow solution used here."),
        ("3D factor (k_T)", "Ratio of 3D to 2D thrust; corrects a 2D section result for the finite blade span."),
        ("LOM-1", "Our calibrated low-order rotor model (momentum + blade element), within ±5 % of two measured rotors."),
        ("FM (figure of merit)", "Hover efficiency: ideal power ÷ actual power."),
        ("FEA, von Mises", "Finite-element analysis; von Mises is the combined stress compared with the material strength."),
        ("FOS", "Factor of safety: strength ÷ stress."),
        ("Goodman, Tsai–Wu", "Fatigue rule for metals; strength rule for composites."),
        ("L10, s0", "Bearing life reached by 90 % of bearings; static load safety factor."),
        ("T/W", "Thrust ÷ module weight; must exceed 2.5."),
        ("CFRP, PA-CF", "Carbon-fibre reinforced plastic; carbon-filled nylon for 3D printing."),
        ("Sandwich panel", "Two thin CFRP skins on a light foam core: stiff and light."),
        ("Evidence tags", "[CAD] CAD model · [CFD] our CFD · [FEA] our FEA · [CALC] our calculation · [M] maker datasheet · [FT] paper read in full · [HYP] assumed value."),
    ]
    insert_before(decl, ["Glossary (Appendix B)"], style=decl.style)
    for term, mean in gl:
        insert_before(decl, [f"**{term}:** {mean}"], size=9)
    ev_path = os.path.join(ROOT, "docs", "report", "evidence_matrix.md")
    blocks = evidence_rows(ev_path, L.V)
    if blocks:
        insert_before(decl, ["Evidence Matrix (Appendix C)"], style=decl.style)
        insert_before(decl, ["Each key number in this report, the file that holds it, the command that reproduces it and the result of re-running it. "
                             "All light checks are re-run by one script, python docs/report/evidence_repro.py (about 1 minute), last on 12 Nov 2026 with Python 3.13.14."], size=9)
        if EVIDENCE_URL:
            insert_before(decl, [""])
            evidence_link_par(docx.text.paragraph.Paragraph(decl._p.getprevious(), decl._parent), EVIDENCE_URL, 9)
        for title, head, rows in blocks:
            if not rows:
                continue
            title = re.sub(r"^(\d+)\.(\d+)\s*", lambda m_: f"C.{int(m_.group(2)) + 1} ", title)
            title = re.sub(r"^2\.\s*", "C.8 ", title)
            insert_before(decl, [f"**{title}**"], size=9)
            docx.text.paragraph.Paragraph(decl._p.getprevious(), decl._parent).paragraph_format.keep_with_next = True
            if len(head) >= 7:      # ID | Claim | Method | Report fig | Source | Reproduce | Reproduced
                data = [[r[0], r[1], f"{r[4]}; {r[5]}", r[6]] for r in rows if len(r) >= 7]
                new_table_before(d, decl, ["ID", "Claim", "Source file and command", "Re-run result"], data, [0.4, 2.2, 2.1, 1.8])
            else:                   # verification summary: Check | Compared | Result | Evidence | Status
                n = min(len(head), 5)
                data = [r[:n] for r in rows if len(r) >= n]
                wid = {5: [1.0, 1.45, 1.65, 1.15, 1.25], 4: [1.2, 2.2, 1.7, 1.4], 3: [1.5, 2.8, 2.2]}.get(n, [6.5 / n] * n)
                new_table_before(d, decl, head[:n], data, wid)
            insert_before(decl, [""], size=4)
    else:
        MISSING.append("Evidence matrix appendix (docs/report/evidence_matrix.md)")
    # appendices go after the declaration and the rubric
    from docx.oxml.ns import qn as _q
    _b = d.element.body
    _start = next(e for e in _b if e.tag == _q("w:p") and "".join(x.text or "" for x in e.iter(_q("w:t"))).strip() == "Supplementary Files (Appendix A)")
    _move, e = [], _start
    while e is not None and e is not decl._p:
        _move.append(e); e = e.getnext()
    _sect = _b.find(_q("w:sectPr"))
    for e in _move:
        _sect.addprevious(e)
    fill_rows(T[28], {"Team ID": [TID], "Team Leader Signature": ["[[FILL: signature of the team leader]]"], "Date": ["[[FILL: date]]"]})

    # ---- contents, page numbers, layout
    add_toc(d, para_starting(d, "Executive Design Summary"))
    continuous_sections(d)
    add_page_numbers(d)
    WID = {3: [1.55, 2.25, 0.45, 2.25], 4: [1.55, 2.25, 0.45, 2.25], 5: [1.2, 1.15, 1.35, 0.75, 2.05], 6: [1.2, 1.15, 1.35, 0.75, 2.05],
           7: [1.5, 0.95, 2.35, 1.7], 8: [1.5, 1.6, 1.85, 1.55], 9: [1.35, 1.2, 1.4, 1.7, 0.85], 13: [0.6, 0.6, 1.3, 1.2, 1.2, 1.6],
           15: [1.55, 0.85, 0.55, 3.55], 16: [1.5, 1.65, 1.85, 1.5], 18: [1.0, 1.15, 1.15, 0.95, 0.75, 1.5], 19: [1.0, 1.15, 1.15, 0.95, 0.75, 1.5],
           20: [1.1, 1.65, 0.75, 0.5, 2.5], 22: [1.1, 0.8, 1.8, 1.4, 1.4], 23: [1.1, 0.8, 1.8, 1.4, 1.4], 24: [1.9, 1.3, 3.3], 25: [1.9, 1.3, 3.3],
           26: [0.45, 2.15, 1.85, 2.05], 27: [1.15, 1.35, 1.65, 2.35], 10: [1.2, 1.5, 1.2, 1.2, 1.4], 12: [1.45, 5.05], 14: [1.45, 5.05], 17: [1.6, 4.9]}
    for i, w in WID.items():
        set_widths(T[i], w)
    # header-only stub tables (template split a header from its body): move the header row into the body table
    from docx.oxml.ns import qn as _qs
    for t_ in list(d.tables):
        if len(t_.rows) != 1:
            continue
        e_, gap = t_._tbl.getnext(), []
        while e_ is not None and e_.tag == _qs("w:p") and not "".join(x.text or "" for x in e_.iter(_qs("w:t"))).strip() and len(gap) < 3:
            gap.append(e_); e_ = e_.getnext()
        if e_ is not None and e_.tag == _qs("w:tbl"):
            first_tr = e_.find(_qs("w:tr"))
            first_tr.addprevious(copy.deepcopy(t_.rows[0]._tr))
            for g in gap:
                g.getparent().remove(g)
            t_._tbl.getparent().remove(t_._tbl)
    HEADS = {"Particular", "Section", "Parameter", "Requirement / check", "Item", "Stage 1 Assumption", "Open Question from Stage 1",
             "Requirement / Target", "Case", "Output", "Control / Kinematic Input", "Component", "Required Item", "No.", "No",
             "Tool", "ID", "Check", "Criterion", "Sub-domain"}
    first = [t.rows[0].cells[0].text.strip() for t in d.tables]
    hdr = {i for i, f in enumerate(first) if f in HEADS}                      # header rows found by their text, not by position
    keep = {i for i in hdr if len(d.tables[i].rows) <= 2}                    # header-only stubs stay with the table that follows
    table_flow(d, header_tables=hdr, keep_tables=keep)
    keep_headings(d)
    # empty spacer paragraphs break keep-with-next chains: glue them after headings and header-only stub tables,
    # and in front of a table that follows a heading
    from docx.oxml.ns import qn as _qn
    stub_tbls = {d.tables[i]._tbl for i in keep}
    def _empty(e):
        return e is not None and e.tag == _qn("w:p") and not "".join(x.text or "" for x in e.iter(_qn("w:t"))).strip() and e.find(".//" + _qn("w:drawing")) is None
    def _heading(e):
        st = e.find(_qn("w:pPr") + "/" + _qn("w:pStyle")) if e is not None and e.tag == _qn("w:p") else None
        return st is not None and st.get(_qn("w:val"), "").lower().startswith(("heading", "title"))
    for e in list(d.element.body):
        if _empty(e) and (_heading(e.getprevious()) or e.getprevious() in stub_tbls or e.getprevious() is not None and e.getprevious().tag == _qn("w:p") and _heading(e.getprevious().getprevious())):
            docx.text.paragraph.Paragraph(e, None).paragraph_format.keep_with_next = True
        if e.tag == _qn("w:p") and not _empty(e) and _heading(e.getprevious().getprevious() if e.getprevious() is not None else None) and _empty(e.getprevious()):
            nx = e.getnext()
            if _empty(nx) and nx.getnext() is not None and nx.getnext().tag == _qn("w:tbl"):
                for q in (e, nx):
                    docx.text.paragraph.Paragraph(q, None).paragraph_format.keep_with_next = True
    for t_ in d.tables:                       # explicit table width = sum of the grid (renders the same in Word and LibreOffice)
        grid = t_._tbl.find(_qs("w:tblGrid"))
        if grid is None:
            continue
        tot = sum(int(g.get(_qs("w:w"), "0")) for g in grid.findall(_qs("w:gridCol")))
        if tot <= 0:
            continue
        tblPr = t_._tbl.tblPr
        tw = tblPr.find(_qs("w:tblW"))
        if tw is None:
            tw = docx.oxml.OxmlElement("w:tblW"); tblPr.append(tw)
        tw.set(_qs("w:w"), str(tot)); tw.set(_qs("w:type"), "dxa")
    resolve_refs(d)
    hits = scan_banned(d)
    for k, v in hits.items():
        if k not in ("[[",) or any("[[date]]" not in x for x in v):
            print("WORD CHECK", repr(k), len(v), v[:2])
    d.save(OUT)
    with open(os.path.join(ROOT, "docs", "report", "template_pending.md"), "w", encoding="utf-8") as fh:
        fh.write("# Still to come for Stage2_CycloProp_Report.docx (never shown in the report)\n\nRe-run `python docs/report/fill_template.py && python docs/report/export_pdf_word.py` when an item lands.\n\n")
        for x in dict.fromkeys(m for m in MISSING if m):
            fh.write(f"- {x}\n")
    print(f"saved {OUT}; CAD v{L.V} {M:.1f} g T/W {TW:.3f}; cost Rs {L.COST}; figures {FIGN[0]}")


if __name__ == "__main__":
    main()
