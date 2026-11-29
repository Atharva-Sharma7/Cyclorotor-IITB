"""Linkage load set for CAD v21.3 (task 1 of the 26 Nov 2026 re-run).  Rod length is a parameter.

Inputs (sources in README.md):
  * geometry and z levels: cad/v21_3/cyclorotor_v21_3.lsp; mass properties: mass_props_v21_3.json (STEP via gmsh);
  * blade mass cases: U16 / SF16 = 16.13 g expected-build blade (audit A07-004), uniform over the CAD solid or
    skins 12.11 g on the profile perimeter + core and end seals 3.66 g over the section + spar bond 0.36 g at r 4;
    U14 / SF14 = 14.50 g CAD blade, uniform or skin 11.13 g + core 3.37 g (audit A04, the 25 Nov basis);
  * crank with its Ø4 pin bore cut (3.344 g; CAD solid 3.503 g has no bore, A07-006); equal pins 2.7128 g;
    rod 2.6380 g, CG 54.756 mm from C, Izz_G 4090 g mm2 (STEP); 684ZZ 1.0 g [HYP] on the rod side;
  * aero: per-blade CFD force and pivot moment (cfd_blade_loads.py npz) x span/depth x (rpm/rpm_cfd)^2 x factor;
  * pivot friction mu (0.09 greased) on r 4 mm.
Usage:
  python -P -E -B linkage_loads.py --rod 115.08 --aero aero_og_prod_r2_h36.npz --tag L115p08
  python -P -E -B linkage_loads.py --rod 113.5 --aero none --tag L113p5_inertia     (until rod1135 CFD exists)
Writes loads_<tag>.json, per_blade_<tag>_<case>.csv, rotor_<tag>_<case>.csv in this folder.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linkage_model as lm  # noqa: E402

MP = json.loads((HERE / "mass_props_v21_3.json").read_text())
B1 = MP["blades"][0]["parts"]
SEC = lm.blade_section()
G2KG, MM = 1e-3, 1e-3

Z_C = [-25.5e-3, -30.5e-3, -35.5e-3, -40.5e-3]     # 684ZZ centres, blades 1-4 (STEP)
Z_E = [-25.0e-3, -30.0e-3, -35.0e-3, -40.0e-3]     # MR84ZZ centres on the eccentric pin (STEP)
Z_BOSS = -43.0e-3                                   # insert boss top (ttz -50 + TT_T 4 + BOSS_H 3)

# blade shell cases: list of (name, mass g, xi mm, J about pivot per gram mm^2) components
PER_G_SOLID = B1["blade"]["Izz_P_gmm2"] / B1["blade"]["m_g"]          # STEP blade solid, about the pivot axis
XI_SOLID = B1["blade"]["xi_mm"]
PER_G_SKIN = SEC["Jp_perim"] / SEC["perim"]
XI_SKIN = SEC["xi_perim"]
BLADES = {
    "U16": [("shell uniform", 16.13, XI_SOLID, PER_G_SOLID)],
    "SF16": [("skins", 12.11, XI_SKIN, PER_G_SKIN), ("core + end seals", 3.34 + 0.32, XI_SOLID, PER_G_SOLID),
             ("spar bond", 0.36, 0.0, 4.0 ** 2)],
    "U14": [("shell uniform", B1["blade"]["m_g"], XI_SOLID, PER_G_SOLID)],
    "SF14": [("skin", 11.13, XI_SKIN, PER_G_SKIN), ("core", B1["blade"]["m_g"] - 11.13, XI_SOLID, PER_G_SOLID)],
}


def crank_with_bore():
    c = B1["crank"]
    m_h = math.pi * 2.0 ** 2 * 4.5 * 2810e-6                       # Ø4 x 4.5 bore, 7075
    m = c["m_g"] - m_h
    S = c["m_g"] * c["xi_mm"] - m_h * 25.0
    Ip = c["Izz_P_gmm2"] - m_h * (25.0 ** 2 + 2.0 ** 2 / 2)
    return m, S / m, Ip


def pitch_body(blade_case, pin_g=None):
    parts = []
    for nm, m, xi, jpg in BLADES[blade_case]:
        Ip = m * jpg                                               # about the pivot
        parts.append(lm.Part("blade:" + nm, m * G2KG, xi * MM, 0.0, 129.0e-3, (Ip - m * xi ** 2) * G2KG * MM * MM))
    for nm in ("spar", "plug"):
        p = B1[nm]
        parts.append(lm.Part(nm, p["m_g"] * G2KG, 0.0, 0.0, p["z_mm"] * MM, p["Izz_G_gmm2"] * G2KG * MM * MM))
    m, xi, Ip = crank_with_bore()
    parts.append(lm.Part("crank", m * G2KG, xi * MM, 0.0, B1["crank"]["z_mm"] * MM, (Ip - m * xi ** 2) * G2KG * MM * MM))
    pm = B1["pin"]["m_g"] if pin_g is None else pin_g
    parts.append(lm.Part("pin", pm * G2KG, 25.0 * MM, 0.0, B1["pin"]["z_mm"] * MM, pm * 2.0 ** 2 / 2 * G2KG * MM * MM))
    return lm.PitchBody(parts)


def rod_props(L_mm):
    """CAD rod (2.0 mm strip, L 115.08): 2.6380 g, CG 54.756 mm from C, Izz_G 4090 g mm2.  Other lengths: the
    strip between the eyes (6 x 2 mm, 1550 kg/m3 = 0.0186 g/mm) is shortened or lengthened in the middle; a
    strip + two end-lump model fitted to the CAD values carries the change (labelled approximation)."""
    r = MP["blades"][0]["rod"]
    m0, xC0, JG0 = r["m_g"], r["s_from_C_mm"], r["Izz_G_gmm2"]
    if abs(L_mm - 115.08) < 1e-9:
        return m0, xC0, JG0, "CAD STEP"
    lam, L0 = 6.0 * 2.0 * 1.55e-3, 115.08
    me = (m0 * xC0 - lam * L0 ** 2 / 2) / L0
    mc = m0 - lam * L0 - me
    resid = JG0 - (lam * L0 ** 3 / 3 + me * L0 ** 2 - m0 * xC0 ** 2)
    m = lam * L_mm + mc + me
    xC = (lam * L_mm ** 2 / 2 + me * L_mm) / m
    JG = lam * L_mm ** 3 / 3 + me * L_mm ** 2 - m * xC ** 2 + resid
    return m, xC, JG, "strip + end lumps fitted to the CAD rod, strip length changed by %.2f mm" % (L_mm - L0)


def rod_body(L_mm, m_brg_g=1.0, rod_override=None):
    m, xC, JG, src = rod_props(L_mm) if rod_override is None else rod_override
    return lm.RodBody(m * G2KG, (L_mm - xC) * MM, JG * G2KG * MM * MM, m_brg_g * G2KG, L_mm * MM), src


def load_aero(path, rpm, factor, n, span=0.250):
    if path is None or factor == 0.0:
        return None, None
    d = np.load(path)
    assert len(d["az"]) == n
    s = span / float(d["depth"]) * (rpm / float(d["rpm"])) ** 2 * factor
    return np.stack([d["Fx"], d["Fy"]]) * s, d["MP"] * s


def run_case(geom, blade_case, rpm, mu, aero_path, aero_factor, n=3600, pin_g=None, rod_override=None,
             massless_rod=False):
    k = lm.Kinematics(geom, n=n)
    body = pitch_body(blade_case, pin_g)
    rod, rod_src = rod_body(geom.L, rod_override=rod_override)
    if massless_rod:
        rod = lm.RodBody(0.0, rod.s_GE, 0.0, 0.0, rod.L)
    Fa, Ma = load_aero(aero_path, rpm, aero_factor, n)
    bl = []
    for j in range(4):
        s = lm.Setup(rpm=rpm, body=body, rod=rod, z_C=Z_C[j], mu=mu, F_aero=Fa, M_aero=Ma)
        bl.append(lm.solve_blade(k, s))
    rot = lm.rotor_sum(bl, k, Z_E, Z_BOSS)
    return k, body, rod, rod_src, bl, rot


def amp(y):
    return 0.5 * (np.max(y) - np.min(y))


def summary(k, body, rod, bl, rot):
    b0 = bl[0]
    Fc = np.hypot(*b0["FC"])
    i = int(np.argmax(Fc))
    Fp = rot["Fpin"]; Fm = np.hypot(*Fp)
    Mins = np.hypot(*rot["Mins"])
    hFx, hFy = lm.harmonics(Fp[0]), lm.harmonics(Fp[1])
    ht = lm.harmonics(rot["tau"])
    lo = [np.hypot(*b["F_lo"]) for b in bl]; hi = [np.hypot(*b["F_hi"]) for b in bl]
    mpin = [np.hypot(*b["M_pin"]) for b in bl]
    out = dict(
        pitching_mass_g=body.m * 1e3, S_xi_gmm=body.S[0] * 1e6, xcg_aft_mm=-body.S[0] / body.m * 1e3,
        IP_gmm2=body.IP * 1e9, rod_mass_g=rod.m_rod * 1e3, rod_IE_gmm2=rod.IE * 1e9,
        pitch_max_deg=float(np.degrees(k.theta.max())), pitch_min_deg=float(np.degrees(k.theta.min())),
        rod_NC_max=float(b0["N_C"].max()), rod_NC_min=float(b0["N_C"].min()), rod_NE_max=float(b0["N_E"].max()),
        rod_NE_min=float(b0["N_E"].min()), rod_NC_mean=float(b0["N_C"].mean()), rod_NC_alt=float(amp(b0["N_C"])),
        rod_T_max=float(b0["T"].max()), rod_T_min=float(b0["T"].min()),
        FC_max=float(Fc.max()), FC_mean=float(Fc.mean()), FC_min=float(Fc.min()),
        FC_angle_to_crank_at_max_deg=float(np.degrees(np.arctan2(b0["FC_perp"][i], b0["FC_par"][i]))),
        FC_az_at_max_deg=float(np.degrees(k.az[i])),
        FC_par_max=float(b0["FC_par"].max()), FC_par_min=float(b0["FC_par"].min()),
        FC_perp_max=float(b0["FC_perp"].max()), FC_perp_min=float(b0["FC_perp"].min()),
        Mcs_absmax=float(np.abs(b0["M_cs"]).max()), Mcs_max=float(b0["M_cs"].max()), Mcs_min=float(b0["M_cs"].min()),
        Mcs_mean=float(b0["M_cs"].mean()), Mcs_alt=float(amp(b0["M_cs"])),
        Mcs_rod_absmax=float(np.abs(b0["M_cs_rod"]).max()),
        Froot_max=float(np.hypot(*b0["F_root"]).max()),
        Mpin_face_max_by_blade_Nm=[float(x.max()) for x in mpin],
        bush_lo_max_by_blade=[float(x.max()) for x in lo], bush_lo_mean_by_blade=[float(x.mean()) for x in lo],
        bush_hi_max_by_blade=[float(x.max()) for x in hi], bush_hi_mean_by_blade=[float(x.mean()) for x in hi],
        Mfric_absmax=float(np.abs(b0["M_f"]).max()), friction_iters=int(max(b["iters"] for b in bl)),
        pin_mean_along=hFx["mean"], pin_mean_across=hFy["mean"], pin_mean_mag=float(math.hypot(hFx["mean"], hFy["mean"])),
        pin_max=float(Fm.max()), pin_min=float(Fm.min()), pin_4P_x=hFx["A4"], pin_4P_y=hFy["A4"],
        pin_8P_x=hFx["A8"], pin_8P_y=hFy["A8"], pin_1P_x=hFx["A1"], pin_1P_y=hFy["A1"],
        pin_alt_x=float(amp(Fp[0])), pin_alt_y=float(amp(Fp[1])),
        pin_mean_dir_deg=float(math.degrees(math.atan2(hFy["mean"], hFx["mean"]))),
        rod_on_pin_max=float(max(np.hypot(*f).max() for f in rot["FEj"])),
        Mins_max=float(Mins.max()), Mins_mean_vec=[float(rot["Mins"][0].mean()), float(rot["Mins"][1].mean())],
        Mins_alt=float(max(amp(rot["Mins"][0]), amp(rot["Mins"][1]))),
        tau_mean=ht["mean"], tau_max=float(rot["tau"].max()), tau_min=float(rot["tau"].min()),
        tau_absmax=float(np.abs(rot["tau"]).max()), tau_rms=float(np.sqrt(np.mean(rot["tau"] ** 2))), tau_4P=ht["A4"],
        aC_consistency_m_s2=float(max(b["aC_check"] for b in bl)),
    )
    return out


def write_csvs(tag, case, k, bl, rot, step=10):
    sel = np.arange(0, k.n, step)
    with open(HERE / f"per_blade_{tag}_{case}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        hdr = ["az_deg", "pitch_deg", "pitch_rate_rad_s", "w_blade_rad_s", "alpha_blade_rad_s2", "w_rod_rad_s",
               "alpha_rod_rad_s2", "aP_x_m_s2", "aP_y_m_s2", "aC_x_m_s2", "aC_y_m_s2",
               "rod_T_at_pin_N", "rod_strip_N_crank_eye_N", "rod_strip_N_ecc_eye_N", "FC_x_N", "FC_y_N", "FC_par_N",
               "FC_perp_N", "FC_mag_N", "crank_x_unit", "crank_y_unit", "M_crank_spar_Nm", "M_crank_spar_rodonly_Nm",
               "F_crank_root_x_N", "F_crank_root_y_N", "M_aero_Nm", "F_aero_x_N", "F_aero_y_N", "M_friction_Nm",
               "F_on_ecc_pin_x_N", "F_on_ecc_pin_y_N"]
        for j in range(4):
            hdr += [f"bush_lo_b{j+1}_N", f"bush_hi_b{j+1}_N", f"M_pin_face_b{j+1}_Nm"]
        w.writerow(hdr)
        b0 = bl[0]
        for i in sel:
            row = [math.degrees(k.az[i]), math.degrees(k.theta[i]), b0["theta_dot"][i], b0["w_b"][i], b0["al_b"][i],
                   b0["w_r"][i], b0["al_r"][i], b0["aP"][0, i], b0["aP"][1, i], b0["aC"][0, i], b0["aC"][1, i],
                   b0["T"][i], b0["N_C"][i], b0["N_E"][i], b0["FC"][0, i], b0["FC"][1, i], b0["FC_par"][i],
                   b0["FC_perp"][i], math.hypot(*b0["FC"][:, i]), k.chat[0, i], k.chat[1, i], b0["M_cs"][i],
                   b0["M_cs_rod"][i], b0["F_root"][0, i], b0["F_root"][1, i], b0["M_aero"][i], b0["F_aero"][0, i],
                   b0["F_aero"][1, i], b0["M_f"][i], b0["FE"][0, i], b0["FE"][1, i]]
            for b in bl:
                row += [math.hypot(*b["F_lo"][:, i]), math.hypot(*b["F_hi"][:, i]), math.hypot(*b["M_pin"][:, i])]
            w.writerow(["%.6g" % x for x in row])
    with open(HERE / f"rotor_{tag}_{case}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        hdr = ["rotor_angle_deg", "F_pin_x_along_slot_N", "F_pin_y_across_slot_N", "F_pin_mag_N", "turntable_torque_Nm",
               "insert_sum_hF_x_Nm", "insert_sum_hF_y_Nm", "insert_moment_mag_Nm"]
        for j in range(4):
            hdr += [f"rod{j+1}_on_pin_x_N", f"rod{j+1}_on_pin_y_N"]
        w.writerow(hdr)
        for i in sel:
            row = [math.degrees(k.az[i]), rot["Fpin"][0, i], rot["Fpin"][1, i], math.hypot(*rot["Fpin"][:, i]),
                   rot["tau"][i], rot["Mins"][0, i], rot["Mins"][1, i], math.hypot(*rot["Mins"][:, i])]
            for f in rot["FEj"]:
                row += [f[0, i], f[1, i]]
            w.writerow(["%.6g" % x for x in row])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rod", type=float, default=115.08)
    ap.add_argument("--e", type=float, nargs="+", default=[14.0, 14.4])
    ap.add_argument("--rpm", type=float, nargs="+", default=[2495.0, 2505.0])
    ap.add_argument("--mu", type=float, nargs="+", default=[0.0, 0.09])
    ap.add_argument("--aero", default=str(HERE / "aero_og_prod_r2_h36.npz"))
    ap.add_argument("--aero_factor", type=float, nargs="+", default=[0.0, 0.85, 1.0, 1.25])
    ap.add_argument("--blades", nargs="+", default=["U16", "SF16", "U14", "SF14"])
    ap.add_argument("--tag", default=None)
    ap.add_argument("--csv_cases", nargs="*", default=None)
    a = ap.parse_args()
    aero = None if a.aero.lower() == "none" else a.aero
    if aero is None:
        a.aero_factor = [0.0]
    tag = a.tag or ("L%s" % ("%.2f" % a.rod).replace(".", "p"))
    res = dict(meta=dict(rod_mm=a.rod, aero_file=None if aero is None else Path(aero).name,
                         aero_report=None if aero is None else json.loads(str(np.load(aero)["report"])),
                         rod_props=rod_props(a.rod), Z_C_mm=[z * 1e3 for z in Z_C], Z_E_mm=[z * 1e3 for z in Z_E],
                         z_boss_mm=Z_BOSS * 1e3, z_bush_mm=[-4.0, 261.0], z_aero_mm=129.0,
                         blades={kk: [(c[0], c[1], c[2], c[3]) for c in v] for kk, v in BLADES.items()},
                         crank_with_bore=crank_with_bore(), pin_g=B1["pin"]["m_g"]),
               cases={})
    csv_cases = a.csv_cases
    for e, rpm, mu, af, bc in itertools.product(a.e, a.rpm, a.mu, a.aero_factor, a.blades):
        g = lm.Geometry(L=a.rod, e=e)
        k, body, rod, src, bl, rot = run_case(g, bc, rpm, mu, aero, af)
        name = f"{bc}_e{e:g}_n{rpm:g}_mu{mu:g}_a{af:g}"
        res["cases"][name] = dict(blade=bc, e=e, rpm=rpm, mu=mu, aero_factor=af, **summary(k, body, rod, bl, rot))
        if csv_cases is None or name in csv_cases:
            if (csv_cases is not None) or (e == 14.0 and af in (1.0, 0.0) and bc in ("U16", "SF16") and rpm == 2505.0):
                write_csvs(tag, name, k, bl, rot)
    (HERE / f"loads_{tag}.json").write_text(json.dumps(res, indent=1))
    print("wrote", f"loads_{tag}.json", len(res["cases"]), "cases")


if __name__ == "__main__":
    main()
