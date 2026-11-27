"""Independent test of the blade motion the fluid actually feels, from an exported field (read only).

No options = F2 at 9 revolutions. Another run: --field F.csv --walls W.csv --mesh M.msh --ecc 0.014
The export must be after a whole number of quarter turns: the four identical blades then fill the initial poses.

Why: Fluent prints "Mesh Motion model does not support superposition of translational and rotational motion ...
This will result in the wrong mesh motion!" for the blade zones. pitch_check only tests node POSITIONS of blade 1.
Here, for all four blades at the exported instant:
 1. positions: wall faces against the exact rigid four-bar position
 2. velocity:  no-slip means the first cell's normal velocity equals the wall's. Fit (Vx, Vy, omega) to those normal
               velocities and compare with the exact rigid-body motion and with wrong-motion alternatives
 3. mass:      net flow through closed circles must be zero (a bad grid flux would act as a mass source)
"""
import argparse
import math
import os
from pathlib import Path

import numpy as np

FL = Path(__file__).resolve().parents[1]
os.environ["MPLCONFIGDIR"] = str(FL.parent / "tools" / "mplconfig")
import matplotlib.tri as mtri

ap = argparse.ArgumentParser()
ap.add_argument("--field", type=Path, default=FL / "case_post" / "F2_field.csv")
ap.add_argument("--walls", type=Path, default=FL / "case_post" / "F2_walls.csv")
ap.add_argument("--mesh", type=Path, default=FL / "mesh" / "cyclo2d_coarse.msh")
ap.add_argument("--ecc", type=float, default=0.014)
args = ap.parse_args()
R, CR, ROD, E = 0.110, 0.025, 0.11508, args.ecc
OM = 2480 * 2 * math.pi / 60


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def alpha(az):
    wx, wy = R * math.cos(az) - E, R * math.sin(az)
    wl = math.hypot(wx, wy)
    r = (ROD ** 2 - CR ** 2 - wl ** 2) / (2 * CR * wl)
    b, d = math.atan2(wy, wx), math.acos(r)
    return min((b - d, b + d), key=lambda a: abs(wrap(a - (az - math.pi / 2))))


def load(p):
    with open(p) as fh:
        names = [x.strip() for x in fh.readline().split(",")]
        a = np.loadtxt(fh, delimiter=",")
    return {n: a[:, i] for i, n in enumerate(names)}


def mesh_wall_centres():
    """face centres of blade walls in the initial mesh (same pose as after whole revolutions)"""
    nodes, walls, mode = [], {}, None
    with open(args.mesh) as fh:
        for line in fh:
            if line.startswith("(10 (1 "):
                mode = "n"
            elif line.startswith("(13 (") and not line.startswith("(13 (0"):
                z = int(line[5:].split()[0], 16)
                mode = z if 26 <= z <= 29 else None
            elif line.startswith("))"):
                mode = None
            elif mode == "n":
                nodes.append(tuple(map(float, line.split())))
            elif mode is not None and not line.startswith("("):
                n0, n1 = (int(v, 16) for v in line.split()[:2])
                walls.setdefault(mode, []).append((n0, n1))
    n = np.array(nodes)
    out = []
    for z in sorted(walls):
        a, b = np.array(walls[z]).T - 1
        t = n[b] - n[a]
        out.append(((n[a] + n[b]) / 2, np.c_[-t[:, 1], t[:, 0]] / np.hypot(*t.T)[:, None]))
    return out


F = load(args.field)
W = load(args.walls)
XY, U = np.c_[F["x-coordinate"], F["y-coordinate"]], np.c_[F["x-velocity"], F["y-velocity"]]
WXY = np.c_[W["x-coordinate"], W["y-coordinate"]]

print("blade | position err max um | fitted Vx Vy omega | exact Vx Vy omega | rms normal-velocity error m/s by hypothesis")
for j, (fc, nrm) in enumerate(mesh_wall_centres()):
    az = 2 * math.pi * j / 4
    p = np.array([R * math.cos(az), R * math.sin(az)])
    poserr = max(np.hypot(*(WXY - c).T).min() for c in fc)
    h = 1e-5
    w_abs = -OM * (wrap(alpha(az + h) - alpha(az - h))) / (2 * h)
    Vp = OM * np.array([p[1], -p[0]])
    near = np.hypot(*(XY - p).T) < 0.06
    xy, u = XY[near], U[near]
    first = np.array([np.argmin(((xy - c) ** 2).sum(1)) for c in fc])
    te = fc[np.argmax(np.hypot(*(fc - p).T))]
    keep = np.hypot(*(fc - te).T) > 0.002          # leave out the blunt trailing edge
    x, n, v = fc[keep] - p, nrm[keep], (u[first[keep]] * nrm[keep]).sum(1)
    A = np.c_[n[:, 0], n[:, 1], x[:, 0] * n[:, 1] - x[:, 1] * n[:, 0]]
    fit = np.linalg.lstsq(A, v, rcond=None)[0]
    hyp = dict(exact=(*Vp, w_abs), no_orbit=(0, 0, w_abs), no_pitch=(*Vp, -OM), only_pitch=(*Vp, w_abs + OM),
               double_orbit=(*(2 * Vp), w_abs))
    err = {k: float(np.sqrt(np.mean((A @ np.array(h_) - v) ** 2))) for k, h_ in hyp.items()}
    # sharper: extrapolate the whole velocity vector linearly from the first two cells to the wall
    sgn = np.sign(((xy[first] - fc) * nrm).sum(1))[:, None] * nrm          # normal pointing into the air
    def pick(c, m, dn):
        q = xy - c          # stretched cells (0.7 mm x 0.02 mm): weight the normal distance far above the tangential one
        return np.argmin(((q @ m - dn) * 100) ** 2 + (q[:, 0] * m[1] - q[:, 1] * m[0]) ** 2)
    first = np.array([pick(c, m, 1.0e-5) for c, m in zip(fc, sgn)])
    second = np.array([pick(c, m, 3.14e-5) for c, m in zip(fc, sgn)])
    d1, d2 = [((xy[i] - fc) * sgn).sum(1) for i in (first, second)]
    ok = keep & (d2 > 2 * d1)
    uw = u[first[ok]] - (u[second[ok]] - u[first[ok]]) * (d1[ok] / (d2[ok] - d1[ok]))[:, None]
    rel = fc[ok] - p
    exact = Vp + w_abs * np.c_[-rel[:, 1], rel[:, 0]]
    miss = np.hypot(*(uw - exact).T)
    speed = np.hypot(*exact.T)
    print("  wall velocity extrapolated: median miss %.3f m/s (%.2f %% of wall speed), 95th pct %.3f, %d faces"
          % (np.median(miss), 100 * np.median(miss / speed), np.percentile(miss, 95), ok.sum()))
    print(j + 1, "| %.3f |" %(poserr * 1e6), "%.2f %.2f %.1f |" % tuple(fit), "%.2f %.2f %.1f |" % (*Vp, w_abs),
          ", ".join("%s %.3f" % kv for kv in err.items()))

print("net volume flow through closed circles (must be about 0)")
for name, c, r in [("around rotor", (0, 0), 0.25), ("wake", (0, 0), 0.5), ("far", (0, 0), 1.0)] + [
        ("disc %d" % (j + 1), (R * math.cos(j * math.pi / 2), R * math.sin(j * math.pi / 2)), 0.058) for j in range(4)]:
    d = np.hypot(XY[:, 0] - c[0], XY[:, 1] - c[1])
    band = abs(d - r) < (0.004 if r < 0.1 else 0.15 * r)
    tri = mtri.Triangulation(*XY[band].T)
    a = np.linspace(0, 2 * math.pi, 1440, endpoint=False)
    n = np.c_[np.cos(a), np.sin(a)]
    ux, uy = [np.ma.filled(mtri.LinearTriInterpolator(tri, U[band, k])(c[0] + r * n[:, 0], c[1] + r * n[:, 1]), np.nan)
              for k in (0, 1)]
    vn = (ux * n[:, 0] + uy * n[:, 1]) * r * 2 * math.pi / len(a)
    gross = np.nansum(abs(vn)) / 2
    print("  %-13s net %+.5f m2/s = %+.3f %% of through-flow %.3f" % (name, np.nansum(vn), 100 * np.nansum(vn) / gross, gross))
