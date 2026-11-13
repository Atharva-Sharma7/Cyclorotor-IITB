"""FEA follow-up v19: net rod-force resultant on the cantilevered rotor cage (CalculiX beams).

Why: the four rods carry a steady resultant to the stationary eccentric pin (LOAD-1 in
tools/cyclo/vectoring.py: mean 34.8 N, peak 50 N at 2290 rpm, along the eccentric direction).
The equal and opposite force acts on the rotor at the crank-pin level, ~300 mm below the
6802 pair.  cage_model.py applied the rod pulls radially (they cancel), so this net load was
never in the rotor model.  See docs/research/FEA_report_v19_netload.md.

Model = cage_model.py (v16) ported to the v18 z-layout:
  * 7 mm sandwich spiders (beam RECT 5.02 x 6 / 5.02 x 4, rho 3.69e-10 t/mm^3 = the
    'c6' runs of FEA Part 3), shaft 15 x 13 CFRP, rigid spar-spider joints.
  * Crank pins added as Ø3 steel beams from the crank plane down to each rod level, so the
    rod force enters where it really acts (crank arm offset of 25 mm ignored).
  * Bearings: lower 6802 at z = 283.5 (fixed in the CAD), upper at 283.5 + S (cartridge
    extended upwards); pulley 72T x 11 mm (v19 proposal) 3 mm above the cartridge, lumped
    mass 8.3 g.  Bearings rigid (default) or radial springs K_BRG N/mm (sensitivity).
Loads (static step, rotating frame, quasi-static):
  centrifugal at RPM; thrust 12 N along +y (90 deg from the eccentric, CFD/LOM-1);
  aero torque 0.93 N m (223 W at 2290 rpm) as tangential spar loads;
  self-cancelling radial rod pulls 46 N (as cage_model.py);
  NET rod resultant F_NET along -x on the rotor (eccentric at +x), split over the 4 crank pins;
  belt pull F_BELT at the pulley along +x (worst relative orientation; the motor is fixed at
  30 deg while the eccentric turns with vectoring).
Units mm, N, t, s.

Usage:
  python tools/fea/cage_netload.py static  S F_NET [--springs K] [--belt F] [--rpm RPM]
  python tools/fea/cage_netload.py campbell S RPM [--springs K]
  python tools/fea/cage_netload.py sweep           # everything for the report (2 threads)
Runs go to tools/fea/runs/netload/.  CalculiX is run in WSL with OMP_NUM_THREADS=2.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs" / "netload"
sys.path.insert(0, str(HERE))
from parse_dat import parse  # noqa: E402

# ---------------- v18 geometry (cyclorotor_v18.lsp, c18:z / c18:build-fixed) ----------------
N, R, SPAN, GAP = 4, 110.0, 250.0, 4.0
SPD_T = 7.0
Z_SPD_LO = -SPD_T / 2                       # lower spider mid-plane (-7 .. 0)
Z_SPD_HI = SPAN + 2 * GAP + SPD_T / 2       # upper spider mid-plane (258 .. 265)
Z_CRANK = -(SPD_T + 8.0 + 4.0) + 2.0        # crank mid-plane -17
ROD0, ROD_PITCH, ROD_T = -(SPD_T + 8.0 + 4.0 + 4.0 + 3.0), 5.0, 3.0   # rod 0 at -26 .. -23
Z_ROD = [ROD0 - j * ROD_PITCH + ROD_T / 2 for j in range(N)]          # -24.5, -29.5, ...
Z_SPAR_TOP = Z_SPD_HI + SPD_T / 2 + 3.0
PLATE_HI = SPAN + 2 * GAP + SPD_T + 10.0    # 275
CZ = float(os.environ.get("CART_Z0", PLATE_HI + 6.0))   # cartridge bottom: 281 (v18/S-sweep); 267 = CAD v19 (L8, hung 8 mm below the plate)
Z_BRG_LO = CZ + 2.5                         # 283.5 (v18 position) / 269.5 (CAD v19)
PUL_H = 11.0
M_PULLEY = 8.3e-6                           # t (72T x 11 PA-CF, spoked)
SPD_TH, SPD_RHO = 5.02, 3.69e-10            # 7 mm sandwich equivalent (FEA Part 3)
import os
E_SHAFT = float(os.environ.get("E_SHAFT", 110000.0))   # sensitivity overrides
SPD_TH = float(os.environ.get("SPD_TH", SPD_TH))
SHAFT_RO = float(os.environ.get("SHAFT_RO", 7.5))
SHAFT_T = float(os.environ.get("SHAFT_T", 1.0))
RHO_CF = 1.55e-9
SPAR_T = float(os.environ.get("SPAR_T", 1.0))       # spar wall: 1.0 (8 x 6), 0.8 (8 x 6.4, cut M3)
_SPAR_G = 9.44 * (16.0 - (4.0 - SPAR_T) ** 2) / (16.0 - 9.0)    # spar mass per blade scales with the wall area
BLADE_FACTOR = (_SPAR_G + float(os.environ.get("BLADE_SHELL_G", 16.3))) / _SPAR_G   # v19 L1: 14.5 g shell
THRUST, ROD_F = 12.0, 46.0
TORQUE_NMM = 930.0

CCX = "~/mamba/envs/fea/bin/ccx"


def wsl_path(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


class Model:
    def __init__(self, S: float, k_brg: float | None = None):
        self.S, self.k = S, k_brg
        self.nodes, self.elems, self.key = {}, [], {}
        self.z_brg = (Z_BRG_LO, Z_BRG_LO + S)
        cart_l = S + 5.0
        self.z_pul = CZ + cart_l + 3.0 + PUL_H / 2
        self.z_top = self.z_pul + PUL_H / 2 + 1.0
        self.build()

    # -- mesh helpers (as cage_model.py) --
    def node(self, x, y, z, share=True):
        k = (round(x, 6), round(y, 6), round(z, 6))
        if share and k in self.key:
            return self.key[k]
        i = len(self.nodes) + 1
        self.nodes[i] = (x, y, z)
        if share:
            self.key[k] = i
        return i

    def line(self, p, q, nel, eset, a=None, b=None):
        pts = [tuple(p[i] + (q[i] - p[i]) * k / (2 * nel) for i in range(3)) for k in range(2 * nel + 1)]
        ids = []
        for k, pt in enumerate(pts):
            if k == 0 and a is not None:
                ids.append(a)
            elif k == len(pts) - 1 and b is not None:
                ids.append(b)
            else:
                ids.append(self.node(*pt, share=k in (0, len(pts) - 1)))
        for e in range(nel):
            self.elems.append((len(self.elems) + 1, eset, ids[2 * e], ids[2 * e + 2], ids[2 * e + 1]))
        return ids

    def build(self):
        zl, zh = self.z_brg
        zs = sorted({0.0, Z_SPD_HI, zl, zh, self.z_pul, self.z_top})
        self.shaft = {}
        prev = self.node(0, 0, 0.0)
        self.shaft[0.0] = prev
        for z0, z1 in zip(zs[:-1], zs[1:]):
            nel = max(2, int((z1 - z0) / 6))
            ids = self.line((0, 0, z0), (0, 0, z1), nel, "ESHAFT", a=prev)
            prev = ids[-1]
            self.shaft[z1] = prev
        self.hub_lo = self.node(0, 0, Z_SPD_LO)
        self.line((0, 0, Z_SPD_LO), (0, 0, 0.0), 1, "EHUBV", a=self.hub_lo, b=self.shaft[0.0])
        hub_hi = self.shaft[Z_SPD_HI]
        tips = {}
        for lvl, z, hub in (("lo", Z_SPD_LO, self.hub_lo), ("hi", Z_SPD_HI, hub_hi)):
            ring = []
            for j in range(N):
                a = 2 * math.pi * j / N
                p14 = (14 * math.cos(a), 14 * math.sin(a), z)
                pr = (R * math.cos(a), R * math.sin(a), z)
                n14 = self.line((0, 0, z), p14, 1, "EHUB", a=hub)[-1]
                ring.append(self.line(p14, pr, 6, "EARM", a=n14)[-1])
            for j in range(N):
                self.line(self.nodes[ring[j]], self.nodes[ring[(j + 1) % N]], 6, "ERIM",
                          a=ring[j], b=ring[(j + 1) % N])
            tips[lvl] = ring
        self.spars = []
        for j in range(N):
            a = 2 * math.pi * j / N
            x, y = R * math.cos(a), R * math.sin(a)
            foot = self.line((x, y, Z_CRANK), (x, y, Z_SPD_LO), 2, "ESPAR", b=tips["lo"][j])[0]
            mid = self.line((x, y, Z_SPD_LO), (x, y, Z_SPD_HI), 24, "ESPAR", a=tips["lo"][j], b=tips["hi"][j])
            self.line((x, y, Z_SPD_HI), (x, y, Z_SPAR_TOP), 1, "ESPAR", a=tips["hi"][j])
            pin = self.line((x, y, Z_CRANK), (x, y, Z_ROD[j]), 2, "EPIN", a=foot)[-1]
            self.spars.append((foot, mid, a, pin))
        # ground nodes for bearing springs
        self.ground = []
        if self.k:
            for z in self.z_brg:
                nb = self.shaft[z]
                for d in ((1, 0), (0, 1)):
                    g = self.node(50 * d[0], 50 * d[1], z, share=False)
                    self.ground.append((nb, g))

    # -- deck writer --
    def deck(self, steps: list[str], title: str) -> str:
        L = ["*HEADING\nv18 rotor cage + net rod resultant (cage_netload.py) " + title, "*NODE"]
        L += ["%d,%.6f,%.6f,%.6f" % (i, *p) for i, p in self.nodes.items()]
        for es in sorted({e[1] for e in self.elems}):
            L.append("*ELEMENT,TYPE=B32R,ELSET=%s" % es)
            L += ["%d,%d,%d,%d" % (e[0], e[2], e[4], e[3]) for e in self.elems if e[1] == es]
        ne = len(self.elems)
        L.append("*ELEMENT,TYPE=MASS,ELSET=EMASS\n%d,%d" % (ne + 1, self.shaft[self.z_pul]))
        if self.ground:
            L.append("*ELEMENT,TYPE=SPRINGA,ELSET=ESPR")
            L += ["%d,%d,%d" % (ne + 2 + i, nb, g) for i, (nb, g) in enumerate(self.ground)]
        L.append("*ELSET,ELSET=EALL\nESHAFT,EHUB,EHUBV,EARM,ERIM,ESPAR,EPIN")
        mats = {"CF_TUBE": (E_SHAFT, 0.3, RHO_CF), "CF_SPAR": (110000.0, 0.3, RHO_CF * BLADE_FACTOR),
                "CF_PLATE": (50000.0, 0.3, SPD_RHO), "AL": (70000.0, 0.33, 2.70e-9),
                "STEEL": (210000.0, 0.3, 7.85e-9 * float(os.environ.get("EPIN_RHO_X", 1.0)))}   # v20: x1.9 carries the 684ZZ
        for m, (E, nu, rho) in mats.items():
            L.append("*MATERIAL,NAME=%s\n*ELASTIC\n%g,%g\n*DENSITY\n%g" % (m, E, nu, rho))
        L += ["*BEAM SECTION,ELSET=ESHAFT,MATERIAL=CF_TUBE,SECTION=PIPE\n%g,%g\n1.,0.,0." % (SHAFT_RO, SHAFT_T),
              "*BEAM SECTION,ELSET=ESPAR,MATERIAL=CF_SPAR,SECTION=PIPE\n4.,%g\n1.,0.,0." % SPAR_T,
              "*BEAM SECTION,ELSET=EARM,MATERIAL=CF_PLATE,SECTION=RECT\n%g,6.\n0.,0.,1." % SPD_TH,
              "*BEAM SECTION,ELSET=ERIM,MATERIAL=CF_PLATE,SECTION=RECT\n%g,4.\n0.,0.,1." % SPD_TH,
              "*BEAM SECTION,ELSET=EHUB,MATERIAL=AL,SECTION=RECT\n6.,20.\n0.,0.,1.",
              "*BEAM SECTION,ELSET=EHUBV,MATERIAL=AL,SECTION=PIPE\n11.,6.\n1.,0.,0.",
              "*BEAM SECTION,ELSET=EPIN,MATERIAL=STEEL,SECTION=CIRC\n%g\n1.,0.,0." % float(os.environ.get("EPIN_R", 1.5)),
              "*MASS,ELSET=EMASS\n%g" % M_PULLEY]
        hub_g = float(os.environ.get("HUB_MASS_G", 0.0))     # detuning mass on the lower hub (axis), grams
        if hub_g > 0:
            L.append("*ELEMENT,TYPE=MASS,ELSET=EMASSHUB\n900000,%d\n*MASS,ELSET=EMASSHUB\n%g" % (self.hub_lo, hub_g * 1e-6))
        root_g = float(os.environ.get("SPAR_ROOT_MASS_G", 0.0))   # v21.1 spar root plug, lumped at its centre
        if root_g > 0:
            z_t = Z_SPD_LO + 17.5            # plug z +4..+24 in CAD (lower spider top at 0) -> centre ~14 mm above it
            ids = []
            for k, (foot, mid, a, pin) in enumerate(self.spars):
                ids.append(min(mid, key=lambda n: abs(self.nodes[n][2] - z_t)))
            L.append("*ELEMENT,TYPE=MASS,ELSET=EMASSROOT\n" + "\n".join("%d,%d" % (900100 + k, n) for k, n in enumerate(ids))
                     + "\n*MASS,ELSET=EMASSROOT\n%g" % (root_g * 1e-6))
        if self.ground:
            L.append("*SPRING,ELSET=ESPR\n\n%.1f" % self.k)   # decimal point required
        nl, nh = (self.shaft[z] for z in self.z_brg)
        L += ["*NSET,NSET=NBRG1\n%d\n*NSET,NSET=NBRG2\n%d\n*NSET,NSET=NPUL\n%d" % (nl, nh, self.shaft[self.z_pul]),
              "*NSET,NSET=NHUBLO\n%d" % self.hub_lo,
              "*NSET,NSET=NPINS\n" + ",".join(str(s[3]) for s in self.spars),
              "*NSET,NSET=NFEET\n" + ",".join(str(s[0]) for s in self.spars),
              "*NSET,NSET=NSPARMID\n" + ",".join(str(s[1][len(s[1]) // 2]) for s in self.spars)]
        if self.ground:
            L.append("*NSET,NSET=NGND\n" + ",".join(str(g) for _, g in self.ground))
            L.append("*BOUNDARY\nNGND,1,3\nNBRG1,3,3\nNPUL,6,6")
        else:
            L.append("*BOUNDARY\nNBRG1,1,3\nNBRG2,1,2\nNPUL,6,6")
        return "\n".join(L + steps) + "\n"

    def static_steps(self, rpm, f_net, f_belt):
        om2 = (rpm * 2 * math.pi / 60) ** 2
        s = ["*STEP\n*STATIC", "*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1." % om2, "*CLOAD"]
        for foot, ids, a, pin in self.spars:
            span = ids[1:-1]
            fy = THRUST / N / len(span)
            ft = TORQUE_NMM / (N * R) / len(span)
            for n in span:
                s.append("%d,1,%.6f" % (n, ft * math.sin(a)))
                s.append("%d,2,%.6f" % (n, fy - ft * math.cos(a)))
            s.append("%d,1,%.6f" % (pin, -ROD_F * math.cos(a) - f_net / N))
            s.append("%d,2,%.6f" % (pin, -ROD_F * math.sin(a)))
        if f_belt:
            s.append("%d,1,%.6f" % (self.shaft[self.z_pul], f_belt))
        s += ["*NODE PRINT,NSET=NHUBLO\nU", "*NODE PRINT,NSET=NPINS\nU", "*NODE PRINT,NSET=NFEET\nU",
              "*NODE PRINT,NSET=NBRG1\nU", "*NODE PRINT,NSET=NBRG2\nU", "*NODE PRINT,NSET=NSPARMID\nU",
              "*EL PRINT,ELSET=EALL\nS", "*NODE FILE\nU", "*EL FILE\nS", "*END STEP",
              "*STEP,PERTURBATION\n*FREQUENCY\n12\n*NODE FILE\nU\n*END STEP"]
        return s

    def campbell_steps(self, rpm):
        w2 = (rpm * 2 * math.pi / 60) ** 2
        return ["*STEP\n*STATIC\n*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*END STEP" % w2,
                "*STEP,PERTURBATION\n*FREQUENCY,STORAGE=YES\n16\n*END STEP",
                "*STEP,PERTURBATION\n*COMPLEX FREQUENCY,CORIOLIS\n10\n"
                "*DLOAD\nEALL,CENTRIF,%.3f,0.,0.,0.,0.,0.,1.\n*END STEP" % w2]


def run_ccx(job: str):
    RUNS.mkdir(parents=True, exist_ok=True)
    cmd = "cd '%s' && OMP_NUM_THREADS=2 OMP_THREAD_LIMIT=2 %s -i %s > %s.log 2>&1; echo exit $?" % (
        wsl_path(RUNS), CCX, job, job)
    out = subprocess.run(["wsl", "-e", "bash", "-lc", cmd], capture_output=True, text=True)
    if "exit 0" not in out.stdout:
        raise RuntimeError("ccx failed for %s: %s %s" % (job, out.stdout, out.stderr))


NUM = r"[-+]?\d*\.?\d+(?:[EeDd][-+]?\d+)?"


def eig_tables(dat: Path):
    """Return (real-mode Hz list from the first table, complex-mode Hz list from the second)."""
    tabs, cur = [], None
    for line in dat.read_text(errors="replace").splitlines():
        s = line.strip()
        if s.startswith("E I G E N V A L U E"):
            cur = []
            tabs.append(cur)
            continue
        if s.startswith("P A R T I C I P") or s.startswith("S T E P"):
            cur = None
            continue
        p = s.split()
        if cur is not None and p and p[0].isdigit():
            if len(p) == 5:       # real: eig, rad, Hz, imag
                cur.append(float(p[3]))
            elif len(p) == 4:     # complex: rad, Hz, imag
                cur.append(float(p[2]))
    return tabs


def static_case(S, f_net, rpm=2290.0, belt=100.0, k=None):
    m = Model(S, k)
    job = "st_S%d_F%d_B%d%s_%d%s" % (S, f_net, belt, "_k%d" % k if k else "", rpm, os.environ.get("TAG", ""))
    (RUNS / (job + ".inp")).parent.mkdir(parents=True, exist_ok=True)
    (RUNS / (job + ".inp")).write_text(m.deck(m.static_steps(rpm, f_net, belt), job))
    run_ccx(job)
    r = parse(RUNS / (job + ".dat"), RUNS / (job + ".inp"))
    d = r["disp"]

    def mean_xy(key):
        v = d[key]
        return (sum(a for _, a, _, _ in v) / len(v), sum(b for _, _, b, _ in v) / len(v))

    out = dict(job=job, S=S, F_net=f_net, belt=belt, rpm=rpm, k=k,
               hub_lo=mean_xy("NHUBLO"), pins=mean_xy("NPINS"), feet=mean_xy("NFEET"),
               brg1=mean_xy("NBRG1"), brg2=mean_xy("NBRG2"),
               smax={kk: v[0] for kk, v in r["smax"].items()},
               modes_prestressed=r["freq"][:12])
    if k:   # spring reactions = k * u at the bearing nodes
        out["R_brg1"] = math.hypot(*out["brg1"]) * k
        out["R_brg2"] = math.hypot(*out["brg2"]) * k
    return out


def campbell_case(S, rpm, k=None):
    m = Model(S, k)
    job = "cb_S%d%s_%d%s" % (S, "_k%d" % k if k else "", rpm, os.environ.get("TAG", ""))
    (RUNS / (job + ".inp")).write_text(m.deck(m.campbell_steps(rpm), job))
    run_ccx(job)
    tabs = eig_tables(RUNS / (job + ".dat"))
    return dict(job=job, S=S, rpm=rpm, k=k, real=tabs[0] if tabs else [], complex=tabs[1] if len(tabs) > 1 else [])


K_BRG = 15000.0      # N/mm per bearing per direction, 6802 at ~300-700 N [HYP, Hertz order]
SHAFTS = {"s15": (7.5, 1.0), "s20": (10.0, 1.0)}   # 15x13 (v18), 20x18 (stiffening option)
RPMS = tuple(int(x) for x in os.environ.get("RPMS", "1500,1700,1880,2000,2141,2290,2400").split(","))


def sweep():
    """All runs for FEA_report_v19_netload.md.  Results -> runs/netload/netload_results.json."""
    global SHAFT_RO, SHAFT_T
    res = {"static": [], "campbell": []}
    plan = [("s15", S) for S in (20, 40, 45, 50)] + [("s20", 40)]
    for tag, S in plan:
        SHAFT_RO, SHAFT_T = SHAFTS[tag]
        os.environ["TAG"] = "_" + tag
        for k in (None, K_BRG):
            for f, belt in ((0, 100.0), (35, 100.0), (60, 100.0), (60, 130.0)):
                r = static_case(S, f, belt=belt, k=k)
                r["shaft"] = tag
                res["static"].append(r)
            for rpm in RPMS:
                r = campbell_case(S, rpm, k=k)
                r["shaft"] = tag
                res["campbell"].append(r)
        print("done", tag, S, flush=True)
    os.environ["TAG"] = ""
    (RUNS / "netload_results.json").write_text(json.dumps(res, indent=1))
    return res


def sweep_final():
    """CAD v19 as frozen: 6802 at 269.5 / 319.5 (L8), blade shell 14.5 g (L1), S = 50.
    Run with CART_Z0=267 BLADE_SHELL_G=14.5 in the environment -> runs/netload/netload_final.json."""
    assert abs(CZ - 267.0) < 1e-9, "set CART_Z0=267 (and BLADE_SHELL_G=14.5)"
    os.environ["TAG"] = os.environ.get("FINAL_TAG", "_v19f")
    res = {"static": [], "campbell": []}
    for k in (None, K_BRG):
        for f, belt in ((0, 100.0), (35, 100.0), (60, 100.0), (60, 130.0)):
            r = static_case(50, f, rpm=float(os.environ.get("RATED", 2290)), belt=belt, k=k); r["shaft"] = "v19f"; res["static"].append(r)
        for rpm in RPMS:
            r = campbell_case(50, rpm, k=k); r["shaft"] = "v19f"; res["campbell"].append(r)
    (RUNS / ("netload_final%s.json" % os.environ.get("FINAL_TAG", ""))).write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "final":
        sweep_final()
        sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["static", "campbell", "sweep"])
    ap.add_argument("S", nargs="?", type=float, default=20)
    ap.add_argument("x", nargs="?", type=float, default=35)
    ap.add_argument("--springs", type=float, default=None)
    ap.add_argument("--belt", type=float, default=100.0)
    ap.add_argument("--rpm", type=float, default=2290.0)
    a = ap.parse_args()
    if a.mode == "static":
        print(json.dumps(static_case(int(a.S), int(a.x), a.rpm, a.belt, a.springs), indent=1))
    elif a.mode == "campbell":
        print(json.dumps(campbell_case(int(a.S), int(a.x), a.springs), indent=1))
    else:
        sweep()
