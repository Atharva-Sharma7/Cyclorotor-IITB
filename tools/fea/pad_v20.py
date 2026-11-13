"""CAD v20 motor-pad check: layered solid of the upper side plate with the 11 mm motor pad.

Geometry (cyclorotor_v20.lsp c20:motor-pad / c20:build-fixed): upper plate 0.5/5/0.5 (6 mm) = hub disc r 24 + three
20 mm arms to r 180 + boss discs r 8; the motor pad (0.5/10/0.5, 11 mm, from the plate bottom) replaces the plate
over a 46 mm-wide strip from r = PAD_R0 (26) to the motor centre (r 75.9, 30 deg) plus a dia-46 disc under the motor.
Plate and pad are extruded from one conformal 2D mesh with layer interfaces at z = 0, 0.5, 5.5, 6 (+ 10.5, 11 in the pad),
so they share nodes on the joint.  Pad material by height: skin z < 0.5 or z > 10.5, core otherwise (the plate top
skin ends at the pad edge).  Stiff regions: cartridge flange + potting r <= 23 (Al), motor base r <= 16 (Al).
BCs: standoff bosses (r <= 4) fixed; the hub disc (r <= 23) fixed - the struts brace the cartridge (frame compliance
0.008 mm/N), so the pad is the compliant element.
Load: belt pull F (130 N slot case, 100 N rated) towards the shaft, at the pulley centre LEVER mm above the pad
mid-plane, applied on the motor-base nodes (top face) as an in-plane force + couple.
Outputs: pad tilt (rad, deg), pulley lean (mm), max skin / core stress.
Usage: python tools/fea/pad_v20.py [pad_w pad_core pad_skin]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import template_fea as tf  # noqa: E402
from parse_dat import parse  # noqa: E402

RUNS = HERE / "runs" / "plates"
R_SO, ANGS, MOT_R, MOT_A = 180.0, (90.0, 210.0, 330.0), 75.9, 30.0
LEVER = 50.0      # mm, pulley centre (z 330.5) above the pad mid-plane (plate bottom 275 + 5.5)


def run(pad_w=46.0, pad_core=10.0, pad_skin=0.5, pad_r0=26.0, F=130.0, size=3.0, root_s=0.0, asbuilt=False, motor_lug_w=10.0, full_flange=False, motor_lug_len=23.0):
    """root_s > 0: pad core within s <= root_s along the motor arm is a dense insert (Rohacell 200 WF class:
    E 350, G 150 MPa, shear strength 3.5 MPa, 205 kg/m^3) [HYP class values]."""
    import gmsh
    tp = 2 * pad_skin + pad_core
    mx, my = MOT_R * math.cos(math.radians(MOT_A)), MOT_R * math.sin(math.radians(MOT_A))
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    parts = [occ.addDisk(0, 0, 0, 24, 24)]
    for a in ANGS:
        r = occ.addRectangle(0, -10, 0, R_SO, 20); occ.rotate([(2, r)], 0, 0, 0, 0, 0, 1, math.radians(a)); parts.append(r)
        parts.append(occ.addDisk(R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a)), 0, 8, 8))
    arm = occ.addRectangle(0, -10, 0, MOT_R, 20); occ.rotate([(2, arm)], 0, 0, 0, 0, 0, 1, math.radians(MOT_A)); parts.append(arm)
    plate, _ = occ.fuse([(2, parts[0])], [(2, p) for p in parts[1:]])
    rect = occ.addRectangle(pad_r0, -pad_w / 2, 0, MOT_R - pad_r0, pad_w)
    occ.rotate([(2, rect)], 0, 0, 0, 0, 0, 1, math.radians(MOT_A))
    pad, _ = occ.fuse([(2, rect)], [(2, occ.addDisk(mx, my, 0, pad_w / 2, pad_w / 2))])
    bore = occ.addDisk(0, 0, 0, 14.1, 14.1)
    plate, _ = occ.cut(plate, [(2, bore)])
    if pad_r0 < 24.0:     # pad root inside the hub: cut the cartridge bore out of the pad as well
        pad, _ = occ.cut(pad, [(2, occ.addDisk(0, 0, 0, 14.1, 14.1))])
    out, mp = occ.fragment(plate, pad)
    occ.synchronize()
    # classify 2D pieces: inside the pad footprint or not
    pad_tags = set(t for d, t in sum(mp[len(plate):], []))
    gmsh.option.setNumber("Mesh.MeshSizeMax", size); gmsh.option.setNumber("Mesh.MeshSizeMin", size / 3)
    vols = {"P": [], "D": []}
    for d, t in out:
        if t in pad_tags:
            hs = [pad_skin, 5.5, 6.0, tp - pad_skin, tp]
            ex = occ.extrude([(d, t)], 0, 0, tp, numElements=[1, 2, 1, 2, 1], heights=[h / tp for h in hs], recombine=True)
            vols["D"] += [o[1] for o in ex if o[0] == 3]
        else:
            ex = occ.extrude([(d, t)], 0, 0, 6.0, numElements=[1, 2, 1], heights=[0.5 / 6, 5.5 / 6, 1.0], recombine=True)
            vols["P"] += [o[1] for o in ex if o[0] == 3]
    occ.synchronize()
    gmsh.option.setNumber("Mesh.ElementOrder", 2); gmsh.option.setNumber("Mesh.SecondOrderIncomplete", 1)
    gmsh.model.mesh.generate(3)
    gmsh.model.mesh.removeDuplicateNodes()
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
    blocks, en, eset = tf.gmsh_solid_elements(gmsh, {"EP": vols["P"], "ED": vols["D"]})
    gmsh.finalize()
    groups = {"ESKIN": [], "ECORE": [], "EPSKIN": [], "EPCORE": [], "EPROOT": [], "ESTIFF": [], "ELUG": []}

    def in_lug(x, y):
        # CAD v20.1 Al cartridge lugs, 10 mm wide to r 23, at the plate arms (90/210/330) and the motor angle (30)
        for a in (30.0,) + ANGS:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            s_, n_ = x * ca + y * sa, -x * sa + y * ca
            if full_flange and math.hypot(x, y) <= 23.0:
                return True
            if 0 < s_ <= (motor_lug_len if a == 30.0 else 23.0) and abs(n_) <= (motor_lug_w / 2 if a == 30.0 else 5.0):
                return True
        return False

    for e, n in en.items():
        x, y, z = np.mean([N[i] for i in n[:6]], 0)
        if asbuilt:
            # skins under a 2 mm Al lug: equivalent layer modulus (0.5 x 50 GPa + 2 x 70 GPa) / 0.5 mm
            top_or_bottom = z < 0.5 or (eset[e] == "EP" and z > 5.5) or (eset[e] == "ED" and z > tp - pad_skin)
            if math.hypot(x - mx, y - my) <= 16.0:
                groups["ESTIFF"].append(e); continue
            if top_or_bottom and in_lug(x, y):
                groups["ELUG"].append(e); continue
        elif math.hypot(x, y) <= 23.0 or math.hypot(x - mx, y - my) <= 16.0:
            groups["ESTIFF"].append(e)
        if groups["ESTIFF"] and groups["ESTIFF"][-1] == e:
            continue
        if eset[e] == "EP":
            groups["ESKIN" if (z < 0.5 or z > 5.5) else "ECORE"].append(e)
        else:
            sarm = x * math.cos(math.radians(MOT_A)) + y * math.sin(math.radians(MOT_A))
            if z < pad_skin or z > tp - pad_skin:
                groups["EPSKIN"].append(e)
            else:
                groups["EPROOT" if sarm <= root_s else "EPCORE"].append(e)
    job = "pad_v20_w%g_c%g_s%g_F%g_r%g_root%g%s" % (pad_w, pad_core, pad_skin, F, pad_r0, root_s, ("_asbuilt_lug%gx%g%s" % (motor_lug_w, motor_lug_len, "_ff" if full_flange else "")) if asbuilt else "")
    L = ["*HEADING\n%s" % job, "*NODE"] + ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()]
    for nm, ids in groups.items():
        if not ids:
            continue
        L.append("*ELEMENT,TYPE=C3D15,ELSET=%s" % nm)
        for e in ids:
            n = en[e]
            L.append("%d," % e + ",".join(map(str, n[:10])) + ","); L.append(",".join(map(str, n[10:])))
    L.append("*ELSET,ELSET=EALL\n" + ",".join(k for k, v in groups.items() if v))
    L += ["*MATERIAL,NAME=SKIN\n*ELASTIC\n50000,0.3", "*MATERIAL,NAME=CORE\n*ELASTIC\n52,0.37",
          "*MATERIAL,NAME=DENSE\n*ELASTIC\n350,0.17", "*MATERIAL,NAME=ALU\n*ELASTIC\n70000,0.33",
          "*MATERIAL,NAME=LUGSKIN\n*ELASTIC\n330000,0.33"]
    for nm, m in (("ESKIN", "SKIN"), ("EPSKIN", "SKIN"), ("ECORE", "CORE"), ("EPCORE", "CORE"), ("EPROOT", "DENSE"),
                  ("ESTIFF", "ALU"), ("ELUG", "LUGSKIN")):
        if groups[nm]:
            L.append("*SOLID SECTION,ELSET=%s,MATERIAL=%s" % (nm, m))
    if asbuilt:   # cartridge bonded over the full depth of the bore, braced by the struts: bore wall held
        fix = [i for i, (x, y, z) in N.items() if abs(math.hypot(x, y) - 14.1) < 0.05]
        # the lug pairs are part of the Al cartridge (braced by the struts): their skin-contact faces are held too
        lugn = {k for e in groups["ELUG"] for k in en[e]}
        fix += [i for i in lugn if abs(N[i][2]) < 1e-6 or abs(N[i][2] - 6.0) < 1e-6 or abs(N[i][2] - tp) < 1e-6]
    else:
        fix = [i for i, (x, y, z) in N.items() if math.hypot(x, y) <= 23.0]
    for a in ANGS:
        cx, cy = R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a))
        fix += [i for i, (x, y, z) in N.items() if math.hypot(x - cx, y - cy) <= 4.0]
    base = [i for i, (x, y, z) in N.items() if math.hypot(x - mx, y - my) <= 16.0 and abs(z - tp) < 1e-6]
    L += [tf.nset("NFIX", fix), tf.nset("NBASE", base), "*BOUNDARY\nNFIX,1,3", "*STEP\n*STATIC\n*CLOAD"]
    zmid = tp / 2
    ux, uy = -math.cos(math.radians(MOT_A)), -math.sin(math.radians(MOT_A))     # towards the shaft
    arm_ = np.array([(N[i][0] - mx) * ux + (N[i][1] - my) * uy for i in base]); s2 = float((arm_ ** 2).sum())
    M = F * (LEVER - (tp - zmid))       # couple of the belt force about the motor-base face
    for i, a in zip(base, arm_):
        L.append("%d,1,%.6e\n%d,2,%.6e\n%d,3,%.6e" % (i, F * ux / len(base), i, F * uy / len(base), i, -M * a / s2))
    L.append("*NODE PRINT,NSET=NBASE\nU\n*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    tf.RUNS = RUNS
    tf.run_ccx(job)
    r = parse(RUNS / (job + ".dat"), RUNS / (job + ".inp"))
    d = {n: (a, b, c) for n, a, b, c in r["disp"]["NBASE"]}
    ids = list(d)
    X = np.array([[(N[i][0] - mx) * ux + (N[i][1] - my) * uy, -(N[i][0] - mx) * uy + (N[i][1] - my) * ux, 1.0] for i in ids])
    w = np.array([d[i][2] for i in ids])
    slope = np.linalg.lstsq(X, w, rcond=None)[0][0]           # dw / ds along the belt direction
    u_along = np.mean([d[i][0] * ux + d[i][1] * uy for i in ids])
    lean = u_along + abs(slope) * (LEVER - (tp - zmid)) * np.sign(u_along if u_along else 1)
    res = dict(job=job, pad_w=pad_w, pad_core=pad_core, pad_skin=pad_skin, F=F, n_nodes=len(N),
               tilt_rad=float(abs(slope)), tilt_deg=float(math.degrees(abs(slope))), base_shift_mm=float(u_along),
               pulley_lean_mm=float(abs(u_along) + abs(slope) * (LEVER - (tp - zmid))),
               smax={k: v[0] for k, v in r["smax"].items()})
    return res


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:4]] if len(sys.argv) > 3 else [46.0, 10.0, 0.5]
    out = []
    for F in (100.0, 130.0):
        res = run(*args, F=F); out.append(res)
        print(json.dumps(res, default=float))
    (RUNS / ("pad_v20_%g_%g_%g.json" % tuple(args))).write_text(json.dumps(out, indent=1, default=float))
