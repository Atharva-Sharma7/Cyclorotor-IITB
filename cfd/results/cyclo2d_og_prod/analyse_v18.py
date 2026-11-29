"""CFD v18 analysis: wall-resolved O-grid runs -> grid uncertainty -> 3D thrust/power band.

Headline 2D numbers come from tools/cfd/post_forces.py itself (same averaging convention as
B0/E15/E16: time-weighted mean over the last 2 revolutions). This script adds
  * per-revolution statistics (statistical uncertainty),
  * a two-grid GCI (coarse og_prod vs medium og_medium, same averaging window),
  * the 2D->3D band (k_T, k_P; CFD_results_v18.md section 5) and the rpm/power solve for 10 N and 12 N,
  * figures in docs/research/figures/cfd_v18/.
Usage: python cfd/results/cyclo2d_og_prod/analyse_v18.py [--prod DIR] [--medium DIR] [--nowrite]
"""
import argparse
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
POST = ROOT / "tools" / "cfd" / "post_forces.py"
FIG = ROOT / "docs" / "research" / "figures" / "cfd_v18"
ap = argparse.ArgumentParser()
ap.add_argument("--prod", default=str(ROOT / "cfd" / "results" / "cyclo2d_og_prod"))
ap.add_argument("--medium", default=str(ROOT / "cfd" / "results" / "cyclo2d_og_medium"))
ap.add_argument("--b0", default=str(ROOT / "cfd" / "results" / "cyclo2d_nobl"))
ap.add_argument("--nowrite", action="store_true")
a = ap.parse_args()

RHO, R, B = 1.2, 0.110, 0.250
A = 2 * R * B
TARE = 0.10                     # structural/friction share of shaft power [FT 0101], as in v16


def meta(case):
    return dict(l.split(" = ", 1) for l in (Path(case) / "case_meta.txt").read_text().splitlines() if " = " in l)


def post(case, revs_avg=2.0, t_end=None, csv=None):
    cmd = [sys.executable, str(POST), str(case), "--revs_avg", str(revs_avg)]
    if t_end is not None:
        cmd += ["--t_end", repr(t_end)]
    if csv:
        cmd += ["--csv", str(csv)]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    num = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"
    T = float(re.search(r"thrust T = (" + num + ")", out).group(1))
    d = float(re.search(r"atan2\(Fx,Fy\) = (" + num + ")", out).group(1))
    P = float(re.search(r"aero power (" + num + ")", out).group(1))
    FM = float(re.search(r"FM\(A=2Rb\) (" + num + ")", out).group(1))
    nrev = float(re.search(r"simulated (" + num + ")", out).group(1))
    return dict(T=T, dir=d, P=P, FM=FM, nrev=nrev, text=out)


def history(csv):
    d = np.genfromtxt(csv, delimiter=",", names=True)
    return d["t"], d["Fx_N"], d["Fy_N"], d["P_W"]


def per_rev(t, f, period):
    """time-weighted mean of f in each full revolution (weight = own step)."""
    out = []
    dt = np.diff(t, prepend=t[0])
    k = 0
    tol = 1e-6 * period
    while (k + 1) * period <= t[-1] + tol:
        m = (t > k * period) & (t <= (k + 1) * period + 1e-12)
        out.append(np.sum(f[m] * dt[m]) / np.sum(dt[m]))
        k += 1
    return np.array(out)


res = {}
cases = {"coarse": Path(a.prod), "medium": Path(a.medium)}
tmp = Path(__file__).resolve().parent
for lev, case in cases.items():
    if not (case / "postProcessing").exists():
        continue
    m = meta(case)
    period, omega = float(m["period"]), float(m["omega"])
    csv = tmp / ("history_%s.csv" % lev) if not a.nowrite else None
    r = post(case, csv=csv)
    r.update(period=period, omega=omega, rpm=float(m["rpm"]), cells=int(m["cells_gmsh"]))
    if csv:
        t, fx, fy, pw = history(csv)
        Tr = np.hypot(per_rev(t, fx, period), per_rev(t, fy, period))
        Pr = per_rev(t, pw, period)          # full input power, pitching work included
        r["per_rev_T"] = Tr.round(3).tolist(); r["per_rev_P"] = Pr.round(2).tolist()
        # statistical uncertainty: std of the last 4 revolution means / sqrt(2) (2-rev average), plus drift
        last = Tr[-4:]
        r["U_stat_T"] = float(np.std(last, ddof=1) / math.sqrt(2) / r["T"]) if len(last) >= 3 else float("nan")
        lp = Pr[-4:]
        r["U_stat_P"] = float(np.std(lp, ddof=1) / math.sqrt(2) / r["P"]) if len(lp) >= 3 else float("nan")
        r["drift_T_last"] = float((Tr[-1] - Tr[-2]) / Tr[-2]) if len(Tr) >= 2 else float("nan")
    res[lev] = r

# ---------------- grid uncertainty (two grids, Celik et al. 2008 with Fs = 3, p = 2 assumed) ----------
gci = None
if "coarse" in res and "medium" in res:
    pm = res["medium"]
    tw = pm["nrev"] * pm["period"]                     # same window end (in revolutions) on both grids
    pc = post(cases["coarse"], t_end=tw)
    h_ratio = math.sqrt(pm["cells"] / res["coarse"]["cells"])
    gci = {"r": h_ratio, "window_end_rev": pm["nrev"], "coarse_at_window": {k: pc[k] for k in ("T", "P", "FM", "dir")},
           "medium": {k: pm[k] for k in ("T", "P", "FM", "dir")}}
    for q in ("T", "P", "FM"):
        f1, f2 = pm[q], pc[q]                          # 1 = fine, 2 = coarse
        ea = abs((f1 - f2) / f1)
        p_ = 2.0
        gci[q] = {"e_a": ea, "GCI_fine": 3.0 * ea / (h_ratio ** p_ - 1), "phi_ext": (h_ratio ** p_ * f1 - f2) / (h_ratio ** p_ - 1)}
    res["gci"] = gci

# ---------------- 2D -> 3D band ---------------------------------------------------------------------
# k factors for rotating, lightened end frames (spiders): between "closed" and "open" ends of [FT 0208],
# cross-checked against the measured FM levels of [FT 0206] (see CFD_results_v18.md section 5).
# low: k_T 0.90 = lowest [FT 0208] ratio (0.95) less 5 % for 2D-URANS model form; k_P 1.55 = lowest open-end ratio
# (our spider ends are partly closed, so a fully open end bounds the power). The first draft used 0.85 / 1.65,
# which implied a 3D FM of 0.29, below every measured cyclorotor in our library ([FT 0101] 0.44, [FT 0206] 0.54).
K = {"low": dict(kT=0.90, kP=1.55), "central": dict(kT=0.95, kP=1.35), "high": dict(kT=1.00, kP=1.15)}
base = res["coarse"]
# The medium grid replaces the baseline only if it ran to the same revolution. The 8-rev medium case is compared
# at revs 7-8, where power still drifts, so it gives a grid difference and not a new baseline.
use_medium = "medium" in res and res["medium"]["nrev"] >= base["nrev"] - 1e-3
ref = res["medium"] if use_medium else base
# numerical uncertainty on the 2D value (fraction): grid (GCI) + statistics, RSS
def _z(x):
    return 0.0 if x is None or (isinstance(x, float) and math.isnan(x)) else x


# GCI_fine belongs to the medium grid. On the coarse baseline the index is r^p times larger (p = 2 as above).
on_ref = 1.0 if use_medium or not gci else gci["r"] ** 2
U_T = math.hypot(on_ref * gci["T"]["GCI_fine"] if gci else 0.05, _z(base.get("U_stat_T")))
U_P = math.hypot(on_ref * gci["P"]["GCI_fine"] if gci else 0.08, _z(base.get("U_stat_P")))
T2, P2, n0 = ref["T"], ref["P"], base["rpm"]
band = {"U_num_T": U_T, "U_num_P": U_P, "T2D": T2, "P2D_aero": P2, "rpm_ref": n0, "source": "medium" if use_medium else "coarse"}
for name, k in K.items():
    # thrust low edge: low k_T and -U_T; power high edge (pessimistic) pairs with the low-thrust edge
    sT = {"low": 1 - U_T, "central": 1.0, "high": 1 + U_T}[name]
    sP = {"low": 1 + U_P, "central": 1.0, "high": 1 - U_P}[name]
    T3 = k["kT"] * T2 * sT
    Pa = k["kP"] * P2 * sP
    Ps = Pa / (1 - TARE)
    e = {"kT": k["kT"], "kP": k["kP"], "T3D_at_ref": T3, "Paero_at_ref": Pa, "Pshaft_at_ref": Ps,
         "FM_rotor": T3 ** 1.5 / math.sqrt(2 * RHO * A) / Pa, "FM_shaft": T3 ** 1.5 / math.sqrt(2 * RHO * A) / Ps}
    for Treq in (10.0, 12.0):
        n = n0 * math.sqrt(Treq / T3)
        e["rpm_%d" % Treq] = n
        e["Pshaft_%d" % Treq] = Ps * (n / n0) ** 3
        e["Paero_%d" % Treq] = Pa * (n / n0) ** 3
        e["torque_%d" % Treq] = e["Pshaft_%d" % Treq] / (n * 2 * math.pi / 60)
    band[name] = e
res["band"] = band

# ---------------- LOM-1 (independent low-order model) at the same point, e_span = 1 (2D-like) -------
sys.path.insert(0, str(ROOT))
from tools.cyclo.aero import Rotor, Polar, hover, asym   # noqa: E402
res["lom1"] = {}
for nm, cd0, kd in (("LOM-1\noptimistic", 0.05, 1.0), ("LOM-1\nconservative", 0.12, 1.5)):
    h = hover(Rotor(N=4, R=R, c=0.070, b=B, pitch=asym(45.7, 27.1), polar=Polar(cd0=cd0, k_d=kd), e_span=1.0), n0)
    res["lom1"][nm] = {"T": h["T"], "P_aero": h["P_aero"], "dir": h["dir_deg"]}

if not a.nowrite:
    (tmp / "summary_v18.json").write_text(json.dumps({k: v for k, v in res.items()}, indent=1, default=float))

# ---------------- figures ----------------------------------------------------------------------------
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
INK, INK2, GRID, SURF = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "savefig.facecolor": SURF, "lines.linewidth": 2})
if not a.nowrite:
    FIG.mkdir(parents=True, exist_ok=True)
    col = {"coarse": BLUE, "medium": ORANGE}
    lab = {"coarse": "coarse O-grid (248 k cells)", "medium": "medium O-grid (446 k cells)"}

    # F1: per-revolution thrust convergence
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for lev in ("coarse", "medium"):
        if lev in res and "per_rev_T" in res[lev]:
            y = res[lev]["per_rev_T"]
            ax.plot(range(1, len(y) + 1), y, "-o", ms=4, color=col[lev], label=lab[lev])
    ax.axvspan(0.5, 2.5, color=GRID, alpha=0.6, lw=0)
    ax.text(1.5, ax.get_ylim()[0], "spin-up\nramp", ha="center", va="bottom", color=INK2, fontsize=8)
    ax.set_xlabel("revolution"); ax.set_ylabel("2D-equivalent thrust per rev (N, b = 250 mm)")
    ax.set_title("Cycle-to-cycle convergence, e = 14 mm, 2284 rpm", loc="left", fontsize=10, color=INK)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout(); fig.savefig(FIG / "f1_convergence.png", dpi=160); plt.close(fig)

    # F2: phase-resolved force over the last revolution (small multiples Fx, Fy, Mz)
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.5), sharex=True)
    for lev in ("coarse", "medium"):
        f = tmp / ("history_%s.csv" % lev)
        if lev not in res or not f.exists():
            continue
        t, fx, fy, pw = history(f)
        per = res[lev]["period"]
        m = t > t[-1] - per
        psi = ((t[m] - (t[-1] - per)) / per) * 360
        for axx, y, nm in zip(axs, (fx[m], fy[m], pw[m]), ("Fx (N)", "Fy (N)", "input power incl. pitching (W)")):
            from scipy.signal import medfilt
            axx.plot(psi, y, color=col[lev], lw=0.6, alpha=0.25)
            axx.plot(psi, medfilt(y, 9), color=col[lev], lw=1.8, label=lab[lev].split(" (")[0] + ", median of 9")
            axx.set_title(nm, loc="left", fontsize=10)
    for axx in axs:
        axx.set_xlabel("rotor azimuth, last rev (deg)"); axx.set_xticks([0, 90, 180, 270, 360])
    axs[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.text(0.01, 0.01, "faint: raw samples (step-to-step odd-even oscillation, numerical; filtering moves the mean T by +1.1 %)", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(FIG / "f2_phase_resolved.png", dpi=160); plt.close(fig)

    # F3: 3D thrust band and shaft power vs rpm (two panels, shared x; no dual axis)
    rpm = np.linspace(1800, max(2700, max(band[k]["rpm_12"] for k in K) + 100), 200)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
    Tb = {k: band[k]["T3D_at_ref"] * (rpm / n0) ** 2 for k in K}
    Pb = {k: band[k]["Pshaft_at_ref"] * (rpm / n0) ** 3 for k in K}
    a1.fill_between(rpm, Tb["low"], Tb["high"], color=BLUE, alpha=0.18, lw=0, label="3D band (k_T, U_num)")
    a1.plot(rpm, Tb["central"], color=BLUE, label="3D central")
    for Treq in (10, 12):
        a1.axhline(Treq, color=INK2, lw=1, ls="--"); a1.text(rpm[-1], Treq + 0.15, f"{Treq} N", color=INK2, fontsize=8, ha="right")
    a1.axvline(n0, color=INK2, lw=0.8, ls=":"); a1.text(n0 - 8, a1.get_ylim()[1] - 0.3, "CFD simulated" + chr(10) + f"{n0:.0f} rpm", color=INK2, fontsize=8, ha="right", va="top")
    # design point (system-level choice, docs/research/design_point.json): rpm^2 / rpm^3 scaling of the band
    dpf = ROOT / "docs" / "research" / "design_point.json"
    nd = float(json.loads(dpf.read_text())["rpm_rated"]) if dpf.exists() else None
    if nd:
        Td = {k: band[k]["T3D_at_ref"] * (nd / n0) ** 2 for k in K}
        Pd = {k: band[k]["Pshaft_at_ref"] * (nd / n0) ** 3 for k in K}
        for ax, d, unit in ((a1, Td, "N"), (a2, Pd, "W")):
            ax.axvline(nd, color=INK, lw=1.0, ls="-.")
            lo, hi = min(d["low"], d["high"]), max(d["low"], d["high"])
            ax.errorbar(nd, d["central"], yerr=[[d["central"] - lo], [hi - d["central"]]], fmt="D", ms=7, color=INK,
                        mfc=SURF, mew=1.8, capsize=4, zorder=6)
            fmt = "%.1f" if unit == "N" else "%.0f"
            ax.annotate(("design point %.0f rpm" % nd + chr(10)) + (fmt % d["central"]) + " " + unit + " (" + (fmt % lo) + "–" + (fmt % hi) + ")",
                        (nd, d["central"]), xytext=(-14, 22 if unit == "N" else 22), textcoords="offset points",
                        ha="right", fontsize=8, color=INK, bbox=dict(fc=SURF, ec="none", pad=1.5))
    a1.set_xlabel("rotor speed (rpm)"); a1.set_ylabel("3D thrust (N)"); a1.set_title("Thrust", loc="left", fontsize=10)
    a1.legend(frameon=False, loc="lower right", fontsize=8)
    a2.fill_between(rpm, Pb["high"], Pb["low"], color=ORANGE, alpha=0.18, lw=0, label="band (k_P, U_num)")
    a2.plot(rpm, Pb["central"], color=ORANGE, label="central")
    for k, mk in (("central", "o"), ("low", "v"), ("high", "^")):
        a2.plot(band[k]["rpm_12"], band[k]["Pshaft_12"], mk, color=INK, ms=6, zorder=5)
    a2.annotate("12 N operating points\n(band edges and central)", (band["central"]["rpm_12"], band["central"]["Pshaft_12"]),
                xytext=(-150, -28), textcoords="offset points", fontsize=8, color=INK2)
    a2.set_xlabel("rotor speed (rpm)"); a2.set_ylabel("shaft power incl. 10 % tare (W)"); a2.set_title("Shaft power", loc="left", fontsize=10)
    a2.legend(frameon=False, loc="upper left", fontsize=8)
    a1.set_xlim(rpm[0], rpm[-1]); a2.set_xlim(rpm[0], rpm[-1])
    fig.tight_layout(); fig.savefig(FIG / "f3_band_vs_rpm.png", dpi=160); plt.close(fig)

    # F4: method comparison at 2284 rpm, 2D-equivalent (thrust and aero power as two panels)
    comp = []
    try:
        b0 = post(Path(a.b0)); s = (n0 / float(meta(a.b0)["rpm"]))
        comp.append(("B0 wall-fn\n(1880 rpm, scaled)", b0["T"] * s ** 2, b0["P"] * s ** 3, INK2))
    except Exception:
        pass
    for lev in ("coarse", "medium"):
        if lev in res:
            comp.append((lev + "\nO-grid", res[lev]["T"], res[lev]["P"], col[lev]))
    for nm, v in res.get("lom1", {}).items():
        comp.append((nm, v["T"], v["P_aero"], AQUA))
    if comp:
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6))
        x = np.arange(len(comp))
        for axx, idx, yl in ((a1, 1, "2D-equivalent thrust (N)"), (a2, 2, "aero power (W)")):
            vals = [c[idx] for c in comp]
            axx.bar(x, vals, width=0.6, color=[c[3] for c in comp], edgecolor=SURF, linewidth=2)
            for xi, v in zip(x, vals):
                axx.text(xi, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
            axx.set_xticks(x); axx.set_xticklabels([c[0] for c in comp], fontsize=8); axx.set_ylabel(yl)
            axx.grid(axis="x", visible=False)
        a1.set_title("Thrust at 2284 rpm (no 3D correction)", loc="left", fontsize=10)
        a2.set_title("Aerodynamic power at 2284 rpm", loc="left", fontsize=10)
        fig.tight_layout(); fig.savefig(FIG / "f4_method_comparison.png", dpi=160); plt.close(fig)

    # F7: force per blade vs its own azimuth over the last revolution (coarse/prod case)
    NUMR = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"

    def blade_hist(case, j):
        rows = []
        for f in sorted((case / "postProcessing" / ("forces_blade%d" % j)).glob("*/forces.dat"), key=lambda p: float(p.parent.name)):
            for line in f.read_text().splitlines():
                if line.startswith("#") or not line.strip():
                    continue
                v = [float(x) for x in re.findall(NUMR, line)]
                if len(v) >= 13:
                    rows.append((v[0], v[1] + v[4], v[2] + v[5]))
        d = np.array(sorted(dict((r[0], r) for r in rows).values()))
        return d[:, 0], d[:, 1], d[:, 2]

    lev = "medium" if "medium" in res else "coarse"
    case, per, om = cases[lev], res[lev]["period"], res[lev]["omega"]
    sc = 0.250 / float(meta(case)["span"])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6), sharex=True)
    bcol = [BLUE, ORANGE, AQUA, YELLOW]
    th = math.radians(res[lev]["dir"])                 # mean thrust direction, atan2(Fx, Fy)
    ex, ey = math.sin(th), math.cos(th)                # unit vector along the mean thrust
    for j in range(1, 5):
        t, fx, fy = blade_hist(case, j)
        m = t > t[-1] - per
        psi = np.degrees(2 * math.pi * (j - 1) / 4 - om * t[m]) % 360   # blade azimuth (clockwise rotor)
        o = np.argsort(psi)
        fa = (fx[m] * ex + fy[m] * ey) * sc
        fp = (fx[m] * ey - fy[m] * ex) * sc
        a1.plot(psi[o], fa[o], color=bcol[j - 1], lw=1.4, label=f"blade {j}")
        a2.plot(psi[o], fp[o], color=bcol[j - 1], lw=1.4)
    for ax in (a1, a2):
        ax.set_xlabel("blade azimuth ψ (deg, from +x, rotor turning clockwise)"); ax.set_xticks([0, 90, 180, 270, 360])
        ax.axhline(0, color=INK2, lw=0.6)
    a1.set_ylabel("force along mean thrust (N, b = 250 mm)"); a2.set_ylabel("force across mean thrust (N)")
    a1.set_title(f"Per-blade force, last revolution ({lev} O-grid, {res[lev]['rpm']:.0f} rpm, 2D)", loc="left", fontsize=10)
    a2.set_title("Side force (cancels over the rotor)", loc="left", fontsize=10)
    a1.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "f7_blade_forces.png", dpi=160); plt.close(fig)

for lev in ("coarse", "medium"):
    if lev in res:
        r = res[lev]
        print(f"{lev}: T2D {r['T']:.2f} N  P {r['P']:.1f} W  FM2D {r['FM']:.3f}  dir {r['dir']:.1f}  nrev {r['nrev']:.2f}  "
              f"Ustat_T {r.get('U_stat_T', float('nan')):.3%}  per-rev {r.get('per_rev_T')}")
if gci:
    print("GCI:", json.dumps({q: gci[q] for q in ("T", "P", "FM")}, default=float), "r", round(gci["r"], 3))
for k in ("low", "central", "high"):
    e = band[k]
    print(f"{k:8s} T3D@{n0:.0f} {e['T3D_at_ref']:.2f} N  Pshaft {e['Pshaft_at_ref']:.0f} W  FM(rotor) {e['FM_rotor']:.2f}  "
          f"12 N: {e['rpm_12']:.0f} rpm {e['Pshaft_12']:.0f} W {e['torque_12']:.2f} N m | 10 N: {e['rpm_10']:.0f} rpm {e['Pshaft_10']:.0f} W")
