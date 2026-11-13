"""Plant model of the v21.1 quad-cyclocopter (6-DOF rigid body + 4 rotor/drive/actuator sets).

Frames: world W = x forward (initial heading), y left, z up; body B = CAD body frame
(X forward, Y left, Z up). Dynamics about the CG. Quaternion q = body -> world (w, x, y, z).

Sources and tags (see docs/research/flight_simulation_report.md for the full list):
  [CAD]  mass 3.716 kg, CG, inertia, rotor spin inertia, rotor positions and spin senses
         (tools/flight/cadmass.py from cad/cyclocopter_v21_1_export)
  [DP]   docs/research/design_point.json (final v21.1): 14.68 N at 2490 rpm (band 13.21..16.23),
         P_shaft 347.6 W, P_elec 457.3 W (belt 0.95, motor+ESC 0.80), belt 5.5 : 1, Ri 0.06 ohm,
         I0 1 A, 10-s current 41.4 A, governor ceiling 2490 rpm
  [VEC]  kinematics_vectoring_report.md: thrust direction = eccentric angle + phi0
         (EQ-VEC-001, magnitude independent of the angle), phi0 +0.5 deg (CFD) in [-5, +22]
  [COUP] offset-speed coupling (design_margin_study.md 9.7, figures/summary/coupled_thrust.json):
         the eccentric's effective offset grows with rpm (12.4 mm pre-set -> 13.99 mm at 2490 rpm), so
         below the rated speed the thrust is T_rated (n/2490)^2 k(n)/k(2490), k from LOM-1 (lower
         calibration ratio for the central and low curves, as the design point uses)
  [ACT]  vectoring actuator Pololu #5200 380:1 (design_point.json vectoring_actuator, 13 Nov) through
         68/15: 102 deg/s slew, +-5 deg bandwidth 3.2 Hz (handover/kinematics-vectoring.md addendum 7)
  [CALC] derived here; [HYP] assumed and listed in the report with a sensitivity case.

Rotor aerodynamics (low order, per module):
  blade element (linearised in inflow):  T = c1 w^2 - c2 w (V_perp + v_i)
  momentum (projected area A = 2 R b):    T = 2 rho A v_i sqrt(V_par^2 + (V_perp + v_i)^2)
  calibrated so that hover gives T = k_T w^2 exactly (k_T from [DP]); sigma_in = c2 beta / k_T
  is the share of zero-inflow thrust lost to the hover inflow [HYP 1.0]. This reproduces the
  design-point hover thrust, a thrust loss in climb and a gain in edgewise flight.
  power: P = T (V_perp + kappa v_i) + P0 (w / w_r)^3 (1 + k_mu mu^2), P0 so that hover at the
  rated speed gives 347.6 W [DP]; in-plane (H) force = c_H w u_edge [HYP].
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

import json

import numpy as np

from . import cadmass

G0 = 9.80665
RPM = 2.0 * math.pi / 60.0
KEYS = ("FL", "FR", "AL", "AR")


# ----------------------------------------------------------------------------- quaternions
def q_to_R(q: np.ndarray) -> np.ndarray:
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def R_to_q(R: np.ndarray) -> np.ndarray:
    tr = np.trace(R)
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = [0.25 * s, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        q = [(R[2, 1] - R[1, 2]) / s, 0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s]
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        q = [(R[0, 2] - R[2, 0]) / s, (R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s]
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        q = [(R[1, 0] - R[0, 1]) / s, (R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def q_dot(q: np.ndarray, w: np.ndarray) -> np.ndarray:
    qw, qx, qy, qz = q
    wx, wy, wz = w
    return 0.5 * np.array([-qx * wx - qy * wy - qz * wz,
                           qw * wx + qy * wz - qz * wy,
                           qw * wy - qx * wz + qz * wx,
                           qw * wz + qx * wy - qy * wx])


def Rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def Ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def Rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


def euler_zyx(R: np.ndarray):
    """(roll, pitch_nose_up, yaw) in rad for R = Rz(yaw) Ry(-pitch_nose_up) Rx(roll) (FLU axes).
    roll > 0 = right side down (left side up)."""
    yaw = math.atan2(R[1, 0], R[0, 0])
    pitch_nu = math.asin(max(-1.0, min(1.0, R[2, 0])))
    roll = math.atan2(R[2, 1], R[2, 2])
    return roll, pitch_nu, yaw


# ----------------------------------------------------------------------------- offset-speed coupling
_COUPLED = cadmass.ROOT / "docs" / "research" / "figures" / "summary" / "coupled_thrust.json"


def coupling_table():
    """(rpm, k) of the central / low thrust curve, normalised to 1 at 2490 rpm [COUP]."""
    try:
        d = json.load(open(_COUPLED))["k_vs_rpm"]
        n = np.array(sorted(float(k) for k in d))
        k = np.array([d[str(int(v)) if str(int(v)) in d else str(v)][0] for v in n])
    except (OSError, KeyError, ValueError):    # values of 13 Nov 10:08 if the file is absent
        n = np.array([1800.0, 1900.0, 2000.0, 2100.0, 2200.0, 2284.0, 2400.0, 2490.0, 2515.0])
        k = np.array([0.94053, 0.95017, 0.95942, 0.96925, 0.97838, 0.98577, 0.99409, 0.99956, 0.99986])
    return n, k / np.interp(2490.0, n, k)


# ----------------------------------------------------------------------------- parameters
@dataclass
class Params:
    # mass properties [CAD]
    m: float
    cg_cad: np.ndarray            # CG in the CAD body frame (m)
    J: np.ndarray                 # about the CG (kg m^2)
    R_mod: dict                   # key -> module->body rotation (3x3, det +-1)
    r_rot_cad: dict               # key -> rotor mid-span centre in the CAD body frame (m)
    spin: dict                    # key -> physical spin unit vector (body)
    J_rotor: float                # rotating group about its axis [CAD]
    J_motor: float = 8.0e-6       # V2812 bell + shaft [HYP, outrunner class estimate]
    belt_ratio: float = 5.5       # [DP]
    belt_eff: float = 0.95        # [DP]
    # rotor aero [DP] / [HYP]
    rho: float = 1.225
    T_rated: float = 14.68
    rpm_rated: float = 2490.0
    P_rated: float = 347.6
    thrust_scale: float = 1.0     # 0.900 / 1.106 = low / high edge of the production band [DP]
    sigma_in: float = 1.0         # inflow sensitivity of the blade-element thrust [HYP]
    kappa: float = 1.15           # induced power factor [HYP]
    k_mu: float = 3.0             # profile power growth with advance ratio [HYP]
    R_rotor: float = 0.110        # C211_R
    span: float = 0.250           # C211_SPAN
    c_H: float = 4.7e-4           # in-plane (H) force N / (rad/s * m/s) [HYP, Cd 0.10 on 4 x 70 x 250 mm blades]
    phi0_deg: float = 0.5         # thrust offset from the eccentric angle (plant) [VEC]
    download: float = 0.029       # skid tube in the rotor wake [CALC: Cd 1.2 x 12 mm x 250 mm strip]
    ground_effect: bool = True
    # airframe aero [HYP from CAD frontal areas]
    CdA: np.ndarray = field(default_factory=lambda: np.array([0.14, 0.20, 0.15]))
    c_rot: float = 0.002          # rotational damping N m s^2 [HYP]
    # motor / ESC [DP]
    KV: float = 925.0
    R_i: float = 0.06
    I0: float = 1.0
    I_max: float = 41.4
    esc_eff: float = 0.97         # [HYP]; iron loss is calibrated so that rated P_elec = 457.3 W [DP]
    P_elec_rated: float = 457.3
    iron_exp: float = 1.6         # [HYP]
    d_max: float = 0.98
    gov_bw: float = 40.0          # rpm governor bandwidth (rad/s) [HYP, ESC speed loop]
    rpm_max: float = 2490.0       # governor ceiling [DP]
    # battery [HYP: 6S 4000 mAh, 45C class, CCX_BATT]
    cells: int = 6
    cap_Ah: float = 4.0
    R_pack: float = 0.025
    P_avionics: float = 6.0       # FC, RX, GPS, encoders
    P_vec_slew: float = 2.0       # per vectoring gearmotor at full slew rate (W)
    # vectoring actuator [ACT]
    eps_rate_max: float = 102.0   # deg/s at the turntable (#5200 380:1)
    eps_tau: float = 0.05         # s, encoder position loop (3.2 Hz small-signal bandwidth)
    coupling: bool = True         # offset-speed coupling of the thrust [COUP]
    # ground contact (skid bottoms, CAD body frame, m) [CAD: skids at y +-300, z -200, x +-420]
    contacts_cad: np.ndarray = field(default_factory=lambda: np.array(
        [[x, y, -0.200] for x in (-0.40, 0.0, 0.40) for y in (-0.300, 0.300)]))
    k_ground: float = 1.5e4
    c_ground: float = 200.0
    mu_ground: float = 0.8
    # plant CG shift (robustness) in the CAD body frame
    cg_shift: np.ndarray = field(default_factory=lambda: np.zeros(3))

    # ---- derived
    def __post_init__(self):
        self.refresh()

    def refresh(self):
        self.cg = self.cg_cad + self.cg_shift
        self.Jinv = np.linalg.inv(self.J)
        self.r_rot = {k: self.r_rot_cad[k] - self.cg for k in KEYS}
        self.contacts = self.contacts_cad - self.cg
        self.Kt = 60.0 / (2.0 * math.pi * self.KV)
        self.w_rated = self.rpm_rated * RPM
        self.w_max = self.rpm_max * RPM
        self.A = 2.0 * self.R_rotor * self.span
        self.k_T = self.T_rated / self.w_rated ** 2                      # nominal (central) [DP]
        k_plant = self.k_T * self.thrust_scale
        self.beta = math.sqrt(k_plant / (2.0 * self.rho * self.A))       # v_h = beta w
        self.c1 = k_plant * (1.0 + self.sigma_in)
        self.c2 = self.sigma_in * k_plant / self.beta
        vh_r = math.sqrt(self.T_rated / (2.0 * self.rho * self.A))
        self.P0 = self.P_rated - self.kappa * self.T_rated * vh_r       # profile power at rated (W)
        self.J_eff = self.J_rotor + self.J_motor * self.belt_ratio ** 2
        # iron loss calibrated to the design-point electrical power at the rated point
        wm = self.w_rated * self.belt_ratio
        Qm = (self.P_rated / self.w_rated) / (self.belt_ratio * self.belt_eff)
        I = Qm / self.Kt + self.I0
        P_in = self.Kt * wm * I + I * I * self.R_i
        self.P_iron_r = max(0.0, self.P_elec_rated * self.esc_eff - P_in)
        self.wm_rated = wm
        self.gov_kp = self.J_eff * self.gov_bw / (self.Kt * self.belt_ratio * self.belt_eff)
        self.gov_ki = self.gov_kp * self.gov_bw / 4.0
        self.k_n, self.k_k = coupling_table()
        return self

    def couple(self, w: float) -> float:
        """Thrust factor of the offset-speed coupling at rotor speed w (rad/s); 1 at 2490 rpm."""
        if not self.coupling:
            return 1.0
        n = w / RPM
        kn, kk = self.k_n, self.k_k
        if n <= kn[0]:                                   # linear extrapolation below 1800 rpm
            return float(kk[0] + (kk[1] - kk[0]) / (kn[1] - kn[0]) * (n - kn[0]))
        return float(np.interp(n, kn, kk))

    def with_(self, **kw) -> "Params":
        p = replace(self, **kw)
        return p.refresh()


def default_params(**kw) -> Params:
    mm = cadmass.build()
    c = cadmass.read_constants()
    zmid = c["ZMID"] * 1e-3
    R_mod, r_rot, spin = {}, {}, {}
    for k in KEYS:
        md = mm.modules[k]
        R_mod[k] = md["R"]
        r_rot[k] = md["R"] @ np.array([0.0, 0.0, zmid]) + md["t"]       # rotor mid-span centre
        spin[k] = md["spin"]
    p = Params(m=mm.total.m, cg_cad=mm.cg, J=mm.J, R_mod=R_mod, r_rot_cad=r_rot, spin=spin,
               J_rotor=mm.rotor_J, phi0_deg=c["THRUST_OFFSET_deg"], T_rated=c["T_RATED_N"],
               rpm_rated=c["RPM_RATED"], P_rated=c["P_SHAFT_RATED_W"])
    return p.with_(**kw) if kw else p


# ----------------------------------------------------------------------------- environment
@dataclass
class Gust:
    t0: float
    dur: float
    vec: np.ndarray               # world, peak (m/s)

    def at(self, t: float) -> np.ndarray:
        if t < self.t0 or t > self.t0 + self.dur:
            return np.zeros(3)
        return self.vec * 0.5 * (1.0 - math.cos(2.0 * math.pi * (t - self.t0) / self.dur))


@dataclass
class Wind:
    steady: np.ndarray = field(default_factory=lambda: np.zeros(3))
    gusts: list = field(default_factory=list)
    turb_sigma: float = 0.0       # m/s, first-order filtered noise (length scale / V ~ 1 s)
    seed: int = 7
    _tab: np.ndarray | None = None
    _dt: float = 0.05

    def prepare(self, t_end: float):
        if self.turb_sigma > 0:
            rng = np.random.default_rng(self.seed)
            n = int(t_end / self._dt) + 3
            a = math.exp(-self._dt / 1.0)
            w = np.zeros((n, 3))
            for i in range(1, n):
                w[i] = a * w[i - 1] + math.sqrt(1 - a * a) * self.turb_sigma * rng.standard_normal(3)
            w[:, 2] *= 0.5
            self._tab = w
        return self

    def at(self, t: float) -> np.ndarray:
        v = self.steady.copy()
        for g in self.gusts:
            v += g.at(t)
        if self._tab is not None:
            i = min(int(t / self._dt), len(self._tab) - 2)
            f = t / self._dt - i
            v += (1 - f) * self._tab[i] + f * self._tab[i + 1]
        return v


# ----------------------------------------------------------------------------- battery
_SOC = np.array([0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00])
_OCV = np.array([3.27, 3.61, 3.69, 3.73, 3.77, 3.80, 3.84, 3.87, 3.95, 4.02, 4.10, 4.20])   # LiPo cell [HYP]


def ocv(p: Params, soc: float) -> float:
    return p.cells * float(np.interp(soc, _SOC, _OCV))


# ----------------------------------------------------------------------------- state layout
# p(3) v(3) q(4) w(3) om(4) eps(4) soc(1) gov(4) theta(4)  = 30
IP, IV, IQ, IW, IOM, IEPS, ISOC, IGOV, ITH = 0, 3, 6, 10, 13, 17, 21, 22, 26
NX = 30


def initial_state(p: Params, pos_body_origin: np.ndarray, yaw: float = 0.0, eps0: np.ndarray | None = None,
                  soc: float = 1.0) -> np.ndarray:
    x = np.zeros(NX)
    R = Rz(yaw)
    x[IP:IP + 3] = pos_body_origin + R @ p.cg
    x[IQ:IQ + 4] = R_to_q(R)
    x[IEPS:IEPS + 4] = eps0 if eps0 is not None else hover_eps(p)
    x[ISOC] = soc
    return x


def hover_eps(p: Params, phi0_deg: float | None = None) -> np.ndarray:
    """Turntable angle (deg) that points every thrust along body +Z."""
    off = p.phi0_deg if phi0_deg is None else phi0_deg
    out = []
    for k in KEYS:
        d = p.R_mod[k].T @ np.array([0.0, 0.0, 1.0])
        out.append(math.degrees(math.atan2(d[1], d[0])) - off)
    return np.array(out)


# ----------------------------------------------------------------------------- rotor aero
def rotor_aero(p: Params, w: float, d: np.ndarray, s: np.ndarray, u_air: np.ndarray, h_rotor: float):
    """Thrust (N, along d), H-force (N, body vector), shaft power (W) of one rotor.
    w rad/s, d unit thrust direction, s spin axis, u_air air velocity relative to the rotor (body), h height (m)."""
    if w < 1.0:
        return 0.0, np.zeros(3), 0.0, 0.0
    V_perp = float(u_air @ (-d))
    u_rot = u_air - (u_air @ s) * s                     # in the plane of rotation
    u_edge = u_rot - (u_rot @ d) * d                    # edgewise (perpendicular to the thrust)
    V_par = float(np.linalg.norm(u_air - (u_air @ d) * d))
    # solve T(v) blade element = momentum by Newton on v
    v = max(0.5, p.beta * w * 0.9)
    for _ in range(30):
        Tb = p.c1 * w * w - p.c2 * w * (V_perp + v)
        rt = math.sqrt(V_par * V_par + (V_perp + v) ** 2)
        Tm = 2.0 * p.rho * p.A * v * rt
        f = Tb - Tm
        df = -p.c2 * w - 2.0 * p.rho * p.A * (rt + v * (V_perp + v) / max(rt, 1e-9))
        dv = -f / df
        v = max(0.05, v + dv)
        if abs(dv) < 1e-7:
            break
    T = max(0.0, p.c1 * w * w - p.c2 * w * (V_perp + v)) * p.couple(w)
    if p.ground_effect:
        z = max(h_rotor, 0.12)
        T /= max(0.6, 1.0 - (p.R_rotor / (4.0 * z)) ** 2)
    mu = float(np.linalg.norm(u_edge)) / (w * p.R_rotor)
    P = T * (V_perp + p.kappa * v) + p.P0 * (w / p.w_rated) ** 3 * (1.0 + p.k_mu * mu * mu)
    H = p.c_H * w * u_edge
    return T, H, max(P, 0.0), v


# ----------------------------------------------------------------------------- motor / ESC
def motor_current(p: Params, w: float, w_cmd: float, gov_int: float, V_bus: float, Q_ff: float):
    """Governor (PI on rotor speed) -> phase current with current and voltage limits."""
    e = w_cmd - w
    I_ff = Q_ff / (p.Kt * p.belt_ratio * p.belt_eff) + p.I0
    I_cmd = I_ff + p.gov_kp * e + gov_int
    wm = w * p.belt_ratio
    I_vlim = (p.d_max * V_bus - p.Kt * wm) / p.R_i
    I = min(max(I_cmd, 0.0), p.I_max, max(I_vlim, 0.0))
    sat = (I < I_cmd and e > 0) or (I > I_cmd and e < 0)
    return I, e, sat


def bus_power(p: Params, w: float, I: float) -> float:
    wm = w * p.belt_ratio
    P_in = p.Kt * wm * I + I * I * p.R_i + (p.P_iron_r * (wm / p.wm_rated) ** p.iron_exp if wm > 0 else 0.0)
    return P_in / p.esc_eff


# ----------------------------------------------------------------------------- dynamics
def derivatives(p: Params, t: float, x: np.ndarray, u_om: np.ndarray, u_eps: np.ndarray, wind: Wind,
                diag: bool = False):
    q = x[IQ:IQ + 4] / np.linalg.norm(x[IQ:IQ + 4])
    R = q_to_R(q)
    v = x[IV:IV + 3]
    wb = x[IW:IW + 3]
    om = x[IOM:IOM + 4]
    eps = x[IEPS:IEPS + 4]
    soc = x[ISOC]
    gov = x[IGOV:IGOV + 4]
    pos = x[IP:IP + 3]
    u_air_b = R.T @ (wind.at(t) - v)

    # rotor loads (independent of the bus voltage)
    T = np.zeros(4)
    Pa = np.zeros(4)
    F = np.zeros(3)
    M = np.zeros(3)
    dirs = []
    for i, k in enumerate(KEYS):
        r = p.r_rot[k]
        phi = math.radians(eps[i] + p.phi0_deg)
        d = p.R_mod[k] @ np.array([math.cos(phi), math.sin(phi), 0.0])
        s = p.spin[k]
        u_i = u_air_b - np.cross(wb, r)
        h = pos[2] + (R @ r)[2]
        Ti, Hi, Pi, _ = rotor_aero(p, om[i], d, s, u_i, h)
        Fi = Ti * (1.0 - p.download) * d + Hi
        F += Fi
        M += np.cross(r, Fi)
        T[i], Pa[i] = Ti, Pi
        dirs.append(d)

    # motors: two fixed-point passes on the bus voltage
    V_oc = ocv(p, soc)
    V_bus = V_oc
    I_ph = np.zeros(4)
    e_g = np.zeros(4)
    sat = [False] * 4
    for _ in range(2):
        P_bus = p.P_avionics
        for i in range(4):
            Q_ff = p.P_rated * (u_om[i] / p.w_rated) ** 3 / max(u_om[i], 1.0)
            I_ph[i], e_g[i], sat[i] = motor_current(p, om[i], u_om[i], gov[i], V_bus, Q_ff)
            P_bus += bus_power(p, om[i], I_ph[i])
        eps_rate = np.clip((u_eps - eps) / p.eps_tau, -p.eps_rate_max, p.eps_rate_max)
        P_bus += p.P_vec_slew * float(np.sum(np.abs(eps_rate))) / p.eps_rate_max
        disc = max(V_oc * V_oc - 4.0 * p.R_pack * P_bus, 1e-6)
        I_bus = (V_oc - math.sqrt(disc)) / (2.0 * p.R_pack)
        V_bus = V_oc - I_bus * p.R_pack

    dom = np.zeros(4)
    for i in range(4):
        Q_drive = p.Kt * (I_ph[i] - p.I0) * p.belt_ratio * p.belt_eff if om[i] > 1.0 else max(p.Kt * (I_ph[i] - p.I0), 0.0) * p.belt_ratio * p.belt_eff
        Q_aero = Pa[i] / max(om[i], 1.0)
        dom[i] = (Q_drive - Q_aero) / p.J_eff
        if om[i] <= 0.0 and dom[i] < 0.0:
            dom[i] = 0.0
    # reaction of the spinning parts on the airframe: d/dt(spin momentum) leaves the body,
    # the aero torque on the rotors is an external moment (total angular momentum balance)
    Hs = np.zeros(3)
    for i, k in enumerate(KEYS):
        s = p.spin[k]
        jm = p.J_rotor + p.J_motor * p.belt_ratio
        Hs += jm * om[i] * s
        M += -(Pa[i] / max(om[i], 1.0)) * s - jm * dom[i] * s

    # airframe drag and rotational damping
    F += 0.5 * p.rho * p.CdA * u_air_b * np.linalg.norm(u_air_b)
    M += -p.c_rot * wb * np.abs(wb)

    # ground contact (world)
    Fg_w = np.zeros(3)
    for c in p.contacts:
        pc = pos + R @ c
        if pc[2] < 0.0:
            vc = v + R @ np.cross(wb, c)
            N = max(0.0, -p.k_ground * pc[2] - p.c_ground * vc[2])
            vt = np.array([vc[0], vc[1], 0.0])
            sp = float(np.linalg.norm(vt))
            Ft = -p.mu_ground * N * math.tanh(sp / 0.05) * (vt / sp) if sp > 1e-9 else np.zeros(3)
            f = np.array([0.0, 0.0, N]) + Ft
            Fg_w += f
            M += np.cross(c, R.T @ f)

    acc = (R @ F + Fg_w) / p.m - np.array([0.0, 0.0, G0])
    dw = p.Jinv @ (M - np.cross(wb, p.J @ wb + Hs))

    deps = np.clip((u_eps - eps) / p.eps_tau, -p.eps_rate_max, p.eps_rate_max)
    dgov = np.array([0.0 if sat[i] else p.gov_ki * e_g[i] for i in range(4)])
    dx = np.zeros(NX)
    dx[IP:IP + 3] = v
    dx[IV:IV + 3] = acc
    dx[IQ:IQ + 4] = q_dot(q, wb)
    dx[IW:IW + 3] = dw
    dx[IOM:IOM + 4] = dom
    dx[IEPS:IEPS + 4] = deps
    dx[ISOC] = -I_bus / (3600.0 * p.cap_Ah)
    dx[IGOV:IGOV + 4] = dgov
    dx[ITH:ITH + 4] = -om                                  # rotor angle in the module frame (clockwise)
    if not diag:
        return dx
    return dx, dict(T=T, P_aero=Pa, I_ph=I_ph, V_bus=V_bus, I_bus=I_bus, P_bus=V_bus * I_bus, dirs=np.array(dirs),
                    F_body=F, Fg_w=Fg_w, u_air_b=u_air_b, Hs=Hs)
