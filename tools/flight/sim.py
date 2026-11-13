"""Mission trajectory, fixed-step RK4 integration and logging for the quad-cyclocopter.

Physics and control run at 250 Hz (dt 4 ms; contact, governor and actuator time constants
are all resolved: dt * omega_max < 0.7, inside the RK4 stability limit of 2.8). The log keeps
every step; summaries and the render track are taken from it.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import model as M
from .control import Controller, CtrlParams, Setpoint


# ----------------------------------------------------------------------------- trajectory
@dataclass
class Segment:
    t0: float
    t1: float
    p0: np.ndarray
    p1: np.ndarray
    yaw0: float           # rad
    yaw1: float
    phase: str


def _mj(tau: float):
    tau = min(max(tau, 0.0), 1.0)
    s = 10 * tau ** 3 - 15 * tau ** 4 + 6 * tau ** 5
    ds = 30 * tau ** 2 - 60 * tau ** 3 + 30 * tau ** 4
    dds = 60 * tau - 180 * tau ** 2 + 120 * tau ** 3
    return s, ds, dds


@dataclass
class Trajectory:
    segments: list
    t_takeoff: float          # controller takes over (ground before)
    t_landed: float           # ground idle after
    t_off: float              # rotors commanded to stop after

    def at(self, t: float) -> Setpoint:
        seg = self.segments[-1]
        for s in self.segments:
            if t < s.t1:
                seg = s
                break
        T = seg.t1 - seg.t0
        s, ds, dds = _mj((t - seg.t0) / T)
        dp = seg.p1 - seg.p0
        dy = seg.yaw1 - seg.yaw0
        mode = "fly" if self.t_takeoff <= t < self.t_landed else "ground"
        phase = seg.phase if mode == "fly" else ("off" if t >= self.t_off else "ground idle")
        return Setpoint(p=seg.p0 + dp * s, v=dp * ds / T, a=dp * dds / T ** 2,
                        yaw=seg.yaw0 + dy * s, yaw_rate=dy * ds / T, mode=mode, phase=phase)


def build_trajectory(start: np.ndarray, legs: list, t_ground: float, t_after: float, t_off_after: float = 2.0):
    """legs = [(duration_s, target_xyz or None (hold), target_yaw_deg or None (hold), phase), ...]"""
    segs = []
    t, p, yaw = 0.0, np.asarray(start, float), 0.0
    segs.append(Segment(0.0, t_ground, p, p, yaw, yaw, "ground idle"))
    t = t_ground
    for dur, tgt, ydeg, phase in legs:
        p1 = p if tgt is None else np.asarray(tgt, float)
        y1 = yaw if ydeg is None else math.radians(ydeg)
        segs.append(Segment(t, t + dur, p, p1, yaw, y1, phase))
        t, p, yaw = t + dur, p1, y1
    t_land = t
    segs.append(Segment(t, t + t_after + t_off_after + 5.0, p, p, yaw, yaw, "ground idle"))
    return Trajectory(segs, t_takeoff=t_ground, t_landed=t_land + 0.5, t_off=t_land + t_after), t_land + t_after + t_off_after


# ----------------------------------------------------------------------------- simulation
LOG_FIELDS = ("t", "x", "y", "z", "vx", "vy", "vz", "qw", "qx", "qy", "qz", "p", "q", "r",
              "roll", "pitch", "yaw", "xd", "yd", "zd", "yawd",
              "rpm1", "rpm2", "rpm3", "rpm4", "eps1", "eps2", "eps3", "eps4", "epsc1", "epsc2", "epsc3", "epsc4",
              "th1", "th2", "th3", "th4", "T1", "T2", "T3", "T4", "tilt1", "tilt2", "tilt3", "tilt4",
              "I1", "I2", "I3", "I4", "V_bus", "I_bus", "P_bus", "soc",
              "wind_x", "wind_y", "wind_z", "roll_d", "s_alloc", "Fz_ground", "phase_id")


@dataclass
class Result:
    log: dict
    phases: list
    params: M.Params
    meta: dict = field(default_factory=dict)

    def __getitem__(self, k):
        return self.log[k]


def simulate(p: M.Params, traj: Trajectory, t_end: float, wind: M.Wind | None = None,
             ctrl: Controller | None = None, dt: float = 0.004, x0: np.ndarray | None = None,
             stop=None) -> Result:
    wind = (wind or M.Wind()).prepare(t_end + 1.0)
    ctrl = ctrl or Controller(M.default_params())
    sp0 = traj.at(0.0)
    x = x0 if x0 is not None else M.initial_state(p, sp0.p - (p.cg - np.zeros(3)), yaw=sp0.yaw)
    n = int(round(t_end / dt))
    rows = np.zeros((n + 1, len(LOG_FIELDS)))
    phases: list[str] = []
    pid = {}
    u_om = np.zeros(4)
    u_eps = x[M.IEPS:M.IEPS + 4].copy()
    info = {}
    for k in range(n + 1):
        t = k * dt
        sp = traj.at(t)
        u_om, u_eps, info = ctrl.step(dt, x, sp, x[M.IOM:M.IOM + 4], x[M.IEPS:M.IEPS + 4])
        _, dg = M.derivatives(p, t, x, u_om, u_eps, wind, diag=True)
        # log
        R = M.q_to_R(x[M.IQ:M.IQ + 4])
        roll, pitch, yaw = M.euler_zyx(R)
        body_origin = x[M.IP:M.IP + 3] - R @ p.cg
        if sp.phase not in pid:
            pid[sp.phase] = len(phases)
            phases.append(sp.phase)
        tilt = [math.degrees(math.atan2(d[0], d[2])) for d in dg["dirs"]]
        w = wind.at(t)
        rows[k] = [t, *body_origin, *x[M.IV:M.IV + 3], *x[M.IQ:M.IQ + 4], *x[M.IW:M.IW + 3],
                   math.degrees(roll), math.degrees(pitch), math.degrees(yaw),
                   *sp.p, math.degrees(sp.yaw),
                   *(x[M.IOM:M.IOM + 4] / M.RPM), *x[M.IEPS:M.IEPS + 4], *u_eps, *x[M.ITH:M.ITH + 4],
                   *dg["T"], *tilt, *dg["I_ph"], dg["V_bus"], dg["I_bus"], dg["P_bus"], x[M.ISOC],
                   *w, math.degrees(info.get("roll_d", 0.0)), info.get("s_alloc", 1.0), dg["Fg_w"][2], pid[sp.phase]]
        if k == n or (stop is not None and stop(t, x, dg)):
            rows = rows[:k + 1]
            break
        # RK4 with the controller output held
        f = lambda tt, xx: M.derivatives(p, tt, xx, u_om, u_eps, wind)
        k1 = f(t, x)
        k2 = f(t + dt / 2, x + dt / 2 * k1)
        k3 = f(t + dt / 2, x + dt / 2 * k2)
        k4 = f(t + dt, x + dt * k3)
        x = x + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        x[M.IQ:M.IQ + 4] /= np.linalg.norm(x[M.IQ:M.IQ + 4])
        x[M.IOM:M.IOM + 4] = np.maximum(x[M.IOM:M.IOM + 4], 0.0)
        x[M.ISOC] = max(x[M.ISOC], 0.0)
    log = {name: rows[:, j] for j, name in enumerate(LOG_FIELDS)}
    # the setpoint columns above hold the CG setpoint; report it for the body origin too
    return Result(log=log, phases=phases, params=p, meta=dict(dt=dt, t_end=float(log["t"][-1])))


# ----------------------------------------------------------------------------- metrics
def phase_metrics(res: Result, p: M.Params) -> list[dict]:
    L = res.log
    # CG position from the body origin, for the tracking error against the CG setpoint
    out = []
    for i, name in enumerate(res.phases):
        m = L["phase_id"] == i
        if not np.any(m) or name in ("ground idle", "off"):
            continue
        idx = np.where(m)[0]
        cg = np.zeros((len(idx), 3))
        for j, kk in enumerate(idx):
            R = M.q_to_R(np.array([L["qw"][kk], L["qx"][kk], L["qy"][kk], L["qz"][kk]]))
            cg[j] = np.array([L["x"][kk], L["y"][kk], L["z"][kk]]) + R @ p.cg
        sp = np.stack([L["xd"][idx], L["yd"][idx], L["zd"][idx]], axis=1)
        err = np.linalg.norm(cg - sp, axis=1)
        spd = np.linalg.norm(np.stack([L["vx"][idx], L["vy"][idx], L["vz"][idx]], axis=1), axis=1)
        rpm = np.stack([L[f"rpm{j}"][idx] for j in range(1, 5)], axis=1)
        tilt = np.stack([L[f"tilt{j}"][idx] for j in range(1, 5)], axis=1)
        yaw_err = np.abs(((L["yaw"][idx] - L["yawd"][idx]) + 180.0) % 360.0 - 180.0)
        out.append(dict(phase=name, t0=float(L["t"][idx[0]]), t1=float(L["t"][idx[-1]]),
                        pos_err_max_m=float(err.max()), pos_err_rms_m=float(np.sqrt(np.mean(err ** 2))),
                        speed_max_ms=float(spd.max()),
                        roll_max_deg=float(np.abs(L["roll"][idx]).max()), pitch_max_deg=float(np.abs(L["pitch"][idx]).max()),
                        yaw_err_max_deg=float(yaw_err.max()),
                        rpm_min=float(rpm.min()), rpm_max=float(rpm.max()), tilt_max_deg=float(np.abs(tilt).max()),
                        P_bus_mean_W=float(L["P_bus"][idx].mean()), P_bus_max_W=float(L["P_bus"][idx].max()),
                        I_bus_max_A=float(L["I_bus"][idx].max()), V_bus_min=float(L["V_bus"][idx].min()),
                        I_phase_max_A=float(max(L[f"I{j}"][idx].max() for j in range(1, 5))),
                        s_alloc_min=float(L["s_alloc"][idx].min())))
    return out
