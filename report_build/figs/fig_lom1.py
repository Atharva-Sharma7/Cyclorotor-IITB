"""LOM-1 (tuned low-order model, 2D-equivalent) figures: N8 (thrust and power against top pitch amplitude at a
FIXED rod length, with the screening CFD points labelled by their own rod lengths, audit H08) and A6 (thrust
against rpm for e = 12-16 mm). LOM-1 thrust scales exactly with rpm^2 (Reynolds-independent polar)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402

import facts as F  # noqa: E402
from kin import GEOM, lom1_point, pitch_deg  # noqa: E402
from style import PALETTE as P, SERIES, save, setup  # noqa: E402

ES = [0.010, 0.011, 0.012, 0.013, 0.014, 0.015, 0.016]


def top_pitch(g):
    return float(pitch_deg(np.radians(np.arange(0, 360, 0.25)), g).max())


def sweep(rpm=1880.0):
    rows = []
    for e in ES:
        g = GEOM.with_(e=e)
        r = {"e": e, "top": top_pitch(g)}
        for cal in ("optimistic", "conservative"):
            o = lom1_point(g, rpm, cal)
            r[f"T_{cal}"], r[f"P_{cal}"] = o["T"], o["P_aero"]
        rows.append(r)
    return rows


def n8(rows):
    top = [r["top"] for r in rows]
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.3), gridspec_kw=dict(wspace=0.32))
    for k, (cal, lab) in enumerate((("optimistic", "LOM-1, cd0 0.05"), ("conservative", "LOM-1, cd0 0.12"))):
        axs[0].plot(top, [r[f"T_{cal}"] for r in rows], color=SERIES[k], lw=1.8, marker="o", ms=3.5, label=lab)
        axs[1].plot(top, [r[f"P_{cal}"] for r in rows], color=SERIES[k], lw=1.8, marker="o", ms=3.5, label=lab)
    cfd = [("B0", 45.70, F.v("T_B0"), F.v("P_B0"), F.t("L_B0")), ("E15", 47.9, F.v("T_E15"), F.v("P_E15"), F.t("L_E15")),
           ("E16", 50.6, F.v("T_E16"), F.v("P_E16"), F.t("L_E16"))]
    for name, x, T, Pw, Lr in cfd:
        for a, y in ((axs[0], T), (axs[1], Pw)):
            a.plot(x, y, "s", mfc="white", mec=P["green"], mew=1.5, ms=7)
        off = {"B0": (5, -22), "E15": (-62, 6), "E16": (-14, 9)}[name]
        axs[0].annotate(f"{name}\nrod {Lr}", (x, T), xytext=off, textcoords="offset points",
                        fontsize=6.4, color=P["ink"])
    for a, y in ((axs[0], F.v("T2D_1880")), (axs[1], F.v("P2D_1880"))):
        a.plot(45.70, y, "D", color=P["vermillion"], ms=6, label="2D CFD, production O-grid (e 14)")
    axs[0].plot([], [], "s", mfc="white", mec=P["green"], mew=1.5, ms=7, label="2D CFD screening, 109k cells")
    axs[0].set_ylabel("2D-equivalent thrust at 1880 rpm (N)"); axs[1].set_ylabel("2D aerodynamic power at 1880 rpm (W)")
    for a in axs:
        a.set_xlabel("top pitch θ_max (°)")
        a.axvline(45.70, color=P["ink"], lw=0.6, ls=":")
    axs[0].set_title("(a) Thrust", loc="left"); axs[1].set_title("(b) Power", loc="left")
    axs[0].legend(fontsize=6.3, loc="lower right")
    return save(fig, "N8_pitch_amplitude")


def a6(rows2284):
    n = np.linspace(1500, 2700, 121)
    fig, ax = plt.subplots(figsize=(6.0, 3.6))
    ends = []
    for k, r in enumerate(r for r in rows2284 if r["e"] in (0.012, 0.013, 0.014, 0.015, 0.016)):
        T = r["T_optimistic"] * (n / 2284) ** 2
        ax.plot(n, T, color=SERIES[k], lw=1.8)
        ends.append([T[-1], f"e {r['e'] * 1000:.0f} mm (θ_max {r['top']:.1f}°)"])
    ends.sort()
    for i in range(1, len(ends)):                      # keep end labels at least 0.55 N apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.55)
    for y, lab in ends:
        ax.text(n[-1] + 15, y, lab, fontsize=7, va="center")
    ax.plot([1880, 2284], [F.v("T2D_1880"), F.v("T2D_2284")], "D", color=P["vermillion"], ms=6,
            label="2D CFD, production O-grid, e 14 mm")
    ax.axhline(10, color=P["ink"], lw=0.8, ls=":")
    ax.axvspan(F.v("rpm_low"), F.v("rpm_top"), color=P["green"], alpha=0.25, lw=0)
    ax.set_xlim(1500, 3050); ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("2D-equivalent thrust (N)")
    ax.set_title("LOM-1 (cd0 0.05, tuned low-order model), rod fixed at 115.08 mm", loc="left")
    ax.legend(fontsize=7, loc="upper left")
    return save(fig, "A6_thrust_rpm_e")


if __name__ == "__main__":
    setup()
    r1880 = sweep(1880.0)
    for r in r1880:
        print({k: round(v, 3) for k, v in r.items()})
    print("wrote", n8(r1880))
    print("wrote", a6(sweep(2284.0)))
