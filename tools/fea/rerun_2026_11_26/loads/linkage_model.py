"""Linkage dynamics of the CycloDrone-M2 pitch mechanism (CAD v21.3), one rigid pitching assembly per blade.

Conventions (same as tools/cyclo/vectoring.py and the CAD):
  * module frame: x-y = rotor plane, z = rotor axis (up); azimuth az counter-clockwise from +x;
  * the rotor turns CLOCKWISE: a blade's azimuth falls at Omega (d/dt = -Omega d/daz);
  * eccentric pin E = e (cos eps, sin eps), eps = 0 here (eccentric on +x);
  * pivot P = R (cos az, sin az); crank (pivot -> crank pin C) along the chord towards the leading edge,
    absolute angle alpha; pitch theta = wrap(alpha - (az - pi/2)), positive nose-out (CAD c211:blade-state);
  * blade body frame: xi along the crank (towards the LE), eta = z x xi;
  * moments are about +z (counter-clockwise positive); forces in N, moments in N m, lengths in m internally.

Bodies:
  B (pitching assembly) = blade shell + spar + root plug + crank + crank pin; turns about the moving pivot P.
  R (rod body) = CFRP rod + crank-end 684ZZ; turns about the fixed eccentric E (the MR84ZZ centre is fixed).
  So F_C, the force of the rod body on the crank pin, is the 684ZZ bearing force on the pin.

Equations (D'Alembert):
  rod, moment about E:      L Q = I_E alpha_rod                      (F_C = T u + Q t, u = (E-C)/L, t = z x u)
  blade, moment about P:    a T (c x u)_z + a Q (c . u) = (S x a_P)_z + I_P alpha_b - M_aero - M_fric
  blade, force:             F_P = -(F_C + F_aero + F_in),  F_in = -(m a_P + alpha_b z x S - w_b^2 S)
  rod, force:               G = F_C + m_R a_GR  (force of the eccentric pin on the rod); on the pin: F_E = -G
  bushings: z-resolved force and moment balance of B with each part lumped at its own z centroid
  friction: M_fric = -mu r_s (|F_lo| + |F_hi|) sign(theta_dot), iterated
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

TWO_PI = 2.0 * math.pi


def wrap(a):
    return (np.asarray(a) + math.pi) % TWO_PI - math.pi


# ----------------------------------------------------------------------------------------------- geometry
@dataclass(frozen=True)
class Geometry:
    """mm and rad; v21.3 values (cyclorotor_v21_3.lsp)."""
    R: float = 110.0          # C211_R
    a: float = 25.0           # C211_CRANK
    L: float = 115.08         # C211_ROD (113.5 under study)
    e: float = 14.0           # loaded eccentricity e_eff
    eps: float = 0.0          # C211_ECC_ANG
    c: float = 70.0           # C211_C
    piv: float = 0.25         # C211_PIV
    span: float = 250.0       # C211_SPAN
    npts: int = 40            # C211_NPTS (profile polygon)

    def with_(self, **kw):
        return replace(self, **kw)


def blade_section(g: Geometry = Geometry(), spar_r: float = 4.0):
    """Net section of the CAD blade solid (c211:naca polygon, closed TE coefficient -0.1036, minus the
    R 4.0 spar bore) in the blade frame: xi = piv*c - x (towards the LE), eta = -y.  Area, xi centroid and
    polar moment about the pivot of the net area; perimeter (outer profile), its xi centroid and polar moment."""
    n, c, tk = g.npts, g.c, 0.15
    up, lo = [], []
    for i in range(n + 1):
        b = math.pi * i / n
        x = 0.5 * (1 - math.cos(b))
        yt = 5 * tk * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)
        up.append((c * x, c * yt)); lo.append((c * x, -c * yt))
    pts = up + lo[::-1][1:-1]                     # upper LE->TE, lower TE->LE without shared ends (LISP)
    P = np.array([(g.piv * c - x, -y) for x, y in pts])
    x, y = P[:, 0], P[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    A = 0.5 * cr.sum()
    sgn = np.sign(A); A = abs(A); cr = cr * sgn
    Sx = (cr * (x + x1)).sum() / 6.0              # first moment about the eta axis (int xi dA)
    Jp = (cr * (x * x + x * x1 + x1 * x1 + y * y + y * y1 + y1 * y1)).sum() / 12.0   # int (xi^2+eta^2) dA
    Ah = math.pi * spar_r ** 2
    A_net, Sx_net, Jp_net = A - Ah, Sx, Jp - math.pi * spar_r ** 4 / 2
    seg = np.hypot(x1 - x, y1 - y)
    perim = seg.sum()
    mx, my = 0.5 * (x + x1), 0.5 * (y + y1)
    Sper = (seg * mx).sum()
    Jper = (seg * ((x * x + x * x1 + x1 * x1) / 3 + (y * y + y * y1 + y1 * y1) / 3)).sum()
    return dict(A_poly=A, A_net=A_net, xi_net=Sx_net / A_net, Jp_net=Jp_net, perim=perim,
                xi_perim=Sper / perim, Jp_perim=Jper, pts=P)


# ----------------------------------------------------------------------------------------------- kinematics
def spectral_d(f, n):
    """d/daz and d2/daz2 of a periodic sample on a uniform [0, 2 pi) grid (f unwrapped)."""
    k = np.fft.rfftfreq(n, d=1.0 / n)
    F = np.fft.rfft(f)
    return np.fft.irfft(1j * k * F, n), np.fft.irfft(-(k ** 2) * F, n)


class Kinematics:
    """Exact four-bar on a uniform azimuth grid az = az0 + 2 pi k / n (branch nearest the tangent, c211:solve)."""

    def __init__(self, g: Geometry, n: int = 3600, az0: float = 0.0):
        self.g, self.n = g, n
        az = az0 + TWO_PI * np.arange(n) / n
        self.az = az
        P = g.R * np.stack([np.cos(az), np.sin(az)])
        E = np.array([g.e * math.cos(g.eps), g.e * math.sin(g.eps)])
        w = P - E[:, None]
        wl = np.hypot(w[0], w[1])
        r = (g.L ** 2 - g.a ** 2 - wl ** 2) / (2 * g.a * wl)
        if np.any(np.abs(r) > 1):
            raise ValueError("linkage cannot close")
        b = np.arctan2(w[1], w[0])
        dl = np.arccos(r)
        tg = az - math.pi / 2
        a1, a2 = b - dl, b + dl
        al = np.where(np.abs(wrap(a1 - tg)) <= np.abs(wrap(a2 - tg)), a1, a2)
        self.alpha = al                                            # absolute crank / chord angle
        self.theta = wrap(al - tg)
        self.P, self.E = P, E
        self.chat = np.stack([np.cos(al), np.sin(al)])
        self.nhat = np.stack([-np.sin(al), np.cos(al)])
        self.C = P + g.a * self.chat
        d = self.C - E[:, None]                                    # E -> C
        self.Lc = np.hypot(d[0], d[1])
        self.beta = np.arctan2(d[1], d[0])                         # rod angle (E -> C)
        self.u = -d / self.Lc                                      # unit C -> E
        self.t = np.stack([-self.u[1], self.u[0]])                 # z x u
        if n >= 64:
            th = np.unwrap(self.theta)
            self.th1, self.th2 = spectral_d(th, n)
            be = np.unwrap(self.beta)
            wind = round((be[-1] - be[0]) * n / ((n - 1) * TWO_PI))   # E lies inside the crank-pin path: 1 turn
            self.rod_winding = wind
            d1, d2 = spectral_d(be - wind * (az - az0), n)
            self.be1, self.be2 = d1 + wind, d2

    def rates(self, rpm):
        """Time rates for a rotor at rpm (clockwise): theta_dot, blade abs. rate/accel, rod rate/accel."""
        Om = rpm * TWO_PI / 60.0
        return dict(Om=Om, theta_dot=-Om * self.th1, w_b=-Om * (1.0 + self.th1), al_b=Om ** 2 * self.th2,
                    w_r=-Om * self.be1, al_r=Om ** 2 * self.be2)


# ----------------------------------------------------------------------------------------------- mass model
@dataclass
class Part:
    name: str
    m: float        # kg
    xi: float       # m, along the crank from P
    eta: float      # m
    z: float        # m, centroid height
    J: float        # kg m^2, own polar moment about its CG (zz)


@dataclass
class PitchBody:
    parts: list = field(default_factory=list)

    @property
    def m(self):
        return sum(p.m for p in self.parts)

    @property
    def S(self):          # first moment about P in the body frame (xi, eta), kg m
        return np.array([sum(p.m * p.xi for p in self.parts), sum(p.m * p.eta for p in self.parts)])

    @property
    def IP(self):         # polar moment about the pivot axis, kg m^2
        return sum(p.J + p.m * (p.xi ** 2 + p.eta ** 2) for p in self.parts)


@dataclass
class RodBody:
    m_rod: float          # kg
    s_GE: float           # m, rod CG distance from E along E -> C
    J_G: float            # kg m^2, rod Izz about its CG
    m_brg: float          # kg, 684ZZ at C
    L: float              # m

    @property
    def m(self):
        return self.m_rod + self.m_brg

    @property
    def S(self):          # first moment about E along E -> C, kg m
        return self.m_rod * self.s_GE + self.m_brg * self.L

    @property
    def IE(self):
        return self.J_G + self.m_rod * self.s_GE ** 2 + self.m_brg * self.L ** 2


# ----------------------------------------------------------------------------------------------- dynamics
@dataclass
class Setup:
    rpm: float
    body: PitchBody
    rod: RodBody
    z_C: float                    # m, 684ZZ centre (crank-pin force line) for this blade
    z_lo: float = -4.0e-3         # m, lower bushing centre (bore -8..0)
    z_hi: float = 261.0e-3        # m, upper bushing centre (bore 257..265)
    z_aero: float = 129.0e-3      # m, blade mid-span (shell 4..254)
    mu: float = 0.0
    r_s: float = 4.0e-3           # m, spar radius in the bushing
    F_aero: np.ndarray | None = None   # (2, n) N on the blade, at P
    M_aero: np.ndarray | None = None   # (n,) N m about the moving pivot


def solve_blade(k: Kinematics, s: Setup, iters: int = 200, tol: float = 1e-10):
    """All loads of one blade over a revolution (arrays on k.az)."""
    g = k.g
    rt = k.rates(s.rpm)
    Om, w_b, al_b, w_r, al_r = rt["Om"], rt["w_b"], rt["al_b"], rt["w_r"], rt["al_r"]
    n = k.n
    P = k.P * 1e-3; C = k.C * 1e-3; E = k.E * 1e-3
    a = g.a * 1e-3; L = k.Lc * 1e-3
    ch, nh, u, t = k.chat, k.nhat, k.u, k.t
    aP = -Om ** 2 * P
    Fa = np.zeros((2, n)) if s.F_aero is None else s.F_aero
    Ma = np.zeros(n) if s.M_aero is None else s.M_aero
    # part positions (module frame, relative to P) and inertial forces
    zc = lambda v: np.stack([-v[1], v[0]])                        # z x v
    fin_parts = []
    for p in s.body.parts:
        r = p.xi * ch + p.eta * nh
        acc = aP + al_b * zc(r) - w_b ** 2 * r
        fin_parts.append((p, -p.m * acc))
    F_in = sum(f for _, f in fin_parts)
    Svec = s.body.S[0] * ch + s.body.S[1] * nh
    SxaP = Svec[0] * aP[1] - Svec[1] * aP[0]
    IP = s.body.IP
    # rod body
    Q = s.rod.IE * al_r / L
    cxu = ch[0] * u[1] - ch[1] * u[0]
    cdu = ch[0] * u[0] + ch[1] * u[1]
    ec = (C - E[:, None]) / L                                     # unit E -> C
    SR = s.rod.S * ec
    mRaG = al_r * zc(SR) - w_r ** 2 * SR
    aC_rod = al_r * zc(C - E[:, None]) - w_r ** 2 * (C - E[:, None])
    aC_bl = aP + al_b * zc(a * ch) - w_b ** 2 * (a * ch)
    Mf = np.zeros(n)
    sgn = np.sign(rt["theta_dot"])
    it = 0
    for it in range(iters):
        T = (SxaP + IP * al_b - Ma - Mf - a * Q * cdu) / (a * cxu)
        FC = T * u + Q * t
        # bushings: z-resolved balance of B
        items = [(f, p.z) for p, f in fin_parts] + [(Fa, s.z_aero), (FC, s.z_C)]
        Fsum = sum(f for f, _ in items)
        Mz = sum(f * (z - s.z_lo) for f, z in items)
        F_hi = -Mz / (s.z_hi - s.z_lo)
        F_lo = -Fsum - F_hi
        Nlo, Nhi = np.hypot(*F_lo), np.hypot(*F_hi)
        Mf_new = -s.mu * s.r_s * (Nlo + Nhi) * sgn
        if np.max(np.abs(Mf_new - Mf)) < tol:
            Mf = Mf_new
            break
        Mf = Mf_new
    T = (SxaP + IP * al_b - Ma - Mf - a * Q * cdu) / (a * cxu)
    FC = T * u + Q * t
    F_P = -(FC + Fa + F_in)
    G = FC + mRaG                                                 # force of the eccentric pin on the rod body
    FE = -G                                                       # force of this rod on the eccentric pin
    N_C = (FC * u).sum(0) + s.rod.m_brg * (aC_rod * u).sum(0)      # strip tension at the crank eye
    N_E = (G * u).sum(0)                                          # strip tension at the eccentric eye
    # crank: moment transmitted into the spar from rod force + crank and pin inertia (about P, z)
    cp = [x for x in fin_parts if x[0].name in ("crank", "pin")]
    M_cs_rod = a * (ch[0] * FC[1] - ch[1] * FC[0])
    M_cs = M_cs_rod.copy()
    F_root = FC.copy()
    for p, f in cp:
        r = p.xi * ch + p.eta * nh
        M_cs += r[0] * f[1] - r[1] * f[0] - p.J * al_b
        F_root += f
    # pin bending at the crank bottom face (z -19.5 mm): rod force + inertia of the pin length below the face
    pin = [x for x in fin_parts if x[0].name == "pin"][0]
    z_face = -19.5e-3; z_pb = -42.5e-3
    frac_below = (z_face - z_pb) / (27.5e-3)
    f_pin_below = pin[1] * frac_below
    Mpin = FC * (z_face - s.z_C) + f_pin_below * (z_face - 0.5 * (z_face + z_pb))
    out = dict(az=k.az, theta=k.theta, theta_dot=rt["theta_dot"], w_b=w_b, al_b=al_b, w_r=w_r, al_r=al_r,
               aP=aP, aC=aC_bl, aC_check=np.max(np.abs(aC_bl - aC_rod)),
               T=T, Q=Q, FC=FC, FC_par=(FC * ch).sum(0), FC_perp=(FC * nh).sum(0), N_C=N_C, N_E=N_E,
               F_P=F_P, F_lo=F_lo, F_hi=F_hi, M_f=Mf, M_aero=Ma, F_aero=Fa, F_in=F_in,
               M_cs=M_cs, M_cs_rod=M_cs_rod, F_root=F_root, M_pin=Mpin, FE=FE, G=G, iters=it + 1,
               SxaP=SxaP, IP_al=IP * al_b)
    return out


def rotor_sum(blades: list, k: Kinematics, z_E: list, z_boss: float = -43.0e-3):
    """Superpose the four blades: blade j sits at az = psi + j pi/2 (CAD), rod level j.  Returns arrays over
    the rotor angle psi = k.az: eccentric-pin resultant, turntable torque, per-rod forces, insert moment."""
    n = k.n
    idx = [(np.arange(n) + j * n // 4) % n for j in range(4)]
    FEj = [b["FE"][:, ix] for b, ix in zip(blades, idx)]
    Fpin = sum(FEj)
    E = k.E * 1e-3
    tau = E[0] * Fpin[1] - E[1] * Fpin[0]
    Mins = sum(f * (z - z_boss) for f, z in zip(FEj, z_E))        # sum h_j F_j (N m); moment vector = z x this
    return dict(psi=k.az, Fpin=Fpin, tau=tau, FEj=FEj, Mins=Mins, idx=idx)


def harmonics(y, kmax=8):
    """Mean and amplitude/phase of harmonics k of a periodic sample (y ~ c0 + sum A_k cos(k psi - phi_k))."""
    n = len(y)
    F = np.fft.rfft(y) / n
    out = {"mean": float(F[0].real)}
    for kk in range(1, kmax + 1):
        out[f"A{kk}"] = float(2 * abs(F[kk]))
        out[f"phi{kk}_deg"] = float(math.degrees(math.atan2(-F[kk].imag, F[kk].real)))
    return out
