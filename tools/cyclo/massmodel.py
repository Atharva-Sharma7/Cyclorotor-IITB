"""Parametric module-mass model (MM-1). Component coefficients are PRELIMINARY
engineering estimates [HYP]; replace with catalogue masses from
docs/research/component_catalog.csv as they are verified.
All masses in kg, lengths in m, power in W.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MassCoeffs:
    blade_areal: float = 1.0       # kg/m^2 planform: foam core + 2 plies CF + spar (target)
    blade_fixed: float = 0.003     # pivot pins, root fittings per blade
    disc_areal: float = 0.70       # kg/m^2 of pi R^2 per end disc (lightened CFRP spider)
    discs: int = 2
    mech_fixed: float = 0.030      # eccentric hub, rods, cranks, rod bearings
    servo: float = 0.012           # eccentric-rotation servo (vectoring)
    shaft_bearings: float = 0.025
    motor_specific_power: float = 3500.0   # W/kg continuous (outrunner class) [HYP]
    motor_min: float = 0.040
    reduction: float = 0.020       # belt/gear reduction if used
    frame_per_m_span: float = 0.15 # side frames scale with span + height
    frame_fixed: float = 0.030
    fasteners_wiring: float = 0.015
    margin: float = 0.10           # design growth allowance (fraction)


def module_mass(N, R, c, b, P_shaft, k: MassCoeffs = MassCoeffs(), use_reduction=True):
    import math
    blades = N * (k.blade_areal * c * b + k.blade_fixed)
    discs = k.discs * k.disc_areal * math.pi * R ** 2
    motor = max(k.motor_min, P_shaft / k.motor_specific_power)
    drive = motor + (k.reduction if use_reduction else 0.0)
    frame = k.frame_fixed + k.frame_per_m_span * (b + 2 * R)
    items = dict(blades=blades, end_discs=discs, pitch_mech=k.mech_fixed, servo=k.servo,
                 shaft_bearings=k.shaft_bearings, motor_drive=drive, frame=frame,
                 fasteners_wiring=k.fasteners_wiring)
    sub = sum(items.values())
    items["growth_margin"] = sub * k.margin
    items["total"] = sub * (1 + k.margin)
    return items


# MM-2 (2026-11-07): calibrated to the nominal component budget in
# docs/research/mechanical_design_research.md (378 g at N4 R110 c70 b250, no growth).
# Motor fixed at MN4006-class 68 g (specific-power term disabled); fasteners+wiring+ESC
# lumped in fasteners_wiring. Components partly UNVERIFIED (see component_catalog.csv).
MM2 = MassCoeffs(blade_areal=1.26, blade_fixed=0.003, disc_areal=0.37, mech_fixed=0.040,
                 servo=0.034, shaft_bearings=0.014, motor_specific_power=1e9, motor_min=0.068,
                 reduction=0.014, frame_per_m_span=0.0, frame_fixed=0.045,
                 fasteners_wiring=0.045, margin=0.10)
