"""Layered-solid model of the CFRP/Rohacell sandwich side plates (CAD v20 frame stiffening study).

Why: beam models of the plate arms use a solid section, which ignores the soft Rohacell core in transverse
shear (and an orthotropic smeared section then gets torsion wrong).  This model meshes the real plate
outline as skin / core / skin layers of 15-node wedges (C3D15), so bending, twisting and core shear are all
represented.
Geometry (CAD v19): hub disc r 24, three 20 mm arms to the standoff bosses at r 180 (90/210/330 deg),
boss discs r 8; upper plate also has the motor pad (disc r 25 at r 75.9 / 30 deg) joined by a web of
width pad_w.  Cartridge bore r 14.1 (the cartridge passes through and is bonded, flanges to r 23).
BCs: boss nodes (r <= 4 about each standoff) fixed, all layers (bolted to the vehicle through the standoff).
Loads (separate steps, OP=NEW):
  T1  tilt moment M = 10 N m about x on the cartridge-bond nodes (bore wall + flange annulus r <= 23,
      top and bottom faces), as normal forces f_i = M y_i / sum y_j^2      -> hub tilt stiffness K_x
  T2  same about y                                                       -> K_y
  T3  (upper only) motor belt load: 130 N in -x (towards the shaft) applied 52.5 mm above the plate mid-plane at the
      motor: in-plane force + moment M = 130 x 52.5 on the pad nodes r <= 20  -> pad tilt and in-plane shift
Usage (module): stiffness(core, tf, pad_w, upper=True) -> dict
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import template_fea as tf  # noqa: E402

RUNS = HERE / "runs" / "plates"
RUNS.mkdir(parents=True, exist_ok=True)
R_SO, ANGS, MOT_R, MOT_A = 180.0, (90.0, 210.0, 330.0), 75.9, 30.0
E_SKIN, NU_SKIN = 50000.0, 0.30            # QI woven CFRP (FEA v16 table)
G_CORE = 19.0                              # Rohacell 51 IG-F shear modulus [HYP]
E_CORE, NU_CORE = 52.0, 0.37               # E = 2 G (1 + nu)


def build_mesh(core, tfs, pad_w, upper, size=4.0):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    parts = [occ.addDisk(0, 0, 0, 24, 24)]
    for a in ANGS:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        r = occ.addRectangle(0, -10, 0, R_SO, 20)
        occ.rotate([(2, r)], 0, 0, 0, 0, 0, 1, math.radians(a))
        parts.append(r)
        parts.append(occ.addDisk(R_SO * c, R_SO * s, 0, 8, 8))
    if upper:
        mx, my = MOT_R * math.cos(math.radians(MOT_A)), MOT_R * math.sin(math.radians(MOT_A))
        w = occ.addRectangle(0, -pad_w / 2, 0, MOT_R, pad_w)
        occ.rotate([(2, w)], 0, 0, 0, 0, 0, 1, math.radians(MOT_A))
        parts += [w, occ.addDisk(mx, my, 0, 25, 25)]
    plate, _ = occ.fuse([(2, parts[0])], [(2, p) for p in parts[1:]])
    bore = occ.addDisk(0, 0, 0, 14.1, 14.1)
    plate, _ = occ.cut(plate, [(2, bore)])
    occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size); gmsh.option.setNumber("Mesh.MeshSizeMin", size / 3)
    h = [tfs, tfs + core, 2 * tfs + core]
    tot = h[-1]
    vols = []
    for d, t in plate:
        out = occ.extrude([(d, t)], 0, 0, tot, numElements=[1, 3, 1], heights=[h[0] / tot, h[1] / tot, 1.0],
                          recombine=True)
        vols += [o[1] for o in out if o[0] == 3]
    occ.synchronize()
    gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2] - tot / 2) for i, t in enumerate(nt)}   # mid-plane z = 0
    # classify prisms by layer from the centroid height
    blocks, en, _ = tf.gmsh_solid_elements(gmsh, {"EPLATE": vols})
    gmsh.finalize()
    skin, coreE, stiff = [], [], []
    mx, my = MOT_R * math.cos(math.radians(MOT_A)), MOT_R * math.sin(math.radians(MOT_A))
    for e, n in en.items():
        xc, yc, zc = np.mean([N[i] for i in n[:6]], 0)
        # bonded cartridge flanges + potted core (r <= 23) and the motor base footprint (r <= 19) are stiff
        if math.hypot(xc, yc) <= 23.0 or (upper and math.hypot(xc - mx, yc - my) <= 19.0):
            stiff.append(e)
        else:
            (coreE if abs(zc) < core / 2 else skin).append(e)
    return N, en, skin, coreE, stiff, tot


def stiffness(core, tfs=0.5, pad_w=30.0, upper=True, tag=""):
    N, en, skinE, coreE, stiffE, tot = build_mesh(core, tfs, pad_w, upper)
    job = "plate_%s_c%g_t%g_w%g%s" % ("U" if upper else "L", core, tfs, pad_w, tag)
    L = ["*HEADING\n%s" % job, "*NODE"] + ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()]
    for nm, ids in (("ESKIN", skinE), ("ECORE", coreE), ("ESTIFF", stiffE)):
        L.append("*ELEMENT,TYPE=C3D15,ELSET=%s" % nm)
        for e in ids:
            n = en[e]
            L.append("%d," % e + ",".join(map(str, n[:10])) + ",")
            L.append(",".join(map(str, n[10:])))
    L += ["*MATERIAL,NAME=SKIN\n*ELASTIC\n%g,%g\n*DENSITY\n1.55e-9" % (E_SKIN, NU_SKIN),
          "*SOLID SECTION,ELSET=ESKIN,MATERIAL=SKIN",
          "*MATERIAL,NAME=CORE\n*ELASTIC\n%g,%g\n*DENSITY\n5.2e-11" % (E_CORE, NU_CORE),
          "*SOLID SECTION,ELSET=ECORE,MATERIAL=CORE",
          "*MATERIAL,NAME=ALU\n*ELASTIC\n70000,0.33\n*DENSITY\n2.7e-9", "*SOLID SECTION,ELSET=ESTIFF,MATERIAL=ALU"]
    fix = []
    for a in ANGS:
        cx, cy = R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a))
        fix += [i for i, (x, y, z) in N.items() if math.hypot(x - cx, y - cy) <= 4.0]
    bond = [i for i, (x, y, z) in N.items() if math.hypot(x, y) <= 23.0 and
            (abs(math.hypot(x, y) - 14.1) < 0.05 or abs(abs(z) - tot / 2) < 1e-6)]
    L += [tf.nset("NFIX", fix), tf.nset("NBOND", bond), "*BOUNDARY\nNFIX,1,3"]
    M = 10000.0     # N mm
    steps = []
    for axis in ("x", "y"):
        L.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
        arm = np.array([N[i][1] if axis == "x" else N[i][0] for i in bond])
        s2 = float((arm ** 2).sum())
        for i, a in zip(bond, arm):
            L.append("%d,3,%.6e" % (i, (M if axis == "x" else -M) * a / s2))
        L.append("*NODE PRINT,NSET=NBOND\nU\n*END STEP")
        steps.append(axis)
    pad = []
    if upper:
        mx, my = MOT_R * math.cos(math.radians(MOT_A)), MOT_R * math.sin(math.radians(MOT_A))
        pad = [i for i, (x, y, z) in N.items() if math.hypot(x - mx, y - my) <= 20.0 and abs(abs(z) - tot / 2) < 1e-6]
        L.append(tf.nset("NPAD", pad))
        L.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
        Fb, hb = 130.0, 52.5
        arm = np.array([N[i][0] - mx for i in pad]); s2 = float((arm ** 2).sum())
        for i, a in zip(pad, arm):
            L.append("%d,1,%.6e\n%d,3,%.6e" % (i, -Fb / len(pad), i, -Fb * hb * a / s2))   # moment of -x force at height hb
        L.append("*NODE PRINT,NSET=NPAD\nU\n*END STEP")
    L.append("*STEP\n*FREQUENCY\n4\n*END STEP")
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    tf.RUNS = RUNS
    tf.run_ccx(job)
    # parse node prints per step
    res, cur, setn = [], None, None
    for line in (RUNS / (job + ".dat")).read_text(errors="replace").splitlines():
        s = line.strip()
        if s.lower().startswith("e i g e n"):
            break
        if s.lower().startswith("displacements"):
            cur = {}; res.append(cur); continue
        p = s.split()
        if cur is not None and len(p) == 4 and p[0].isdigit():
            cur[int(p[0])] = tuple(map(float, p[1:]))
    out = dict(job=job, core=core, tf=tfs, pad_w=pad_w, upper=upper, thickness=tot, n_nodes=len(N))
    for k, axis in enumerate(steps):
        d = res[k]
        ids = list(d)
        X = np.array([[N[i][0], N[i][1], 1.0] for i in ids]); w = np.array([d[i][2] for i in ids])
        a, b, c0 = np.linalg.lstsq(X, w, rcond=None)[0]
        tilt = abs(b) if axis == "x" else abs(a)
        out["K_%s" % axis] = M / tilt / 1000.0          # N m / rad
    if upper:
        d = res[2]; ids = list(d)
        mx, my = MOT_R * math.cos(math.radians(MOT_A)), MOT_R * math.sin(math.radians(MOT_A))
        X = np.array([[N[i][0] - mx, N[i][1] - my, 1.0] for i in ids]); w = np.array([d[i][2] for i in ids])
        a, b, c0 = np.linalg.lstsq(X, w, rcond=None)[0]
        ux = np.mean([d[i][0] for i in ids])
        out["pad_tilt_rad"] = float(a)
        out["motor_lean_mm"] = abs(ux - a * 52.5)        # pulley shift along x at 52.5 mm above the mid-plane
    # mass (g): skins 1.55 g/cc, core 52 kg/m^3
    vol = {"ESKIN": 0.0, "ECORE": 0.0}
    for nm, ids in (("ESKIN", skinE), ("ECORE", coreE)):
        for e in ids:
            p = [np.array(N[i]) for i in en[e][:6]]
            vol[nm] += 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) * abs(p[3][2] - p[0][2])
    out["mass_g"] = vol["ESKIN"] * 1.55e-3 + vol["ECORE"] * 52e-6
    return out


if __name__ == "__main__":
    import json
    res = []
    for core, tfs in ((5, 0.5), (10, 0.5), (14, 0.3), (20, 0.3), (28, 0.3), (20, 0.5)):
        for pw in (30.0,):
            r = stiffness(core, tfs, pw, True)
            res.append(r); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    for core in (5, 8):
        r = stiffness(core, 0.5, 0, False); res.append(r)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    (RUNS / "plates.json").write_text(json.dumps(res, indent=1))
