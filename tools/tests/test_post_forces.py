"""Regression tests for the CFD power post-processing (audit 2026-11-22, causes C01 and H06).

Input power of the prescribed-motion rotor (CFD_methodology.md, "Required outputs", item 2):
    P = -sum_b [ F_b . v_pivot,b + M_p,b * (Omega + d theta/dt) ]
The forces functionObject writes blade moments about a FIXED point, so they must be moved to the moving pivot.
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.cyclo import vectoring  # noqa: E402  (independent kinematics for the expected values)

POST = ROOT / "tools" / "cfd" / "post_forces.py"
RESULTS = ROOT / "cfd" / "results"
R, SPAN3D, SPAN2D = 0.110, 0.250, 0.001
SCALE = SPAN3D / SPAN2D
RPM = 2284.0
OMEGA = RPM * 2 * math.pi / 60
PERIOD = 2 * math.pi / OMEGA
NSTEP = 180             # samples per revolution
M0, Q = 0.12, 0.001     # blade couple about the moving pivot: M0 - Q * theta_dot [N m, 250 mm span]
FX, FY = 2.0, 0.25      # constant force on each blade through its pivot [N, 250 mm span]


def run(script, *args, ok=True):
    p = subprocess.run([sys.executable, "-B", str(script), *map(str, args)], capture_output=True, text=True)
    if ok:
        assert p.returncode == 0, p.stderr
    return p


def number(pattern, text):
    m = re.search(pattern + r"\s*([-+]?\d+(?:\.\d+)?)", text)
    assert m, f"{pattern!r} not found in:\n{text}"
    return float(m.group(1))


def per_rev(text):
    return [float(v) for v in re.search(r"mean \|F\| per revolution:(.*)", text).group(1).split(",")]


def synthetic_rows(revs, ramp=0.0, force=1.0):
    n = int(revs * NSTEP)
    t = np.linspace(0.0, revs * PERIOD, n + 1)
    Tr = ramp * PERIOD
    if ramp:
        in_ramp = t < Tr
        ang = np.where(in_ramp, 0.5 * OMEGA * (t - Tr / math.pi * np.sin(math.pi * t / Tr)),
                       0.5 * OMEGA * Tr + OMEGA * (t - Tr))
        om = np.where(in_ramp, 0.5 * OMEGA * (1 - np.cos(math.pi * t / Tr)), OMEGA)
    else:
        ang, om = OMEGA * t, np.full_like(t, OMEGA)
    h = 1e-6
    blades, mz_total = {}, np.zeros_like(t)
    for j in range(4):
        az = j * math.pi / 2 - ang
        dth = (vectoring.pitch(az + h) - vectoring.pitch(az - h)) / (2 * h)
        Mp = (M0 - Q * (-om * dth)) / SCALE
        fx, fy = np.full_like(t, FX * force / SCALE), np.full_like(t, FY * force / SCALE)
        px, py = R * np.cos(az), R * np.sin(az)
        c = (R * round(math.cos(j * math.pi / 2)), R * round(math.sin(j * math.pi / 2)))
        Mc = Mp + (px - c[0]) * fy - (py - c[1]) * fx           # moment about the fixed CofR
        blades["forces_blade%d" % (j + 1)] = (c, fx, fy, Mc)
        mz_total += Mp + px * fy - py * fx
    blades["forces_total"] = ((0.0, 0.0), np.full_like(t, 4 * FX * force / SCALE),
                              np.full_like(t, 4 * FY * force / SCALE), mz_total)
    return t, blades


def write_forces(case, t, data, start="0", keep=None, fname="forces.dat", factor=1.0):
    keep = np.ones_like(t, bool) if keep is None else keep
    for name, ((cx, cy), fx, fy, mz) in data.items():
        d = case / "postProcessing" / name / start
        d.mkdir(parents=True, exist_ok=True)
        out = ["# Forces", "# CofR          : (%.8e %.8e 0.00000000e+00)" % (cx, cy),
               "# Time          forces(pressure viscous)\tmoments(pressure viscous)"]
        for ti, a, b, m in zip(t[keep], fx[keep] * factor, fy[keep] * factor, mz[keep] * factor):
            out.append("%.10g\t((%.10e %.10e 0) (0 0 0)) ((0 0 %.10e) (0 0 0))" % (ti, a, b, m))
        (d / fname).write_text("\n".join(out) + "\n")


def write_meta(case, revs, ramp=0.0, ecc_mm=14.0, cells=248194):
    pitch0 = [float(np.degrees(vectoring.pitch(np.array([j * math.pi / 2])))[0]) for j in range(4)]
    case.mkdir(parents=True, exist_ok=True)
    (case / "case_meta.txt").write_text(
        f"ramp_revs = {ramp}\necc_mm = {ecc_mm}\nrod_mm = 115.08\nrpm = {RPM}\nomega = {OMEGA!r}\n"
        f"period = {PERIOD!r}\nrevs = {revs}\nspan = {SPAN2D}\ncells_gmsh = {cells}\npitch0_deg = {pitch0}\n")


def make_case(case, revs=6, ramp=0.0, force=1.0, cells=248194):
    write_meta(case, revs, ramp, cells=cells)
    t, data = synthetic_rows(revs, ramp, force)
    write_forces(case, t, data)
    return case


def expected_power():
    az = np.linspace(0, 2 * math.pi, 3600, endpoint=False)
    h = 1e-6
    dth = (vectoring.pitch(az + h) - vectoring.pitch(az - h)) / (2 * h)
    orbital = 4 * M0 * OMEGA
    return orbital, 4 * Q * OMEGA ** 2 * float(np.mean(dth ** 2))


@pytest.mark.parametrize("ramp", [0.0, 2.0])
def test_power_includes_the_work_of_pitching_the_blades(tmp_path, ramp):
    out = run(POST, make_case(tmp_path / "case", revs=6, ramp=ramp)).stdout
    orbital, pitching = expected_power()
    assert number("aero power", out) == pytest.approx(orbital + pitching, abs=0.3)


@pytest.mark.parametrize("case,thrust,power", [
    ("cyclo2d_og_prod", 13.01, 209.95),
    ("cyclo2d_og_1880", 8.66, 115.09),
    ("cyclo2d_nobl", 8.40, 112.75),
    ("cyclo2d_e15", 9.59, 151.46),
    ("cyclo2d_e16", 9.49, 169.60),
])
def test_archived_cases_give_input_power_and_unchanged_thrust(case, thrust, power):
    out = run(POST, RESULTS / case).stdout
    assert number("thrust T =", out) == thrust
    assert number("aero power", out) == pytest.approx(power, abs=0.15)


def test_last_revolution_is_listed_when_end_time_is_rounded_just_below_it(tmp_path):
    case = tmp_path / "case"
    write_meta(case, 6)
    t, data = synthetic_rows(6)
    t = t.copy()
    t[-1] -= 2e-11                      # what endTime with 10 significant digits does
    write_forces(case, t, data)
    assert len(per_rev(run(POST, case).stdout)) == 6


def test_restart_supersedes_what_the_killed_segment_wrote_after_the_checkpoint(tmp_path):
    case = tmp_path / "case"
    write_meta(case, 6)
    t, data = synthetic_rows(6)
    cut = 4.5 * PERIOD
    write_forces(case, t, data, keep=t < cut)
    stale = (t >= cut) & (t < 5.5 * PERIOD)
    for name in data:                   # stale tail of the killed run, at times the restart does not repeat
        f = case / "postProcessing" / name / "0" / "forces.dat"
        bad = ["%.10g\t((9 9 0) (0 0 0)) ((0 0 9) (0 0 0))" % (ti + 0.3 * PERIOD / NSTEP) for ti in t[stale]]
        f.write_text(f.read_text() + "\n".join(bad) + "\n")
    write_forces(case, t, data, start="%.10g" % cut, keep=t >= cut)
    out = run(POST, case).stdout
    assert number("thrust T =", out) == pytest.approx(math.hypot(4 * FX, 4 * FY), abs=0.01)


def test_restart_file_with_a_time_suffix_is_read(tmp_path):
    case = tmp_path / "case"
    write_meta(case, 6)
    t, data = synthetic_rows(6)
    write_forces(case, t, data, keep=t < 3 * PERIOD)
    write_forces(case, t, data, keep=t >= 3 * PERIOD, fname="forces_0.dat")
    assert number("simulated", run(POST, case).stdout) == pytest.approx(6.0, abs=0.01)


def test_half_written_last_line_of_a_running_case_is_ignored(tmp_path):
    case = make_case(tmp_path / "case")
    f = case / "postProcessing" / "forces_total" / "0" / "forces.dat"
    f.write_text(f.read_text() + "%.10g\t((9 9 0) (0 0 0)) ((0 0 9) (0 0 0" % (6.01 * PERIOD))
    assert number("simulated", run(POST, case).stdout) == pytest.approx(6.0, abs=0.001)


def test_a_running_case_is_cut_at_the_time_every_force_file_has_reached(tmp_path):
    case = make_case(tmp_path / "case")
    f = case / "postProcessing" / "forces_blade3" / "0" / "forces.dat"
    f.write_text("\n".join(f.read_text().splitlines()[:-NSTEP // 2]) + "\n")
    assert number("simulated", run(POST, case).stdout) == pytest.approx(5.5, abs=0.01)


def test_metadata_that_does_not_match_the_prescribed_pitch_is_refused(tmp_path):
    case = make_case(tmp_path / "case")
    f = case / "case_meta.txt"
    f.write_text(f.read_text().replace("ecc_mm = 14.0", "ecc_mm = 15.0"))
    p = run(POST, case, ok=False)
    assert p.returncode != 0 and "pitch0_deg" in p.stderr


def test_missing_blade_forces_are_an_error_not_an_orbital_only_power(tmp_path):
    case = make_case(tmp_path / "case")
    shutil.rmtree(case / "postProcessing" / "forces_blade2")
    p = run(POST, case, ok=False)
    assert p.returncode != 0 and "forces_blade2" in p.stderr


def test_csv_history_carries_the_input_power(tmp_path):
    csv = tmp_path / "history.csv"
    run(POST, make_case(tmp_path / "case"), "--csv", csv)
    d = np.genfromtxt(csv, delimiter=",", names=True)
    assert "P_W" in d.dtype.names
    orbital, pitching = expected_power()
    assert np.mean(d["P_W"][-2 * NSTEP:]) == pytest.approx(orbital + pitching, abs=0.5)


@pytest.fixture(scope="module")
def analysed(tmp_path_factory):
    root = tmp_path_factory.mktemp("project")
    here = root / "cfd" / "results" / "cyclo2d_og_prod"
    here.mkdir(parents=True)
    shutil.copy(RESULTS / "cyclo2d_og_prod" / "analyse_v18.py", here)
    skip = shutil.ignore_patterns("__pycache__")
    shutil.copytree(ROOT / "tools" / "cfd", root / "tools" / "cfd", ignore=skip)
    shutil.copytree(ROOT / "tools" / "cyclo", root / "tools" / "cyclo", ignore=skip)
    make_case(here, revs=12)
    medium = make_case(root / "cfd" / "results" / "cyclo2d_og_medium", revs=8, force=1.1, cells=446224)
    run(here / "analyse_v18.py", "--medium", medium, "--b0", root / "none")
    return json.loads((here / "summary_v18.json").read_text())


def test_analysis_per_revolution_power_is_the_input_power(analysed):
    orbital, pitching = expected_power()
    p = analysed["coarse"]["per_rev_P"]
    assert len(p) == 12 and p[-1] == pytest.approx(orbital + pitching, abs=0.5)


def test_shorter_medium_run_does_not_replace_the_converged_baseline(analysed):
    assert analysed["band"]["source"] == "coarse"
    assert analysed["band"]["T2D"] == pytest.approx(analysed["coarse"]["T"])


def test_uncertainty_on_the_coarse_baseline_uses_the_coarse_grid_index(analysed):
    r, ea = analysed["gci"]["r"], analysed["gci"]["T"]["e_a"]
    coarse_index = 3.0 * ea * r ** 2 / (r ** 2 - 1)
    stat = analysed["coarse"]["U_stat_T"]
    assert analysed["band"]["U_num_T"] == pytest.approx(math.hypot(coarse_index, stat), rel=1e-6)


@pytest.mark.skipif(not (ROOT / "cfd" / "rerun" / "audit_1880.py").exists(),
                    reason="cfd/rerun is not in this folder (submission subset)")
def test_audit_1880_prints_the_input_power():
    out = run(ROOT / "cfd" / "rerun" / "audit_1880.py").stdout
    powers = [float(x) for x in re.findall(r"revs \d+-\d+: T [\d.]+ P ([\d.]+)", out)]
    assert any(abs(p - 209.95) < 0.2 for p in powers) and any(abs(p - 115.09) < 0.2 for p in powers), powers
