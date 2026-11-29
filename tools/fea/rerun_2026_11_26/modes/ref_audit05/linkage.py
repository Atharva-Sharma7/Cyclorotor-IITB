"""A05: exact planar rigid-body loads of one four-bar blade linkage of CAD v21.1 and of the project's LOAD-1 idealisation.
Own implementation (geometry from cyclorotor_v21_1.lsp); nothing is imported from the project."""
import math
from functools import lru_cache

import numpy as np

R, A, L = 0.110, 0.025, 0.11508
TAU = 2 * math.pi


def naca(n=3000, te=0.1036):
    x = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n)))
    y = 5 * 0.15 * (0.2969 * np.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - te * x ** 4)
    return 0.070 * x, 0.070 * y


def blade_body(model="skin_core", m=0.0145, span=0.250, t=0.19e-3, rho_core=32.0, te=0.1015):
    """(mass, first moment along +crank direction, polar moment about the pivot) of the blade shell."""
    if model == "uniform":                       # LOAD-1 / CAD effective-density idealisation
        x, y = naca(4000, te)
        u = 0.0175 - x
        Ar = np.trapezoid(2 * y, x)
        S = np.trapezoid(2 * y * u, x)
        J = np.trapezoid(2 * y * u * u + 2 * y ** 3 / 3, x)
        r = 0.004
        Ar -= math.pi * r * r
        J -= math.pi * r ** 4 / 2
        return m, m * S / Ar, m * J / Ar
    x, y = naca(3000, 0.1036)
    nx, ny = -np.gradient(y), np.gradient(x)
    nn = np.hypot(nx, ny)
    nx, ny = nx / nn, ny / nn
    xm, ym = x - 0.5 * t * nx, np.maximum(y - 0.5 * t * ny, 0)
    ds = np.hypot(np.diff(x), np.diff(y))
    um, vm = 0.0175 - 0.5 * (xm[1:] + xm[:-1]), 0.5 * (ym[1:] + ym[:-1])
    As, Ss, Js = 2 * t * ds.sum(), 2 * t * (ds * um).sum(), 2 * t * (ds * (um * um + vm * vm)).sum()
    u = 0.0175 - x
    Ao, So, Jo = np.trapezoid(2 * y, x), np.trapezoid(2 * y * u, x), np.trapezoid(2 * y * u * u + 2 * y ** 3 / 3, x)
    r = 0.004
    Af, Sf, Jf = Ao - As - math.pi * r * r, So - Ss, Jo - Js - math.pi * r ** 4 / 2
    mf = rho_core * Af * span
    ms = m - mf
    return m, mf * Sf / Af + ms * Ss / As, mf * Jf / Af + ms * Js / As


def stadium(a, w, hole):
    """area, first moment, polar moment about x = 0 of a w-wide slot outline 0..a with end radii w/2 minus a hole at 0."""
    r = w / 2
    Ar, S, J = a * w, a * a * w / 2, a ** 3 * w / 3 + a * w ** 3 / 12
    ah = math.pi * r * r / 2
    xc = 4 * r / (3 * math.pi)
    Jh = math.pi * r ** 4 / 4                    # half disc about its centre
    for cx, s in ((0.0, -1), (a, 1)):
        Ar += ah
        S += ah * (cx + s * xc)
        J += Jh + ah * (cx * cx + 2 * cx * s * xc)
    Ar -= math.pi * hole * hole
    J -= math.pi * hole ** 4 / 2
    return Ar, S, J


def crank_body():
    Ar, S, J = stadium(A, 0.010, 0.00405)
    k = 2810 * 0.0045
    return k * Ar, k * S, k * J


def pin_lengths():
    return np.array([11.0, 16.0, 21.0, 26.0]) * 1e-3


def rod_body():
    """rod about the eccentric pin: (mass, first moment towards the crank pin, moment of inertia)."""
    rh = 1550.0
    r = 0.003
    out = np.zeros(3)

    def add(m, x, jc=0.0):
        out[:] += (m, m * x, m * x * x + jc)
    m = rh * L * 0.006 * 0.0015
    add(m, L / 2, m * (L * L + 0.006 ** 2) / 12)
    for x, ro, h, ri in ((0.0, 0.006, 0.003, 0.004), (L, 0.0065, 0.004, 0.0045)):
        mo = rh * math.pi * ro * ro * h
        mi = rh * math.pi * ri * ri * h
        add(mo - mi, x, (mo * ro * ro - mi * ri * ri) / 2)
        # strip material already inside the boss
        a = (ro * 0.006) * 1.0
        add(-rh * a * 0.0015, x + (ro / 2 if x == 0 else -ro / 2), 0.0)
    return tuple(out)


SPAR_M, PLUG_M = 0.03226 / 4, 0.00243 / 4
SPAR_J = SPAR_M * (0.004 ** 2 + 0.0032 ** 2) / 2
PLUG_J = PLUG_M * (0.0032 ** 2 + 0.002 ** 2) / 2


def assemble(blade="skin_core", crank="cad", pins="cad", b684=True, rods=True, balance=False, blade_kw=None, scale=1.0):
    """List of four (body, rod) tuples, body = (m, S, Ip)."""
    b = np.array(blade_body(blade, **(blade_kw or {})))
    cr = np.array(crank_body())
    rd = rod_body() if rods else (0.0, 0.0, 0.0)
    out = []
    for lp in pin_lengths():
        mp = 7850 * math.pi * 0.002 ** 2 * lp if pins == "cad" else pins
        body = b + cr + np.array([SPAR_M + PLUG_M, 0, SPAR_J + PLUG_J]) + mp * np.array([1, A, A * A + 2e-6])
        if b684:
            body += 0.001 * np.array([1, A, A * A])
        if balance:
            body = body.copy()
            body[1] = 0.0
        body = body * np.array([1, 1, scale])
        out.append((tuple(body), rd))
    return out


def load1(m_blade=0.0145, m_spar=0.03913 / 4, m_crank=0.01245 / 4, m_pin=0.00433 / 4, ri=0.003, balance=False):
    """The project's LOAD-1 mass model (vectoring.pitching_assembly)."""
    m, S, J = blade_body("uniform", m=m_blade)
    body = (m + m_spar + m_crank + m_pin, 0.0 if balance else S + m_crank * A / 2 + m_pin * A,
            J + 0.5 * m_spar * (0.004 ** 2 + ri ** 2) + m_crank * A * A / 3 + m_pin * A * A)
    return [(body, (0.0, 0.0, 0.0))] * 4


def ddt(x, w, o=1):
    n = x.shape[-1]
    k = np.fft.rfftfreq(n, 1.0 / n)
    return np.fft.irfft((1j * k * w) ** o * np.fft.rfft(x), n)


@lru_cache(maxsize=4096)
def kin(e, n=720):
    """Positions vs phase phi = Omega t; the blade azimuth decreases (clockwise rotor, as CAD / CFD / LOAD-1)."""
    ph = np.arange(n) * TAU / n
    az = -ph
    P = R * np.array([np.cos(az), np.sin(az)])
    w = P - np.array([[e], [0.0]])
    wl = np.hypot(*w)
    r = (L * L - A * A - wl * wl) / (2 * A * wl)
    if np.abs(r).max() >= 1:
        return None
    b = np.arctan2(w[1], w[0])
    d = np.arccos(r)
    tg = az - math.pi / 2
    a1, a2 = b - d, b + d
    wr = lambda z: (z + math.pi) % TAU - math.pi
    al = np.where(abs(wr(a1 - tg)) <= abs(wr(a2 - tg)), a1, a2)
    th = np.unwrap(wr(al - tg))
    al = tg + th
    c = np.array([np.cos(al), np.sin(al)])
    C = P + A * c
    D = C - np.array([[e], [0.0]])
    beta = np.arctan2(D[1], D[0])
    bp = np.unwrap(beta) + ph                    # periodic part
    return dict(ph=ph, az=az, P=P, c=c, C=C, D=D, al=al, th=th, dth=ddt(th, 1.0), d2th=ddt(th, 1.0, 2),
                dbp=ddt(bp, 1.0), d2bp=ddt(bp, 1.0, 2))


def blade_loads(e, rpm, body, rod, M_aero=None, n=720):
    k = kin(e, n)
    if k is None:
        return None
    om = rpm * TAU / 60
    m, S, I = body
    mr, Sr, Ir = rod
    ald, aldd = om * (k["dth"] - 1), om * om * k["d2th"]
    bd, bdd = om * (k["dbp"] - 1), om * om * k["d2bp"]
    c, D, P = k["c"], k["D"], k["P"]
    aP = -om * om * P
    rhs1 = I * aldd + S * (c[0] * aP[1] - c[1] * aP[0])
    if M_aero is not None:
        rhs1 = rhs1 - M_aero
    rhs2 = -Ir * bdd
    r1 = A * c
    # r1 x Fc = rhs1,  D x Fc = rhs2
    det = -r1[1] * D[0] + r1[0] * D[1]
    Fx = (rhs1 * D[0] - r1[0] * rhs2) / det
    Fy = (rhs1 * D[1] - r1[1] * rhs2) / det
    Fc = np.array([Fx, Fy])
    u = D / L
    sdd = Sr * (bdd * np.array([-u[1], u[0]]) - bd * bd * u)
    onpin = -(sdd + Fc)
    T = 0.5 * I * ald ** 2 + S * ald * (ddt(P, om) * np.array([-c[1], c[0]])).sum(0) + 0.5 * Ir * bd ** 2
    return dict(Fc=Fc, onpin=onpin, T=float(T.mean()), Trod=-(Fc * u).sum(0), k=k)


def rotor_loads(e, rpm, bodies, M_aero=None, n=720):
    tot, T, per = np.zeros((2, n)), 0.0, []
    for j, (body, rod) in enumerate(bodies):
        o = blade_loads(e, rpm, body, rod, M_aero, n)
        if o is None:
            return None
        sh = j * n // 4
        tot += np.roll(o["onpin"], sh, axis=1)
        T += o["T"]
        per.append(o)
    E = np.array([e, 0.0])
    tau = E[0] * tot[1]
    return dict(F=tot, mean=tot.mean(1), peak=float(np.hypot(*tot).max()), T=T, per=per, tau=float(abs(tau).max()))


def fcurve(bodies, rpm=2290.0, E=None, M_aero=None, n=720):
    E = np.arange(10.0, 19.91, 0.05) if E is None else E
    F = []
    for e in E:
        o = rotor_loads(e * 1e-3, rpm, bodies, M_aero, n)
        F.append(o["mean"][0])
    return np.asarray(E), np.asarray(F)
