"""Post-processing for cage_netload.py (FEA_report_v19_netload.md).

Reads tools/fea/runs/netload/netload_results.json and the decks, and writes:
  * docs/research/figures/fea_v19/netload_summary.csv      (statics per configuration)
  * docs/research/figures/fea_v19/campbell_v19.csv         (complex modes, images, margins)
  * docs/research/figures/fea_v19/eeff_feedback.csv        (compliance, runaway / pre-set data)
  * docs/research/figures/fea_v19/fpin_vs_e.csv            (LOAD-1 pin resultant and pitch vs e)
  * figures: campbell_v19.png, eeff_vs_rpm.png, bearing_life_vs_spacing.png
Usage: python tools/fea/post_netload.py
"""
from __future__ import annotations

import csv
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "tools" / "fea" / "runs" / "netload"
FIG = ROOT / "docs" / "research" / "figures" / "fea_v19"
FIG.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
from tools.cyclo import vectoring as v  # noqa: E402

N_RATED = 2290.0
C_6802, C0_6802 = 1900.0, 1100.0      # SKF 61802 [M]
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]   # dataviz default, fixed order
INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"


# ------------------------------------------------------------------ statics
def deck_loads(inp: Path):
    """Applied point loads (node -> [fx, fy]) and node coordinates from a deck."""
    xyz, loads, mode = {}, {}, None
    for line in inp.read_text().splitlines():
        if line.startswith("*"):
            mode = "node" if line.strip() == "*NODE" else ("cload" if line.startswith("*CLOAD") else None)
            continue
        p = [s.strip() for s in line.split(",")]
        if mode == "node" and len(p) == 4:
            xyz[int(p[0])] = tuple(map(float, p[1:]))
        elif mode == "cload" and len(p) == 3:
            n, d, f = int(p[0]), int(p[1]), float(p[2])
            loads.setdefault(n, [0.0, 0.0])[d - 1] += f
    return xyz, loads


def bearing_names(inp: Path):
    t = inp.read_text()
    n1 = int(re.search(r"\*NSET,NSET=NBRG1\n(\d+)", t).group(1))
    n2 = int(re.search(r"\*NSET,NSET=NBRG2\n(\d+)", t).group(1))
    return n1, n2


def reactions(inp: Path):
    """Two simple supports on the shaft: statically determinate, so the reactions follow from
    equilibrium of the applied loads (centrifugal loads are self-balanced)."""
    xyz, loads = deck_loads(inp)
    n1, n2 = bearing_names(inp)
    z1, z2 = xyz[n1][2], xyz[n2][2]
    R1, R2 = np.zeros(2), np.zeros(2)
    for n, f in loads.items():
        z = xyz[n][2]
        f = np.array(f)
        r2 = -f * (z - z1) / (z2 - z1)
        R2 += r2
        R1 += -f - r2
    return float(np.linalg.norm(R1)), float(np.linalg.norm(R2))


def l10h(P, C=C_6802, n=N_RATED):
    return (C / P) ** 3 * 1e6 / (60 * n)


# ------------------------------------------------------------------ linkage feedback
E_GRID = np.arange(10.0, 19.51, 0.25)


def fpin_curve():
    """Mean eccentric-pin resultant at 2290 rpm vs eccentricity (LOAD-1, mm -> N)."""
    out = []
    for e in E_GRID:
        g = v.GEOM.with_(e=e / 1000)
        out.append(v.load_summary(v.link_loads(g=g, rpm=N_RATED, aero=False))["F_pin_mean"])
    return np.array(out)


def equilibrium(e_set, c, rpm, F):
    """Smallest e >= e_set with e - e_set = c F(e) (rpm/2290)^2, or None (no equilibrium)."""
    s = (rpm / N_RATED) ** 2
    ee = np.arange(e_set, E_GRID[-1] + 1e-9, 0.01)        # fine grid, F interpolated (smooth)
    gg = ee - e_set - c * np.interp(ee, E_GRID, F) * s       # g(e_set) <= 0 always
    idx = np.nonzero(gg >= 0)[0]
    if len(idx) == 0:
        return None                                         # no equilibrium before e = 19.5 mm
    i = idx[0]
    if i == 0:
        return float(ee[0])
    t = -gg[i - 1] / (gg[i] - gg[i - 1])
    return float(ee[i - 1] + t * (ee[i] - ee[i - 1]))


def fold_rpm(e_set, c, F):
    for rpm in np.arange(300, 3001, 5):
        if equilibrium(e_set, c, rpm, F) is None:
            return float(rpm - 5)
    return None


def e_set_for(target, c, F, rpm=N_RATED):
    """Eccentric setting that gives e_eff = target under load."""
    return target - c * float(np.interp(target, E_GRID, F)) * (rpm / N_RATED) ** 2


# ------------------------------------------------------------------ Campbell
def campbell(rows):
    """Classify complex rotating-frame modes by their slope vs spin frequency (Hz/Hz):
    slope < -0.5 forward whirl (f_s = f_r + Omega), > +0.5 backward (f_s = |f_r - Omega|),
    otherwise non-whirling (f_s = f_r).  Mode order is assumed preserved across rpm."""
    rows = sorted(rows, key=lambda r: r["rpm"])
    rpm = np.array([r["rpm"] for r in rows])
    Om = rpm / 60.0
    fr = np.array([r["complex"][:10] for r in rows])
    out = []
    for i in range(len(rows)):
        res = []
        for m in range(fr.shape[1]):
            slope = np.polyfit(Om, fr[:, m], 1)[0]
            kind = "F" if slope < -0.5 else ("B" if slope > 0.5 else "0")
            fs = fr[i, m] + Om[i] if kind == "F" else (abs(fr[i, m] - Om[i]) if kind == "B" else fr[i, m])
            res.append((fr[i, m], kind, fs))
        p1, p4 = Om[i], 4 * Om[i]
        m1 = min(abs(fs - p1) / p1 for _, _, fs in res)
        m4 = min(abs(fs - p4) / p4 for _, _, fs in res)
        # conservative bracket: every image of every mode
        imgs = [x for f, _, _ in res for x in (f, f + Om[i], abs(f - Om[i]))]
        c1 = min(abs(x - p1) / p1 for x in imgs)
        c4 = min(abs(x - p4) / p4 for x in imgs)
        out.append(dict(rpm=rpm[i], modes=res, m1=m1, m4=m4, c1=c1, c4=c4))
    return out


def main():
    res = json.loads((RUNS / "netload_results.json").read_text())
    F = fpin_curve()
    # ---- statics table
    st = res["static"]

    def find(shaft, S, f, belt, k):
        for r in st:
            if r["shaft"] == shaft and r["S"] == S and r["F_net"] == f and r["belt"] == belt and bool(r["k"]) == k:
                return r
        return None

    configs = sorted({(r["shaft"], r["S"]) for r in st}, key=lambda t: (t[0], t[1]))
    summ = []
    for shaft, S in configs:
        for k in (False, True):
            r0 = find(shaft, S, 0, 100.0, k)
            for f, belt in ((35, 100.0), (60, 100.0), (60, 130.0)):
                r = find(shaft, S, f, belt, k)
                if not r:
                    continue
                inp = RUNS / (r["job"] + ".inp")
                R1, R2 = reactions(inp)
                if k:
                    R1k, R2k = r["R_brg1"], r["R_brg2"]
                dpin = r["pins"][0] - r0["pins"][0]
                dhub = r["hub_lo"][0] - r0["hub_lo"][0]
                Pmax = max(R1, R2)
                summ.append(dict(shaft=shaft, S=S, bearings="springs 15 N/um" if k else "rigid",
                                 F_net=f, belt=belt, R_lo=round(R1), R_hi=round(R2),
                                 R_lo_spring=round(R1k) if k else "", R_hi_spring=round(R2k) if k else "",
                                 L10h_6802=round(l10h(Pmax)), s0_6802=round(C0_6802 / Pmax, 2),
                                 shaft_vm_MPa=round(r["smax"]["ESHAFT"], 1),
                                 dx_hub_mm=round(dhub, 3), dx_pins_mm=round(dpin, 3),
                                 c_mm_per_N=round(-dpin / f, 4), f1_prestressed_Hz=round(r["modes_prestressed"][0], 1)))
    with open(FIG / "netload_summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)

    # ---- linkage feedback per configuration (compliance from the 35 N case)
    comp = {}
    for s in summ:
        if s["F_net"] == 35:
            comp[(s["shaft"], s["S"], s["bearings"])] = s["c_mm_per_N"]
    feed = []
    rpms = np.arange(0, 2601, 50)
    curves = {}
    for key, c in comp.items():
        eq14 = equilibrium(14.0, c, N_RATED, F)
        es = e_set_for(14.0, c, F)
        feed.append(dict(shaft=key[0], S=key[1], bearings=key[2], c_mm_per_N=c, k_N_per_mm=round(1 / c, 1),
                         e_eff_at_2290_if_set_14=round(eq14, 2) if eq14 else "none (runaway)",
                         fold_rpm_if_set_14=fold_rpm(14.0, c, F),
                         e_set_for_14_at_2290=round(es, 2), fold_rpm_if_compensated=fold_rpm(es, c, F),
                         loop_gain_at_14=round(c * float(np.interp(14.0, E_GRID, np.gradient(F, E_GRID))), 2)))
        curves[key] = ([equilibrium(14.0, c, n, F) for n in rpms], [equilibrium(es, c, n, F) for n in rpms])
    with open(FIG / "eeff_feedback.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(feed[0].keys()))
        w.writeheader()
        w.writerows(feed)
    with open(FIG / "fpin_vs_e.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["e_mm", "F_pin_mean_N_2290rpm", "pitch_max_deg", "pitch_min_deg"])
        for e, f in zip(E_GRID, F):
            pr = v.pitch_range_deg(v.GEOM.with_(e=e / 1000))
            w.writerow([e, round(f, 2), round(pr[0], 2), round(pr[1], 2)])

    # ---- Campbell
    cb = res["campbell"]
    camp = {}
    lines = []
    for shaft, S in configs:
        for k in (False, True):
            rows = [r for r in cb if r["shaft"] == shaft and r["S"] == S and bool(r["k"]) == k]
            if len(rows) < 3:
                continue
            out = campbell(rows)
            camp[(shaft, S, k)] = out
            for o in out:
                lines.append(dict(shaft=shaft, S=S, bearings="springs" if k else "rigid", rpm=int(o["rpm"]),
                                  P1_Hz=round(o["rpm"] / 60, 2), P4_Hz=round(4 * o["rpm"] / 60, 2),
                                  margin_1P=round(o["m1"], 3), margin_4P=round(o["m4"], 3),
                                  cons_margin_1P=round(o["c1"], 3), cons_margin_4P=round(o["c4"], 3),
                                  modes=" ".join("%.1f%s->%.1f" % m for m in o["modes"])))
    with open(FIG / "campbell_v19.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lines[0].keys()))
        w.writeheader()
        w.writerows(lines)

    plots(summ, curves, camp, F)
    print(json.dumps(feed, indent=1))


def _style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(True, color="#e4e3df", lw=0.6)
    ax.set_axisbelow(True)


def plots(summ, curves, camp, F):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # 1) bearing life vs spacing (15x13 shaft, 6802)
    fig, ax = plt.subplots(figsize=(6.4, 3.8), facecolor=SURF)
    _style(ax)
    for i, (f, belt, lab) in enumerate(((35, 100.0, "nominal: 35 N resultant"), (60, 100.0, "design: 60 N"),
                                        (60, 130.0, "slot e = 15: 60 N, belt 130 N"))):
        pts = sorted((s["S"], s["L10h_6802"]) for s in summ
                     if s["shaft"] == "s15" and s["bearings"] == "rigid" and s["F_net"] == f and s["belt"] == belt)
        xs, ys = zip(*pts)
        ax.plot(xs, ys, "-o", color=SERIES[i], lw=2, ms=7, label=lab)
        ax.annotate("%d h" % ys[-1], (xs[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=8, color=INK2)
    ax.axhline(500, color=INK2, lw=1, ls="--")
    ax.text(20.5, 520, "500 h target (mechanical research §4.10)", fontsize=8, color=INK2, va="bottom")
    ax.set_yscale("log")
    ax.set_xlabel("6802 bearing centre spacing (mm)", color=INK, fontsize=9)
    ax.set_ylabel("L10 of the more loaded 6802 (h, 2290 rpm)", color=INK, fontsize=9)
    ax.set_title("Main-bearing life vs spacing, 15 × 13 shaft", color=INK, fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(FIG / "bearing_life_vs_spacing.png", dpi=160)
    plt.close(fig)

    # 2) self-consistent eccentricity vs rpm
    fig, ax = plt.subplots(figsize=(6.4, 3.8), facecolor=SURF)
    _style(ax)
    rpms = np.arange(0, 2601, 50)
    sel = [(("s15", 20, "springs 15 N/um"), "v18: 15×13 shaft, 20 mm spacing"),
           (("s15", 40, "springs 15 N/um"), "15×13 shaft, 40 mm spacing"),
           (("s20", 40, "springs 15 N/um"), "20×18 shaft, 40 mm spacing")]
    for i, (key, lab) in enumerate(sel):
        if key not in curves:
            continue
        a, b = curves[key]
        ya = [x if x is not None else np.nan for x in a]
        yb = [x if x is not None else np.nan for x in b]
        ax.plot(rpms, ya, "-", color=SERIES[i], lw=2, label=lab + ", e set 14")
        ax.plot(rpms, yb, "--", color=SERIES[i], lw=2, label=lab + ", e pre-set")
    ax.axvline(N_RATED, color=INK2, lw=1, ls=":")
    ax.text(N_RATED + 15, 12.2, "rated\n2290", fontsize=8, color=INK2)
    ax.set_ylim(10, 19.5)
    ax.set_xlabel("rotor speed (rpm)", color=INK, fontsize=9)
    ax.set_ylabel("loaded eccentricity e_eff (mm)", color=INK, fontsize=9)
    ax.set_title("Eccentricity under the rod resultant (curve ends = no equilibrium)", color=INK,
                 fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=7, labelcolor=INK, ncol=1)
    fig.tight_layout()
    fig.savefig(FIG / "eeff_vs_rpm.png", dpi=160)
    plt.close(fig)

    # 3) Campbell: stationary images for v18 spacing vs 40 mm (15x13, sprung bearings)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.0), facecolor=SURF, sharey=True)
    for ax, key, title in ((axs[0], ("s15", 20, True), "v18: 20 mm spacing"),
                           (axs[1], ("s15", 40, True), "40 mm spacing")):
        _style(ax)
        if key not in camp:
            continue
        out = camp[key]
        r = np.array([o["rpm"] for o in out])
        nm = len(out[0]["modes"])
        for m in range(nm):
            kind = out[0]["modes"][m][1]
            fs = [o["modes"][m][2] for o in out]
            ax.plot(r, fs, "-", color=SERIES[0] if kind == "F" else (SERIES[1] if kind == "B" else SERIES[2]),
                    lw=1.5)
        rr = np.linspace(1400, 2500, 50)
        ax.plot(rr, rr / 60, color=INK, lw=1.2, ls="--")
        ax.plot(rr, 4 * rr / 60, color=INK, lw=1.2, ls="-.")
        ax.text(2420, 2420 / 60 + 4, "1P", fontsize=8, color=INK)
        ax.text(2420, 4 * 2420 / 60 + 4, "4P", fontsize=8, color=INK)
        ax.axvspan(1700, 2400, color="#e4e3df", alpha=0.5, lw=0)
        ax.set_title(title, color=INK, fontsize=10, loc="left")
        ax.set_xlabel("rotor speed (rpm)", color=INK, fontsize=9)
        ax.set_ylim(0, 260)
    axs[0].set_ylabel("stationary-frame frequency (Hz)", color=INK, fontsize=9)
    from matplotlib.lines import Line2D
    axs[1].legend([Line2D([], [], color=SERIES[0], lw=2), Line2D([], [], color=SERIES[1], lw=2),
                   Line2D([], [], color=SERIES[2], lw=2)],
                  ["forward whirl", "backward whirl", "non-whirling"], frameon=False, fontsize=8,
                  labelcolor=INK, loc=(0.02, 0.58))
    fig.suptitle("Campbell, 15 × 13 shaft, bearings 15 N/µm (shaded: 1700–2400 rpm band)", color=INK,
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(FIG / "campbell_v19.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()


def drop_spurious(rows, tol=0.05):
    """Remove complex eigenvalues that coincide with a degenerate (whirl) pair of the real
    prestressed modes: a whirl pair cannot appear unsplit in the Coriolis solution, so such a
    value is a spurious copy (seen once, at 2290 rpm with sprung bearings, CAD v19 final).
    Keeps the 10 lowest remaining values."""
    out = []
    for r in rows:
        real = r["real"]
        pairs = [real[i] for i in range(len(real) - 1) if abs(real[i + 1] - real[i]) < tol]
        cx = [f for f in r["complex"] if not any(abs(f - p) < tol for p in pairs)]
        out.append(dict(r, complex=cx[:9]))
    return out
