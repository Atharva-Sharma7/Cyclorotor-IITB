"""Python port of the v21.1 four-bar (c211:blade-state) and of the CAD part poses
(ccx:module-part-poses in cyclocopter_v21_1.lsp). Units: mm, rad (eccentric angle in deg,
as in the CAD). Validated against the AutoCAD table cad/cyclocopter_v21_1_export/kin.csv
(tests/test_flight.py): the render package uses these poses, so the cloud video shows
exactly the CAD mechanism.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

TWO_PI = 2.0 * math.pi


@dataclass(frozen=True)
class Geom:
    N: int = 4
    R: float = 110.0          # C211_R pivot radius
    CRANK: float = 25.0       # C211_CRANK
    ROD: float = 115.08       # C211_ROD
    ECC: float = 14.0         # C211_ECC (loaded eccentricity)
    SENSE: float = -1.0       # C211_SENSE: clockwise about +z_mod
    ROD_PITCH: float = 5.0    # C211_ROD_PITCH


G = Geom()


def wrap(a: float) -> float:
    while a > math.pi:
        a -= TWO_PI
    while a <= -math.pi:
        a += TWO_PI
    return a


def solve(p, e, ll, d, tg):
    """|P + d u(alpha) - E| = L, branch nearest the tangent guess (c211:solve)."""
    wx, wy = p[0] - e[0], p[1] - e[1]
    wl = math.hypot(wx, wy)
    r = (ll * ll - d * d - wl * wl) / (2.0 * d * wl)
    if abs(r) > 1.0:
        return None
    b = math.atan2(wy, wx)
    dl = math.atan2(math.sqrt(max(0.0, 1.0 - r * r)), r)
    a1, a2 = b - dl, b + dl
    return a1 if abs(wrap(a1 - tg)) <= abs(wrap(a2 - tg)) else a2


def eccentric(ecc_deg: float, g: Geom = G):
    a = math.radians(ecc_deg)
    return (g.ECC * math.cos(a), g.ECC * math.sin(a))


def blade_state(theta: float, j: int, ecc_deg: float, g: Geom = G):
    """-> (az, P, alpha, pitch, Q) exactly as c211:blade-state (theta rad, ecc deg)."""
    az = theta + TWO_PI * j / g.N
    p = (g.R * math.cos(az), g.R * math.sin(az))
    tg = az + g.SENSE * math.pi / 2.0
    al = solve(p, eccentric(ecc_deg, g), g.ROD, g.CRANK, tg)
    if al is None:
        raise ValueError("linkage cannot close")
    q = (p[0] + g.CRANK * math.cos(al), p[1] + g.CRANK * math.sin(al))
    return az, p, al, wrap(al - tg), q


def _rotz(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c
    return m


def _trans(x: float, y: float, z: float) -> np.ndarray:
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def part_poses(theta: float, ecc_deg: float, g: Geom = G) -> dict[str, np.ndarray]:
    """4x4 pose (module frame, mm) of every moving block of one module, as ccx:module-part-poses:
    FRAME (fixed), TT (turntable, eccentric angle), CAGE (rotor angle), BLADE_j, ROD_j."""
    e = eccentric(ecc_deg, g)
    out = {"FRAME": np.eye(4), "TT": _rotz(math.radians(ecc_deg)), "CAGE": _rotz(theta)}
    for j in range(g.N):
        _, p, al, _, q = blade_state(theta, j, ecc_deg, g)
        out[f"BLADE_{j + 1}"] = _trans(p[0], p[1], 0.0) @ _rotz(al)
        out[f"ROD_{j + 1}"] = _trans(q[0], q[1], -j * g.ROD_PITCH) @ _rotz(math.atan2(e[1] - q[1], e[0] - q[0]))
    return out


def pitch_range(ecc_deg: float = 0.0, g: Geom = G, n: int = 360):
    ps = [math.degrees(blade_state(math.radians(k * 360.0 / n), 0, ecc_deg, g)[3]) for k in range(n)]
    return max(ps), min(ps)
