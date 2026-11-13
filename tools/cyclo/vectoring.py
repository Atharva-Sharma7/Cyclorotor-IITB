"""Blade-pitch kinematics, link-load inputs and thrust vectoring of the v18 CycloProp module.

Model IDs: KIN-V18 (exact four-bar, this file + kinematics.FourBarPitch), LOAD-1 (rigid-blade
pitch dynamics -> rod / pin / turntable loads), VEC-1 (LOM-1 thrust vector vs eccentric phase).
Report: docs/research/kinematics_vectoring_report.md.  Figures: tools/cyclo/plot_kinematics.py.

CONVENTIONS (identical to cyclorotor_v18.lsp, the CFD case generator and the showcase):
  * Module frame x-y = rotor plane, z = rotor axis.  Azimuth ``az`` measured CCW from +x.
  * The rotor turns CLOCKWISE (C18_SENSE -1): blade azimuth az(t) = az0 - Omega t, direction of
    motion tg = az - pi/2.
  * Eccentric pin E = e (cos eps, sin eps); ``eps`` is the turntable (thrust-vector) angle,
    C18_ECC_ANG in the CAD.
  * Crank of length a lies along the chord, pointing to the leading edge (CAD blade outline is
    placed with the LE on the +crank side), so the absolute chord angle is tg + theta.
  * Pitch ``theta`` = wrap(crank angle - tg): positive = leading edge OUTWARD (nose-out).
    This is exactly c18:blade-state; c18:pitch-range returns (+45.70, -27.13) deg at v18.
  * Thrust direction ``phi`` is reported CCW from +x in the module frame (same frame as eps).
    The CFD post-processor prints atan2(Fx, Fy); phi = 90 deg - that value.

Mapping onto the tested solver kinematics.FourBarPitch: same P, E, rod and crank, so the CAD
crank angle is FourBarPitch.crank_angle with the branch the CAD picks (nearest the tangent),
and CAD pitch = crank - (az - pi/2) = FourBarPitch.pitch with delta = -pi.

Mapping onto LOM-1 (tools/cyclo/aero.py), which assumes COUNTER-clockwise rotation with
theta = nose-out (chord = cos(theta) t + sin(theta) n): mirror the module about the x axis
(y -> -y).  The mirrored rotor turns CCW, keeps nose-out pitch, blade at psi_a sits at
az = -psi_a, and a force (Fx, Fy) in the mirror is (Fx, -Fy) in the module frame.
FourBarPitch.pitch is nose-IN for a CCW rotor (kinematics.py docstring, corrected 2026-11-12) and
aero.fourbar() negates it for LOM-1.  This module passes the CAD (nose-out) schedule through the
mirror instead; tests/test_vectoring.py checks that both routes give the same LOM-1 thrust.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import numpy as np

from .aero import Polar, Rotor, _blade_forces, hover
from .kinematics import FourBarPitch, pitch_harmonics

TWO_PI = 2.0 * math.pi
G0 = 9.80665


# --------------------------------------------------------------------------- geometry
@dataclass(frozen=True)
class V18:
    """v18 module parameters (cyclorotor_v18.lsp, SI units)."""
    N: int = 4
    R: float = 0.110          # C18_R pivot radius
    a: float = 0.025          # C18_CRANK
    L: float = 0.11508        # C18_ROD
    e: float = 0.014          # C18_ECC
    eps: float = 0.0          # C18_ECC_ANG [rad]
    c: float = 0.070          # C18_C chord
    b: float = 0.250          # C18_SPAN
    piv: float = 0.25         # C18_PIV pivot at 25 % chord
    tc: float = 0.15          # NACA 0015
    # masses per blade from cad/cyclorotor_v18_mass_breakdown.csv (geometric, CAD densities)
    m_blade: float = 0.0652 / 4      # foam + skin shell, spar removed
    m_spar: float = 0.03913 / 4      # 8 x 6 CFRP tube on the pitch axis
    m_crank: float = 0.01245 / 4     # 7075 crank 10 x 4
    m_crankpin: float = 0.00433 / 4  # steel pin at the crank tip
    spar_ro: float = 0.004
    spar_ri: float = 0.003
    # actuator train (CAD envelope only; no gear has been designed)
    tt_gear_r: float = 0.027  # C18_TT_R + C18_GEAR_H, turntable gear outer radius
    pinion_r: float = 0.006   # C18_PINION_R

    def with_(self, **kw) -> "V18":
        return replace(self, **kw)


GEOM = V18()

#: 2D URANS results re-post-processed with tools/cfd/post_forces.py --revs_avg 2 (1880 rpm,
#: clockwise, eccentric angle 0).  Forces are 2D-equivalent for the 250 mm span.
CFD_2D = {
    "B0": dict(e=0.014, L=0.11508, rpm=1880.0, Fx=8.40, Fy=0.07, P=101.9, top=45.7, bot=-27.1),
    "E15": dict(e=0.015, L=0.11465, rpm=1880.0, Fx=9.59, Fy=0.16, P=140.3, top=47.9, bot=-30.6),
    "E16": dict(e=0.016, L=0.11430, rpm=1880.0, Fx=9.46, Fy=-0.74, P=159.1, top=50.6, bot=-33.8),
}

CALIBRATIONS = {
    "optimistic": Polar(eta=1.0, alpha_s=math.radians(20), cd0=0.05, k_d=1.0),
    "conservative": Polar(eta=1.0, alpha_s=math.radians(20), cd0=0.12, k_d=1.5),
}


def wrap(a):
    return (np.asarray(a) + math.pi) % TWO_PI - math.pi


def cfd_phi_deg(case: str) -> float:
    """CFD thrust direction, CCW from +x of the module frame [deg]."""
    d = CFD_2D[case]
    return math.degrees(math.atan2(d["Fy"], d["Fx"]))


# --------------------------------------------------------------------------- kinematics
def _branch_nearest_tangent(g: V18) -> int:
    """Branch of FourBarPitch that c18:solve picks (crank nearest the direction of motion)."""
    az = np.array([0.0, math.pi / 2, math.pi, 1.5 * math.pi])
    best, bscore = 1, None
    for s in (1, -1):
        fb = FourBarPitch(g.R, g.a, g.L, g.e, g.eps, -math.pi, s)
        score = np.abs(fb.pitch(az)).max()
        if bscore is None or score < bscore:
            best, bscore = s, score
    return best


def fourbar(g: V18 = GEOM) -> FourBarPitch:
    """FourBarPitch configured so that .pitch(az) is the CAD nose-out pitch."""
    return FourBarPitch(g.R, g.a, g.L, g.e, g.eps, -math.pi, _branch_nearest_tangent(g))


def pitch(az, g: V18 = GEOM):
    """CAD nose-out pitch theta(az) [rad] of a blade at azimuth az (module frame)."""
    return fourbar(g).pitch(np.asarray(az, dtype=float))


def pitch_lisp(az, g: V18 = GEOM):
    """Independent line-by-line port of c18:solve / c18:blade-state (for cross-checking)."""
    out = []
    for z in np.atleast_1d(np.asarray(az, dtype=float)):
        px, py = g.R * math.cos(z), g.R * math.sin(z)
        ex, ey = g.e * math.cos(g.eps), g.e * math.sin(g.eps)
        wx, wy = px - ex, py - ey
        wl = math.hypot(wx, wy)
        r = (g.L ** 2 - g.a ** 2 - wl ** 2) / (2 * g.a * wl)
        if abs(r) > 1:
            raise ValueError("linkage cannot close")
        b = math.atan2(wy, wx)
        dl = math.atan2(math.sqrt(max(0.0, 1 - r * r)), r)
        tg = z - math.pi / 2
        a1, a2 = b - dl, b + dl
        al = a1 if abs(wrap(a1 - tg)) <= abs(wrap(a2 - tg)) else a2
        out.append(float(wrap(al - tg)))
    return np.array(out)


def blade_azimuths(rotor_angle, g: V18 = GEOM):
    """(N, n) azimuths of the N blades for rotor angle(s) (CAD: az_j = theta + 2 pi j / N)."""
    ra = np.atleast_1d(np.asarray(rotor_angle, dtype=float))
    return ra[None, :] + TWO_PI * np.arange(g.N)[:, None] / g.N


def blade_pitches(rotor_angle, g: V18 = GEOM):
    """(N, n) pitch of every blade [rad] at the given rotor angle(s)."""
    az = blade_azimuths(rotor_angle, g)
    fb = fourbar(g)
    return np.stack([fb.pitch(row) for row in az])


def pitch_range_deg(g: V18 = GEOM, n: int = 360):
    """Same sampling as c18:pitch-range (1 deg steps): (max, min) [deg]."""
    th = np.degrees(pitch(np.radians(np.arange(n) * 360.0 / n), g))
    return float(th.max()), float(th.min())


def az_grid(n: int = 3600):
    return np.linspace(0.0, TWO_PI, n, endpoint=False)


def spectral_derivatives(theta):
    """d theta/d az and d2 theta/d az2 of a periodic sample on a uniform [0, 2 pi) grid."""
    th = np.unwrap(np.asarray(theta, dtype=float))
    n = th.size
    k = np.fft.rfftfreq(n, d=1.0 / n)  # integer harmonic numbers
    F = np.fft.rfft(th)
    d1 = np.fft.irfft(1j * k * F, n)
    d2 = np.fft.irfft(-(k ** 2) * F, n)
    return d1, d2


def harmonics(g: V18 = GEOM, nharm: int = 6, n: int = 3600):
    """Fourier content of theta(az): mean, amp_k [deg] and phase_k [deg].
    theta ~ mean + sum amp_k cos(k az - phase_k) (kinematics.pitch_harmonics convention):
    phase1 is the azimuth of the 1st-harmonic peak."""
    th = pitch(az_grid(n), g)
    h = pitch_harmonics(th, nharm)
    out = {"mean_deg": math.degrees(h["mean"])}
    for k in range(1, nharm + 1):
        out[f"amp{k}_deg"] = math.degrees(h[f"amp{k}"])
        out[f"phase{k}_deg"] = math.degrees(h[f"phase{k}"])
    # azimuth of the maximum nose-out pitch
    out["az_max_deg"] = math.degrees(az_grid(n)[np.argmax(th)])
    out["az_min_deg"] = math.degrees(az_grid(n)[np.argmin(th)])
    return out


def pitch_rates(rpm: float, g: V18 = GEOM, n: int = 3600):
    """Time derivatives along a blade's path (az decreases at Omega): returns az, theta,
    theta_dot [rad/s], theta_ddot [rad/s^2]."""
    om = rpm * TWO_PI / 60.0
    az = az_grid(n)
    th = pitch(az, g)
    d1, d2 = spectral_derivatives(th)
    return az, th, -om * d1, om ** 2 * d2


def reduced_pitch_rate(theta_dot, rpm, g: V18 = GEOM):
    """k_p = theta_dot c / (2 U), U = Omega R."""
    return np.asarray(theta_dot) * g.c / (2.0 * rpm * TWO_PI / 60.0 * g.R)


def _points(az, g: V18):
    az = np.asarray(az, dtype=float)
    fb = fourbar(g)
    th = fb.pitch(az)
    phi = az - math.pi / 2 + th                       # chord / crank absolute angle
    P = np.stack([g.R * np.cos(az), g.R * np.sin(az)])
    chat = np.stack([np.cos(phi), np.sin(phi)])
    C = P + g.a * chat
    E = np.array([g.e * math.cos(g.eps), g.e * math.sin(g.eps)])[:, None]
    u = (E - C) / np.linalg.norm(E - C, axis=0)        # rod direction crank tip -> eccentric
    return th, phi, P, chat, C, E, u


def closure_error(az, g: V18 = GEOM):
    """max | |C - E| - L | [m] (should be round-off)."""
    _, _, _, _, C, E, _ = _points(az, g)
    return float(np.abs(np.linalg.norm(C - E, axis=0) - g.L).max())


def transmission_angle(az, g: V18 = GEOM):
    """Angle mu between the crank (pivot -> crank pin) and the rod (crank pin -> eccentric),
    in [0, pi].  The rod's lever arm about the pivot is a |sin mu|; 90 deg is ideal and the
    usual linkage guideline keeps 40 deg <= mu <= 140 deg."""
    _, _, _, chat, _, _, u = _points(az, g)
    return np.arccos(np.clip((chat * u).sum(axis=0), -1, 1))


def closure_cos(az, g: V18 = GEOM):
    """Argument of the arccos in the four-bar closure (|c| < 1 required)."""
    az = np.asarray(az, dtype=float)
    P = np.stack([g.R * np.cos(az), g.R * np.sin(az)])
    E = np.array([g.e * math.cos(g.eps), g.e * math.sin(g.eps)])[:, None]
    d = np.linalg.norm(E - P, axis=0)
    return (g.a ** 2 + d ** 2 - g.L ** 2) / (2 * g.a * d)


def closes(g: V18) -> bool:
    return bool(np.abs(closure_cos(az_grid(720), g)).max() < 1.0)


def closure_L_limits(g: V18 = GEOM):
    """Rod lengths for which the linkage closes at every azimuth: (L_min, L_max) [m].
    |E-P| runs from R-e to R+e, so a must bridge |L - d| <= a <= L + d for all d."""
    return (g.R + g.e) - g.a, (g.R - g.e) + g.a


def closure_e_limit(g: V18 = GEOM):
    """Largest eccentricity that closes for the given rod length [m] (from the same bounds)."""
    return min(g.L - (g.R - g.a), (g.R + g.a) - g.L)


def schedule_metrics(g: V18, n: int = 1440):
    az = az_grid(n)
    th = np.degrees(pitch(az, g))
    mu = np.degrees(transmission_angle(az, g))
    h = pitch_harmonics(np.radians(th), 2)
    return dict(top=th.max(), bot=th.min(), mean=math.degrees(h["mean"]),
                amp1=math.degrees(h["amp1"]), amp2=math.degrees(h["amp2"]),
                mu_min=mu.min(), mu_max=mu.max())


def sensitivity(g: V18 = GEOM, de: float = 1e-4, dL: float = 1e-4):
    """Central-difference sensitivities of the schedule metrics: per mm of e and per mm of L."""
    out = {}
    for name, dv in (("e", de), ("L", dL)):
        hi = schedule_metrics(g.with_(**{name: getattr(g, name) + dv}))
        lo = schedule_metrics(g.with_(**{name: getattr(g, name) - dv}))
        out[name] = {k: (hi[k] - lo[k]) / (2 * dv * 1e3) for k in hi}  # deg per mm
    return out


def rod_length_for_bias(e: float, target_mean_deg: float, g: V18 = GEOM):
    """Rod length giving a prescribed mean pitch (bisection on L inside the closure window)."""
    gg = g.with_(e=e)
    lo, hi = closure_L_limits(gg)
    lo, hi = lo + 1e-5, hi - 1e-5
    f = lambda L: schedule_metrics(gg.with_(L=L), 720)["mean"] - target_mean_deg
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        raise ValueError("target bias not reachable")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if flo * fm <= 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return 0.5 * (lo + hi)


# --------------------------------------------------------------------------- mass model
def naca00_section(tc: float, n: int = 4000):
    """Uniform solid symmetric NACA 4-digit section, unit chord: area, x-centroid,
    polar second moment about the origin (LE) J0 = int (x^2 + y^2) dA."""
    x = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n)))
    yt = 5 * tc * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    h = 2 * yt
    A = np.trapezoid(h, x)
    xc = np.trapezoid(h * x, x) / A
    J0 = np.trapezoid(h * x ** 2 + 2 * yt ** 3 / 3, x)
    return A, xc, J0


@dataclass(frozen=True)
class PitchInertia:
    m: float       # pitching mass [kg]
    x_cg: float    # CG position aft of the pitch axis [m] (positive = towards TE)
    I_p: float     # moment of inertia about the pitch axis [kg m^2]


def pitching_assembly(g: V18 = GEOM, balanced: bool = False) -> PitchInertia:
    """Blade + spar + crank + crank pin, rigid about the spar axis [CALC from CAD masses].
    Blade shell: uniform density over the NACA 0015 section minus the spar (as the CAD mass
    model does); crank: uniform bar from the axis to the crank pin (LE side); crank pin at a.
    balanced=True moves the CG onto the axis (mechanical design rule +/- 1 mm) keeping I_p."""
    A, xc, J0 = naca00_section(g.tc)
    xp = g.piv
    A_h = math.pi * g.spar_ro ** 2 / g.c ** 2
    # section about the pitch axis (unit chord), spar hole removed
    A_net = A - A_h
    xc_net = (A * xc - A_h * xp) / A_net
    Jp = J0 - 2 * xp * A * xc + xp ** 2 * A                 # parallel axis to x = xp
    Jp_net = Jp - A_h * (g.spar_ro ** 2 / g.c ** 2) / 2
    mb = g.m_blade
    Ib = mb * Jp_net / A_net * g.c ** 2
    xb = (xc_net - xp) * g.c                               # aft of axis
    Is = 0.5 * g.m_spar * (g.spar_ro ** 2 + g.spar_ri ** 2)
    Ic = g.m_crank * g.a ** 2 / 3.0
    Ipin = g.m_crankpin * g.a ** 2
    m = mb + g.m_spar + g.m_crank + g.m_crankpin
    first = mb * xb - g.m_crank * g.a / 2 - g.m_crankpin * g.a
    x_cg = 0.0 if balanced else first / m
    return PitchInertia(m, x_cg, Ib + Is + Ic + Ipin)


# --------------------------------------------------------------------------- aerodynamics (LOM-1)
def lom1_rotor(g: V18 = GEOM, calib: str = "optimistic", e_span: float = 1.0) -> Rotor:
    """LOM-1 rotor with the exact CAD schedule, mirrored to LOM-1's CCW convention."""
    fb = fourbar(g)
    return Rotor(g.N, g.R, g.c, g.b, lambda psi: fb.pitch(-np.asarray(psi)),
                 CALIBRATIONS[calib], e_span=e_span)


def _lom1_eval(rot: Rotor, omega: float, vi, npsi: int = 720):
    """One LOM-1 evaluation at a prescribed inflow vector (same physics as aero.hover):
    returns (residual vi_new - vi, total blade force F, aero torque sum)."""
    psi0 = np.linspace(0, TWO_PI, npsi, endpoint=False)
    F = np.zeros(2); Q = 0.0
    for j in range(rot.N):
        f, qb, _ = _blade_forces(rot, psi0 + TWO_PI * j / rot.N, omega, np.asarray(vi, float))
        F += f.mean(axis=1); Q += qb.mean()
    T = float(np.linalg.norm(F))
    vn = rot.kappa * math.sqrt(T / (2 * rot.rho * 2 * rot.R * rot.b)) if T > 0 else 0.0
    return -vn * F / (T + 1e-30) - np.asarray(vi, float), F, Q


def lom1_solve(rot: Rotor, rpm: float, npsi: int = 720, tol: float = 1e-9):
    """Converged LOM-1 hover solution by an implementation independent of aero.hover().
    Until 2026-11-12 aero.hover() used only a fixed 0.5-relaxed iteration, which for the biased
    four-bar schedule of v18 cycles between 2-3 inflow states and returned whichever it held at
    iteration 200 (residual ~15 m/s at e = 14).  aero.hover() now falls back to Newton itself;
    this function is kept as a cross-check (tests require both to agree).  Damped Newton with a
    finite-difference Jacobian, started from the legacy fixed-point output and a ring of starts.
    Roots were checked to be unique from 24 starts at e = 4, 10, 14, 16 mm.
    Returns dict like hover() plus 'residual', and 'hover_residual' / 'hover_T' of the LEGACY
    fixed point (aero.hover(newton=False)), which document the old defect."""
    import warnings
    om = rpm * TWO_PI / 60.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        h = hover(rot, rpm, npsi=npsi, newton=False)
    x_h = -h["v_i"] * h["F"] / (h["T"] + 1e-30)
    hover_res = float(np.linalg.norm(_lom1_eval(rot, om, x_h, npsi)[0]))
    starts = [x_h] + [m * np.array([math.cos(a), math.sin(a)])
                      for m in (3.0, 8.0) for a in np.radians(np.arange(0, 360, 45))]
    best = None
    for x in starts:
        x = np.array(x, float)
        for _ in range(60):
            r = _lom1_eval(rot, om, x, npsi)[0]
            nr = np.linalg.norm(r)
            if nr < tol:
                break
            J = np.empty((2, 2)); hstep = 1e-6 * max(1.0, np.linalg.norm(x))
            for k in range(2):
                dx = np.zeros(2); dx[k] = hstep
                J[:, k] = (_lom1_eval(rot, om, x + dx, npsi)[0] - r) / hstep
            try:
                step = -np.linalg.solve(J, r)
            except np.linalg.LinAlgError:
                break
            lam = 1.0
            while lam > 1e-3 and np.linalg.norm(_lom1_eval(rot, om, x + lam * step, npsi)[0]) >= nr:
                lam *= 0.5
            x = x + lam * step
        r, F, Q = _lom1_eval(rot, om, x, npsi)
        if best is None or np.linalg.norm(r) < best[0]:
            best = (float(np.linalg.norm(r)), x, F, Q)
        if best[0] < 1e-6:
            break
    res, x, F, Q = best
    if res > 1e-4:
        raise RuntimeError(f"LOM-1 did not converge (residual {res:.2e} m/s)")
    T = float(np.linalg.norm(F))
    P_aero = -Q * om
    P_shaft = P_aero / (1 - rot.tare)
    return dict(T=T, F=F, P_aero=P_aero, P_shaft=P_shaft, v_i=float(np.linalg.norm(x)), vi_vec=x,
                omega=om, residual=res, hover_residual=hover_res, hover_T=h["T"])


def lom1(g: V18 = GEOM, rpm: float = 1880.0, calib: str = "optimistic", e_span: float = 1.0,
         npsi: int = 720):
    """Converged LOM-1 hover solution in the MODULE frame: T [N], (Fx, Fy), phi_deg (CCW from
    +x), P_aero, P_shaft, plus 'offset_deg' = phi - eps (the vectoring calibration offset)."""
    o = lom1_solve(lom1_rotor(g, calib, e_span), rpm, npsi=npsi)
    Fx, Fy = o["F"][0], -o["F"][1]
    phi = math.degrees(math.atan2(Fy, Fx))
    return dict(T=o["T"], Fx=Fx, Fy=Fy, phi_deg=phi,
                offset_deg=float(wrap(math.radians(phi) - g.eps)) * 180 / math.pi,
                P_aero=o["P_aero"], P_shaft=o["P_shaft"], v_i=o["v_i"], omega=o["omega"],
                residual=o["residual"], hover_residual=o["hover_residual"], hover_T=o["hover_T"],
                _vi_mirror=o["vi_vec"])


def lom1_blade_loads(g: V18, rpm: float, calib: str = "optimistic", e_span: float = 1.0, n: int = 720):
    """Per-blade aerodynamic force (module frame) over one revolution from the converged LOM-1
    inflow: returns az (module) and F (2, n) [N] for a blade at az."""
    sol = lom1(g, rpm, calib, e_span)
    rot = lom1_rotor(g, calib, e_span)
    psi_a = np.linspace(0, TWO_PI, n, endpoint=False)
    F, _, alpha = _blade_forces(rot, psi_a, sol["omega"], sol["_vi_mirror"])
    az = wrap(-psi_a) % TWO_PI
    order = np.argsort(az)
    Fm = np.stack([F[0], -F[1]])[:, order]
    return az[order], Fm, alpha[order], sol


# --------------------------------------------------------------------------- loads
def link_loads(g: V18 = GEOM, rpm: float = 2290.0, inertia: PitchInertia | None = None,
               x_cp: float = 0.0, aero: bool = True, calib: str = "optimistic", n: int = 720):
    """LOAD-1: rigid blade pitching about a pivot that moves on the circle at constant Omega.
    Moment balance about the pivot (z):  M_rod + M_aero = I_p theta_ddot + m x_cg Omega^2 R cos(theta)
    (the second term is the centrifugal moment of a CG x_cg aft of the axis; derivation in the
    report).  Rod = two-force member: tension T_rod = M_rod / (a (c_hat x u)_z).
    Aerodynamic force from LOM-1 acts x_cp aft of the pitch axis (0 = quarter chord).
    Returns per-azimuth arrays for one blade plus the eccentric-pin resultant and the
    turntable torque for the full rotor (all N blades), as functions of rotor angle."""
    inertia = inertia or pitching_assembly(g)
    om = rpm * TWO_PI / 60.0
    az = az_grid(n)
    th, phi, P, chat, C, E, u = _points(az, g)
    d1, d2 = spectral_derivatives(th)
    th_dd = om ** 2 * d2
    M_inert = inertia.I_p * th_dd
    M_cf = inertia.m * inertia.x_cg * om ** 2 * g.R * np.cos(th)
    if aero:
        az_a, Fa, _, sol = lom1_blade_loads(g, rpm, calib, n=n)
        Fa = np.stack([np.interp(az, az_a, Fa[i], period=TWO_PI) for i in range(2)])
        r_cp = -x_cp * chat
        M_aero = r_cp[0] * Fa[1] - r_cp[1] * Fa[0]
        T_aero = sol["T"]
    else:
        Fa = np.zeros((2, n)); M_aero = np.zeros(n); T_aero = 0.0
    M_rod = M_inert + M_cf - M_aero
    arm = g.a * (chat[0] * u[1] - chat[1] * u[0])          # (c_hat x u)_z
    T_rod = M_rod / arm
    F_on_pin = -T_rod * u                                    # rod pulls the pin towards the crank tip
    # superpose N blades: blade j at rotor angle r sits at az = r + 2 pi j / N
    idx = (np.arange(n)[None, :] + (np.arange(g.N) * n // g.N)[:, None]) % n
    Fpin = F_on_pin[:, idx].sum(axis=1)                     # (2, n) vs rotor angle
    tau_tt = E[0] * Fpin[1] - E[1] * Fpin[0]                # torque ON the turntable about +z
    return dict(az=az, theta=th, theta_ddot=th_dd, M_inert=M_inert, M_cf=M_cf, M_aero=M_aero,
                M_rod=M_rod, T_rod=T_rod, arm=arm, F_aero=Fa, F_pin=Fpin, tau_tt=tau_tt,
                inertia=inertia, rpm=rpm, x_cp=x_cp, T_rotor=T_aero)


def load_summary(L: dict):
    Fp = np.linalg.norm(L["F_pin"], axis=0)
    return dict(rpm=L["rpm"], x_cg_mm=L["inertia"].x_cg * 1e3, x_cp_mm=L["x_cp"] * 1e3,
                M_pivot_max=float(np.abs(L["M_rod"]).max()),
                T_rod_max=float(L["T_rod"].max()), T_rod_min=float(L["T_rod"].min()),
                F_pin_mean=float(np.linalg.norm(L["F_pin"].mean(axis=1))), F_pin_max=float(Fp.max()),
                tau_mean=float(L["tau_tt"].mean()), tau_absmax=float(np.abs(L["tau_tt"]).max()),
                tau_ripple=float(np.ptp(L["tau_tt"])))


# --------------------------------------------------------------------------- vectoring
def vectoring_map(eps_deg, g: V18 = GEOM, rpm: float = 1880.0, calib: str = "optimistic"):
    """Thrust magnitude and direction for each turntable angle (LOM-1)."""
    rows = []
    for ed in np.atleast_1d(eps_deg):
        o = lom1(g.with_(eps=math.radians(float(ed))), rpm, calib)
        rows.append((float(ed), o["T"], o["phi_deg"], o["offset_deg"], o["P_shaft"]))
    return np.array(rows)


def eps_for_thrust(phi_deg: float, offset_deg: float) -> float:
    """Turntable angle that points the thrust at phi (module frame): eps = phi - offset."""
    return float((phi_deg - offset_deg + 180.0) % 360.0 - 180.0)


def gear_ratio(g: V18 = GEOM) -> float:
    """Servo-to-turntable reduction implied by the CAD envelope (outer radii; no gear designed)."""
    return g.tt_gear_r / g.pinion_r


def actuator_requirements(vector_range_deg: float, slew_time_s: float, tau_turntable: float,
                          ratio: float, servo_travel_deg: float = 120.0, sf: float = 2.0):
    """Turntable travel / rate / torque and what the servo must deliver through `ratio`."""
    tt_travel = 2.0 * vector_range_deg                       # +/- range
    tt_rate = vector_range_deg / slew_time_s                 # deg/s for a 0 -> full-range step
    servo_travel = tt_travel * ratio
    return dict(range_deg=vector_range_deg, tt_travel_deg=tt_travel, tt_rate_dps=tt_rate,
                servo_travel_deg=servo_travel, servo_rate_dps=tt_rate * ratio,
                servo_s_per_60=60.0 / (tt_rate * ratio),
                servo_torque_Nm=sf * abs(tau_turntable) / ratio,
                servo_torque_kgcm=sf * abs(tau_turntable) / ratio / G0 * 100.0,
                fits_servo=servo_travel <= servo_travel_deg,
                max_ratio_for_servo=servo_travel_deg / tt_travel)
