"""Thin read-only wrapper around the repository kinematics and LOM-1 tools (tools/cyclo, unchanged).

V, GEOM        : vectoring.V18 class and the design geometry (R 110, crank 25, rod 115.08, e 14 mm)
pitch_deg(az,g): CAD nose-out pitch [deg] of a blade at module azimuth az [rad] (CCW from the thrust axis +x)
lom1_point(...) : converged LOM-1 hover solution (module frame), dict with T, Fx, Fy, phi_deg, P_aero, P_shaft
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])
sys.path.insert(0, str(REPO / "tools"))
from cyclo import vectoring as vec  # noqa: E402

V = vec.V18
GEOM = vec.GEOM


def pitch_deg(az, g=GEOM):
    return np.degrees(vec.pitch(np.asarray(az, dtype=float), g))


def lom1_point(g=GEOM, rpm: float = 1880.0, calib: str = "optimistic") -> dict:
    return vec.lom1(g, rpm, calib)
