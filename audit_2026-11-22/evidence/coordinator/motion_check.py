"""Second, linkage-free route to the CFD input power.

The motion is taken from the dynamicMeshDict tables the solver actually used (not from any four-bar
formula).  For each blade:  P_in = -(F . V_pivot + M_pivot * Omega_blade).
Usage: python -I motion_check.py <repo root>
"""
import sys, re, math
from pathlib import Path
import numpy as np

ROOT = Path(sys.argv[1])
NUMS = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
ROW = re.compile(r"^\s*\(([-+\d.eE]+) \(0 0 ([-+\d.eE]+)\)\)\s*$")


def tables(path):
    out, cur = [], None
    with open(path) as fh:
        for ln in fh:
            m = ROW.match(ln)
            if m:
                if cur is None:
                    cur = []
                cur.append((float(m.group(1)), float(m.group(2))))
            elif cur is not None and ln.strip().startswith(");"):
                out.append(np.array(cur)); cur = None
    return out


def forces(d, name):
    segs = sorted((d / "postProcessing" / name).glob("*/forces.dat"), key=lambda p: float(p.parent.name))
    tot = np.empty((0, 4))
    for f in segs:
        r = []
        with open(f) as fh:
            for ln in fh:
                if ln.startswith("#"):
                    continue
                v = NUMS.findall(ln)
                if len(v) == 13:
                    x = [float(i) for i in v]
                    r.append((x[0], x[1] + x[4], x[2] + x[5], x[9] + x[12]))
        s = np.array(r)
        tot = np.vstack([tot[tot[:, 0] < s[0, 0] - 1e-12], s])
    return tot


for res, cdir, T, n in (("cyclo2d_og_prod", "og_prod", 0.02626970227670753, 12),
                        ("cyclo2d_og_1880", "og_1880", 0.031914893617021274, 8)):
    tb = tables(ROOT / "cfd" / cdir / "constant" / "dynamicMeshDict")
    print("==", res, "tables:", len(tb), "rows:", [len(x) for x in tb][:3])
    spin = tb[0]
    d = ROOT / "cfd" / "results" / res
    ptot = porb = ppit = 0.0
    for j in range(4):
        tp, pv = tb[2 + 2 * j].T
        assert np.allclose(tb[1 + 2 * j], spin)
        b = forces(d, f"forces_blade{j+1}")
        t, Fx, Fy, Mc = b.T
        ts, sv = spin.T
        s = np.radians(np.interp(t, ts, sv))
        p = np.radians(np.interp(t, tp, pv))
        ds = np.interp(t, ts, np.gradient(np.radians(sv), ts))
        dp = np.interp(t, tp, np.gradient(np.radians(pv), tp))
        C0 = 0.110 * np.array([math.cos(j * math.pi / 2), math.sin(j * math.pi / 2)])
        Px = C0[0] * np.cos(s) - C0[1] * np.sin(s)
        Py = C0[0] * np.sin(s) + C0[1] * np.cos(s)
        Mp = Mc + (C0[0] - Px) * Fy - (C0[1] - Py) * Fx
        Vx, Vy = -ds * Py, ds * Px
        pin = -(Fx * Vx + Fy * Vy + Mp * (ds + dp)) * 250
        pp = -(Mp * dp) * 250
        t0, t1 = (n - 2) * T, min(n * T, t[-1])
        q = (t > t0) & (t <= t1)
        wt = np.diff(t, prepend=t[0])[q]
        ptot += float(np.sum(wt * pin[q]) / wt.sum())
        ppit += float(np.sum(wt * pp[q]) / wt.sum())
        if j == 0:
            print("   blade 1: pitch table range %.3f deg peak-to-peak; final spin rate %.4f rad/s" % (
                np.ptp(np.degrees(p[q])), float(np.median(ds[q]))))
    print("   input power %.2f W = orbital %.2f + pitching %.2f" % (ptot, ptot - ppit, ppit))

# closed-form sanity check (thin aerofoil in a curved / pitching stream, moment about c/4)
R, c, S, rho = 0.110, 0.070, 0.070 * 0.25, 1.2
w = 2284 * math.pi / 30
U = w * R
q = 0.5 * rho * U * U
Cm = -math.pi / 8 * (w * c / U)
print("thin-aerofoil flow-curvature moment about c/4: Cm %.3f -> M %.4f N m per blade (CFD mean 0.1277)" % (
    Cm, abs(Cm) * q * S * c))
a1, a2 = math.radians(35.527), math.radians(3.029)
td2 = w * w * 0.5 * (a1 * a1 + 4 * a2 * a2)
print("thin-aerofoil pitch damping power, 4 blades: %.1f W (CFD 31.2 W)" % (4 * math.pi / 8 * (c / U) * q * S * c * td2))
