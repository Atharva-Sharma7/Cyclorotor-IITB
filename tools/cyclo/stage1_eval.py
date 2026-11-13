"""Re-evaluation of the Stage 1 design (CycloDrone-M1) with the Stage 2 verified tools, the
quantitative case for each Stage 1 -> Stage 2 change, and the evolution figures.

Run from the repository root:  python tools/cyclo/stage1_eval.py   (about 1 min, one core)
Writes docs/research/figures/evolution/e1..e3 (PNG 200 dpi + PDF) and evolution_numbers.json.
Report: docs/research/stage1_vs_stage2.md.

Stage 1 inputs are taken from the Stage 1 report (TM-68617291604, 27 Sep 2026): 3 blades, D 150 mm,
span 280 mm, c 50 mm, NACA 0012, theta = 20 sin(psi - phi) deg, 4000 rpm, 8 g blades on a 3 mm
CFRP rod spar, claimed 11.4 N / 158.8 W shaft / 239 g / T/W 4.87, model T = N 0.5 rho V^2 c L CL_eff k
with CL_eff 0.9, k 0.5.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from cyclo import vectoring as v           # noqa: E402
    from cyclo.aero import Rotor, hover, sinusoid, _blade_forces  # noqa: E402
else:
    from . import vectoring as v
    from .aero import Rotor, hover, sinusoid, _blade_forces

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "figures" / "evolution"
C1, C2, C3, C4, C5 = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#eda100"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "legend.fontsize": 8,
})
RHO, NU, G0 = 1.225, 1.48e-5, 9.80665
CAL = v.CALIBRATIONS
G = v.GEOM
S1 = dict(N=3, R=0.075, c=0.05, b=0.28, tc=0.12, amp=20.0, rpm=4000.0, m_blade=0.008, spar_d=0.003,
          T=11.4, P_shaft=158.8, mass=0.239, TW=4.87, CLk=0.9 * 0.5, CD=0.03)
S2 = dict(N=4, R=0.110, c=0.070, b=0.250, tc=0.15, rpm=2290.0, T=12.0, P_shaft=223.0, P_band=(202.0, 364.0),
          mass=0.4767, TW=2.57, m_blade_spar=0.0163 + 0.00978, spar=(0.008, 0.006), L_spar=0.254)
NUM = {}
# final Stage 2 design (CycloDrone-M2 v21.1) for the evolution figures e2 / e3: docs/research/design_point.json
# (optimise_v21_1.py --final --as-built on cad/cyclorotor_v21_1_mass_breakdown.csv). S2 above stays the v19 point
# used for the Stage 1 vs Stage 2 comparison numbers (stage1_vs_stage2.md, evolution_numbers.json).
DPF = json.loads((ROOT / "docs" / "research" / "design_point.json").read_text(encoding="utf-8"))
FLO = lambda x, d: math.floor(x * 10 ** d) / 10 ** d      # rounded down (thrust, T/W)
CEI = lambda x, d: math.ceil(x * 10 ** d) / 10 ** d       # rounded up (power, mass)


def om(rpm):
    return rpm * 2 * math.pi / 60


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ Stage 1 re-evaluation
def s1_rotor(cal="optimistic", amp=None, N=None, pitch=None, e_span=1.0):
    p = pitch or sinusoid(S1["amp"] if amp is None else amp)
    return Rotor(N or S1["N"], S1["R"], S1["c"], S1["b"], p, CAL[cal], e_span=e_span)


def v18_schedule():
    fb = v.fourbar(G)
    return lambda psi: fb.pitch(-np.asarray(psi))


def rpm_for(rot, T):
    return brentq(lambda r: hover(rot, r, npsi=360)["T"] - T, 500, 15000, xtol=2.0)


def aero_eval():
    out = {}
    # Stage 1's own model, reproduced
    V = om(S1["rpm"]) * S1["R"]
    T_own = S1["N"] * 0.5 * RHO * V ** 2 * S1["c"] * S1["b"] * S1["CLk"]
    out["stage1_own_model_T"] = T_own
    out["Re_stage1"] = V * S1["c"] / NU
    out["Re_stage2"] = om(S2["rpm"]) * S2["R"] * S2["c"] / NU
    sweep = {}
    for cal in CAL:
        rows = []
        for rpm in range(2000, 6001, 250):
            o = hover(s1_rotor(cal), rpm)
            rows.append((rpm, o["T"], o["P_shaft"], o["Q"]))
        sweep[cal] = rows
    out["sweep_pm20"] = sweep
    d = {}
    for cal in CAL:
        o = hover(s1_rotor(cal), S1["rpm"])
        vi = -o["v_i"] * o["F"] / o["T"]
        psi = np.linspace(0, 2 * math.pi, 720, endpoint=False)
        _, _, al = _blade_forces(s1_rotor(cal), psi, o["omega"], vi)
        d[cal] = dict(T=o["T"], P_shaft=o["P_shaft"], Q=o["Q"], FM=o["FM"], v_i=o["v_i"],
                      inflow_angle_deg=math.degrees(math.atan(o["v_i"] / V)),
                      alpha_max_deg=float(np.degrees(np.abs(al).max())),
                      CLk_implied=o["T"] / (S1["N"] * 0.5 * RHO * V ** 2 * S1["c"] * S1["b"]),
                      T_3d_band=(0.80 * o["T"], 0.99 * o["T"]), method=o["method"])
    out["design_point"] = d
    # what would it take: rpm for 10 N at +-20/30/40 deg and with the v18 schedule
    need = {}
    for cal in CAL:
        for lab, rot in (("pm20", s1_rotor(cal)), ("pm30", s1_rotor(cal, 30)), ("pm40", s1_rotor(cal, 40)),
                         ("v18sched_3bl", s1_rotor(cal, pitch=v18_schedule())),
                         ("v18sched_4bl", s1_rotor(cal, pitch=v18_schedule(), N=4))):
            r = rpm_for(rot, 10.0); o = hover(rot, r)
            need[f"{cal}/{lab}"] = dict(rpm=r, P_shaft=o["P_shaft"])
    out["rpm_for_10N_on_stage1_geometry"] = need
    # equal-rpm comparisons at 4000
    comp = {}
    for cal in CAL:
        for lab, rot in (("pm20_3bl", s1_rotor(cal)), ("pm20_4bl", s1_rotor(cal, N=4)),
                         ("v18_3bl", s1_rotor(cal, pitch=v18_schedule())), ("v18_4bl", s1_rotor(cal, pitch=v18_schedule(), N=4))):
            o = hover(rot, S1["rpm"]); comp[f"{cal}/{lab}"] = dict(T=o["T"], P_shaft=o["P_shaft"])
    out["at_4000rpm_stage1_geometry"] = comp
    # Stage 2 geometry with the Stage 1 schedule, and 3 vs 4 blades on Stage 2 geometry
    s2 = {}
    for cal in CAL:
        o = hover(Rotor(4, S2["R"], S2["c"], S2["b"], sinusoid(20), CAL[cal], e_span=1.0), S2["rpm"])
        s2[f"{cal}/pm20_4bl"] = dict(T=o["T"], P_shaft=o["P_shaft"])
        for N in (3, 4):
            o = hover(Rotor(N, S2["R"], S2["c"], S2["b"], v18_schedule(), CAL[cal], e_span=1.0), S2["rpm"])
            s2[f"{cal}/v18_{N}bl"] = dict(T=o["T"], P_shaft=o["P_shaft"])
    out["stage2_geometry_2290"] = s2
    # Stage 2 design point (converged LOM-1, exact schedule)
    out["stage2_lom1"] = {cal: dict(T=v.lom1(G, S2["rpm"], cal)["T"], P_shaft=v.lom1(G, S2["rpm"], cal)["P_shaft"]) for cal in CAL}
    NUM["aero"] = out


# ------------------------------------------------------------------ structure / dynamics
def structure_eval():
    s = {}
    A, xc, J0 = v.naca00_section(S1["tc"])
    # blade spar bending: blade spans between the end discs (simply supported), centrifugal load distributed
    def spar(m, Omega, R, L, Z, I, E):
        q = m * Omega ** 2 * R / L
        M = q * L ** 2 / 8
        return dict(accel_g=Omega ** 2 * R / G0, F_cf=m * Omega ** 2 * R, q=q, M=M, sigma_MPa=M / Z / 1e6,
                    defl_mm=5 * q * L ** 4 / (384 * E * I) * 1e3)
    d = S1["spar_d"]; Z = math.pi * d ** 3 / 32; I = math.pi * d ** 4 / 64
    s["stage1_spar_3mm_rod_8g"] = spar(S1["m_blade"], om(S1["rpm"]), S1["R"], S1["b"], Z, I, 120e9)
    do, di = S2["spar"]; Zt = math.pi * (do ** 4 - di ** 4) / (32 * do); It = math.pi * (do ** 4 - di ** 4) / 64
    s["stage2_spar_8x6_tube"] = spar(S2["m_blade_spar"], om(S2["rpm"]), S2["R"], S2["L_spar"], Zt, It, 70e9)
    s["stage2_spar_note"] = "FEA_report_v16.md Part 3: spar 83 MPa at 2284 rpm (sandwich spiders, 6 mm core); this pinned-beam formula is conservative by ~1.8x"
    M1 = s["stage1_spar_3mm_rod_8g"]["M"]
    s["stage1_Z_needed_for_100MPa_mm3"] = M1 / 100e6 * 1e9
    s["stage1_max_thickness_mm"] = S1["tc"] * S1["c"] * 1e3
    s["tube_8x6_Z_mm3"] = Zt * 1e9
    # pitch dynamics
    th0 = math.radians(S1["amp"]); W1 = om(S1["rpm"])
    Jp = J0 - 2 * 0.25 * A * xc + 0.0625 * A
    Ip = S1["m_blade"] * Jp / A * S1["c"] ** 2
    xcg = (xc - 0.25) * S1["c"]
    az, th, td, tdd = v.pitch_rates(S2["rpm"])
    asm = v.pitching_assembly(G)
    s["pitch_dynamics"] = dict(
        stage1=dict(f_pitch_Hz=S1["rpm"] / 60, theta_dot_max=th0 * W1, theta_ddot_max=th0 * W1 ** 2,
                    I_p=Ip, x_cg_mm=xcg * 1e3, M_inertia=Ip * th0 * W1 ** 2,
                    M_cg_unbalanced=S1["m_blade"] * xcg * W1 ** 2 * S1["R"], blade_passing_Hz=S1["N"] * S1["rpm"] / 60),
        stage2=dict(f_pitch_Hz=S2["rpm"] / 60, theta_dot_max=float(np.abs(td).max()), theta_ddot_max=float(np.abs(tdd).max()),
                    I_p=asm.I_p, x_cg_mm=asm.x_cg * 1e3, M_inertia=float(np.abs(asm.I_p * tdd).max()),
                    M_cg_unbalanced=asm.m * asm.x_cg * om(S2["rpm"]) ** 2 * G.R, blade_passing_Hz=4 * S2["rpm"] / 60))
    # cam follower (if built as a true cam): roller on a stationary track, line contact
    horn = 0.010                                         # [HYP] pitch-horn / follower arm
    M_bal = s["pitch_dynamics"]["stage1"]["M_inertia"]
    F_f = M_bal / horn
    Rr, Rt, Lc, Es = 0.002, 0.020, 0.003, 115e9          # roller r 2 mm, track r 20 mm, width 3 mm, steel E*
    Req = 1 / (1 / Rr + 1 / Rt)
    p_max = math.sqrt(F_f * Es / (math.pi * Lc * Req))
    v_rel = W1 * Rt
    s["cam_follower"] = dict(horn_m=horn, F_follower_N=F_f, F_follower_unbalanced_N=s["pitch_dynamics"]["stage1"]["M_cg_unbalanced"] / horn,
                             hertz_p_max_MPa=p_max / 1e6, rolling_speed_mps=v_rel, roller_rpm=v_rel / Rr * 60 / (2 * math.pi),
                             load_reversals_per_hour=S1["rpm"] * 60, reversals_1000h=S1["rpm"] * 60 * 1000)
    NUM["structure"] = s


# ------------------------------------------------------------------ figures
def fig_parameters():
    n2 = DPF["rpm_rated"]                        # final rated speed (design_point.json)
    Re2 = om(n2) * S2["R"] * S2["c"] / NU
    rows = [  # label, stage1, stage2 final, unit, fmt
        ("Rotor diameter", 150, 220, "mm", "{:.0f}"), ("Span", 280, 250, "mm", "{:.0f}"),
        ("Blades", 3, 4, "", "{:.0f}"), ("Chord", 50, 70, "mm", "{:.0f}"), ("Thickness t/c", 12, 15, "%", "{:.0f}"),
        ("Solidity Nc/(2πR)", 3 * 50 / (2 * math.pi * 75), 4 * 70 / (2 * math.pi * 110), "", "{:.2f}"),
        ("Rotor speed", 4000, n2, "rpm", "{:.0f}"), ("Blade speed ΩR", om(4000) * 0.075, om(n2) * 0.11, "m/s", "{:.1f}"),
        ("Chord Re", NUM["aero"]["Re_stage1"] / 1e3, Re2 / 1e3, "×10³", "{:.0f}"),
        ("Top pitch", 20, 45.7, "deg", "{:.1f}"), ("|Bottom pitch|", 20, 27.1, "deg", "{:.1f}"),
        ("Centripetal accel. Ω²R", om(4000) ** 2 * 0.075 / G0, om(n2) ** 2 * 0.11 / G0, "g", "{:.0f}"),
        ("Pitch-cycle frequency", 4000 / 60, n2 / 60, "Hz", "{:.1f}"),
        ("Spar section modulus", math.pi * 3 ** 3 / 32,
         NUM["structure"]["tube_8x6_Z_mm3"], "mm³", "{:.1f}"),
    ]
    fig, ax = plt.subplots(figsize=(8.6, 6.4))
    y = np.arange(len(rows))[::-1]
    for yi, (lab, a, b, u, f) in zip(y, rows):
        r = b / a
        ax.plot([1, r], [yi, yi], color=MUTED, lw=1.2, zorder=1)
        ax.plot(1, yi, "o", ms=8, color=C2, mec="white", mew=1.2, zorder=3)
        ax.plot(r, yi, "o", ms=8, color=C1, mec="white", mew=1.2, zorder=3)
        ax.text(0.17, yi, f"{lab}", va="center", ha="left", fontsize=9.2, color=INK)
        ax.text(17.5, yi, f"{f.format(a)} → {f.format(b)} {u}", va="center", ha="left", fontsize=9, color=INK2)
    ax.set_xscale("log"); ax.set_xlim(0.17, 45); ax.set_ylim(-0.8, len(rows) - 0.2)
    ax.set_xticks([0.25, 0.5, 1, 2, 4, 8]); ax.set_xticklabels(["0.25×", "0.5×", "1×", "2×", "4×", "8×"])
    ax.axvline(1, color=MUTED, lw=0.8, ls=":")
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Stage 2 value relative to Stage 1 (log scale)")
    ax.plot([], [], "o", color=C2, label="Stage 1 CycloDrone-M1 (= 1×)"); ax.plot([], [], "o", color=C1, label=f"Stage 2 final (v21.1, {n2:.0f} rpm)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, 1.07), ncol=2)
    ax.set_title("Parameter comparison, Stage 1 → Stage 2 final (CycloDrone-M2 v21.1)", loc="left", pad=22, fontsize=10.5)
    save(fig, "e1_parameter_comparison")


def fig_performance():
    """2 x 2 panels: Stage 1 claim, Stage 1 re-evaluated, Stage 2 final (CycloDrone-M2 v21.1)"""
    a = NUM["aero"]; dp = a["design_point"]
    Tre = (dp["conservative"]["T"], dp["optimistic"]["T"])
    Pre = (dp["optimistic"]["P_shaft"], dp["conservative"]["P_shaft"])
    TW_re = (Tre[0] / (S1["mass"] * G0), Tre[1] / (S1["mass"] * G0))
    m2 = DPF["mass_g"]; W2 = m2 / 1000 * G0
    T2, T2b = DPF["T_rated_N"], tuple(DPF["T_lit_band_N"])
    P2, P2b = DPF["P_shaft_W"], tuple(DPF["P_shaft_band_W"])
    TW2, TW2b = DPF["TW_rated"], (DPF["TW_lit_low"], FLO(T2b[1] / W2, 3))
    rpm2 = DPF["rpm_rated"]
    cats = [("Thrust (N)", S1["T"], Tre, (T2, T2b), 10.0, "≥ 10 N required", lambda x: f"{FLO(x, 2):.2f}"),
            ("Shaft power (W)", S1["P_shaft"], Pre, (P2, P2b), None, "", lambda x: f"{CEI(x, 0):.0f}"),
            ("Module mass (g)", S1["mass"] * 1e3, (S1["mass"] * 1e3, S1["mass"] * 1e3), (m2, (m2, m2)), None, "",
             lambda x: f"{CEI(x, 1):.1f}"),
            ("T/W (–)", S1["TW"], TW_re, (TW2, TW2b), 2.5, "> 2.5 required", lambda x: f"{FLO(x, 3):.3f}")]
    NUM["performance_figure"] = dict(T_reeval=Tre, P_reeval=Pre, TW_reeval=TW_re,
                                     stage2_final=dict(T=T2, T_band=T2b, P=P2, P_band=P2b, mass=m2, TW=TW2, TW_band=TW2b, rpm=rpm2))
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 6.8))
    for ax, (lab, claim, re, (s2v, s2b), req, reqlab, fmt) in zip(axs.flat, cats):
        xs = [0, 1, 2]
        mid = [claim, 0.5 * (re[0] + re[1]), s2v]
        ax.bar(xs, mid, width=0.62, color=[MUTED, C2, C1], zorder=2)
        ax.errorbar([1], [mid[1]], yerr=[[mid[1] - re[0]], [re[1] - mid[1]]], color=INK, capsize=4, lw=1.2, zorder=3)
        if s2b[1] > s2b[0]:
            ax.errorbar([2], [s2v], yerr=[[s2v - s2b[0]], [s2b[1] - s2v]], color=INK, capsize=4, lw=1.2, zorder=3)
        top = max(max(mid), s2b[1], re[1])
        for x, val in zip(xs, mid):
            ax.text(x + 0.33, val, fmt(val), ha="left", va="center", fontsize=9, color=INK, zorder=4)
        if req:
            ax.axhline(req, color=C3, lw=1.3, ls="--", zorder=1)
            below = lab.startswith("Thrust")      # thrust: room under the line; T/W: room above it
            ax.text(1.0, req - 0.035 * top if below else req + 0.035 * top, reqlab, fontsize=8.5, color=INK2, ha="center",
                    va="top" if below else "bottom",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=5)
        ax.set_ylim(0, top * 1.12)
        ax.set_xlim(-0.5, 2.85)
        ax.set_xticks(xs); ax.set_xticklabels(["Stage 1\nclaim", "Stage 1\nre-evaluated", "Stage 2\nv21.1"], fontsize=9)
        ax.tick_params(axis="y", labelsize=9)
        ax.set_title(lab, fontsize=10.5); ax.grid(axis="x", visible=False)
    axs[1][0].text(1, S1["mass"] * 1e3 * 0.5, "claimed\nmass,\nnot re-\nverified", ha="center", va="center",
                   fontsize=8, color="white")
    axs[1][1].text(2.0, TW2b[0] * 0.5, f"low edge\n{FLO(TW2b[0], 3):.3f}", ha="center", va="center", fontsize=8.5, color="white")
    fig.suptitle("Stage 1 claim vs Stage 1 re-evaluated vs Stage 2 final (CycloDrone-M2 v21.1)",
                 x=0.01, ha="left", fontsize=11, color=INK)
    fig.text(0.01, 0.005, f"Stage 1 re-evaluated: converged LOM-1, two calibrations, at 4000 rpm; its T/W uses the claimed mass\n"
             f"(an upper bound). Stage 2: production CFD band scaled to {rpm2:.0f} rpm (thrust {FLO(T2b[0], 2):.2f}–{FLO(T2b[1], 2):.2f} N,\n"
             f"power {P2b[0]:.0f}–{P2b[1]:.0f} W), CAD v21.1 as built {m2:.1f} g; design_point.json. T/W rounded down.",
             fontsize=8.2, color=INK2, va="bottom")
    fig.tight_layout(rect=(0, 0.1, 1, 0.95))
    save(fig, "e2_claim_vs_reeval_vs_stage2")


def fig_timeline():
    """vertical timeline (one row per version) so it stays legible at report width"""
    tw12 = lambda m: FLO(12.0 / (m / 1000 * G0), 2)
    T21 = 13.2175  # unused marker for the source of the v21.1 low edge (design_point.json TW_lit_low)
    steps = [  # name, date, what, why, mass g, T/W text, colour
        ("Stage 1\nCycloDrone-M1", "27 Sep", "3 blades, D150, c50, NACA 0012;\ncam ±20°, 4000 rpm",
         "baseline; claim 11.4 N,\nre-evaluated 5.6–5.8 N", "239\n(claim)", "4.87\n(claim)", C2),
        ("v13 / v14\nFreeCAD", "Oct", "R100, c62; four-bar e 5.95\n→ pitch ±8.5°",
         "pitch far below the 40–45°\nclass; frame not connected", "–", "–", MUTED),
        ("v15\nAutoCAD", "7 Nov", "R110, b250, c70, NACA 0015;\ne 14, rod 115.08 → +45.7/−27.1°",
         "schedule set to the\nBenedict 45/25 class", "707", f"{tw12(707):.2f}", C4),
        ("v16", "7 Nov", "cantilevered rotor, CFRP\nside plates; shaft 15 × 13",
         "rods sweep the axis;\nFEA fixes", "457.3", f"{tw12(457.3):.2f}", C4),
        ("v17", "8 Nov", "load bug fixed;\neccentric pin Ø4 → Ø5", "pin stress 172 → 88 MPa", "458.8", f"{tw12(458.8):.2f}", C4),
        ("v18", "12 Nov", "spider core 4 → 6 mm", "4P was 3 % from the rotor\nmode → margin ≥ 13 %", "460.9",
         f"{tw12(460.9):.2f}", C4),
        ("v19", "12 Nov", "V2812, 72T/16T, XL330;\n6802 at 50 mm; pre-set 10.7",
         "drive for 2290 rpm; rod\nresultant 35 N → bearings", "476.7", f"{tw12(476.7):.2f}", C4),
        ("v20", "13 Nov", "3 CFRP struts, motor pad,\n12.6 mm lower plate, boss\ndoublers; pre-set 11.3",
         "FEA: cartridge tilt 2.9°,\nplate mode 6.4 % from 4P,\nboss 207 MPa", "468.4", f"{tw12(468.4):.2f}", C4),
        ("v21", "13 Nov", "rated 2400 rpm; shaft\n15 × 11.5; crank 10 × 4.5;\npre-set 12.0",
         "margin study: rpm is the\nthrust lever; shaft and\ncrank FOS", "477.4", f"{tw12(477.4):.2f}", C4),
        ("v21.1\nfinal", "13 Nov", "shaft 20 × 17.5, 61804 span 70;\n16T/88T 5.5 : 1, 12 mm belt,\nE55; Pololu #5198; pre-set 12.4",
         "production CFD power +20 %\n→ drive re-sized; Campbell\n≥ 10 % at 2490 rpm",
         f"{DPF['mass_g']:.1f}", f"{FLO(DPF['TW_rated'], 3):.3f}\nlow {FLO(DPF['TW_lit_low'], 3):.3f}", C1),
    ]
    n = len(steps)
    fig = plt.figure(figsize=(7.6, 10.2))
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.93]); ax.axis("off")
    ax.set_xlim(0, 7.6); ax.set_ylim(-0.3, n + 0.2)
    xs = dict(dot=0.22, name=0.42, what=1.75, why=4.2, mass=6.35, tw=7.05)
    hdr_y = n - 0.05
    for k, lab in (("name", "version"), ("what", "what changed"), ("why", "why"), ("mass", "mass (g)"), ("tw", "T/W")):
        ax.text(xs[k], hdr_y, lab, fontsize=9.5, fontweight="bold", color=INK2, ha="center" if k in ("mass", "tw") else "left",
                va="bottom")
    ax.plot([xs["dot"], xs["dot"]], [n - 0.55, 0.45 - 0.0], color=MUTED, lw=2, zorder=1)
    for i, (name, date, what, why, m, tw, col) in enumerate(steps):
        y = n - 1 - i + 0.5 - 0.05
        if i:
            ax.plot([0.05, 7.55], [y + 0.5, y + 0.5], color=GRID, lw=0.8, zorder=0)
        ax.plot(xs["dot"], y, "o", ms=11, color=col, mec="white", mew=1.8, zorder=3)
        ax.text(xs["name"], y + 0.12, name, fontsize=9.2, fontweight="bold", color=INK, va="center", linespacing=1.1)
        ax.text(xs["name"], y - 0.3, date, fontsize=8.3, color=INK2, va="center")
        ax.text(xs["what"], y, what, fontsize=8.6, color=INK, va="center", linespacing=1.2)
        ax.text(xs["why"], y, why, fontsize=8.4, color=INK2, va="center", linespacing=1.2, style="italic")
        ax.text(xs["mass"], y, m, fontsize=8.8, color=INK, va="center", ha="center", linespacing=1.15)
        ax.text(xs["tw"], y, tw, fontsize=8.8, color=INK, va="center", ha="center", linespacing=1.15,
                fontweight="bold" if i == n - 1 else "normal")
    ax.text(0.05, -0.2, f"T/W at 12 N (the Stage 2 reference thrust) up to v21; v21.1 at its rated {DPF['T_rated_N']:.2f} N "
            f"({DPF['rpm_rated']:.0f} rpm, central) and at the low edge of the production band. T/W rounded down; "
            "requirement > 2.5.", fontsize=7.9, color=INK2, va="center", wrap=True)
    fig.text(0.01, 0.975, "Design evolution: Stage 1 → v14 … v21.1 (what changed and why)", fontsize=12, color=INK,
             fontweight="bold", va="center")
    fig.text(0.01, 0.95, "Sources: cad_v15–v21_1_report.md, mass CSVs, design_point.json", fontsize=8.3, color=INK2, va="center")
    save(fig, "e3_design_evolution_timeline")


def main():
    aero_eval(); structure_eval()
    fig_parameters(); fig_performance(); fig_timeline()

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(x) for x in o]
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        return o
    (OUT / "evolution_numbers.json").write_text(json.dumps(clean(NUM), indent=1))
    print(json.dumps(clean({k: NUM[k] for k in ("structure", "performance_figure")}), indent=1))
    a = NUM["aero"]
    print(json.dumps(clean({k: a[k] for k in a if k != "sweep_pm20"}), indent=1))


if __name__ == "__main__":
    main()
