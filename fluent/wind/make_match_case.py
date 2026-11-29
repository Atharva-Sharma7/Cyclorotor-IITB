"""29-11-2026: Fluent case matched to OpenFOAM OF-1 (cfd/og_2495_xw4p on cfd-xwind-v21_3), requested by Atharva,
approved by Akshat. Builds fluent/wind/4m (tag WIND4m_xw4p). Nothing in fluent/wind/4 changes.
Matched to OF-1: wind (+4, 0) m/s along +x (mesh cut for +x: cyclo2d_e14_wind.msh, the W3 mesh, 248194 cells as
OF-1's cells_gmsh); 2-revolution spin-up (OF ramp_revs 2); inlet/backflow turbulence k 0.123901, omega 918.076
(= intensity 7.185 % of 4 m/s and mu_t/mu 8.997 with nu 1.5e-5); initial field = wind, k, omega as OF-1.
Same as case 4: k-omega SST, 2495 rpm, 1 deg/step x 8 iterations, velocity inlet upwind half, 0 Pa outlet.
Length: 4680 steps = 13 rotor periods = 12 complete revolutions after the 2-rev spin-up, so both OF-1's time window
(periods 11-12) and the usual revolutions 11-12 are covered. 5 parts of 936 steps; 4 snapshots in the last revolution."""
import gzip
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FL = HERE.parent
PY = sys.executable
T_DEG = 11.47
CID, NAME, V, ANG = "4m", "xw4p_match", 4.0, 0.0
RPM, DEG, ITERS, STEPS, PARTS, RAMP = 2495, 1, 8, 4680, 5, 2
TU, VR = 7.185, 8.997                       # from OF-1 k 0.123901, omega 918.076 at 4 m/s
tag = "WIND4m_xw4p"
mesh = FL / "mesh" / "cyclo2d_e14_wind.msh"
meta = json.loads(mesh.with_suffix(".json").read_text())
hover = json.loads((FL / "mesh" / "cyclo2d_e14.json").read_text())
assert meta.get("wind_split") and meta.get("wind_angle") in (None, 0.0) and meta.get("ecc") == 0.014
for z in ("rotor", "blade1", "blade2", "blade3", "blade4"):          # rotor and blade cells must be the hover's
    assert meta["cells_per_zone"][z] == hover["cells_per_zone"][z], (z, meta["cells_per_zone"][z])
out = HERE / CID
assert not out.exists(), "%s exists; not overwritten" % out
subprocess.run([PY, "-I", "-B", str(FL / "journal" / "make_parts.py"), "--tag", tag, "--mesh", str(mesh),
                "--rpm", str(RPM), "--ramp", str(RAMP), "--deg", str(DEG), "--iters", str(ITERS),
                "--steps", str(STEPS), "--parts", str(PARTS), "--session", "99", "--wind", str(V)], check=True)
src = FL / "parts" / tag
shutil.copytree(src, out)
shutil.rmtree(src)                                  # the parts/ copy was only a staging folder made just now
with open(out / mesh.name, "rb") as fi, gzip.open(out / (mesh.name + ".gz"), "wb", compresslevel=9) as fo:
    shutil.copyfileobj(fi, fo)
# OF-1 turbulence on the inlet and on outlet backflow (OF: inletOutlet with the same k, omega)
p1 = out / "part01.jou"
j = p1.read_text()
old = "turb-intensity 1.0 turb-viscosity-ratio 10 q"
assert j.count(old) >= 2, j.count(old)
j = j.replace("vmag no 4.0 direction-0 no 1.000000000 direction-1 no 0.000000000 " + old,
              "vmag no 4.0 direction-0 no 1.000000000 direction-1 no 0.000000000 turb-intensity %g turb-viscosity-ratio %g q" % (TU, VR))
j = j.replace("/define/boundary-conditions/set/pressure-outlet outlet () " + old,
              "/define/boundary-conditions/set/pressure-outlet outlet () turb-intensity %g turb-viscosity-ratio %g q" % (TU, VR))
assert j.count("turb-intensity %g" % TU) == 2, "inlet/outlet turbulence lines not found"
j = j.replace("; GUI: Boundary Conditions > inlet (velocity-inlet",
              "; MATCHED TO OpenFOAM OF-1: Tu %g %% and mu_t/mu %g give OF-1's k 0.1239 and omega 918 at 4 m/s\n"
              "; GUI: Boundary Conditions > inlet (velocity-inlet" % (TU, VR), 1)
p1.write_text(j, encoding="ascii")
# 4 flow snapshots in the last revolution (as make_wind_case.py)
lastj = out / ("part%02d.jou" % PARTS)
jt = lastj.read_text()
n_last = STEPS // PARTS
old = "/solve/dual-time-iterate %d %d\n" % (n_last, ITERS)
assert jt.count(old) == 1 and n_last > 360
new = "/solve/dual-time-iterate %d %d\n" % (n_last - 360, ITERS)
for k in range(1, 5):
    new += ("/solve/dual-time-iterate 90 %d\n"
            "; GUI: File > Write > Case & Data (flow snapshot %d of 4 in the last revolution, for the contour pictures)\n"
            '/file/write-case-data "snap%d.cas.h5"\n' % (ITERS, k, k))
lastj.write_text(jt.replace(old, new), encoding="ascii")
d = (math.cos(math.radians(ANG)), math.sin(math.radians(ANG)))
tdir = (math.cos(math.radians(T_DEG)), math.sin(math.radians(T_DEG)))
ndir = (-tdir[1], tdir[0])
info = dict(case=CID, name=NAME, meaning="T4 matched to OpenFOAM OF-1 (xw4p): wind +x, ramp 2, OF turbulence",
            wind_m_s=V, wind_angle_deg_from_x=ANG, wind_vector_m_s=[V * d[0], V * d[1]],
            along_t_m_s=round(V * (d[0] * tdir[0] + d[1] * tdir[1]), 4),
            along_n_m_s=round(V * (d[0] * ndir[0] + d[1] * ndir[1]), 4),
            rpm=RPM, deg_per_step=DEG, iters=ITERS, steps=STEPS, ramp_revs=RAMP, inlet_Tu_pct=TU, inlet_visc_ratio=VR,
            revs_averaged="11-12", mesh=mesh.name)
(out / "case.json").write_text(json.dumps(info, indent=1))
print("built", out, "tag", tag)
