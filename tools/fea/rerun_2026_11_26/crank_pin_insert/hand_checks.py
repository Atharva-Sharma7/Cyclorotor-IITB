"""Hand checks (no FEA) for the crank, crank pin, turntable insert and crank-spar bond, CAD v21.3, with the 26 Nov
v21.3 load set (../loads/LOADS.md, per-blade and rotor histories at 2505 rpm).  Writes hand_checks.json / .md.

Method (every input named in README.md):
  * Loads: per-blade CSV (crank-pin force of the 684ZZ on the pin, along / across the crank; a_P, omega, alpha, a_C)
    and rotor CSV (force of each rod on the eccentric pin) for every written case at rod 115.08 mm.  "design" =
    SF16_e14_n2505_mu0.09_a1; "bound" = the lowest factor over all written cases.  One load cycle per revolution
    (the 4P content of the insert is covered because the whole history is cycle-counted by its extremes).
  * Stress at each point = nominal beam / bearing formula; fatigue on the critical plane (normal stress), mean and
    alternating = (max +/- min)/2 over the revolution; Goodman 1/n = sa/Se + sm/Su (n = Se/sa for sm <= 0).
  * Se from Shigley's Mechanical Engineering Design (Budynas & Nisbett, 10th ed.), chapter 6: steel Se' = 700 MPa
    for Sut > 1400 MPa; Marin factors ka = a Sut^b (machined 4.51 / -0.265, ground 1.58 / -0.085), kb from the
    equivalent diameter (taken <= 1), kc = 1 (bending / critical-plane normal stress), kd = 1, ke = 1 (50 %
    reliability; 99 % -> x 0.814 reported as a sensitivity).  Aluminium: ASM typical fatigue strength at 5e8 cycles
    (R.R. Moore) with the same factors.
  * Notch / fretting factors are NOT applied in the hand checks (Kf = 1): each fatigue row also gives the largest
    Kf that would still meet the target (Kf applied to sa and sm, Shigley's recommendation for ductile parts).
"""
from __future__ import annotations

import glob
import json
import math
from pathlib import Path

import numpy as np

import common as C

LOADS = C.HERE.parent / "loads"
DESIGN = "SF16_e14_n2505_mu0.09_a1"
TARGET_AL = 1.5

# ------------------------------------------------------------------------------------------- strengths
def ka(Sut, surf):
    a, b = {"machined": (4.51, -0.265), "ground": (1.58, -0.085)}[surf]      # Shigley Table 6-2 (MPa)
    return a * Sut ** b


def kb_equiv(de):
    """Shigley size factor 1.24 de^-0.107 (2.79 <= de <= 51 mm); below 2.79 mm or where > 1: taken as 1."""
    return min(1.0, 1.24 * de ** -0.107) if de >= 2.79 else 1.0


A7, A6, ST = C.MAT["AL7075"], C.MAT["AL6061"], C.MAT["STEEL"]
SUT_PIN = 1400.0          # lower bound of Sut for >= 50 HRC (Shigley's Se' cap applies above 1400 MPa); used in the
                          # Goodman mean term (conservative).  ka evaluated at 2000 MPa (lower ka, conservative).
SE = {
    "AL7075_bending": dict(Se=ka(A7["Su"], "machined") * kb_equiv(0.808 * math.sqrt(4.5 * 10.0)) * A7["Sf"],
                           ka=ka(A7["Su"], "machined"), kb=kb_equiv(0.808 * math.sqrt(4.5 * 10.0)), Su=A7["Su"], Sy=A7["Sy"]),
    "AL6061": dict(Se=ka(A6["Su"], "machined") * 1.0 * A6["Sf"], ka=ka(A6["Su"], "machined"), kb=1.0,
                   Su=A6["Su"], Sy=A6["Sy"]),
    "STEEL_pin": dict(Se=ka(2000.0, "ground") * kb_equiv(0.370 * 4.0) * 700.0, ka=ka(2000.0, "ground"),
                      kb=kb_equiv(0.370 * 4.0), Su=SUT_PIN, Sy=None),
}


def goodman(sa, sm, Se, Su):
    sa, sm = np.asarray(sa, float), np.asarray(sm, float)
    return np.where(sm > 0, 1.0 / (sa / Se + sm / Su), Se / np.maximum(sa, 1e-12))


def cycle(sig):
    """sig: (..., nt) history -> (sa, sm, smax, smin) over the last axis."""
    mx, mn = sig.max(-1), sig.min(-1)
    return 0.5 * (mx - mn), 0.5 * (mx + mn), mx, mn


# ------------------------------------------------------------------------------------------- loads
def per_blade(case):
    d = np.genfromtxt(LOADS / ("per_blade_L115p08_%s.csv" % case), delimiter=",", names=True)
    c = np.stack([d["crank_x_unit"], d["crank_y_unit"]], 1)
    n = np.stack([-c[:, 1], c[:, 0]], 1)
    aC = np.stack([d["aC_x_m_s2"], d["aC_y_m_s2"]], 1) * 1000.0       # mm/s^2
    aP = np.stack([d["aP_x_m_s2"], d["aP_y_m_s2"]], 1) * 1000.0
    to_c = lambda v: np.stack([(v * c).sum(1), (v * n).sum(1)], 1)    # module -> crank frame (x' along, y' across)
    return dict(d=d, FC=np.stack([d["FC_par_N"], d["FC_perp_N"]], 1), aC=to_c(aC), aP=to_c(aP),
                w=d["w_blade_rad_s"], al=d["alpha_blade_rad_s2"], Mspar=d["M_crank_spar_Nm"] * 1000.0)


def rotor(case):
    d = np.genfromtxt(LOADS / ("rotor_L115p08_%s.csv" % case), delimiter=",", names=True)
    Fx = np.stack([d["rod%d_on_pin_x_N" % j] for j in range(1, 5)], 1)
    Fy = np.stack([d["rod%d_on_pin_y_N" % j] for j in range(1, 5)], 1)
    return dict(d=d, Fx=Fx, Fy=Fy)


CASES = sorted(Path(p).name[len("per_blade_L115p08_"):-4] for p in glob.glob(str(LOADS / "per_blade_L115p08_*.csv")))

# ------------------------------------------------------------------------------------------- geometry
D = 2 * C.PIN_R
Z_PIN = 32.0 / (math.pi * D ** 3)                 # 1 / section modulus of the dia-4 pin (bending), 1/mm^3
M_LIN = C.MAT["STEEL"]["rho"] * math.pi * C.PIN_R ** 2     # t/mm
PHI = np.radians(np.arange(0, 360, 2.0))
NHAT = np.stack([np.cos(PHI), np.sin(PHI)], 1)            # (nphi, 2)


def pin_moment(L, zs, zb, zbot):
    """In-plane moment vector (N mm, crank frame) at section zs of the forces below it: bearing force at zb and the
    pin's own inertia (part below zs, uniform along z: -m a_C)."""
    FC, aC = L["FC"], L["aC"]
    m = M_LIN * (zs - zbot); zI = 0.5 * (zs + zbot)
    FI = -m * aC
    rot = lambda F: np.stack([-F[:, 1], F[:, 0]], 1)          # z_hat x F
    return (zb - zs) * rot(FC) + (zI - zs) * rot(FI)


def bending_sigma(M):
    """sigma(phi, t) = (32 / pi d^3) (M x z_hat) . n   [tension on the side opposite to the bending force]."""
    Mxz = np.stack([M[:, 1], -M[:, 0]], 1)                    # M x z_hat (in-plane part)
    return Z_PIN * NHAT @ Mxz.T                               # (nphi, nt)


def fatigue_row(name, sig, se_key, extra=None, target=TARGET_AL):
    S = SE[se_key]
    sa, sm, smax, smin = cycle(sig)
    n = goodman(sa, sm, S["Se"], S["Su"])
    i = int(np.argmin(n))
    row = dict(item=name, sa=float(sa.flat[i]), sm=float(sm.flat[i]), smax=float(np.abs(np.stack([smax, smin])).max()),
               Se=S["Se"], Su=S["Su"], n_goodman=float(n.flat[i]), n_goodman_99=float(goodman(sa.flat[i], sm.flat[i],
               0.814 * S["Se"], S["Su"])), Kf_allow=float(n.flat[i] / target), target=target)
    if S.get("Sy"):
        row["n_static_yield"] = S["Sy"] / row["smax"]
    if extra:
        row.update(extra)
    return row


# ------------------------------------------------------------------------------------------- checks per case
def crank_pin(case, variant="v213"):
    L = per_blade(case)
    rows = []
    zbot = C.Z_PIN_BOT[variant]
    blades = range(4) if variant == "v213" else [3]
    for j in blades:
        zb = C.BRG684_ZC[j] if variant == "v213" else zbot + 2.5 / 3.0     # v212: resultant 1/3 from the pin end
        for zs, lab in ((C.Z_CRANK_BOT, "crank face z -19.5"), (C.Z_CRANK_BOT + C.CHAMFER, "end of the bonded bore z -19.0")):
            M = pin_moment(L, zs, zb, zbot)
            sig = bending_sigma(M)
            rows.append(fatigue_row("pin %s blade %d, %s" % (variant, j + 1, lab), sig, "STEEL_pin",
                                    dict(blade=j + 1, z_section=zs, z_load=zb, lever=zs - zb,
                                         M_max_Nm=float(np.linalg.norm(M, axis=1).max() / 1000),
                                         n_static_vs_Sut_lb=SUT_PIN / float(np.abs(sig).max())), target=1.5))
    return rows


def rect_torsion(b_long, c_short, nterm=50):
    """Saint-Venant torsion of a b x c rectangle (Timoshenko & Goodier): tau_max = T / (alpha b c^2) at the middle of
    the long side; returns alpha."""
    a, b = b_long / 2, c_short / 2
    n = np.arange(1, 2 * nterm, 2)
    k = 1 - 8 / math.pi ** 2 * np.sum(1 / (n ** 2 * np.cosh(n * math.pi * a / (2 * b))))      # tau_max = 2 G th b k
    k1 = (1 - 192 * b / (math.pi ** 5 * a) * np.sum(np.tanh(n * math.pi * a / (2 * b)) / n ** 5)) / 3  # T = k1 G th (2b)^3 (2a)
    # tau_max / T = 2 b k / (k1 (2b)^3 (2a)) -> alpha = k1 (2b)^3 (2a) / (2 b k (2a)(2b)^2) = k1 / k
    return k1 / k


def crank_arm(case, s=C.SPAR_BORE_R):
    """Nominal stresses at the arm section x' = s (full 10 x 4.5 section), blade 4 (longest lever)."""
    L = per_blade(case)
    zc = 0.5 * (C.Z_CRANK_BOT + C.Z_CRANK_TOP)
    xp, zb = C.CRANK_L, C.BRG684_ZC[3]
    m_pin = M_LIN * (C.Z_PIN_TOP - C.Z_PIN_BOT["v213"]); z_pin = 0.5 * (C.Z_PIN_TOP + C.Z_PIN_BOT["v213"])
    # crank part beyond the section: stadium x' >= s minus the pin bore (chamfer neglected)
    A1 = C.CRANK_W * (xp - s); A2 = math.pi * 25 / 2; A3 = math.pi * C.PIN_R ** 2
    xbar = (A1 * (s + (xp - s) / 2) + A2 * (xp + 4 * 5 / (3 * math.pi)) - A3 * xp) / (A1 + A2 - A3)
    m_cr = (A1 + A2 - A3) * (C.Z_CRANK_TOP - C.Z_CRANK_BOT) * C.MAT["AL7075"]["rho"]
    acc = lambda x: L["aP"] + L["al"][:, None] * np.array([0.0, x]) * 1.0 - (L["w"] ** 2)[:, None] * np.array([x, 0.0])
    loads = [(L["FC"], xp, zb), (-m_pin * (L["aP"] + L["al"][:, None] * np.array([0.0, xp])
                                           - (L["w"] ** 2)[:, None] * np.array([xp, 0.0])), xp, z_pin),
             (-m_cr * acc(xbar), xbar, zc)]
    F = sum(l[0] for l in loads)
    Mx = sum(-(z - zc) * f[:, 1] for f, x, z in loads)                 # r x F with r = (x - s, 0, z - zc)
    My = sum((z - zc) * f[:, 0] for f, x, z in loads)
    Mz = sum((x - s) * f[:, 1] for f, x, z in loads)
    w, t = C.CRANK_W, C.CRANK_T
    A, Iy, Iz = w * t, w * t ** 3 / 12, t * w ** 3 / 12
    alpha = rect_torsion(w, t)
    tau_max = Mx / (alpha * w * t ** 2)
    pts = {"corner": [(y, z) for y in (-w / 2, w / 2) for z in (-t / 2, t / 2)],
           "long-side mid": [(0.0, -t / 2), (0.0, t / 2)], "short-side mid": [(-w / 2, 0.0), (w / 2, 0.0)]}
    beta = np.radians(np.arange(0, 180, 2.0))
    worst = None
    for kind, P in pts.items():
        for y, z in P:
            sig = F[:, 0] / A + My * z / Iy - Mz * y / Iz
            tau = tau_max if kind != "corner" else 0 * tau_max     # short side: tau_max used (upper bound)
            sn = np.cos(beta)[:, None] ** 2 * sig[None, :] + np.sin(2 * beta)[:, None] * tau[None, :]
            r = fatigue_row("crank arm x'=%.2f (blade 4), %s y'=%+.2f z=%+.2f" % (s, kind, y, z), sn, "AL7075_bending",
                            dict(vm_max=float(np.sqrt(sig ** 2 + 3 * tau ** 2).max())))
            r["n_static_yield"] = A7["Sy"] / r["vm_max"]
            if worst is None or r["n_goodman"] < worst["n_goodman"]:
                worst = r
    worst.update(T_max_Nmm=float(np.abs(Mx).max()), Mz_max_Nmm=float(np.abs(Mz).max()), My_max_Nmm=float(np.abs(My).max()),
                 torsion_alpha=alpha)
    return worst


def lame(delta, Do=None):
    """Press fit of the dia-4 steel pin in a 7075 hub of OD Do (default 10: R5 crank end, taken as a full ring)."""
    d, Do = D, (Do or C.CRANK_W)
    Eh, nh, Es, ns = A7["E"], A7["nu"], ST["E"], ST["nu"]
    p = delta / (d * ((1 / Eh) * ((Do ** 2 + d ** 2) / (Do ** 2 - d ** 2) + nh) + (1 / Es) * (1 - ns)))
    return p, p * (Do ** 2 + d ** 2) / (Do ** 2 - d ** 2)


def crank_bore(case, sig_fit, h_boss=0.0, Do=None, tag=""):
    """SCREENING: bearing pressure of the pin on the bonded 4.0 mm of the bore (z -19.0..-15.0), rigid pin, linear
    distribution; hoop stress at the lower edge taken as the Lame internal-pressure factor x the edge pressure, plus
    the press-fit hoop stress as a static mean.  Blade 4."""
    L = per_blade(case)
    zbot, zb = C.Z_PIN_BOT["v213"], C.BRG684_ZC[3]
    z0, z1 = C.Z_CRANK_BOT - h_boss + C.CHAMFER, C.Z_CRANK_TOP
    Lb, zm = z1 - z0, 0.5 * (z0 + z1)
    Do = Do or C.CRANK_W
    # loads on the pin below the bore entry z0 (bearing force + inertia of the pin part below z0), moment about zm
    FI = -M_LIN * (z0 - zbot) * L["aC"]; zI = 0.5 * (z0 + zbot)
    rot = lambda F: np.stack([-F[:, 1], F[:, 0]], 1)
    M = (zb - zm) * rot(L["FC"]) + (zI - zm) * rot(FI)
    F = L["FC"] + FI
    Mxz = np.stack([M[:, 1], -M[:, 0]], 1)
    p_low = (NHAT @ F.T) / (D * Lb) - 6 * (NHAT @ Mxz.T) / (D * Lb ** 2)          # (nphi, nt), MPa, lower edge
    p_up = (NHAT @ F.T) / (D * Lb) + 6 * (NHAT @ Mxz.T) / (D * Lb ** 2)           # upper edge (crank top face)
    KL = (Do ** 2 + D ** 2) / (Do ** 2 - D ** 2)
    best = None
    for lab, p in (("lower edge z -19.0", p_low), ("upper edge z -15.0", p_up)):
        sig = KL * p + sig_fit
        r = fatigue_row("crank bore %s (blade 4), SCREENING, press-fit hoop %.0f MPa%s" % (lab, sig_fit, tag), sig,
                        "AL7075_bending", dict(p_edge_max=float(p.max()), lame_factor=KL, sig_fit=sig_fit,
                                               h_boss=h_boss, Do=Do, bonded_length=Lb, lever_edge_to_bearing=z0 - zb))
        r["n_static_yield"] = A7["Sy"] / float(np.abs(sig).max())
        if best is None or r["n_goodman"] < best["n_goodman"]:
            best = r
    return best


def insert_checks(case):
    R = rotor(case)
    h = np.array([C.Z_BOSS_TOP - z for z in C.MR84_ZC]) * -1.0       # heights above the boss top: 18 / 13 / 8 / 3
    Fx, Fy = R["Fx"].sum(1), R["Fy"].sum(1)
    Ls, zmid = 7.0, C.TTZ + 3.5                                     # seat length (disc 4 + boss 3), mid-height
    out = []
    # -- eccentric pin bending at the boss top (steel)
    Hx, Hy = (R["Fx"] * h).sum(1), (R["Fy"] * h).sum(1)             # sum h F  (N mm)
    sig = -Z_PIN * (NHAT @ np.stack([Hx, Hy]))
    out.append(fatigue_row("eccentric pin at the boss top z -43", sig, "STEEL_pin",
                           dict(M_max_Nm=float(np.hypot(Hx, Hy).max() / 1000)), target=1.5))
    # -- across-slot bearing on one wall (rigid pin, linear line load over 7 mm), Hertz line contact at the top edge
    Mc = (R["Fy"] * (h + (C.Z_BOSS_TOP - zmid))).sum(1)              # moment of Fy about the seat mid-height
    Estar = 1 / ((1 - ST["nu"] ** 2) / ST["E"] + (1 - A6["nu"] ** 2) / A6["E"])
    res = {}
    for s in (+1, -1):
        q_top = s * Fy / Ls + 6 * s * Mc / Ls ** 2                   # N/mm, compressive on wall s at the boss top
        q_bot = s * Fy / Ls - 6 * s * Mc / Ls ** 2
        q = np.maximum(np.maximum(q_top, q_bot), 0)
        p0 = np.sqrt(q * Estar / (math.pi * C.EPIN_R))
        res[s] = (q.max(), p0.max(), (s * Fy).max())
    s = max(res, key=lambda k: res[k][1])
    q_max, p0_max, Fwall = res[s]
    out.append(dict(item="slot wall, across-slot bearing (line contact) at the boss-top edge", q_max_N_mm=float(q_max),
                    p0_hertz_max=float(p0_max), b_half_width=float(math.sqrt(4 * q_max * C.EPIN_R / (math.pi * Estar))),
                    p_avg_projected=float(Fwall / (D * Ls)), first_yield_p0=1.67 * A6["Sy"], shakedown_p0=2.0 * A6["Sy"],
                    n_first_yield=float(1.67 * A6["Sy"] / p0_max), n_shakedown=float(2.0 * A6["Sy"] / p0_max)))
    q_f = np.abs(Fy).max() / Ls
    p0_f = math.sqrt(q_f * Estar / (math.pi * C.EPIN_R))
    out.append(dict(item="slot wall, across-slot force only (clamp carries both pin moments), line contact",
                    q_max_N_mm=float(q_f), p0_hertz_max=float(p0_f), first_yield_p0=1.67 * A6["Sy"],
                    n_first_yield=float(1.67 * A6["Sy"] / p0_f), n_shakedown=float(2.0 * A6["Sy"] / p0_f)))
    # -- across-slot wall shear-out: two planes of 2.5 mm x 7 mm
    tau_so = np.abs(Fy).max() / (2 * 2.5 * Ls)
    out.append(dict(item="slot wall shear-out (across force)", tau_max=float(tau_so), Ssu=A6["Ssu"],
                    n_static=float(A6["Ssu"] / tau_so)))
    # -- along-slot force into the stop: M3 thread shear in the 2.4 mm bridge (half the pitch cylinder, as lsp
    #    c211:stop-geom) and bridge bending (simply supported beam, screening)
    As = 0.5 * math.pi * 2.675 * (C.STOP_WIN_R0 - (C.ECC_SLOT[1] + C.EPIN_R))
    tau = Fx / As
    ta, tm, tmax, tmin = cycle(tau[None, :])
    Se_s = 0.59 * SE["AL6061"]["Se"]; Ssu_g = 0.67 * A6["Su"]       # Shigley kc torsion 0.59; Ssu = 0.67 Sut
    out.append(dict(item="stop thread shear, M3 in 2.4 mm of 6061 (along-slot force through the set screw)",
                    F_max=float(Fx.max()), F_min=float(Fx.min()), A_shear=As, tau_a=float(ta[0]), tau_m=float(tm[0]),
                    n_static_vs_Ssu=float(A6["Ssu"] / tmax[0]),
                    n_goodman_shear=float(1 / (ta[0] / Se_s + max(tm[0], 0) / Ssu_g)), Se_shear=Se_s, Ssu_goodman=Ssu_g))
    span = C.INS_WEB - 2.5                                          # between the centres of the two wall strips
    hn = C.STOP_LUG_H - 2 * C.SS_HOLE_R; tb = C.STOP_WIN_R0 - (C.ECC_SLOT[1] + C.EPIN_R)
    sigb = (Fx * span / 4) / (hn * tb ** 2 / 6)
    out.append(fatigue_row("stop bridge bending (x 18-20.4), simply supported, SCREENING", sigb[None, :], "AL6061",
                           dict(span=span, net_height=hn, thickness=tb)))
    # -- clamp requirement: along-slot moment about the seat top that the clamp must hold (positional restraint)
    out.append(dict(item="along-slot moment about the boss top that the clamp must react (sum h Fx)",
                    M_max_Nm=float(np.abs(Hx).max() / 1000), M_mean_Nm=float(Hx.mean() / 1000),
                    F_along_max=float(Fx.max()), F_along_mean=float(Fx.mean()),
                    F_across_min=float(Fy.min()), F_across_mean=float(Fy.mean())))
    return out


def bond_moment(case, Lb=None):
    """SCREENING: bonded sleeve r 4.0 x L 4.5, rigid adherends, thin uniform adhesive: radial peak from the in-plane
    force F/(pi r L) and from the out-of-plane moment 6 M/(pi r L^2); shear from torque T/(2 pi r^2 L) plus F/(pi r L)."""
    L = per_blade(case)
    r = C.SPAR_RO
    Lb = Lb or C.CRANK_T                   # bonded length; > 4.5 = a hub (collar) on the spar above the crank
    zc = C.Z_CRANK_BOT + Lb / 2            # bond centre moves up with the hub
    xp, zb = C.CRANK_L, C.BRG684_ZC[3]
    m_pin = M_LIN * (C.Z_PIN_TOP - C.Z_PIN_BOT["v213"]); z_pin = 0.5 * (C.Z_PIN_TOP + C.Z_PIN_BOT["v213"])
    m_cr = 3.344e-6                       # t, crank with the dia-4 bore (LOADS.md); CG 47.96 g mm / 3.344 g from P
    x_cr = 47.96 / 3.344
    acc = lambda x: L["aP"] + L["al"][:, None] * np.array([0.0, x]) - (L["w"] ** 2)[:, None] * np.array([x, 0.0])
    loads = [(L["FC"], xp, zb), (-m_pin * L["aC"], xp, z_pin), (-m_cr * acc(x_cr), x_cr, zc)]
    F = sum(l[0] for l in loads)
    Mx = sum(-(z - zc) * f[:, 1] for f, x, z in loads)
    My = sum((z - zc) * f[:, 0] for f, x, z in loads)
    Mz = sum(x * f[:, 1] for f, x, z in loads)
    Fm, Mo = np.linalg.norm(F, axis=1), np.hypot(Mx, My)
    sr = Fm / (math.pi * r * Lb) + 6 * Mo / (math.pi * r * Lb ** 2)
    ts = np.abs(Mz) / (2 * math.pi * r ** 2 * Lb) + Fm / (math.pi * r * Lb)
    return dict(item="crank-spar bond with the out-of-plane moment and the in-plane force, SCREENING"
                + ("" if Lb == C.CRANK_T else ", bond length %.1f mm" % Lb), bond_length=Lb,
                F_root_max=float(Fm.max()), M_oop_max_Nm=float(Mo.max() / 1000), T_max_Nm=float(np.abs(Mz).max() / 1000),
                T_csv_max_Nm=float(L["Mspar"].max() / 1000), sigma_r_peak=float(sr.max()), tau_peak=float(ts.max()),
                n_shear_vs_5MPa=float(5.0 / ts.max()))


def bond(case):
    """Crank-spar bond in torsion only (pitch moment), uniform shear over the bonded cylinder dia 8 x 4.5."""
    L = per_blade(case)
    r, Lb = C.SPAR_RO, C.CRANK_T
    tau = L["Mspar"] / (2 * math.pi * r ** 2 * Lb)
    return dict(item="crank-spar bond, torsion only (uniform shear, dia 8 x 4.5)", T_max_Nm=float(L["Mspar"].max() / 1000),
                tau_max=float(np.abs(tau).max()), tau_mean=float(tau.mean()), allowable=5.0,
                n_vs_5MPa=float(5.0 / np.abs(tau).max()))


def main():
    out = dict(cases=CASES, design=DESIGN, strengths=SE, lame={})
    for lab, dl in (("m6 max 12 um", 0.012), ("p6 max 20 um", 0.020), ("p6 min 0 / m6 clearance", 0.0)):
        p, sh = lame(dl)
        out["lame"][lab] = dict(delta_mm=dl, p=p, hoop_bore=sh)
    res = {}
    for case in CASES:
        r = []
        r += crank_pin(case, "v213") + crank_pin(case, "v212")
        r.append(crank_arm(case))
        for lab, v in out["lame"].items():
            r.append(crank_bore(case, v["hoop_bore"]))
        if (LOADS / ("rotor_L115p08_%s.csv" % case)).exists():
            r += insert_checks(case)
        r.append(bond(case))
        r.append(bond_moment(case))
        res[case] = {row["item"]: row for row in r}
    out["results"] = res
    # design + bound (lowest factor over all cases that have the item) per item
    keyf = lambda row: next((k for k in ("n_goodman", "n_first_yield", "n_static", "n_vs_5MPa", "n_goodman_shear",
                                         "n_shear_vs_5MPa")
                             if k in row), None)
    table = []
    for item, row in res[DESIGN].items():
        k = keyf(row)
        if k is None:
            table.append(dict(item=item, design=row, bound=None)); continue
        vals = [(res[c][item][k], c) for c in CASES if item in res[c]]
        b = min(vals)
        table.append(dict(item=item, key=k, design=row[k], bound=b[0], bound_case=b[1], n_cases=len(vals), row=row))
    out["table"] = table
    fixes = []
    for h_b in (0.0, 2.0, 3.5):
        for fit, dl in (("slip fit + Loctite 648 (no interference)", 0.0), ("H7/m6 max 12 um", 0.012),
                        ("H7/p6 max 20 um", 0.020)):
            for Do in (10.0, 8.0):
                if h_b == 0.0 and Do != 10.0:
                    continue
                p, hoop = lame(dl, Do)
                vals = {c: crank_bore(c, hoop, h_b, Do)["n_goodman"] for c in CASES}
                b = min(vals.items(), key=lambda kv: kv[1])
                mass = 4 * math.pi / 4 * (Do ** 2 - D ** 2) * h_b * A7["rho"] * 1e6
                fixes.append(dict(h_boss=h_b, boss_OD=Do, fit=fit, hoop_fit=hoop, n_design=vals[DESIGN], n_bound=b[1],
                                  bound_case=b[0], added_mass_4_cranks_g=mass))
    out["crank_bore_fix_options"] = fixes
    bfix = []
    for Lb in (4.5, 7.0, 10.0):
        vals = {c: bond_moment(c, Lb) for c in CASES}
        b = min(vals.values(), key=lambda v: v["n_shear_vs_5MPa"])
        hub_mass = 4 * math.pi / 4 * (C.CRANK_W ** 2 - (2 * C.SPAR_BORE_R) ** 2) * (Lb - C.CRANK_T) * A7["rho"] * 1e6
        bfix.append(dict(bond_length=Lb, n_design=vals[DESIGN]["n_shear_vs_5MPa"], n_bound=b["n_shear_vs_5MPa"],
                         sigma_r_design=vals[DESIGN]["sigma_r_peak"], tau_design=vals[DESIGN]["tau_peak"],
                         added_mass_4_cranks_g=hub_mass))
    out["bond_fix_options"] = bfix
    C.write_json(C.HERE / "hand_checks.json", out)
    lines = ["| Item | Criterion | Design | Bound (case) | sa / sm (design) | Max |", "|---|---|---|---|---|---|"]
    for t in table:
        if t.get("key") is None:
            row = t["design"]
            lines.append("| %s | info | %s | | | |" % (t["item"], ", ".join("%s %.3g" % (k, v) for k, v in row.items()
                                                                        if isinstance(v, float))))
            continue
        row = t["row"]
        sasm = ("%.1f / %.1f" % (row["sa"], row["sm"])) if "sa" in row else ""
        mx = ("%.1f" % row["smax"]) if "smax" in row else ""
        lines.append("| %s | %s | %.2f | %.2f (%s, of %d cases) | %s | %s |" % (
            t["item"], t["key"], t["design"], t["bound"], t["bound_case"], t["n_cases"], sasm, mx))
    lines += ["", "Crank bore edge, SCREENING, fix options (boss under the crank around the pin; blade 1's rod eye top is "
              "at z -23.5, so h_boss <= 3.5 mm):", "",
              "| Boss height mm | Boss OD mm | Fit | Fit hoop MPa | n design | n bound | + mass, 4 cranks |",
              "|---|---|---|---|---|---|---|"]
    for f_ in fixes:
        lines.append("| %.1f | %.0f | %s | %.0f | %.2f | %.2f | %.2f g |" % (
            f_["h_boss"], f_["boss_OD"], f_["fit"], f_["hoop_fit"], f_["n_design"], f_["n_bound"],
            f_["added_mass_4_cranks_g"]))
    lines += ["", "Crank-spar bond, SCREENING, hub (collar) on the spar above the crank, OD 10 (space up to the bushing "
              "flange at z -9 is 5.5 mm):", "",
              "| Bond length mm | n shear design | n shear bound | radial peak MPa (design) | shear peak MPa (design) |"
              " + mass, 4 cranks |", "|---|---|---|---|---|---|"]
    for f_ in bfix:
        lines.append("| %.1f | %.2f | %.2f | %.1f | %.2f | %.2f g |" % (
            f_["bond_length"], f_["n_design"], f_["n_bound"], f_["sigma_r_design"], f_["tau_design"],
            f_["added_mass_4_cranks_g"]))
    (C.HERE / "hand_checks.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\nstrengths:", json.dumps({k: {kk: round(vv, 3) if isinstance(vv, float) else vv for kk, vv in v.items()}
                                      for k, v in SE.items()}))
    print("lame:", json.dumps({k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in out["lame"].items()}))


if __name__ == "__main__":
    main()
