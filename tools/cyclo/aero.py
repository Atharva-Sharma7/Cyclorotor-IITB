"""Low-order hover performance model for a cyclorotor (single streamtube + quasi-steady
blade element). Model ID: LOM-1. Status: SCREENING TOOL, calibrated on two measured MAV
rotors (PAPER_0101, Benedict 2010) - use for trends and sizing, not as final evidence.

Physics (all reconstructed by us; see equation_catalog.md EQ-AERO-0xx):
  * Rotor plane = (y,z). Blade j at azimuth psi_j = Omega t + 2 pi j / N, position
    P = R (cos psi, sin psi). Blade velocity V_b = Omega R t, t = (-sin psi, cos psi).
  * Uniform induced velocity vector V_i (single streamtube, magnitude v), directed
    opposite to the mean rotor force (iterated).                       [EQ-AERO-001]
  * Relative wind on blade W = V_i - V_b. Chord direction: c_hat = cos(theta) t +
    sin(theta) n, n = outward radial; theta = geometric pitch (positive = LE outward).
  * alpha = signed angle from (-W) to c_hat... i.e. the angle between the incoming
    flow direction (flow moves along W relative to blade) and the chord.  [EQ-AERO-002]
  * Lift  L' = 0.5 rho |W|^2 c Cl(alpha), perpendicular to W;  drag D' along W.
  * Cl: thin-airfoil slope a0*eta up to alpha_s, then smooth blend to flat-plate
    Cl = 2 sin(a) cos(a) (post-stall).  Cd = cd0 + k_d * sin(alpha)^2 blend to
    flat plate 2 sin^2(alpha).                                          [EQ-AERO-003]
  * Momentum: |F| = 2 rho A v^2 with A = 2 R b (projected area), kappa = induced power
    factor applied to v (calibration).                                  [EQ-AERO-004]
  * Power: P = Omega * Q, Q = -sum(r x F_blade) about the axis (aero torque) plus
    structural tare fraction (rotor friction/end plates) as multiplicative factor.
  * Finite span: forces scaled by span efficiency e_span (tip loss; end plates raise
    it toward 1).                                                       [HYP]
Not modelled: flow curvature (virtual camber), dynamic stall hysteresis (only an
elevated effective stall angle), blade-wake interaction, lower-half wake acceleration.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

from .kinematics import FourBarPitch


@dataclass(frozen=True)
class Polar:
    a0: float = 2 * math.pi      # lift slope [1/rad]
    eta: float = 0.9             # slope efficiency (low Re / thickness)
    alpha_s: float = math.radians(20.0)  # effective (dynamic) stall angle
    blend: float = math.radians(6.0)     # width of stall blend
    cd0: float = 0.025
    k_d: float = 1.0             # pre-stall drag rise coefficient on sin^2(alpha)

    def coeffs(self, alpha):
        a = np.asarray(alpha)
        cl_att = self.a0 * self.eta * np.sin(a) * np.cos(a) / 1.0
        cd_att = self.cd0 + self.k_d * np.sin(a) ** 2
        cl_sep = 2.0 * np.sin(a) * np.cos(a)
        cd_sep = self.cd0 + 2.0 * np.sin(a) ** 2
        # logistic blend on |alpha|
        s = 1.0 / (1.0 + np.exp(-(np.abs(a) - self.alpha_s) / (self.blend / 4)))
        cl_att = np.clip(cl_att, -self.a0 * self.eta * self.alpha_s, self.a0 * self.eta * self.alpha_s)
        return (1 - s) * cl_att + s * cl_sep, (1 - s) * cd_att + s * cd_sep


@dataclass(frozen=True)
class Rotor:
    N: int
    R: float
    c: float
    b: float
    pitch: callable              # theta(psi) [rad], psi array -> array
    polar: Polar = Polar()
    e_span: float = 0.85         # finite-span force factor [HYP, calibrated]
    kappa: float = 1.15          # induced power factor
    tare: float = 0.10           # structural/friction power fraction (PAPER_0101: ~10 %)
    rho: float = 1.225


def _blade_forces(rot: Rotor, psi, omega, vi_vec):
    t = np.stack([-np.sin(psi), np.cos(psi)])
    n = np.stack([np.cos(psi), np.sin(psi)])
    th = rot.pitch(psi)
    chord = np.cos(th) * t + np.sin(th) * n                     # LE direction
    Vb = omega * rot.R * t
    W = vi_vec[:, None] - Vb                                     # air relative to blade
    Wm = np.linalg.norm(W, axis=0)
    # u = direction of blade motion through the air; alpha = CCW angle from u to chord.
    # Lift is u rotated +90 deg times signed Cl (nose-up => lift to the CCW side of u);
    # drag opposes motion (along W).  Checked: u=+x, chord at +alpha => lift +y.
    u = -W / Wm
    alpha = np.arctan2(u[0] * chord[1] - u[1] * chord[0], u[0] * chord[0] + u[1] * chord[1])
    cl, cd = rot.polar.coeffs(alpha)
    q = 0.5 * rot.rho * Wm ** 2 * rot.c * rot.b * rot.e_span
    lift_dir = np.stack([-u[1], u[0]])
    F = q * (cl * lift_dir - cd * u)                             # force ON blade [N]
    r = rot.R * n
    torque_on_blade = r[0] * F[1] - r[1] * F[0]                  # about +x (rotation axis)
    return F, torque_on_blade, alpha


def _inflow_step(rot: Rotor, psi0, omega, vi, A):
    """One evaluation of the momentum fixed point at inflow vi: (Fsum, Qsum, T, v_new, vi_new)."""
    Fsum = np.zeros(2); Qsum = 0.0
    for j in range(rot.N):
        psi = psi0 + 2 * math.pi * j / rot.N
        F, Qb, alpha = _blade_forces(rot, psi, omega, vi)
        Fsum += F.mean(axis=1); Qsum += Qb.mean()
    T = np.linalg.norm(Fsum)                                     # thrust on rotor = Fsum (force on air = -Fsum)
    v_new = rot.kappa * math.sqrt(T / (2 * rot.rho * A)) if T > 0 else 0.0
    vi_new = -v_new * Fsum / (T + 1e-30)                         # inflow opposite to thrust
    return Fsum, Qsum, T, v_new, vi_new


def _newton_inflow(rot: Rotor, psi0, omega, A, starts, tol=1e-10, maxit=60):
    """Solve r(vi) = vi_new(vi) - vi = 0 by damped Newton (finite-difference Jacobian, backtracking).
    Returns (vi, |r|) of the best start."""
    res = lambda x: _inflow_step(rot, psi0, omega, x, A)[4] - x
    best = None
    for x in starts:
        x = np.array(x, dtype=float)
        for _ in range(maxit):
            r = res(x); nr = np.linalg.norm(r)
            if nr < tol:
                break
            h = 1e-6 * max(1.0, np.linalg.norm(x))
            J = np.empty((2, 2))
            for k in range(2):
                dx = np.zeros(2); dx[k] = h
                J[:, k] = (res(x + dx) - r) / h
            try:
                step = -np.linalg.solve(J, r)
            except np.linalg.LinAlgError:
                break
            lam = 1.0
            while lam > 1e-3 and np.linalg.norm(res(x + lam * step)) >= nr:
                lam *= 0.5
            x = x + lam * step
        nr = float(np.linalg.norm(res(x)))
        if best is None or nr < best[1]:
            best = (x, nr)
        if best[1] < 1e-6:
            break
    return best


def hover(rot: Rotor, rpm: float, npsi: int = 720, iters: int = 200, tol=1e-6, newton: bool = True):
    """Return dict: T [N], F (2,), dir_deg = atan2(Fx, Fy), P_aero, P_shaft, Q, v_i, FM (A=2Rb), PL, CT,
    omega, plus converged (bool), residual |vi_new - vi| [m/s] and method ('fixed-point' | 'newton').

    The momentum/blade-element fixed point is first iterated with 0.5 relaxation (unchanged from v0.2,
    so every case that converged before returns bit-identical numbers).  If it has not converged after
    `iters` steps - this happens for biased four-bar schedules, which limit-cycle between 2-3 inflow
    states (kinematics_vectoring_report.md section 8) - the same equation is solved by damped Newton
    from the last iterate and a ring of starts.  newton=False keeps the legacy behaviour but warns.
    Raises RuntimeError if no start converges (residual > 1e-4 m/s)."""
    omega = rpm * 2 * math.pi / 60
    psi0 = np.linspace(0, 2 * math.pi, npsi, endpoint=False)
    A = 2 * rot.R * rot.b
    vi = np.zeros(2)
    converged, method = False, "fixed-point"
    for _ in range(iters):
        Fsum, Qsum, T, v_new, vi_new = _inflow_step(rot, psi0, omega, vi, A)
        if np.linalg.norm(vi_new - vi) < tol * max(1.0, v_new):
            vi = vi_new; converged = True; break
        vi = 0.5 * vi + 0.5 * vi_new
    if converged:
        residual = 0.0  # met the fixed-point tolerance; F, Q are from the last evaluated state (as v0.2)
    else:
        residual = float(np.linalg.norm(_inflow_step(rot, psi0, omega, vi, A)[4] - vi))
    if not converged and newton:
        v_ref = max(1.0, v_new)                                  # inflow scale for the start ring
        starts = [vi] + [m * v_ref * np.array([math.cos(a), math.sin(a)])
                         for m in (0.3, 0.8) for a in np.radians(np.arange(0, 360, 45))]
        x, residual = _newton_inflow(rot, psi0, omega, A, starts)
        if residual > 1e-4:
            raise RuntimeError(f"LOM-1 hover did not converge (residual {residual:.2e} m/s)")
        vi = x
        Fsum, Qsum, T, v_new, vi_new = _inflow_step(rot, psi0, omega, vi, A)
        converged, method = True, "newton"
    elif not converged:
        import warnings
        warnings.warn(f"LOM-1 hover: fixed point not converged after {iters} iterations "
                      f"(residual {residual:.2e} m/s); result is not a solution", RuntimeWarning)
    P_aero = -Qsum * omega                                       # torque needed to drive = -aero torque on blades
    P_shaft = P_aero / (1 - rot.tare)
    P_ideal = T ** 1.5 / math.sqrt(2 * rot.rho * A)
    return dict(T=T, F=Fsum, dir_deg=math.degrees(math.atan2(Fsum[0], Fsum[1])),
                P_aero=P_aero, P_shaft=P_shaft, Q=P_shaft / omega, v_i=np.linalg.norm(vi),
                FM=P_ideal / P_shaft if P_shaft > 0 else float('nan'),
                PL=T / P_shaft if P_shaft > 0 else float('nan'),
                CT=T / (rot.rho * A * (omega * rot.R) ** 2), omega=omega,
                converged=converged, residual=residual, method=method)


def sinusoid(amp_deg, phase_deg=0.0, mean_deg=0.0):
    a, p, m = map(math.radians, (amp_deg, phase_deg, mean_deg))
    return lambda psi: m + a * np.cos(np.asarray(psi) + p)


def asym(top_deg, bottom_deg, phase_deg=0.0):
    """Pitch +top at psi = phase+0 ... implemented as mean + first harmonic:
    theta = (top-bottom)/2 + (top+bottom)/2 cos(psi+phase)."""
    return sinusoid((top_deg + bottom_deg) / 2, phase_deg, (top_deg - bottom_deg) / 2)


def fourbar(fb: FourBarPitch):
    """LOM-1 pitch schedule from a FourBarPitch linkage.

    LOM-1 (this module) uses a counter-clockwise rotor with theta > 0 = leading edge OUTWARD
    (chord = cos(theta) t + sin(theta) n).  FourBarPitch.pitch is measured from the circle tangent in
    the direction of motion with chord angle psi + pi/2 + theta, i.e. theta > 0 = leading edge INWARD
    for the same CCW rotor.  The sign is therefore flipped here (fixed 2026-11-12; before that the
    schedule entered LOM-1 with the opposite sign).  For the clockwise v18 module use
    vectoring.lom1_rotor, which mirrors the CAD schedule."""
    return lambda psi: -fb.pitch(psi)
