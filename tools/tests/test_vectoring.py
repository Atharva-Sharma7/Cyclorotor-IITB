import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cyclo import vectoring as v  # noqa: E402

G = v.GEOM
AZ = v.az_grid(1440)


# ----------------------------------------------------------------- kinematics vs CAD / CFD
def test_reproduces_cad_pitch_range():
    """c18:pitch-range at v18 returns (45.70 -27.13) (cad_v18_report.md section 3, check 3)."""
    top, bot = v.pitch_range_deg(G)
    assert round(top, 2) == 45.70 and round(bot, 2) == -27.13


def test_matches_independent_lisp_port():
    assert np.abs(v.pitch(AZ) - v.pitch_lisp(AZ)).max() < 1e-12


@pytest.mark.parametrize("e_mm, top, bot", [(12, 38.51, -22.44), (13, 41.99, -24.77),
                                            (15, 49.72, -29.51), (16, 54.13, -31.92)])
def test_reproduces_cad_eccentricity_table(e_mm, top, bot):
    """cad_v17_report.md item 5 (rods fixed at 115.08 mm)."""
    t, b = v.pitch_range_deg(G.with_(e=e_mm * 1e-3))
    assert abs(t - top) < 0.006 and abs(b - bot) < 0.006


@pytest.mark.parametrize("case", ["B0", "E15", "E16"])
def test_reproduces_cfd_schedules(case):
    d = v.CFD_2D[case]
    t, b = v.pitch_range_deg(G.with_(e=d["e"], L=d["L"]))
    assert abs(t - d["top"]) < 0.1 and abs(b - d["bot"]) < 0.1


def test_closure_exact():
    assert v.closure_error(AZ, G) < 1e-12


def test_four_blades_share_one_schedule_90_deg_apart():
    r = np.linspace(0, 2 * math.pi, 37)
    th = v.blade_pitches(r, G)
    for j in range(4):
        assert np.allclose(th[j], v.pitch(r + j * math.pi / 2, G), atol=1e-12)


def test_eccentric_rotation_rotates_schedule():
    d = math.radians(40)
    assert np.allclose(v.pitch(AZ + d, G.with_(eps=d)), v.pitch(AZ, G), atol=1e-12)


def test_closure_limits_are_sharp():
    lo, hi = v.closure_L_limits(G)
    assert v.closes(G.with_(L=lo + 1e-5)) and v.closes(G.with_(L=hi - 1e-5))
    assert not v.closes(G.with_(L=lo - 1e-4)) and not v.closes(G.with_(L=hi + 1e-4))
    em = v.closure_e_limit(G)
    assert v.closes(G.with_(e=em - 1e-5)) and not v.closes(G.with_(e=em + 1e-4))


def test_spectral_derivatives_match_finite_difference():
    th = v.pitch(AZ, G)
    d1, d2 = v.spectral_derivatives(th)
    h = 1e-5
    fd1 = (v.pitch(AZ + h, G) - v.pitch(AZ - h, G)) / (2 * h)
    fd2 = (v.pitch(AZ + h, G) - 2 * th + v.pitch(AZ - h, G)) / h ** 2
    assert np.abs(d1 - fd1).max() < 1e-6
    assert np.abs(d2 - fd2).max() / np.abs(fd2).max() < 1e-3


def test_rod_moment_arm_by_virtual_work():
    """arm = a (c x u)_z must equal -d|C-E|/d(phi) for a blade rotation about its pivot."""
    th, phi, P, chat, C, E, u = v._points(AZ, G)
    arm = G.a * (chat[0] * u[1] - chat[1] * u[0])
    h = 1e-7
    Cp = P + G.a * np.stack([np.cos(phi + h), np.sin(phi + h)])
    Cm = P + G.a * np.stack([np.cos(phi - h), np.sin(phi - h)])
    dL = (np.linalg.norm(Cp - E, axis=0) - np.linalg.norm(Cm - E, axis=0)) / (2 * h)
    assert np.allclose(arm, -dL, atol=1e-8)


def test_transmission_angle_range():
    mu = np.degrees(v.transmission_angle(AZ, G))
    assert 70 < mu.min() < 80 and 140 < mu.max() < 148


# ----------------------------------------------------------------- mass / loads
def test_naca0015_section_area():
    A, xc, _ = v.naca00_section(0.15)
    assert abs(A - 0.685 * 0.15) < 0.002 and 0.40 < xc < 0.43


def test_cg_offset_load_cancels_on_pin_and_no_mean_torque_without_aero_moment():
    L = v.link_loads(G, 2290, v.PitchInertia(0.03, 0.005, 0.0), aero=False)
    # 4 blades: the steady rod pushes from a CG offset nearly cancel on the pin (residual
    # ~1.7 N rotating vector, zero mean) while each rod carries ~30 N
    assert np.abs(L["F_pin"]).max() < 3.0 and np.abs(L["F_pin"].mean(axis=1)).max() < 1e-6
    assert np.abs(L["T_rod"]).max() > 20.0
    assert abs(L["tau_tt"].mean()) < 1e-9
    L = v.link_loads(G, 2290, v.pitching_assembly(G, balanced=True), aero=False)
    assert abs(L["tau_tt"].mean()) < 1e-9          # inertial loads are conservative


def test_loads_scale_with_rpm_squared():
    I = v.pitching_assembly(G)
    a = v.link_loads(G, 1000, I, aero=False)["T_rod"]
    b = v.link_loads(G, 2000, I, aero=False)["T_rod"]
    assert np.allclose(b, 4 * a, rtol=1e-9, atol=1e-12)


# ----------------------------------------------------------------- vectoring (LOM-1)
def test_lom1_thrust_follows_eccentric_one_to_one():
    m = v.vectoring_map([0, 45, 90, 200], G, rpm=1880)
    T, off = m[:, 1], m[:, 3]
    assert np.ptp(T) / T.mean() < 5e-3
    assert np.ptp(off) < 0.5


def test_lom1_thrust_points_along_eccentric_like_cfd():
    """Sign check of the mirror mapping: CFD B0 puts the thrust within 1 deg of the eccentric;
    LOM-1 must be on the same side of the rotor (a sign error would give ~180 deg)."""
    assert abs(v.cfd_phi_deg("B0")) < 1.0
    for c in v.CALIBRATIONS:
        assert abs(v.lom1(G, 1880, c)["offset_deg"]) < 30


def test_eps_for_thrust_inverts_map():
    off = v.lom1(G, 1880)["offset_deg"]
    eps = v.eps_for_thrust(90.0, off)
    o = v.lom1(G.with_(eps=math.radians(eps)), 1880)
    assert abs(((o["phi_deg"] - 90.0) + 180) % 360 - 180) < 0.5


def test_actuator_requirements():
    r = v.actuator_requirements(30.0, 0.2, 0.2, 2.0)
    assert r["tt_travel_deg"] == 60 and r["servo_travel_deg"] == 120 and r["fits_servo"]
    assert abs(v.gear_ratio(G) - 4.5) < 1e-12


# ----------------------------------------------------------------- converged LOM-1
def test_lom1_solve_matches_hover_where_hover_converges():
    from cyclo.aero import Rotor, hover, sinusoid
    rot = Rotor(4, 0.0762, 0.033, 0.15875, sinusoid(40), v.CALIBRATIONS["optimistic"], e_span=1.0)
    a, b = hover(rot, 1800), v.lom1_solve(rot, 1800)
    assert abs(a["T"] - b["T"]) < 1e-4 and abs(a["P_shaft"] - b["P_shaft"]) < 1e-3


def test_lom1_converges_on_v18_where_hover_does_not():
    o = v.lom1(G, 1880)
    assert o["residual"] < 1e-6
    assert o["hover_residual"] > 1.0      # documents the aero.hover limit cycle (report section 5.1)


def test_lom1_magnitude_brackets_2d_cfd():
    """B0 2D CFD 8.40 N must lie inside the two-calibration LOM-1 band (+/- 2 %)."""
    t = [v.lom1(G, 1880, c)["T"] for c in v.CALIBRATIONS]
    assert min(t) * 0.98 <= 8.40 <= max(t) * 1.02


def test_eq_dyn_001_against_newton_euler():
    """EQ-DYN-001 (M_rod = I_p theta_dd + m x_cg Omega^2 R cos theta, no aero) checked against an
    independent Newton-Euler evaluation: CG acceleration by finite differences of the CG path in
    the inertial frame, moment about the moving pivot = I_cg phi_dd + m (r_cg - P) x a_cg."""
    I = v.pitching_assembly(G)                       # x_cg ~ 5 mm aft
    rpm = 2290.0; om = rpm * 2 * math.pi / 60
    L = v.link_loads(G, rpm, I, aero=False, n=720)
    I_cg = I.I_p - I.m * I.x_cg ** 2
    dt = 1e-6
    def state(t, az0):
        az = az0 - om * t                            # clockwise
        th = v.pitch(np.array([az]))[0]
        phi = az - math.pi / 2 + th
        P = G.R * np.array([math.cos(az), math.sin(az)])
        return P, phi, P - I.x_cg * np.array([math.cos(phi), math.sin(phi)])
    for k in range(0, 720, 45):
        az0 = L["az"][k]
        (P, phi0, c0), (_, phim, cm), (_, phip, cp) = state(0, az0), state(-dt, az0), state(dt, az0)
        a_cg = (cp - 2 * c0 + cm) / dt ** 2
        dphi = np.unwrap([phim, phi0, phip])
        phi_dd = (dphi[2] - 2 * dphi[1] + dphi[0]) / dt ** 2
        r = c0 - P
        M = I_cg * phi_dd + I.m * (r[0] * a_cg[1] - r[1] * a_cg[0])
        assert abs(M - L["M_rod"][k]) < 2e-3 * max(1.0, abs(L["M_rod"]).max())


CATALOG = Path(__file__).resolve().parents[2] / "docs" / "research" / "equation_catalog.md"


@pytest.mark.skipif(not CATALOG.exists(), reason="docs/research/equation_catalog.md is not in this folder (submission subset)")
def test_equation_catalog_lists_vectoring_equations():
    cat = CATALOG.read_text(encoding="utf-8")
    for eq, fn in (("EQ-VEC-001", "vectoring_map"), ("EQ-DYN-001", "link_loads")):
        row = next(l for l in cat.splitlines() if l.startswith(f"| {eq} "))
        assert f"vectoring.{fn}" in row and callable(getattr(v, fn))
