"""Rotor model of CycloDrone-M2, CAD v21.3 (+ v21.2 spacer), for the modal / Campbell re-run of 26 Nov 2026.

Every input is listed in INPUTS with its source; values marked ASSUMPTION are not in a project file.
Geometry: cad/v21_3/cyclorotor_v21_3.lsp parameters (z-stack in README section 4.1, unchanged from v21.2 except the
pins and rods), masses: cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv and tools/fea/rerun_2026_11_26/V21_3_INPUTS.md.

Idealisation ("model A", pitch locked, as the project's and the audit's rotor models):
  * shaft, spars, crank arms and crank pins: 3D Timoshenko beams; spider arms and rim links: sandwich beams
    (skins carry membrane and in-plane bending, the core carries transverse shear, narrow-strip torsion from a
    shear-lag solution); spider hub (r <= 17), pivot bosses (r <= 7) and the hub / spider / shaft joints rigid;
  * spar-to-spider joints at the spider mid-planes rigid (sensitivity: pinned in bending, pitch still locked);
  * blades: rigid chordwise sections on the spar nodes (no blade-skin stiffness), at the revolution-mean pitch;
  * rods: crank-end share of each rod as a point mass at its crank pin; eccentric-end MR84ZZ not rotor mass;
  * bearings: isotropic springs at the two 61804 centres (bearing + frame in series), pulley rotation locked
    (rigid drive) as in the project model, axial restraint at the lower bearing; supports massless.
"""
from __future__ import annotations

import math

import numpy as np

import rotor_fe as fe

G_ = 1e-6          # g -> t

INPUTS = {
    # ------------------------------------------------------------ geometry (LISP v21.3 parameters)
    "N": (4, "C211_N"),
    "R": (110.0, "C211_R"),
    "chord": (70.0, "C211_C"),
    "span": (250.0, "C211_SPAN"),
    "piv": (0.25, "C211_PIV (pivot at 25 % chord)"),
    "crank": (25.0, "C211_CRANK"),
    "ecc": (14.0, "C211_ECC (loaded eccentricity, pitch schedule)"),
    "rod_L": (115.08, "C211_ROD"),
    "z_spd_lo": (-3.5, "spider mid-plane, c211:z spd_lo -7..0"),
    "z_spd_hi": (261.5, "spider mid-plane, c211:z spd_hi 258..265"),
    "z_blade": ((4.0, 254.0), "c211:z blade0 / blade1"),
    "z_crank": ((-19.5, -15.0), "c211:z crank, CRANK_T 4.5"),
    "z_spar": ((-19.5, 268.0), "c211:build-moving spar from the crank plane to spd_hi + SPD_T + 3"),
    "z_pin": ((-42.5, -15.0), "V21_3_INPUTS.md (equal pins)"),
    "z_brg684": ([-25.5 - 5 * j for j in range(4)], "684ZZ centres: zb = rod0 - 5j - (ROD_BOSS - ROD_T) + 2, rod0 -25.5 (v21.3)"),
    "z_rodcg": ([-23.5 - 5 * j - 1.218 for j in range(4)], "V21_3_INPUTS.md: rod CG 1.218 mm below the strip top face"),
    "z_shaft": ((0.0, 364.0), "c211:build-moving MainShaft 0 .. zbelt + PUL_H + 3"),
    "z_hub_lo": ((0.0, 6.0), "LowerHub ring"),
    "z_hub_hi": ((252.0, 258.0), "UpperHub ring"),
    "z_brg": ((270.5, 340.5), "61804 centres: zcart 267 + 3.5 and + 77 - 3.5"),
    "z_spacer": ((274.0, 337.0), "c211:spacer"),
    "z_pulley": ((347.0, 361.0), "c211:zbelt 347, PUL_H 14"),
    "spd": (dict(hub_r=17.0, arm_w=6.0, rim_w=4.0, boss_r=7.0, t=7.0, bore_shaft=10.05, bore_bush=5.55),
            "C211_SPD_HUB / ARM / RIM / BOSS / SPD_T; bores SHAFT_RO + 0.05, BUSH_RO + 0.05"),
    "shaft_tube": ((10.0, 8.75), "C211_SHAFT_RO / RI (CFRP 20 x 17.5)"),
    "spar_tube": ((4.0, 3.2), "C211_SPAR_RO / RI (CFRP 8 x 6.4)"),
    "crank_bar": ((10.0, 4.5), "C211_CRANK_W / T"),
    "pin_d": (4.0, "2 x C211_PIN_R; V21_3_INPUTS.md"),
    # ------------------------------------------------------------ masses (g)
    "m_shaft": (41.54, "CSV MainShaft"),
    "m_spar": (32.26 / 4, "CSV Spar / 4"),
    "m_plug": (2.43 / 4, "CSV SparRootPlug / 4 (z 4..24 inside the spar)"),
    "m_bush": (5.18 / 8, "CSV PivotBushing / 8 (iglidur X 1440 kg/m3)"),
    "m_dbl": (1.22 / 4, "CSV BossDoubler / 4"),
    "m_spider": (9.53, "CSV LowerSpider / UpperSpider"),
    "m_hub": (4.13, "CSV LowerHub / UpperHub"),
    "m_spacer": (6.36, "CSV BearingSpacer (v21.2)"),
    "m_pulley": (12.45, "CSV ShaftPulley_2MGT_88T"),
    "m_belt_on_pulley": (1.6, "ASSUMPTION of the project model (final_checks_v21_1.py:354, 10.1 + 1.6 g)"),
    "m_crank_csv": (14.01 / 4, "CSV Crank / 4 (no pin hole in the CAD solid, A07-006)"),
    "m_pin": (2.7128, "V21_3_INPUTS.md (dia 4 x 27.5, CG z -28.75)"),
    "m_684": (4.00 / 4, "CSV RodBrg684 / 4 (LISP catalogue value, HYP 0.9-1.1 g)"),
    "rod": (dict(m=2.6380, cg_from_crank=54.756, Izz=4090.0), "V21_3_INPUTS.md"),
    "blade_expected": (dict(skins=12.11, core=3.34, bond=0.36, seal=0.32, total=16.13),
                       "audit A07-004 (lay-up ledger): primary case 16.13 g per V21_3_INPUTS.md"),
    "blade_cad": (14.50, "CSV Blade / 4 (uniform effective density 129 kg/m3)"),
    "m_inner_ring": (7.0, "ASSUMPTION: 61804 rotating share per bearing (inner ring ~6.6 g from bore 20 x land 23.5 x 7 "
                          "steel, plus half of 13 balls dia 3.175 of bearing_stiffness.py); bracket 0-9 g"),
    # ------------------------------------------------------------ materials (MPa, t/mm3)
    "E_cfrp_tube": (110000.0, "cage_netload.py E_SHAFT / CF_SPAR (project assumption)"),
    "G_cfrp": ((5000.0, 9000.0), "ASSUMPTION bracket from audit A05-029 (tube shear modulus 5-9 GPa); the project's "
                                 "isotropic nu 0.3 value 42300 MPa is run only as the old-model reference"),
    "rho_cfrp": (1.55e-9, "LISP CFRP 1550 kg/m3"),
    "E_skin": (50000.0, "cage_netload.py CF_PLATE (3K twill skins, BOM row 4)"),
    "t_skin": (0.5, "BOM row 4: sandwich 0.5/6/0.5"),
    "t_core": (6.0, "BOM row 4"),
    "G_core": (19.0, "Rohacell 51 IG-F, audit r08_plate_shell.py (Gc 19 MPa, +/-30 % sensitivity there); between the "
                     "catalogue 31 IG-F 13 MPa and 71 IG-F 29 MPa (docs/research/component_catalog.csv)"),
    "E_al": (70000.0, "cage_netload.py AL (also used for the 7075 crank)"),
    "rho_7075": (2.81e-9, "LISP AL7075 2810 kg/m3"),
    "E_steel": (210000.0, "cage_netload.py STEEL"),
}


def val(k):
    return INPUTS[k][0]


# ----------------------------------------------------------------------------------------------- four-bar
def pitch_schedule(n=3600):
    """Blade pitch (rad) and crank angle vs azimuth from the LISP four-bar (c211:blade-state, c211:solve)."""
    R, a, L, e = val("R"), val("crank"), val("rod_L"), val("ecc")
    az = np.linspace(0, 2 * math.pi, n, endpoint=False)
    P = R * np.c_[np.cos(az), np.sin(az)]
    tg = az - math.pi / 2                                   # C211_SENSE -1
    w = P - np.array([e, 0.0])
    wl = np.hypot(w[:, 0], w[:, 1])
    r = (L * L - a * a - wl * wl) / (2 * a * wl)
    b = np.arctan2(w[:, 1], w[:, 0])
    dl = np.arccos(r)
    a1, a2 = b - dl, b + dl
    wrap = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    al = np.where(abs(wrap(a1 - tg)) <= abs(wrap(a2 - tg)), a1, a2)
    pitch = wrap(al - tg)
    return az, pitch


def mean_pitch():
    az, p = pitch_schedule()
    return float(np.mean(p)), float(p.max()), float(p.min())


# ----------------------------------------------------------------------------------------------- rasters
def naca_outline(n=2000):
    c, tk = val("chord"), 0.15
    b = np.linspace(0, math.pi, n)
    x = 0.5 * (1 - np.cos(b))
    yt = 5 * tk * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)   # LISP c211:naca
    return c * x, c * yt


def blade_section(kind):
    """Per-unit-span point distribution of the blade (local frame: x along the chord from the pivot towards the LE,
    y across), returned as (points (k,2), mass per mm (k,) in g/mm)."""
    xc, yt = naca_outline()
    piv = val("piv") * val("chord")
    span = val("span")
    # area raster
    h = 0.1
    gx = np.arange(0, val("chord") + h, h) + h / 2
    ymax = np.interp(gx, xc, yt)
    pts, area = [], []
    for x, ym in zip(gx, ymax):
        ny = max(int(2 * ym / h), 0)
        if ny == 0:
            continue
        ys = (np.arange(ny) + 0.5) * (2 * ym / ny) - ym
        for y in ys:
            if (x - piv) ** 2 + y ** 2 > 4.0 ** 2:          # spar hole dia 8
                pts.append((piv - x, -y))
                area.append(h * 2 * ym / ny)
    pa, aa = np.array(pts), np.array(area)
    # perimeter (skin mid-line ~ outline)
    xs = np.r_[xc, xc[::-1][1:-1]]
    ys = np.r_[yt, -yt[::-1][1:-1]]
    segx, segy = np.diff(np.r_[xs, xs[0]]), np.diff(np.r_[ys, ys[0]])
    ds = np.hypot(segx, segy)
    mx, my = xs + segx / 2, ys + segy / 2
    pp = np.c_[piv - mx, -my]
    if kind == "cad":
        mu = val("blade_cad") / span
        return pa, aa / aa.sum() * mu, dict(area=float(aa.sum()), perimeter=float(ds.sum()))
    B = val("blade_expected")
    ang = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    ring = np.c_[4.0 * np.cos(ang), 4.0 * np.sin(ang)]
    P = np.vstack([pp, pa, ring])
    W = np.r_[ds / ds.sum() * B["skins"], aa / aa.sum() * B["core"], np.full(72, B["bond"] / 72)] / span
    return P, W, dict(area=float(aa.sum()), perimeter=float(ds.sum()), seal_pts=pa, seal_w=aa / aa.sum() * B["seal"] / 2)


def raster_union(shapes, holes, h=0.2, lim=125.0):
    """2D raster of a union of discs / round-ended strips minus discs. Returns cell centres (k,2), cell area."""
    g = np.arange(-lim, lim, h) + h / 2
    X, Y = np.meshgrid(g, g, indexing="ij")
    inside = np.zeros(X.shape, bool)
    for s in shapes:
        if s[0] == "disc":
            _, c, r = s
            inside |= (X - c[0]) ** 2 + (Y - c[1]) ** 2 <= r * r
        else:
            _, p1, p2, w = s
            d = np.asarray(p2, float) - np.asarray(p1, float)
            Ld = np.hypot(*d)
            u = d / Ld
            t = (X - p1[0]) * u[0] + (Y - p1[1]) * u[1]
            n = -(X - p1[0]) * u[1] + (Y - p1[1]) * u[0]
            tc = np.clip(t, 0, Ld)
            inside |= (t - tc) ** 2 + n ** 2 <= (w / 2) ** 2
    for c, r in holes:
        inside &= (X - c[0]) ** 2 + (Y - c[1]) ** 2 > r * r
    return np.c_[X[inside], Y[inside]], h * h


# ----------------------------------------------------------------------------------------------- sections
def tube(E, G, ro, ri, rho, kappa=0.5):
    A = math.pi * (ro * ro - ri * ri)
    I = math.pi / 4 * (ro ** 4 - ri ** 4)
    return dict(EA=E * A, EIy=E * I, EIz=E * I, GJ=G * 2 * I, GAy=kappa * G * A, GAz=kappa * G * A, mpl=rho * A,
                r2y=(ro * ro + ri * ri) / 4, r2z=(ro * ro + ri * ri) / 4)


def rect(E, G, b, t, rho, kappa=5 / 6):
    """b along local e2 (in-plane width), t along local e3 (rotor z)."""
    a1, a2 = max(b, t), min(b, t)
    J = a1 * a2 ** 3 * (1 / 3 - 0.21 * a2 / a1 * (1 - a2 ** 4 / (12 * a1 ** 4)))
    return dict(EA=E * b * t, EIy=E * b * t ** 3 / 12, EIz=E * t * b ** 3 / 12, GJ=G * J, GAy=kappa * G * b * t,
                GAz=kappa * G * b * t, mpl=rho * b * t, r2y=b * b / 12, r2z=t * t / 12)


def sandwich_strip(b, Ef, Gf, tf, tc, Gc, mpl):
    """Narrow sandwich strip, local e2 = in-plane width b, e3 = rotor z (thickness)."""
    h = tf + tc                                              # distance between skin mid-planes
    EA = Ef * 2 * tf * b
    EIz = Ef * 2 * tf * b ** 3 / 12                          # in-plane bending: skins only
    EIy = Ef * b * (tf ** 3 / 6 + tf * h * h / 2)            # out-of-plane bending
    GAz = Gc * b * h * h / tc                                # transverse shear through the core
    GAy = 5 / 6 * Gf * 2 * tf * b                            # in-plane shear: skins
    # torsion: skins' own St Venant + coupled skin shear / core shear (shear lag across the width, closed form)
    lam = math.sqrt(2 * Gc * tc / (Gf * tf * h * h))
    x = lam * b / 2
    GJ_c = 2 * Gf * tf * h * h * b * (1 - math.tanh(x) / x)
    GJ = GJ_c + Gf * 2 * b * tf ** 3 / 3
    t_tot = 2 * tf + tc
    return dict(EA=EA, EIy=EIy, EIz=EIz, GJ=GJ, GAy=GAy, GAz=GAz, mpl=mpl, r2y=b * b / 12, r2z=t_tot ** 2 / 12)


def ring_cloud(m, r_o, r_i, z0, z1, n=12, center=(0.0, 0.0)):
    """Axisymmetric ring (annulus between r_i and r_o, z0..z1) as moments -> 6-point cloud parameters."""
    r2 = (r_o ** 2 + r_i ** 2) / 2                           # mean r^2
    L = z1 - z0
    cg = np.array([center[0], center[1], (z0 + z1) / 2])
    S = np.diag([m * r2 / 2, m * r2 / 2, m * L * L / 12])
    return m, cg, S


# ----------------------------------------------------------------------------------------------- builder
def build(h=5.0, G=5000.0, blade="expected", bushings="rigid", k_seat=7500.0, Kmat=None, pulley_lock=True,
          spider="sandwich", m_inner=None, rod_share="static", pitch=None, linkage=False, verbose=False):
    """Return (model, info).  k_seat in N/mm per bearing and direction (isotropic, both bearings) unless Kmat
    (2x2, lower/upper, N/mm) is given.
    linkage=True ("model B", screening): blade pitch free in the bushings, each crank pin tied by its rod (pin-ended
    axial member, QI CFRP 6 x 2.0, E 50 GPa) to a stationary eccentric pin placed ON the rotor axis (e -> 0, the
    mean four-bar configuration, so the equations stay time-invariant); eccentric pin dia 4 steel, fixed at its
    embedment in the turntable insert (z -43, rigid turntable as in the audit's linkage model)."""
    N, R = val("N"), val("R")
    m = fe.Model("CycloDrone-M2 v21.3 rotor")
    info = dict(mass={}, h=h, G=G, blade=blade, bushings=bushings)
    rho_cf, E_cf = val("rho_cfrp"), val("E_cfrp_tube")
    th_mean, th_max, th_min = mean_pitch()
    th = th_mean if pitch is None else pitch
    info["pitch_deg"] = (math.degrees(th_mean), math.degrees(th_max), math.degrees(th_min), math.degrees(th))

    def nseg(L):
        return max(1, int(math.ceil(L / h - 1e-9)))

    # ---------------- shaft
    z_st = sorted({0.0, 3.0, 6.0, 252.0, 255.0, 258.0, 261.5, 265.0, 270.5, 274.0, 337.0, 340.5, 347.0, 354.0,
                   361.0, 364.0})
    ro, ri = val("shaft_tube")
    sec_sh = tube(E_cf, G, ro, ri, rho_cf)
    # the CSV shaft mass (41.54 g) is reproduced by rho * A * 364 (checked in info)
    shaft = {}
    zs = []
    for z0, z1 in zip(z_st[:-1], z_st[1:]):
        k = nseg(z1 - z0)
        zs += list(np.linspace(z0, z1, k + 1)[:-1])
    zs.append(z_st[-1])
    prev = None
    for z in zs:
        n = m.node([0, 0, z])
        shaft[round(z, 6)] = n
        if prev is not None:
            m.beams.append((prev, n, sec_sh, np.array([1.0, 0, 0]), "shaft"))
        prev = n
    sh = lambda z: shaft[round(z, 6)]
    info["mass"]["shaft"] = sec_sh["mpl"] * 364.0 / G_
    # rigid hub regions: lower hub z 0..6 (+ lower spider centre), upper hub + spider 252..265
    lo_master, hi_master = sh(0.0), sh(261.5)
    for z, n in shaft.items():
        if 0.0 < z <= 6.0:
            m.tie(n, lo_master)
        if 252.0 <= z <= 265.0 and n != hi_master:
            m.tie(n, hi_master)
    m.sets["shaft"] = [shaft[k] for k in sorted(shaft)]
    m.sets["shaft_z"] = sorted(shaft)

    # ---------------- spiders
    S = val("spd")
    Ef, Gf, tf, tc, Gc = val("E_skin"), G, val("t_skin"), val("t_core"), val("G_core")
    piv_xy = [np.array([R * math.cos(2 * math.pi * j / N), R * math.sin(2 * math.pi * j / N)]) for j in range(N)]
    shapes = [("disc", (0, 0), S["hub_r"])]
    for j in range(N):
        shapes += [("strip", (0, 0), tuple(piv_xy[j]), S["arm_w"]), ("disc", tuple(piv_xy[j]), S["boss_r"]),
                   ("strip", tuple(piv_xy[j]), tuple(piv_xy[(j + 1) % N]), S["rim_w"])]
    holes = [((0, 0), S["bore_shaft"])] + [(tuple(p), S["bore_bush"]) for p in piv_xy]
    cells, dA = raster_union(shapes, holes)
    rho_area = val("m_spider") / (len(cells) * dA)            # g/mm2, scaled to the CSV mass
    rr = np.hypot(cells[:, 0], cells[:, 1])
    region = np.full(len(cells), -1)
    region[rr <= S["hub_r"]] = 0                              # hub
    for j in range(N):
        region[(np.hypot(*(cells - piv_xy[j]).T) <= S["boss_r"]) & (region < 0)] = 1 + j
    rest = region < 0
    # remaining cells: arms (closest to a radial line) or rims
    def dist_seg(P, a, b):
        d = b - a
        t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
        return np.hypot(*(P - (a + t[:, None] * d)).T)
    darm = np.min([dist_seg(cells, np.zeros(2), piv_xy[j]) for j in range(N)], axis=0)
    drim = np.min([dist_seg(cells, piv_xy[j], piv_xy[(j + 1) % N]) for j in range(N)], axis=0)
    m_arm = float(((darm <= drim) & rest).sum() * dA * rho_area) / N
    m_rim = float(((darm > drim) & rest).sum() * dA * rho_area) / N
    info["spider_split_g"] = dict(hub=float((region == 0).sum() * dA * rho_area),
                                  boss=float((region >= 1).sum() * dA * rho_area) / N, arm=m_arm, rim=m_rim,
                                  raster_mass_at_264=float(len(cells) * dA * 7.0 * 264e-6))
    Larm = R - S["boss_r"] - S["hub_r"]
    Lrim = math.hypot(*(piv_xy[1] - piv_xy[0])) - 2 * S["boss_r"]
    if spider == "sandwich":
        sec_arm = sandwich_strip(S["arm_w"], Ef, Gf, tf, tc, Gc, m_arm * G_ / Larm)
        sec_rim = sandwich_strip(S["rim_w"], Ef, Gf, tf, tc, Gc, m_rim * G_ / Lrim)
    else:     # the project's solid equivalent (cage_netload.py): RECT 5.02 x w, E 50 GPa, nu 0.3
        sec_arm = rect(Ef, Ef / 2.6, S["arm_w"], 5.02, 0.0)
        sec_rim = rect(Ef, Ef / 2.6, S["rim_w"], 5.02, 0.0)
        sec_arm["mpl"], sec_rim["mpl"] = m_arm * G_ / Larm, m_rim * G_ / Lrim
    info["sec_arm"], info["sec_rim"] = sec_arm, sec_rim

    # ---------------- spars, blades, cranks, pins
    ro_s, ri_s = val("spar_tube")
    sec_sp = tube(E_cf, G, ro_s, ri_s, rho_cf)
    info["mass"]["spar_each"] = sec_sp["mpl"] * (268.0 + 19.5) / G_
    Ea, Ga = val("E_al"), val("E_al") / (2 * 1.33)
    cw, ct = val("crank_bar")
    sec_cr = rect(Ea, Ga, cw, ct, 0.0)                        # mass as a rigid cloud below
    Es = val("E_steel")
    dpin = val("pin_d")
    sec_pin = dict(EA=Es * math.pi * dpin ** 2 / 4, EIy=Es * math.pi * dpin ** 4 / 64, EIz=Es * math.pi * dpin ** 4 / 64,
                   GJ=Es / 2.6 * math.pi * dpin ** 4 / 32, GAy=0.9 * Es / 2.6 * math.pi * dpin ** 2 / 4,
                   GAz=0.9 * Es / 2.6 * math.pi * dpin ** 2 / 4, mpl=val("m_pin") * G_ / 27.5,
                   r2y=dpin ** 2 / 16, r2z=dpin ** 2 / 16)
    Psec, Wsec, binfo = blade_section(blade)
    info["blade_section"] = dict(area=binfo["area"], perimeter=binfo["perimeter"],
                                 mass_per_blade=float(Wsec.sum() * val("span")) + (val("blade_expected")["seal"] if blade == "expected" else 0.0))
    cgx = float((Psec[:, 0] * Wsec).sum() / Wsec.sum())
    info["blade_cg_aft_of_pivot_mm"] = -cgx
    # crank raster (stadium 25 c-c, w 10, minus spar bore R 4.05 and the pin hole R 2.0)
    cr_cells, cr_dA = raster_union([("strip", (0, 0), (val("crank"), 0), cw)], [((0, 0), 4.05), ((val("crank"), 0), 2.0)], h=0.05, lim=32)
    m_crank = len(cr_cells) * cr_dA * ct * val("rho_7075") / G_
    info["mass"]["crank_with_pin_hole"] = m_crank
    rod = val("rod")
    if rod_share == "static":
        m_share = rod["m"] * (val("rod_L") - rod["cg_from_crank"]) / val("rod_L")
    elif rod_share == "kinetic":
        dE = val("rod_L") - rod["cg_from_crank"]
        m_share = (rod["Izz"] + rod["m"] * dE * dE) / val("rod_L") ** 2
    else:
        m_share = rod["m"]
    info["mass"]["rod_share_each"] = m_share
    m.sets["spars"], m.sets["psi"], m.sets["pivots"] = [], [], []
    zb0, zb1 = val("z_blade")
    span = val("span")
    for j in range(N):
        az = 2 * math.pi * j / N
        P = piv_xy[j]
        tg = az - math.pi / 2
        al = tg + th
        u = np.array([math.cos(al), math.sin(al)])            # chord direction towards the LE (= crank direction)
        nrm = np.array([-u[1], u[0]])
        zst = sorted({-19.5, -17.25, -15.0, -3.5, 4.0, 24.0, 254.0, 261.5, 268.0} | set(np.round(np.linspace(4, 254, 11), 6)))
        zsp = []
        for z0, z1 in zip(zst[:-1], zst[1:]):
            k = nseg(z1 - z0)
            zsp += list(np.linspace(z0, z1, k + 1)[:-1])
        zsp.append(zst[-1])
        spar = {}
        prev = None
        for z in zsp:
            n = m.node([P[0], P[1], z])
            spar[round(z, 6)] = n
            if prev is not None:
                m.beams.append((prev, n, sec_sp, np.array([0, 0, 1.0]) * 0 + np.r_[u, 0], "spar"))
            prev = n
        sp_ = lambda z: spar[round(z, 6)]
        m.sets["spars"].append([spar[k] for k in sorted(spar)])
        m.sets["psi"].append(az)
        # spider joints
        for zm, master, tag in ((val("z_spd_lo"), lo_master, "lo"), (val("z_spd_hi"), hi_master, "hi")):
            pn = sp_(zm)
            if bushings == "pinned" or linkage:
                pv = m.node([P[0], P[1], zm])                  # spider-side pivot node (independent)
                bend = 0 if bushings == "pinned" else 1
                m.tie(pn, pv, mask=(1, 1, 1, bend, bend, 0 if linkage else 1))   # pitch free only with the linkage
                spider_pivot = pv
            else:
                spider_pivot = pn
            m.sets["pivots"].append(spider_pivot)
            er = np.r_[P / R, 0.0]
            root = m.node([er[0] * S["hub_r"], er[1] * S["hub_r"], zm])
            m.tie(root, master)
            tip = m.node([er[0] * (R - S["boss_r"]), er[1] * (R - S["boss_r"]), zm])
            m.tie(tip, spider_pivot)
            m.line(root, tip, nseg(Larm), sec_arm, np.cross([0, 0, 1.0], er), "arm_" + tag)
            # rim to the next pivot (built from both ends below)
        # blade sections
        nodes_in = [z for z in sorted(spar) if zb0 - 1e-9 <= z <= zb1 + 1e-9]
        for i, z in enumerate(nodes_in):
            za = zb0 if i == 0 else 0.5 * (nodes_in[i - 1] + z)
            zb = zb1 if i == len(nodes_in) - 1 else 0.5 * (z + nodes_in[i + 1])
            ell = zb - za
            if ell <= 0:
                continue
            Pg = P + Psec[:, 0:1] * u + Psec[:, 1:2] * nrm
            msec = Wsec * ell
            pts = np.c_[Pg, np.full(len(Pg), 0.5 * (za + zb))]
            mm, cg, Sm = fe.moments_of(pts, msec)
            Sm[2, 2] += mm * ell * ell / 12
            m.rigid_body(sp_(z), mm * G_, cg, Sm * G_, "blade")
        if blade == "expected":
            sp_pts = P + binfo["seal_pts"][:, 0:1] * u + binfo["seal_pts"][:, 1:2] * nrm
            for zz in (zb0, zb1):
                mm, cg, Sm = fe.moments_of(np.c_[sp_pts, np.full(len(sp_pts), zz)], binfo["seal_w"])
                m.rigid_body(sp_(zz), mm * G_, cg, Sm * G_, "blade_seal")
        # root plug (on the axis, z 4..24) -> spar nodes in range, as ring masses
        pl_nodes = [z for z in sorted(spar) if 4.0 <= z <= 24.0]
        for z in pl_nodes:
            w = val("m_plug") / len(pl_nodes)
            mm, cg, Sm = ring_cloud(w, 3.2, 2.0, z - 1, z + 1, center=P)
            m.rigid_body(sp_(z), mm * G_, cg, Sm * G_, "plug")
        # bushings and doubler at the pivots
        for zm in (val("z_spd_lo"), val("z_spd_hi")):
            mm, cg, Sm = ring_cloud(val("m_bush"), 5.5, 4.0, zm - 4, zm + 4, center=P)
            m.rigid_body(sp_(zm), mm * G_, cg, Sm * G_, "bushing")
        mm, cg, Sm = ring_cloud(val("m_dbl"), 12.5, 5.55, 0.0, 0.5, center=P)
        m.rigid_body(sp_(val("z_spd_lo")), mm * G_, cg, Sm * G_, "doubler")
        # crank: beam from the spar to the pin, mass as a rigid cloud on the spar node
        zc = -17.25
        cpos = np.r_[P + val("crank") * u, zc]
        cn = m.node(cpos)
        m.line(sp_(zc), cn, 1, sec_cr, np.r_[nrm, 0.0], "crank")
        Pc = P + cr_cells[:, 0:1] * u + cr_cells[:, 1:2] * nrm
        wc = np.full(len(cr_cells), m_crank / len(cr_cells))
        mm, cg, Sm = fe.moments_of(np.c_[Pc, np.full(len(Pc), zc)], wc)
        Sm[2, 2] += mm * ct * ct / 12
        m.rigid_body(sp_(zc), mm * G_, cg, Sm * G_, "crank")
        # pin: rigid inside the crank (-19.5 .. -15.0), elastic cantilever -19.5 .. -42.5
        ptop = m.node([cpos[0], cpos[1], -15.0])
        pbot_c = m.node([cpos[0], cpos[1], -19.5])
        m.tie(ptop, cn)
        m.tie(pbot_c, cn)
        m.beams.append((ptop, cn, sec_pin, np.r_[u, 0.0], "pin_in_crank"))
        m.beams.append((cn, pbot_c, sec_pin, np.r_[u, 0.0], "pin_in_crank"))
        zb = val("z_brg684")[j]
        zr = val("z_rodcg")[j]
        zpin = sorted({-19.5, zb, -42.5})
        pnodes = {-19.5: pbot_c}
        prev = pbot_c
        for z0, z1 in zip(zpin[::-1][:-1], zpin[::-1][1:]):
            k = nseg(abs(z1 - z0))
            for t in np.linspace(z0, z1, k + 1)[1:]:
                n = m.node([cpos[0], cpos[1], t])
                m.beams.append((prev, n, sec_pin, np.r_[u, 0.0], "pin"))
                pnodes[round(t, 6)] = n
                prev = n
        nb = pnodes[round(zb, 6)]
        mm, cg, Sm = ring_cloud(val("m_684"), 4.5, 2.0, zb - 2, zb + 2, center=cpos[:2])
        m.rigid_body(nb, mm * G_, cg, Sm * G_, "brg684")
        m.cloud(nb, [[cpos[0], cpos[1], zr]], [m_share * G_], "rod_share")
        if linkage:
            m.sets.setdefault("crank_pin_brg", []).append(nb)
    # rims (between consecutive pivots), both spiders
    for zm, tag in ((val("z_spd_lo"), "lo"), (val("z_spd_hi"), "hi")):
        piv_nodes = [m.sets["pivots"][2 * j + (0 if tag == "lo" else 1)] for j in range(N)]
        for j in range(N):
            a, b = piv_xy[j], piv_xy[(j + 1) % N]
            e = (b - a) / np.hypot(*(b - a))
            n1 = m.node(np.r_[a + S["boss_r"] * e, zm])
            n2 = m.node(np.r_[b - S["boss_r"] * e, zm])
            m.tie(n1, piv_nodes[j])
            m.tie(n2, piv_nodes[(j + 1) % N])
            m.line(n1, n2, nseg(Lrim), sec_rim, np.cross([0, 0, 1.0], np.r_[e, 0.0]), "rim_" + tag)
        # hub disc and bosses as rigid clouds
        master = lo_master if tag == "lo" else hi_master
        sel = region == 0
        mm, cg, Sm = fe.moments_of(np.c_[cells[sel], np.full(sel.sum(), zm)], np.full(sel.sum(), dA * rho_area))
        Sm[2, 2] += mm * S["t"] ** 2 / 12
        m.rigid_body(master, mm * G_, cg, Sm * G_, "spider_hub")
        for j in range(N):
            sel = region == 1 + j
            mm, cg, Sm = fe.moments_of(np.c_[cells[sel], np.full(sel.sum(), zm)], np.full(sel.sum(), dA * rho_area))
            Sm[2, 2] += mm * S["t"] ** 2 / 12
            m.rigid_body(piv_nodes[j], mm * G_, cg, Sm * G_, "spider_boss")
    # ---------------- shaft-mounted parts
    for (z0, z1), master in ((val("z_hub_lo"), lo_master), (val("z_hub_hi"), hi_master)):
        mm, cg, Sm = ring_cloud(val("m_hub"), 13.5, 10.05, z0, z1)
        m.rigid_body(master, mm * G_, cg, Sm * G_, "hub")
    zsp0, zsp1 = val("z_spacer")
    sp_nodes = [z for z in sorted(shaft) if zsp0 <= z <= zsp1]
    for i, z in enumerate(sp_nodes):
        za = zsp0 if i == 0 else 0.5 * (sp_nodes[i - 1] + z)
        zb = zsp1 if i == len(sp_nodes) - 1 else 0.5 * (z + sp_nodes[i + 1])
        w = val("m_spacer") * (zb - za) / (zsp1 - zsp0)
        mm, cg, Sm = ring_cloud(w, 10.6, 10.05, za, zb)
        m.rigid_body(shaft[z], mm * G_, cg, Sm * G_, "spacer")
    mi = val("m_inner_ring") if m_inner is None else m_inner
    if mi > 0:
        for z in val("z_brg"):
            mm, cg, Sm = ring_cloud(mi, 11.75, 10.0, z - 3.5, z + 3.5)
            m.rigid_body(sh(z), mm * G_, cg, Sm * G_, "bearing_inner")
    # pulley: ring R 28.01 / 25.01 + hub ring 13 / 10.05 (14 high) + 4 spokes 4 x 2, scaled to the CSV mass
    Rp = 88 * 2.0 / (2 * math.pi)
    parts = [(math.pi * (Rp ** 2 - (Rp - 3) ** 2) * 14, (Rp ** 2 + (Rp - 3) ** 2) / 2, 14.0),
             (math.pi * (13.0 ** 2 - 10.05 ** 2) * 14, (13.0 ** 2 + 10.05 ** 2) / 2, 14.0)]
    vsp = 4 * (Rp - 2 - 12.0) * 4 * 2
    vol = sum(p[0] for p in parts) + vsp
    r2_sp = ((Rp - 2) ** 3 - 12.0 ** 3) / (3 * (Rp - 2 - 12.0))
    mp = val("m_pulley")
    r2_mean = (sum(p[0] * p[1] for p in parts) + vsp * r2_sp) / vol
    zp0, zp1 = val("z_pulley")
    Sm = np.diag([mp * r2_mean / 2, mp * r2_mean / 2, mp * 14.0 ** 2 / 12])
    m.rigid_body(sh(354.0), mp * G_, np.array([0, 0, 354.0]), Sm * G_, "pulley")
    mb = val("m_belt_on_pulley")
    m.rigid_body(sh(354.0), mb * G_, np.array([0, 0, 354.0]), np.diag([mb * Rp ** 2 / 2, mb * Rp ** 2 / 2, mb * 12.0 ** 2 / 12]) * G_, "belt")
    # ---------------- linkage (model B): eccentric pin on the axis, rods as pin-ended axial members
    if linkage:
        # eccentric pin: LISP c211 eccentric pin from ttz -50 to rod0 + ROD_T + 2 = -21.5, embedded in the insert
        # (TT_T 4 + INS_BOSS_H 3) up to -43; rod eccentric eyes (MR84ZZ centres) at z0 + 0.5 = -25.0 - 5j
        Es_ = val("E_steel")
        d4 = 4.0
        sec_ep = dict(EA=Es_ * math.pi * d4 ** 2 / 4, EIy=Es_ * math.pi * d4 ** 4 / 64, EIz=Es_ * math.pi * d4 ** 4 / 64,
                      GJ=Es_ / 2.6 * math.pi * d4 ** 4 / 32, GAy=0.9 * Es_ / 2.6 * math.pi * d4 ** 2 / 4,
                      GAz=0.9 * Es_ / 2.6 * math.pi * d4 ** 2 / 4, mpl=2.81 * G_ / 28.5, r2y=1.0, r2z=1.0)  # CSV EccentricPin 2.81 g
        z_eye = [-25.0 - 5 * j for j in range(N)]
        zst = sorted({-43.0, -21.5} | set(z_eye))
        enodes = {}
        prev = None
        for z0, z1 in zip(zst[:-1], zst[1:]):
            k = nseg(z1 - z0)
            for t in np.linspace(z0, z1, k + 1)[(0 if prev is None else 1):]:
                n = m.node([0.0, 0.0, t])
                enodes[round(t, 6)] = n
                if prev is not None:
                    m.beams.append((prev, n, sec_ep, np.array([1.0, 0, 0]), "ecc_pin"))
                prev = n
        for k_ in range(6):
            m.fix(enodes[-43.0], k_)
        EA_rod = 50000.0 * 6.0 * 2.0          # QI CFRP 6 x 2.0 (fixes_2026_11_25.py: QI plate 50 GPa)
        for j in range(N):
            ne = enodes[round(z_eye[j], 6)]
            nc = m.sets["crank_pin_brg"][j]
            m.bar(nc, ne, EA_rod, "rod")
            m.cloud(ne, [m.X[ne]], [(val("rod")["m"] - m_share + 0.55) * G_], "rod_ecc_end+MR84")
        m.sets["ecc"] = [enodes[k] for k in sorted(enodes)]
        info["linkage"] = dict(EA_rod=EA_rod, z_eye=z_eye, rod_len=[float(np.linalg.norm(m.X[m.sets["crank_pin_brg"][j]][:2]))
                                                                     for j in range(N)])
    # ---------------- supports and constraints
    nb = [sh(z) for z in val("z_brg")]
    Km = np.diag([k_seat, k_seat]) if Kmat is None else np.asarray(Kmat, float)
    for dof in (0, 1):
        m.spring(nb, dof, Km)
    m.fix(nb[0], 2)
    if pulley_lock:
        m.fix(sh(354.0), 5)
    m.sets["bearings"] = nb
    m.lump_beam_masses()
    info["Kseat"] = Km.tolist()
    return m, info


def mass_report(m):
    """Rotating mass by tag (g) from the assembled clouds."""
    out = {}
    for master, pts, ms, tag in m.clouds:
        key = tag.split(":")[-1] if tag.startswith("beam:") else tag
        key = ("beam:" + key) if tag.startswith("beam:") else key
        out[key] = out.get(key, 0.0) + float(ms.sum()) / G_
    out["TOTAL"] = sum(v for k, v in out.items())
    return out


if __name__ == "__main__":
    th = mean_pitch()
    print("pitch mean / max / min (deg): %.2f / %.2f / %.2f" % tuple(math.degrees(x) for x in th))
    m, info = build(h=5.0)
    rep = mass_report(m)
    for k, v in sorted(rep.items()):
        print("  %-22s %8.3f g" % (k, v))
    print("nodes", len(m.X), "beams", len(m.beams), "clouds", len(m.clouds))
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in info["spider_split_g"].items()})
    print("blade CG aft of pivot %.2f mm" % info["blade_cg_aft_of_pivot_mm"], info["blade_section"])
    print("arm section", {k: "%.4g" % v for k, v in info["sec_arm"].items()})
