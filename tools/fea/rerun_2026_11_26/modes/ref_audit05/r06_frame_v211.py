"""A05 r06: independent frame model of CAD v21.1 (cyclorotor_v21_1.lsp z-stack), both plates bolted at all six points.

Calibration: plate tilt stiffness against the project's layered-solid plate runs (runs/plates/plates.json).
Check: in-plane plate stiffness by a plane-stress FE of the real plate outline (below).
"""
import json
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from frame3d import Frame, sandwich, solid_rect, tube

ANG = [math.radians(a) for a in (90, 210, 330)]
MA = math.radians(30)
EZ = (0, 0, 1)


def er(a):
    return np.array([math.cos(a), math.sin(a), 0.0])


# ------------------------------------------------------------------ calibration on the project's layered-solid plates
def plate_tilt(tf, tc, r0=23.0, r1=176.0):
    f = Frame()
    c = f.node(0, 0, 0)
    for a in ANG:
        p, q = f.node(*(r0 * er(a))), f.node(*(r1 * er(a)))
        f.rigid(p, c)
        s = sandwich(20.0, tf, tc)
        f.beam(p, q, EZ, **s, n=6)
        f.clamp(q)
    f.build()
    u = f.solve([(c, 3, 1e4)])
    return 1e4 / u[6 * c + 3] / 1000.0


cal = {}
for (tf, tc, ref) in ((0.5, 5, 196.4), (0.5, 10, 552.0), (0.3, 14, 674.4), (0.5, 8, 394.2), (0.3, 12, 530.7), (0.3, 20, 1180.1)):
    k = plate_tilt(tf, tc)
    cal["%g/%g" % (tf, tc)] = dict(beam=k, layered_project=ref, ratio=k / ref)
    print("tilt %g/%g/%g: beam %.0f vs project layered solid %.0f N m/rad (%.3f)" % (tf, tc, tf, k, ref, k / ref))


# ------------------------------------------------------------------ plane-stress in-plane stiffness of the plate
def plane_stiffness(tf, E, pad=True, h=1.5, hold=4.0, rc=17.55):
    xs = np.arange(-168, 168 + h, h)
    ys = np.arange(-102, 192 + h, h)
    xc, yc = np.meshgrid(0.5 * (xs[:-1] + xs[1:]), 0.5 * (ys[:-1] + ys[1:]), indexing="ij")
    ins = np.hypot(xc, yc) <= 24.0
    for a in ANG:
        s, n = xc * math.cos(a) + yc * math.sin(a), -xc * math.sin(a) + yc * math.cos(a)
        ins |= ((s >= 0) & (s <= 180) & (abs(n) <= 10)) | (np.hypot(xc - 180 * math.cos(a), yc - 180 * math.sin(a)) <= 7.0)
    if pad:
        s, n = xc * math.cos(MA) + yc * math.sin(MA), -xc * math.sin(MA) + yc * math.cos(MA)
        ins |= ((s >= 0) & (s <= 74.5) & (abs(n) <= 23)) | (np.hypot(s - 74.5, n) <= 23)
    nu = 0.3
    D = E / (1 - nu * nu) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    g = 1 / math.sqrt(3)
    Ke = np.zeros((8, 8))
    for x, y in ((-g, -g), (g, -g), (g, g), (-g, g)):
        dx = np.array([-(1 - y), (1 - y), (1 + y), -(1 + y)]) / (2 * h)
        dy = np.array([-(1 - x), -(1 + x), (1 + x), (1 - x)]) / (2 * h)
        B = np.zeros((3, 8))
        B[0, ::2], B[1, 1::2], B[2, ::2], B[2, 1::2] = dx, dy, dy, dx
        Ke += B.T @ D @ B * h * h / 4 * 2 * tf
    i, j = np.nonzero(ins)
    ny = len(ys)
    en = np.c_[i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1]
    used, inv = np.unique(en, return_inverse=True)
    inv = inv.reshape(en.shape)
    nx, nyy = xs[used // ny], ys[used % ny]
    held = np.zeros(len(used), bool)
    for a in ANG:
        held |= np.hypot(nx - 180 * math.cos(a), nyy - 180 * math.sin(a)) <= hold
    core = np.hypot(nx, nyy) <= rc
    fr = ~held & ~core
    ix = np.full(len(used), -1)
    ix[fr] = np.arange(fr.sum())
    nq = 2 * fr.sum() + 3
    I, J, V = [], [], []
    for k, n in enumerate(np.arange(len(used))):
        if fr[k]:
            I += [2 * k, 2 * k + 1]
            J += [2 * ix[k], 2 * ix[k] + 1]
            V += [1.0, 1.0]
        elif core[k]:
            I += [2 * k, 2 * k, 2 * k + 1, 2 * k + 1]
            J += [nq - 3, nq - 1, nq - 2, nq - 1]
            V += [1.0, -nyy[k], 1.0, nx[k]]
    T = sp.csr_matrix((V, (I, J)), shape=(2 * len(used), nq))
    dd = np.stack([2 * inv, 2 * inv + 1], axis=2).reshape(len(en), 8)
    K = sp.csr_matrix((np.tile(Ke.ravel(), len(en)), (np.repeat(dd, 8, 1).ravel(), np.tile(dd, (1, 8)).ravel())),
                      shape=(2 * len(used), 2 * len(used)))
    lu = spla.splu((T.T @ K @ T).tocsc())
    out = []
    for d in (nq - 3, nq - 2):
        f = np.zeros(nq)
        f[d] = 1.0
        out.append(1 / lu.solve(f)[d])
    return out


pl = {}
for E in (50000.0, 60000.0):
    pl["upper M2 E=%g" % E] = plane_stiffness(0.3, E, True)
    pl["lower E=%g" % E] = plane_stiffness(0.3, E, False)
for k, v in pl.items():
    print("plane-stress in-plane stiffness %-20s kx %.2f ky %.2f N/um" % (k, v[0] / 1000, v[1] / 1000))


# ------------------------------------------------------------------ v21.1 frame
def frame(E_skin=50000.0, E_strut=110000.0, r_base=16.0, r_pad=18.0, strut=(2.25, 1.25), solid_equiv=False, rotor_lump=False,
          kmem=1.0, Gc=19.0):
    z = dict(b1=270.5, b2=340.5, col=341.5, pul=354.0, up=275 + 7.3, top=289.6, lo=-55.0 - 6.3, ttz=-50.0)
    f = Frame()
    ax = {k: f.node(0, 0, z[k]) for k in ("b1", "up", "b2", "col")}
    cart = tube(17.2, 16.0, 70000.0)
    mu = 26.59e-6 / 77
    f.beam(ax["b1"], ax["up"], (1, 0, 0), **cart, mu=mu, n=2)
    f.beam(ax["up"], ax["b2"], (1, 0, 0), **cart, mu=mu, n=4)
    f.beam(ax["b2"], ax["col"], (1, 0, 0), **cart, mu=mu)
    if solid_equiv:     # the project's representation: solid t_eq beam with E x kscale
        te = (6 * 0.3 * 14.3 ** 2) ** (1 / 3)
        sU = solid_rect(20.0, te, 50000 * 0.4617457231627918)
    else:
        sU = sandwich(20.0, 0.3, 14.0, E_skin, Gc=Gc)
        sU["EA"] *= kmem
    sL = sandwich(20.0, 0.3, 12.0, E_skin, Gc=Gc)
    st = tube(*strut, E_strut)
    mk = {}
    feet = []
    lo = f.node(0, 0, z["lo"])
    for a in ANG:
        e = er(a)
        p = f.node(*(20.5 * e), z["up"]) if False else f.node(20.5 * e[0], 20.5 * e[1], z["up"])
        f.rigid(p, ax["up"])
        top = f.node(176 * e[0], 176 * e[1], z["up"])
        f.beam(p, top, EZ, **sU, mu=(0.6 * 20 * 1.55e-9 + 14 * 20 * 52e-12), n=8)
        f.clamp(top)
        q = f.node(20.5 * e[0], 20.5 * e[1], z["lo"])
        f.rigid(q, lo)
        bot = f.node(176 * e[0], 176 * e[1], z["lo"])
        f.beam(q, bot, EZ, **sL, mu=(0.6 * 20 * 1.55e-9 + 12 * 20 * 52e-12), n=8)
        f.clamp(bot)
        s0 = f.node(22.5 * e[0], 22.5 * e[1], 341.5)
        f.rigid(s0, ax["col"])
        s1 = f.node(176 * e[0], 176 * e[1], 292.6)
        f.clamp(s1)          # rigid foot (optimistic)
        ids = f.beam(s0, s1, EZ, **st, mu=math.pi * (strut[0] ** 2 - strut[1] ** 2) * 1.55e-9, n=6)
        feet.append((s0, s1, a))
    e = er(MA)
    p0 = f.node(r_pad * e[0], r_pad * e[1], z["up"])
    f.rigid(p0, ax["up"])
    if solid_equiv:
        te = (6 * 0.3 * 14.3 ** 2) ** (1 / 3)
        sp1 = sp2 = solid_rect(46.0, te, 50000 * 0.4617457231627918)
    else:
        sp1 = sandwich(46.0, 0.3, 14.0, E_skin, Gc=150.0, Ec=350.0)
        sp2 = sandwich(46.0, 0.3, 14.0, E_skin, Gc=Gc)
    mp = (0.6 * 46 * 1.55e-9 + 14 * 46 * 52e-12)
    p1 = f.node(42 * e[0], 42 * e[1], z["up"])
    f.beam(p0, p1, EZ, **sp1, mu=mp, n=4)
    p2 = f.node((74.5 - r_base) * e[0], (74.5 - r_base) * e[1], z["up"])
    f.beam(p1, p2, EZ, **sp2, mu=mp, n=4)
    base = f.node(74.5 * e[0], 74.5 * e[1], z["up"])
    f.rigid(base, p2)
    seat = f.node(74.5 * e[0], 74.5 * e[1], z["top"])
    f.rigid(seat, p2)
    mb = f.node(74.5 * e[0], 74.5 * e[1], z["top"] + 32.8)
    f.beam(seat, mb, e, EA=70000 * 4 * 15.715, EIy=70000 * 15.715 * 180.5, EIz=70000 * 15.715 * 180.5,
           GAy=3790 * 32.8, GAz=3790 * 32.8, GJ=1.12e7, mu=5.57e-6 / 32.8, n=2)
    mot = f.node(74.5 * e[0], 74.5 * e[1], 334.7)
    mp_ = f.node(74.5 * e[0], 74.5 * e[1], z["pul"])
    f.rigid(mot, mb)
    f.rigid(mp_, mb)
    f.point(mot, 76e-6, (0.00895, 0.00895, 0.0103))
    f.point(mp_, 2.41e-6 + 2.15e-6)
    f.point(base, (np.pi * 23 ** 2) * (0.6 * 1.55e-9 + 14 * 52e-12) + 2e-6)
    f.point(ax["b1"], 18e-6)
    f.point(ax["b2"], 18e-6)
    f.point(ax["col"], 5.11e-6)
    if rotor_lump:
        f.point(ax["b1"], 216.4e-6)
    else:
        f.point(ax["b1"], (0, 0, 216.4e-6))     # axial only; the lateral rotor dynamics is in the cage model
    tt = f.node(0, 0, -52.5)
    f.rigid(tt, lo)
    f.point(tt, 25.0e-6, (0.006, 0.006, 0.008))
    sv = f.node(33.2, 0, -84.6)
    f.rigid(sv, lo)
    f.point(sv, 14.0e-6)
    f.build()
    return f, dict(ax, lo=lo, mot=mot, mpul=mp_, base=base, feet=feet, z=z)


def seats(f, n):
    keys = ("b1", "b2")
    C = np.zeros((2, 2, 2))                         # [dir, i, j]
    Cl = np.zeros((2, 3))
    for d in range(2):
        for j, kj in enumerate(keys):
            u = f.solve([(n[kj], d, 1.0)])
            for i, ki in enumerate(keys):
                C[d, i, j] = u[6 * n[ki] + d]
    u = f.solve([(n["lo"], 0, 1.0), (n["lo"], 4, -32.75 - n["z"]["lo"])])
    cl = u[6 * n["lo"]] + u[6 * n["lo"] + 4] * (-32.75 - n["z"]["lo"])
    return C, cl


res = dict(calibration=cal, plane_stress=pl, variants={})
var = {"project representation (solid t_eq, v21.1 geometry)": dict(solid_equiv=True, r_base=16.0),
       "real sections, E skin 50": {},
       "real sections, E skin 60": dict(E_skin=60000.0),
       "real sections, struts E 130": dict(E_strut=130000.0),
       "real sections, struts E 80": dict(E_strut=80000.0),
       "real sections, core G -30 %": dict(Gc=13.3),
       "real sections, core G +30 %": dict(Gc=24.7),
       "real sections, motor base r 13": dict(r_base=13.0),
       "real sections, pad root r 26.5": dict(r_pad=26.5),
       "real sections, rotor lumped at lower bearing": dict(rotor_lump=True)}
for name, kw in var.items():
    f, n = frame(**kw)
    C, cl = seats(f, n)
    a = (340.5 + 32.75) / 70.0
    r = np.array([a, 1 - a])
    Cm = C.mean(0)
    c_fr = float(r @ Cm @ r + cl)
    fq, V = f.modes(6)
    who = []
    for k in range(4):
        v = V[:, k]
        pts = {q: np.round(v[6 * n[q]:6 * n[q] + 3] / abs(v.reshape(-1, 6)[:, :3]).max(), 2).tolist() for q in ("mot", "b1", "lo")}
        who.append(max(pts, key=lambda q: np.abs(pts[q]).max()))
    print("%-52s seats lo %.2f up %.2f N/um cross %+.5f mm/kN | c_frame %.5f (pin side %.5f) | modes %s %s" % (
        name, 1e-3 / Cm[0, 0], 1e-3 / Cm[1, 1], Cm[0, 1] * 1000, c_fr, cl, np.round(fq[:5], 1).tolist(), who))
    res["variants"][name] = dict(k_lower=1e-3 / Cm[0, 0], k_upper=1e-3 / Cm[1, 1], flex_mean=Cm.tolist(), flex=C.tolist(),
                                 pin_side=cl, c_frame=c_fr, modes=fq.tolist(), mode_location=who)
open("r06_frame_v211.json", "w").write(json.dumps(res, indent=1))
