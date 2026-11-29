"""Flight controller of the v21.1 quad-cyclocopter.

Structure (runs at 250 Hz, zero-order hold):
  1. position loop (world): PID + drag feed-forward -> required force F_w
  2. attitude target: yaw from the mission, PITCH HELD LEVEL (the cyclorotors vector the
     forward force), roll = the tilt that puts the lateral force into the body X-Z plane
     (the rotor axes are all along body Y, so a cyclocopter cannot push sideways without rolling)
  3. attitude loop: geometric PD on SO(3) + integral (Lee et al. 2010 form) + gyroscopic term
  4. allocation: body wrench (Fx, Fz, Mx, My, Mz) -> four thrust vectors in the body X-Z plane
     (least-norm), priority to (Fz, Mx, My) when a rotor saturates, then
     thrust -> rpm command (T ~ rpm^2) and direction -> turntable angle (EQ-VEC-001, phi0 assumed).
The controller only knows nominal values (CAD CG, central thrust k_T, phi0 = 0.5 deg); the
robustness runs change the plant, not the controller.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .model import KEYS, G0, RPM, Params, Rx, Rz, q_to_R

E2 = np.array([0.0, 1.0, 0.0])


def vee(S: np.ndarray) -> np.ndarray:
    return np.array([S[2, 1], S[0, 2], S[1, 0]])


@dataclass
class CtrlParams:
    wn_xy: float = 1.5
    zeta_xy: float = 0.9
    ki_xy: float = 0.25
    wn_z: float = 2.2
    zeta_z: float = 0.9
    ki_z: float = 0.8
    int_xy_max: float = 4.0         # m s: integral authority ki * max = 1.0 m/s^2 horizontal, 3.2 m/s^2 vertical
    int_z_max: float = 4.0
    a_xy_max: float = 3.0
    a_up_max: float = 3.0
    a_down_max: float = 2.5
    roll_max_deg: float = 25.0
    wn_att: tuple = (9.0, 9.0, 4.0)
    zeta_att: float = 0.85
    ki_att: tuple = (3.0, 3.0, 1.0)
    phi0_deg: float = 0.5           # assumed thrust offset (nominal CFD value)
    rpm_min: float = 700.0
    rpm_idle: float = 1200.0
    spool_rate_rpm_s: float = 1000.0   # rotor speed command slew on the ground (spool up / down)
    cmd_rate_rpm_s: float = 3000.0     # in flight: keeps spool-up steps off the current limit, >> control needs
    drag_ff: bool = True
    level_body: bool = True         # False = conventional: pitch the body for the forward force


@dataclass
class Setpoint:
    p: np.ndarray
    v: np.ndarray
    a: np.ndarray
    yaw: float
    yaw_rate: float
    mode: str                        # "ground", "fly"
    phase: str


@dataclass
class Controller:
    plant_nominal: Params            # nominal model the controller is designed on (no robustness shifts)
    cp: CtrlParams = field(default_factory=CtrlParams)

    def __post_init__(self):
        p = self.plant_nominal
        self.m = p.m
        self.J = p.J
        self.r = np.array([p.r_rot_cad[k] - p.cg_cad for k in KEYS])          # rotor centres rel. nominal CG
        self.Rm = [p.R_mod[k] for k in KEYS]
        self.spin = np.array([p.spin[k] for k in KEYS])
        self.k_eff = p.k_T * (1.0 - p.download)                              # thrust per (rad/s)^2 seen by the controller
        self.T_max = self.k_eff * p.w_max ** 2 * p.couple(p.w_max)
        self.T_min = self.k_eff * (self.cp.rpm_min * RPM) ** 2
        # allocation matrix: unknowns f = [f1x, f1z, ..., f4x, f4z] (body, thrust in the X-Z plane)
        A = np.zeros((5, 8))
        for i, (x, y, z) in enumerate(self.r):
            A[0, 2 * i] = 1.0                                                # Fx
            A[1, 2 * i + 1] = 1.0                                            # Fz
            A[2, 2 * i + 1] = y                                              # Mx = y fz
            A[3, 2 * i] = z                                                  # My = z fx - x fz
            A[3, 2 * i + 1] = -x
            A[4, 2 * i] = -y                                                 # Mz = -y fx
        self.A = A
        self.Ap = A.T @ np.linalg.inv(A @ A.T)
        self.reset()

    def reset(self):
        self.ip = np.zeros(3)
        self.iR = np.zeros(3)
        self.eps_cmd = None
        self.w_prev = None
        self.last = {}

    # ------------------------------------------------------------------ helpers
    def eps_for(self, i: int, d_body: np.ndarray, eps_now: float) -> float:
        dm = self.Rm[i].T @ d_body
        e = math.degrees(math.atan2(dm[1], dm[0])) - self.cp.phi0_deg
        return eps_now + ((e - eps_now + 180.0) % 360.0 - 180.0)            # nearest equivalent (multi-turn)

    def hover_eps(self, eps_now: np.ndarray) -> np.ndarray:
        return np.array([self.eps_for(i, np.array([0.0, 0.0, 1.0]), eps_now[i]) for i in range(4)])

    def allocate(self, Fx, Fz, Mx, My, Mz):
        bp = np.array([0.0, Fz, Mx, My, 0.0])
        bs = np.array([Fx, 0.0, 0.0, 0.0, Mz])
        fp = (self.Ap @ bp).reshape(4, 2)
        fs = (self.Ap @ bs).reshape(4, 2)

        def ok(s):
            return np.all(np.linalg.norm(fp + s * fs, axis=1) <= self.T_max)

        s = 1.0
        if not ok(1.0):
            lo, hi = 0.0, 1.0
            if ok(0.0):
                for _ in range(14):
                    mid = 0.5 * (lo + hi)
                    lo, hi = (mid, hi) if ok(mid) else (lo, mid)
                s = lo
            else:
                s = 0.0
        f = fp + s * fs
        T = np.linalg.norm(f, axis=1)
        over = T > self.T_max
        f[over] *= (self.T_max / T[over])[:, None]
        T = np.linalg.norm(f, axis=1)
        return f, T, s

    def omega_for(self, T: np.ndarray) -> np.ndarray:
        """Rotor speed for thrust T on the design-point curve (T ~ rpm^2 x coupling factor)."""
        w = np.sqrt(T / self.k_eff)
        for _ in range(3):
            w = np.sqrt(T / (self.k_eff * np.array([self.plant_nominal.couple(v) for v in w])))
        return w

    def slew(self, w_cmd: np.ndarray, rate_rpm_s: float, dt: float) -> np.ndarray:
        d = rate_rpm_s * RPM * dt
        self.w_prev = self.w_prev + np.clip(w_cmd - self.w_prev, -d, d)
        return self.w_prev.copy()

    # ------------------------------------------------------------------ main step
    def step(self, dt: float, x: np.ndarray, sp: Setpoint, om: np.ndarray, eps: np.ndarray):
        """-> (omega_cmd rad/s (4), eps_cmd deg (4), info dict)."""
        from .model import IP, IQ, IV, IW
        cp = self.cp
        q = x[IQ:IQ + 4] / np.linalg.norm(x[IQ:IQ + 4])
        R = q_to_R(q)
        pos, vel, wb = x[IP:IP + 3], x[IV:IV + 3], x[IW:IW + 3]
        if self.w_prev is None:
            self.w_prev = np.array(om, float)
        if sp.mode == "ground":
            self.ip[:] = 0.0
            self.iR[:] = 0.0
            w_cmd = np.full(4, cp.rpm_idle * RPM) if sp.phase != "off" else np.zeros(4)
            w_cmd = self.slew(w_cmd, cp.spool_rate_rpm_s, dt)
            e_cmd = self.hover_eps(eps)
            self.last = dict(F_w=np.zeros(3), roll_d=0.0, s_alloc=1.0, T_cmd=np.zeros(4))
            return w_cmd, e_cmd, self.last

        # 1. position loop
        ep = sp.p - pos
        ev = sp.v - vel
        kp_xy, kd_xy = cp.wn_xy ** 2, 2 * cp.zeta_xy * cp.wn_xy
        kp_z, kd_z = cp.wn_z ** 2, 2 * cp.zeta_z * cp.wn_z
        self.ip += ep * dt
        self.ip[:2] = np.clip(self.ip[:2], -cp.int_xy_max, cp.int_xy_max)
        self.ip[2] = np.clip(self.ip[2], -cp.int_z_max, cp.int_z_max)
        a = sp.a + np.array([kp_xy * ep[0] + kd_xy * ev[0] + cp.ki_xy * self.ip[0],
                             kp_xy * ep[1] + kd_xy * ev[1] + cp.ki_xy * self.ip[1],
                             kp_z * ep[2] + kd_z * ev[2] + cp.ki_z * self.ip[2]])
        ah = float(np.linalg.norm(a[:2]))
        if ah > cp.a_xy_max:
            a[:2] *= cp.a_xy_max / ah
        a[2] = float(np.clip(a[2], -cp.a_down_max, cp.a_up_max))
        F_w = self.m * (a + np.array([0.0, 0.0, G0]))
        if cp.drag_ff:
            pn = self.plant_nominal
            u = R.T @ (-vel)
            w_avg = float(np.mean(om)) if np.mean(om) > 1 else pn.w_rated * 0.8
            u_xz = np.array([u[0], 0.0, u[2]])
            D_b = 0.5 * pn.rho * pn.CdA * u * np.linalg.norm(u) + 4.0 * pn.c_H * w_avg * u_xz * 0.5
            F_w -= R @ D_b

        # 2. attitude target
        psi = sp.yaw
        FH = Rz(psi).T @ F_w
        if cp.level_body:
            roll_d = math.atan2(-FH[1], FH[2])
            pitch_d = 0.0
        else:   # conventional multirotor: tilt the whole body for the horizontal force
            roll_d = math.atan2(-FH[1], FH[2])
            pitch_d = math.atan2(FH[0], math.hypot(FH[1], FH[2]))
        rmax = math.radians(cp.roll_max_deg)
        roll_d = float(np.clip(roll_d, -rmax, rmax))
        Rd = Rz(psi) @ (np.array([[math.cos(pitch_d), 0.0, -math.sin(pitch_d)], [0.0, 1.0, 0.0],
                                  [math.sin(pitch_d), 0.0, math.cos(pitch_d)]]) if pitch_d else np.eye(3)) @ Rx(roll_d)
        F_b = R.T @ F_w

        # 3. attitude loop (geometric)
        eR = 0.5 * vee(Rd.T @ R - R.T @ Rd)
        Wd = np.array([0.0, 0.0, sp.yaw_rate])
        eW = wb - R.T @ Rd @ Wd
        self.iR = np.clip(self.iR + eR * dt, -0.3, 0.3)
        Jd = np.diag(self.J)
        wn = np.array(cp.wn_att)
        Kr = Jd * wn ** 2
        Kw = Jd * 2 * cp.zeta_att * wn
        Ki = Jd * np.array(cp.ki_att) * wn ** 2 * 0.25
        pn = self.plant_nominal
        jm = pn.J_rotor + pn.J_motor * pn.belt_ratio
        H = jm * (om[:, None] * self.spin).sum(axis=0)
        Mc = -Kr * eR - Kw * eW - Ki * self.iR + np.cross(wb, self.J @ wb + H)
        # rotor drag-torque reaction (steady part), known from the commanded speeds
        Q = pn.P_rated * (om / pn.w_rated) ** 3 / np.maximum(om, 1.0)
        M_react = -(Q[:, None] * self.spin).sum(axis=0)
        Mc = Mc - M_react

        # 4. allocation
        f, T, s = self.allocate(F_b[0], F_b[2], Mc[0], Mc[1], Mc[2])
        T_use = np.maximum(T, self.T_min)
        w_cmd = self.slew(self.omega_for(T_use), cp.cmd_rate_rpm_s, dt)
        e_cmd = np.zeros(4)
        for i in range(4):
            d = np.array([f[i, 0], 0.0, f[i, 1]])
            nd = np.linalg.norm(d)
            e_cmd[i] = self.eps_for(i, d / nd, eps[i]) if nd > 0.05 else (self.eps_cmd[i] if self.eps_cmd is not None else eps[i])
        self.eps_cmd = e_cmd
        self.last = dict(F_w=F_w, F_b=F_b, M_cmd=Mc, roll_d=roll_d, pitch_d=pitch_d, s_alloc=s, T_cmd=T, eR=eR)
        return w_cmd, e_cmd, self.last
