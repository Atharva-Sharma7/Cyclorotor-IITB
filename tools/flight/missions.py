"""Scenarios for the v21.1 quad-cyclocopter flight simulation.

  python -m tools.flight.missions            # all scenarios -> docs/research/flight_sim/
  python -m tools.flight.missions --quick    # nominal mission only

Outputs (docs/research/flight_sim/): mission_nominal.csv / mission_robust.csv (50 Hz logs),
summary.json, trims.csv, endurance.csv, render_track_nominal.csv (120 Hz, for the cloud render),
figures/ (tools/flight/plots.py).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np

from . import model as M
from . import sim as S
from .control import Controller, CtrlParams

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "flight_sim"


# ----------------------------------------------------------------------------- mission
def nominal_legs(z0: float):
    """Demonstration mission (CG positions, world frame x fwd / y left / z up, yaw in deg)."""
    return [
        (4.0, [0.0, 0.0, 1.7], None, "takeoff"),
        (3.0, None, None, "hover"),
        (12.0, [24.0, 0.0, 1.7], None, "forward flight, level body"),
        (3.0, None, None, "hover"),
        (8.0, [24.0, 8.0, 1.7], None, "sideways flight (roll)"),
        (4.0, None, 90.0, "yaw 90 deg in place"),
        (4.0, [24.0, 8.0, 3.5], None, "climb"),
        (8.0, None, None, "hover in a 4 m/s side gust"),
        (14.0, [0.0, 0.0, 3.0], 0.0, "return while yawing back"),
        (5.0, [0.0, 0.0, 0.6], None, "descent"),
        (3.0, [0.0, 0.0, z0 - 0.02], None, "touchdown"),
    ]


def phase_table(z0: float = 0.1703, t_ground: float = 2.0):
    """[(name, t0, t1), ...] of the flying phases of the demonstration mission."""
    out, t = [], t_ground
    for dur, _, _, name in nominal_legs(z0):
        out.append((name, t, t + dur))
        t += dur
    return out


GUST = M.Gust(t0=42.0, dur=2.0, vec=np.array([4.0, 0.0, 0.0]))   # world +x = body -y after the yaw


def run_mission(p: M.Params, wind: M.Wind, cp: CtrlParams | None = None, label: str = "") -> S.Result:
    z0 = 0.2 + p.cg_cad[2]                                       # resting CG height (skids on the ground)
    traj, t_end = S.build_trajectory([0.0, 0.0, z0], nominal_legs(z0), t_ground=2.0, t_after=1.5)
    ctrl = Controller(M.default_params(), cp or CtrlParams())
    t = time.time()
    res = S.simulate(p, traj, t_end, wind=wind, ctrl=ctrl)
    res.meta.update(label=label, wall_s=time.time() - t, t_end=t_end)
    return res


# ----------------------------------------------------------------------------- trims
def trim_level(p: M.Params, V: float, level: bool = True):
    """Steady straight flight at V (m/s, along body +X in still air).
    level=True: body level, thrust vectored forward. level=False: thrust along body +Z, body pitched.
    -> dict(rpm, tilt_deg, pitch_deg, T, P_shaft_total, P_bus_total)."""
    W = p.m * M.G0
    s = np.array([0.0, -1.0, 0.0])
    w = math.sqrt(W / 4.0 / (p.k_T * (1 - p.download)))
    ang = 0.0
    for _ in range(60):
        if level:
            pitch = 0.0
            d = np.array([math.sin(ang), 0.0, math.cos(ang)])
        else:
            pitch = ang
            d = np.array([0.0, 0.0, 1.0])
        Rb = M.Ry(pitch)                                    # +pitch here = nose down, tilts body +Z toward +X
        u_w = np.array([-V, 0.0, 0.0])
        u_b = Rb.T @ u_w
        T, H, P, _ = M.rotor_aero(p, w, d, s, u_b, 5.0)
        F_b = 4.0 * (T * (1 - p.download) * d + H) + 0.5 * p.rho * p.CdA * u_b * np.linalg.norm(u_b)
        F_w = Rb @ F_b
        ex, ez = F_w[0], F_w[2] - W
        # update speed for the vertical balance and the angle for the horizontal balance
        Tn = max(T, 1e-3)
        w *= math.sqrt(max(0.2, 1.0 - ez / (4.0 * Tn)))
        ang += -ex / max(F_w[2], 1.0) * 0.8
        if abs(ex) < 1e-4 and abs(ez) < 1e-4:
            break
    I = (P / w) / (p.Kt * p.belt_ratio * p.belt_eff) + p.I0
    Pb = 4.0 * M.bus_power(p, w, I) + p.P_avionics
    return dict(V=V, level=level, rpm=w / M.RPM, tilt_deg=math.degrees(ang) if level else 0.0,
                pitch_deg=0.0 if level else -math.degrees(ang), T=T, P_shaft_total=4 * P, P_bus_total=Pb,
                I_phase=I, rpm_ok=w <= p.w_max * 1.0001)


def climb_rate_at_ceiling(p: M.Params) -> float:
    """Steady vertical climb speed with all rotors at the governor ceiling (body drag CdA_z)."""
    W = p.m * M.G0
    lo, hi = 0.0, 15.0
    for _ in range(40):
        Vc = 0.5 * (lo + hi)
        T, _, _, _ = M.rotor_aero(p, p.w_max, np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]),
                                  np.array([0.0, 0.0, -Vc]), 5.0)
        net = 4 * T * (1 - p.download) - W - 0.5 * p.rho * p.CdA[2] * Vc * Vc
        lo, hi = (Vc, hi) if net > 0 else (lo, Vc)
    return lo


# ----------------------------------------------------------------------------- endurance
def endurance(p: M.Params, cap_Ah: float, batt_kg: float, base_batt_kg: float = 0.560, soc_end: float = 0.20):
    """Quasi-steady hover at 1.7 m until SOC = soc_end. -> (minutes, table of t, soc, V, P)."""
    q = p.with_(m=p.m - base_batt_kg + batt_kg, cap_Ah=cap_Ah)
    W = q.m * M.G0
    w = math.sqrt(W / 4.0 / (q.k_T * (1 - q.download)))
    for _ in range(30):
        T, _, P, _ = M.rotor_aero(q, w, np.array([0.0, 0.0, 1.0]), np.array([0.0, -1.0, 0.0]), np.zeros(3), 5.0)
        w *= math.sqrt(W / 4.0 / (T * (1 - q.download)))
    I = (P / w) / (q.Kt * q.belt_ratio * q.belt_eff) + q.I0
    Pbus = 4 * M.bus_power(q, w, I) + q.P_avionics
    soc, t, dt, rows = 1.0, 0.0, 1.0, []
    while soc > soc_end:
        Voc = M.ocv(q, soc)
        Ib = (Voc - math.sqrt(Voc * Voc - 4 * q.R_pack * Pbus)) / (2 * q.R_pack)
        rows.append((t, soc, Voc - Ib * q.R_pack, Ib, Pbus))
        soc -= Ib * dt / (3600.0 * q.cap_Ah)
        t += dt
    return t / 60.0, rows, dict(m=q.m, rpm=w / M.RPM, P_bus=Pbus)


# ----------------------------------------------------------------------------- output helpers
def write_log(res: S.Result, path: Path, every: int = 5):
    L = res.log
    keys = [k for k in S.LOG_FIELDS]
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys + ["phase"])
        for i in range(0, len(L["t"]), every):
            w.writerow([f"{L[k][i]:.5g}" for k in keys] + [res.phases[int(L["phase_id"][i])]])


def write_render_track(res: S.Result, path: Path, fps: float = 120.0):
    """Body pose + rotor angles + turntable angles + thrusts, resampled to `fps` (quaternion nlerp)."""
    L = res.log
    t = L["t"]
    tt = np.arange(0.0, t[-1], 1.0 / fps)
    cols = {"x": None, "y": None, "z": None, "th1": None, "th2": None, "th3": None, "th4": None,
            "eps1": None, "eps2": None, "eps3": None, "eps4": None, "T1": None, "T2": None, "T3": None, "T4": None}
    for k in cols:
        cols[k] = np.interp(tt, t, L[k])
    qs = np.stack([L["qw"], L["qx"], L["qy"], L["qz"]], axis=1)
    idx = np.clip(np.searchsorted(t, tt) - 1, 0, len(t) - 2)
    f = ((tt - t[idx]) / (t[idx + 1] - t[idx]))[:, None]
    q0, q1 = qs[idx], qs[idx + 1]
    q1 = np.where((np.sum(q0 * q1, axis=1) < 0)[:, None], -q1, q1)
    qi = (1 - f) * q0 + f * q1
    qi /= np.linalg.norm(qi, axis=1)[:, None]
    ph = np.array(res.phases)[L["phase_id"][idx].astype(int)]
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["t", "x", "y", "z", "qw", "qx", "qy", "qz", "th1", "th2", "th3", "th4",
                    "eps1", "eps2", "eps3", "eps4", "T1", "T2", "T3", "T4", "phase"])
        for i in range(len(tt)):
            w.writerow([f"{tt[i]:.5f}", *(f"{cols[k][i]:.6f}" for k in ("x", "y", "z")), *(f"{v:.7f}" for v in qi[i]),
                        *(f"{cols[k][i]:.5f}" for k in ("th1", "th2", "th3", "th4")),
                        *(f"{cols[k][i]:.4f}" for k in ("eps1", "eps2", "eps3", "eps4")),
                        *(f"{cols[k][i]:.4f}" for k in ("T1", "T2", "T3", "T4")), ph[i]])
    return len(tt)


def mission_summary(res: S.Result) -> dict:
    L = res.log
    flying = L["Fz_ground"] < 1e-6
    energy_Wh = float(np.trapezoid(L["P_bus"], L["t"]) / 3600.0)
    return dict(label=res.meta.get("label"), duration_s=float(L["t"][-1]), wall_clock_s=round(res.meta.get("wall_s", 0.0), 1),
                airborne_s=float(np.sum(flying) * res.meta["dt"]),
                distance_m=float(np.sum(np.linalg.norm(np.diff(np.stack([L["x"], L["y"], L["z"]], 1), axis=0), axis=1))),
                energy_Wh=energy_Wh, soc_end=float(L["soc"][-1]), V_bus_min=float(L["V_bus"].min()),
                P_bus_max_W=float(L["P_bus"].max()), I_bus_max_A=float(L["I_bus"].max()),
                I_phase_max_A=float(max(L[f"I{j}"].max() for j in range(1, 5))),
                rpm_max=float(max(L[f"rpm{j}"].max() for j in range(1, 5))),
                roll_max_deg=float(np.abs(L["roll"]).max()), pitch_max_deg=float(np.abs(L["pitch"]).max()),
                touchdown_speed_ms=float(touchdown_speed(L)),
                phases=S.phase_metrics(res, res.params))


def touchdown_speed(L) -> float:
    g = L["Fz_ground"] > 1.0
    t = L["t"]
    idx = np.where(g & (t > 10.0))[0]
    if len(idx) == 0:
        return float("nan")
    k = idx[0]
    return abs(L["vz"][max(k - 1, 0)])


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    p = M.default_params()
    summary["vehicle"] = dict(AUW_kg=p.m, CG_cad_m=p.cg_cad.tolist(), J_kgm2=p.J.tolist(), rotor_J_kgm2=p.J_rotor,
                              k_T=p.k_T, T_rated_N=p.T_rated, rpm_rated=p.rpm_rated, P_shaft_rated_W=p.P_rated,
                              P0_profile_rated_W=p.P0, P_iron_rated_W=p.P_iron_r, J_eff_kgm2=p.J_eff,
                              hover_rpm_trim=trim_level(p, 0.0)["rpm"], hover_P_bus_W=trim_level(p, 0.0)["P_bus_total"],
                              TW_rated_central=4 * p.T_rated / (p.m * M.G0), TW_rated_low=4 * 13.21 / (p.m * M.G0))

    # 1. nominal mission
    nominal = run_mission(p, M.Wind(gusts=[GUST]), label="nominal")
    write_log(nominal, OUT / "mission_nominal.csv")
    n_frames = write_render_track(nominal, OUT / "render_track_nominal.csv")
    summary["nominal"] = mission_summary(nominal)
    summary["nominal"]["render_track_samples_120Hz"] = n_frames
    print("nominal", json.dumps({k: v for k, v in summary["nominal"].items() if k != "phases"}, indent=0))
    np.savez_compressed(OUT / "mission_nominal_full.npz", **nominal.log, phases=np.array(nominal.phases))

    if not a.quick:
        # 2. robustness: low-edge thrust, phi0 at the LOM-1 extreme (controller still assumes 0.5),
        #    CG 15 mm forward, inflow sensitivity 1.5, 2 m/s headwind + turbulence + the same gust
        pr = p.with_(thrust_scale=13.21 / 14.68, phi0_deg=21.8, cg_shift=np.array([0.015, 0.0, 0.0]), sigma_in=1.5)
        wind = M.Wind(steady=np.array([-2.0, 1.0, 0.0]), gusts=[GUST], turb_sigma=0.6)
        robust = run_mission(pr, wind, label="robust")
        write_log(robust, OUT / "mission_robust.csv")
        summary["robust"] = mission_summary(robust)
        summary["robust"]["plant_changes"] = dict(thrust_scale=13.21 / 14.68, phi0_plant_deg=21.8, phi0_controller_deg=0.5,
                                                  cg_shift_m=[0.015, 0.0, 0.0], sigma_in=1.5,
                                                  wind_steady_ms=[-2.0, 1.0, 0.0], turbulence_sigma_ms=0.6)
        print("robust", json.dumps({k: v for k, v in summary["robust"].items() if k not in ("phases", "plant_changes")}, indent=0))
        np.savez_compressed(OUT / "mission_robust_full.npz", **robust.log, phases=np.array(robust.phases))

        # 3. trims: level body vs pitched body, 0..8 m/s
        rows = []
        for V in np.arange(0.0, 8.01, 0.5):
            for lev in (True, False):
                rows.append(trim_level(p, float(V), lev))
        with open(OUT / "trims.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        summary["trims"] = dict(level_8ms=[r for r in rows if r["V"] == 8.0 and r["level"]][0],
                                pitched_8ms=[r for r in rows if r["V"] == 8.0 and not r["level"]][0],
                                min_power_level=min((r for r in rows if r["level"]), key=lambda r: r["P_bus_total"]),
                                climb_rate_at_ceiling_ms={s: climb_rate_at_ceiling(p.with_(sigma_in=s)) for s in (0.5, 1.0, 1.5)})

        # 4. endurance (hover to 20 % SOC), battery options of the same 6S family [HYP 0.14 kg/Ah]
        er = []
        for cap in (4.0, 5.0, 6.0):
            mins, tab, info = endurance(p, cap, 0.14 * cap)
            er.append(dict(cap_Ah=cap, batt_kg=0.14 * cap, AUW_kg=info["m"], hover_rpm=info["rpm"], P_bus_W=info["P_bus"],
                           minutes_to_20pct=mins, V_end=tab[-1][2]))
        with open(OUT / "endurance.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(er[0].keys()))
            w.writeheader()
            w.writerows(er)
        summary["endurance"] = er

    with open(OUT / "summary.json", "w") as f:
        json.dump(summary, f, indent=1, default=float)
    print("written", OUT)


if __name__ == "__main__":
    main()
