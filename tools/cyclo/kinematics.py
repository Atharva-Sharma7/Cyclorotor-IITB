"""Cyclorotor blade-pitch kinematics (verified derivations).

All quantities SI unless suffixed (_deg, _mm). Angles in radians internally.

Geometry (non-rotating frame, origin = rotor axis, x-y = rotor plane of rotation):
  * Blade pivot P at radius R, azimuth psi:      P = R (cos psi, sin psi)
  * Fixed eccentric point E:                       E = e (cos eps, sin eps)
  * Pitch crank rigidly fixed to blade, length a;  crank tip C = P + a u(beta)
  * Rigid rod of length L joins C and E:           |C - E| = L
  * Blade chord absolute angle = psi + pi/2 + theta   (theta = geometric pitch
    relative to the local circle tangent, measured CCW; for rotation counter-clockwise
    (+psi) the tangent psi + pi/2 is the direction of motion, so theta > 0 = leading edge
    INWARD (nose-in).  Corrected 2026-11-12: this line used to say "outward".  LOM-1
    (aero.py) uses nose-out, so aero.fourbar() negates this pitch; the clockwise CAD
    module is handled by vectoring.py, see kinematics_vectoring_report.md section 1).
  * Crank angle relative to chord is fixed:        beta = psi + pi/2 + theta + delta

Derivation of the four-bar closure (EQ-KIN-004 in equation_catalog.md):
  Let D = E - P = d (cos g, sin g).  |P + a u - E|^2 = L^2
  => a^2 + d^2 - 2 a d cos(beta - g) = L^2
  => beta = g + s * arccos((a^2 + d^2 - L^2) / (2 a d)),  s = +/-1 (assembly branch)
This is the standard planar four-bar solution: ground link O-E (length e),
input link O-P (length R, rotating), coupler P-C (length a, fixed to blade),
follower C-E (length L).  Reconstructed by us from geometry; it is not quoted
from a paper.  It is checked numerically in tests/test_kinematics.py.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class FourBarPitch:
    R: float          # pivot radius [m]
    a: float          # pitch-crank length (pivot -> rod joint) [m]
    L: float          # rod length [m]
    e: float          # eccentricity |OE| [m]
    eps: float        # eccentric azimuth [rad] (thrust-vectoring phase input)
    delta: float      # fixed crank angle relative to chord [rad]
    branch: int = 1   # assembly branch, +1 or -1

    def crank_angle(self, psi: np.ndarray) -> np.ndarray:
        psi = np.asarray(psi, dtype=float)
        Px, Py = self.R * np.cos(psi), self.R * np.sin(psi)
        Ex, Ey = self.e * math.cos(self.eps), self.e * math.sin(self.eps)
        Dx, Dy = Ex - Px, Ey - Py
        d = np.hypot(Dx, Dy)
        g = np.arctan2(Dy, Dx)
        c = (self.a ** 2 + d ** 2 - self.L ** 2) / (2.0 * self.a * d)
        if np.any(np.abs(c) > 1.0):
            raise ValueError("Linkage cannot close for some azimuths (|cos| > 1); "
                             "check R, a, L, e.")
        return g + self.branch * np.arccos(c)

    def pitch(self, psi: np.ndarray) -> np.ndarray:
        """Geometric pitch theta(psi) relative to local tangent [rad], wrapped to (-pi, pi]."""
        th = self.crank_angle(psi) - np.asarray(psi) - math.pi / 2 - self.delta
        return (th + math.pi) % (2 * math.pi) - math.pi

    @staticmethod
    def zero_pitch_delta(R, a, L, e, eps, branch=1, psi_ref=None):
        """delta that makes the mean of theta(psi) over one revolution zero."""
        tmp = FourBarPitch(R, a, L, e, eps, 0.0, branch)
        psi = np.linspace(0, 2 * math.pi, 721)[:-1]
        th = tmp.pitch(psi)
        # circular mean, robust to wrap
        return math.atan2(np.mean(np.sin(th)), np.mean(np.cos(th)))

    @staticmethod
    def symmetric_rod_length(R, a, e_unused=None):
        """Rod length for which theta = 0 when e = 0 and crank is perpendicular-ish:
        with e = 0 the follower links P-crank to the centre, L^2 = R^2 + a^2 for a
        crank perpendicular to the radius.  Returns sqrt(R^2 + a^2)."""
        return math.hypot(R, a)


def sinusoidal_pitch(psi, theta0, theta1, phi):
    """EQ-KIN-002: theta(psi) = theta0 + theta1 * cos(psi + phi)  [rad].
    Generic first-harmonic cyclic pitch (form used widely in the cyclorotor
    literature; phase convention MUST be stated when comparing papers)."""
    return theta0 + theta1 * np.cos(np.asarray(psi) + phi)


def pitch_harmonics(theta, n=3):
    """Fourier coefficients of a periodic theta(psi) sampled uniformly over [0,2pi).

    theta(psi) ~ mean + sum_k amp_k * cos(k psi - phase_k): phase_k is the azimuth (times k) of
    the k-th harmonic's peak.  Note the MINUS sign: this is the opposite of EQ-KIN-002's
    cos(psi + phi) form, so phi = -phase1.  (Docstring corrected 2026-11-12; the returned
    values are unchanged.)"""
    theta = np.asarray(theta)
    N = theta.size
    F = np.fft.rfft(theta) / N
    out = {"mean": F[0].real}
    for k in range(1, n + 1):
        out[f"amp{k}"] = 2 * abs(F[k])
        out[f"phase{k}"] = math.atan2(-F[k].imag, F[k].real)  # theta ~ amp*cos(k psi - phase)
    return out


def blade_kinematics_hover(psi, theta, omega, R):
    """Hover, zero-inflow kinematics (EQ-KIN-005, reconstructed).
    Blade translational speed U = omega R, tangent to circle; with no induced
    inflow the relative wind is purely tangential, so alpha_geo = theta.
    Returns U [m/s], alpha_geometric [rad], pitch rate dtheta/dt [rad/s],
    nondimensional pitch rate k_p = (dtheta/dt) c / (2U) requires chord -> see reduced_pitch_rate.
    Induced inflow reduces alpha on the upper half and increases/decreases it on
    the lower half; see aero model for inflow-corrected alpha."""
    psi = np.asarray(psi)
    theta = np.asarray(theta)
    dth_dpsi = np.gradient(np.unwrap(theta), psi)
    return omega * R, theta.copy(), dth_dpsi * omega


def reduced_frequency(omega, c, R):
    """k = omega c / (2 U) with U = omega R  ->  k = c / (2R).  Geometric-only for a
    cyclorotor in hover: pitch oscillates once per revolution (EQ-KIN-006)."""
    return c / (2.0 * R)


def solidity(N, c, R):
    """sigma = N c / (2 pi R)  (EQ-GEO-001; standard cyclorotor definition)."""
    return N * c / (2 * math.pi * R)


def chord_reynolds(omega, R, c, nu=1.48e-5):
    """Re_c = omega R c / nu (EQ-RE-001); nu default: air ~15 C, sea level."""
    return omega * R * c / nu
