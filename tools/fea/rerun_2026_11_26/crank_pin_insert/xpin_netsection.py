"""Net-section force and stress in the two crank walls at the cross-pin, key model (CAD v21.3 item 17).

  python3 xpin_netsection.py crank_v213x_key_L1 <path to crank_v213x_key_L1.frd>
  python3 xpin_netsection.py crank_v213x_key_L2_it <path to crank_v213x_key_L2_it.frd>   (mesh: meshes/crank_v213x_key_L2.npz)

Read-only post-processing of a finished run (the .frd stays outside git). For the fatigue question of the key mode:
the Tz couple pulls one wall (y < 0, "M") in -x, so the two ligaments beside its hole carry tension.
Takes the last increment of every step from the .frd (every increment is written), recovers the 7075 crank stresses
at the Gauss points (same tet10 scheme as post_ccx.recover) and integrates sigma_xx over the slab |x| < h around the
pin's plane x = 0, separately for the wall at y < 0 (M) and y > 0 (P):  F_x = (1 / 2h) * sum(sigma_xx * w * detJ).
"""
import sys

import numpy as np

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

job, frd = sys.argv[1], sys.argv[2]
mesh = job[:-3] if job.endswith("_it") else job
m = np.load(HERE / "meshes" / (mesh + ".npz"))
X, nid, conn = m["X"], m["nid"], m["c_ECRANK"]
print("nodes %d, nid %d..%d, crank conn %d..%d, crank elements %d" % (len(X), nid.min(), nid.max(), conn.min(), conn.max(), len(conn)))
pos = np.full(int(nid.max()) + 1, -1, dtype=np.int64)
pos[nid] = np.arange(len(nid))
conn = pos[conn]                                                # node ids -> positions

# --- all DISP blocks with (step, increment)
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
print("DISP blocks:", len(blocks), " last increment per step:", dict(sorted(last.items())))

# --- geometry at the Gauss points (crank only)
xe = X[conn]                                                    # (nel, 10, 3)
N_GP = np.array([C.tet10_N(*p) for p in C.GP4])                 # (4, 10)
xg = np.einsum("gn,enk->egk", N_GP, xe)                         # (nel, 4, 3)
J = np.einsum("enk,gnj->egkj", xe, C.DN_GP4)
detJ = np.linalg.det(J)                                         # (nel, 4)
Ji = np.linalg.inv(J)
dNdx = np.einsum("gnj,egjk->egnk", C.DN_GP4, Ji)
w = 1.0 / 24.0
E, nu = 71700.0, 0.33                                           # AL7075, *ELASTIC in the deck
lam, G = E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))
Z0 = 0.5 * (C.Z_CRANK_BOT + C.Z_CRANK_TOP)
print("crank volume %.2f mm3" % (detJ.sum() * w))

labels = {1: "design az 135", 2: "bound az 170", 3: "bound az 174", 4: "bound az 180", 5: "bound az 154"}
h = 0.25
sl = np.abs(xg[..., 0]) < h
rh = np.hypot(xg[..., 0], xg[..., 2] - Z0)                      # distance from the cross-pin axis (along y)
res = dict(job=job, frd=str(frd), slab_half_width_mm=h, note="sxx and s1 maxima within 2.5 mm of the pin axis at the given "
           "distance d from the hole surface; the pin is bonded in its holes in this model", steps={})
for s in sorted(last):
    u = blocks[(s, last[s])][conn]
    Gd = np.einsum("egnk,enl->egkl", dNdx, u)                  # du_l/dx_k
    eps = 0.5 * (Gd + np.swapaxes(Gd, -1, -2))
    tr = np.trace(eps, axis1=-2, axis2=-1)
    S = 2 * G * eps + lam * tr[..., None, None] * np.eye(3)     # (nel, 4, 3, 3)
    sxx = S[..., 0, 0]
    print("\nstep %d (%s)" % (s, labels.get(s, "?")))
    rs = res["steps"][labels.get(s, str(s))] = {}
    for name, side in (("M (y<0)", xg[..., 1] < 0), ("P (y>0)", xg[..., 1] > 0)):
        sel = sl & side
        A = (w * detJ[sel]).sum() / (2 * h)
        Fx = (sxx[sel] * w * detJ[sel]).sum() / (2 * h)
        line = "  %s: net section |x|<%.2f: A %.2f mm2, Fx %+7.1f N, mean sxx %+6.1f MPa" % (name, h, A, Fx, Fx / A)
        rw = rs[name.split()[0]] = dict(A_mm2=float(A), Fx_N=float(Fx), mean_sxx_MPa=float(Fx / A))
        for d in (0.25, 0.5):
            reg = side & (rh >= 0.75 + d) & (rh <= 2.5)
            s1 = np.linalg.eigvalsh(S[reg])[:, -1]
            i, j = sxx[reg].argmax(), s1.argmax()
            p, q = xg[reg][i], xg[reg][j]
            rw["d%.2f" % d] = dict(max_sxx_MPa=float(sxx[reg][i]), at_sxx=[float(v) for v in p],
                                   max_s1_MPa=float(s1[j]), at_s1=[float(v) for v in q])
            line += " | d>=%.2f: max sxx %6.1f at (%.2f, %.2f, %.2f), max s1 %6.1f at (%.2f, %.2f, %.2f)" % (
                d, sxx[reg][i], p[0], p[1], p[2], s1[j], q[0], q[1], q[2])
        print(line)
out = HERE / ("post_xpin_netsection_%s.json" % job)
out.write_text(json.dumps(res, indent=1))
print("wrote", out.name)
