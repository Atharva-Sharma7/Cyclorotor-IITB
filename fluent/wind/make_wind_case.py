"""Fluent wind study, CycloDrone-M2 CAD v21.3 (28-11-2026). Builds one self-contained run folder per case:
fluent/wind/<ID>/  (mesh, UDF, journals partNN.jou, RUN.cmd). Copy the folder to any Windows PC with Ansys Fluent
2026 R1 (Student is enough) and double-click RUN.cmd; it resumes if stopped.

  python make_wind_case.py 3          # one case
  python make_wind_case.py all        # cases 1-8

Everything is the hover set-up (same mesh cells, UDF, k-omega SST, 1 deg/step x 8 iterations, 12 revolutions after a
1-revolution spin-up, 2495 rpm, e 14 mm). Only the outer boundary changes: the far circle (r 2.2 m = 20 R) is split
into an upwind half (velocity inlet, wind vector) and a downwind half (pressure outlet, 0 Pa); Tu 1 %, mu_t/mu 10 as
in hover. Wind directions come from the thrust axis t of the hover run (AXES.md), never from words.
Why a folder per case and not one journal: each wind direction needs the inlet half circle cut at its own angle, so the
mesh differs (only the 4 far-boundary points move). The generated part01.jou is the case's run_wind journal.
Case 0 (hover baseline, 1 deg/step) is ../journal/make_a2_runs.py --src A_e14 (continues the converged hover run)."""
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
T_DEG = 11.47           # thrust axis t, deg from +x, from A_e14 (hover, 1 deg/step): (Fx, Fy) = (15.080, 3.059) N
CASES = {  # ID: (name, wind speed m/s, angle of the wind vector from +x in deg, meaning)
    "1": ("H2", 2.0, T_DEG + 180.0, "headwind: air moves against the thrust, -V t"),
    "2": ("H4", 4.0, T_DEG + 180.0, "headwind: -V t"),
    "3": ("T2", 2.0, T_DEG, "tailwind: air moves along the thrust, into the wake, +V t"),
    "4": ("T4", 4.0, T_DEG, "tailwind: +V t"),
    "5": ("C+4", 4.0, T_DEG + 90.0, "crosswind +: +V n, n = t turned +90 deg"),
    "6": ("C-4", 4.0, T_DEG - 90.0, "crosswind -: -V n"),
    "7": ("O+45", 4.0, T_DEG + 180.0 - 45.0, "oblique: V(-cos45 t + sin45 n)"),
    "8": ("O-45", 4.0, T_DEG + 180.0 + 45.0, "oblique: V(-cos45 t - sin45 n)"),
}
RPM, DEG, ITERS, STEPS, PARTS, RAMP = 2495, 1, 8, 4500, 5, 1      # as A_e14 / W3: 4500 steps = 1 spin-up + 12 revs


def build(cid):
    name, v, ang, what = CASES[cid]
    ang = ang % 360.0
    tag = "WIND%s_%s" % (cid, name.replace("+", "p").replace("-", "m"))
    mesh = FL / "mesh" / ("cyclo2d_e14_wind_a%06.2f.msh" % ang)
    if not mesh.exists():
        subprocess.run([PY, "-I", "-B", str(FL / "mesh" / "make_mesh_fluent.py"), str(mesh), "--level", "coarse",
                        "--ecc", "0.014", "--wind_angle", "%.2f" % ang], check=True, cwd=str(FL / "mesh"))
    meta = json.loads(mesh.with_suffix(".json").read_text())
    hover = json.loads((FL / "mesh" / "cyclo2d_e14.json").read_text())
    for z in ("rotor", "blade1", "blade2", "blade3", "blade4"):            # rotor and blade cells must be the hover's
        assert meta["cells_per_zone"][z] == hover["cells_per_zone"][z], (z, meta["cells_per_zone"][z])
    subprocess.run([PY, "-I", "-B", str(FL / "journal" / "make_parts.py"), "--tag", tag, "--mesh", str(mesh),
                    "--rpm", str(RPM), "--ramp", str(RAMP), "--deg", str(DEG), "--iters", str(ITERS),
                    "--steps", str(STEPS), "--parts", str(PARTS), "--session", "99", "--wind", str(v)], check=True)
    src = FL / "parts" / tag
    out = HERE / cid
    if out.exists():
        assert not list(out.glob("*.done")), "%s has finished parts; not overwritten" % out
    shutil.copytree(src, out, dirs_exist_ok=True)
    shutil.rmtree(src)                                  # the parts/ copy was only a staging folder made just now
    with open(out / mesh.name, "rb") as fi, gzip.open(out / (mesh.name + ".gz"), "wb", compresslevel=9) as fo:
        shutil.copyfileobj(fi, fo)                      # git keeps the .gz; RUN.cmd unpacks it if the .msh is missing
    # 4 flow snapshots in the last revolution (90, 180, 270, 360 deg) for the contour pictures, drawn afterwards
    lastj = out / ("part%02d.jou" % PARTS)
    jt = lastj.read_text()
    n_last = STEPS // PARTS
    old = "/solve/dual-time-iterate %d %d\n" % (n_last, ITERS)
    assert jt.count(old) == 1 and n_last > 360
    new = "/solve/dual-time-iterate %d %d\n" % (n_last - 360, ITERS)
    for k in range(1, 5):
        new += ("/solve/dual-time-iterate 90 %d\n"
                "; GUI: File > Write > Case & Data (flow snapshot %d of 4 in the last revolution, for the contour pictures;\n"
                ";      the case is saved too so the sliding blades are at the snapshot's position)\n"
                '/file/write-case-data "snap%d.cas.h5"\n' % (ITERS, k, k))
    lastj.write_text(jt.replace(old, new), encoding="ascii")
    cmd = (out / "RUN.cmd").read_text().splitlines()
    i = cmd.index('cd /d "%~dp0"') + 1
    cmd.insert(i, 'if not exist "%s" powershell -NoProfile -Command "$i=[IO.File]::OpenRead(\'%s.gz\');'
                  '$g=New-Object IO.Compression.GZipStream($i,[IO.Compression.CompressionMode]::Decompress);'
                  '$o=[IO.File]::Create(\'%s\');$g.CopyTo($o);$o.Close();$g.Close()"' % (mesh.name, mesh.name, mesh.name))
    (out / "RUN.cmd").write_text("\n".join(cmd) + "\n", encoding="ascii")
    d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    tdir = (math.cos(math.radians(T_DEG)), math.sin(math.radians(T_DEG)))
    ndir = (-tdir[1], tdir[0])
    info = dict(case=cid, name=name, meaning=what, wind_m_s=v, wind_angle_deg_from_x=round(ang, 2),
                wind_vector_m_s=[round(v * d[0], 4), round(v * d[1], 4)],
                along_t_m_s=round(v * (d[0] * tdir[0] + d[1] * tdir[1]), 4),
                along_n_m_s=round(v * (d[0] * ndir[0] + d[1] * ndir[1]), 4),
                rpm=RPM, deg_per_step=DEG, iters=ITERS, steps=STEPS, revs_averaged="11-12", mesh=mesh.name)
    (out / "case.json").write_text(json.dumps(info, indent=1))
    print("case %s %s: %s, wind %.1f m/s at %.2f deg -> %s" % (cid, name, what, v, ang, out))


ids = list(CASES) if sys.argv[1:] == ["all"] else sys.argv[1:]
for c in ids:
    build(c)
