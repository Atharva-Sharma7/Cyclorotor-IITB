"""Builds fluent/tests/udf_kin_test.c with gcc and checks that the UDF's step-by-step zone motion
puts every blade exactly where the four-bar kinematics (fluent/tools/kin.py) says, over 10 revs.
Run: python fluent/tests/test_udf_kinematics.py"""
import math, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tools"))
import kin
exe = Path(tempfile.gettempdir()) / "udf_kin_test"
subprocess.run(["gcc", "-O2", "-Wall", "-o", str(exe), str(HERE / "udf_kin_test.c"), "-lm"], check=True)
w = 2480 * 2 * math.pi / 60; tr = 2 * 2 * math.pi / w
worst_pos = worst_ang = 0.0
rows = 0
for ln in subprocess.run([str(exe), "0.25", "10"], capture_output=True, text=True, check=True).stdout.split("\n"):
    if not ln: continue
    rows += 1
    t, j, x, y, a = ln.split(); t = float(t); j = int(j)
    th = kin.rotor_angle(t, w, tr)
    psi = j * math.pi / 2 - th
    worst_pos = max(worst_pos, math.hypot(float(x) - kin.R * math.cos(psi), float(y) - kin.R * math.sin(psi)))
    worst_ang = max(worst_ang, abs(kin.wrap(float(a) - kin.alpha(psi))))
print("max pivot position error %.3e m, max chord angle error %.3e deg" % (worst_pos, math.degrees(worst_ang)))
print("checked", rows, "blade positions (every 15 deg, 10 revs)")
assert rows == 4 * 240 and worst_pos < 1e-9 and math.degrees(worst_ang) < 1e-6
print("PASS")
