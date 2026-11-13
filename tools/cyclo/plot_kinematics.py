"""Figures and numbers for docs/research/kinematics_vectoring_report.md.

Run from the repository root:   python -m tools.cyclo.plot_kinematics   (or python tools/cyclo/plot_kinematics.py)
Writes PNG (200 dpi) + PDF figures and results.json to docs/research/figures/kinematics/.
Everything is computed from tools/cyclo/vectoring.py (KIN-V18, LOAD-1, VEC-1); nothing is typed in
by hand except the CFD points, which come from vectoring.CFD_2D.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from cyclo import vectoring as v          # noqa: E402
    from cyclo.aero import Rotor              # noqa: E402
else:
    from . import vectoring as v
    from .aero import Rotor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "figures" / "kinematics"

# reference categorical palette (light), fixed order; text in ink tokens
C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "lines.linewidth": 2.0, "legend.frameon": False,
    "legend.fontsize": 8, "figure.dpi": 100, "savefig.bbox": "tight",
})
G = v.GEOM
RPM_CFD, RPM_RATED = 1880.0, 2290.0
R = {}  # results.json


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200)
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)


def deg_axis(ax, lab="Blade azimuth ψ (deg, CCW from +x = eccentric direction)"):
    ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_xlabel(lab)


# ------------------------------------------------------------------ 1 pitch schedule
def fig_schedule():
    az = v.az_grid(3600); azd = np.degrees(az)
    th = np.degrees(v.pitch(az))
    h = v.harmonics(G)
    R["schedule"] = h | {"top": th.max(), "bot": th.min()}
    rot = np.radians(np.linspace(0, 360, 721))
    thb = np.degrees(v.blade_pitches(rot))
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
    a = ax[0]
    a.plot(azd, th, color=C1, label="Exact four-bar (v18, e = 14, L = 115.08 mm)")
    # pitch_harmonics returns phase with theta ~ amp cos(k psi - phase) (see report section 2.2)
    fh = h["mean_deg"] + h["amp1_deg"] * np.cos(az - np.radians(h["phase1_deg"]))
    a.plot(azd, fh, color=C2, lw=1.4, ls="--", label=f"Mean + 1st harmonic ({h['mean_deg']:.2f}° + {h['amp1_deg']:.2f}°)")
    a.axhline(0, color=MUTED, lw=0.8)
    i1, i2 = np.argmax(th), np.argmin(th)
    a.plot(azd[i1], th[i1], "o", ms=6, color=C1, mec="white", mew=1.5)
    a.plot(azd[i2], th[i2], "o", ms=6, color=C1, mec="white", mew=1.5)
    a.annotate(f"+{th[i1]:.2f}° at ψ = {azd[i1]:.1f}°", (azd[i1], th[i1]), (40, 47.5), color=INK, fontsize=8)
    a.annotate(f"{th[i2]:.2f}° at ψ = {azd[i2]:.1f}°", (azd[i2], th[i2]), (205, -35.5), color=INK, fontsize=8)
    deg_axis(a); a.set_ylabel("Geometric pitch θ (deg, + = nose-out)")
    a.set_ylim(-38, 64); a.legend(loc="upper right", fontsize=7.5)
    a.set_title("Pitch schedule θ(ψ), CAD-exact")
    b = ax[1]
    for j, col in enumerate((C1, C2, C3, C4)):
        b.plot(np.degrees(rot), thb[j], color=col, lw=1.6, label=f"Blade {j + 1} (ψ₀ = {90 * j}°)")
    b.set_xlim(0, 360); b.set_xticks(range(0, 361, 90)); b.set_xlabel("Rotor angle (deg, CAD rotor angle θ_r)")
    b.set_ylabel("θ (deg)"); b.set_ylim(-35, 62); b.legend(ncol=2, loc="upper center")
    b.set_title("All four blades (same schedule, 90° apart)")
    save(fig, "fig01_pitch_schedule")


# ------------------------------------------------------------------ 2 harmonics
def fig_harmonics():
    h = R["schedule"]
    ks = np.arange(1, 7); amps = [h[f"amp{k}_deg"] for k in ks]
    fig, ax = plt.subplots(figsize=(5, 3.1))
    ax.bar(ks, amps, width=0.55, color=C1)
    for k, a in zip(ks, amps):
        ax.text(k, a * 1.15, f"{a:.2f}°", ha="center", color=INK, fontsize=8)
    ax.set_yscale("log"); ax.set_ylim(0.01, 100); ax.set_xticks(ks)
    ax.set_xlabel("Harmonic k (per rev)"); ax.set_ylabel("Amplitude (deg, log)")
    ax.set_title(f"Harmonic content (mean {h['mean_deg']:.2f}° nose-out)")
    ax.grid(axis="x", visible=False)
    save(fig, "fig02_harmonics")


# ------------------------------------------------------------------ 3 rates
def fig_rates():
    fig, ax = plt.subplots(2, 1, figsize=(6.5, 5), sharex=True)
    R["rates"] = {}
    for rpm, col in ((RPM_CFD, C2), (RPM_RATED, C1)):
        az, th, td, tdd = v.pitch_rates(rpm)
        kp = v.reduced_pitch_rate(td, rpm)
        R["rates"][str(int(rpm))] = dict(theta_dot_max_dps=float(np.degrees(np.abs(td).max())),
                                         theta_ddot_max_rads2=float(np.abs(tdd).max()),
                                         kp_max=float(np.abs(kp).max()), f_Hz=rpm / 60.0)
        ax[0].plot(np.degrees(az), np.degrees(td) / 1e3, color=col, label=f"{rpm:.0f} rpm")
        ax[1].plot(np.degrees(az), tdd / 1e3, color=col, label=f"{rpm:.0f} rpm")
    ax[0].set_ylabel("Pitch rate dθ/dt (10³ deg/s)"); ax[0].legend(loc="upper right")
    ax[1].set_ylabel("Pitch accel. d²θ/dt² (10³ rad/s²)")
    deg_axis(ax[1]); ax[0].set_title("Pitch rate and acceleration along the blade path (CW rotation)")
    save(fig, "fig03_pitch_rate_accel")


# ------------------------------------------------------------------ 4 transmission angle
def fig_transmission():
    az = v.az_grid(1440)
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    R["transmission"] = {}
    for e_mm, col in ((12, C3), (14, C1), (16, C2)):
        g = G.with_(e=e_mm * 1e-3)
        mu = np.degrees(v.transmission_angle(az, g))
        R["transmission"][str(e_mm)] = dict(mu_min=float(mu.min()), mu_max=float(mu.max()),
                                            sin_min=float(np.abs(np.sin(np.radians(mu))).min()),
                                            closure_cos_max=float(np.abs(v.closure_cos(az, g)).max()))
        ax.plot(np.degrees(az), mu, color=col, label=f"e = {e_mm} mm (L = 115.08)")
    ax.axhspan(140, 180, color=C2, alpha=0.08, lw=0); ax.axhspan(0, 40, color=C2, alpha=0.08, lw=0)
    ax.axhline(90, color=MUTED, lw=0.8, ls=":")
    ax.text(5, 143, "outside 40–140° guideline", color=INK2, fontsize=8)
    ax.set_ylim(30, 160); deg_axis(ax); ax.set_ylabel("Transmission angle μ (deg)")
    ax.set_title("Crank–rod transmission angle"); ax.legend(loc="lower right")
    save(fig, "fig04_transmission_angle")


# ------------------------------------------------------------------ 5 e-L design map
def fig_map():
    es = np.linspace(0.5, 20, 79) * 1e-3
    Ls = np.linspace(105, 125, 81) * 1e-3
    top = np.full((Ls.size, es.size), np.nan); mean = top.copy(); mumax = top.copy()
    for i, L in enumerate(Ls):
        for j, e in enumerate(es):
            g = G.with_(e=e, L=L)
            if v.closes(g):
                m = v.schedule_metrics(g, 360)
                top[i, j], mean[i, j], mumax[i, j] = m["top"], m["mean"], max(m["mu_max"], 180 - m["mu_min"])
    E, LL = np.meshgrid(es * 1e3, Ls * 1e3)
    fig, ax = plt.subplots(figsize=(6.8, 5))
    cs = ax.contour(E, LL, top, levels=[20, 30, 40, 45, 50, 55, 60], colors=C1, linewidths=1.2)
    ax.clabel(cs, fmt="+%d°", fontsize=7)
    cm = ax.contour(E, LL, mean, levels=[-5, 0, 5, 10, 15], colors=C3, linewidths=1.0, linestyles="--")
    ax.clabel(cm, fmt="mean %d°", fontsize=7)
    ax.contourf(E, LL, mumax, levels=[140, 180], colors=[C2], alpha=0.12)
    ee = np.linspace(0, 20, 50)
    ax.plot(ee, G.R * 1e3 + ee - G.a * 1e3, color=INK, lw=1.2)
    ax.plot(ee, G.R * 1e3 - ee + G.a * 1e3, color=INK, lw=1.2)
    ax.text(15.6, 119.6, "no closure above L = R − e + a", color=INK, fontsize=7, rotation=-36)
    ax.plot([12, 16], [115.08, 115.08], color=INK2, lw=4, alpha=0.35, solid_capstyle="round")
    ax.plot(14, 115.08, "o", ms=9, color=C1, mec="white", mew=1.5, label="v18 as built (14, 115.08)")
    for k, mk in (("E15", "s"), ("E16", "D")):
        d = v.CFD_2D[k]
        ax.plot(d["e"] * 1e3, d["L"] * 1e3, mk, ms=7, color=C2, mec="white", mew=1.2, label=f"CFD {k}")
    eb = np.arange(10, 18.1, 1.0)
    Lb = [v.rod_length_for_bias(e * 1e-3, R["schedule"]["mean_deg"]) * 1e3 for e in eb]
    R["bias_held_rods_mm"] = dict(zip([f"{e:.0f}" for e in eb], Lb))
    ax.plot(eb, Lb, color=C4, lw=1.4, label=f"rod length holding mean = {R['schedule']['mean_deg']:.2f}°")
    ax.set_xlim(0, 20); ax.set_ylim(105, 125)
    ax.set_xlabel("Eccentricity e (mm)"); ax.set_ylabel("Rod length L (mm)")
    ax.set_title("Design map: closure window, top pitch (blue), mean pitch (green)\n"
                 "orange: transmission angle outside 40–140°; grey bar: slotted eccentric 12–16 mm\n"
                 "(lower closure bound L = R + e − a lies below the plotted range)", fontsize=9)
    ax.legend(loc="lower left", fontsize=7, framealpha=0.9, frameon=True)
    save(fig, "fig05_design_map_e_L")


# ------------------------------------------------------------------ 6 sensitivity
def fig_sensitivity():
    R["sensitivity_v18"] = v.sensitivity(G)
    es = np.arange(4, 19.01, 0.5)
    fixed = [v.schedule_metrics(G.with_(e=e * 1e-3)) for e in es]
    held = [v.schedule_metrics(G.with_(e=e * 1e-3, L=v.rod_length_for_bias(e * 1e-3, R["schedule"]["mean_deg"])))
            for e in es]
    R["e_sweep_fixed_rod"] = {f"{e:.1f}": {k: float(m[k]) for k in ("top", "bot", "mean", "amp1", "mu_min", "mu_max")}
                              for e, m in zip(es, fixed) if abs(e - round(e)) < 1e-9}
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for key, col, lab in (("top", C1, "max (nose-out)"), ("bot", C2, "min (nose-in)"), ("mean", C3, "mean")):
        ax[0].plot(es, [m[key] for m in fixed], color=col, label=f"{lab}, L fixed 115.08")
        ax[0].plot(es, [m[key] for m in held], color=col, ls="--", lw=1.4, label=f"{lab}, L re-tuned (mean held)")
    ax[0].axvspan(12, 16, color=MUTED, alpha=0.12, lw=0); ax[0].axvline(14, color=MUTED, lw=0.8)
    ax[0].axhline(50, color=C2, lw=0.8, ls=":"); ax[0].text(4.2, 51, "50° stall onset seen in CFD E16", fontsize=7, color=INK2)
    ax[0].set_xlabel("Eccentricity e (mm)"); ax[0].set_ylabel("Pitch (deg)")
    ax[0].set_title("Schedule vs eccentricity"); ax[0].legend(fontsize=6.5, ncol=2, loc="upper left")
    ax[0].set_ylim(-45, 85)
    Ls = np.linspace(110, 120, 41)
    mL = [v.schedule_metrics(G.with_(L=L * 1e-3)) for L in Ls]
    for key, col in (("top", C1), ("bot", C2), ("mean", C3)):
        ax[1].plot(Ls, [m[key] for m in mL], color=col, label=key)
    ax[1].axvline(115.08, color=MUTED, lw=0.8)
    ax[1].set_xlabel("Rod length L (mm), e = 14"); ax[1].set_ylabel("Pitch (deg)")
    ax[1].set_title("Schedule vs rod length (rod tolerance)"); ax[1].legend()
    save(fig, "fig06_sensitivity")


# ------------------------------------------------------------------ 7 loads
def fig_loads():
    cases = [("balanced CG, x_cp = 0", True, 0.0, C1), ("CG 5 mm aft (as modelled), x_cp = 0", False, 0.0, C2),
             ("balanced CG, x_cp = 0.15c aft", True, 0.15 * G.c, C3)]
    R["loads"] = {}
    asm = v.pitching_assembly(G)
    R["pitching_assembly"] = dict(m_g=asm.m * 1e3, x_cg_mm=asm.x_cg * 1e3, I_p_kgm2=asm.I_p)
    fig, ax = plt.subplots(1, 3, figsize=(12.5, 3.6), gridspec_kw={"wspace": 0.38})
    for lab, bal, xcp, col in cases:
        for rpm in (RPM_CFD, RPM_RATED):
            L = v.link_loads(G, rpm, v.pitching_assembly(G, balanced=bal), x_cp=xcp)
            R["loads"][f"{lab} @ {rpm:.0f}"] = v.load_summary(L)
            if rpm == RPM_RATED:
                ax[0].plot(np.degrees(L["az"]), L["T_rod"], color=col, label=lab)
                ax[1].plot(np.degrees(L["az"]), np.linalg.norm(L["F_pin"], axis=0), color=col)
                ax[2].plot(np.degrees(L["az"]), L["tau_tt"], color=col)
    deg_axis(ax[0], "Blade azimuth ψ (deg)"); ax[0].set_ylabel("Rod tension (N, + = pull)")
    ax[0].set_title(f"Rod force, one blade, {RPM_RATED:.0f} rpm"); ax[0].legend(fontsize=6.5, loc="lower left")
    ax[0].axhline(0, color=MUTED, lw=0.8)
    for a in ax[1:]:
        a.set_xlim(0, 360); a.set_xticks(range(0, 361, 90)); a.set_xlabel("Rotor angle (deg)")
    ax[1].set_ylabel("|F| on eccentric pin (N)"); ax[1].set_title("Eccentric-pin resultant (4 rods)")
    ax[1].set_ylim(0, None)
    ax[2].set_ylabel("Torque on turntable (N·m)"); ax[2].set_title("Turntable (servo) torque")
    ax[2].axhline(0, color=MUTED, lw=0.8)
    save(fig, "fig07_link_loads")


# ------------------------------------------------------------------ 8 vectoring map
def fig_vectoring():
    eps = np.arange(0, 360, 15.0)
    R["vectoring"] = {}
    fig = plt.figure(figsize=(11, 4.2))
    a = fig.add_subplot(1, 2, 1)
    p = fig.add_subplot(1, 2, 2, projection="polar")
    for (cal, rpm), col, ls in ((("optimistic", RPM_CFD), C1, "-"), (("conservative", RPM_CFD), C4, "-"),
                                (("optimistic", RPM_RATED), C1, "--")):
        m = v.vectoring_map(eps, G, rpm, cal)
        key = f"{cal} @ {rpm:.0f}"
        R["vectoring"][key] = dict(T_mean=float(m[:, 1].mean()), T_ptp_pct=float(np.ptp(m[:, 1]) / m[:, 1].mean() * 100),
                                   offset_mean=float(m[:, 3].mean()), offset_ptp=float(np.ptp(m[:, 3])),
                                   P_shaft=float(m[:, 4].mean()))
        phi = np.degrees(np.unwrap(np.radians(m[:, 2])))
        phi = phi - 360 * np.round((phi[0] - m[0, 0]) / 360)
        a.plot(m[:, 0], phi, color=col, ls=ls, marker="o", ms=3.5,
               label=f"LOM-1 {cal}, {rpm:.0f} rpm (offset {m[:, 3].mean():+.1f}°)")
        if ls == "-":
            p.plot(np.radians(np.append(m[:, 2], m[0, 2])), np.append(m[:, 1], m[0, 1]), color=col, lw=1.5,
                   label=f"LOM-1 {cal} {rpm:.0f} rpm, |T| = {m[:, 1].mean():.2f} N")
            for row in m[::2]:
                p.annotate("", xy=(math.radians(row[2]), row[1]), xytext=(0, 0),
                           arrowprops=dict(arrowstyle="-|>", color=col, lw=0.8, alpha=0.6))
    cfd = v.cfd_phi_deg("B0")
    a.plot([0], [cfd], "D", ms=8, color=C2, mec="white", mew=1.2, label=f"2D CFD B0 (ε = 0): {cfd:+.1f}°")
    a.plot([0, 360], [0, 360], color=MUTED, lw=0.8, ls=":")
    a.text(285, 255, "φ = ε", color=INK2, fontsize=8)
    a.set_xlim(0, 360); a.set_xticks(range(0, 361, 45)); a.set_yticks(range(-45, 361, 45))
    a.set_xlabel("Eccentric (turntable) angle ε (deg)"); a.set_ylabel("Thrust direction φ (deg, CCW from +x)")
    a.set_title("Thrust direction follows the eccentric 1 : 1"); a.legend(fontsize=7, loc="upper left")
    T_cfd = math.hypot(v.CFD_2D["B0"]["Fx"], v.CFD_2D["B0"]["Fy"])
    p.plot([math.radians(cfd)], [T_cfd], "D", ms=7, color=C2, mec="white", label=f"2D CFD B0: {T_cfd:.2f} N")
    p.set_title("Thrust vector for ε = 0…345° (1880 rpm, 2D)", pad=14)
    p.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0.62, -0.12))
    p.tick_params(colors=INK2)
    save(fig, "fig08_vectoring_map")


# ------------------------------------------------------------------ 9 magnitude vs e
def fig_magnitude():
    es = np.arange(2, 19.01, 1.0)
    out = {}
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    for cal, col in (("optimistic", C1), ("conservative", C4)):
        for policy, ls in (("fixed", "-"), ("held", "--")):
            T, P, off = [], [], []
            for e in es:
                g = G.with_(e=e * 1e-3)
                if policy == "held":
                    g = g.with_(L=v.rod_length_for_bias(e * 1e-3, R["schedule"]["mean_deg"]))
                o = v.lom1(g, RPM_CFD, cal)
                T.append(o["T"]); P.append(o["P_shaft"]); off.append(o["offset_deg"])
            out[f"{cal}/{policy}"] = dict(e=list(es), T=T, P=P, offset=off)
            lab = f"LOM-1 {cal}, L {'fixed 115.08' if policy == 'fixed' else 're-tuned'}"
            ax[0].plot(es, T, color=col, ls=ls, label=lab)
            ax[1].plot(es, np.array(T) / np.array(P), color=col, ls=ls)
            ax[2].plot(es, off, color=col, ls=ls)
    for k, mk in (("B0", "o"), ("E15", "s"), ("E16", "D")):
        d = v.CFD_2D[k]; T = math.hypot(d["Fx"], d["Fy"])
        ax[0].plot(d["e"] * 1e3, T, mk, color=C2, ms=7, mec="white", label=f"2D CFD {k}")
        ax[1].plot(d["e"] * 1e3, T / d["P"], mk, color=C2, ms=7, mec="white")
        ax[2].plot(d["e"] * 1e3, v.cfd_phi_deg(k), mk, color=C2, ms=7, mec="white")
    # LOM-1 with first-harmonic-only schedule at e = 14 (reconciles CFD report's 7.8-9.2 N)
    h = R["schedule"]; fb = v.fourbar(G)
    first = {}
    for cal in v.CALIBRATIONS:
        th1 = lambda psi: math.radians(h["amp1_deg"]) * np.cos(-np.asarray(psi) - math.radians(h["phase1_deg"]))
        o = v.lom1_solve(Rotor(G.N, G.R, G.c, G.b, th1, v.CALIBRATIONS[cal], e_span=1.0), RPM_CFD)
        nob = lambda psi: fb.pitch(-np.asarray(psi)) - math.radians(h["mean_deg"])
        o2 = v.lom1_solve(Rotor(G.N, G.R, G.c, G.b, nob, v.CALIBRATIONS[cal], e_span=1.0), RPM_CFD)
        first[cal] = dict(first_harmonic_only_T=o["T"], exact_minus_mean_T=o2["T"],
                          first_harmonic_only_hover_T=o["hover_T"], first_harmonic_hover_residual=o["hover_residual"])
    R["lom1_schedule_variants_e14"] = first
    R["magnitude_vs_e"] = out
    for a in ax:
        a.axvspan(12, 16, color=MUTED, alpha=0.12, lw=0); a.set_xlabel("Eccentricity e (mm)")
    ax[0].set_ylabel("Thrust, 2D (N)"); ax[0].set_title(f"Thrust magnitude, {RPM_CFD:.0f} rpm")
    ax[0].legend(fontsize=6.5, loc="upper left")
    ax[1].set_ylabel("T / P (N/W)"); ax[1].set_title("Power loading (LOM-1 shaft, CFD aero)")
    ax[2].set_ylabel("Offset φ − ε (deg)"); ax[2].set_title("Vectoring offset vs eccentricity")
    ax[2].axhline(0, color=MUTED, lw=0.8)
    save(fig, "fig09_thrust_vs_eccentricity")


# ------------------------------------------------------------------ 10 actuator
def fig_actuator():
    worst = max(abs(s["tau_absmax"]) for s in R["loads"].values())
    ratios = [(v.gear_ratio(G), C2, "4.5 : 1 (CAD envelope)"), (3.0, C4, "3 : 1"), (2.0, C1, "2 : 1"), (1.0, C3, "1 : 1")]
    rng = np.linspace(0, 90, 91)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for r, col, lab in ratios:
        ax[0].plot(rng, 2 * rng * r, color=col, label=lab)
    for lim, txt in ((120, "120° servo"), (180, "180° servo")):
        ax[0].axhline(lim, color=MUTED, lw=0.9, ls="--"); ax[0].text(62, lim + 6, txt, color=INK2, fontsize=8)
    ax[0].axvline(19, color=MUTED, lw=0.8, ls=":"); ax[0].text(20, 260, "showcase:\n12° fwd + 7° yaw", color=INK2, fontsize=7)
    ax[0].set_ylim(0, 820); ax[0].set_xlim(0, 90)
    ax[0].set_xlabel("Thrust-vector range ± (deg)"); ax[0].set_ylabel("Servo travel needed (deg)")
    ax[0].set_title("Servo travel vs vector range"); ax[0].legend(title="servo : turntable", title_fontsize=7)
    tt = np.linspace(0, 0.5, 2)
    rows = []
    for r, col, lab in ratios:
        req = v.actuator_requirements(30.0, 0.2, worst, r)
        rows.append((lab, req))
        ax[1].bar(lab.split(" (")[0], req["servo_torque_kgcm"], color=col, width=0.55)
        ax[1].text(lab.split(" (")[0], req["servo_torque_kgcm"] + 0.05, f"{req['servo_torque_kgcm']:.2f}", ha="center",
                   fontsize=8, color=INK)
    ax[1].set_ylabel("Servo torque incl. SF 2 (kg·cm)")
    ax[1].set_title(f"Holding torque at the servo (|τ_tt| max {worst:.3f} N·m, {RPM_RATED:.0f} rpm)")
    ax[1].grid(axis="x", visible=False)
    R["actuator"] = {lab: req for lab, req in rows}
    R["actuator_tau_tt_worst_Nm"] = worst
    R["actuator_table"] = {f"{rng_:.0f}": {f"{r:.1f}": v.actuator_requirements(rng_, 0.2, worst, r)
                                           for r, *_ in ratios} for rng_ in (15, 20, 30, 45, 90)}
    save(fig, "fig10_actuator")


def main():
    fig_schedule(); fig_harmonics(); fig_rates(); fig_transmission(); fig_map(); fig_sensitivity()
    fig_loads(); fig_vectoring(); fig_magnitude(); fig_actuator()
    R["closure"] = dict(L_limits_mm=[x * 1e3 for x in v.closure_L_limits(G)], e_max_mm=v.closure_e_limit(G) * 1e3)
    R["cfd_phi_deg"] = {k: v.cfd_phi_deg(k) for k in v.CFD_2D}
    R["lom1_e14"] = {f"{c} @ {rpm:.0f}": {k: float(x) for k, x in v.lom1(G, rpm, c).items() if not k.startswith("_")}
                     for c in v.CALIBRATIONS for rpm in (RPM_CFD, RPM_RATED)}

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(x) for x in o]
        if isinstance(o, (np.floating, np.integer)):
            return float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    (OUT / "results.json").write_text(json.dumps(clean(R), indent=1))
    print(json.dumps(clean({k: R[k] for k in ("schedule", "rates", "transmission", "closure", "pitching_assembly",
                                              "loads", "vectoring", "cfd_phi_deg", "lom1_schedule_variants_e14",
                                              "bias_held_rods_mm", "sensitivity_v18", "actuator_tau_tt_worst_Nm")}), indent=1))


if __name__ == "__main__":
    main()
