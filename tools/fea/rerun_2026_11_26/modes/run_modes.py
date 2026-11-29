"""Run the v21.3 rotor modal cases: Campbell 0-2756 rpm, separations in 2485-2505 rpm, run-up crossings,
eigenvalue lower-bound check, sensitivities, plots.  Writes results/*.json and campbell_*.png.

Usage (threads limited because a CFD run shares the laptop):
    export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
    python -B run_modes.py main      # model A (pitch locked): 5 support cases x tube shear modulus 5 / 9 GPa
    python -B run_modes.py link      # model B (linkage, screening): same support cases, G 5 / 9 GPa
    python -B run_modes.py sens      # one-at-a-time sensitivities (rest + band speeds)
    python -B run_modes.py verify    # full (unreduced) solution vs reduced; bound on the full model
    python -B run_modes.py plot      # Campbell PNGs from results/*.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import analyse as an
import build_v21_3 as b

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
OUT.mkdir(exist_ok=True)
TAU = 2 * math.pi

KB_AUD = 1 / 60000.0                                        # audit r14: 61804 at 60 N/um in series with the frame seat
FLEX_AUD = np.array([[2.449212089521714e-4, 1.2912569400814531e-5],   # audit r08_plate_shell.json "nominal" flex_mean
                     [1.2912569400807538e-5, 7.735387583798551e-5]])    # mm/N, lower / upper seat (frame only)
CASES = {
    "K7.5": dict(k_seat=7500.0),
    "K15": dict(k_seat=15000.0),
    "K30": dict(k_seat=30000.0),
    "K4.1": dict(k_seat=4100.0),
    "Faud": dict(Kmat=np.linalg.inv(FLEX_AUD + KB_AUD * np.eye(2))),
}
CASE_LABEL = {"K7.5": "7.5 N/um", "K15": "15 N/um", "K30": "30 N/um", "K4.1": "4.1 N/um (both seats)",
              "Faud": "audit frame seats (4.1 / 12.9 N/um + bearings)"}
GS = (5000.0, 9000.0)
RPMS = sorted(set([5.0] + list(np.arange(25.0, 2751.0, 25.0)) + [2485.0, 2490.0, 2495.0, 2500.0, 2505.0, 2756.0]))
BANDR = [2485.0, 2490.0, 2495.0, 2500.0, 2505.0]


def jdump(x):
    return json.dumps(x, indent=1, default=lambda o: o.tolist() if isinstance(o, np.ndarray) else float(o))


def run_case(name, kw, G, rpms=RPMS, h=5.0, nb=120, tag=None):
    t0 = time.time()
    m, info = b.build(h=h, G=G, **kw)
    m.assemble()
    m.prestress()
    rows = an.sweep(m, rpms, nb=nb)
    mg = an.margins(rows)
    cr = an.crossings(rows)
    bounds = [r["bound"] for r in rows]
    om2 = (2495.0 * TAU / 60) ** 2
    res = dict(case=name, G=G, h=h, kw={k: v for k, v in kw.items()}, nfree=m.nfree,
               info={k: v for k, v in info.items() if k in ("pitch_deg", "Kseat", "blade_cg_aft_of_pivot_mm",
                                                           "spider_split_g", "mass", "linkage")},
               mass=b.mass_report(m), margins=mg, crossings=cr,
               rod_force_2495_N=[float(x * om2) for x in getattr(m, "Nbar1", [])],
               bound=dict(all_first_ok=all(x["first_ok"] for x in bounds), all_ok=all(x["all_ok"] for x in bounds),
                          max_G_norm=max(x["G_norm_over_2Om"] for x in bounds),
                          min_slack_hz=min(x["f1"] - x["f1_lower"] for x in bounds),
                          at_2495=[x for r, x in zip(rows, bounds) if r["rpm"] == 2495.0]),
               points=an.campbell_points(rows), seconds=time.time() - t0,
               band_modes={str(r["rpm"]): r["modes"] for r in rows if r["rpm"] in BANDR})
    (OUT / ("%s.json" % (tag or "%s_G%d" % (name, G)))).write_text(jdump(res))
    return res


def print_table(r, fmax=200.0):
    for nm, d in sorted(r["margins"].items(), key=lambda kv: kv[1]["f2495"]):
        if d["f2495"] > fmax:
            continue
        s = d["sep"]
        worst = min(s.values())
        k = min(s, key=s.get)
        print("    %-5s %7.2f Hz %s (band %.2f-%.2f, share %.2f)  1P %5.1f  2P %5.1f  3P %5.1f  4P %5.1f  worst %5.1f %% vs %dP%s" % (
            nm, d["f2495"], "rot" if d["frame"] == "rotating" else "   ", d["f_band"][0], d["f_band"][1], d["share"],
            s[1], s[2], s[3], s[4], worst, k, "  <10 %" if worst < 10 else ""), flush=True)


def batch(prefix, extra):
    for G in GS:
        for name, kw in CASES.items():
            kw2 = dict(kw)
            kw2.update(extra)
            r = run_case(name, kw2, G, tag="%s%s_G%d" % (prefix, name, G))
            print("%s%-6s G %5.0f  dofs %d  %.0f s  bound first %s all %s  |G|/2Om %.4f  slack %.2f Hz%s" % (
                prefix, name, G, r["nfree"], r["seconds"], r["bound"]["all_first_ok"], r["bound"]["all_ok"],
                r["bound"]["max_G_norm"], r["bound"]["min_slack_hz"],
                ("  rod N %s" % np.round(r["rod_force_2495_N"], 1)) if r["rod_force_2495_N"] else ""))
            print_table(r)
            print("    crossings:", "; ".join("%s %dP @%.0f rpm (%.1f Hz)" % (c["family"], c["order"], c["rpm"], c["f_hz"])
                                            for c in r["crossings"]), flush=True)


def main():
    batch("A_", {})


def link():
    batch("B_", dict(linkage=True))


SENS = [
    ("primary", {}),
    ("blade 14.50 g (CAD solid)", dict(blade="cad")),
    ("bushings pinned in bending", dict(bushings="pinned")),
    ("spider: project solid-equivalent beams", dict(spider="project")),
    ("pulley free in torsion", dict(pulley_lock=False)),
    ("inner rings 0 g", dict(m_inner=0.0)),
    ("inner rings 9 g", dict(m_inner=9.0)),
    ("rod share kinetic (1.03 g)", dict(rod_share="kinetic")),
    ("rod share full (2.64 g)", dict(rod_share="full")),
    ("pitch frozen at +45.7 deg", dict(pitch=math.radians(45.71))),
    ("pitch frozen at -27.1 deg", dict(pitch=math.radians(-27.13))),
    ("tube shear modulus 42.3 GPa (project)", dict(G=42300.0)),
    ("mesh h 10 mm", dict(h=10.0)),
    ("mesh h 2.5 mm", dict(h=2.5)),
]


def sens():
    rpms = [5.0] + BANDR
    out = {}
    for case in ("K7.5", "K15"):
        for label, kw in SENS:
            kw2 = dict(CASES[case])
            kw2.update(kw)
            G = kw2.pop("G", 5000.0)
            h = kw2.pop("h", 5.0)
            tag = "S_%s_%s" % (case, "".join(ch if ch.isalnum() else "_" for ch in label)[:40])
            f = OUT / ("%s.json" % tag)
            r = json.loads(f.read_text()) if f.exists() else run_case(case, kw2, G, rpms=rpms, h=h, tag=tag)
            fs = sorted(((d["f2495"], n) for n, d in r["margins"].items() if d["f2495"] < 200))
            print("%-5s %-40s %s" % (case, label, "  ".join("%s %.1f" % (n, f) for f, n in fs)), flush=True)
    # project-like inputs (old-model assumptions with v21.3 masses) to compare with the audit replica
    for case in ("K7.5", "K15", "K30"):
        for linkage in (False, True):
            kw2 = dict(CASES[case])
            kw2.update(dict(spider="project", blade="cad", m_inner=0.0, linkage=linkage))
            r = run_case(case, kw2, 42300.0, rpms=[5.0, 2455.0, 2480.0] + BANDR,
                         tag="S_%s_projectlike%s" % (case, "_linkage" if linkage else ""))
            fs = sorted(((d["f2495"], n) for n, d in r["margins"].items() if d["f2495"] < 200))
            print("%-5s %-40s %s" % (case, "project-like inputs" + (" + linkage" if linkage else ""),
                                      "  ".join("%s %.1f" % (n, f) for f, n in fs)), flush=True)


def verify():
    """Full (unreduced) gyroscopic roots vs the reduced ones, and the lower bound with the full real modes."""
    out = {}
    for case, kw in (("K7.5", {}), ("K30", {}), ("K7.5 linkage", dict(linkage=True))):
        kw2 = dict(CASES[case.split()[0]])
        kw2.update(kw)
        m, info = b.build(h=5.0, G=5000.0, **kw2)
        m.assemble()
        m.prestress()
        om = -2495.0 * TAU / 60
        m.basis([0.0, -2756.0 * TAU / 60], 120)
        wr, _ = m.solve_reduced(om, vectors=False)
        fr = wr / TAU
        full = np.unique(np.round(np.concatenate([m.solve_full(om, f0, n=30) / TAU for f0 in (60.0, 160.0, 260.0)]), 6))
        lam, _ = m.real_modes(om, 40)
        O = abs(om)
        lo = (np.sqrt(O * O + lam) - O) / TAU
        hi = (np.sqrt(O * O + lam) + O) / TAU
        fsel = full[full < 300]
        k = min(len(fsel), len(lo))
        out[case] = dict(full_hz=fsel.tolist(), reduced_hz=fr[fr < 300].tolist(),
                         max_rel_diff=max(abs(a - fr[np.argmin(abs(fr - a))]) / a for a in fsel),
                         full_first=float(fsel[0]), full_real_min=float(math.sqrt(lam[0]) / TAU), bound_first=float(lo[0]),
                         bound_ok_first=bool(fsel[0] >= lo[0] * (1 - 1e-9)),
                         bound_ok_all=bool(np.all((fsel[:k] >= lo[:k] * (1 - 1e-9)) & (fsel[:k] <= hi[:k] * (1 + 1e-9)))))
        print(case, {kk: (round(v, 6) if isinstance(v, float) else v) for kk, v in out[case].items()
                     if kk not in ("full_hz", "reduced_hz")})
        print("   full    ", np.round(fsel, 3).tolist())
        print("   reduced ", np.round(fr[fr < 300], 3).tolist(), flush=True)
    (OUT / "verify_full_vs_reduced.json").write_text(jdump(out))


# ------------------------------------------------------------------------------------------------ plots
COL = {"WF": "#2a78d6", "WB": "#eb6834", "T0": "#1baf7a", "A0": "#eda100", "R0": "#eda100", "D2": "#8c8b85"}
MRK = {"WF": "o", "WB": "s", "T0": "^", "A0": "v", "R0": "D", "D2": "."}
LAB = {"WF": "whirl, forward (ND 1)", "WB": "whirl, backward (ND 1)", "T0": "torsion (ND 0)",
       "A0": "axial / umbrella (ND 0)", "R0": "radial (ND 0)", "D2": "ND 2, rotating frame (2P, 6P only)"}
INK, INK2, SURF = "#0b0b0b", "#52514e", "#fcfcfb"


def plot_panel(ax, res, title, fmax=250.0, rpm_max=2756.0):
    import matplotlib.pyplot as plt  # noqa: F401
    ax.set_facecolor(SURF)
    ax.axvspan(2485, 2505, color="#d9d8d3", lw=0, zorder=0)
    ax.axhspan(179.0, 199.0, xmin=0, xmax=1, color="#efeeea", lw=0, zorder=0)
    ax.axhline(183.7, color=INK2, lw=0.8, ls=(0, (1, 2)), zorder=1)
    ax.text(40, 185.5, "frame mode 183.7 Hz (179-199), audit A05-006, not coupled", fontsize=6.5, color=INK2)
    x = np.array([0, rpm_max])
    for k in (1, 2, 3, 4):
        ax.plot(x, k * x / 60, color=INK2, lw=0.9, zorder=2)
        xe = min(rpm_max, fmax * 60 / k * 0.97)
        ax.text(xe, k * xe / 60 + 2, "%dP" % k, fontsize=7, color=INK, ha="right", va="bottom")
    seen = set()
    pts = res["points"]
    for famname in ("D2", "R0", "A0", "T0", "WB", "WF"):
        p = np.array([(r, f) for fm, r, f, s in pts if fm == famname and f <= fmax])
        if not len(p):
            continue
        ax.scatter(p[:, 0], p[:, 1], s=4 if famname != "D2" else 2, c=COL[famname], marker=MRK[famname], lw=0,
                   zorder=3, label=LAB[famname] if famname not in seen else None)
        seen.add(famname)
    for c in res["crossings"]:
        if c["f_hz"] <= fmax:
            ax.plot(c["rpm"], c["f_hz"], marker="o", ms=4.5, mfc="none", mec=INK, mew=0.8, zorder=4)
    ax.set_xlim(0, rpm_max)
    ax.set_ylim(0, fmax)
    ax.grid(color="#e6e5e0", lw=0.5)
    for s in ax.spines.values():
        s.set_color("#bdbcb6")
    ax.tick_params(colors=INK2, labelsize=7)
    ax.set_title(title, fontsize=8.5, color=INK, loc="left")


def plot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for prefix, label in (("A_", "model A, blade pitch locked"), ("B_", "model B (screening): linkage, eccentric on the axis")):
        for G in GS:
            files = [(c, OUT / ("%s%s_G%d.json" % (prefix, c, G))) for c in ("K4.1", "K7.5", "K15", "K30")]
            if not all(f.exists() for _, f in files):
                continue
            fig, axs = plt.subplots(2, 2, figsize=(11, 8.2), sharex=True, sharey=True, facecolor=SURF)
            for ax, (c, f) in zip(axs.ravel(), files):
                res = json.loads(f.read_text())
                plot_panel(ax, res, "bearing + frame %s" % CASE_LABEL[c])
            for ax in axs[1]:
                ax.set_xlabel("rotor speed, rpm", fontsize=8, color=INK)
            for ax in axs[:, 0]:
                ax.set_ylabel("frequency seen by the frame, Hz", fontsize=8, color=INK)
            h, l = axs[0, 0].get_legend_handles_labels()
            h += [plt.Line2D([], [], color=INK2, lw=0.9), plt.Line2D([], [], marker="o", ls="", mfc="none", mec=INK),
                  plt.Rectangle((0, 0), 1, 1, color="#d9d8d3")]
            l += ["1P-4P excitation", "run-up crossing (0-2756 rpm)", "governed band 2485-2505 rpm"]
            fig.legend(h, l, loc="lower center", ncol=5, fontsize=7.5, frameon=False, markerscale=2.5)
            fig.suptitle("CycloDrone-M2 rotor, CAD v21.3, blade 16.13 g: Campbell diagram, %s, CFRP tube shear modulus "
                         "%.0f GPa" % (label, G / 1000), fontsize=10, color=INK, x=0.01, ha="left")
            fig.tight_layout(rect=(0, 0.06, 1, 0.97))
            fn = HERE / ("campbell_%s_G%d.png" % (prefix.strip("_"), G / 1000))
            fig.savefig(fn, dpi=150, facecolor=SURF)
            plt.close(fig)
            print("wrote", fn)


if __name__ == "__main__":
    {"main": main, "link": link, "sens": sens, "verify": verify, "plot": plot}[sys.argv[1]]()
