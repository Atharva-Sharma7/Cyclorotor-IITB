"""Envelope tables, CSVs and figure of the linkage load set (reads the models, not the JSON).

DESIGN case: 16.13 g skin-and-foam blade (SF16), e_eff 14.0 mm, 2505 rpm (top governed speed), pivot friction
mu 0.09, CFD aero x 1.0.  It governs every design-set extreme except the mean pin force along the slot
(frictionless SF16, +0.5 N).
BOUND: worst over {U16, SF16} x aero {0, 0.85, 1.0, 1.25} x e_eff {14.0, 14.4} x mu {0, 0.09} at 2505 rpm.
All loads scale with rpm^2 (inertia, aero and friction alike): 2495 rpm = x 0.99203, 2515 rpm = x 1.00801.
Usage: python -P -E -B make_envelope.py [--rod 115.08] [--aero aero_og_prod_r2_h36.npz] [--tag L115p08]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linkage_model as lm  # noqa: E402
import linkage_loads as ll  # noqa: E402

INK, INK2, SURF, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e4e3df"
S1, S2, S3, S4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"


def up(x, d=1):
    f = 10 ** d
    return math.ceil(x * f - 1e-9) / f if x >= 0 else -math.ceil(-x * f - 1e-9) / f


def stats(y):
    return dict(max=float(np.max(y)), min=float(np.min(y)), mean=float(np.mean(y)), alt=float(0.5 * np.ptp(y)))


def quantities(k, bl, rot):
    b0 = bl[0]; b4 = bl[3]
    Fc = np.hypot(*b0["FC"])
    i = int(np.argmax(Fc))
    q = dict(
        rod_N_crank_eye=stats(b0["N_C"]), rod_N_ecc_eye=stats(b0["N_E"]),
        FC_mag=stats(Fc), FC_par=stats(b0["FC_par"]), FC_perp=stats(b0["FC_perp"]),
        FC_angle_at_max_deg=float(math.degrees(math.atan2(b0["FC_perp"][i], b0["FC_par"][i]))),
        FC_az_at_max_deg=float(math.degrees(k.az[i])),
        M_crank_spar=stats(b0["M_cs"]), M_crank_spar_rod_only=stats(b0["M_cs_rod"]),
        F_crank_root_mag=stats(np.hypot(*b0["F_root"])),
        M_pin_face_by_blade=[stats(np.hypot(*b["M_pin"])) for b in bl],
        bush_lo_by_blade=[stats(np.hypot(*b["F_lo"])) for b in bl],
        bush_hi_by_blade=[stats(np.hypot(*b["F_hi"])) for b in bl],
        pin_x_along=stats(rot["Fpin"][0]), pin_y_across=stats(rot["Fpin"][1]), pin_mag=stats(np.hypot(*rot["Fpin"])),
        pin_4P_x=lm.harmonics(rot["Fpin"][0])["A4"], pin_4P_y=lm.harmonics(rot["Fpin"][1])["A4"],
        rod_on_pin_mag=stats(np.hypot(*bl[0]["FE"])),
        insert_M_x=stats(rot["Mins"][0]), insert_M_y=stats(rot["Mins"][1]), insert_M_mag=stats(np.hypot(*rot["Mins"])),
        tau=stats(rot["tau"]), tau_4P=lm.harmonics(rot["tau"])["A4"],
        theta_max_deg=float(np.degrees(k.theta.max())), theta_min_deg=float(np.degrees(k.theta.min())),
    )
    return q


def flatten(q, prefix=""):
    out = {}
    for kk, v in q.items():
        if isinstance(v, dict):
            out.update(flatten(v, prefix + kk + "."))
        elif isinstance(v, list):
            for j, x in enumerate(v):
                out.update(flatten(x, prefix + f"{kk}[{j + 1}].") if isinstance(x, dict) else {prefix + f"{kk}[{j + 1}]": x})
        else:
            out[prefix + kk] = v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rod", type=float, default=115.08)
    ap.add_argument("--aero", default=str(HERE / "aero_og_prod_r2_h36.npz"))
    ap.add_argument("--tag", default="L115p08")
    a = ap.parse_args()
    aero = None if a.aero.lower() == "none" else a.aero
    design = ("SF16", 14.0, 2505.0, 0.09, 1.0)
    runs = {}
    afs = (0.0, 0.85, 1.0, 1.25) if aero else (0.0,)
    for bc, e, mu, af in itertools.product(("U16", "SF16"), (14.0, 14.4), (0.0, 0.09), afs):
        g = lm.Geometry(L=a.rod, e=e)
        k, body, rod, src, bl, rot = ll.run_case(g, bc, 2505.0, mu, aero, af)
        name = f"{bc}_e{e:g}_n2505_mu{mu:g}_a{af:g}"
        runs[name] = (k, bl, rot, quantities(k, bl, rot))
    dname = f"{design[0]}_e{design[1]:g}_n2505_mu{design[3]:g}_a{design[4] if aero else 0:g}"
    dq = runs[dname][3]
    flat = {n: flatten(r[3]) for n, r in runs.items()}
    keys = list(flat[dname].keys())
    bound = {}
    for kk in keys:
        if not isinstance(flat[dname][kk], float):
            continue
        vals = {n: f[kk] for n, f in flat.items()}
        hi = max(vals, key=vals.get); lo = min(vals, key=vals.get)
        bound[kk] = dict(max=vals[hi], max_case=hi, min=vals[lo], min_case=lo)
    env = dict(rod_mm=a.rod, design_case=dname, speed_scale={"2495": (2495 / 2505) ** 2, "2515": (2515 / 2505) ** 2},
               design=dq, bound=bound)
    (HERE / f"envelope_{a.tag}.json").write_text(json.dumps(env, indent=1))
    # CSVs of the design case and of the bound cases that set the main peaks
    csv_cases = {dname}
    for kk in ("rod_N_crank_eye.min", "rod_N_ecc_eye.max", "FC_mag.max", "M_crank_spar.max", "pin_mag.max",
               "insert_M_mag.max", "tau.min", "bush_lo_by_blade[4].max"):
        if kk in bound:
            csv_cases.add(bound[kk]["max_case"] if kk.endswith("max") else bound[kk]["min_case"])
    for n in sorted(csv_cases):
        k, bl, rot, _ = runs[n]
        ll.write_csvs(a.tag, n, k, bl, rot)
    print("design case", dname)
    print(json.dumps({kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in flatten(dq).items()}, indent=0))
    print("bound:")
    for kk, v in bound.items():
        print("  %-34s max %9.3f (%s)  min %9.3f (%s)" % (kk, v["max"], v["max_case"], v["min"], v["min_case"]))
    print("CSV cases:", sorted(csv_cases))
    plot(a.tag, runs, dname, aero is not None)


def plot(tag, runs, dname, has_aero):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    k, bl, rot, _ = runs[dname]
    other = dname.replace("_mu0.09", "_mu0")
    ko, blo, roto, _ = runs[other]
    deg = np.degrees(k.az)
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 7.4), facecolor=SURF)
    for ax in axs.flat:
        ax.set_facecolor(SURF)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        for s_ in ("left", "bottom"):
            ax.spines[s_].set_color(INK2)
        ax.tick_params(colors=INK2, labelsize=8)
        ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
        ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 60))
        ax.axhline(0, color=INK2, lw=0.6)
    b0 = bl[0]
    ax = axs[0, 0]
    ax.plot(deg, b0["N_C"], color=S1, lw=2, label="strip at crank eye")
    ax.plot(deg, b0["N_E"], color=S2, lw=2, label="strip at eccentric eye")
    ax.set_title("Rod axial force (N), tension +", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("blade azimuth (deg, CCW from +x)", fontsize=8.5, color=INK2)
    ax = axs[0, 1]
    ax.plot(deg, np.hypot(*b0["FC"]), color=S1, lw=2, label="|F|")
    ax.plot(deg, b0["FC_par"], color=S2, lw=2, label="along crank (pivot to pin) +")
    ax.plot(deg, b0["FC_perp"], color=S3, lw=2, label="across crank (z x crank) +")
    ax.set_title("Crank-pin force from the 684ZZ (N), crank frame", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("blade azimuth (deg)", fontsize=8.5, color=INK2)
    ax = axs[0, 2]
    ax.plot(deg, b0["M_cs"], color=S1, lw=2, label="total (rod + crank and pin inertia)")
    ax.plot(deg, b0["M_cs_rod"], color=S2, lw=2, label="rod force only")
    ax.set_title("Crank moment into the spar, about z (N m)", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("blade azimuth (deg)", fontsize=8.5, color=INK2)
    ax = axs[1, 0]
    ax.plot(deg, np.hypot(*bl[3]["F_lo"]), color=S1, lw=2, label="lower, blade 4 (lowest rod)")
    ax.plot(deg, np.hypot(*bl[0]["F_hi"]), color=S2, lw=2, label="upper, blade 1")
    ax.set_title("Pivot bushing radial load (N)", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("blade azimuth (deg)", fontsize=8.5, color=INK2)
    ax = axs[1, 1]
    ax.plot(deg, rot["Fpin"][0], color=S1, lw=2, label="along slot (+x, opens e)")
    ax.plot(deg, rot["Fpin"][1], color=S2, lw=2, label="across slot (+y)")
    ax.plot(deg, np.hypot(*rot["Fpin"]), color=S3, lw=2, label="|F|")
    ax.set_title("Eccentric-pin resultant, 4 rods (N)", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("rotor angle (deg; blade 1 azimuth)", fontsize=8.5, color=INK2)
    ax = axs[1, 2]
    ax.plot(deg, rot["tau"], color=S1, lw=2, label="mu 0.09")
    ax.plot(deg, roto["tau"], color=S2, lw=2, label="mu 0")
    ax.set_title("Turntable torque (N m), CCW +", fontsize=9.5, loc="left", color=INK)
    ax.set_xlabel("rotor angle (deg)", fontsize=8.5, color=INK2)
    for ax in axs.flat:
        ax.legend(frameon=False, fontsize=7.5, labelcolor=INK)
    fig.suptitle("CAD v21.3 linkage loads, rod %.2f mm: %s (16.13 g skin-and-foam blade, e_eff 14.0 mm, 2505 rpm, "
                 "pivot friction 0.09, 2D CFD aero x 1.0%s)" % (k.g.L, dname, "" if has_aero else "; NO AERO"),
                 fontsize=10, x=0.01, ha="left", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(HERE / f"loads_{tag}.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
