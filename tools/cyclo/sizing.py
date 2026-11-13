"""First-order sizing relations for a hovering cyclorotor.

EQ-MOM-001 (reconstructed: standard actuator-disc momentum theory applied to the
cyclorotor's projected rectangle A = 2 R b; this is the usual convention in the
MAV-cyclorotor literature but MUST be cross-checked against each source's own
area definition before comparing figures of merit):
    P_ideal = T^(3/2) / sqrt(2 rho A)
EQ-MOM-002: P_shaft = P_ideal / FM
EQ-MOM-003 (thrust coefficient, definition varies by paper - state it!):
    C_T = T / (rho A (Omega R)^2),  A = 2 R b
"""
from __future__ import annotations

import math

G0 = 9.80665
RHO_SL = 1.225


def projected_area(R, b):
    return 2.0 * R * b


def ideal_power(T, R, b, rho=RHO_SL):
    return T ** 1.5 / math.sqrt(2.0 * rho * projected_area(R, b))


def shaft_power(T, R, b, FM, rho=RHO_SL):
    return ideal_power(T, R, b, rho) / FM


def thrust_coefficient(T, R, b, omega, rho=RHO_SL):
    return T / (rho * projected_area(R, b) * (omega * R) ** 2)


def omega_for_thrust(T, R, b, CT, rho=RHO_SL):
    return math.sqrt(T / (CT * rho * projected_area(R, b))) / R


def max_module_mass(T, tw_min=2.5):
    """Largest module mass [kg] that satisfies T/W > tw_min (challenge rule)."""
    return T / (tw_min * G0)


def centrifugal_load(m_blade, R_cg, omega):
    """EQ-STR-001: F = m Omega^2 R_cg [N] (per blade, radial)."""
    return m_blade * omega ** 2 * R_cg
