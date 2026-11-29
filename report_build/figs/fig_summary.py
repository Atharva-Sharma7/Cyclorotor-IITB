"""Summary figures: N9 (level check, non-dimensional thrust Z), N13 (Stage 1 -> Stage 2), N14 (T/W vs mass),
A3 (blade section), A4 (mass build-up and CAD-ledger split), A7 (motor current vs speed). Numbers from facts.py."""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

import facts as F  # noqa: E402
from style import PALETTE as P, SERIES, save, setup  # noqa: E402

REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])


def n9():
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    meas = [r for r in F.LEVEL_CHECK if r["kind"] == "measured"]
    ax.plot([r["rpm"] for r in meas], [r["Z"] for r in meas], "s", color=P["ink"], ms=7,
            label="UMD rotors, measured (Benedict PhD)")
    for r in meas:
        quad = "quad" in r["label"]
        ax.annotate(f"{r['label']}\n{r['note']}, Z = {r['Z']:.2f}", (r["rpm"], r["Z"]),
                    xytext=(-14, 20) if quad else (16, -26), textcoords="offset points", ha="right" if quad else "left",
                    fontsize=6.8, color=P["ink"], arrowprops=dict(arrowstyle="-", lw=0.5))
    ours = [r for r in F.LEVEL_CHECK if r["kind"] == "ours"]
    ax.plot([r["rpm"] for r in ours], [r["Z"] for r in ours], "D", mfc="white", mec=P["blue"], mew=1.6, ms=7,
            label="this design, 2D CFD (no 3D factor)")
    o3 = [r for r in F.LEVEL_CHECK if r["kind"] == "ours3d"][0]
    lo, hi = (float(x) for x in F.t("Z_3D_band").split("-"))
    ax.errorbar([o3["rpm"]], [o3["Z"]], yerr=[[o3["Z"] - lo], [hi - o3["Z"]]], fmt="D", color=P["blue"], ms=7,
                capsize=4, label="this design, 3D (k_T 0.95; band k_T 0.90-1.00 and U_T)")
    ax.text(2330, o3["Z"] - 0.02, f"Z = {o3['Z']:.2f}\n(+45.7° / −27.1°, c/R 0.64)", fontsize=6.8, color=P["ink"])
    ax.set_xlim(1300, 2800); ax.set_ylim(0, 0.85)
    ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("Z = T / (½ρ(ΩR)² · 2R·b)")
    ax.set_title("Non-dimensional thrust of this design and two measured rotors (level check, not validation)",
                 loc="left", fontsize=8.5)
    ax.legend(fontsize=6.8, loc="lower left")
    return save(fig, "N9_levelcheck")


def n13():
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 3.0), gridspec_kw=dict(wspace=0.42))
    labs = ["S1 claim", "S1 re-eval.", "Stage 2"]
    x = np.arange(3)

    def top(a, xi, y, txt):
        a.text(xi, y, txt, ha="center", va="bottom", fontsize=6.3, color=P["ink"])

    a = axs[0]
    a.bar(0, F.v("S1_T"), color=P["grey"], width=0.6)
    a.bar(1, 5.7, color="#C9C9C9", width=0.6, hatch="//", ec="white")
    a.bar(2, F.v("T_2485_c"), color=P["blue"], width=0.6)
    a.errorbar(2, F.v("T_2485_c"), yerr=[[F.v("T_2485_c") - F.v("T_2485_low")], [0]], color=P["ink"], capsize=3)
    a.axhline(10, color=P["vermillion"], lw=1, ls="--")
    top(a, 0, F.v("S1_T") + 0.3, "11.4 N\n@4000 rpm")
    top(a, 1, 6.0, "5.6-5.8 N\n(LOM-1)")
    top(a, 2, F.v("T_2485_c") + 0.3, F.t("T_2485_c") + "\n(low " + F.t("T_2485_low") + ")")
    a.set_ylim(0, 19); a.set_ylabel("thrust (N)"); a.set_title("(a) Thrust", loc="left")
    a = axs[1]
    a.bar(0, F.v("S1_mass"), color=P["grey"], width=0.6)
    a.bar(2, F.v("mass_build_g"), color=P["blue"], width=0.6)
    top(a, 0, F.v("S1_mass") + 8, "239 g\n(estimate)")
    top(a, 1, 12, "not\nre-verified")
    top(a, 2, F.v("mass_build_g") + 8, F.t("mass_build_g") + "\n(expected)")
    a.set_ylim(0, 680); a.set_ylabel("module mass (g)"); a.set_title("(b) Mass", loc="left")
    a = axs[2]
    a.bar(0, F.v("S1_TW"), color=P["grey"], width=0.6)
    a.bar(1, 2.45, color="#C9C9C9", width=0.6, hatch="//", ec="white")
    a.bar(2, F.v("tw_central"), color=P["blue"], width=0.6)
    a.errorbar(2, F.v("tw_central"), yerr=[[F.v("tw_central") - F.v("tw_low")], [0]], color=P["ink"], capsize=3)
    a.axhline(2.5, color=P["vermillion"], lw=1, ls="--")
    top(a, 0, F.v("S1_TW") + 0.08, "4.87")
    top(a, 1, 2.55, "\u2264 2.4-2.5")
    top(a, 2, F.v("tw_central") + 0.08, F.t("tw_central") + "\n(low " + F.t("tw_low") + ")")
    a.set_ylim(0, 5.8); a.set_ylabel("thrust-to-weight"); a.set_title("(c) T/W", loc="left")
    for a in axs:
        a.set_xticks(x); a.set_xticklabels(labs, fontsize=7); a.grid(axis="x", visible=False)
    return save(fig, "N13_evolution")


def n14():
    m = np.linspace(480, 580, 201)
    W = m / 1000 * F.G0
    Tc, Tl, _ = F.thrust(2485)
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    ax.plot(m, Tc / W, color=P["blue"], lw=2, label="central thrust " + F.t("T_2485_c"))
    ax.plot(m, Tl / W, color=P["vermillion"], lw=2, label="low-edge thrust " + F.t("T_2485_low"))
    ax.axhline(2.5, color=P["ink"], lw=1, ls="--"); ax.text(557, 2.51, "official T/W > 2.5", fontsize=7)
    ax.axhline(2.625, color=P["grey"], lw=0.8, ls=":"); ax.text(543, 2.635, "team floor 2.625", fontsize=7, color=P["grey"])
    ax.axvline(F.v("mass_v212_g"), color=P["grey"], lw=1)
    ax.axvline(F.v("mass_build_g"), color=P["blue"], lw=1)
    ax.axvline(F.v("mass_limit_g"), color=P["vermillion"], lw=1, ls="--")
    ax.text(F.v("mass_build_g") + 1.5, 3.08, "expected " + F.t("mass_build_g") + "\nT/W " + F.t("tw_central") + " / " + F.t("tw_low"), fontsize=7)
    ax.text(F.v("mass_limit_g") + 1.5, 2.27, "limit " + F.t("mass_limit_g") + "\n(low edge = 2.5)", fontsize=7, color=P["vermillion"])
    ax.text(F.v("mass_v212_g") - 1.5, 3.13, "531.1 g before\nthe three fixes", fontsize=7, color=P["grey"], ha="right")
    # 26 Nov: the mass on the official T/W list alone (expected build without the ESC, wiring and hall sensor)
    mo = F.v("mass_official_g")
    two = (Tc / (mo / 1000 * F.G0), Tl / (mo / 1000 * F.G0))
    ax.vlines(mo, 2.2, two[0], color=P["green"], lw=1, ls="-.")
    ax.plot([mo, mo], two, "o", ms=4.5, mfc="white", mec=P["green"], mew=1.4, zorder=5)
    ax.text(mo - 1.5, 2.372, "official list only " + F.t("mass_official_g") + "\nT/W " + F.t("tw_central_official")
            + " / " + F.t("tw_low_official"), fontsize=7, color=P["ink"], ha="right", va="bottom")
    ax.set_xlim(480, 580); ax.set_ylim(2.2, 3.25)
    ax.set_xlabel("module mass (g)"); ax.set_ylabel("T/W at 2485 rpm")
    ax.set_title("Thrust-to-weight against module mass (lowest governed speed, trim edge, 1.20 kg/m\u00b3)", loc="left", fontsize=8.5)
    ax.legend(fontsize=7, loc="lower left")
    return save(fig, "N14_tw_mass")


def a3():
    c = 70.0
    x = (1 - np.cos(np.linspace(0, np.pi, 120))) / 2
    yt = 5 * 0.15 * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    up_ = np.column_stack([x * c, yt * c]); lo_ = np.column_stack([x[::-1] * c, -yt[::-1] * c])
    fig, ax = plt.subplots(figsize=(6.8, 2.9))
    ax.add_patch(Polygon(np.vstack([up_, lo_]), fc="#F2E6C8", ec=P["ink"], lw=2.2))
    piv = 0.25 * c
    ax.add_patch(Circle((piv, 0), 4.0, fc="#555555", ec=P["ink"], lw=0.8))
    ax.add_patch(Circle((piv, 0), 3.2, fc="white", ec=P["ink"], lw=0.6))
    notes = [((piv - 1.5, 3.7), (-15, 11.5), "spar: CFRP tube \u00d88 \u00d7 6.4 mm on the pitch axis"),
             ((42, 2.5), (40, 11.5), "core: XPS / Rohacell-31 foam"),
             ((52, -3.3), (40, -12.0), "skin: 2 plies \u2248 93 g/m\u00b2 CFRP (\u00b145 / 0-90)"),
             ((0.3, 0), (-15, -5.0), "leading\nedge")]
    for xy, xyt, txt in notes:
        ax.annotate(txt, xy=xy, xytext=xyt, fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color=P["ink"]))
    ax.annotate("", xy=(0, -7.5), xytext=(c, -7.5), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(c / 2 - 6, -7.0, "chord 70 mm", fontsize=7)
    ax.annotate("", xy=(0, 6.5), xytext=(piv, 6.5), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(1.0, 7.3, "pivot 25 % (17.5 mm)", fontsize=6.6)
    ax.text(62, 3.2, "NACA 0015\n(10.5 mm thick)", fontsize=7)
    ax.set_xlim(-17, 86); ax.set_ylim(-14, 14); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Blade cross-section (span 250 mm; skin drawn thicker than scale)", loc="left", fontsize=8.5)
    return save(fig, "A3_blade_section")


GROUPS = {
    "Blades and spars": ("Blade", "Spar", "SparRootPlug", "PivotBushing"),
    "Pitch linkage and eccentric": ("Crank", "CrankPin", "Rod", "RodBrg684", "RodBrgMR84", "EccentricPin", "EccStop"),
    "Spiders and hubs": ("UpperSpider", "LowerSpider", "UpperHub", "LowerHub", "BossDoubler"),
    "Shaft, bearings, cartridge": ("MainShaft", "MainBearing", "BearingCartridge", "BearingSpacer"),
    "Drive (motor, belt, pulleys)": ("Motor_", "ShaftPulley", "MotorPulley", "MotorStandoff", "MotorPad",
                                     "purchased:Gates"),
    "ESC, wiring, hall index": ("purchased:ESC", "purchased:Wiring", "purchased:Hall"),
    "Fasteners and adhesives": ("purchased:Fasteners", "purchased:Panel_film"),
    "Frame (plates, standoffs, struts)": ("UpperSidePlate", "LowerSidePlate", "Standoff_", "Strut"),
    "Vectoring (gearmotor, turntable)": ("VectorServo", "VectorTurntable", "TurntableInsert", "TurntableBearing",
                                         "TurntableSpigot", "ServoPinion", "ServoOutputShaft"),
}


def a4():
    rows = [r for r in csv.reader(open(REPO / "cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv")) if len(r) == 4 and r[0] != "part"]
    tot = {g: 0.0 for g in GROUPS}
    for name, mass, _, _ in rows:
        g = next(g for g, keys in GROUPS.items() if any(name.startswith(k) for k in keys))
        tot[g] += float(mass)
    fig, axs = plt.subplots(2, 1, figsize=(6.8, 5.4), gridspec_kw=dict(hspace=0.5))
    a = axs[0]
    steps = [("CAD ledger v21.2", F.v("mass_cad_g")), ("audit corrections", -2.04), ("likely build items", F.v("mass_likely_g")),
             ("2.0 mm rods", F.v("d_rods_g")), ("equal crank pins", F.v("d_pins_g")), ("balance masses dropped", F.v("d_bal_g"))]
    run = steps[0][1]
    a.plot([run], [0], "o", color=P["grey"], ms=7)
    a.text(run + 0.8, 0, f"{run:.1f} g", va="center", fontsize=6.6)
    for i, (lab, dv) in enumerate(steps[1:], 1):
        col = P["vermillion"] if dv > 0 else P["green"]
        a.annotate("", xy=(run + dv, -i), xytext=(run, -i), arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2))
        a.plot([run, run], [-i + 1, -i], color="#BBBBBB", lw=0.6)
        run += dv
        a.text(max(run, run - dv) + 0.8, -i, f"{dv:+.2f} g", va="center", fontsize=6.6)
    a.plot([run, run], [-len(steps) + 1, -len(steps)], color="#BBBBBB", lw=0.6)
    a.plot([run], [-len(steps)], "o", color=P["blue"], ms=8)
    a.text(run + 0.8, -len(steps), F.t("mass_build_g"), va="center", fontsize=6.8, fontweight="bold")
    a.set_yticks([-i for i in range(len(steps) + 1)])
    a.set_yticklabels([s_[0] for s_ in steps] + ["expected build"], fontsize=6.8)
    a.set_xlim(512, 542); a.set_ylim(-len(steps) - 0.6, 0.6); a.set_xlabel("running total (g)")
    a.set_title("(a) From the CAD ledger to the expected build", loc="left", fontsize=8)
    a = axs[1]
    names = sorted(tot, key=tot.get)
    a.barh(range(len(names)), [tot[n] for n in names], color=P["blue"], height=0.6)
    for i, n in enumerate(names):
        a.text(tot[n] + 1.5, i, f"{tot[n]:.1f} g ({100 * tot[n] / F.v('mass_cad_g'):.0f} %)", va="center", fontsize=6.6)
    a.set_yticks(range(len(names))); a.set_yticklabels(names, fontsize=6.8); a.set_xlim(0, 175)
    a.set_xlabel("g"); a.set_title(f"(b) CAD ledger by subsystem ({F.t('mass_cad_g')})", loc="left", fontsize=8)
    for g in axs:
        g.grid(axis="y", visible=False)
    return save(fig, "A4_mass")


def a7():
    n = np.linspace(2300, 2560, 131)
    Kt = F.KT_MOTOR
    fig, ax = plt.subplots(figsize=(6.0, 3.4))
    for k, (lab, P0) in enumerate((("low-power edge", F.PB[0]), ("central", F.PB[1]), ("high-power edge", F.PB[2]))):
        Pn = P0 * (n / 2284) ** 3
        w = n * 5.5 * 2 * math.pi / 60
        I = Pn / .95 / w / Kt + 1.16
        ax.plot(n, I, color=SERIES[k], lw=2, label=lab)
    ax.axhline(41.4, color=P["ink"], lw=1); ax.text(2555, 41.8, "V2812 10-s rating 41.4 A", fontsize=7, ha="right")
    ax.axhline(0.8 * 41.4, color=P["grey"], lw=0.8, ls="--"); ax.text(2305, 0.8 * 41.4 + 0.4, "team rule, high edge 80 %", fontsize=7, color=P["grey"])
    ax.axhline(0.6 * 41.4, color=P["grey"], lw=0.8, ls=":"); ax.text(2555, 0.6 * 41.4 + 0.4, "team rule, central 60 %", fontsize=7, color=P["grey"], ha="right")
    ax.axvspan(F.v("rpm_low"), F.v("rpm_top"), color=P["green"], alpha=0.25, lw=0)
    ax.text(2497, 15.5, f"2495 rpm: {F.t('motor_I_c')} central ({F.t('motor_pct_c')}),\n{F.t('motor_I_high')} high edge ({F.t('motor_pct_high')})",
            fontsize=7, ha="right")
    ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("motor current (A)"); ax.set_ylim(12, 52); ax.set_xlim(2300, 2560)
    ax.set_title("Predicted motor current (5.5:1 belt, KV925, 1.16 A no-load)", loc="left", fontsize=8.5)
    ax.legend(fontsize=7, loc="upper left")
    return save(fig, "A7_motor_current")


if __name__ == "__main__":
    setup()
    for f in (n9, n13, n14, a3, a4, a7):
        print("wrote", f())
