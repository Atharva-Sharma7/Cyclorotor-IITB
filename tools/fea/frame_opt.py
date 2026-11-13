"""Minimum-mass frame stiffening for CAD v20 (beam model, CalculiX, 2 threads).

Each configuration is one deck:
  step 1  design load: 6802 reactions (60 N net, belt 130 N, CAD v19 final cage run), motor belt reaction,
          pin load + moment on the lower plate, 3 g lateral on lumped masses
  step 2-5  unit case: 31.6 N net rod resultant (v19 mean) at 0 / 45 / 90 / 135 deg (the resultant turns
          with the eccentric, so struts make the stiffness direction-dependent; 180+ deg are mirror images)
  step 6  frequencies
Outputs per configuration: worst-direction frame compliance at the rods (rigid-rotor tilt about the
cartridge), fold speed and slot pre-set with the shaft compliance 0.081 mm/N, frame modes vs 1P/2P/4P
over 1700-2400 rpm, motor-pulley lean under the design belt pull, strut axial force and Euler buckling
SF, plate / strut stresses, and the mass delta vs CAD v19 [CALC estimates, see MASS_NOTES].
Usage: python tools/fea/frame_opt.py  ->  runs/frameopt/frame_opt.json, docs/research/figures/fea_template/frame_opt.csv
"""
from __future__ import annotations

import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT))
import template_fea as tf  # noqa: E402
import post_netload as pn  # noqa: E402
import post_final as pf  # noqa: E402

RUNS = HERE / "runs" / "frameopt"
RUNS.mkdir(parents=True, exist_ok=True)
tf.RUNS = RUNS
FIG = ROOT / "docs" / "research" / "figures" / "fea_template"

C_SHAFT = 0.0812            # mm/N, CAD v19 final cage, sprung bearings (final_summary.json)
F_UNIT = 31.6               # N, v19 mean pin resultant
TUBES = {"none": None, "4x3": (2.0, 0.5), "4x2": (2.0, 1.0), "5x3": (2.5, 1.0), "6x4": (3.0, 1.0)}
RHO_CF, E_CF = 1.55e-3, 110000.0     # g/mm^3, MPa
AREA_UP, AREA_LO = 13900.0, 11600.0  # mm^2 plate areas from CAD masses (25.14 / 21.03 g at 1.81 kg/m^2)
RHO_CORE = 52e-6                     # g/mm^3 (Rohacell 51 class) [HYP]
G_CORE = 19.0                        # MPa, Rohacell 51 IG-F shear modulus [HYP, Evonik class value]
MASS_NOTES = ("strut = A L rho + 0.8 g end fittings; collar 1.5 g if any strut; core +1 mm = area x 52 kg/m^3; "
              "pad widening = (w - 20) x 50 mm x 1.81 kg/m^2; pad core +5 mm = 46 x 76 x 5 x 52 kg/m^3")


def teq(core, tf=0.5):
    """Equivalent solid beam thickness (same E = 50 GPa) of a tf/core/tf sandwich with equal bending
    stiffness: t_eq^3 / 12 = tf h^2 / 2, h = core + tf.  tf = 0.5, core = 5 gives 4.49 (FEA v16: 4.5)."""
    h = core + tf
    return (6.0 * tf * h * h) ** (1.0 / 3.0)


def areal(core, tf=0.5):
    """g/mm^2 of a tf/core/tf sandwich: CFRP skins 1.55 g/cc + core 52 kg/m^3."""
    return 2 * tf * 1.55e-3 + core * RHO_CORE


def build(cfg):
    n_str, tube, core_up, core_lo = cfg["n_struts"], cfg["tube"], cfg["core_up"], cfg["core_lo"]
    pad_w, pad_core, ring = cfg["pad_w"], cfg["pad_core"], cfg.get("ring", 0)
    inp = HERE / "runs" / "netload" / "st_S50_F60_B130_2290_v19f.inp"
    xyz, loads = pn.deck_loads(inp)
    n1, n2 = pn.bearing_names(inp)
    z1, z2 = xyz[n1][2], xyz[n2][2]

    def reactions(lds, xz):
        R1, R2 = np.zeros(2), np.zeros(2)
        for n, f in lds.items():
            f = np.array(f); r2 = -f * (xz[n][2] - z1) / (z2 - z1); R2 += r2; R1 += -f - r2
        return R1, R2

    R_des = reactions(loads, xyz)
    R_SO, ANGS = 180.0, (90.0, 210.0, 330.0)
    Z_LO, Z_HI = -59.0, 278.0
    Z_B1, Z_B2, Z_PUL = 269.5, 319.5, 330.5
    MOT_R_ = 75.9
    MOT = (MOT_R_ * math.cos(math.radians(30)), MOT_R_ * math.sin(math.radians(30)))
    nodes, elems, key = {}, [], {}

    def node(x, y, z):
        k = (round(x, 5), round(y, 5), round(z, 5))
        if k not in key:
            key[k] = len(nodes) + 1; nodes[key[k]] = (x, y, z)
        return key[k]

    def line(p, q, nel, es):
        pts = [tuple(p[i] + (q[i] - p[i]) * k / (2 * nel) for i in range(3)) for k in range(2 * nel + 1)]
        ids = [node(*pt) for pt in pts]
        for e in range(nel):
            elems.append((len(elems) + 1, es, ids[2 * e], ids[2 * e + 1], ids[2 * e + 2]))
        return ids

    so_top, so_bot = [], []
    for a in ANGS:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        line((0, 0, Z_LO), (R_SO * c, R_SO * s, Z_LO), 10, "EPLATEL_%d" % a)
        if ring:   # local doubler ring: thicker plate out to r = ring
            line((0, 0, Z_HI), (ring * c, ring * s, Z_HI), 3, "ERING_%d" % a)
            line((ring * c, ring * s, Z_HI), (R_SO * c, R_SO * s, Z_HI), 8, "EPLATEU_%d" % a)
        else:
            line((0, 0, Z_HI), (R_SO * c, R_SO * s, Z_HI), 10, "EPLATEU_%d" % a)
        line((R_SO * c, R_SO * s, Z_LO), (R_SO * c, R_SO * s, Z_HI), 24, "ESTANDOFF")
        so_top.append(node(R_SO * c, R_SO * s, Z_HI)); so_bot.append(node(R_SO * c, R_SO * s, Z_LO))
    rms = MOT_R_ - 25.0          # motor-strut landing on the pad web, 25 mm from the motor axis (clear of the bell)
    pms = (rms * math.cos(math.radians(30)), rms * math.sin(math.radians(30)), Z_HI)
    line((0, 0, Z_HI), pms, 4, "EMARM_30"); line(pms, (MOT[0], MOT[1], Z_HI), 3, "EMARM_30")
    line((0, 0, Z_B1), (0, 0, Z_HI), 1, "ECART"); line((0, 0, Z_HI), (0, 0, Z_B2), 4, "ECART")
    mot = line((MOT[0], MOT[1], Z_HI), (MOT[0], MOT[1], Z_PUL), 4, "EMOTOR")
    nb1, nb2, nlo, npul_m = node(0, 0, Z_B1), node(0, 0, Z_B2), node(0, 0, Z_LO), node(MOT[0], MOT[1], Z_PUL)
    strut_ends = []
    if n_str:
        top = node(0, 0, Z_B2 + 3.0)
        line((0, 0, Z_B2), (0, 0, Z_B2 + 3.0), 1, "ECART")
        angs = ANGS if n_str == 3 else (90.0, 330.0)    # 2 struts: to the two standoffs either side of the motor
        for a in angs:
            p = (R_SO * math.cos(math.radians(a)), R_SO * math.sin(math.radians(a)), Z_HI)
            line((0, 0, Z_B2 + 3.0), p, 8, "ESTRUT")
            strut_ends.append(p)
    if cfg.get("motor_strut"):    # short strut collar top -> motor pad web (under the belt, clear of the bell)
        if not n_str:
            node(0, 0, Z_B2 + 3.0); line((0, 0, Z_B2), (0, 0, Z_B2 + 3.0), 1, "ECART")
        line((0, 0, Z_B2 + 3.0), pms, 4, "ESTRUTM")
    sets = sorted({e[1] for e in elems})
    L = ["*HEADING\nframe_opt %s" % json.dumps(cfg), "*NODE"]
    L += ["%d,%.5f,%.5f,%.5f" % (i, *p) for i, p in nodes.items()]
    for es in sets:
        L.append("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
        L += ["%d,%d,%d,%d" % (e[0], e[2], e[3], e[4]) for e in elems if e[1] == es]
    L.append("*ELSET,ELSET=EALL\n" + ",".join(sets))
    L += ["*MATERIAL,NAME=CF_SANDWICH\n*ELASTIC\n50000,0.3\n*DENSITY\n4.0e-10",
          "*MATERIAL,NAME=CF_TUBE\n*ELASTIC\n110000,0.3\n*DENSITY\n1.55e-9",
          "*MATERIAL,NAME=AL\n*ELASTIC\n70000,0.33\n*DENSITY\n2.7e-9",
          "*BEAM SECTION,ELSET=ESTANDOFF,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % cfg.get("so", (3.0, 1.0)),
          "*BEAM SECTION,ELSET=ECART,MATERIAL=AL,SECTION=PIPE\n14.,2.\n1.,0.,0.",
          "*BEAM SECTION,ELSET=EMOTOR,MATERIAL=AL,SECTION=PIPE\n15.,3.\n1.,0.,0."]
    # Sandwich arms: one orthotropic equivalent section per arm (local 1 = arm axis, 3 = plate normal) so that
    # the Rohacell core shear is represented: G13 = G23 = G_c h / (t_eq k) (k = 5/6), G12 = skin in-plane
    # shear smeared over t_eq.  cfg["solid_shear"] = True reproduces the earlier isotropic model.
    tfu = cfg.get("skin_up", 0.5)
    arms = {}
    for es in sets:
        kind, _, ang = es.partition("_")
        if kind == "EPLATEU":
            arms[es] = (core_up, tfu, 20.0, float(ang))
        elif kind == "EPLATEL":
            arms[es] = (core_lo, cfg.get("skin_lo", 0.5), 20.0, float(ang))
        elif kind == "EMARM":
            arms[es] = (max(pad_core, core_up), tfu, float(pad_w), float(ang))
        elif kind == "ERING":      # 2 extra plies per skin (+0.3 mm), 40 mm wide arm roots
            arms[es] = (core_up, tfu + 0.3, 40.0, float(ang))
    for es, (core, tf_, w, ang) in arms.items():
        te = teq(core, tf_)
        if cfg.get("iso", True):
            # isotropic equivalent section, E scaled so that the plate tilt stiffness matches the layered-solid
            # plate model (plate_solid.py, includes core shear and twisting): kscale_up / kscale_lo
            sc = cfg.get("kscale_lo", 1.0) if es.startswith("EPLATEL") else cfg.get("kscale_up", 1.0)
            L.append("*MATERIAL,NAME=M%s\n*ELASTIC\n%g,0.3\n*DENSITY\n4.0e-10" % (es, 50000.0 * sc))
            L.append("*BEAM SECTION,ELSET=%s,MATERIAL=M%s,SECTION=RECT\n%g,%g\n0.,0.,1." % (es, es, te, w))
            continue
        if cfg.get("solid_shear"):
            g13 = 19000.0
        else:
            g13 = min(G_CORE * (core + tf_) / (te * 0.8333), 19000.0)
        g12 = 19000.0 * 2 * tf_ / te
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        L.append("*ORIENTATION,NAME=O%s,SYSTEM=RECTANGULAR\n%.6f,%.6f,0.,%.6f,%.6f,0." % (es, ca, sa, -sa, ca))
        L.append("*MATERIAL,NAME=M%s\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n50000,50000,50000,0.3,0.3,0.3,%g,%g,\n%g,0.\n*DENSITY\n4.0e-10"
                 % (es, g12, g13, g13))
        L.append("*BEAM SECTION,ELSET=%s,MATERIAL=M%s,SECTION=RECT,ORIENTATION=O%s\n%g,%g\n0.,0.,1." % (es, es, es, te, w))
    if n_str:
        ro, t = TUBES[tube]
        L.append("*BEAM SECTION,ELSET=ESTRUT,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % (ro, t))
    if cfg.get("motor_strut"):
        ro, t = TUBES[cfg["motor_strut"]]
        L.append("*BEAM SECTION,ELSET=ESTRUTM,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % (ro, t))
    eid = len(elems)
    for nm, (n, m) in {"MROTOR": (nb1, 200e-6), "MMOTOR": (mot[2], 78.6e-6), "MLOWER": (nlo, 40e-6)}.items():
        eid += 1
        L.append("*ELEMENT,TYPE=MASS,ELSET=%s\n%d,%d\n*MASS,ELSET=%s\n%g" % (nm, eid, n, nm, m))
    L += [tf.nset("NFIX", so_top + so_bot), "*BOUNDARY\nNFIX,1,6",
          "*NSET,NSET=NB1\n%d\n*NSET,NSET=NB2\n%d\n*NSET,NSET=NLO\n%d\n*NSET,NSET=NMOT\n%d" % (nb1, nb2, nlo, npul_m)]
    if n_str:
        L.append("*NSET,NSET=NTOP\n%d" % top)
    prints = "*NODE PRINT,NSET=NB1\nU\n*NODE PRINT,NSET=NB2\nU\n*NODE PRINT,NSET=NLO\nU\n*NODE PRINT,NSET=NMOT\nU" + \
             ("\n*NODE PRINT,NSET=NTOP\nU" if n_str else "")
    # steps 1-4: unit loads in 4 directions (rotor at the rods gets -F u, pin gets +F u).
    # CalculiX static steps are cumulative, so each step replaces the loads (OP=NEW) and the
    # design step (with gravity) comes last.
    for phi in (0, 45, 90, 135):
        ux, uy = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        lds = {"rod": [-F_UNIT * ux, -F_UNIT * uy]}
        xz = dict(xyz); xz["rod"] = (0.0, 0.0, -32.0)
        R1, R2 = reactions(lds, xz)
        L.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
        for n, Rv in ((nb1, R1), (nb2, R2)):
            L.append("%d,1,%.4f\n%d,2,%.4f" % (n, -Rv[0], n, -Rv[1]))
        Mlo = F_UNIT * (-32.0 - Z_LO)
        L.append("%d,1,%.4f\n%d,2,%.4f\n%d,5,%.4f\n%d,4,%.4f" % (nlo, F_UNIT * ux, nlo, F_UNIT * uy, nlo, Mlo * ux, nlo, -Mlo * uy))
        L.append(prints + "\n*END STEP")
    # step 5: design load
    L.append("*STEP\n*STATIC\n*CLOAD,OP=NEW")
    for n, Rv in ((nb1, R_des[0]), (nb2, R_des[1])):
        L.append("%d,1,%.4f\n%d,2,%.4f" % (n, -Rv[0], n, -Rv[1]))
    L.append("%d,1,%.4f" % (npul_m, -130.0))
    L.append("%d,1,60.\n%d,5,%.3f" % (nlo, nlo, 60.0 * (-32.0 - Z_LO)))
    L.append("*DLOAD\nMROTOR,GRAV,%g,1.,0.,0.\nMMOTOR,GRAV,%g,1.,0.,0.\nMLOWER,GRAV,%g,1.,0.,0.\nEALL,GRAV,%g,1.,0.,0." % ((3 * 9810.0,) * 4))
    L.append(prints + "\n*EL PRINT,ELSET=EALL\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    L.append("*STEP\n*FREQUENCY\n8\n*NODE FILE\nU\n*END STEP")
    return L, dict(Z_B1=Z_B1, Z_B2=Z_B2, strut_ends=strut_ends, top=(0, 0, Z_B2 + 3.0))


def parse_steps(dat):
    """List (per static step) of {set: (ux, uy, uz)} plus frequencies."""
    steps, cur, mode, setn, freq = [], None, None, None, []
    eig = False
    for line in Path(dat).read_text(errors="replace").splitlines():
        s = line.strip()
        low = s.lower()
        if low.startswith("e i g e n"):
            eig = True
        if low.startswith("displacements") and not eig:
            setn = s.split("set ")[1].split()[0]
            if cur is None or setn in cur:
                cur = {}; steps.append(cur)
            mode = "d"; continue
        if low.startswith(("stresses", "s t e p")):
            mode = None
        p = s.split()
        if mode == "d" and len(p) == 4 and p[0].isdigit():
            cur[setn] = tuple(map(float, p[1:]))
        if eig and len(p) == 5 and p[0].isdigit():
            freq.append(float(p[3]))
    return steps, freq


def evaluate(cfg, F):
    job = ("fo_ss_" if cfg.get("solid_shear") else "fo_") + "%d_%s_u%g_l%g_p%g_%g_r%d" % (cfg["n_struts"], cfg["tube"], cfg["core_up"], cfg["core_lo"],
                                          cfg["pad_w"], cfg["pad_core"], cfg.get("ring", 0)) + \
        ("_s%g" % cfg["skin_up"] if "skin_up" in cfg else "") + ("_sl%g" % cfg["skin_lo"] if "skin_lo" in cfg else "") + ("_so%gx%g" % cfg["so"] if "so" in cfg else "") + \
        ("_ms%s" % cfg["motor_strut"] if cfg.get("motor_strut") else "") + \
        ("_k%g_%g" % (cfg.get("kscale_up", 1.0), cfg.get("kscale_lo", 1.0)) if ("kscale_up" in cfg or "kscale_lo" in cfg) else "") + \
        ("" if cfg.get("iso", True) else "_orth")
    L, geo = build(cfg)
    (RUNS / (job + ".inp")).write_text("\n".join(L) + "\n")
    tf.run_ccx(job)
    steps, freq = parse_steps(RUNS / (job + ".dat"))
    from parse_dat import parse
    sm = {k: v[0] for k, v in parse(RUNS / (job + ".dat"), RUNS / (job + ".inp"))["smax"].items()}
    units, des = steps[0:4], steps[4]
    cs = []
    for k, phi in enumerate((0, 45, 90, 135)):
        u = units[k]
        ux, uy = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        def along(v): return v[0] * ux + v[1] * uy
        tilt = (along(u["NB2"]) - along(u["NB1"])) / (geo["Z_B2"] - geo["Z_B1"])
        shift = along(u["NB1"]) - tilt * (geo["Z_B1"] + 32.0) - along(u["NLO"])
        cs.append(abs(shift) / F_UNIT)
    c_fr = max(cs)
    ct = C_SHAFT + c_fr
    es = pn.e_set_for(14.0, ct, F)
    fold = pn.fold_rpm(es, ct, F)
    fold125 = pn.fold_rpm(es, 1.25 * ct, F)
    # strut axial force (design step): elongation of each strut from the top-node displacement
    fstr, sf_buck = 0.0, None
    if cfg["n_struts"]:
        ut = np.array(des["NTOP"])
        ro, t = TUBES[cfg["tube"]]
        A = math.pi * (ro ** 2 - (ro - t) ** 2); I = math.pi * (ro ** 4 - (ro - t) ** 4) / 4
        for p in geo["strut_ends"]:
            d = np.array(geo["top"]) - np.array(p); Ls = np.linalg.norm(d)
            fstr = max(fstr, abs(E_CF * A / Ls * float(ut @ (d / Ls))))
        Pcr = math.pi ** 2 * E_CF * I / Ls ** 2
        sf_buck = Pcr / max(fstr, 1e-6)
    # frame modes vs 1P/2P/4P over 1700-2400 rpm: min relative distance
    def band_margin(f):
        best = 9.9
        for rpm in np.arange(1700, 2401, 10):
            for h in (1, 2, 4):
                best = min(best, abs(f - h * rpm / 60) / (h * rpm / 60))
        return best
    def rated_margin(f):
        return min(abs(f - h * 2290 / 60) / (h * 2290 / 60) for h in (1, 2, 4))
    fm = [f for f in freq[:6]]
    mot = math.hypot(*des["NMOT"][:2])
    # mass delta vs CAD v19 [CALC]
    dm = 0.0
    if cfg["n_struts"]:
        ro, t = TUBES[cfg["tube"]]
        A = math.pi * (ro ** 2 - (ro - t) ** 2)
        for p in geo["strut_ends"]:
            dm += A * np.linalg.norm(np.array(geo["top"]) - np.array(p)) * RHO_CF + 0.8
        dm += 1.5
    tfu = cfg.get("skin_up", 0.5)
    dm += AREA_UP * (areal(cfg["core_up"], tfu) - areal(5)) + AREA_LO * (areal(cfg["core_lo"], cfg.get("skin_lo", 0.5)) - areal(5))
    dm += max(cfg["pad_w"] - 20, 0) * 50 * areal(max(cfg["pad_core"], cfg["core_up"]), tfu)
    dm += max(cfg["pad_core"] - cfg["core_up"], 0) * 46 * 76 * RHO_CORE
    if cfg.get("motor_strut"):
        ro, t = TUBES[cfg["motor_strut"]]
        dm += math.pi * (ro ** 2 - (ro - t) ** 2) * 67.6 * RHO_CF + 0.8 + (0.0 if cfg["n_struts"] else 1.5)
    if "so" in cfg:      # standoffs: 3 x 341 mm (z -59 .. 278), CFRP 1.55 g/cc, vs 6 x 4
        ro, t = cfg["so"]
        dm += 3 * 337.0 * math.pi * ((ro ** 2 - (ro - t) ** 2) - (9.0 - 4.0)) * RHO_CF
    if cfg.get("ring"):
        dm += 3 * cfg["ring"] * 40 * 2 * 0.3 * 1.5e-3      # 2 plies x 0.15 mm each skin, 40 mm wide arm roots
    return dict(cfg=cfg, job=job, c_frame=c_fr, c_dirs=cs, c_total=ct, e_set=es, fold=fold, fold_c125=fold125,
                freq=fm, band_margin=min(band_margin(f) for f in fm[:4]), rated_margin=min(rated_margin(f) for f in fm[:4]),
                motor_lean_mm=mot, strut_force_N=fstr, buckling_sf=sf_buck,
                s_plateU=max([v for k, v in sm.items() if k.startswith("EPLATEU")] + [0.0]) * 1.23,
                s_pad=max([v for k, v in sm.items() if k.startswith("EMARM")] + [0.0]) * 1.23,
                s_strut=sm.get("ESTRUT", 0.0),
                s_plateL=max([v for k, v in sm.items() if k.startswith("EPLATEL")] + [0.0]) * 1.23, dmass_g=dm)


def main():
    F = pf.fcurve()
    grid = []
    for n, tube in (("0", "none"), ("2", "4x3"), ("2", "4x2"), ("2", "5x3"), ("3", "4x3"), ("3", "4x2"), ("3", "5x3")):
        for core_up in (5, 8):
            for pad in ((20, 5), (30, 5), (46, 10)):
                grid.append(dict(n_struts=int(n), tube=tube, core_up=core_up, core_lo=8, pad_w=pad[0], pad_core=pad[1]))
    for core_up in (10, 15, 20):          # plate-only options
        for pad in ((20, 5), (30, 5), (46, 10)):
            grid.append(dict(n_struts=0, tube="none", core_up=core_up, core_lo=8, pad_w=pad[0], pad_core=pad[1]))
    for ring in (40, 60):                 # local doubler ring around the cartridge
        for core_up in (5, 8, 10):
            grid.append(dict(n_struts=0, tube="none", core_up=core_up, core_lo=8, pad_w=30, pad_core=5, ring=ring))
    grid.append(dict(n_struts=0, tube="none", core_up=5, core_lo=5, pad_w=20, pad_core=5))   # v19 as drawn
    out = []
    for cfg in grid:
        r = evaluate(cfg, F)
        out.append(r)
        print("%-34s c_fr %.4f fold %s e_set %.2f modes %s band %.3f lean %.2f dm %.1f" % (
            r["job"], r["c_frame"], r["fold"], r["e_set"], [round(f) for f in r["freq"][:3]], r["band_margin"],
            r["motor_lean_mm"], r["dmass_g"]), flush=True)
    (RUNS / "frame_opt.json").write_text(json.dumps(out, indent=1, default=float))
    with open(FIG / "frame_opt.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["struts", "tube", "core_up", "core_lo", "pad_w", "pad_core", "ring", "dmass_g", "c_frame_mm_per_N",
                    "c_total", "e_set_mm", "fold_rpm", "fold_c+25%", "f1", "f2", "f3", "band_margin", "rated_margin",
                    "motor_lean_mm", "strut_N", "buckling_SF", "plateU_skin_MPa", "pad_skin_MPa", "plateL_skin_MPa"])
        for r in out:
            c = r["cfg"]
            w.writerow([c["n_struts"], c["tube"], c["core_up"], c["core_lo"], c["pad_w"], c["pad_core"], c.get("ring", 0),
                        round(r["dmass_g"], 1), round(r["c_frame"], 4), round(r["c_total"], 4), round(r["e_set"], 2),
                        r["fold"], r["fold_c125"], *[round(f, 1) for f in r["freq"][:3]], round(r["band_margin"], 3),
                        round(r["rated_margin"], 3), round(r["motor_lean_mm"], 2), round(r["strut_force_N"], 1),
                        round(r["buckling_sf"], 1) if r["buckling_sf"] else "", round(r["s_plateU"], 1),
                        round(r["s_pad"], 1), round(r["s_plateL"], 1)])


if __name__ == "__main__":
    main()
