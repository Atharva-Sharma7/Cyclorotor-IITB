"""Fatigue of the key mode at the cross-pin hole in the 7075 crank wall (CAD v21.3 item 17), from model keyc.

  python3 xpin_fatigue.py crank_v213x_keyc_L1 <path to crank_v213x_keyc_L1.frd>

Model keyc (build_crank_xpin.py): the crank-spar bond is not credited and the cross-pin sits in its holes in
frictionless contact, so it bears on one side of each hole as a real pin does. Each case (design, bound) is swept over
the revolution, one load step per instant (every 30 deg plus its largest and smallest pin load).

Read-only post-processing of a finished run (the .frd stays outside git):
  - the last increment of every step is read from the .frd (displacements; every increment is written);
  - 7075 crank stresses are recovered at the Gauss points from U (post_ccx.recover, linear elastic) and averaged to
    the corner nodes (post_ccx.corner_average), as for the crank in post_ccx.post_crank;
  - per case, the critical-plane Goodman factor over the swept instants (post_ccx.critical_plane, Se and Su of
    hand_checks.SE["AL7075_bending"], as in section 3 of RESULTS_v21_3.md), at the crank nodes 0.25 / 0.5 mm or more
    from the hole surface and within 2.0 mm of the pin axis (so at least 0.25 mm from the crank's top and bottom faces);
  - the net-section force across the ligaments beside the hole (|x| < 0.25 mm) in each wall, as xpin_netsection.py.
Writes post_xpin_fatigue_<job>.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import hand_checks as H  # noqa: E402
import post_ccx as P  # noqa: E402

job, frd = sys.argv[1], sys.argv[2]
mesh = job[:-3] if job.endswith("_it") else job
m = np.load(HERE / "meshes" / (mesh + ".npz"))
meta = json.loads((C.DECKS / (mesh + ".json")).read_text())
X, nid = m["X"], m["nid"]
pos = np.full(int(nid.max()) + 1, -1, dtype=np.int64)
pos[nid] = np.arange(len(nid))
conn = pos[m["c_ECRANK"]]
steps = meta["steps"]

blocks, cur, step, inc = {}, None, None, None
with open(frd, "r", errors="replace") as fh:
    for line in fh:
        if line.startswith("    1PSTEP"):
            t = line.split()
            inc, step = int(t[2]), int(t[3])
            continue
        if line.startswith(" -4  DISP"):
            cur = np.zeros((len(X), 3)); blocks[(step, inc)] = cur; continue
        if cur is not None:
            if line.startswith(" -1"):
                cur[pos[int(line[3:13])]] = (float(line[13:25]), float(line[25:37]), float(line[37:49]))
            elif line.startswith(" -3"):
                cur = None
last = {}
for (s, i) in blocks:
    last[s] = max(last.get(s, 0), i)
assert sorted(last) == list(range(1, len(steps) + 1)), ("steps in the .frd", sorted(last), "deck", len(steps))
print("%s: %d steps, increments per step %s" % (job, len(last), [last[s] for s in sorted(last)]))

A7 = C.MAT["AL7075"]
SE = H.SE["AL7075_bending"]
Z0 = 0.5 * (C.Z_CRANK_BOT + C.Z_CRANK_TOP)
R_PIN = 0.75
nn = len(X)
Sn = np.zeros((len(steps), nn, 6))
S_gp_all = []
ok = None
for k in range(len(steps)):
    U = blocks[(k + 1, last[k + 1])]
    S_gp = P.stress_from_eps(P.recover(X, conn, U, A7["E"], A7["nu"]), A7["E"], A7["nu"])
    Sn[k], ok = P.corner_average(conn, S_gp, nn)
    S_gp_all.append(S_gp)

# Gauss-point geometry for the net-section integral
xe = X[conn]
N_GP = np.array([C.tet10_N(*p) for p in C.GP4])
xg = np.einsum("gn,enk->egk", N_GP, xe)
detJ = np.linalg.det(np.einsum("enk,gnj->egkj", xe, C.DN_GP4))
w = 1.0 / 24.0
slab = np.abs(xg[..., 0]) < 0.25

rh = np.hypot(X[:, 0], X[:, 2] - Z0)
dist = rh - R_PIN
res = dict(job=job, frd=str(frd), Se=SE["Se"], Su=SE["Su"], material="AL7075 (hand_checks.SE['AL7075_bending'])",
           region="crank corner nodes within 2.0 mm of the pin axis, |y| > 3.95", cases={})
cases = []
for s in steps:
    if s["case"] not in cases:
        cases.append(s["case"])
for case in cases:
    idx = [k for k, s in enumerate(steps) if s["case"] == case]
    rc = res["cases"][case] = dict(instants=[dict(tag=steps[k]["tag"], az=steps[k]["az"], VA=steps[k]["VA"]) for k in idx],
                                   walls={})
    for wall, side in (("M", X[:, 1] < -3.95), ("P", X[:, 1] > 3.95)):
        rw = rc["walls"][wall] = {}
        # net-section force across the ligaments, per instant
        sideg = (xg[..., 1] < 0) if wall == "M" else (xg[..., 1] > 0)
        sel = slab & sideg
        A = (w * detJ[sel]).sum() / 0.5
        Fx = [float((S_gp_all[k][..., 0][sel] * w * detJ[sel]).sum() / 0.5) for k in idx]
        rw["net_section"] = dict(A_mm2=float(A), Fx_N=Fx, mean_sxx_MPa=[f / A for f in Fx])
        for d in (0.25, 0.5):
            selp = np.nonzero(ok & side & (dist >= d) & (rh <= 2.0))[0]
            St = Sn[idx][:, selp]
            n, sa, sm = P.critical_plane(St, SE["Se"], SE["Su"])
            j = int(n.argmin())
            s1 = np.array([np.linalg.eigvalsh(np.array([[a[0], a[3], a[4]], [a[3], a[1], a[5]], [a[4], a[5], a[2]]]))[-1]
                           for a in St[:, j]])
            rw["d%.2f" % d] = dict(n_min=float(n[j]), sa=float(sa[j]), sm=float(sm[j]), at=X[selp[j]].tolist(),
                                   dist_from_hole=float(dist[selp[j]]), s1_over_instants=s1.tolist(), n_points=int(len(selp)))
        print("%-30s wall %s: net section Fx %6.1f..%6.1f N (mean sxx up to %5.1f MPa) | d>=0.25: n %.2f (sa %.1f, sm %.1f) "
              "at (%.2f, %.2f, %.2f) | d>=0.50: n %.2f (sa %.1f, sm %.1f) at (%.2f, %.2f, %.2f)" % (
                  case, wall, min(Fx), max(Fx), max(Fx) / A,
                  rw["d0.25"]["n_min"], rw["d0.25"]["sa"], rw["d0.25"]["sm"], *rw["d0.25"]["at"],
                  rw["d0.50"]["n_min"], rw["d0.50"]["sa"], rw["d0.50"]["sm"], *rw["d0.50"]["at"]))
out = HERE / ("post_xpin_fatigue_%s.json" % job)
out.write_text(json.dumps(res, indent=1))
print("wrote", out.name)
