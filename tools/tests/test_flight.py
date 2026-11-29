"""Tests of the quad-cyclocopter flight simulation (tools/flight) against the CAD export."""
import csv
import math

import numpy as np
import pytest

from tools.flight import cadmass, kin211
from tools.flight import model as M
from tools.flight import sim as S
from tools.flight.control import Controller

EXPORT = cadmass.EXPORT
pytestmark = pytest.mark.skipif(not (EXPORT / "massprops.csv").exists(), reason="CAD export missing")


@pytest.fixture(scope="module")
def p():
    return M.default_params()


def test_kinematics_port_matches_autocad():
    worst = 0.0
    for r in csv.DictReader(open(EXPORT / "kin.csv")):
        az, P, al, pitch, q = kin211.blade_state(math.radians(float(r["theta_deg"])), int(r["j"]), float(r["ecc_deg"]))
        for a, b in ((P[0], r["px"]), (P[1], r["py"]), (pitch, r["pitch"]), (q[0], r["qx"]), (q[1], r["qy"])):
            worst = max(worst, abs(a - float(b)))
    assert worst < 1e-5
    assert [round(v, 2) for v in kin211.pitch_range(0.0)] == [45.70, -27.13]


def test_autocad_product_of_inertia_sign():
    row = [r for r in cadmass.read_massprops() if r["part"] == "MotorPad"][0]
    V, cx, cy = float(row["volume_mm3"]), float(row["cx"]), float(row["cy"])
    assert V * cx * cy > 0 and float(row["Pxy"]) < 0          # AutoCAD reports -int(xy) dV


def test_mass_properties_match_the_cad_mass_table():
    """The assembled mass properties equal the AutoCAD mass table (cad/cyclocopter_v21_1_mass.csv)."""
    rows = {r[0]: r[1] for r in csv.reader(open(cadmass.ROOT / "cad" / "cyclocopter_v21_1_mass.csv")) if len(r) >= 2}
    mm = cadmass.build()
    assert mm.total.m * 1000 == pytest.approx(float(rows["AUW_g"]), abs=0.15)
    assert mm.module_mass * 1000 == pytest.approx(float(rows["Cyclorotor_module_v21_1"]), abs=0.06)
    mod = {r[0]: r[1] for r in csv.reader(open(cadmass.ROOT / "cad" / "cyclorotor_v21_1_mass_breakdown.csv")) if len(r) >= 2}
    assert mm.rotor_mass * 1000 == pytest.approx(float(mod["ROTATING_g"]), abs=0.06)     # module CSV: rotating mass
    J = mm.J
    assert np.all(np.linalg.eigvalsh(J) > 0)
    assert J[0, 0] + J[1, 1] >= J[2, 2] - 1e-9            # triangle inequality of a real inertia tensor


def test_spin_senses_cancel_in_diagonal_pairs(p):
    s = p.spin
    assert np.allclose(s["FL"] + s["FR"] + s["AL"] + s["AR"], 0.0)
    assert np.allclose(s["FL"], s["AR"]) and np.allclose(s["FR"], s["AL"])


def test_hover_and_rated_points_reproduce_the_design_point(p):
    d = np.array([0.0, 0.0, 1.0])
    s = np.array([0.0, -1.0, 0.0])
    T, _, P, _ = M.rotor_aero(p.with_(ground_effect=False), p.w_rated, d, s, np.zeros(3), 5.0)
    assert T == pytest.approx(14.68, rel=1e-6)
    assert P == pytest.approx(347.6, rel=1e-6)
    I = (P / p.w_rated) / (p.Kt * p.belt_ratio * p.belt_eff) + p.I0
    assert I == pytest.approx(25.71, abs=0.01)               # design_point.json motor_phase_A_exact
    assert M.bus_power(p, p.w_rated, I) == pytest.approx(457.3, rel=1e-6)


def test_thrust_direction_follows_the_turntable_linearly(p):
    """EQ-VEC-001: rotating the eccentric by d rotates the thrust by d, magnitude unchanged."""
    for k in M.KEYS:
        R = p.R_mod[k]
        d0 = R @ np.array([math.cos(math.radians(10.0)), math.sin(math.radians(10.0)), 0.0])
        d1 = R @ np.array([math.cos(math.radians(40.0)), math.sin(math.radians(40.0)), 0.0])
        assert math.degrees(math.acos(np.clip(d0 @ d1, -1, 1))) == pytest.approx(30.0, abs=1e-9)
        assert abs(d0[1]) < 1e-12 and abs(d1[1]) < 1e-12     # all thrust lies in the body X-Z plane


def test_hover_turntable_angle_points_thrust_up(p):
    eps = M.hover_eps(p)
    for i, k in enumerate(M.KEYS):
        phi = math.radians(eps[i] + p.phi0_deg)
        d = p.R_mod[k] @ np.array([math.cos(phi), math.sin(phi), 0.0])
        assert np.allclose(d, [0.0, 0.0, 1.0], atol=1e-12)


def test_allocation_reproduces_the_wrench(p):
    c = Controller(p)
    rng = np.random.default_rng(3)
    for _ in range(20):
        b = np.array([rng.normal(0, 2), 36.4 + rng.normal(0, 2), rng.normal(0, 0.5), rng.normal(0, 0.5), rng.normal(0, 0.3)])
        f, T, s = c.allocate(*b)
        assert s == pytest.approx(1.0)
        assert np.allclose(c.A @ f.reshape(-1), b, atol=1e-9)


def test_takeoff_and_hover_hold_position(p):
    z0 = 0.2 + p.cg_cad[2]
    traj, _ = S.build_trajectory([0.0, 0.0, z0], [(4.0, [0.0, 0.0, 1.5], None, "takeoff"), (3.0, None, None, "hover")],
                                 t_ground=1.0, t_after=0.0)
    res = S.simulate(p, traj, 8.0)
    L = res.log
    k = -1
    cg_z = L["z"][k] + p.cg[2]
    assert abs(cg_z - 1.5) < 0.03
    assert abs(L["roll"][k]) < 0.5 and abs(L["pitch"][k]) < 0.5
    assert max(L[f"rpm{j}"].max() for j in range(1, 5)) < 2490.0 + 1.0


def test_coupled_thrust_curve_matches_the_design_point(p):
    """design_point.json / coupled_thrust.json: 10 N central at 2088.09 rpm (offset-speed coupling)."""
    T, _, _, _ = M.rotor_aero(p.with_(ground_effect=False), 2088.0885 * M.RPM, np.array([0.0, 0.0, 1.0]),
                              np.array([0.0, -1.0, 0.0]), np.zeros(3), 5.0)
    assert T == pytest.approx(10.0, abs=0.01)
    assert p.couple(p.w_rated) == pytest.approx(1.0)
