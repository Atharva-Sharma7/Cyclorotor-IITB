import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cyclo.aero import Rotor, Polar, hover, sinusoid  # noqa: E402

CAL = Polar(eta=1.0, alpha_s=math.radians(20), cd0=0.05, k_d=1.0)


def test_zero_pitch_no_thrust():
    o = hover(Rotor(4, 0.0762, 0.033, 0.15875, sinusoid(0), CAL, e_span=1.0), 1800)
    assert o["T"] < 1e-6 and o["P_shaft"] > 0


def test_phase_rotates_force_vector():
    """Thrust vectoring: shifting the pitch phase by d rotates the mean force by d."""
    base = Rotor(4, 0.11, 0.07, 0.25, sinusoid(40, 0.0), CAL, e_span=1.0)
    rot = Rotor(4, 0.11, 0.07, 0.25, sinusoid(40, 30.0), CAL, e_span=1.0)
    a, b = hover(base, 1800), hover(rot, 1800)
    assert abs(a["T"] - b["T"]) / a["T"] < 1e-3
    d = (b["dir_deg"] - a["dir_deg"] + 180) % 360 - 180
    assert abs(abs(d) - 30.0) < 0.5


def test_calibration_benedict_quad_within_10pct():
    """PAPER_0101: 4 bl, R 76.2 mm, c 33 mm, b 158.75 mm, 40 deg, 1800 rpm -> 1.91 N."""
    o = hover(Rotor(4, 0.0762, 0.033, 0.15875, sinusoid(40), CAL, e_span=1.0), 1800)
    assert abs(o["T"] / 1.91 - 1) < 0.10


def test_thrust_scales_with_rpm_squared():
    r = Rotor(4, 0.11, 0.07, 0.25, sinusoid(40), CAL, e_span=1.0)
    t1, t2 = hover(r, 1000)["T"], hover(r, 2000)["T"]
    assert abs(t2 / t1 - 4.0) < 0.05


# ---------------------------------------------------------------- 2026-11-12: convergence + pitch sign
import warnings  # noqa: E402

import pytest  # noqa: E402

from cyclo import aero, vectoring  # noqa: E402
from cyclo.kinematics import FourBarPitch  # noqa: E402

G18 = vectoring.GEOM


def _v18_fourbar_rotor(cal="optimistic"):
    """v18 module mirrored to LOM-1's CCW frame: eccentric at 0, branch -1, delta 0."""
    fb = FourBarPitch(G18.R, G18.a, G18.L, G18.e, 0.0, 0.0, -1)
    return Rotor(4, G18.R, G18.c, G18.b, aero.fourbar(fb), vectoring.CALIBRATIONS[cal], e_span=1.0)


def test_sinusoidal_cases_unchanged_by_newton_fallback():
    """Converged fixed-point cases must be bit-identical with and without the fallback."""
    for rot, rpm in ((Rotor(4, 0.0762, 0.033, 0.15875, sinusoid(40), CAL, e_span=1.0), 1800),
                     (Rotor(3, 0.12, 0.078, 0.30, sinusoid(45), CAL, e_span=1.0), 1500),
                     (Rotor(4, 0.11, 0.07, 0.25, aero.asym(45.7, 27.1), CAL, e_span=1.0), 1880)):
        a, b = hover(rot, rpm), hover(rot, rpm, newton=False)
        assert a["method"] == "fixed-point" and a["converged"] and a["residual"] == 0.0
        assert a["T"] == b["T"] and a["P_shaft"] == b["P_shaft"]


@pytest.mark.parametrize("cal", ["optimistic", "conservative"])
def test_hover_converges_on_fourbar_and_matches_independent_solver(cal):
    rot = _v18_fourbar_rotor(cal)
    o = hover(rot, 1880)
    assert o["converged"] and o["method"] == "newton" and o["residual"] < 1e-8
    ref = vectoring.lom1_solve(rot, 1880)
    assert abs(o["T"] - ref["T"]) < 1e-6 and abs(o["P_shaft"] - ref["P_shaft"]) < 1e-4
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        legacy = hover(rot, 1880, newton=False)
    assert not legacy["converged"] and legacy["residual"] > 1.0
    assert any(issubclass(x.category, RuntimeWarning) for x in w)


def test_fourbar_sign_is_nose_out_for_lom1():
    """aero.fourbar of the mirrored v18 linkage must reproduce the CAD nose-out schedule
    (+45.70 deg on the eccentric side) and the vectoring.lom1 thrust."""
    psi = np.linspace(0, 2 * math.pi, 720, endpoint=False)
    th = _v18_fourbar_rotor().pitch(psi)
    assert np.abs(vectoring.wrap(th - vectoring.pitch(-psi))).max() < 1e-12
    assert abs(math.degrees(th.max()) - 45.70) < 0.01 and abs(math.degrees(th.min()) + 27.13) < 0.01
    o = hover(_v18_fourbar_rotor(), 1880)
    assert abs(o["T"] - vectoring.lom1(G18, 1880)["T"]) < 1e-6
    # eccentric at +x: thrust on the eccentric side (Fx > 0), within 30 deg
    assert o["F"][0] > 0 and abs(math.degrees(math.atan2(o["F"][1], o["F"][0]))) < 30
