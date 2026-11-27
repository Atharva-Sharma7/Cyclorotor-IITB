"""Post-processing of the strut-spigot decks: bond-line shear and peel along the joint, three mesh levels.

    python post_strut.py strut_spigot_L1 strut_spigot_L2 strut_spigot_L3

Reads the nodal stresses of the .frd at the bond line's mid-thickness (r = 1.240 mm). Those nodes lie inside the
adhesive, so the nodal average uses adhesive elements only. Axisymmetric: x = r, y = z, so SXY = tau_rz (bond
shear), SXX = sigma_rr (peel), SYY = axial. Checks: the reaction (CalculiX expands axisymmetric elements to a 2 deg
sector, so the reported force is 252 / 180 = 1.4 N) and the bond shear averaged over the length against 252 N /
(2 pi r L). Also gives the axial stress in the spigot at the tube end and in the CFRP wall at the bond end.
Writes post_strut.json and strut_spigot.png.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE / "decks"


def read_frd_block(path, name):
    """{node: tuple(values)} of the first result block called `name` (e.g. STRESS, DISP)."""
    out, on = {}, False
    for line in open(path, errors="replace"):
        if line.startswith(" -4") and name in line:
            on = True; continue
        if on:
            if line.startswith(" -1"):
                nid = int(line[3:13]); vals = [float(line[13 + 12 * k:25 + 12 * k]) for k in range((len(line.rstrip()) - 13) // 12)]
                out[nid] = tuple(vals)
            elif line.startswith(" -3"):
                break
    return out


def post(job):
    meta = json.loads((D / (job + ".json")).read_text())
    X = np.load(D / (job + "_X.npy"))
    S = read_frd_block(D / (job + ".frd"), "STRESS")
    ids = np.array(sorted(S)); s = np.array([S[i] for i in ids]); x = X[ids - 1]
    rm = 0.5 * (meta["RS"] + meta["RI"])
    mid = (np.abs(x[:, 0] - rm) < 1e-6) & (x[:, 1] >= -1e-9) & (x[:, 1] <= meta["LB"] + 1e-9)
    z = x[mid, 1]; o = np.argsort(z); z = z[o]
    tau = s[mid, 3][o]; peel = s[mid, 0][o]
    tau_avg = np.trapezoid(tau, z) / meta["LB"]
    hand = meta["hand_tau_avg_MPa"]
    d_end = np.minimum(z, meta["LB"] - z)
    rows = {}
    for d in (0.0, 0.02, 0.05, 0.1, 0.25):
        m = d_end >= d - 1e-9
        rows["%.2f" % d] = dict(tau_max=float(np.abs(tau[m]).max()), peel_max=float(peel[m].max()),
                                peel_min=float(peel[m].min()))
    # axial stress in the spigot at the tube end (z = 0) and in the tube wall at the bond end (z = LB)
    sp = (np.abs(x[:, 1]) < 1e-6) & (x[:, 0] < meta["RS"] - 1e-6)
    tw = (np.abs(x[:, 1] - meta["LB"]) < 1e-6) & (x[:, 0] > meta["RI"] + 1e-6)
    tot = 0.0
    for line in (D / (job + ".dat")).read_text().splitlines():
        p = line.split()
        if len(p) == 3:
            try:
                tot = float(p[1])
            except ValueError:
                pass
    res = dict(job=job, level=meta["level"], h_min=meta["h_min"], n_nodes=meta["n_nodes"],
               reaction_axial_2deg_N=tot, reaction_axial_360deg_N=tot * 180.0,
               tau_avg_from_fe=float(tau_avg), tau_avg_hand=hand, readout=rows,
               spigot_axial_at_tube_end_max=float(s[sp, 1].max()), spigot_axial_nominal=meta["F_N"] / (math.pi * meta["RS"] ** 2),
               tube_axial_at_bond_end_max=float(s[tw, 1].max()), tube_axial_nominal=meta["F_N"] / meta["tube_area"],
               curve=dict(z=z.tolist(), tau=tau.tolist(), peel=peel.tolist()))
    return res


if __name__ == "__main__":
    allr = {j: post(j) for j in sys.argv[1:]}
    (HERE / "post_strut.json").write_text(json.dumps(allr, indent=1))
    for j, r in allr.items():
        print("%s h %.4f: reaction %.1f N, tau avg FE %.3f / hand %.3f MPa; tau_max d>=0 %.2f, d>=0.05 %.2f, d>=0.1 %.2f, "
              "d>=0.25 %.2f; peel max d>=0.1 %.2f MPa; spigot %.1f (nom %.1f), tube %.1f (nom %.1f) MPa" % (
                  j, r["h_min"], r["reaction_axial_360deg_N"], r["tau_avg_from_fe"], r["tau_avg_hand"],
                  r["readout"]["0.00"]["tau_max"], r["readout"]["0.05"]["tau_max"], r["readout"]["0.10"]["tau_max"],
                  r["readout"]["0.25"]["tau_max"], r["readout"]["0.10"]["peel_max"], r["spigot_axial_at_tube_end_max"],
                  r["spigot_axial_nominal"], r["tube_axial_at_bond_end_max"], r["tube_axial_nominal"]))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for j, r in allr.items():
        ax.plot(r["curve"]["z"], np.abs(r["curve"]["tau"]), label="bond shear |tau_rz|, %s (h %.4f mm)" % (r["level"], r["h_min"]))
    last = allr[list(allr)[-1]]
    ax.plot(last["curve"]["z"], last["curve"]["peel"], "k--", lw=1, label="peel sigma_rr, %s" % last["level"])
    ax.axhline(last["tau_avg_hand"], color="grey", lw=1, ls=":", label="average shear %.2f MPa" % last["tau_avg_hand"])
    ax.axhline(8.0, color="red", lw=1, ls=":", label="project allowable 8 MPa (average)")
    ax.set_xlabel("z along the bond (mm): 0 = tube end, 6 = spigot tip"); ax.set_ylabel("MPa")
    ax.set_title("Strut spigot bond, 252 N axial (CAD v21.3; axisymmetric CalculiX)", fontsize=10)
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(HERE / "strut_spigot.png", dpi=150)
    print("wrote strut_spigot.png")
