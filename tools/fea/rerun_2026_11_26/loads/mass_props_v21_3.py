"""Mass properties of the v21.3 linkage parts, read from the CAD STEP (gmsh / OpenCASCADE import, no meshing).

For every blade j at the STEP pose: blade shell, spar, root plug, crank, crank pin, rod, 684ZZ and MR84ZZ solids.
Returns mass (CSV / LISP densities), centre of gravity, inertia about the CG, and, in the blade body frame
(origin at the pivot P_j, xi along the crank = chord towards the leading edge, eta = z x xi), the in-plane first
moment and the polar moment about the pivot axis.  The rods are given about the eccentric-eye axis E.

Also checks the four-bar of linkage_model.py against the CAD (crank-pin centres at the STEP pose) and the
STEP blade centroid against the 40-point NACA 0015 polygon used in linkage_model.py.

Usage (from anywhere):  python -I -B mass_props_v21_3.py      -> mass_props_v21_3.json (this folder)
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import gmsh  # noqa: E402
import linkage_model as lm  # noqa: E402

REPO = HERE.parents[3]
STEP = REPO / "cad" / "v21_3" / "cyclorotor_v21_3.stp"

# densities, g/mm^3 (cyclorotor_v21_3.lsp C211_RHO); bought bearings carry their catalogue mass (LISP C211_*_G)
RHO = {"BLADE": 129e-6, "CFRP": 1550e-6, "AL7075": 2810e-6, "STEEL": 7850e-6}
CAT = {"684ZZ": 1.0, "MR84ZZ": 0.55}


def solids():
    gmsh.initialize()
    gmsh.option.setNumber("General.Verbosity", 1)
    gmsh.option.setNumber("General.NumThreads", 1)
    o = gmsh.model.occ
    vols = o.importShapes(str(STEP))
    o.synchronize()
    out = []
    for d, t in vols:
        if d != 3:
            continue
        V = o.getMass(d, t)
        c = np.array(o.getCenterOfMass(d, t))
        J = np.array(o.getMatrixOfInertia(d, t)).reshape(3, 3)     # unit density, about the CG (checked below)
        bb = np.array(o.getBoundingBox(d, t))
        out.append(dict(tag=t, V=V, c=c, J=J, bb=bb))
    # self-test of the inertia convention on a cylinder r 2, h 10 along z at an offset
    tc = o.addCylinder(30.0, 0.0, 0.0, 0.0, 0.0, 10.0, 2.0)
    o.synchronize()
    Jc = np.array(o.getMatrixOfInertia(3, tc)).reshape(3, 3)
    Vc = o.getMass(3, tc)
    gmsh.finalize()
    Izz_expect = Vc * 2.0 ** 2 / 2.0                                 # about its own axis
    Ixx_expect = Vc * (3 * 2.0 ** 2 + 10.0 ** 2) / 12.0
    assert abs(Jc[2, 2] - Izz_expect) < 1e-6 * Izz_expect, ("Izz convention", Jc[2, 2], Izz_expect)
    assert abs(Jc[0, 0] - Ixx_expect) < 1e-6 * Ixx_expect, ("about CG?", Jc[0, 0], Ixx_expect)
    return out


def classify(S):
    """Identify the linkage solids by volume (hand formulas, mm^3)."""
    ref = {
        "blade": None,                                           # largest prism, ~112 400 mm^3
        "spar": math.pi * (4.0 ** 2 - 3.2 ** 2) * 287.5,
        "plug": math.pi * (3.2 ** 2 - 2.0 ** 2) * 20.0,
        "pin": math.pi * 2.0 ** 2 * 27.5,
        "684ZZ": math.pi * (4.5 ** 2 - 2.0 ** 2) * 4.0,
        "MR84ZZ": math.pi * (4.0 ** 2 - 2.0 ** 2) * 3.0,
        "crank": (25 * 10 + math.pi * 25) * 4.5 - math.pi * 4.05 ** 2 * 4.5,
        "rod": 1701.9,
    }
    found = {k: [] for k in ref}
    for s in S:
        if 1.0e5 < s["V"] < 1.3e5 and s["bb"][5] - s["bb"][2] > 249:
            found["blade"].append(s)
            continue
        for k, v in ref.items():
            if v and abs(s["V"] - v) < 0.01 * v:
                found[k].append(s)
                break
    return found


def main():
    S = solids()
    F = classify(S)
    for k, v in F.items():
        assert len(v) == 4, (k, len(v), [round(s["V"], 1) for s in v])
    g = lm.Geometry()                                             # v21.3: R 110, a 25, L 115.08, e 14, eps 0
    # STEP pose: find the rotor angle psi whose crank-pin centres match the CAD pins best (expected 0)
    pins = np.array([s["c"][:2] for s in F["pin"]])

    def pin_err(psi):
        k = lm.Kinematics(g, n=4, az0=psi)
        C = k.C.T                                                 # blade j at az = psi + j pi/2
        return max(np.min(np.linalg.norm(pins - c, axis=1)) for c in C)

    psis = np.radians(np.arange(0, 360, 1.0))
    psi0 = psis[int(np.argmin([pin_err(p) for p in psis]))]
    from scipy.optimize import minimize_scalar
    r = minimize_scalar(pin_err, bounds=(psi0 - 0.02, psi0 + 0.02), method="bounded", options=dict(xatol=1e-10))
    psi0 = float(r.x)
    kin = lm.Kinematics(g, n=4, az0=psi0)
    res = dict(step=str(STEP.relative_to(REPO)), pose_rotor_angle_deg=math.degrees(psi0),
               crank_pin_fit_max_err_mm=float(r.fun), blades=[])
    for j in range(4):
        P = kin.P[:, j]; C = kin.C[:, j]
        ch = kin.chat[:, j]; nh = np.array([-ch[1], ch[0]])
        E = np.array([g.e * math.cos(g.eps), g.e * math.sin(g.eps)])

        def near(lst, xy):
            return min(lst, key=lambda s: np.linalg.norm(s["c"][:2] - xy))

        parts = {"blade": near(F["blade"], P + (-13.0) * ch), "spar": near(F["spar"], P), "plug": near(F["plug"], P),
                 "crank": near(F["crank"], P + 14.0 * ch), "pin": near(F["pin"], C), "684ZZ": near(F["684ZZ"], C)}
        dens = {"blade": RHO["BLADE"], "spar": RHO["CFRP"], "plug": RHO["CFRP"], "crank": RHO["AL7075"],
                "pin": RHO["STEEL"]}
        bl = dict(j=j + 1, pivot_mm=P.tolist(), crank_pin_mm=C.tolist(), chat=ch.tolist(), parts={})
        for name, s in parts.items():
            m = CAT[name] if name in CAT else dens[name] * s["V"]
            rho = m / s["V"]
            r_ip = s["c"][:2] - P
            xi, eta = float(r_ip @ ch), float(r_ip @ nh)
            Jg = s["J"] * rho
            Izz_P = float(Jg[2, 2] + m * (xi ** 2 + eta ** 2))
            bl["parts"][name] = dict(V_mm3=s["V"], m_g=m, xi_mm=xi, eta_mm=eta, z_mm=float(s["c"][2]),
                                     zmin=float(s["bb"][2]), zmax=float(s["bb"][5]),
                                     Izz_G_gmm2=float(Jg[2, 2]), Izz_P_gmm2=Izz_P,
                                     Sxi_gmm=m * xi, Seta_gmm=m * eta)
        # rod: about the eccentric eye axis E, along the rod
        rod = min(F["rod"], key=lambda s: np.linalg.norm(s["c"][:2] - 0.5 * (C + E)))
        m = RHO["CFRP"] * rod["V"]
        u = (C - E) / np.linalg.norm(C - E)
        d = rod["c"][:2] - E
        bl["rod"] = dict(V_mm3=rod["V"], m_g=m, s_from_E_mm=float(d @ u), off_axis_mm=float(d @ np.array([-u[1], u[0]])),
                         s_from_C_mm=float(np.linalg.norm(C - E) - d @ u), z_mm=float(rod["c"][2]),
                         Izz_G_gmm2=float(rod["J"][2, 2] * RHO["CFRP"]),
                         Izz_E_gmm2=float(rod["J"][2, 2] * RHO["CFRP"] + m * (d @ d)))
        mr = min(F["MR84ZZ"], key=lambda s: np.linalg.norm(s["c"][:2] - E) + abs(s["c"][2] - (-25.0 - 5 * j)))
        bl["MR84ZZ_z_mm"] = float(mr["c"][2])
        res["blades"].append(bl)
    # polygon check of the blade solid (linkage_model.blade_section) against the STEP solid
    sec = lm.blade_section()
    b0 = res["blades"][0]["parts"]["blade"]
    res["polygon_check"] = dict(
        step_area_mm2=b0["V_mm3"] / 250.0, poly_net_area_mm2=sec["A_net"],
        step_xi_mm=b0["xi_mm"], poly_xi_mm=sec["xi_net"],
        step_Izz_P_per_g=b0["Izz_P_gmm2"] / b0["m_g"], poly_Jp_per_area=sec["Jp_net"] / sec["A_net"],
        perimeter_mm=sec["perim"], perim_xi_mm=sec["xi_perim"], perim_Jp_per_len=sec["Jp_perim"] / sec["perim"])
    (HERE / "mass_props_v21_3.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["polygon_check"], indent=1))
    print("pose %.4f deg, crank-pin fit %.2e mm" % (res["pose_rotor_angle_deg"], res["crank_pin_fit_max_err_mm"]))
    for bl in res["blades"]:
        p = bl["parts"]
        mp = sum(x["m_g"] for k, x in p.items() if k != "684ZZ")
        print("blade %d: pitching mass %.3f g (rod, bearings excluded); " % (bl["j"], mp)
              + ", ".join("%s %.4f g xi %.3f eta %.3f z %.2f Ip %.1f" % (k, x["m_g"], x["xi_mm"], x["eta_mm"], x["z_mm"],
                                                                           x["Izz_P_gmm2"]) for k, x in p.items()))
        print("   rod %.4f g, CG %.3f mm from C, off-axis %.3f, z %.3f, Izz_G %.0f, Izz_E %.0f; MR84 z %.2f" % (
            bl["rod"]["m_g"], bl["rod"]["s_from_C_mm"], bl["rod"]["off_axis_mm"], bl["rod"]["z_mm"],
            bl["rod"]["Izz_G_gmm2"], bl["rod"]["Izz_E_gmm2"], bl["MR84ZZ_z_mm"]))


if __name__ == "__main__":
    main()
