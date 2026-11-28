"""Post-processing of the cross-pin FE runs (build_crank_xpin.py; CAD v21.3 checklist item 17).

  python post_xpin.py key    crank_v213x_key_L1 crank_v213x_key_L2_it         (model b: pin as key, decides)
  python post_xpin.py bonded crank_v213x_bonded_L1 crank_v213x_bonded_L2_it   (model a: load sharing only)

Reads the *SECTION PRINT blocks of decks/<job>.dat (CalculiX 2.21: "total surface force (fx,fy,fz) and moment about
the origin"). The surface force of a section is the force ON the elements that define the surface FROM the other
side. SXPP / SXPM are faces of the pin's ring pieces on r = 4.05, SXQP / SXQM faces of its wall pieces on r = 3.2, so
  force of the pin on the crank ring  = F(SXP)
  force of the pin on the spar wall   = F(SXQ) - F(SXP)
  shear across the pin's shear plane  = the x, z part of F(SXP) (y, along the pin, is its axial force)
Checks: F(SXQP) + F(SXQM) ~ 0 (the piece across the hollow carries no outside load); the pin load is compared with
xpin_statics.py bound A (the pin carries all of Tz and Mx).
Capacities follow the team's maker-ratings rule (Atharva's session, 28 Nov 2026); see CAPACITY below.
Writes post_xpin_<model>.json.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import build_crank_xpin as BX
import common as C
import post_ccx as P
import xpin_statics as XS

D_PIN = 1.5
T_RING = C.CRANK_W / 2 - C.SPAR_BORE_R          # 0.95 mm
T_SPAR = C.SPAR_RO - C.SPAR_RI                  # 0.80 mm real wall (the model's 0.85 includes the bond line)
E_END = BX.Z0 - BX.Z_SPAR_BOT                    # 5.25 mm, hole centre to the spar end (CAD item 17b; 2.25 mm before)
TARGET = 1.5
# Capacities. Each value names its source; None = not yet sourced (the factor is then not printed).
CAPACITY = dict(
    pin_per_plane_N=dict(value=0.5 * 400 * 4.4482216, src="ISO 8734 / DIN 6325 m6 dia 1.5, HRC 58: minimum double-shear "
                         "breaking strength 400 lbf (McMaster-Carr dowel-pin listing; 700 lbf for some lengths, the lower "
                         "value used), half per shear plane"),
    ring_bearing_MPa=dict(value=C.MAT["AL7075"]["Sy"], src="7075-T6 tensile yield 503 MPa (ASM typical, common.py), used "
                          "as a lower bound of the bearing yield F_bry, which is higher at e/D >= 1.5 (MMPDS value not "
                          "obtained)"),
    spar_bearing_MPa=dict(value=98.08 * 6.894757, src="Typical published value (not a property of our tube): quasi-isotropic carbon/epoxy, "
                          "single-shear bearing 2 % offset strength, RTD, B-basis 98.08 ksi (mean 109.89 ksi); NCAMP "
                          "NCP-RP-2009-028 Rev B (Hexcel 8552 IM7 unidirectional), Table 5-26, SSB1. The spar is a custom "
                          "roll-wrap of unknown layup, pinned without clamp-up, so its strength may be lower"),
    spar_shearout_MPa=dict(value=12.76 * 6.894757, src="Typical published value (not a property of our tube): lamina in-plane shear strength, "
                           "RTD, B-estimate 12.76 ksi (mean 13.22 ksi); NCAMP NCP-RP-2009-028 Rev B, Table 4-10 (IPS). "
                           "Matrix-dominated shear along the fibres: a lower bound for a +-45-rich wall, realistic for a "
                           "0-deg-rich roll-wrap"),
)
SECS = ("SXPP", "SXPM", "SXQP", "SXQM")


def read_sections(dat):
    """{(surface, time): dict(F=(3,), M=(3,), cg=(3,), n=(3,), stats=(5,))} from a CalculiX .dat file."""
    out, cur, want, vals = {}, None, None, {}
    lines = Path(dat).read_text(errors="replace").splitlines()
    num = re.compile(r"^\s*[-+0-9.Ee\s]+$")
    for line in lines:
        low = line.strip().lower()
        m = re.match(r"statistics for surface set (\S+) and time\s+(\S+)", low)
        if m:
            if cur:
                out[cur] = vals
            cur, vals, want = (m.group(1).upper(), float(m.group(2))), {}, None
            continue
        if cur is None:
            continue
        if low.startswith("total surface force"):
            want = "FM"
        elif low.startswith("center of gravity and mean normal"):
            want = "CN"
        elif low.startswith("moment about the center of gravity"):
            want = "MC"
        elif low.startswith("area, normal force"):
            want = "ST"
        elif low and num.match(low) and want:
            v = [float(x) for x in low.split()]
            if want == "FM":
                vals["F"], vals["M"] = np.array(v[:3]), np.array(v[3:6])
            elif want == "CN":
                vals["cg"], vals["n"] = np.array(v[:3]), np.array(v[3:6])
            elif want == "MC":
                vals["Mcg"] = np.array(v[:3])
            elif want == "ST":
                vals["stats"] = np.array(v[:5])
            want = None
        elif low and not num.match(low):
            want = None if not low.startswith(("total", "center", "moment", "area")) else want
    if cur:
        out[cur] = vals
    return out


def step_forces(dat, nsteps):
    """Per step k = 1..nsteps the section forces at the end of the step (time = k)."""
    S = read_sections(dat)
    res = []
    for k in range(1, nsteps + 1):
        row = {}
        for s in SECS:
            hits = [v for (name, t), v in S.items() if name == s and abs(t - k) < 1e-6]
            if not hits:
                raise RuntimeError("%s: no section output for %s at the end of step %d" % (dat, s, k))
            row[s] = hits[-1]["F"]
        res.append(row)
    return res


def joint_quantities(row):
    """Shear per plane, wall bearing and shear-out loads from one set of section forces (N)."""
    q = {}
    for side in ("P", "M"):
        Fp, Fq = row["SXP" + side], row["SXQ" + side]
        Fw = Fq - Fp                                   # pin on the spar wall
        q["V" + side] = float(math.hypot(Fp[0], Fp[2]))
        q["axial" + side] = float(Fp[1])
        q["Fring" + side] = Fp.tolist()
        q["Fwall" + side] = Fw.tolist()
        q["Vwall" + side] = float(math.hypot(Fw[0], Fw[2]))
        q["so" + side] = float(max(0.0, -Fw[2]))      # push toward the spar end (-z)
    q["hollow_residual"] = float(np.linalg.norm(row["SXQP"] + row["SXQM"]))
    q["V"] = max(q["VP"], q["VM"])
    q["Vwall"] = max(q["VwallP"], q["VwallM"])
    q["so"] = max(q["soP"], q["soM"])
    return q


def stresses(q):
    return dict(pin_tau=q["V"] / (math.pi * D_PIN ** 2 / 4), ring_bearing=q["V"] / (D_PIN * T_RING),
                spar_bearing=q["Vwall"] / (D_PIN * T_SPAR),
                shearout_centre=q["so"] / (2 * E_END * T_SPAR),
                shearout_edge=q["so"] / (2 * (E_END - D_PIN / 2) * T_SPAR))


def factors(q, s):
    cap = {k: v["value"] for k, v in CAPACITY.items()}
    f = {}
    if cap["pin_per_plane_N"]:
        f["pin"] = cap["pin_per_plane_N"] / q["V"]
    if cap["ring_bearing_MPa"]:
        f["ring_bearing"] = cap["ring_bearing_MPa"] / s["ring_bearing"]
    if cap["spar_bearing_MPa"]:
        f["spar_bearing"] = cap["spar_bearing_MPa"] / s["spar_bearing"]
    if cap["spar_shearout_MPa"] and s["shearout_edge"] > 0:
        f["spar_shearout_centre"] = cap["spar_shearout_MPa"] / s["shearout_centre"]
        f["spar_shearout_edge"] = cap["spar_shearout_MPa"] / s["shearout_edge"]
    return f


def post_key(jobs):
    out = {}
    for job in jobs:
        base = job[:-3] if job.endswith("_it") else job
        meta = json.loads((C.DECKS / (base + ".json")).read_text())
        rows = step_forces(C.DECKS / (job + ".dat"), len(meta["steps"]))
        res = []
        for st, row in zip(meta["steps"], rows):
            q = joint_quantities(row)
            s = stresses(q)
            res.append(dict(label=st["label"], case=st["case"], az=st["az"], statics=dict(
                Tz=st["Tz"], Mx=st["Mx"], My=st["My"], Fx=st["Fx"], Fy=st["Fy"], VA=st["VA"]),
                share_of_boundA=q["V"] / st["VA"], q=q, stress_MPa=s, factors=factors(q, s)))
        out[job] = dict(n_nodes=meta["n_nodes"], steps=res)
        print("%s (%d nodes)" % (job, meta["n_nodes"]))
        for r in res:
            q, s = r["q"], r["stress_MPa"]
            print("  %-42s V %5.1f / %5.1f N (bound A %5.1f, %3.0f %%)  wall %5.1f N  shear-out %5.1f N  axial %+6.1f / %+6.1f"
                  "  | pin %5.0f  ring %5.0f  spar %5.0f  so %4.0f-%4.0f MPa  hollow res %.2f N  %s" % (
                      r["label"], q["VP"], q["VM"], r["statics"]["VA"], 100 * r["share_of_boundA"], q["Vwall"], q["so"],
                      q["axialP"], q["axialM"], s["pin_tau"], s["ring_bearing"], s["spar_bearing"], s["shearout_centre"],
                      s["shearout_edge"], q["hollow_residual"],
                      " ".join("%s %.2f" % kv for kv in r["factors"].items())))
    C.write_json(C.HERE / "post_xpin_key.json", dict(capacity=CAPACITY, target=TARGET, jobs=out))


def post_bonded(jobs):
    out = {}
    cases = sorted(p.name[len("per_blade_L115p08_"):-4] for p in P.LOADS.glob("per_blade_L115p08_*.csv"))
    for job in jobs:
        base = job[:-3] if job.endswith("_it") else job
        meta = json.loads((C.DECKS / (base + ".json")).read_text())
        names = [u["name"] for u in meta["unit_cases"]]
        rows = step_forces(C.DECKS / (job + ".dat"), len(names))
        Fu = {n: r for n, r in zip(names, rows)}
        res = {}
        mp = XS.mass_props()
        for case in cases:
            for b in (1, 2, 3, 4):
                az, co = P.crank_coeffs(case, b)
                _, J = XS.joint_loads(case, b, mp)
                VA = np.hypot(np.abs(J["Tz"]), np.abs(J["Mx"])) / (2 * XS.R_SHEAR)
                tot = {s: sum(np.asarray(co[n])[:, None] * Fu[n][s][None, :] for n in co) + Fu["PF"][s][None, :]
                       for s in SECS}                  # press fit p6 (scale 1) as a constant
                V = np.maximum(np.hypot(tot["SXPP"][:, 0], tot["SXPP"][:, 2]), np.hypot(tot["SXPM"][:, 0], tot["SXPM"][:, 2]))
                i = int(V.argmax())
                res["%s blade%d" % (case, b)] = dict(V_max=float(V[i]), az=float(az[i]), VA_at=float(VA[i]),
                                                     share=float(V[i] / VA[i]))
        out[job] = res
        worst = max(res.items(), key=lambda kv: kv[1]["V_max"])
        des = res["%s blade4" % P.DESIGN]
        print("%s: design blade 4 pin shear %.1f N at az %.0f (%.0f %% of bound A); largest %.1f N (%s, %.0f %%)" % (
            job, des["V_max"], des["az"], 100 * des["share"], worst[1]["V_max"], worst[0], 100 * worst[1]["share"]))
    C.write_json(C.HERE / "post_xpin_bonded.json", dict(jobs=out))


if __name__ == "__main__":
    kind, jobs = sys.argv[1], sys.argv[2:]
    {"key": post_key, "bonded": post_bonded}[kind](jobs)
