"""Thrust/power vs rpm (CFD points + LOM-1 curves) and a non-dimensional comparison with published
cyclorotor data (CT and FM levels). Uses tools/cfd/post_forces.py for every CFD point (same averaging).
   python cfd/results/cyclo2d_og_prod/fig_rpm_validation.py
Writes docs/research/figures/cfd_v18/f5_thrust_power_vs_rpm.png, f6_ct_fm_comparison.png and
cfd/results/cyclo2d_og_prod/rpm_points.json. O-grid points are included automatically when their
result folders (cfd/results/cyclo2d_og_*) exist and have run past the averaging window.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.cyclo.aero import Rotor, Polar, hover, asym  # noqa: E402

POST = ROOT / "tools" / "cfd" / "post_forces.py"
RES = ROOT / "cfd" / "results"
FIG = ROOT / "docs" / "research" / "figures" / "cfd_v18"
FIG.mkdir(parents=True, exist_ok=True)
RHO, R, B = 1.2, 0.110, 0.250
A = 2 * R * B
NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def post(case):
    out = subprocess.run([sys.executable, str(POST), str(case)], capture_output=True, text=True, check=True).stdout
    g = lambda pat: float(re.search(pat + "(" + NUM + ")", out).group(1))
    return dict(T=g(r"thrust T = "), P=g(r"aero power "), FM=g(r"FM\(A=2Rb\) "), nrev=g(r"simulated "))


def meta(case):
    return dict(l.split(" = ", 1) for l in (case / "case_meta.txt").read_text().splitlines() if " = " in l)


# ---- CFD points ------------------------------------------------------------------------------------
pts = []
for name, lab, kind in (("cyclo2d_nobl", "B0 wall-fn, e 14", "wf14"), ("cyclo2d_e15", "E15 wall-fn, e 15", "wf15"),
                        ("cyclo2d_e16", "E16 wall-fn, e 16", "wf16"), ("cyclo2d_og_prod", "O-grid coarse, e 14", "og"),
                        ("cyclo2d_og_1880", "O-grid coarse, e 14", "og"), ("cyclo2d_og_medium", "O-grid medium, e 14", "ogm")):
    c = RES / name
    if not (c / "postProcessing").exists():
        continue
    m = meta(c)
    r = post(c)
    if r["nrev"] < 6:                       # not converged enough to be a point
        continue
    r.update(name=name, label=lab, kind=kind, rpm=float(m["rpm"]), e=float(m.get("ecc_mm", 14.0)))
    pts.append(r)

# ---- LOM-1 curves (e = 14 first-harmonic schedule, e_span = 1 i.e. 2D-like, both calibrations) ------
rpm = np.linspace(1500, 3000, 31)
lom = {}
for nm, cd0, kd in (("optimistic", 0.05, 1.0), ("conservative", 0.12, 1.5)):
    rot = Rotor(N=4, R=R, c=0.070, b=B, pitch=asym(45.7, 27.1), polar=Polar(cd0=cd0, k_d=kd), e_span=1.0)
    hs = [hover(rot, n) for n in rpm]
    lom[nm] = dict(T=[h["T"] for h in hs], P=[h["P_aero"] for h in hs])

(Path(__file__).parent / "rpm_points.json").write_text(json.dumps({"cfd": pts, "lom_rpm": rpm.tolist(), "lom": lom}, indent=1))

# ---- figure 5: thrust and aero power vs rpm (two panels, shared x, no dual axis) ----------------------
BLUE, ORANGE, AQUA, YELLOW, MAG = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": SURF, "axes.facecolor": SURF,
                     "savefig.facecolor": SURF, "lines.linewidth": 2})
style = {"wf14": dict(marker="s", color=INK2, mfc=SURF), "wf15": dict(marker="D", color=YELLOW, mfc=SURF),
         "wf16": dict(marker="^", color=MAG, mfc=SURF), "og": dict(marker="o", color=BLUE, mfc=BLUE),
         "ogm": dict(marker="o", color=ORANGE, mfc=ORANGE)}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.9), sharex=True)
for nm, ls in (("optimistic", "-"), ("conservative", "--")):
    a1.plot(rpm, lom[nm]["T"], ls, color=AQUA, lw=1.6, label=f"LOM-1 {nm} (e 14, 2D-like)")
    a2.plot(rpm, lom[nm]["P"], ls, color=AQUA, lw=1.6, label=f"LOM-1 {nm}")
seen = set()
for p in pts:
    st = style[p["kind"]]
    lab = p["label"] if p["kind"] not in seen else None
    seen.add(p["kind"])
    for ax, q in ((a1, "T"), (a2, "P")):
        ax.plot(p["rpm"], p[q], linestyle="none", ms=7, mew=1.6, label=lab if ax is a1 else None, **st)
# rpm^2 / rpm^3 guide through the wall-resolved points (if any)
og = [p for p in pts if p["kind"] == "og"]
if og:
    p0 = max(og, key=lambda p: p["rpm"])
    a1.plot(rpm, p0["T"] * (rpm / p0["rpm"]) ** 2, ":", color=BLUE, lw=1.2, label="O-grid  T ∝ rpm²")
    a2.plot(rpm, p0["P"] * (rpm / p0["rpm"]) ** 3, ":", color=BLUE, lw=1.2)
dpf = ROOT / "docs" / "research" / "design_point.json"
if dpf.exists():
    nd = float(json.loads(dpf.read_text())["rpm_rated"])
    for ax in (a1, a2):
        ax.axvline(nd, color=INK, lw=1.0, ls="-.")
    a1.text(nd + 15, a1.get_ylim()[0] + 0.4, f"design point {nd:.0f} rpm" + chr(10) + "(3D band: f3)", fontsize=7.5, color=INK)
for p in pts:
    if p["kind"] == "og":
        a1.annotate(f"CFD simulated {p['rpm']:.0f} rpm", (p["rpm"], p["T"]), xytext=(-10, 6), textcoords="offset points", fontsize=7.5, color=INK, ha="right")
for Treq in (10, 12):
    a1.axhline(Treq, color=INK2, lw=0.8, ls="-."); a1.text(rpm[0] + 10, Treq + 0.2, f"{Treq} N", color=INK2, fontsize=8)
a1.set_ylabel("2D-equivalent thrust, b = 250 mm (N)"); a2.set_ylabel("aerodynamic power, 2D (W)")
for ax in (a1, a2):
    ax.set_xlabel("rotor speed (rpm)")
a1.set_title("Thrust vs rpm (before 2D→3D correction)", loc="left", fontsize=10)
a2.set_title("Aerodynamic power vs rpm", loc="left", fontsize=10)
a1.legend(frameon=False, fontsize=7, loc="upper left")
a2.legend(frameon=False, fontsize=7, loc="upper left")
fig.tight_layout(); fig.savefig(FIG / "f5_thrust_power_vs_rpm.png", dpi=160); plt.close(fig)

# ---- figure 6: CT and FM against published rotors ---------------------------------------------------
# Published points (single operating points as recorded in our paper notes; different rotors):
pub = [  # label, CT (A = 2Rb), FM, kind
    ("Benedict quad rotor, exp. [0101]", 1.91 / (1.2 * 2 * 0.0762 * 0.15875 * (1800 * math.pi / 30 * 0.0762) ** 2),
     1.91 ** 1.5 / math.sqrt(2 * 1.2 * 2 * 0.0762 * 0.15875) / (1.91 / 0.076), "exp"),
    ("Benedict twin rotor, exp. [0101]", 1.47 / (1.2 * 2 * 0.0762 * 0.1524 * (2000 * math.pi / 30 * 0.0762) ** 2),
     1.47 ** 1.5 / math.sqrt(2 * 1.2 * 2 * 0.0762 * 0.1524) / (1.47 / 0.062), "exp"),
    ("Irwin baseline, 2D URANS [0309]", 0.35, 0.39, "cfd"),
]
fm_only = [("Li et al., no end plates, exp. [0206]", 0.54), ("Li et al., rotating end plates, exp. [0206]", 0.64),
           ("Li et al., stationary thick plates, exp. [0206]", 0.72), ("Irwin optimised aerofoil, 2D URANS [0309]", 0.65)]
fig, ax = plt.subplots(figsize=(7.4, 4.4))
for lab, fm in fm_only:
    ax.axhline(fm, color=GRID, lw=1.0, zorder=0)
    below = "Irwin optimised" in lab
    ax.text(0.515, fm - 0.006 if below else fm + 0.006, lab, fontsize=7, color=INK2, ha="right", va="top" if below else "bottom")
for lab, ct, fm, k in pub:
    ax.plot(ct, fm, "s" if k == "exp" else "D", ms=8, color=INK2, mfc=SURF if k == "cfd" else INK2, linestyle="none")
    ax.annotate(lab, (ct, fm), xytext=(6, -10), textcoords="offset points", fontsize=7, color=INK2)
for p in pts:
    om = p["rpm"] * math.pi / 30
    ct = p["T"] / (RHO * A * (om * R) ** 2)
    st = style[p["kind"]]
    ax.plot(ct, p["FM"], linestyle="none", ms=8, mew=1.6, **st)
    ax.annotate(f"{p['label']}, {p['rpm']:.0f} rpm (2D)", (ct, p["FM"]), xytext=(8, 0) if p["kind"] == "wf16" else (-8, 0),
                textcoords="offset points", fontsize=7, color=INK, ha="left" if p["kind"] == "wf16" else "right", va="center")
# 3D-corrected O-grid point (central, with band edges) from analyse_v18.py
sj = Path(__file__).parent / "summary_v18.json"
if sj.exists():
    bd = json.loads(sj.read_text())["band"]
    om = bd["rpm_ref"] * math.pi / 30
    cts = {k: bd[k]["T3D_at_ref"] / (RHO * A * (om * R) ** 2) for k in ("low", "central", "high")}
    fms = {k: bd[k]["FM_rotor"] for k in ("low", "central", "high")}
    ax.errorbar(cts["central"], fms["central"], xerr=[[cts["central"] - cts["low"]], [cts["high"] - cts["central"]]],
                yerr=[[fms["central"] - fms["low"]], [fms["high"] - fms["central"]]], fmt="o", ms=9, color=BLUE,
                mfc=SURF, mew=2, elinewidth=1.2, capsize=3)
    ax.annotate("O-grid after 2D→3D band (rotor, central ± band)", (cts["central"], fms["central"]), xytext=(10, -14),
                textcoords="offset points", fontsize=7, color=INK)
for nm, cd0, kd in (("optimistic", 0.05, 1.0), ("conservative", 0.12, 1.5)):
    h = hover(Rotor(N=4, R=R, c=0.070, b=B, pitch=asym(45.7, 27.1), polar=Polar(cd0=cd0, k_d=kd), e_span=1.0), 2284)
    fm = h["T"] ** 1.5 / math.sqrt(2 * RHO * A) / h["P_aero"]
    ax.plot(h["CT"], fm, "o", ms=7, color=AQUA, mfc=SURF, mew=1.6)
    ax.annotate(f"LOM-1 {nm}", (h["CT"], fm), xytext=(6, -10), textcoords="offset points", fontsize=7, color=INK2)
ax.set_xlabel("thrust coefficient C_T = T / (ρ · 2Rb · (ΩR)²)")
ax.set_ylabel("figure of merit (A = 2Rb; ours: aero power," + chr(10) + "Benedict: measured power loading)")
ax.set_xlim(0.1, 0.52); ax.set_ylim(0.2, 0.85)
ax.set_title("Our rotor vs published cyclorotor levels (different rotors: level check, not same-geometry validation)",
             loc="left", fontsize=9)
fig.tight_layout(); fig.savefig(FIG / "f6_ct_fm_comparison.png", dpi=160); plt.close(fig)
for p in pts:
    print(p["name"], p["rpm"], round(p["T"], 2), round(p["P"], 1), p["FM"], "CT %.3f" % (p["T"] / (RHO * A * (p["rpm"] * math.pi / 30 * R) ** 2)))
for lab, ct, fm, k in pub:
    print(lab, round(ct, 3), round(fm, 3))
