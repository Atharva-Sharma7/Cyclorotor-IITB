"""Refined local sub-model of a lower-spider bushing boss (design point S, 2400 rpm), with mesh convergence.

Why: the global spider model (equivalent membrane solid, half-hole node loads) gives a single-node peak whose
FOS (1.04) cannot be separated from the load-application singularity.  This model resolves the real hole edge.
Geometry: cut from cad/cyclorotor_v20.stp: the lower spider (7 mm sandwich, 0.5 / 6 / 0.5) within a box
x 80..140, y -30..30 around the boss at (110, 0), plus the v20 boss doubler (0.5 mm CFRP, dia 25, inboard face).
The cut spider is split into skin / core / skin at z = -6.5 and -0.5; the bushing (iglidur J, bore r 4.025,
OD r 5.55, bonded) sits in the hole over the spider thickness; optional potted core (epoxy) inside r <= R_POT.
Load: boss load F radially outward (+x) as a cosine bearing pressure on the loaded half of the bushing bore;
centrifugal body load of the piece at 2400 rpm.  BC: cut faces of the box fixed (Saint-Venant: >= 3 hole
diameters from the hole).  Mesh: quadratic tets (C3D10), size h at the hole edge, growing to 2 mm.
Outputs per run: max / p99.9 von Mises in the skins + doubler near the hole (r < 8 mm from the boss centre),
bearing stress, core and potting shear.
Usage: python tools/fea/boss_submodel.py   (runs h = 0.4 / 0.2 / 0.1 for unpotted and potted cores)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import template_fea as tf  # noqa: E402

import os
SIDE = os.environ.get("BOSS_SIDE", "lower")
RUNS = HERE / "runs" / ("boss" if SIDE == "lower" else "boss_upper")
RUNS.mkdir(parents=True, exist_ok=True)
CX, CY = 110.0, 0.0
if SIDE == "lower":
    STEP, Z_SPIDER, RPM = "cyclorotor_v20.stp", -7.0, 2400.0
    F_BOSS = 123.6      # N: 77.4 centrifugal (blade 14.5 + M3 spar 7.77 g at 2400 rpm) / 2 + 46.2 rod reaction
    DBL_T = 0.5         # v20 one-face doubler
else:
    # upper spider of CAD v21 (z 258..265, hole r 5.55 at (110, 0)); no doubler in v21; blade centrifugal only.
    # 81.2 N = 76.8 N x (2445/2290)^2 x cf_blade as in tools/cyclo/margin_study.py boss_up, back-solved from the
    # optimiser's upper-boss p99 FOS 1.997 = 150 / (71 x F / 76.8) (docs/research/figures/summary/optimise_v21_1.json)
    STEP, Z_SPIDER, RPM = "cyclorotor_v21.stp", 258.0, 2445.0
    F_BOSS = float(os.environ.get("BOSS_F", 81.2))
    DBL_T = float(os.environ.get("BOSS_DBL_T", 0.0))
R_BORE, R_HOLE = 4.025, 5.55


def build(h, potted, r_pot=7.0, dbl_t=DBL_T, dbl_r=12.5, both_faces=False, nobush=False):
    import gmsh
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    occ.importShapes(str(ROOT / "cad" / STEP)); occ.synchronize()
    spider = None
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if abs((z1 - z0) - 7.0) < 0.3 and abs(z0 - Z_SPIDER) < 1.0 and (x1 - x0) > 200:
            spider = t
    assert spider, "%s spider not found" % SIDE
    occ.remove([(3, t) for d, t in gmsh.model.getEntities(3) if t != spider], recursive=True)
    occ.synchronize()
    box = occ.addBox(80, -30, Z_SPIDER - 3, 60, 60, 20)
    piece, _ = occ.intersect([(3, spider)], [(3, box)])
    occ.synchronize()
    zb = gmsh.model.getBoundingBox(*piece[0])[2]
    zt = gmsh.model.getBoundingBox(*piece[0])[5]
    tools = []
    # doubler(s): rebuilt from the v20 parameters (ring dia 25, bore = hole)
    if dbl_t > 0:
        d1 = occ.addCylinder(CX, CY, zt, 0, 0, dbl_t, dbl_r)
        h1 = occ.addCylinder(CX, CY, zt - 1, 0, 0, dbl_t + 2, R_HOLE)
        dbl, _ = occ.cut([(3, d1)], [(3, h1)])
        tools += dbl
    if both_faces:
        d2 = occ.addCylinder(CX, CY, zb - dbl_t, 0, 0, dbl_t, dbl_r)
        h2 = occ.addCylinder(CX, CY, zb - dbl_t - 1, 0, 0, dbl_t + 2, R_HOLE)
        dbl2, _ = occ.cut([(3, d2)], [(3, h2)])
        tools += dbl2
    bush_o = occ.addCylinder(CX, CY, zb, 0, 0, zt - zb, R_HOLE)
    bush_i = occ.addCylinder(CX, CY, zb - 1, 0, 0, zt - zb + 2, R_BORE)
    bush, _ = occ.cut([(3, bush_o)], [(3, bush_i)])
    if nobush:
        occ.remove(bush, recursive=True)
    else:
        tools += bush
    # layer split planes and potting cylinder
    p1 = occ.addRectangle(70, -40, zb + 0.5, 80, 80)
    p2 = occ.addRectangle(70, -40, zt - 0.5, 80, 80)
    extra = [(2, p1), (2, p2)]
    if potted:
        extra.append((3, occ.addCylinder(CX, CY, zb, 0, 0, zt - zb, r_pot)))
    out, _ = occ.fragment(piece + tools, extra)
    occ.synchronize()
    # drop leftover surfaces/volumes outside the piece (potting cylinder parts outside the spider)
    vols = []
    for d, t in gmsh.model.getEntities(3):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        cx, cy, cz = occ.getCenterOfMass(d, t)
        inside_spider_z = (z0 >= zb - 1e-3 and z1 <= zt + 1e-3)
        if (z1 < zb - 0.6) or (z0 > zt + dbl_t + 1e-3) or (not inside_spider_z and z0 < zt - 1e-3 and z1 > zt + 1e-3):
            continue
        vols.append(t)
    rm = [(3, t) for d, t in gmsh.model.getEntities(3) if t not in vols]
    if rm:
        occ.remove(rm, recursive=True)
    occ.remove([(2, t) for d, t in gmsh.model.getEntities(2) if not gmsh.model.getAdjacencies(2, t)[0].size], recursive=False)
    occ.synchronize()
    # size field: distance to the hole edge curves
    edge_curves = []
    for d, t in gmsh.model.getEntities(1):
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(d, t)
        if abs((x1 - x0) - 2 * R_HOLE) < 0.05 and zb - 1e-3 <= z0 <= zt + 1e-3:   # hole edge circles only
            edge_curves.append(t)
    fd = gmsh.model.mesh.field.add("Distance"); gmsh.model.mesh.field.setNumbers(fd, "CurvesList", edge_curves)
    gmsh.model.mesh.field.setNumber(fd, "Sampling", 200)
    ft = gmsh.model.mesh.field.add("Threshold")
    gmsh.model.mesh.field.setNumber(ft, "InField", fd)
    gmsh.model.mesh.field.setNumber(ft, "SizeMin", h); gmsh.model.mesh.field.setNumber(ft, "SizeMax", 2.0)
    gmsh.model.mesh.field.setNumber(ft, "DistMin", 3 * h); gmsh.model.mesh.field.setNumber(ft, "DistMax", 5.0)
    gmsh.model.mesh.field.setAsBackgroundMesh(ft)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.ElementOrder", 2)
    gmsh.model.mesh.generate(3)
    nt, xyz, _ = gmsh.model.mesh.getNodes()
    N = {int(t): (xyz[3 * i], xyz[3 * i + 1], xyz[3 * i + 2]) for i, t in enumerate(nt)}
    # classify volumes
    groups = {"ESKIN": [], "ECORE": [], "EPOT": [], "EDBL": [], "EBUSH": []}
    for t in vols:
        cx, cy, cz = occ.getCenterOfMass(3, t)
        rr = math.hypot(cx - CX, cy - CY)
        x0, y0, z0, x1, y1, z1 = gmsh.model.getBoundingBox(3, t)
        if dbl_t > 0 and (z0 >= zt - 1e-3 or z1 <= zb + 1e-3):
            groups["EDBL"].append(t)
        elif (x1 - x0) <= 2 * R_HOLE + 0.05 and rr < 0.5:      # bushing (split into 3 pieces by the layer planes)
            groups["EBUSH"].append(t)
        elif cz < zb + 0.5 or cz > zt - 0.5:
            groups["ESKIN"].append(t)
        elif potted and (x1 - x0) <= 2 * r_pot + 0.05 and rr < 0.5:
            groups["EPOT"].append(t)
        else:
            groups["ECORE"].append(t)
    groups = {k: v for k, v in groups.items() if v}
    blocks, en, eset = tf.gmsh_solid_elements(gmsh, groups)
    gmsh.finalize()
    return N, blocks, en, eset, zb, zt, groups


def run(h, potted, **kw):
    job = "boss_h%g_%s%s" % (h, "pot" if potted else "nopot", "_".join([""] + ["%s%g" % (k, v) for k, v in kw.items()]))
    N, blocks, en, eset, zb, zt, groups = build(h, potted, **kw)
    if len(N) > 330000:
        raise RuntimeError("model too large for WSL memory: %d nodes" % len(N))
    om2 = (RPM * 2 * math.pi / 60) ** 2
    L = ["*HEADING\n%s" % job, "*NODE"] + ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in N.items()] + blocks
    L.append("*ELSET,ELSET=EALL\n" + ",".join(groups))
    mats = {"ESKIN": ("SKIN", "50000,0.3", 1.55e-9), "EDBL": ("SKIN", None, None), "ECORE": ("CORE", "52,0.37", 5.2e-11),
            "EPOT": ("POT", "3000,0.35", 1.1e-9), "EBUSH": ("IGLIDUR", "2400,0.4", 1.46e-9)}
    done = set()
    for es in groups:
        m, el, rho = mats[es]
        if m not in done and el:
            L.append("*MATERIAL,NAME=%s\n*ELASTIC\n%s\n*DENSITY\n%g" % (m, el, rho)); done.add(m)
        L.append("*SOLID SECTION,ELSET=%s,MATERIAL=%s" % (es, m))
    fix = [i for i, (x, y, z) in N.items() if abs(x - 80) < 1e-4 or abs(x - 140) < 1e-4 or abs(abs(y) - 30) < 1e-4]
    if kw.get("nobush"):   # classical pin-bearing: cosine pressure on the loaded half of the hole, skins + doubler only
        bore = [i for i, (x, y, z) in N.items() if abs(math.hypot(x - CX, y - CY) - R_HOLE) < 0.01
                and (z <= zb + 0.5 + 1e-6 or z >= zt - 0.5 - 1e-6)]
        w = {i: max(0.0, (N[i][0] - CX) / R_HOLE) for i in bore}
    else:
        bore = [i for i, (x, y, z) in N.items() if abs(math.hypot(x - CX, y - CY) - R_BORE) < 0.01]
        w = {i: max(0.0, (N[i][0] - CX) / R_BORE) for i in bore}
    sw = sum(w.values())
    L += [tf.nset("NFIX", fix), "*BOUNDARY\nNFIX,1,3",
          # iterative solver: the 430 k-node level must not risk the WSL memory shared with the CFD run
          "*STEP\n*STATIC,SOLVER=ITERATIVE CHOLESKY\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*CLOAD" % om2]
    for i, wi in w.items():
        if wi > 0:
            L.append("%d,1,%.6e" % (i, F_BOSS * wi / sw))
    L.append("*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    tf.RUNS = RUNS
    tf.run_ccx(job)
    # integration-point stresses per set, near the hole (centroid r < 8 mm)
    cen = {e: np.mean([N[i] for i in n[:4]], 0) for e, n in en.items()}
    from parse_dat import element_sets
    e2s = element_sets(RUNS / (job + ".inp"))
    vals = {}
    on = False
    for line in (RUNS / (job + ".dat")).read_text(errors="replace").splitlines():
        if line.strip().lower().startswith("stresses"):
            on = True; continue
        p = line.split()
        if on and len(p) == 8 and p[0].isdigit():
            e = int(p[0]); c = cen.get(e)
            sx, sy, sz, txy, txz, tyz = map(float, p[2:])
            vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy ** 2 + txz ** 2 + tyz ** 2))
            r_ = math.hypot(c[0] - CX, c[1] - CY)
            vals.setdefault(e2s.get(e), []).append((vm, math.hypot(txz, tyz), r_, sx))
    res = dict(job=job, h=h, potted=potted, n_nodes=len(N), n_elem=len(en), F=F_BOSS, kw=kw)
    for s, v in vals.items():
        a = np.array(v)
        near = a[a[:, 2] < 8.0] if (a[:, 2] < 8.0).any() else a
        res[s] = dict(vm_max=float(a[:, 0].max()), vm_max_near=float(near[:, 0].max()),
                      vm_p999_near=float(np.percentile(near[:, 0], 99.9)), sxx_max=float(a[:, 3].max()),
                      tau_max=float(a[:, 1].max()), tau_p99=float(np.percentile(a[:, 1], 99)))
    t_skins = 1.0 + (kw.get("dbl_t", DBL_T))
    res["bearing_MPa_skins"] = F_BOSS / (2 * R_HOLE * t_skins)      # if all load went through the skins + doubler
    return res


def point_stress(job, d0=1.0, band=0.25, a0=2.0):
    """Whitney-Nuismer evaluation for the notched laminate: max principal stress in the skins (+ doubler)
    averaged over integration points in the annulus r = R_HOLE + d0 +- band (point-stress criterion) and over
    R_HOLE..R_HOLE + a0 (average-stress criterion), per 10 deg angular bin; returns the worst bin."""
    from parse_dat import element_sets
    inp = (RUNS / (job + ".inp")).read_text().splitlines()
    xyz, conn, mode = {}, {}, None
    for line in inp:
        if line.startswith("*"):
            mode = "n" if line.strip() == "*NODE" else ("e" if line.startswith("*ELEMENT") else None); continue
        p = [q for q in line.split(",") if q.strip()]
        if mode == "n" and len(p) == 4:
            xyz[int(p[0])] = tuple(map(float, p[1:]))
        elif mode == "e" and len(p) >= 5:
            conn[int(p[0])] = [int(q) for q in p[1:5]]
    e2s = element_sets(RUNS / (job + ".inp"))
    out = {}
    on = False
    for line in (RUNS / (job + ".dat")).read_text(errors="replace").splitlines():
        if line.strip().lower().startswith("stresses"):
            on = True; continue
        p = line.split()
        if not (on and len(p) == 8 and p[0].isdigit()):
            continue
        e = int(p[0]); s = e2s.get(e)
        if s not in ("ESKIN", "EDBL"):
            continue
        c = np.mean([xyz[n] for n in conn[e]], 0)
        r = math.hypot(c[0] - CX, c[1] - CY) - R_HOLE
        if r < 0 or r > max(d0 + band, a0):
            continue
        sx, sy, sz, txy, txz, tyz = map(float, p[2:])
        S = np.array([[sx, txy, txz], [txy, sy, tyz], [txz, tyz, sz]])
        s1 = float(np.linalg.eigvalsh(S)[-1])
        b = int((math.degrees(math.atan2(c[1] - CY, c[0] - CX)) % 360) // 10)
        key = (s, b)
        o = out.setdefault(key, {"pt": [], "avg": []})
        if abs(r - d0) <= band:
            o["pt"].append(s1)
        if r <= a0:
            o["avg"].append(s1)
    res = {}
    for s in ("ESKIN", "EDBL"):
        pts = [(np.mean(v["pt"]), k[1]) for k, v in out.items() if k[0] == s and v["pt"]]
        avs = [(np.mean(v["avg"]), k[1]) for k, v in out.items() if k[0] == s and v["avg"]]
        if pts:
            m = max(pts); a = max(avs)
            res[s] = dict(point_stress_d0=float(m[0]), at_deg=m[1] * 10 + 5, avg_stress_a0=float(a[0]), avg_at_deg=a[1] * 10 + 5)
    return res


if __name__ == "__main__":
    out = []
    cases = ((False, {}), (True, {}), (False, {"nobush": 1})) if SIDE == "lower" else ((False, {"nobush": 1}), (False, {}))
    for potted, kw in cases:
        for h in (0.4, 0.2, 0.14):
            jobn = "boss_h%g_%s" % (h, "pot" if potted else "nopot") + "".join("_%s%g" % kv for kv in kw.items())
            if (RUNS / (jobn + ".dat")).exists() and (RUNS / (jobn + ".dat")).stat().st_size > 0 and (h != 0.14 or SIDE != "lower"):
                r = dict(job=jobn, h=h, potted=potted, reused=True, kw=kw)
            else:
                r = run(h, potted, **kw)
            r["point"] = point_stress(r["job"]); out.append(r)
            print(r["job"], r.get("n_nodes", "reused"), json.dumps(r["point"], default=float),
                  "skin vm_max %s" % (round(r["ESKIN"]["vm_max"], 1) if "ESKIN" in r else "-"), flush=True)
    (RUNS / "boss_convergence.json").write_text(json.dumps(out, indent=1, default=float))
