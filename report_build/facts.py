"""Every number quoted in the fresh Stage 2 report, with its source (DESIGN.md section 6).

Rules:
- thrust, T/W and margins are rounded down; mass, power, current and rpm up or outward (as values_v21_2.py);
- mass basis = v21.2 expected build + the three adopted fixes (DESIGN 12b):
  531.104 + 1.92 (2.0 mm rods) + 2.95 (equal crank pins) - 2.02 (balance masses dropped) g;
- air density 1.20 kg/m3 (the CFD density).
Use v(key) for the number and t(key) for the text as it must appear in the report.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

G0 = 9.80665
RHO = 1.20


@dataclass(frozen=True)
class Fact:
    key: str
    value: float | str
    unit: str
    text: str
    source: str


FACTS: dict[str, Fact] = {}

dn = lambda x, d=3: math.floor(x * 10 ** d + 1e-9) / 10 ** d  # noqa: E731  (round down)
up = lambda x, d=1: math.ceil(x * 10 ** d - 1e-9) / 10 ** d  # noqa: E731  (round up)

S_VAL = "report_v21_2/values_v21_2.py (U_T 4.86 %), output values_out_486.txt"
S_FIX = "cad/v21_2/checks/fixes_2026_11_25.py section 4; CHANGES.md section 9"
S_CHG = "cad/v21_2/CHANGES.md"
S_CFD = "tools/cfd/post_forces.py (corrected power, 22 Nov) on cfd/results/<case>"
S_UNC = "docs/research/CFD_results_v18.md section 4; cfd/og_checks/compare_runs.py"
S_BAND = "docs/research/CFD_results_v18.md section 5 (2D to 3D band, an assumption)"
S_AUD = "audit_2026-11-22/CycloProp_Stage2_Audit.md section 2"
S_GEO = "tools/cyclo/vectoring.py V18 (= cyclorotor_v21_1.lsp); BOM_v21_1.csv"
S_S1 = "docs/research/stage1_vs_stage2.md section 0 (Stage 1 report, 27 Sep 2026)"


def _add(key, value, unit="", fmt="{}", source=""):
    text = fmt.format(value) if not isinstance(value, str) else value
    if text.startswith("-"):
        text = "\u2212" + text[1:]                     # typographic minus sign
    if unit:
        text = f"{text}{unit}" if unit.startswith(("°", "×")) else f"{text} {unit}"
    FACTS[key] = Fact(key, value, unit, text, source)


def v(key: str) -> float:
    return float(FACTS[key].value)


def t(key: str) -> str:
    return FACTS[key].text


# ------------------------------------------------------------------ geometry and operating point
for k, val, u, f in [("N_blades", 4, "", "{}"), ("R_mm", 110, "mm", "{}"), ("D_pivot_mm", 220, "mm", "{}"),
                     ("D_sweep_mm", 284, "mm", "{}"), ("chord_mm", 70, "mm", "{}"), ("span_mm", 250, "mm", "{}"),
                     ("crank_mm", 25.0, "mm", "{:.0f}"), ("rod_mm", 115.08, "mm", "{:.2f}"),
                     ("e_eff_mm", 14.0, "mm", "{:.1f}"), ("pitch_top", 45.70, "°", "+{:.1f}"),
                     ("pitch_bot", -27.13, "°", "{:.1f}"), ("pivot_pct", 25, "% chord", "{}"),
                     ("slot_min_mm", 10, "mm", "{}"), ("slot_max_mm", 16, "mm", "{}"),
                     ("preset_mm", 12.4, "mm", "{:.1f}")]:
    _add(k, val, u, f, S_GEO)
_add("airfoil", "NACA 0015 (blunt trailing edge)", source=S_GEO)
_add("preset_audit", "11.5-12.1 mm", source=S_AUD + " (C12, estimate with corrected loads)")
_add("solidity", 4 * 0.070 / (2 * math.pi * 0.110), "", "{:.3f}", "sigma = N c / (2 pi R)")
_add("c_over_R", 0.070 / 0.110, "", "{:.2f}", "c / R")
_add("rpm_set", 2495, "rpm", "{}", S_CHG + " section 3, fix 1")
_add("rpm_band", "2495 ± 10 rpm", source=S_CHG + " section 3, fix 1")
_add("rpm_low", 2485, "rpm", "{}", S_CHG + " section 3, fix 1")
_add("rpm_top", 2505, "rpm", "{}", S_CHG + " section 3, fix 1")
_add("rpm_watchdog", 2515, "rpm", "{}", S_CHG + " section 3, fix 1")
_add("trim_gate", "14.0-14.4 mm", source=S_CHG + " section 3, fix 2")
_add("trim_pitch_top", "+45.7° to +47.3°", source=S_CHG + " section 3, fix 2")
_add("rpm_motor_ratio", 5.5, "", "{:.1f}", "BOM_v21_1.csv rows 9, 21 (16T / 88T 2MGT)")

# ------------------------------------------------------------------ thrust (values_v21_2.py method)
U_old, U_new = 0.0502178, 0.0486
Tc80, Tl80, Th80 = 14.55, 13.09, 16.10                     # design_point.json, 2480 rpm (v21.1)
Tl_n = Tl80 * (1 - U_new) / (1 - U_old)
Th_n = Th80 * (1 + U_new) / (1 + U_old)
K_TRIM = 0.9984


def thrust(n: float, trim: bool = True) -> tuple[float, float, float]:
    """3D thrust central / low edge / high edge [N] at rotor speed n [rpm] (values_v21_2.py T())."""
    k = K_TRIM if trim else 1.0
    s = (n / 2480.0) ** 2
    return Tc80 * s * k, Tl_n * s * k, Th_n * s * k


Tc, Tl, Th = thrust(2485)
_add("T_2485_c", dn(Tc, 2), "N", "{:.2f}", S_VAL)
_add("T_2485_low", dn(Tl, 2), "N", "{:.2f}", S_VAL)
_add("T_2485_high", dn(Th, 2), "N", "{:.2f}", S_VAL)
c2, l2, h2 = thrust(2495, trim=False)
_add("T_2495_c", dn(c2, 2), "N", "{:.2f}", S_VAL)
_add("T_2495_low", dn(l2, 2), "N", "{:.2f}", S_VAL)
_add("rpm_10N", "1977-2190 rpm", source=S_VAL)
_add("over_10N_c", dn(100 * (Tc / 10 - 1), 1), "%", "{:.1f}", S_VAL)
_add("over_10N_low", dn(100 * (Tl / 10 - 1), 1), "%", "{:.1f}", S_VAL)

# ------------------------------------------------------------------ mass and T/W
M_V212 = 531.104
D_RODS, D_PINS, D_BAL = 1.92, 2.95, -2.02
m = M_V212 + D_RODS + D_PINS + D_BAL
W = m / 1000 * G0
_add("mass_v212_g", M_V212, "g", "{:.1f}", S_CHG + " section 1 (531.1 g expected build)")
_add("mass_spec_g", 516.6, "g", "{:.1f}", S_CHG + " section 1 (as specified)")
_add("mass_cad_g", 518.6, "g", "{:.1f}", "cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv")
_add("mass_likely_g", 14.5, "g", "{:.1f}", S_CHG + " section 1 (estimated build items)")
_add("d_rods_g", D_RODS, "g", "+{:.2f}", S_FIX)
_add("d_pins_g", D_PINS, "g", "+{:.2f}", S_FIX)
_add("d_bal_g", D_BAL, "g", "{:.2f}", S_FIX)
_add("mass_build_g", m, "g", "{:.1f}", S_FIX)
tw_c, tw_l = Tc / W, Tl / W
_add("tw_central", dn(tw_c), "", "{:.3f}", S_VAL + " with mass_build_g")
_add("tw_low", dn(tw_l), "", "{:.3f}", S_VAL + " with mass_build_g")
_add("tw_margin_c", dn(100 * (tw_c / 2.5 - 1), 1), "%", "+{:.1f}", "T/W / 2.5 - 1")
_add("tw_margin_low", dn(100 * (tw_l / 2.5 - 1), 1), "%", "+{:.1f}", "T/W / 2.5 - 1")
m_lim = Tl / 2.5 / G0 * 1000
_add("mass_limit_g", dn(m_lim, 1), "g", "{:.1f}", "low-edge thrust / (2.5 g)")
_add("mass_spare_g", dn(m_lim - m, 1), "g", "{:.1f}", "mass_limit - mass_build")
hot = 101325 / (287.05 * 303.15) / 1.2
_add("tw_low_30C", dn(tw_l * hot), "", "{:.3f}", "low edge x rho(30 °C) / 1.20")
t_lim = 101325 / (287.05 * 1.2 * 2.5 * W / Tl) - 273.15
_add("air_limit_C", math.floor(t_lim * 10) / 10, "°C", "{:.1f}", "air temperature at which the low edge reaches 2.5")
_add("tw_low_2400", dn(Tl_n * (2400 / 2480) ** 2 * K_TRIM / W), "", "{:.3f}", "2400 rpm speed cap, low edge")
_add("rpm_for_25_low", math.ceil(2485 * math.sqrt(2.5 / tw_l)), "rpm", "{}", "rpm for T/W 2.5 at the low edge")
mv = m + 35.2
_add("tw_v3115_c", dn(Tc / (mv / 1000 * G0)), "", "{:.3f}", S_VAL + " (+35.2 g, audit A06-004)")
_add("tw_v3115_low", dn(Tl / (mv / 1000 * G0)), "", "{:.3f}", S_VAL + " (+35.2 g, audit A06-004)")
_add("kT_needed", 0.9 * 2.5 * W / Tl, "", "{:.3f}", "k_T needed for 2.5 at the low edge")
_add("tw_team", 2.625, "", "{:.3f}", "team floor: 2.5 + 5 %")

# ------------------------------------------------------------------ CFD (post_forces.py, corrected power)
for k, val, u, f in [("T2D_2284", 13.01, "N", "{:.2f}"), ("P2D_2284", 210.0, "W", "{:.1f}"),
                     ("P2D_2284_orb", 178.8, "W", "{:.1f}"), ("P2D_2284_pitch", 31.2, "W", "{:.1f}"),
                     ("dir_2284", 80.9, "°", "{:.1f}"), ("tilt_2284", 9.1, "°", "{:.1f}"),
                     ("FM_2D", 0.615, "", "{:.3f}"), ("PL_2D", 0.0620, "N/W", "{:.4f}"),
                     ("T2D_1880", 8.66, "N", "{:.2f}"), ("P2D_1880", 115.1, "W", "{:.1f}"),
                     ("P2D_1880_pitch", 16.5, "W", "{:.1f}"), ("dir_1880", 85.1, "°", "{:.1f}"),
                     ("T_B0", 8.40, "N", "{:.2f}"), ("P_B0", 112.8, "W", "{:.1f}"),
                     ("T_E15", 9.59, "N", "{:.2f}"), ("P_E15", 151.6, "W", "{:.1f}"),
                     ("T_E16", 9.49, "N", "{:.2f}"), ("P_E16", 169.6, "W", "{:.1f}")]:
    _add(k, val, u, f, S_CFD)
_add("L_B0", 115.08, "mm", "{:.2f}", "cfd/results/cyclo2d_nobl/case_meta.txt")
_add("L_E15", 114.65, "mm", "{:.2f}", "cfd/results/cyclo2d_e15/case_meta.txt")
_add("L_E16", 114.30, "mm", "{:.2f}", "cfd/results/cyclo2d_e16/case_meta.txt (vectoring.CFD_2D)")
_add("cells_prod", "248,194", source="cfd/results/cyclo2d_og_prod/case_meta.txt")
_add("cells_medium", "446,224", source=S_UNC + " (log.checkMesh)")
_add("cells_screen", "109 k", source="cfd/results/cyclo2d_e15/case_meta.txt")
_add("yplus", "1.0-1.3", source="docs/research/CFD_results_v18.md section 3.2")
_add("Re_chord", "1.2 × 10⁵", source="U_tip c / nu at 2284 rpm")
_add("Utip_2284", 239.18 * 0.110, "m/s", "{:.1f}", "Omega R")
_add("medium_dT", -0.65, "%", "{:.2f}", S_UNC)
_add("medium_dP", +3.69, "%", "+{:.2f}", S_UNC)
_add("dt_dT", 1.66, "%", "+{:.2f}", S_UNC)
_add("dt_dP", 2.00, "%", "+{:.2f}", S_UNC)
_add("outer_dT", 1.14, "%", "+{:.2f}", S_UNC)
_add("outer_dP", 1.83, "%", "+{:.2f}", S_UNC)
for k, val in [("U_T_stat", 0.47), ("U_T_grid", 4.40), ("U_T_dt", 1.66), ("U_T_outer", 1.14), ("U_T", 4.86),
               ("U_P_stat", 0.79), ("U_P_grid", 24.1), ("U_P_dt", 2.00), ("U_P_outer", 1.83), ("U_P", 24.23)]:
    _add(k, val, "%", "{:.2f}" if val < 10 else "{:.1f}", S_UNC)
_add("U_T_gridonly", "about 12-13.5 %", source=S_UNC + " (inference, not a measurement)")
for k, val in [("kT_low", 0.90), ("kT_c", 0.95), ("kT_high", 1.00), ("kP_low", 1.55), ("kP_c", 1.35), ("kP_high", 1.15)]:
    _add(k, val, "", "{:.2f}", S_BAND)
_add("tare_pct", 10, "%", "{}", S_BAND + " (assumed)")
T3D = 13.01 * 0.95
_add("T3D_2284_c", round(T3D, 1), "N", "{:.1f}", S_BAND + " (12.36 N, quoted 12.4 N as in the source)")
_add("T3D_2284_band", "11.1-13.7 N", source=S_VAL)
_add("FM_3D", 0.615 * 0.95 ** 1.5 / 1.35, "", "{:.2f}", S_AUD + " (FM_2D k_T^1.5 / k_P)")
_add("CT_3D", T3D / (RHO * 2 * 0.110 * 0.250 * (239.18 * 0.110) ** 2), "", "{:.2f}", "T / (rho 2Rb (Omega R)^2)")


def zthrust(T, rpm, R, b, rho=RHO):
    """Non-dimensional thrust Z = T / (0.5 rho (Omega R)^2 2 R b)."""
    om = rpm * 2 * math.pi / 60
    return T / (0.5 * rho * (om * R) ** 2 * 2 * R * b)


_ZSRC = "Z = T / (0.5 rho (Omega R)^2 2 R b) with rho 1.20"
_add("Z_2D_2284", zthrust(13.01, 2284, 0.110, 0.250), "", "{:.2f}", _ZSRC)
_add("Z_3D_2284", zthrust(T3D, 2284, 0.110, 0.250), "", "{:.2f}", _ZSRC)
_add("Z_2D_1880", zthrust(8.66, 1880, 0.110, 0.250), "", "{:.2f}", _ZSRC)
_add("Z_UMD_quad", zthrust(1.91, 1800, 0.0762, 0.15875), "", "{:.2f}",
     "docs/research/aerodynamic_findings.md line 19 (Benedict PhD, measured); " + _ZSRC)
_add("Z_UMD_twin", zthrust(1.47, 2000, 0.0762, 0.1524), "", "{:.2f}",
     "docs/research/aerodynamic_findings.md line 20 (Benedict PhD, measured); " + _ZSRC)

# ------------------------------------------------------------------ power, drive (values_v21_2.py, mass-independent)
P2D, U_P = 210.0, 0.2423
PB = (P2D * 1.15 / 0.9 * (1 - U_P), P2D * 1.35 / 0.9, P2D * 1.55 / 0.9 * (1 + U_P))
KT_MOTOR = 60 / (2 * math.pi * 925)


def drive(n: float):
    """(shaft W, electrical W, motor A, ESC %, belt SF, rotor torque N m) for low/central/high at n rpm."""
    s = (n / 2284) ** 3
    w = n * 5.5 * 2 * math.pi / 60
    out = []
    for P0 in PB:
        P = P0 * s
        I = P / .95 / w / KT_MOTOR + 1.16
        out.append((P, P / .95 / .8, I, 100 * I / 55, 0.5 / (P / .95 / w), P / (n * 2 * math.pi / 60)))
    return out


lo_, ce_, hi_ = drive(2495)
_add("shaft_2284_c", PB[1], "W", "{:.0f}", S_VAL)
_add("shaft_2495_c", up(ce_[0], 0), "W", "{:.0f}", S_VAL)
_add("shaft_2495_band", f"{math.floor(lo_[0]):.0f}-{up(hi_[0], 0):.0f} W", source=S_VAL)
_add("shaft_2495_high", up(hi_[0], 0), "W", "{:.0f}", S_VAL)
_add("elec_2495_c", up(ce_[1], 0), "W", "{:.0f}", S_VAL)
_add("elec_2495_high", up(hi_[1], 0), "W", "{:.0f}", S_VAL)
_add("motor_I_c", up(ce_[2]), "A", "{:.1f}", S_VAL)
_add("motor_I_high", up(hi_[2]), "A", "{:.1f}", S_VAL)
_add("motor_pct_c", round(100 * ce_[2] / 41.4), "%", "{}", S_VAL + " (10-s rating 41.4 A)")
_add("motor_pct_high", round(100 * hi_[2] / 41.4), "%", "{}", S_VAL + " (10-s rating 41.4 A)")
_add("esc_pct_c", round(ce_[3]), "%", "{}", S_VAL + " (55 A ESC)")
_add("esc_pct_high", round(hi_[3]), "%", "{}", S_VAL + " (55 A ESC)")
_add("belt_sf_c", dn(ce_[4], 2), "", "{:.2f}", S_VAL + " (0.500 N m rating at the motor pulley)")
_add("belt_sf_high", dn(hi_[4], 2), "", "{:.2f}", S_VAL + " (0.500 N m rating at the motor pulley)")
_add("torque_c", up(ce_[5], 2), "N·m", "{:.2f}", S_VAL)
_add("torque_high", up(hi_[5], 2), "N·m", "{:.2f}", S_VAL)
_add("motor_rpm", 2495 * 5.5, "rpm", "{:.0f}", "2495 x 5.5")
_add("motor_rating_A", 41.4, "A", "{:.1f}", "T-Motor V2812 KV925 data (10-s rating)")
_add("throttle", "93-96 % at end of pack, 88-91 % nominal, 78-80 % full pack", source=S_AUD + " (C13, estimate)")

# ------------------------------------------------------------------ actuator (option A) and the two fixes
for k, val, u, f in [("act_peak_uniform", 0.353, "N·m", "{:.3f}"), ("act_peak_foam", 0.418, "N·m", "{:.3f}"),
                     ("act_peak_fric", 0.563, "N·m", "{:.3f}"), ("act_mean", 0.154, "N·m", "{:.3f}"),
                     ("act_m_uniform", 1.07, "×", "{:.2f}"), ("act_m_foam", 0.90, "×", "{:.2f}"),
                     ("act_m_fric", 0.67, "×", "{:.2f}"), ("act_gb_uniform", 2.68, "×", "{:.2f}"),
                     ("act_gb_foam", 2.26, "×", "{:.2f}"), ("act_gb_fric", 1.68, "×", "{:.2f}"),
                     ("act_stall_fric", 3.35, "×", "{:.2f}"), ("act_slew_uniform", 91, "°/s", "{}"),
                     ("act_slew_fric", 79, "°/s", "{}"), ("act_step", 0.94, "s", "{:.2f}"),
                     ("rod_comp_N", 47.6, "N", "{:.1f}"), ("rod_sf_20", 3.13, "", "{:.2f}"),
                     ("rod_sf_15", 1.32, "", "{:.2f}"), ("bush_pv", 1.17, "MPa·m/s", "{:.2f}"),
                     ("bush_sf_dry", 1.12, "", "{:.2f}"), ("bush_sf_grease", 2.25, "", "{:.2f}")]:
    _add(k, val, u, f, "cad/v21_2/checks/fixes_2026_11_25.py sections 1-3 (at 2505 rpm)")

# ------------------------------------------------------------------ Stage 1 (history values)
for k, val, u, f in [("S1_T", 11.4, "N", "{:.1f}"), ("S1_rpm", 4000, "rpm", "{}"), ("S1_P", 158.8, "W", "{:.1f}"),
                     ("S1_mass", 239, "g", "{}"), ("S1_TW", 4.87, "", "{:.2f}"), ("S1_blades", 3, "", "{}"),
                     ("S1_D", 150, "mm", "{}"), ("S1_span", 280, "mm", "{}"), ("S1_chord", 50, "mm", "{}")]:
    _add(k, val, u, f, S_S1)
_add("S1_reeval_T", "5.6-5.8 N", source=S_S1 + " (LOM-1 re-evaluation, 2D)")
_add("S1_reeval_TW", "2.4-2.5 or less", source=S_S1 + " (LOM-1 re-evaluation)")

# ------------------------------------------------------------------ structural status (honest, DESIGN 12b)
LIMIT_NEED = math.ceil(1.1 * 2505)   # eccentric limit-speed target: 1.1 x the governed top speed
STRUCT_ROWS = [
    # template columns: component | critical load case | max stress | max deflection | factor (target) | design action
    dict(group="Blade", part="Spar (CFRP tube 8 × 6.4)", case="fatigue: spin + aero at 2490 rpm (FEA run speed)",
         stress="", defl="", fos="2.52 (target ≥ 1.5)",
         status="Meets (audit corrected 5.05 → 2.52); re-check at the 2505 rpm top", source=S_AUD + " H02, M03"),
    dict(group="Blade", part="Spar at the bushing section", case="static", stress="", defl="",
         fos="2.27; about 1.68 at the bushing section, estimate (target ≥ 2)",
         status="Below target at the bushing section; re-run before build", source=S_AUD + " H03"),
    dict(group="Blade", part="Root foam", case="local stress at the model support (2290 rpm)", stress="", defl="",
         fos="0.54 in one coarse layer, not converged (target ≥ 1)", status="Not established; refined root model",
         source=S_AUD + " C10"),
    dict(group="Blade", part="Skin", case="spin + aero", stress="", defl="", fos="not final FEA",
         status="Re-run on the current blade", source=S_AUD + " H03"),
    dict(group="Shaft", part="Main shaft 20 × 17.5", case="peak load", stress="", defl="",
         fos="about 2.1 (1.73-2.34), estimate (target ≥ 2)", status="Marginal; re-run with one load set",
         source=S_AUD + " C12"),
    dict(group="Shaft", part="Main bearings 61804", case="L10 / static", stress="", defl="",
         fos="about 3,900 h / 4.8, estimate (target ≥ 500 h / 1.5)",
         status="Meets (estimate); confirm with the updated load set", source=S_AUD + " C12"),
    dict(group="Shaft", part="Rotor vibration", case="modes against 1P-4P in the speed band", stress="", defl="",
         fos="no valid value (target ≥ 10 % separation)", status="Unknown; rebuild the rotor model and re-run",
         source=S_AUD + " C07"),
    dict(group="Hub", part="Spiders: arms and bosses", case="spin + linkage loads", stress="", defl="",
         fos="arms not checked; bosses not final FEA", status="Re-run before build", source=S_AUD + " H03"),
    dict(group="Frame", part="Plates, motor pad, struts (v20 frame)", case="130 N belt + thrust",
         stress="59 MPa (motor pad)", defl="0.28° pad tilt", fos="not computed", status="Re-run on the v21.1 frame",
         source=S_AUD + " H23"),
    dict(group="Frame", part="Strut feet", case="strut axial load", stress="", defl="", fos="not checked",
         status="Check before build", source=S_AUD + " H03"),
    dict(group="Pitch linkage", part="Crank (7075)", case="Goodman at the edge", stress="", defl="",
         fos="not established: 1.22 with the drawn chamfer, a single point at a singular corner with the load sign "
             "reversed (target ≥ 1.5)", status="Re-run before build", source=S_AUD + " C08"),
    dict(group="Pitch linkage", part="Crank pin", case="Goodman", stress="", defl="",
         fos="not established (2.32 with the chamfer) (target ≥ 1.5)",
         status="Re-run; the pins engage only 2.5 of 4 mm today", source=S_AUD + " C08, H19"),
    dict(group="Pitch linkage", part="Crank-spar bond", case="pitch moment", stress="", defl="", fos="not checked",
         status="Check before build", source=S_AUD + " H03"),
    dict(group="Pitch linkage", part="Rods (2.0 mm QI CFRP)", case="buckling at 47.6 N, pinned ends", stress="", defl="",
         fos="3.13, hand calculation (target ≥ 2)", status="Meets on paper (1.5 mm gave 1.32)",
         source="fixes_2026_11_25.py section 2"),
    dict(group="Pitch linkage", part="Pivot bushings (iglidur X)", case="p·v at 2505 rpm, lower bushing",
         stress="p·v 1.17 MPa·m/s", defl="", fos="1.12 dry, 2.25 greased (target ≥ 1, maker limit)",
         status="Meets greased; wear test on a real CFRP spar", source="fixes_2026_11_25.py section 1"),
    dict(group="Pitch linkage", part="Eccentric pin", case="pin load", stress="", defl="", fos="not final FEA",
         status="Re-run with the Ø4 dowel", source=S_AUD + " H03"),
    dict(group="Pitch linkage", part="Turntable insert (6061)", case="pin load, 4 mm seat", stress="", defl="",
         fos="about 1.3 or lower, estimate (target ≥ 1.5)", status="Re-run before build", source=S_AUD + " H03"),
    dict(group="Pitch linkage", part="Eccentric limit speed", case="+25 % compliance", stress="", defl="",
         fos=f"about 2390-2960 rpm (needs {LIMIT_NEED} rpm = 1.1 × 2505 rpm)", status="Not established",
         source=S_AUD + " C12"),
]

# ------------------------------------------------------------------ level check, non-dimensional thrust Z (rho 1.20 for computed rows)
LEVEL_CHECK = [
    dict(label="This design, 2D CFD", rpm=1880, Z=v("Z_2D_1880"), kind="ours", note="production O-grid, e 14 mm",
         source=S_CFD),
    dict(label="This design, 2D CFD", rpm=2284, Z=v("Z_2D_2284"), kind="ours", note="production O-grid, e 14 mm",
         source=S_CFD),
    dict(label="This design, 3D (k_T 0.95)", rpm=2284, Z=v("Z_3D_2284"), kind="ours3d",
         note="band k_T 0.90-1.00 and U_T", source=S_BAND),
    dict(label="UMD quad rotor (Benedict)", rpm=1800, Z=v("Z_UMD_quad"), kind="measured",
         note="4 blades, ±40°, c/R 0.43", source=FACTS["Z_UMD_quad"].source),
    dict(label="UMD twin rotor (Benedict)", rpm=2000, Z=v("Z_UMD_twin"), kind="measured",
         note="3 blades, ±40°, c/R 0.33; hover weight ÷ 2", source=FACTS["Z_UMD_twin"].source),
]

_low3d, _high3d = 13.01 * 0.90 * (1 - U_new), 13.01 * 1.00 * (1 + U_new)
_add("Z_3D_band", f"{zthrust(_low3d, 2284, 0.110, 0.250):.2f}-{zthrust(_high3d, 2284, 0.110, 0.250):.2f}",
     source=S_BAND + " with U_T")

# ------------------------------------------------------------------ extra quoted values (Task 8)
def _repo():
    """Repository root: report_build/ sits in it (override with the CYCLOPROP_REPO environment variable)."""
    import os as _os
    from pathlib import Path as _P
    return _P(_os.environ.get("CYCLOPROP_REPO") or _P(__file__).resolve().parents[1])


def _kin_facts():
    import sys as _s
    _s.path.insert(0, str(_repo() / "tools"))
    import numpy as _np
    from cyclo import vectoring as _vec
    psi = _np.radians(_np.arange(0, 360, 0.25))
    th = _np.degrees(_vec.pitch(-psi, _vec.GEOM))
    c1, s1 = (2 * _np.mean(th * _np.cos(psi)), 2 * _np.mean(th * _np.sin(psi)))
    tops = {e: float(_np.degrees(_vec.pitch(psi, _vec.GEOM.with_(e=e / 1000))).max()) for e in (10, 16)}
    return float(_np.mean(th)), float(_np.hypot(c1, s1)), tops


_mean, _h1, _tops = _kin_facts()
_add("pitch_mean", _mean, "°", "+{:.1f}", "tools/cyclo/vectoring.py: mean of the e 14 mm schedule over one turn")
_add("pitch_h1", _h1, "°", "{:.1f}", "tools/cyclo/vectoring.py: first-harmonic amplitude of the e 14 mm schedule")
_add("top_e10", _tops[10], "°", "+{:.1f}", "tools/cyclo/vectoring.py, rod 115.08 mm, e 10 mm")
_add("top_e16", _tops[16], "°", "+{:.1f}", "tools/cyclo/vectoring.py, rod 115.08 mm, e 16 mm")
_I = {k: drive(2495)[i] for i, k in enumerate(("low", "c", "high"))}
_add("motor_rule_c", 100 * (0.6 * 41.4 - _I["c"][2]) / (0.6 * 41.4), "%", "{:.1f}", S_VAL + " (team rule 60 % of 41.4 A)")
_add("motor_rule_high", 100 * (0.8 * 41.4 - _I["high"][2]) / (0.8 * 41.4), "%", "{:.1f}", S_VAL + " (team rule 80 %)")
_add("esc_rule_c", 100 * (50 - _I["c"][3]) / 50, "%", "{:.1f}", S_VAL + " (team rule 50 % of 55 A)")
_add("esc_rule_high", 100 * (70 - _I["high"][3]) / 70, "%", "{:.1f}", S_VAL + " (team rule 70 %)")
_add("belt_rule_c", 100 * (dn(_I["c"][4], 2) / 1.5 - 1), "%", "{:+.1f}", S_VAL + " (team rule 1.5 central)")
_add("belt_rule_high", 100 * (dn(_I["high"][4], 2) / 1.4 - 1), "%", "{:+.1f}", S_VAL + " (team rule 1.4 high edge)")
_re_umd = lambda rpm, c: (rpm * 2 * math.pi / 60) * 0.0762 * c / 1.5e-5  # noqa: E731
_add("Re_UMD", f"{_re_umd(2000, 0.0254) / 1e4:.1f}-{_re_umd(1800, 0.0330) / 1e4:.1f} × 10⁴",
     source="U_tip c / nu (nu 1.5e-5) for the UMD twin (c 25.4 mm, 2000 rpm) and quad (c 33.0 mm, 1800 rpm) rotors, "
            "R 76.2 mm; aerodynamic_findings.md lines 19-20")
_add("cost_proto", "about Rs 85,400", source=S_AUD + " row 371 (BOM v21.1, four prices re-checked; provisional)")
_add("tests_count", 73, "", "{}", S_AUD + " (automated tests: 54 + 19 new, all passing)")
_add("cad_solids", 84, "", "{}", S_CHG + " section 5 (v21.1 solids plus the spacer)")
_add("schedule_weeks", 17, "weeks", "{}", "docs/research/build_test_plan.md (17 weeks from T0)")


# ------------------------------------------------------------------ values added while checking the text (Task 9)
_add("T_2485_band", f"{dn(Tl, 2):.2f}-{dn(Th, 2):.2f} N", source=S_VAL)
_add("mass_build_kg", f"{m / 1000:.3f}", source=S_FIX)
_add("act_slew_band", "79-91°/s", source="cad/v21_2/checks/fixes_2026_11_25.py section 3 (at 2505 rpm)")


def _extra_facts():
    import sys as _s
    import numpy as _np
    _s.path.insert(0, str(_repo() / "tools"))
    from cyclo import vectoring as _vec
    psi = _np.radians(_np.arange(0, 360, 0.1))
    top = lambda e: float(_np.degrees(_vec.pitch(psi, _vec.GEOM.with_(e=e / 1000))).max())  # noqa: E731
    slope = top(14.5) - top(13.5)
    lom = [_vec.lom1(_vec.GEOM, 1880.0, c) for c in ("optimistic", "conservative")]
    from pathlib import Path as _P
    d = _np.genfromtxt(_P(__file__).parent / "data/forces/og_prod_blades.csv", delimiter=",", names=True)
    w = d[d["t"] >= d["t"].max() - 2 * 60 / 2284]
    means = [float(w[f"Fx{i}"].mean()) for i in range(1, 5)]
    peaks = [float(w[f"Fx{i}"].max()) for i in range(1, 5)]
    return slope, lom, means, peaks


_slope, _lom, _bmeans, _bpeaks = _extra_facts()
_add("pitch_slope", f"+{_slope:.1f}° per mm", source="tools/cyclo/vectoring.py: top pitch at e 14.5 minus e 13.5 mm, rod 115.08 mm")
_add("lom1_T_1880", f"{min(o['T'] for o in _lom):.2f}-{max(o['T'] for o in _lom):.2f} N",
     source="tools/cyclo/vectoring.lom1(GEOM, 1880 rpm), drag calibrations 'optimistic' and 'conservative'")
_add("lom1_P_1880", f"{min(o['P_aero'] for o in _lom):.0f}-{max(o['P_aero'] for o in _lom):.0f} W",
     source="tools/cyclo/vectoring.lom1(GEOM, 1880 rpm), aerodynamic power, two drag calibrations")
_add("blade_spread", math.ceil(100 * (max(_bmeans) - min(_bmeans)) / (sum(_bmeans) / 4)), "%", "{}",
     source="data/forces/og_prod_blades.csv, last two turns: (max - min) / mean of the four blade-mean forces, rounded up")
_add("blade_peak", f"about {math.floor(min(_bpeaks)):.0f} N", source="data/forces/og_prod_blades.csv, last two turns: "
     "peak force along the thrust axis of each blade, 17.15-17.55 N")


# ------------------------------------------------------------------ catalogue and document values traced 25 Nov (source-trace pass)
S_BOM = "docs/research/BOM_v21_1.csv"
_add("m_motor_g", 78.6, "g", "{:.1f}", S_BOM + " row 20 (with 250 mm leads; CAD row 76.0 g after trimming)")
_add("m_esc_g", 5.7, "g", "{:.1f}", S_BOM + " row 43 (4.7 g + 1.0 g capacitor)")
_add("m_act_g", 11, "g", "{}", S_AUD + " H16 (Pololu published mass)")
_add("m_brg_g", 36.0, "g", "{:.1f}", S_BOM + " rows 18, 44 (pair)")
_add("m_ctrl_g", 3, "g", "{}", "docs/research/component_selection.md lines 18, 399 (off-module)")
_add("m_hall_g", 1, "g", "{}", S_BOM + " row 35")
_add("m_wiring_g", 6, "g", "{}", S_BOM + " row 32")
_add("m_elec_kg", f"{(5.7 + 11 + 1 + 6) / 1000:.3f}", source="ESC + gearmotor + hall sensor + wiring")
_add("blade_mass_tol", "±0.02 g", source="docs/research/manufacturing_assembly_plan.md line 55")
_add("mass_corr_g", "−2.04 g", source=S_CHG + " lines 127-132 (audit density corrections)")
_add("d_drive_pkg_g", "about 40-45 g", source=S_CHG + " lines 113, 185 (V3115 + larger ESC + 12 mm belt); "
     "design_margin_study.md line 262 (+45.4 g)")
_add("fea_belt_N", 130, "N", "{}", "docs/research/FEA_template_tables.md lines 184, 200 (belt pull)")
_add("fea_net_N", 60, "N", "{}", "docs/research/FEA_template_tables.md lines 182, 200 (rotor cage net load)")
_add("rerun_dev", "0.2 %", source="docs/research/CFD_results_v18.md line 129 (thrust +0.19 %, power +0.16 %)")


_add("spike_dT", "1.1 %", source="docs/research/CFD_results_v18.md lines 117-118 (spike filter, last two turns)")
_add("spike_dP", "1.6 %", source="docs/research/CFD_results_v18.md lines 117-118 (spike filter, last two turns)")


# ------------------------------------------------------------------ final-review fix pass (25 Nov)
_m_bal = m + 2.02
_add("mass_with_bal_g", _m_bal, "g", "{:.1f}", S_CHG + " line 264 (balance masses kept)")
_add("tw_low_with_bal", dn(Tl / (_m_bal / 1000 * G0)), "", "{:.3f}", S_CHG + " line 264 (balance masses kept)")
_add("mass_spare_with_bal", dn(m_lim - _m_bal, 1), "g", "{:.1f}", S_CHG + " line 264")
_add("kT_draft", 0.85, "", "{:.2f}", "docs/research/CFD_results_v18.md line 271 (first-draft band edge, narrowed to 0.90)")
_tg = [Tc80 * (0.90 / 0.95) * (1 - u) * (2485 / 2480) ** 2 * K_TRIM / W for u in (0.135, 0.12)]
_add("tw_low_gridonly", f"about {dn(_tg[0], 2):.2f}-{dn(_tg[1], 2):.2f}", source=S_CHG + " lines 237-239 (grid-only "
     "U_T 12-13.5 %, inference) recomputed at the expected build mass")
_add("rule_motor", "60 % / 80 %", source=S_CHG + " lines 115-116 (team rules, central / high-power edge)")
_add("rule_esc", "50 % / 70 %", source=S_CHG + " lines 115-116")
_add("rule_belt_c", 1.5, "", "{:.1f}", "values_v21_2.py team rule (central)")
_add("rule_belt_high", 1.4, "", "{:.1f}", S_CHG + " line 116 (high-power edge)")
_add("rule_throttle", 85, "%", "{}", S_CHG + " line 117; audit C13")
_add("throttle_late", "93-96 %", source=S_AUD + " C13 (estimate from maker data, end of pack)")
_h25 = drive(2505)[2]
_add("motor_I_2505_high", up(_h25[2]), "A", "{:.1f}", "report_v21_2/values_out_486.txt line 18 (2505 rpm, high edge)")
_add("motor_pct_2505_high", round(100 * _h25[2] / 41.4), "%", "{}", "values_out_486.txt line 18")
_add("act_step_fric", f"about {math.ceil(100 * 0.9 * 90 / 79) / 100:.2f} s", source="90 % of a 90° step at the 79°/s "
     "loaded slew with friction (slew only, no acceleration); CHANGES.md line 306")
_add("FM_meas", "0.44-0.64", source=S_AUD + " line 46 (measured range quoted for other rotors)")
_add("power_drift", "3.9 %", source="docs/research/CFD_results_v18.md line 85 (turns 7-8 to 11-12)")
_add("thrust_drift", "1.0 %", source="docs/research/CFD_results_v18.md line 85")
_add("dir_drift", "about 4° to 9.5°", source=S_AUD + " H06")
_add("burst_d", "0.001 %", source="docs/research/CFD_results_v18.md line 121 (bursts only replaced by the median)")
_add("tilt_1880", 90 - 85.1, "°", "{:.1f}", S_CFD + " (1880 rpm direction 85.1°)")
_add("umd_twin_mass", 300, "g", "{}", "docs/research/aerodynamic_findings.md line 20 (vehicle hover weight shared by two rotors)")
_sig = lambda n, c, r: n * c / (2 * math.pi * r)  # noqa: E731
_s_ours, _s_quad, _s_twin = _sig(4, 70, 110), _sig(4, 33.0, 76.2), _sig(3, 25.4, 76.2)
_add("sigma_ours", _s_ours, "", "{:.2f}", "N c / (2 pi R)")
_add("sigma_quad", _s_quad, "", "{:.2f}", "aerodynamic_findings.md line 19 (4 blades, c 33.0, R 76.2 mm)")
_add("sigma_twin", _s_twin, "", "{:.2f}", "aerodynamic_findings.md line 20 (3 blades, c 25.4, R 76.2 mm)")
_add("zs_ours", v("Z_3D_2284") / _s_ours, "", "{:.1f}", "Z (3D central) / solidity")
_add("zs_umd", f"{v('Z_UMD_quad') / _s_quad:.1f}-{v('Z_UMD_twin') / _s_twin:.1f}", source="Z / solidity, UMD quad and twin")
_add("scr_dT_e15", round(100 * (9.59 / 8.40 - 1)), "%", "{}", "screening CFD B0 -> E15 thrust")
_add("scr_dP_e15", round(100 * (151.6 / 112.8 - 1)), "%", "{}", "screening CFD B0 -> E15 power")
_add("rpm_frac_S1", round(100 * 2495 / 4000), "%", "{}", "2495 / 4000 rpm")


def _blade_bins():
    import numpy as _np
    from pathlib import Path as _P
    d = _np.genfromtxt(_P(__file__).parent / "data/forces/og_prod_blades.csv", delimiter=",", names=True)
    w = d[d["t"] >= d["t"].max() - 2 * 60 / 2284]
    om = 239.1799206933029
    psi, fx, fy = [], [], []
    for j, az0 in zip(range(1, 5), (0.0, 90.0, 180.0, 270.0)):
        psi.append(_np.mod(-(az0 - _np.degrees(om * w["t"])), 360.0)); fx.append(w[f"Fx{j}"]); fy.append(w[f"Fy{j}"])
    psi, fx, fy = (_np.concatenate(a) for a in (psi, fx, fy))
    b = (psi // 15) * 15
    med = {k: (float(_np.median(fx[b == k])), float(_np.median(fy[b == k]))) for k in _np.unique(b)}
    down = max(-med[k][0] for k in med if 15 <= k <= 75)
    side = max(_np.hypot(*med[k]) for k in med if 60 <= k <= 105)
    upf = max(med[k][0] for k in med if 105 <= k <= 255)
    return down, side, upf, float(fx.mean())


_bd, _bs, _bu, _bm = _blade_bins()
_add("blade_down_N", f"about {round(_bd):.0f} N", source="data/forces/og_prod_blades.csv, last two turns, 15° bin medians, psi 15-75°")
_add("blade_side_N", f"about {round(_bs):.0f} N", source="data/forces/og_prod_blades.csv, 15° bin medians, psi 60-105° (inward)")
_add("blade_up_N", f"about {round(_bu):.0f} N", source="data/forces/og_prod_blades.csv, 15° bin medians, psi 105-255°")
_add("blade_mean_N", _bm, "N", "{:.1f}", "data/forces/og_prod_blades.csv, mean force along the thrust axis per blade")


_dev = max(abs(13.01 / (8.66 * (2284 / 1880) ** 2) - 1), abs(210.0 / (115.1 * (2284 / 1880) ** 3) - 1))
_add("speed_scale_dev", math.ceil(100 * _dev), "%", "{}", "2D CFD at 1880 rpm scaled by rpm^2 / rpm^3 against 2284 rpm")
_Tr, _om = 2 * 60 / 2284, 239.1799206933029
_th = 0.5 * _om * (0.0263 - _Tr / math.pi * math.sin(math.pi * 0.0263 / _Tr))
_add("spinup_angle", round(math.degrees(_th)), "°", "about {}", "make_cyclo2d.py ramp (2 periods) at t = 0.0263 s")

_add("dwg07_strut_N", 252, "N", "{}", "drawing 07 note; docs/research/FEA_template_tables.md line 106 (strut axial force, v20 struts)")


# ------------------------------------------------------------------ review fixes (26 Nov)
# Official T/W basis: the official note lists the rotor blades, frame, pitch mechanism, motor, actuator and mounting
# hardware. The ESC (with its capacitor), the wiring and the hall index sensor are not on that list; mass_build_g counts
# them anyway and stays the headline basis, these values are the secondary (official-list) basis.
S_OFF = ("docs/research/challenge_requirements.md line 28 (official T/W note, read 7 Nov 2026); "
         "cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv rows purchased:ESC_BLITZ_E55, purchased:Wiring, purchased:Hall_index")
_m_offlist = v("m_esc_g") + v("m_wiring_g") + v("m_hall_g")
_m_off = v("mass_build_g") - _m_offlist
_W_off = _m_off / 1000 * G0
_Tc_off, _Tl_off, _Th_off = thrust(2485)
_add("mass_offlist_g", _m_offlist, "g", "{:.1f}", "m_esc_g + m_wiring_g + m_hall_g (not on the official list); " + S_OFF)
_add("mass_official_g", _m_off, "g", "{:.1f}", "mass_build_g - mass_offlist_g (official list only); " + S_OFF)
_add("tw_central_official", dn(_Tc_off / _W_off), "", "{:.3f}", S_VAL + " with mass_official_g")
_add("tw_low_official", dn(_Tl_off / _W_off), "", "{:.3f}", S_VAL + " with mass_official_g")
_add("mass_spare_official_g", dn(_Tl_off / 2.5 / G0 * 1000 - _m_off, 1), "g", "{:.1f}",
     "mass_limit - mass_official (low edge = 2.5 at the official-list mass)")
_t_off = 101325 / (287.05 * 1.2 * 2.5 * _W_off / _Tl_off) - 273.15
_add("air_limit_official_C", math.floor(_t_off * 10) / 10, "°C", "{:.1f}",
     "air temperature at which the low edge reaches 2.5 with mass_official_g (same method as air_limit_C)")

# Why the thrust edge of the 3D band is 0.90 (it was 0.85 in a first draft): the edge is the lowest published 3D/2D
# thrust ratio (Dekterev et al. Table 1 = PAPER_0208 = report reference [5], doi 10.1088/1742-6596/1105/1/012029:
# closed ends 0.95-0.99, open ends 1.01-1.07) less 5 % for the 2D URANS model form; the draft was revised before the
# grid study and without reference to its result.
S_WHY = "docs/research/CFD_results_v18.md lines 243, 264-266, 271"
_add("kT_pub_min", 0.95, "", "{:.2f}", S_WHY + " (lowest 3D/2D thrust ratio in Dekterev et al. Table 1, closed ends)")
_add("kT_model_pct", 5, "%", "{}", S_WHY + " (allowance for the 2D URANS model form)")
_add("kP_draft", 1.65, "", "{:.2f}", S_WHY + " (first-draft power edge, with k_T 0.85)")
_add("FM_3D_low", 0.615 * 0.90 ** 1.5 / 1.55, "", "{:.2f}", "FM_2D k_T^1.5 / k_P at the band edges 0.90 / 1.55 (as FM_3D)")
_add("FM_3D_draft", 0.615 * 0.85 ** 1.5 / 1.65, "", "{:.2f}",
     "FM_2D k_T^1.5 / k_P at the first-draft edges 0.85 / 1.65 (as FM_3D); CFD_results_v18.md line 271 quotes the same "
     "0.29 / 0.34, there from FM_2D 0.72 (orbital power only) with its earlier 5 % / 8 % allowance")

# Frame in the downwash (not in the 2D CFD): three CFRP standoffs outside the blade sweep; the struts run above the
# upper plate, outside the blade span
_add("standoff_r_mm", 180, "mm", "{}", "cad/v21_2/cyclorotor_v21_2.lsp line 250 = cyclorotor_v21_1.lsp line 242 "
     "(C211_STANDOFF_R 180.0, angles 90 / 210 / 330°); drawing 07 'R180'")
_add("standoff_d_mm", 6, "mm", "{}", "cyclorotor_v21_2.lsp line 250 (C211_STANDOFF_RO 3.0); BOM_v21_1.csv row 17 (6 × 5 tube)")
_add("bt8_T_var", 10, "%", "{}", "docs/research/build_test_plan.md line 40 (A3, gated by BT-8: |T| variation over phase "
     "≤ 10 %) and line 93 (BT-8 phase sweep 0-360° in 15° steps)")

if __name__ == "__main__":
    for f in FACTS.values():
        print(f"{f.key:22s} {f.text:40s} {f.source[:60]}")
