"""Crank-spar joint loads over the revolution, for the dia-1.5 cross-pin of CAD v21.3 checklist item 17 (28 Nov 2026).

  python xpin_statics.py            -> prints the table and writes xpin_statics.json

Statics only (no FE): the crank + crank pin are one free body joined to the spar at the bore. For every load case,
blade and instant, the loads of the crank deck's unit cases (build_crank.py) are summed with the coefficients of
post_ccx.crank_coeffs and reduced to the joint centre (spar axis, crank mid-thickness z -17.25, where the cross-pin
sits). Crank local frame: spar axis x = y = 0, crank arm along +x, cross-pin along y.

  T_z  torque about the spar axis        -> the pin carries it as tangential shear, V_t = T_z / (2 r) per shear plane
  M_x  moment about the crank-arm axis   -> axial couple at y = +-r: the pin can carry it, V_a = M_x / (2 r)
  M_y  moment about the pin axis         -> the pin cannot resist it: bore contact (or the bond) carries it
  F_x  force along the arm               -> mostly bore bearing; upper bound puts F_x / 2 on each pin shear plane
  F_y  force along the pin               -> bore bearing (the pin only by friction)
r = 4.05 mm is the bore radius, i.e. the ring / spar interface where the two shear planes of the pin lie.
Bound A: the pin alone carries T_z and M_x (bond not credited, bore contact takes F_x, F_y, M_y).
Bound B: as A, plus F_x / 2 on each shear plane (no bore contact for F_x at all): an upper bound.
The FE model with frictionless bore contact (model b) gives the real split between these bounds.
"""
from __future__ import annotations

import json
import math

import numpy as np

import common as C
import post_ccx as P

R_SHEAR = C.SPAR_BORE_R                 # 4.05 mm, shear planes of the cross-pin
Z0 = 0.5 * (C.Z_CRANK_BOT + C.Z_CRANK_TOP)   # -17.25, cross-pin axis
XP = C.CRANK_L


def mass_props():
    """Crank (7075) and crank pin (steel) masses and centroids, from the solids of build_crank.py (v213).
    The chamfer cone is ignored for the centroid (0.1 % of the crank volume); the AL unit-case totals of the L2 deck
    (sum F_y, sum M_z) are used to check the first and second moments."""
    R5 = C.CRANK_W / 2
    t = C.Z_CRANK_TOP - C.Z_CRANK_BOT
    parts = [  # (area, x centroid) of the crank section
        (XP * C.CRANK_W, XP / 2),
        (math.pi * R5 ** 2 / 2, -4 * R5 / (3 * math.pi)),
        (math.pi * R5 ** 2 / 2, XP + 4 * R5 / (3 * math.pi)),
        (-math.pi * C.SPAR_BORE_R ** 2, 0.0),
        (-math.pi * C.PIN_R ** 2, XP),
    ]
    A = sum(a for a, x in parts)
    xc = sum(a * x for a, x in parts) / A
    m_c = A * t * C.MAT["AL7075"]["rho"]
    lp = C.Z_PIN_TOP - C.Z_PIN_BOT["v213"]
    m_p = math.pi * C.PIN_R ** 2 * lp * C.MAT["STEEL"]["rho"]
    zp = 0.5 * (C.Z_PIN_TOP + C.Z_PIN_BOT["v213"])
    meta = json.loads((C.DECKS / "crank_v213_L2.json").read_text())
    al = next(u for u in meta["unit_cases"] if u["name"] == "AL")["info"]
    Iz = -al["sum_Mz"] / C.UNIT_ALPHA          # t mm^2, from the FE nodal loads
    first = -al["sum_F"][1] / C.UNIT_ALPHA     # sum m x, t mm
    return dict(m_c=m_c, xc=xc, zc=Z0, m_p=m_p, xp=XP, zp=zp, Iz=Iz, first_moment_fe=first,
                first_moment_hand=m_c * xc + m_p * XP)


def joint_loads(case, blade, mp):
    az, co = P.crank_coeffs(case, blade)
    zs = C.BRG684_ZC[blade - 1]
    Fx_s, Fy_s = co["B%dX" % blade], co["B%dY" % blade]
    ax = co["GX"] * C.UNIT_ACC; ay = co["GY"] * C.UNIT_ACC          # body accelerations, mm/s^2 (inertia, -a_P)
    w2 = co["CF"] * C.UNIT_W2; al = co["AL"] * C.UNIT_ALPHA
    dzp = mp["zp"] - Z0                                              # pin centroid below the joint (-11.5)
    dzs = zs - Z0                                                    # seat below the joint
    mc, mpn = mp["m_c"], mp["m_p"]
    # forces on the free body (N): seat + uniform acceleration + centrifugal + angular acceleration
    Fx = Fx_s + (mc + mpn) * ax + w2 * (mc * mp["xc"] + mpn * XP)
    Fy = Fy_s + (mc + mpn) * ay - al * (mc * mp["xc"] + mpn * XP)
    # moments about the joint centre (0, 0, Z0); the crank's own loads act at z = Z0
    Tz = (XP * Fy_s + (mc * mp["xc"] + mpn * XP) * ay - al * mp["Iz"])
    Fy_pin = mpn * ay - al * mpn * XP
    Fx_pin = mpn * ax + w2 * mpn * XP
    Mx = -(dzs * Fy_s + dzp * Fy_pin)
    My = dzs * Fx_s + dzp * Fx_pin
    return az, dict(Fx=Fx, Fy=Fy, Tz=Tz, Mx=Mx, My=My)


def main():
    mp = mass_props()
    print("crank %.3f g at x %.2f mm, pin %.3f g at z %.2f; I_z %.1f g mm^2; sum m x hand %.4g, FE %.4g t mm"
          % (mp["m_c"] * 1e6, mp["xc"], mp["m_p"] * 1e6, mp["zp"], mp["Iz"] * 1e6, mp["first_moment_hand"],
             mp["first_moment_fe"]))
    out = dict(mass=mp, r_shear=R_SHEAR, z_joint=Z0, cases={})
    for case in sorted(P.LOADS.glob("per_blade_L115p08_*.csv")):
        name = case.name[len("per_blade_L115p08_"):-4]
        rows = {}
        for b in (1, 2, 3, 4):
            az, J = joint_loads(name, b, mp)
            Vt = np.abs(J["Tz"]) / (2 * R_SHEAR)
            Va = np.abs(J["Mx"]) / (2 * R_SHEAR)
            VA = np.hypot(Vt, Va)
            VB = np.hypot(Vt + 0.5 * np.abs(J["Fx"]), Va)
            iA, iB = int(VA.argmax()), int(VB.argmax())
            rows["blade%d" % b] = dict(
                VA_max=float(VA[iA]), az_A=float(az[iA]), Tz_A=float(J["Tz"][iA]), Mx_A=float(J["Mx"][iA]),
                VB_max=float(VB[iB]), az_B=float(az[iB]), Fx_B=float(J["Fx"][iB]),
                Tz_max=float(np.abs(J["Tz"]).max()), Mx_max=float(np.abs(J["Mx"]).max()),
                My_max=float(np.abs(J["My"]).max()), Fx_max=float(np.abs(J["Fx"]).max()),
                Fy_max=float(np.abs(J["Fy"]).max()))
        out["cases"][name] = rows
    C.write_json(C.HERE / "xpin_statics.json", out)
    print("%-34s %-6s %9s %9s %9s %9s %9s %9s %9s" % ("case", "blade", "Tz Nmm", "Mx Nmm", "My Nmm", "Fx N",
                                                       "VA N", "VB N", "az_A"))
    for name, rows in out["cases"].items():
        for b, r in rows.items():
            print("%-34s %-6s %9.0f %9.0f %9.0f %9.1f %9.1f %9.1f %9.1f" % (
                name, b, r["Tz_max"], r["Mx_max"], r["My_max"], r["Fx_max"], r["VA_max"], r["VB_max"], r["az_A"]))


if __name__ == "__main__":
    main()
