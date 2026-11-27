"""Make a self-contained, resumable run folder: fluent\\parts\\<TAG>.

The run is cut into parts. Each part is its own Fluent session that reads the previous part's case+data, marches,
saves and exits. RUN.cmd skips finished parts, so double-clicking it again resumes. A file named STOP in the folder
(STOP_AFTER_THIS_PART.cmd makes one) stops the run when the current part has saved.
The folder can be copied to any Windows PC with Ansys Fluent 2026 R1 (Student is enough).

New run:    make_parts.py --tag A_e14 --mesh ..\\mesh\\X.msh --ecc 0.014 --steps 4500 --parts 5
Extension:  make_parts.py --tag F2ext --restart ..\\case\\F2_end --libudf ..\\case\\libudf --steps 2160 --parts 3 --iters 12
"""
import argparse
import json
import math
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--mesh")
ap.add_argument("--restart", help="case/data path without .cas.h5 / .dat.h5")
ap.add_argument("--libudf", help="compiled library to copy (extension only)")
ap.add_argument("--rpm", type=float, default=2480)
ap.add_argument("--ramp", type=float, default=1)
ap.add_argument("--deg", type=float, default=1)
ap.add_argument("--ecc", type=float, default=0.014)
ap.add_argument("--iters", type=int, default=8)
ap.add_argument("--steps", type=int, required=True)
ap.add_argument("--parts", type=int, required=True)
ap.add_argument("--session", type=int, default=4, help="parts per sitting, then pause for a break (4 parts = about 3.5 h)")
ap.add_argument("--wind", type=float, default=0.0,
                help="crosswind speed (m/s) along +x (27-11-2026). Needs a --wind mesh (inlet/outlet zones); "
                     "inlet checked on the test mesh: 15.84 kg/s per m for 3 m/s (04_check_wind_inlet / 05_try_C)")
a = ap.parse_args()
assert bool(a.mesh) != bool(a.restart), "give either --mesh or --restart"

out = HERE.parent / "parts" / a.tag
assert not list(out.glob("*.done")), "%s already has finished parts; use another tag" % out
out.mkdir(parents=True, exist_ok=True)

om = a.rpm * 2 * math.pi / 60
k0 = 1.5 * (0.01 * om * 0.110) ** 2
chord = 0.070
if a.mesh:
    chord = json.loads(Path(a.mesh).resolve().with_suffix(".json").read_text())["C"]   # length scale 1 % chord
om0 = math.sqrt(k0) / (0.09 ** 0.25 * 0.01 * chord)

if a.mesh:
    mesh = Path(a.mesh).resolve()
    meta = json.loads(mesh.with_suffix(".json").read_text())
    # a mesh built for another e starts every blade at the wrong angle
    assert abs(meta["ecc"] - a.ecc) < 1e-9, "mesh was built for e = %g, run wants %g" % (meta["ecc"], a.ecc)
    shutil.copy2(mesh, out / mesh.name)
    shutil.copy2(mesh.with_suffix(".json"), out / mesh.with_suffix(".json").name)
    nb = int(meta["N"])
    udf = (HERE.parent / "udf" / "cyclo_motion.c").read_text()
    if nb == 4:
        shutil.copy2(HERE.parent / "udf" / "cyclo_motion.c", out)          # baseline: byte-identical copy
    else:
        # Stage C (23-11-2026): blade count from the mesh; one explicit DEFINE per extra blade (Fluent scans the text)
        assert "#define NB 4\n" in udf and "/* Kinematic check" in udf
        extra = "".join("DEFINE_ZONE_MOTION(blade%d_motion, omega, axis, origin, velocity, time, dtime)\n{\n"
                        "    blade_motion(%d, omega, axis, origin, velocity, time, dtime);\n}\n\n" % (j, j - 1)
                        for j in range(5, nb + 1))
        udf = udf.replace("#define NB 4\n", "#define NB %d\n" % nb).replace("/* Kinematic check", extra + "/* Kinematic check")
        (out / "cyclo_motion.c").write_text(udf, encoding="ascii")
    setup = (HERE / "setup_template.jou").read_text().split("; ---- Run ---")[0]
    # blade 1's wall zone id, read from the mesh (26 for 4 blades; it moves when zones are added)
    wall_id = next(int(l[5:].split()[0]) for l in mesh.read_text().splitlines()[-80:]
                   if l.startswith("(45 (") and l.endswith(" wall blade1-wall)())"))
    assert "(rp-var-define 'cyclo/b1wall-id 26. 'real #f)" in setup
    setup = setup.replace("'cyclo/b1wall-id 26.", "'cyclo/b1wall-id %d." % wall_id)
    if nb != 4:
        lines = setup.split("\n")
        b4 = [l for l in lines if "blade4_motion" in l or l.startswith("/solve/report-definitions/add ") and "-b4 " in l]
        assert len(b4) == 4, b4
        add = {l: [l.replace("blade4", "blade%d" % j).replace("-b4 ", "-b%d " % j) for j in range(5, nb + 1)] for l in b4}
        setup = "\n".join(sum(([l] + add.get(l, []) for l in lines), []))
        walls = " ".join("blade%d-wall" % j for j in range(5, nb + 1))
        cols = " ".join("fx-b%d fy-b%d mz-b%d" % (j, j, j) for j in range(5, nb + 1))
        assert setup.count("blade4-wall shaft ()") == 3 and setup.count("mz-b4 fx-tot") == 1
        setup = setup.replace("blade4-wall shaft ()", "blade4-wall %s shaft ()" % walls).replace("mz-b4 fx-tot", "mz-b4 %s fx-tot" % cols)
    out_line = "/define/boundary-conditions/set/pressure-outlet outer () turb-intensity @TU@ turb-viscosity-ratio 10 q"
    assert bool(meta.get("wind_split")) == (a.wind > 0), "use a --wind mesh exactly when --wind > 0"
    if a.wind > 0:
        # wind direction from the mesh (28-11-2026): the inlet half circle was cut for this angle (make_mesh_fluent.py
        # --wind_angle); W3's older mesh has no wind_angle and was cut for +x (0 deg)
        wa = meta.get("wind_angle")
        wa = 0.0 if wa is None else float(wa)
        dx, dy = math.cos(math.radians(wa)), math.sin(math.radians(wa))
        assert setup.count(out_line) == 1 and setup.count("/solve/initialize/initialize-flow") == 1
        setup = setup.replace(out_line, (
            "; GUI: Boundary Conditions > inlet (velocity-inlet, upwind half): Magnitude and Direction, %g m/s, "
            "direction (%.6f, %.6f) = %.2f deg from +x\n"
            "/define/boundary-conditions/set/velocity-inlet inlet () velocity-spec\n\n"
            "vmag no %r direction-0 no %.9f direction-1 no %.9f turb-intensity @TU@ turb-viscosity-ratio 10 q\n"
            "; GUI: Boundary Conditions > outlet (pressure-outlet, downwind half): 0 Pa gauge\n"
            "/define/boundary-conditions/set/pressure-outlet outlet () turb-intensity @TU@ turb-viscosity-ratio 10 q"
        ) % (a.wind, dx, dy, wa, float(a.wind), dx, dy))
        setup = setup.replace("/solve/initialize/initialize-flow", (
            "; GUI: Initialization > Standard: velocity = wind vector (the wind already blowing at t = 0)\n"
            "/solve/initialize/set-defaults/x-velocity %.9f\n/solve/initialize/set-defaults/y-velocity %.9f\n"
            "/solve/initialize/initialize-flow") % (a.wind * dx, a.wind * dy))
    for k, v in {"../mesh/@MESH@": mesh.name, '"@TAG@.trn"': '"part01.trn"', "cyclo_forces_@TAG@.out": "forces_part01.out",
                 "@TAG@": a.tag, "@RPM@": repr(float(a.rpm)), "@RAMP@": repr(float(a.ramp)), "@ECC@": repr(float(a.ecc)),
                 "@DT@": "%.6e" % (math.radians(a.deg) / om), "@K0@": "%.5f" % k0, "@OM0@": "%.1f" % om0,
                 "@TU@": "1.0", "@OMODE@": "2."}.items():
        setup = setup.replace(k, v)
else:
    for ext in (".cas.h5", ".dat.h5"):
        shutil.copy2(Path(a.restart + ext), out / ("start" + ext))
    shutil.copytree(a.libudf, out / "libudf", dirs_exist_ok=True)

size = [a.steps // a.parts + (1 if i < a.steps % a.parts else 0) for i in range(a.parts)]
for i, n in enumerate(size, start=1):
    if i == 1 and a.mesh:
        head = setup
    else:
        prev = "start" if i == 1 else "part%02d" % (i - 1)
        head = ('/file/set-batch-options no yes yes no\n'
                '/file/start-transcript "part%02d.trn"\n'
                '; GUI: File > Read > Case & Data, then Run Calculation > Calculate\n'
                '/file/read-case-data "%s.cas.h5"\n'
                '/solve/report-files/edit cyclo-forces file-name "forces_part%02d.out" q\n' % (i, prev, i))
    body = ('; fixed number of iterations per step: a restart rescales residuals, so do not stop on them\n'
            '/solve/monitors/residual/convergence-criteria 1e-12 1e-12 1e-12 1e-12 1e-12\n'
            '/file/auto-save/data-frequency 0\n'
            '/solve/dual-time-iterate %d %d\n'
            '/file/write-case-data "part%02d.cas.h5"\n'
            '(display (string-append "PART-%02d-" "COMPLETE"))\n'
            '/file/stop-transcript\n'
            '/exit yes\n' % (n, a.iters, i, i))
    (out / ("part%02d.jou" % i)).write_text(head + body, encoding="ascii")

cmd = ['@echo off',
       'rem %s: %d parts. Double-click to start or resume.' % (a.tag, a.parts),
       'cd /d "%~dp0"',
       'title CFD %s - do not close' % a.tag,
       'set "FL=%AWP_ROOT261%\\fluent\\ntbin\\win64\\fluent.exe"',
       'if not exist "%FL%" goto nofluent',
       'if exist STOP del STOP',
       'set /a RAN=0']
for i, n in enumerate(size, start=1):
    p = "part%02d" % i
    cmd += [':%s' % p,
            'if exist %s.done goto end_%s' % (p, p),
            'if exist STOP goto stopped',
            'if exist %s.trn move /y %s.trn aborted_%s.trn >nul' % (p, p, p),
            'if exist forces_%s.out move /y forces_%s.out aborted_forces_%s.out >nul' % (p, p, p),
            '>>STATUS.txt echo %%date%% %%time%% started %s of %d' % (p, a.parts),
            'echo Running %s of %d (%d time steps). Keep the PC plugged in and awake.' % (p, a.parts, n),
            '"%%FL%%" 2ddp -g -t4 -wait -i %s.jou >%s.log 2>&1' % (p, p),
            'findstr /c:"PART-%02d-COMPLETE" %s.trn >nul 2>&1 || goto failed' % (i, p),
            '>%s.done echo done' % p,
            '>>STATUS.txt echo %%date%% %%time%% finished %s of %d' % (p, a.parts),
            'set /a RAN+=1']
    if i < a.parts:
        cmd += ['if %%RAN%% GEQ %d goto break' % a.session]
    cmd += [':end_%s' % p]
cmd += ['>>STATUS.txt echo %date% %time% RUN COMPLETE',
        'echo RUN COMPLETE. Copy this whole folder back to the main laptop.',
        'goto finish',
        ':stopped',
        '>>STATUS.txt echo %date% %time% stopped on request',
        'echo Stopped safely. Double-click RUN.cmd again to resume.',
        'goto finish',
        ':break',
        '>>STATUS.txt echo %date% %time% paused for a break',
        'echo Saved and paused for a break. Double-click RUN.cmd when you want to continue.',
        'goto finish',
        ':failed',
        '>>STATUS.txt echo %date% %time% FAILED - see the newest log',
        'echo FAILED. Do not work around security blocks. Send back STATUS.txt and the newest .log file.',
        'goto finish',
        ':nofluent',
        'echo Ansys Fluent 2026 R1 was not found on this PC (AWP_ROOT261 is not set).',
        ':finish',
        'if /i not "%~1"=="auto" pause']
(out / "RUN.cmd").write_text("\n".join(cmd) + "\n", encoding="ascii")
(out / "STOP_AFTER_THIS_PART.cmd").write_text(
    '@echo off\ncd /d "%~dp0"\n>STOP echo stop\necho The run will stop when the current part has saved (up to about 1 hour).\npause\n',
    encoding="ascii")
(out / "run_info.json").write_text(json.dumps(dict(vars(a), part_steps=size, chord=chord), indent=1))
left = [p.name for p in out.glob("part*.jou") if "@TAG@" in p.read_text() or "@MESH@" in p.read_text()]
assert not left, "unfilled tokens in %s" % left
print("made", out, size)
