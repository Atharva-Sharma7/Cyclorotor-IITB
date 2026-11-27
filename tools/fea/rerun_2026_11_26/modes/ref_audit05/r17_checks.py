"""A05 r17: last self-checks, deliberately light.
(i)   linkage_dyn linearisation against the nonlinear four-bar by finite difference (world and rotating axes)
(ii)  Floquet solver without coupling against the eigen-solution
(iii) lumped (Rayleigh) hand model of the lowest whirl, independent of any FE
(iv)  hub joint loads and the centrifugal unbalance in the project's bearing reactions (one static solve each)"""
import json
import math

import numpy as np

import linkage as lk
import linkage_dyn as ld

TAU = 2 * math.pi
out = {}

# (i)
N = 720
Om = 2480 * TAU / 60
ph = np.arange(N) * TAU / N
body, rod = lk.assemble("skin_core")[3]
m, S, I = body
I, Ir = I * 1e3, rod[2] * 1e3
a, L, e = lk.A * 1e3, lk.L * 1e3, 14.0
az0 = -ph
P0 = lk.R * 1e3 * np.array([np.cos(az0), np.sin(az0)])
shape = np.array([np.cos(3 * ph) + 0.3, 0.4 * np.sin(5 * ph) - 0.2 * np.cos(ph)])


def force(x):
    P = P0 + x
    w = P - np.array([[e], [0.0]])
    wl = np.hypot(*w)
    b = np.arctan2(w[1], w[0])
    d = np.arccos((L * L - a * a - wl * wl) / (2 * a * wl))
    tg = az0 - math.pi / 2
    wr = lambda z: (z + math.pi) % TAU - math.pi
    r1, r2 = wr(b - d - tg), wr(b + d - tg)
    th = np.unwrap(np.where(abs(r1) <= abs(r2), r1, r2))
    al = tg + th
    ad, add = lk.ddt(th, Om) - Om, lk.ddt(th, Om, 2)
    c = np.array([np.cos(al), np.sin(al)])
    n = np.array([-c[1], c[0]])
    D = P + a * c - np.array([[e], [0.0]])
    g = -D / (a * (D * n).sum(0))
    aP = lk.ddt(P, Om, 2)
    bp = np.unwrap(np.arctan2(D[1], D[0])) + ph
    bdd = lk.ddt(bp, Om, 2)
    w2 = np.array([-D[1], D[0]]) / L ** 2
    h = w2 + g * a * (n * w2).sum(0)
    return -(g * (I * add + S * (n * aP).sum(0)) + S * (add * n - ad * ad * c) + h * Ir * bdd)


eps = 1e-4
num = -(force(eps * shape) - force(-eps * shape)) / (2 * eps)
M, C, K, F, T = ld.blade_terms(body, rod, 0.0, -Om, N)
ap = lambda A, x: np.einsum("tij,jt->it", A, x)
lin = ap(M, lk.ddt(shape, Om, 2)) + ap(C, lk.ddt(shape, Om)) + ap(K, shape)
err = float(abs(lin - num).max() / abs(num).max())
terms, _, _ = ld.rotor_terms([(body, rod)], [0.0], -Om, N)
ang = -Om * np.arange(N) * T / N
R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
xw = np.einsum("ijt,jt->it", R, shape)
wl_ = ap(M, lk.ddt(xw, Om, 2)) + ap(C, lk.ddt(xw, Om)) + ap(K, xw)
Mr, Cr, Kr = terms[0]
rl = ap(Mr, lk.ddt(shape, Om, 2)) + ap(Cr, lk.ddt(shape, Om)) + ap(Kr, shape)
er2 = float(abs(rl - np.einsum("jit,jt->it", R, wl_)).max() / abs(rl).max())
print("(i) linearisation vs finite difference: rel. error %.2e; rotating-axis transform %.2e" % (err, er2))
out["linearisation"] = [err, er2]

# (ii)
w2 = (TAU * np.array([60.0, 63.0, 126.0, 178.0, 250.0])) ** 2
G = np.zeros((5, 5))
G[0, 1], G[2, 3] = 1.6 * Om, 0.7 * Om
G = G - G.T
from ccx_replica import qep  # noqa: E402

f = qep(w2, G)
mu, Q, t = ld.floquet(w2, G, [np.zeros((2, 5))], [(np.zeros((600, 2, 2)),) * 3], -Om, 300)
fo = TAU / TAU * Om / TAU
want = np.array([min(x % fo, fo - x % fo) for x in f])
got = np.unique(np.round(np.array([min(x % fo, fo - x % fo) for x in abs(mu.imag) / TAU]), 3))
err = max(abs(got - x).min() for x in want)
print("(ii) Floquet without coupling: max frequency error %.4f Hz, max growth %.2e 1/s" % (err, float(mu.real.max())))
out["floquet"] = [float(err), float(mu.real.max())]

# (iii) Rayleigh with a linear shape from a node at the upper spider (z 262) to 1 at the rod plane (z -25)
phi = lambda z: (262.0 - z) / 287.0
lumps = [(14.01, -17.25), (11.3, -30.0), (4.86, -17.25), (3.74, -3.5), (9.53 + 4.13, -2.0), (2.43, 14.0)]
m_t = sum(g * phi(z) ** 2 for g, z in lumps)
zz = np.linspace(-17.25, 268, 200)
m_t += 90.3 * float(np.mean(phi(zz) ** 2)) + 41.5 * float(np.mean(phi(np.linspace(0, 357, 200)) ** 2))
rim = 14.01 + 11.3 + 4.86 + 3.74 + 2.43 + 90.3 + 13.3
m_t += rim * (110.0 ** 2 / 2) / 287.0 ** 2
EI = 110000.0 * math.pi / 4 * (10.0 ** 4 - 8.75 ** 4)
a_ = 270.5 + 25.0
c_sh = a_ ** 3 / (3 * EI) + a_ * a_ * 70.0 / (3 * EI) - 0.0065  # cage frame action (FE: 0.0287 in place of the bare shaft 0.0347)
res = {}
for name, cs in (("springs 7.5", 47.2 / 7500.0), ("springs 15", 47.2 / 15000.0), ("frame seats", 0.0086)):
    f0 = math.sqrt(1.0 / ((c_sh + cs) * 1e-3 * m_t * 1e-3)) / TAU
    split = 1.66e-3 / (m_t * 1e-3 * 0.287 ** 2) * 2480 / 60
    res[name] = dict(f0=f0, B=f0 - split / 2, F=f0 + split / 2)
    print("(iii) lumped model, %-12s m_eff %.1f g f0 %.1f Hz, gyroscopic split %.1f -> B %.1f F %.1f Hz at 2480" % (
        name, m_t, f0, split, f0 - split / 2, f0 + split / 2))
out["lumped"] = res

# (iv)
from a05model import replica  # noqa: E402
from a05common import cage_module  # noqa: E402
from ccx_replica import Replica  # noqa: E402

R, M = replica("fixed", loads=True, rigid=True)
spans = [n for s in M.spars for n in s[1][1:-1]]
R.d.cload = [(s[3], 1, -77.0 / 4) for s in M.spars] + [(n, 1, 14.55 / len(spans)) for n in spans]
R.static(0.0)
joint = {}
for name, hub in (("lower", M.hub_lo), ("upper", M.shaft[[z for z in M.shaft if 255 < z < 266][0]])):
    X0 = R.X[R.o2n[hub]]
    Mh, Fh = np.zeros(3), np.zeros(3)
    for b in R.blocks:
        B = R._B(b["G"])
        fe = np.einsum("epir,epi,ep->er", B, b["sig"], b["dv"], optimize=True)
        for ie, k in enumerate(b["els"]):
            inf = R.info[k]
            if inf["es"] != "EHUB" or inf["nd"][0] != hub:
                continue
            sec = set(inf["sec"][0])
            for a_i, n in enumerate(b["kon"][ie]):
                if n in sec:
                    ff = fe[ie, 3 * a_i:3 * a_i + 3]
                    Fh += ff
                    Mh += np.cross(R.X[n] - X0, ff)
    Mb = float(np.hypot(Mh[0], Mh[1]))
    Z_ann = math.pi / 4 * (13.5 ** 4 - 10.05 ** 4) / 13.5
    d = dict(M_tilt=Mb, V=float(np.hypot(*Fh[:2])), cyl_shear=Mb / (math.pi * 10 ** 2 * 6.0) + 1640 / (2 * math.pi * 100 * 6),
             face_peel=Mb / Z_ann)
    joint[name] = d
    print("(iv) %s hub at 77 N: %s" % (name, {k: round(v, 2) for k, v in d.items()}))
out["hub"] = joint
del R
cn = cage_module(14.5)
cn.M_PULLEY = 8.3e-6
mm = cn.Model(70.0, 15000.0)
R = Replica(mm.deck(mm.static_steps(2400.0, 35, 100.0), "st"))
R.static(0.0)
Rb = [float(np.hypot(*R.centre(mm.shaft[z])[:2]) * 15000) for z in mm.z_brg]
print("(iv) project 35 N case without centrifugal load: spring reactions %s N (equilibrium 261.7, with spin 274.1)" % np.round(Rb, 1))
out["Rb_no_spin"] = Rb
open("r17_checks.json", "w").write(json.dumps(out, indent=1))
