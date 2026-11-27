"""A2 runs for CAD v21.3 (27-11-2026): continue the converged F2ext run (2480 rpm, 12 revolutions, 0.5 deg x 12 it)
at a new speed, same mesh, same settings. The speed switch is done by cyclo_motion_switch.c (a copy of cyclo_motion.c
whose rotor angle stays continuous at the switch), compiled as libudf2 and hooked to the five zones.

  make_a2_runs.py --tag A2_2485 --rpm 2485 --steps 2160 --parts 3
  make_a2_runs.py --tag A2_smoke --rpm 2495 --steps 10 --parts 1          (check: pitch error 0, rotor +0.5 deg per step)

GUI equivalent of the inserted lines: User Defined > Functions > Compiled (libudf2, cyclo_motion_switch.c) > Build > Load;
Parameters (scheme variables cyclo/t-switch, cyclo/rpm2); Cell Zone Conditions > rotor, blade1-4 > Mesh Motion >
Zone Motion Function = ...::libudf2; Function Hooks > Execute at End = pitch_check::libudf2; Run Calculation > Time Step Size.
Nothing in F2ext is changed: make_parts.py copies its part03 case/data and libudf."""
import argparse
import math
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--rpm", type=float, required=True)
ap.add_argument("--steps", type=int, required=True)
ap.add_argument("--parts", type=int, required=True)
ap.add_argument("--src", default="F2ext", help="finished run to continue (28-11-2026: A_e14 for the 1 deg wind baseline)")
ap.add_argument("--deg", type=float, default=0.5)
ap.add_argument("--iters", type=int, default=12)
a = ap.parse_args()

SRC = HERE.parent / "parts" / a.src
last = max(int(p.name[4:6]) for p in SRC.glob("part[0-9][0-9].cas.h5"))
assert (SRC / ("part%02d.done" % last)).exists(), "%s part%02d is not finished" % (a.src, last)
row = [l for l in (SRC / ("forces_part%02d.out" % last)).read_text().splitlines() if l[:1].isdigit()][-1]
T_SWITCH = row.split()[1]         # flow time at the end of the source run (F2ext: 0.314516124, rotor 4320.000 deg)

subprocess.run([sys.executable, "-I", "-B", str(HERE / "make_parts.py"), "--tag", a.tag,
                "--restart", str(SRC / ("part%02d" % last)), "--libudf", str(SRC / "libudf"),
                "--rpm", repr(a.rpm), "--deg", repr(a.deg), "--iters", str(a.iters),
                "--steps", str(a.steps), "--parts", str(a.parts)], check=True)
out = HERE.parent / "parts" / a.tag
shutil.copy2(HERE.parent / "udf" / "cyclo_motion_switch.c", out)
dt = math.radians(a.deg) / (a.rpm * 2 * math.pi / 60)
print("continuing", a.src, "part%02d" % last, "from t =", T_SWITCH)
ins = ("; ---- A2 speed switch (see make_a2_runs.py) ----\n"
       '/define/user-defined/compiled-functions compile "libudf2" yes "cyclo_motion_switch.c" "" ""\n'
       '/define/user-defined/compiled-functions load "libudf2"\n'
       "(rp-var-define 'cyclo/t-switch %s 'real #f)\n"
       "(rp-var-define 'cyclo/rpm2 %r 'real #f)\n" % (T_SWITCH, float(a.rpm)))
ins += '/define/boundary-conditions/set/fluid rotor () mgrid-udf-zmotion-name "rotor_motion::libudf2" q\n'
for j in range(1, 5):
    ins += '/define/boundary-conditions/set/fluid blade%d () mgrid-udf-zmotion-name "blade%d_motion::libudf2" q\n' % (j, j)
ins += ('/define/user-defined/function-hooks/execute-at-end "pitch_check::libudf2" ""\n'
        "/solve/set/time-step %.6e\n" % dt)
j1 = out / "part01.jou"
txt = j1.read_text()
anchor = '/solve/report-files/edit cyclo-forces'
assert txt.count(anchor) == 1
j1.write_text(txt.replace(anchor, ins + anchor), encoding="ascii")
print("A2 run", out, "rpm", a.rpm, "dt %.6e s" % dt)
