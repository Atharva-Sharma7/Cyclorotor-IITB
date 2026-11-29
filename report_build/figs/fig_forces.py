"""Force-based figures: N5 (thrust history and blade forces), N6 (numerical checks), N7 (thrust and power vs rpm).
Inputs: data/forces/*.csv written by cfd_forces.cache_all(); numbers from facts.py."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402

import facts as F  # noqa: E402
from style import PALETTE as P, SERIES, save, setup  # noqa: E402

D = ROOT / "data" / "forces"
OMEGA, PERIOD = 239.1799206933029, 60 / 2284
AZ0 = {1: 0.0, 2: 90.0, 3: 180.0, 4: 270.0}        # blade azimuth at t = 0, CCW from the thrust axis (+x)


def blade_psi(t, j):
    """Blade position from the top of the orbit, positive in the direction of rotation (rotor turns clockwise)."""
    az = AZ0[j] - np.degrees(OMEGA * t)
    return np.mod(-az, 360.0)


def n5():
    tot = pd.read_csv(D / "og_prod_total.csv")
    pr = pd.read_csv(D / "og_prod_per_rev.csv")
    bl = pd.read_csv(D / "og_prod_blades.csv")
    fig = plt.figure(figsize=(6.8, 7.6))
    gs = fig.add_gridspec(3, 4, height_ratios=[1.15, 0.85, 1.15], hspace=0.62, wspace=0.32)
    ax = fig.add_subplot(gs[0, :])
    turns = tot["t"] / PERIOD
    ax.plot(turns, tot["Fx"], lw=0.5, color=P["blue"], label="instantaneous force along the thrust axis")
    ax.plot(pr["rev"] - 0.5, pr["T_N"], "o", ms=5, color=P["vermillion"], mec="white", mew=1.0,
            label=f"turn-averaged thrust |F| (last two turns: {F.t('T2D_2284')}, 2D-equivalent)")
    ax.axhline(F.v("T2D_2284"), color=P["ink"], lw=0.8, ls="--")
    ax.set_xlim(0, 12); ax.set_ylim(-20, 55)
    ax.set_xlabel("rotor turns (2 turns of speed ramp, then 2284 rpm)"); ax.set_ylabel("force (N)")
    ax.set_title("(a) Thrust history, production 2D CFD, 2284 rpm", loc="left")
    ax.legend(loc="upper right", fontsize=7.5, ncol=1)
    last = bl[bl["t"] > bl["t"].iloc[-1] - 2 * PERIOD]
    for j in range(1, 5):
        a = fig.add_subplot(gs[1, j - 1])
        a.plot(last["t"] / PERIOD, last[f"Fx{j}"], lw=0.7, color=SERIES[j - 1])
        a.text(0.04, 0.9, f"blade {j}", transform=a.transAxes, fontsize=8, color=P["ink"])
        a.set_xlim(10, 12); a.set_ylim(-25, 25)
        a.set_xlabel("turns", fontsize=8)
        if j == 1:
            a.set_ylabel("force (N)")
        else:
            a.set_yticklabels([])
    fig.text(0.125, 0.607, "(b) Force on each blade along the thrust axis, last two turns", fontsize=9.5)
    ax = fig.add_subplot(gs[2, :])
    for j in range(1, 5):
        psi = blade_psi(last["t"].to_numpy(), j)
        o = np.argsort(psi)
        ax.plot(psi[o], last[f"Fx{j}"].to_numpy()[o], lw=0.9, color=SERIES[j - 1], label=f"blade {j}", alpha=0.85)
    ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_ylim(-25, 25)
    ax.set_xlabel("blade position ψ from the top of the orbit, in the direction of rotation (°)")
    ax.set_ylabel("force (N)")
    ax.set_title("(c) The same forces against blade position: the four blades load identically", loc="left")
    ax.legend(ncol=4, fontsize=7.5, loc="upper right")
    return save(fig, "N5_thrust_history_blades")


def n6():
    runs = [("og_prod", "production (248k cells)"), ("og_prod_rerun", "production re-run"),
            ("og_medium", "finer grid (446k cells, maxCo 17)"), ("og_dtcheck", "half time step (restart)"),
            ("og_outer6", "6 outer iterations (restart)")]
    fig, axs = plt.subplots(2, 2, figsize=(6.8, 5.6), gridspec_kw=dict(hspace=0.55, wspace=0.32))
    for k, (name, lab) in enumerate(runs):
        d = pd.read_csv(D / f"{name}_per_rev.csv")
        d = d[d["rev"] >= 5]
        kw = dict(color=SERIES[k], lw=1.2, marker="o", ms=4.5, mec="white", mew=0.8, label=lab)
        if name == "og_prod_rerun":
            kw.update(ls="--")
        axs[0, 0].plot(d["rev"], d["T_N"], **kw)
        axs[0, 1].plot(d["rev"], d["P_W"], **kw)
    for a, q, u in ((axs[0, 0], "turn-averaged thrust (N)", "(a) Thrust per turn"),
                    (axs[0, 1], "turn-averaged input power (W)", "(b) Power per turn (incl. pitching work)")):
        a.axvspan(6.5, 8.5, color="#EEEEEE", zorder=0); a.axvspan(10.5, 12.5, color="#F6F6F6", zorder=0)
        a.set_xlabel("rotor turn"); a.set_ylabel(q); a.set_title(u, loc="left"); a.set_xlim(4.5, 14.5)
        a.set_xticks(range(5, 15))
    axs[0, 0].text(7.5, 11.62, "grid\nwindow", ha="center", fontsize=7, color=P["ink"])
    axs[0, 0].text(11.5, 11.62, "reference\nwindow", ha="center", fontsize=7, color=P["ink"])
    axs[0, 0].set_ylim(11.5, 13.6); axs[0, 1].set_ylim(170, 222)
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, fontsize=7.2, bbox_to_anchor=(0.5, 1.02))
    for a, keys, tot_key, title in ((axs[1, 0], ["U_T_stat", "U_T_grid", "U_T_dt", "U_T_outer"], "U_T", "(c) Thrust uncertainty, U_T"),
                                    (axs[1, 1], ["U_P_stat", "U_P_grid", "U_P_dt", "U_P_outer"], "U_P", "(d) Power uncertainty, U_P")):
        names = ["cycle statistics", "grid + time step\n(two-grid index)", "time step alone", "outer iterations",
                 "total\n(root-sum-square)"]
        vals = [F.v(k) for k in keys] + [F.v(tot_key)]
        cols = [P["grey"]] * 4 + [P["blue"]]
        y = np.arange(len(vals))[::-1]
        a.barh(y, vals, color=cols, height=0.6)
        for yy, vv in zip(y, vals):
            a.text(vv + max(vals) * 0.02, yy, f"{vv:.2f} %" if vv < 10 else f"{vv:.1f} %", va="center", fontsize=7.5,
                   color=P["ink"])
        a.set_yticks(y); a.set_yticklabels(names if tot_key == "U_T" else [], fontsize=7.2); a.set_xlim(0, max(vals) * 1.3)
        a.set_xlabel("% of the production value"); a.set_title(title, loc="left"); a.grid(axis="y", visible=False)
    return save(fig, "N6_numerical_checks")


def n7():
    n = np.linspace(1500, 2700, 241)
    Tc, Tl, Th = (np.array(x) for x in zip(*[F.thrust(r, trim=False) for r in n]))
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.2), gridspec_kw=dict(wspace=0.34))
    a = axs[0]
    a.fill_between(n, Tl, Th, color=P["blue"], alpha=0.16, lw=0, label="3D band (k_T 0.90-1.00, U_T 4.86 %)")
    a.plot(n, Tc, color=P["blue"], lw=2, label="3D central (k_T 0.95)")
    a.plot([1880, 2284], [F.v("T2D_1880"), F.v("T2D_2284")], "o", mfc="white", mec=P["vermillion"], mew=1.6, ms=7,
           label="2D CFD, production O-grid")
    a.axhline(10, color=P["ink"], lw=0.9, ls=":")
    a.text(1510, 10.25, "requirement 10 N", fontsize=7.5, color=P["ink"])
    for g in (a, axs[1]):
        g.axvspan(F.v("rpm_low"), F.v("rpm_top"), color=P["green"], alpha=0.25, lw=0)
    a.annotate(f"governed {F.t('rpm_band')}:\n{F.t('T_2485_c')} at 2485 rpm\n(low edge {F.t('T_2485_low')})",
               xy=(2485, F.v("T_2485_c")), xytext=(2195, 4.7), fontsize=7.0, color=P["ink"],
               arrowprops=dict(arrowstyle="-", color=P["ink"], lw=0.6))
    a.set_xlabel("rotor speed (rpm)"); a.set_ylabel("thrust (N)"); a.set_ylim(4, 19); a.set_xlim(1500, 2700)
    a.set_title("(a) Thrust", loc="left"); a.legend(fontsize=6.8, loc="upper left")
    s = (n / 2284) ** 3
    pl, pc, ph = (F.PB[0] * s, F.PB[1] * s, F.PB[2] * s)
    a = axs[1]
    a.fill_between(n, pl, ph, color=P["vermillion"], alpha=0.14, lw=0, label="shaft band (k_P 1.15-1.55, U_P 24.2 %)")
    a.plot(n, pc, color=P["vermillion"], lw=2, label="shaft central (k_P 1.35, 10 % losses)")
    a.plot([1880, 2284], [F.v("P2D_1880"), F.v("P2D_2284")], "o", mfc="white", mec=P["blue"], mew=1.6, ms=7,
           label="2D CFD input power")
    a.annotate(f"{F.t('shaft_2495_c')} at 2495 rpm\n(band {F.t('shaft_2495_band')})", xy=(2495, F.v("shaft_2495_c")),
               xytext=(2290, 40), fontsize=7.0, color=P["ink"], arrowprops=dict(arrowstyle="-", color=P["ink"], lw=0.6))
    a.set_xlabel("rotor speed (rpm)"); a.set_ylabel("power (W)"); a.set_xlim(1500, 2700); a.set_ylim(0, 700)
    a.set_title("(b) Shaft power", loc="left"); a.legend(fontsize=6.8, loc="upper left")
    return save(fig, "N7_thrust_power_rpm")


if __name__ == "__main__":
    setup()
    for f in (n5, n6, n7):
        print("wrote", f())
