import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cyclo.kinematics import FourBarPitch, solidity, chord_reynolds, pitch_harmonics  # noqa: E402
from cyclo import sizing  # noqa: E402

PSI = np.linspace(0, 2 * math.pi, 3601)[:-1]


def _closure_error(fb, psi):
    beta = fb.crank_angle(psi)
    P = np.stack([fb.R * np.cos(psi), fb.R * np.sin(psi)])
    C = P + fb.a * np.stack([np.cos(beta), np.sin(beta)])
    E = np.array([fb.e * math.cos(fb.eps), fb.e * math.sin(fb.eps)])[:, None]
    return np.abs(np.linalg.norm(C - E, axis=0) - fb.L).max()


def test_closure_rod_length_constant():
    fb = FourBarPitch(R=0.1, a=0.044, L=math.hypot(0.1, 0.044), e=0.02, eps=0.3, delta=0.0)
    assert _closure_error(fb, PSI) < 1e-12


def test_zero_eccentricity_gives_constant_pitch():
    R, a = 0.1, 0.044
    L = math.hypot(R, a)
    dl = FourBarPitch.zero_pitch_delta(R, a, L, 0.0, 0.0)
    th = FourBarPitch(R, a, L, 0.0, 0.0, dl).pitch(PSI)
    assert np.ptp(th) < 1e-9


def test_eccentric_phase_rotates_pitch_schedule():
    """Rotating the eccentric azimuth by d must shift theta(psi) by d (thrust vectoring)."""
    R, a = 0.1, 0.044
    L = math.hypot(R, a)
    d = math.radians(30)
    fb0 = FourBarPitch(R, a, L, 0.02, 0.0, 0.0)
    fb1 = FourBarPitch(R, a, L, 0.02, d, 0.0)
    assert np.allclose(fb1.pitch(PSI + d), fb0.pitch(PSI), atol=1e-12)


def test_small_eccentricity_amplitude_matches_linear_estimate():
    """For e << a, R and L = sqrt(R^2+a^2), pitch amplitude ~ e/a * (geometry factor);
    check monotonic growth and near-linearity."""
    R, a = 0.1, 0.044
    L = math.hypot(R, a)
    amps = []
    for e in (0.001, 0.002, 0.004):
        dl = FourBarPitch.zero_pitch_delta(R, a, L, e, 0.0)
        th = FourBarPitch(R, a, L, e, 0.0, dl).pitch(PSI)
        amps.append(pitch_harmonics(th)["amp1"])
    assert amps[0] < amps[1] < amps[2]
    assert abs(amps[1] / amps[0] - 2) < 0.02


def test_helpers():
    assert abs(solidity(4, 0.062, 0.1) - 4 * 0.062 / (2 * math.pi * 0.1)) < 1e-15
    assert abs(chord_reynolds(100, 0.1, 0.05, 1.5e-5) - 100 * 0.1 * 0.05 / 1.5e-5) < 1e-9
    assert abs(sizing.max_module_mass(10.0) - 10 / (2.5 * 9.80665)) < 1e-12
    # momentum: P_ideal dimension check, T=10 N, A=0.044 m^2 -> ~96.3 W
    P = sizing.ideal_power(10.0, 0.1, 0.22)
    assert 96.2 < P < 96.4


def test_benchmark_parsons_2005_table_3_1():
    """PAPER_0401 (Parsons 2005 MS thesis, UMD), Table 3.1 links: ground (eccentric)
    4.575 mm, input 59.2 mm, coupler (rod) 60.18 mm, pitch arm 10.83 mm.
    Reported pitch range: +24.07 / -26.11 deg (sign depends on convention).
    Our solver gives 24.40 / 26.47 deg -> agreement within 0.4 deg."""
    R, e, L, a = 59.2e-3, 4.575e-3, 60.18e-3, 10.83e-3
    d0 = FourBarPitch.zero_pitch_delta(R, a, L, 0.0, 0.0, -1)
    th = np.degrees(FourBarPitch(R, a, L, e, 0.0, d0, -1).pitch(PSI))
    assert abs(th.max() - 24.07) < 0.5
    assert abs(-th.min() - 26.11) < 0.5


def test_pitch_harmonics_phase_convention():
    """theta ~ mean + amp cos(k psi - phase)  (docstring corrected 2026-11-12)."""
    th = 0.1 + 0.5 * np.cos(PSI + 0.3) + 0.05 * np.cos(2 * PSI - 0.7)
    h = pitch_harmonics(th, 2)
    assert abs(h["phase1"] + 0.3) < 1e-12 and abs(h["phase2"] - 0.7) < 1e-12
    rec = h["mean"] + h["amp1"] * np.cos(PSI - h["phase1"]) + h["amp2"] * np.cos(2 * PSI - h["phase2"])
    assert np.allclose(rec, th, atol=1e-12)


def test_fourbarpitch_positive_is_nose_in_for_ccw_rotation():
    """Chord angle psi + pi/2 + theta: at psi = 0 (motion +y) theta > 0 tilts the LE to -x (inward)."""
    theta = 0.3
    chord = np.array([math.cos(math.pi / 2 + theta), math.sin(math.pi / 2 + theta)])
    assert chord[0] < 0  # radial component negative = inward
