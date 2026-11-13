"""Report-template figures (Section 4 methodology, Section 6 kinematics/vectoring/control) and the
numbers behind docs/research/kinematics_template_tables.md.

Run from the repository root:  python tools/cyclo/plot_workflow.py   (about 1 min, one core)
Writes PNG (200 dpi) + PDF to docs/research/figures/workflow/ and workflow_numbers.json.
Kinematics and thrust vectors are computed with tools/cyclo/vectoring.py (KIN-V18, VEC-1, LOAD-1);
the final design point (rated rpm, static pre-set, drive, actuator) is read from docs/research/design_point.json
(tools/cyclo/optimise_v21_1.py --final --as-built, CAD v21.1); e_eff(rpm) follows design_margin_study.md section 9.4.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from cyclo import vectoring as v  # noqa: E402
    from cyclo import margin_study as ms  # noqa: E402
else:
    from . import vectoring as v
    from . import margin_study as ms

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "figures" / "workflow"
C1, C2, C3, C4, C5 = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#eda100"
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 2.0, "legend.frameon": False, "legend.fontsize": 8,
})
G = v.GEOM
NUM = {}

# final design point: docs/research/design_point.json (status final, CAD v21.1 as built)
DP = json.loads((ROOT / "docs" / "research" / "design_point.json").read_text(encoding="utf-8"))
RATED_RPM, LIMIT_RPM = float(DP["rpm_rated"]), float(DP["rpm_limit"])     # 2490 / 2490 (governor ceiling)
GOV_RPM = float(DP.get("governor_band_rpm", 25.0))   # governor band (design_point.json; section 9.8: +/- 15 rpm as built)
E_STATIC = float(DP["static_preset_mm"])                                 # 12.4 mm static pre-set
C_TOTAL = 0.0416 + 0.001        # mm/N: window_v21.json fold_at_2400 (20 x 17.5, span 70) + struts 4.5 x 2.5 (section 9.4)
_E, _F = ms.fpin_curve()


def e_eff(rpm, e_set=E_STATIC):
    """loaded eccentricity: e = e_set + c_total F_pin(e) (n/2290)^2 (design_margin_study.md section 9.4), fixed point"""
    e = e_set
    for _ in range(60):
        e = e_set + C_TOTAL * float(np.interp(e, _E, _F)) * (rpm / 2290.0) ** 2
    return e


E_EFF_RPM = {n: round(e_eff(n), 2) for n in (0, 1000, 1500, 1880, 2290, 2400, 2490, 2515)}
SLOT = (10.0, 16.0)
# vectoring actuator (revision 5): Pololu #5200 380:1 HPCB 6 V micro metal gearmotor + 12 CPR encoder, DRV8838 #2990
# driver. [M] Pololu category table, 6 V: 85 rpm no-load, 5.0 kg cm stall (theoretical, used only for the linear
# speed line). Design torque basis: max-efficiency torque 0.74 kg cm (#5198 specs) x 380/297.92 [HYP] = 0.0926 N m.
ACT_NOLOAD_RPM = 85.0           # at 6 V
ACT_STALL_NM = 5.0 * 0.0980665  # at 6 V, theoretical
ACT_MAXEFF_NM = 0.74 * 380 / 297.92 * 0.0980665
ACT_RATIO = 380.0
GEAR = 68 / 15                  # 4.53
GEAR_EFF = 0.85                 # [HYP]
BURST_A = 41.4                  # V2812 10-s rating (component_selection.md section 3c)


def link_loads_at(rpm, e_mm=14.0):
    """worst link loads over CG/CP cases (LOAD-1): rod |T|, pin mean/peak, turntable torque"""
    rod = pin_m = pin_p = tau = 0.0
    for bal in (True, False):
        for xcp in (0.0, 0.15 * G.c):
            s_ = v.load_summary(v.link_loads(G.with_(e=e_mm * 1e-3), rpm, v.pitching_assembly(G, balanced=bal), x_cp=xcp))
            rod = max(rod, abs(s_["T_rod_min"]), abs(s_["T_rod_max"])); pin_m = max(pin_m, s_["F_pin_mean"])
            pin_p = max(pin_p, s_["F_pin_max"]); tau = max(tau, s_["tau_absmax"])
    return dict(rod=rod, pin_mean=pin_m, pin_peak=pin_p, tau=tau)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


# ============================================================== shared drawing helpers
def box(ax, x, y, w, h, title, body="", fc="#ffffff", ec=INK2, tc=INK, fs=8.5, lw=1.0, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=lw, zorder=3))
    if body:
        ax.text(x + w / 2, y + h * 0.70, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=tc, zorder=4)
        ax.text(x + w / 2, y + h * 0.33, body, ha="center", va="center", fontsize=fs - 1.6,
                color=INK2, zorder=4, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=tc, zorder=4, linespacing=1.25)


def arrow(ax, p, q, color=INK2, lw=1.3, ls="-", style="-|>", ms=10, rad=0.0, z=2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                                 linestyle=ls, connectionstyle=f"arc3,rad={rad}", zorder=z,
                                 shrinkA=0, shrinkB=0))


def poly_arrow(ax, pts, color, lw=1.6, ls="-"):
    pts = np.asarray(pts, float)
    ax.plot(pts[:-1, 0], pts[:-1, 1], color=color, lw=lw, ls=ls, zorder=2, solid_capstyle="round")
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls)


# ============================================================== W1 methodology flow
def fig_methodology():
    L = link_loads_at(RATED_RPM)
    NUM["link_loads_rated"] = L
    up = lambda x, d=0: math.ceil(x * 10 ** d) / 10 ** d       # loads rounded up (against us)
    dn = lambda x, d=3: math.floor(x * 10 ** d) / 10 ** d      # T/W rounded down
    nodes = [
        ("1  Requirements", "PUSHPAK 2026: T ≥ 10 N, T/W > 2.5,\ncycloidal pitch variation, thrust vectoring"),
        ("2  Geometry / CAD", "AutoCAD Mechanical, AutoLISP v15 → v21.1\n77 solids, collision sweep, mass, STEP"),
        ("3  Kinematics  (KIN-V18)", "exact four-bar, vectoring.py\nθ(ψ) +45.70 / −27.13°, μ, closure, φ_T = ε + φ₀"),
        ("4  Aerodynamics  (LOM-1 + CFD)", "aero.py + 2D URANS (OpenFOAM v14)\n"
         f"12.36 N (3D) @ 2284 rpm → {dn(DP['T_rated_N'], 2):.2f} N @ {RATED_RPM:.0f} rpm"),
        ("5  Link loads  (LOAD-1)", f"rigid-blade pitch dynamics at {RATED_RPM:.0f} rpm\nrod ≤ {up(L['rod']):.0f} N, "
         f"pin {up(L['pin_mean']):.0f} / {up(L['pin_peak']):.0f} N, turntable τ ≤ {up(L['tau'], 2):.2f} N·m"),
        ("6  FEA / Campbell  (CalculiX)", "spiders, shaft, crank, frame: stress FOS\n"
         f"Campbell margin ≥ {DP['vibration_margin_pct']:.1f} % at {RATED_RPM:.0f} ± {GOV_RPM:.0f} rpm"),
        ("7  Powertrain sizing", "V2812 KV925 + E55, 16T/88T 5.5 : 1, 12 mm belt\n"
         "Pololu #5200 380:1 + DRV8838, SKF 61804"),
        ("8  Mass / T-W", f"476.7 g (v19) → {DP['mass_g']:.1f} g (v21.1, CAD ledger)\n"
         f"T/W {dn(DP['TW_rated']):.3f} central / {dn(DP['TW_lit_low']):.3f} low edge"),
        ("9  DFMA", "BOM, make/buy, tolerances, assembly, inspection\n77 solids, prototype ≈ Rs 75.4 k (BOM v21.1)"),
    ]
    n = len(nodes)
    dy, h, w, x0 = 1.30, 0.95, 4.2, 3.4
    ys = [(n - 1 - i) * dy for i in range(n)]
    fig, ax = plt.subplots(figsize=(11.5, 12.5))
    ax.set_xlim(-0.2, 12.4); ax.set_ylim(-0.6, ys[0] + h + 0.9); ax.axis("off")
    fills = ["#eef4fc", "#f4f3ee", "#eef4fc", "#eef4fc", "#eef4fc", "#f9efe9", "#f1eefb", "#f1eefb", "#f4f3ee"]
    for (t, b), y, fc in zip(nodes, ys, fills):
        box(ax, x0, y, w, h, t, b, fc=fc, fs=9.4)
    xc = x0 + w / 2
    for i in range(n - 1):
        arrow(ax, (xc, ys[i]), (xc, ys[i + 1] + h), color=INK, lw=1.4)
    xr, xl = x0 + w, x0
    ymid = lambda i: ys[i] + h / 2

    def right_loop(src, dst, lane, label, ly, color=C2):
        poly_arrow(ax, [(xr, ymid(src) - 0.12), (lane, ymid(src) - 0.12), (lane, ymid(dst) + 0.12 * (lane - 8)),
                        (xr, ymid(dst) + 0.12 * (lane - 8))], color)
        ax.text(9.05, ly, label, fontsize=9.2, color=INK, va="center", ha="left", linespacing=1.3,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=color, lw=1.0))

    def left_loop(src, dst, lane, label, ly, color, ls="-"):
        poly_arrow(ax, [(xl, ymid(src) + 0.10), (lane, ymid(src) + 0.10), (lane, ymid(dst) - 0.10),
                        (xl, ymid(dst) - 0.10)], color, ls=ls)
        ax.text(0.0, ly, label, fontsize=9.2, color=INK, va="center", ha="left", linespacing=1.3,
                bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=color, lw=1.0))

    right_loop(5, 1, 8.0, "A  4P resonance: 4P ≈ 3 % from the\n    rotor mode → spider core 4 → 6 mm\n    (CAD v18) → 4P margin ≥ 13 %", ymid(5) + 0.15)
    right_loop(4, 1, 8.45, "B  rod resultant (LOAD-1) on the\n    cantilevered rotor → net-load FEA\n    → 20 × 17.5 shaft, 61804, span 70;\n"
               f"    static pre-set {E_STATIC:.1f} mm (v21.1)", ymid(4) + 0.05)
    head = DP["T_lit_band_N"][0] / (2.625 * 9.80665) * 1000 - DP["mass_g"]   # reported low-edge T / (1.05 x 2.5 g) - mass
    right_loop(7, 0, 8.85, "C  mass vs T/W: 28.6 g (v18) →\n    12.7 g (v19) to T/W 2.5 at 12 N;\n"
               f"    v21.1: {math.floor(head * 10) / 10:.1f} g to 2.5 + 5 %\n    at the low edge", ymid(7))
    left_loop(3, 6, 2.95, "D  production CFD\n    12.36 N @ 2284 rpm\n"
              f"    → rated {RATED_RPM:.0f} rpm →\n    KV, belt 5.5 : 1, ESC", ymid(5) - 0.25, C4, ls="--")
    left_loop(3, 2, 2.55, "E  CFD: E16 (+50.6°) past stall,\n    E15/B0 compared → keep e = 14\n    loaded; slot 10–16 mm", ymid(2) + 0.1, C2)
    # legend
    ly = ys[0] + h + 0.45
    ax.plot([0.1, 0.7], [ly, ly], color=INK, lw=1.4); ax.text(0.8, ly, "forward data flow", va="center", fontsize=9.5, color=INK2)
    ax.plot([3.4, 4.0], [ly, ly], color=C2, lw=1.6); ax.text(4.1, ly, "feedback that changed the design", va="center", fontsize=9.5, color=INK2)
    ax.plot([7.6, 8.2], [ly, ly], color=C4, lw=1.6, ls="--"); ax.text(8.3, ly, "feed-forward (sizing input)", va="center", fontsize=9.5, color=INK2)
    ax.set_title("Integrated design methodology: tool chain and the feedback loops actually closed (final: CAD v21.1)",
                 fontsize=12, loc="left", color=INK)
    save(fig, "w1_methodology_flow")


# ============================================================== W2 / W3 pitch schedules
def fig_pitch_blades():
    rot = np.radians(np.linspace(0, 360, 1441))
    th = np.degrees(v.blade_pitches(rot))
    fig, ax = plt.subplots(figsize=(8.2, 4.0))
    cols = (C1, C2, C3, C4)
    for j in range(4):
        ax.plot(np.degrees(rot), th[j], color=cols[j], lw=1.9, label=f"Blade {j + 1}")
    ax.axhline(v.harmonics(G)["mean_deg"], color=MUTED, lw=0.9, ls="--")
    ax.text(362, v.harmonics(G)["mean_deg"], f"mean {v.harmonics(G)['mean_deg']:.2f}°", va="center", fontsize=7.5, color=INK2)
    ax.axhline(45.70, color=MUTED, lw=0.6, ls=":"); ax.axhline(-27.13, color=MUTED, lw=0.6, ls=":")
    ax.text(362, 45.7, "+45.70°", va="center", fontsize=7.5, color=INK2); ax.text(362, -27.13, "−27.13°", va="center", fontsize=7.5, color=INK2)
    ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_ylim(-35, 58)
    ax.set_xlabel("Rotor angle θ_r (deg); blade j sits at azimuth ψ = θ_r + 90°·(j − 1), eccentric at ψ = 0")
    ax.set_ylabel("Geometric pitch θ (deg, + nose-out)")
    ax.set_title("Pitch of all four blades over one revolution (linkage v18–v21.1, e = 14 mm loaded, L = 115.08 mm)", loc="left")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.0))
    save(fig, "w2_pitch_four_blades")


def fig_pitch_ecc():
    az = v.az_grid(1440); azd = np.degrees(az)
    cases = [(E_STATIC, C3, f"e = {E_STATIC:.1f} mm: static pre-set (rotor at rest, CAD v21.1)"),
             (14.0, C1, f"e = 14.0 mm: loaded at {RATED_RPM:.0f} rpm (rated; {e_eff(RATED_RPM):.2f} mm computed)"),
             (16.0, C2, "e = 16.0 mm: slot maximum")]
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    rows = {}
    for e, col, lab in cases:
        g = G.with_(e=e * 1e-3)
        th = np.degrees(v.pitch(az, g)); m = v.schedule_metrics(g)
        rows[f"{e:.1f}"] = {k: float(m[k]) for k in ("top", "bot", "mean", "amp1", "amp2", "mu_min", "mu_max")}
        ax.plot(azd, th, color=col, label=f"{lab}\n     pitch {m['top']:+.1f}° / {m['bot']:+.1f}°")
        i = np.argmax(th)
        ax.plot(azd[i], th[i], "o", ms=5, color=col, mec="white", mew=1.2)
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axhspan(50, 60, color=C2, alpha=0.07, lw=0); ax.text(150, 55, "≥ 50°: stall onset seen in CFD E16", fontsize=9, color=INK2, va="center")
    ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_ylim(-36, 60)
    ax.set_xlabel("Blade azimuth ψ (deg, CCW from the eccentric; rotor turns clockwise)", fontsize=9.5)
    ax.set_ylabel("Geometric pitch θ (deg, + nose-out)", fontsize=9.5)
    ax.tick_params(labelsize=9)
    ax.set_title(f"Pitch vs azimuth: static pre-set, loaded at {RATED_RPM:.0f} rpm, slot limit (rod 115.08 mm)",
                 loc="left", fontsize=10.5)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.14), fontsize=8.8, ncol=1)
    NUM["schedule_vs_e"] = rows
    save(fig, "w3_pitch_vs_eccentricity")


# ============================================================== W4 vectoring illustration
def _naca(tc=0.15, n=60):
    x = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n)))
    yt = 5 * tc * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    return np.concatenate([x, x[::-1]]), np.concatenate([yt, -yt[::-1]])


def fig_vectoring_views(rotor_angle_deg=20.0, rpm=1880.0):
    nx, ny = _naca(G.tc)
    fig, axs = plt.subplots(2, 2, figsize=(10, 10))
    rec = {}
    for ax, eps_deg in zip(axs.flat, (0, 90, 180, 270)):
        g = G.with_(eps=math.radians(eps_deg))
        sol = v.lom1(g, rpm, "optimistic")
        phi_l = sol["phi_deg"]; phi_c = eps_deg + v.cfd_phi_deg("B0")
        rec[str(eps_deg)] = dict(T=sol["T"], phi_lom1=phi_l, phi_cfd_calibrated=phi_c)
        ax.set_aspect("equal"); ax.axis("off")
        lim = 175; ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.add_patch(Circle((0, 0), G.R * 1e3, fill=False, ec=MUTED, lw=0.9, ls="--"))
        ax.add_patch(Circle((0, 0), 27, fc="#f1eefb", ec=C4, lw=1.0))          # turntable
        E = np.array([g.e * math.cos(g.eps), g.e * math.sin(g.eps)]) * 1e3
        az = np.radians(rotor_angle_deg) + np.arange(4) * math.pi / 2
        th, phi, P, chat, C, _, _ = v._points(az, g)
        for j in range(4):
            Pm, ch = P[:, j] * 1e3, chat[:, j]
            nrm = np.array([-ch[1], ch[0]])
            xs = (G.piv - nx) * G.c * 1e3
            pts = Pm[None, :] + xs[:, None] * ch[None, :] + (ny * G.c * 1e3)[:, None] * nrm[None, :]
            ax.add_patch(Polygon(pts, closed=True, fc="#dfe9f7", ec=C1, lw=1.1, zorder=3))
            Cm = C[:, j] * 1e3
            ax.plot([Pm[0], Cm[0]], [Pm[1], Cm[1]], color=INK2, lw=2.2, zorder=4)      # crank
            ax.plot([Cm[0], E[0]], [Cm[1], E[1]], color=MUTED, lw=1.0, zorder=2)        # rod
            ax.plot(*Pm, "o", ms=3.5, color=INK, zorder=5)
            lab = Pm * 1.33
            ax.text(*lab, f"{math.degrees(th[j]):+.1f}°", ha="center", va="center", fontsize=7.5, color=INK)
        ax.plot(*E, "o", ms=6, color=C4, mec="white", mew=1.0, zorder=6)
        ax.annotate("", xy=E * 1.0, xytext=(0, 0), arrowprops=dict(arrowstyle="-", color=C4, lw=1.4))
        # thrust arrows
        L = 15.0 * sol["T"]
        for ang, col, ls, w in ((phi_l, C2, "-", 3.2), (phi_c, C3, "--", 2.2)):
            tip = L * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
            a = FancyArrowPatch((0, 0), tip, arrowstyle="-|>", mutation_scale=18, color=col, lw=w,
                                linestyle=ls, zorder=7)
            a.set_path_effects([pe.Stroke(linewidth=w + 2.5, foreground="white"), pe.Normal()])
            ax.add_patch(a)
        # rotation sense (clockwise)
        ax.add_patch(FancyArrowPatch((0, 152), (118, 98), connectionstyle="arc3,rad=-0.28", arrowstyle="-|>",
                                     mutation_scale=12, color=INK2, lw=1.1))
        ax.text(80, 145, "Ω (CW)", fontsize=8, color=INK2)
        ax.set_title(f"ε = {eps_deg}°   →   φ_T = {phi_l % 360:.1f}° (LOM-1), {phi_c % 360:.1f}° (CFD offset)\n"
                     f"|T| = {sol['T']:.2f} N (2D, {rpm:.0f} rpm)", fontsize=9.5, color=INK)
    handles = [plt.Line2D([], [], color=C2, lw=3, label="thrust, LOM-1 solver (φ₀ = +21.8°)"),
               plt.Line2D([], [], color=C3, lw=2, ls="--", label="thrust, CFD-calibrated (φ₀ = +0.5°)"),
               plt.Line2D([], [], color=C4, marker="o", lw=1.4, label="eccentric pin at angle ε (e = 14 mm)"),
               plt.Line2D([], [], color=C1, lw=0, marker="s", ms=8, mfc="#dfe9f7", label="blade (NACA 0015) at solved pitch")]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=8.5, bbox_to_anchor=(0.5, 0.0))
    fig.suptitle("Thrust vectoring by turntable angle ε: rotor viewed along its axis, blades and rods drawn from the solver",
                 fontsize=11, x=0.02, ha="left", color=INK)
    fig.subplots_adjust(wspace=0.02, hspace=0.12, bottom=0.07, top=0.92)
    NUM["vectoring_views"] = rec
    save(fig, "w4_vectoring_views")


# ============================================================== W5 control-logic block diagram
def fig_control():
    """two vertical paths (direction | magnitude) so the text stays legible at report width"""
    fig, ax = plt.subplots(figsize=(7.6, 9.4))
    ax.set_xlim(0, 7.6); ax.set_ylim(0, 9.4); ax.axis("off")
    bw, bh, fs = 2.75, 0.78, 9.0
    xL, xR = 0.55, 4.45
    top = [("Desired thrust angle φ_T", "from the flight controller", "#eef4fc"),
           ("ε_cmd = φ_T − φ₀(rpm)", "φ₀ table measured on the test stand", "#eef4fc"),
           ("Pololu #5200 gearmotor", "380 : 1 + encoder, DRV8838 driver;\nposition PID on the Pico 2", "#f1eefb"),
           ("Spur gear 68T / 15T", "4.53 : 1 (m 0.8)", "#f1eefb"),
           ("Turntable + eccentric pin", f"angle ε; e {E_STATIC:.1f} mm static →\n{e_eff(RATED_RPM):.1f} mm loaded at {RATED_RPM:.0f} rpm", "#f1eefb"),
           ("Four-bar linkage", "θ_j(ψ) = θ(ψ − ε)", "#eef4fc")]
    bot = [("Desired |T|", "from the flight controller", "#eef4fc"),
           ("rpm command", f"measured T(rpm) map; governor\nceiling {LIMIT_RPM:.0f} rpm (± {GOV_RPM:.0f} rpm band)", "#eef4fc"),
           ("rpm PI loop", "Pico 2 (RP2350)", "#f9efe9"),
           ("ESC iFlight BLITZ E55", "BLHeli_32, DShot, telemetry;\ncurrent limit set in firmware", "#f9efe9"),
           ("Motor T-Motor V2812", "KV925, 6S", "#f9efe9"),
           ("Belt 16T / 88T, 12 mm", "Gates 2MGT, 5.5 : 1 → rotor Ω", "#f9efe9")]
    ys = [7.25 - i * 1.13 for i in range(6)]
    ax.text(xL + bw / 2, 8.25, "Direction", ha="center", fontsize=11, fontweight="bold", color=C4)
    ax.text(xR + bw / 2, 8.25, "Magnitude", ha="center", fontsize=11, fontweight="bold", color=C2)
    for col_x, items in ((xL, top), (xR, bot)):
        for (t, b, fc), y in zip(items, ys):
            box(ax, col_x, y, bw, bh, t, b, fc=fc, fs=fs)
        for k in range(5):
            arrow(ax, (col_x + bw / 2, ys[k]), (col_x + bw / 2, ys[k + 1] + bh), color=INK)
    # rotor and thrust at the bottom
    yr = 0.35
    box(ax, 1.6, yr, 4.4, 0.9, "Cyclorotor → thrust vector |T|, φ_T",
        f"4 blades, R 110 mm; pitch schedule × Ω²; {DP['T_rated_N']:.2f} N at {RATED_RPM:.0f} rpm", fc="#fdf1e2", ec=C5, fs=fs)
    arrow(ax, (xL + bw / 2, ys[-1]), (2.8, yr + 0.9), color=INK)
    arrow(ax, (xR + bw / 2, ys[-1]), (4.8, yr + 0.9), color=INK)
    # feedbacks
    poly_arrow(ax, [(xL, ys[4] + bh / 2), (0.36, ys[4] + bh / 2), (0.36, ys[2] + bh / 2), (xL, ys[2] + bh / 2)], C4)
    ax.text(0.12, ys[3] + bh / 2, "hall index → homing", fontsize=8.3, color=INK, rotation=90, va="center", ha="center")
    poly_arrow(ax, [(xR + bw, ys[3] + bh / 2), (7.4, ys[3] + bh / 2), (7.4, ys[2] + bh / 2), (xR + bw, ys[2] + bh / 2)], C2)
    ax.text(7.56, (ys[3] + ys[2]) / 2 + bh / 2, "eRPM", fontsize=8.3, color=INK, rotation=90, va="center")
    poly_arrow(ax, [(xR, ys[5] + bh / 2), (3.62, ys[5] + bh / 2), (3.62, ys[1] + bh / 2), (xL + bw, ys[1] + bh / 2)], C3, ls="--")
    ax.text(3.68, (ys[2] + ys[3]) / 2, "rotor\nrpm →\nφ₀, e_eff", fontsize=8.3, color=INK, va="center")
    ax.text(0.05, 9.25, "Control logic of one module", fontsize=12, color=INK, fontweight="bold")
    ax.text(0.05, 9.0, "Direction by turntable angle, magnitude by rotor speed. Rotating ε turns the thrust 1 : 1\n"
            "without changing |T|; rpm changes |T| without turning it.", fontsize=8.6, color=INK2, va="top")
    save(fig, "w5_control_logic")


# ============================================================== numbers for the tables
def numbers():
    # slot range schedule
    NUM["slot_range"] = {f"{e:.1f}": {k: float(x) for k, x in v.schedule_metrics(G.with_(e=e * 1e-3)).items()}
                         for e in (10.0, 12.0, E_STATIC, 14.0, 16.0)}
    NUM["e_eff_rpm"] = E_EFF_RPM
    NUM["amp1_vs_rpm"] = {str(n): float(v.schedule_metrics(G.with_(e=e_eff(n) * 1e-3))["amp1"]) for n in E_EFF_RPM}
    # actuator torque, worst over loaded states and CG / CP cases
    tau = {}
    over = LIMIT_RPM + GOV_RPM                                   # hardest overspeed checked (governor band)
    e_over = round(e_eff(over), 1)
    for e, rpm in ((14.0, RATED_RPM), (e_over, over), (16.0, over)):
        worst = 0.0; mean = 0.0; pin = 0.0
        for bal in (True, False):
            for xcp in (0.0, 0.15 * G.c):
                s = v.load_summary(v.link_loads(G.with_(e=e * 1e-3), rpm, v.pitching_assembly(G, balanced=bal), x_cp=xcp))
                worst = max(worst, s["tau_absmax"]); mean = min(mean, s["tau_mean"]); pin = max(pin, s["F_pin_max"])
        tau[f"e{e:.1f}@{rpm:.0f}"] = dict(tau_absmax=worst, tau_mean_min=mean, F_pin_max=pin)
    NUM["turntable_torque"] = tau
    tt_rate = ACT_NOLOAD_RPM * 6.0 / GEAR                       # deg/s at the turntable, no load (6 V)
    tau_w = tau[f"e{e_over:.1f}@{over:.0f}"]["tau_absmax"]
    servo_tau = tau_w / (GEAR * GEAR_EFF)
    speed_frac = 1 - servo_tau / ACT_STALL_NM                   # linear torque-speed line
    tt_rate_loaded = tt_rate * speed_frac
    acc_t = 0.05                                                # [HYP] servo acceleration / settling allowance
    NUM["actuator"] = dict(
        actuator="Pololu #5200 380:1 + encoder, DRV8838; 6 V data", gear=GEAR, tt_rate_noload_dps=tt_rate, tt_rate_loaded_dps=tt_rate_loaded,
        servo_turns_per_rev=GEAR, stall_at_turntable_Nm=ACT_STALL_NM * GEAR * GEAR_EFF,
        torque_worst_Nm=tau_w, torque_margin=ACT_MAXEFF_NM * GEAR * GEAR_EFF / tau_w,
        torque_margin_basis="max-efficiency torque (not stall)",
        torque_margin_stall_ref=ACT_STALL_NM * GEAR * GEAR_EFF / tau_w,
        encoder_counts_per_turntable_rev=12 * ACT_RATIO * GEAR,
        t90_s=90 / tt_rate_loaded + acc_t, t180_s=180 / tt_rate_loaded + acc_t,
        t90_noload_s=90 / tt_rate, t180_noload_s=180 / tt_rate,
        bw_rate_limited_Hz={str(a): tt_rate_loaded / (2 * math.pi * a) for a in (2, 5, 10, 20)},
        pin_travel_mm={f"{e:.1f}": {"circumference": 2 * math.pi * e, "chord90": math.sqrt(2) * e, "chord180": 2 * e}
                       for e in (E_STATIC, 14.0, 16.0)},
    )
    # magnitude loop: rotor inertia and aerodynamic time constant
    blade_assy = v.pitching_assembly(G)
    # [CALC] blade assemblies at R (+ own pitch inertia), spiders as rods to R (2 x 9.53 g), shaft tube 20 x 17.5
    # (41.54 g at r 10 mm), hubs as discs (2 x 4.13 g, r 13.5 mm), 88T pulley as disc (12.45 g, r 28.0 mm);
    # masses from cad/cyclorotor_v21_1_mass_breakdown.csv
    I_rot = (4 * (blade_assy.m * G.R ** 2 + blade_assy.I_p) + 2 * 0.00953 * G.R ** 2 / 3
             + 0.04154 * 0.010 ** 2 + 2 * 0.00413 * 0.0135 ** 2 / 2 + 0.01245 * 0.0280 ** 2 / 2)
    om = RATED_RPM * 2 * math.pi / 60
    P_shaft = float(DP["P_shaft_W"])                            # design_point.json central shaft power at rated
    Q = P_shaft / om
    tau_aero = I_rot * om / (2 * Q)
    ratio = float(DP["belt_ratio"]); I_c = float(DP["motor_phase_A_exact"][0])
    Tm = Q / (ratio * 0.95)                                     # motor torque at rated (belt 0.95)
    NUM["magnitude_loop"] = dict(I_rotor_kgm2=I_rot, Q_rated_Nm=Q, tau_open_s=tau_aero,
                                 f_open_Hz=1 / (2 * math.pi * tau_aero),
                                 rotor_torque_headroom_Nm=Tm * ratio * (BURST_A / I_c - 1) * 0.9,
                                 dT_dt_frac_per_s=None)
    hr = NUM["magnitude_loop"]["rotor_torque_headroom_Nm"]
    NUM["magnitude_loop"]["t_10pct_rpm_step_s"] = 0.1 * om * I_rot / hr
    # vectoring map check at rated
    o = v.lom1(G, RATED_RPM, "optimistic"); o2 = v.lom1(G, RATED_RPM, "conservative")
    NUM["rated_lom1"] = dict(T_opt=o["T"], T_cons=o2["T"], phi0_opt=o["offset_deg"], phi0_cons=o2["offset_deg"])


def main():
    numbers()
    fig_methodology(); fig_pitch_blades(); fig_pitch_ecc(); fig_vectoring_views(); fig_control()

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(x) for x in o]
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        return o
    (OUT / "workflow_numbers.json").write_text(json.dumps(clean(NUM), indent=1))
    print(json.dumps(clean(NUM), indent=1))


if __name__ == "__main__":
    main()
