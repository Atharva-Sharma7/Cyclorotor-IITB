"""Prepare (do NOT run) CalculiX cross-check decks for the Python rotor model, and the Python reference values.

CalculiX beams (B32R, expanded to C3D20R) need homogeneous isotropic sections, so the cross-check variant is the
model with the project's section idealisation, which both codes can represent exactly:
  * CFRP tubes isotropic E 110 GPa, nu 0.3 (G 42.3 GPa), PIPE sections; spider arms / rims solid-equivalent RECT
    5.02 x 6 / 5.02 x 4, E 50 GPa, nu 0.3 (cage_netload.py); crank RECT 4.5 x 10 Al; pins CIRC with the DIAMETER 4.0
    (audit C07: CalculiX reads the CIRC value as a diameter); blade 16.13 g, all v21.3 masses as in build_v21_3.py;
    bearings 7.5 N/um (SPRINGA to ground in x and y); pulley rotation and the lower bearing's axial dof fixed.
  * Every point mass of the Python model is a *MASS element tied to its master node by *RIGID BODY (ties too).
Decks (written to ccx/):
  xcheck_K7.5_f0.inp     : *FREQUENCY, 20 modes, no rotation       -> compare with reference_python.json "f0_hz"
  xcheck_K7.5_ps2505.inp : *STATIC centrifugal 2505 rpm, then *FREQUENCY,PERTURBATION -> compare with
                           "ps2505_Ksig_hz" (initial-stress stiffness only) or "ps2505_all_hz" (+ rigid-link and
                           spin-softening terms), depending on which terms CalculiX includes (to be confirmed).
Not run here: CalculiX is not installed on this laptop (installing needs the user's approval). Syntax is unverified.
Run later in WSL, one job at a time:  OMP_NUM_THREADS=2 ~/mamba/envs/fea/bin/ccx -i xcheck_K7.5_f0
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

import build_v21_3 as b

HERE = Path(__file__).resolve().parent
OUTD = HERE / "ccx"
TAU = 2 * math.pi

SECT = {   # beam tag -> (ccx section line, direction line, material)
    "shaft": ("PIPE\n10.,1.25", "1.,0.,0.", "CF_TUBE"),
    "spar": ("PIPE\n4.,0.8", None, "CF_TUBE"),
    "crank": ("RECT\n4.5,10.", "0.,0.,1.", "AL_MASSLESS"),
    "pin": ("CIRC\n4.", "1.,0.,0.", "STEEL"),
    "pin_in_crank": ("CIRC\n4.", "1.,0.,0.", "STEEL"),
    "arm_lo": ("RECT\n5.02,6.", "0.,0.,1.", "SPD_ARM"),
    "arm_hi": ("RECT\n5.02,6.", "0.,0.,1.", "SPD_ARM"),
    "rim_lo": ("RECT\n5.02,4.", "0.,0.,1.", "SPD_RIM"),
    "rim_hi": ("RECT\n5.02,4.", "0.,0.,1.", "SPD_RIM"),
}


def deck(m, info, steps, title):
    X = np.array(m.X)
    L = ["*HEADING", "CycloDrone-M2 rotor v21.3 cross-check (prepared by ccx_deck.py, not run) " + title, "*NODE"]
    L += ["%d,%.6f,%.6f,%.6f" % (i + 1, *x) for i, x in enumerate(X)]
    nid = len(X)
    extra_nodes, elems = [], {}
    eid = 0
    for a, bb, sec, vref, tag in m.beams:
        if tag not in SECT:
            raise ValueError(tag)
        nid += 1
        extra_nodes.append((nid, 0.5 * (X[a] + X[bb])))
        eid += 1
        elems.setdefault(tag, []).append((eid, a + 1, nid, bb + 1, vref))
    L += ["%d,%.6f,%.6f,%.6f" % (i, *x) for i, x in extra_nodes]
    # point masses: one node per cloud point; a cloud on a fully tied node joins that node's master rigid body
    def master_of(n):
        if n in m.ties and all(m.ties[n][1]):
            return m.ties[n][0]
        return n
    mass_nodes = []
    for ci, (master, pts, ms, tag) in enumerate(m.clouds):
        if tag.startswith("beam:"):
            continue          # beam mass comes from the section density in CalculiX (no double counting)
        for p, w in zip(pts, ms):
            nid += 1
            mass_nodes.append((nid, p, w, master_of(master) + 1, ci))
    L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p, w, ms_, ci in mass_nodes]
    # ground nodes for the springs
    gnodes = []
    for nodes, dof, Km in m.springs:
        for n, kval in zip(nodes, np.diag(Km)):
            nid += 1
            off = np.zeros(3)
            off[dof] = 50.0
            gnodes.append((nid, X[n] + off, n + 1, kval))
    L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p, n, k in gnodes]
    # beams: one elset per tag (the spar and pin directions differ per blade, so those get one elset per element group)
    sec_lines = []
    for tag, lst in elems.items():
        groups = {}
        for e, a, mid, c, vref in lst:
            d = SECT[tag][1]
            if d is None:
                d = "%.6f,%.6f,%.6f" % tuple(vref)
            groups.setdefault(d, []).append((e, a, mid, c))
        for gi, (d, els) in enumerate(groups.items()):
            es = "E_%s_%d" % (tag.upper(), gi)
            L.append("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
            L += ["%d,%d,%d,%d" % x for x in els]
            sec_lines.append("*BEAM SECTION,ELSET=%s,MATERIAL=%s,SECTION=%s\n%s" % (es, SECT[tag][2], SECT[tag][0], d))
    # masses
    mass_lines = []
    for i, p, w, master, ci in mass_nodes:
        eid += 1
        L.append("*ELEMENT,TYPE=MASS,ELSET=EM%d\n%d,%d" % (eid, eid, i))
        mass_lines.append("*MASS,ELSET=EM%d\n%.9g" % (eid, w))
    # springs
    for i, p, n, k in gnodes:
        eid += 1
        L.append("*ELEMENT,TYPE=SPRINGA,ELSET=ES%d\n%d,%d,%d" % (eid, eid, n, i))
        mass_lines.append("*SPRING,ELSET=ES%d\n\n%.1f" % (eid, k))
    # materials: arm / rim densities reproduce the Python beam masses (mass per length / section area)
    mpl_arm = info["sec_arm"]["mpl"] if "sec_arm" in info else None
    L += ["*MATERIAL,NAME=CF_TUBE\n*ELASTIC\n110000.,0.3\n*DENSITY\n1.55e-9",
          "*MATERIAL,NAME=STEEL\n*ELASTIC\n210000.,0.3\n*DENSITY\n%.6g" % (2.7128e-6 / 27.5 / (math.pi * 4.0)),
          "*MATERIAL,NAME=AL_MASSLESS\n*ELASTIC\n70000.,0.33\n*DENSITY\n1e-15",
          "*MATERIAL,NAME=SPD_ARM\n*ELASTIC\n50000.,0.3\n*DENSITY\n%.6g" % (info["sec_arm"]["mpl"] / (5.02 * 6.0)),
          "*MATERIAL,NAME=SPD_RIM\n*ELASTIC\n50000.,0.3\n*DENSITY\n%.6g" % (info["sec_rim"]["mpl"] / (5.02 * 4.0))]
    L += sec_lines + mass_lines
    # rigid bodies: ties (grouped by master) and clouds (each with its master)
    rb = {}
    for s, (mst, mask) in m.ties.items():
        if all(mask):
            rb.setdefault(mst + 1, set()).add(s + 1)
    for i, p, w, master, ci in mass_nodes:
        rb.setdefault(master, set()).add(i)
    for k, (mst, mem) in enumerate(sorted(rb.items())):
        L.append("*NSET,NSET=RB%d\n%s" % (k, ",\n".join(",".join(str(x) for x in chunk) for chunk in
                                                         np.array_split(sorted(mem | {mst}), max(1, len(mem) // 12 + 1)))))
        L.append("*RIGID BODY,NSET=RB%d,REF NODE=%d" % (k, mst))
    L.append("*NSET,NSET=NGROUND\n" + ",".join(str(i) for i, p, n, k in gnodes))
    L.append("*BOUNDARY\nNGROUND,1,3")
    for n, dof in sorted(m.fixed):
        L.append("%d,%d,%d" % (n + 1, dof + 1, dof + 1))
    L.append("*ELSET,ELSET=EALL\n" + ",\n".join(sorted({ln.split("ELSET=")[1].split(",")[0] for ln in sec_lines})))
    # all mass elements, for the centrifugal load (CalculiX support of CENTRIF on MASS elements to be confirmed)
    mel = [ln.split("ELSET=")[1].split("\n")[0] for ln in mass_lines if ln.startswith("*MASS")]
    L.append("*ELSET,ELSET=EMASSALL\n" + ",\n".join(",".join(c) for c in np.array_split(np.array(mel), max(1, len(mel) // 10))))
    L += steps
    return "\n".join(L) + "\n"


def main():
    OUTD.mkdir(exist_ok=True)
    kw = dict(h=5.0, G=42300.0, spider="project", k_seat=7500.0)
    m, info = b.build(**kw)
    m.assemble()
    m.prestress()
    # Python reference values for exactly this variant
    lam0, _ = m.real_modes(0.0, 20)
    om = 2505.0 * TAU / 60
    import scipy.sparse.linalg as sla
    Ksig = (m.K0 + om * om * m.Ksig1).tocsc()
    w2s, _ = sla.eigsh(Ksig, k=20, M=m.M.tocsc(), sigma=0.0, which="LM")
    lam_all, _ = m.real_modes(om, 20)
    ref = dict(variant=kw, f0_hz=sorted((np.sqrt(lam0) / TAU).tolist()),
               ps2505_Ksig_hz=sorted((np.sqrt(np.sort(w2s)) / TAU).tolist()),
               ps2505_all_hz=sorted((np.sqrt(lam_all) / TAU).tolist()),
               note="rotating-frame real modes (no Coriolis); f0 = non-rotating")
    (OUTD / "reference_python.json").write_text(json.dumps(ref, indent=1))
    f0 = ["*STEP\n*FREQUENCY\n20\n*NODE FILE\nU\n*END STEP"]
    w2 = om * om
    ps = ["*STEP\n*STATIC\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\nEMASSALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*END STEP"
          % (w2, w2),
          "*STEP,PERTURBATION\n*FREQUENCY\n20\n*NODE FILE\nU\n*END STEP"]
    (OUTD / "xcheck_K7.5_f0.inp").write_text(deck(m, info, f0, "non-rotating real modes"))
    (OUTD / "xcheck_K7.5_ps2505.inp").write_text(deck(m, info, ps, "prestressed real modes, 2505 rpm"))
    print("reference f0 (Hz):", np.round(ref["f0_hz"][:12], 2).tolist())
    print("reference 2505 rpm, K + Ksig only:", np.round(ref["ps2505_Ksig_hz"][:12], 2).tolist())
    print("reference 2505 rpm, all terms    :", np.round(ref["ps2505_all_hz"][:12], 2).tolist())


if __name__ == "__main__":
    main()
