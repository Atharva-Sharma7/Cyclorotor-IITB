"""Module-level time simulation of the two control loops of CycloDrone-M2 (CAD v21.3).

1. Thrust-direction loop: Pololu #5200 380:1 gearmotor -> 15T/68T gear -> turntable, position control on
   the motor encoder, loaded by the 4P turntable-torque waveform of the 26 Nov load set.
2. Rotor-speed governor: V2812 KV925 + ESC -> 5.5:1 belt -> rotor, PI on eRPM telemetry, loaded by the
   CFD rotor torque.

Every input is listed in INPUTS with its source. Predictions only: no hardware exists.

Run:  python -P -E tools/cyclo/steering_sim.py      (writes docs/research/steering_sim/)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "research" / "steering_sim"

KGCM = 0.0980665  # N·m per kg·cm
RPM = 2.0 * math.pi / 60.0

INPUTS = {
    # Pololu #5200 380:1 HPCB 6 V, pololu.com/product/5200/specs (read 27 Nov 2026)
    "gm_ratio": 379.17, "gm_V": 6.0, "gm_noload_rpm": 85.0, "gm_noload_A": 0.15,
    "gm_stall_kgcm": 5.0, "gm_stall_A": 1.5, "gm_maxeff_kgcm": 1.0, "gm_maxeff_A": 0.40, "gm_maxeff_rpm": 68.0,
    "gm_gearbox_limit_kgcm": 2.5,  # instantaneous gearbox limit, cad/v21_2/CHANGES.md section 9 (Pololu)
    "gm_encoder_counts_per_motor_rev": 12,  # Pololu: 12 counts per motor rev, both edges of both channels
    # motor rotor inertia: not published; micro-motor class estimate, swept
    "gm_rotor_J_gcm2": [0.02, 0.05, 0.10],
    # turntable gear and load, cad/v21_3 LISP (68T/15T m0.8); efficiency 0.85 as in fixes_2026_11_25.py
    "tt_teeth": 68, "pinion_teeth": 15, "gear_eff": 0.85,
    # turntable torque at 2505 rpm, tools/fea/rerun_2026_11_26/loads/LOADS.md (SF16 blade, e 14.0, aero 1.0)
    "load_cases": {
        "mu0.09": {"mean": -0.304, "amp4P": 0.303, "src": "LOADS.md design case, pivot friction 0.09"},
        "mu0": {"mean": -0.157, "amp4P": 0.297, "src": "LOADS.md without friction (min -0.454 N·m)"},
        "rotor_stopped": {"mean": 0.0, "amp4P": 0.0, "src": "ground steering, rotor not turning"},
    },
    "rotor_rpm": 2505.0,
    # controller: Pico 2 at 1 kHz, DRV8838 at the gearmotor supply
    "ctrl_hz": 1000.0, "supply_V": [6.0, 5.0],
    # governor
    "rotor_J_kgm2_cad": 0.00176152,  # AutoCAD v21.3, rotating solids at their densities (27 Nov 2026)
    "motor_bell_J_kgm2": 5.0e-6,  # V2812 bell estimate (about 25 g at r 14 mm), reflected x 5.5^2
    "belt_ratio": 5.5, "belt_eff": 0.95, "kv": 925.0, "motor_I0_A": 1.16,  # I0: cad/v21_2/CHANGES.md maker data
    "phase_R_ohm": [0.05, 0.10, 0.17],  # motor + ESC + wiring: not published, swept
    "rotor_torque_Nm": {"central": 1.611, "high_edge": 2.296},  # 421 / 600 W at 2495 rpm (design_point_v21_3.json power_note)
    "set_rpm": 2495.0, "battery_V": {"full": 25.2, "nominal": 22.2, "late": 21.0},
    "telemetry_delay_s": 0.002,
}


# ----------------------------------------------------------------------------- gearmotor model
def gearmotor(V=6.0):
    """Linear DC model at the gearbox output, fitted to Pololu's stall and no-load points.
    Kt (output) from stall torque over (I_stall - I0): it includes the gearbox losses at stall."""
    p = INPUTS
    R = p["gm_V"] / p["gm_stall_A"]
    w_nl = p["gm_noload_rpm"] * RPM
    Ke = (p["gm_V"] - p["gm_noload_A"] * R) / w_nl
    Kt = p["gm_stall_kgcm"] * KGCM / (p["gm_stall_A"] - p["gm_noload_A"])
    tau_c = Kt * p["gm_noload_A"]  # running friction at the output
    return {"R": R, "Ke": Ke, "Kt": Kt, "tau_c": tau_c, "V": V}


def gearmotor_check():
    m = gearmotor()
    tau = INPUTS["gm_maxeff_kgcm"] * KGCM
    I = INPUTS["gm_noload_A"] + tau / m["Kt"]
    w = (m["V"] - I * m["R"]) / m["Ke"]
    return {"maxeff_current_A_model": I, "maxeff_rpm_model": w / RPM,
            "maxeff_current_A_pololu": INPUTS["gm_maxeff_A"], "maxeff_rpm_pololu": INPUTS["gm_maxeff_rpm"]}


# ----------------------------------------------------------------------------- steering simulation
def steer(step_deg, load="mu0.09", V=6.0, Jr_gcm2=0.05, t_end=2.5, dt=1.0e-5, kp=None, kd=None,
          record=False):
    """Position step of the turntable while the rotor runs. Angles in turntable degrees, + = CCW
    (the load torque is negative, i.e. it pushes the turntable CW, so a + step works against it)."""
    p, m = INPUTS, gearmotor(V)
    N = p["tt_teeth"] / p["pinion_teeth"]
    eta = p["gear_eff"]
    G = p["gm_ratio"]
    J = Jr_gcm2 * 1e-7 * G * G  # at the gearbox output, kg m^2 (turntable inertia is negligible after /N^2)
    lc = p["load_cases"][load]
    w4 = 4.0 * p["rotor_rpm"] * RPM
    q = 360.0 / (p["gm_encoder_counts_per_motor_rev"] * G * N)  # turntable deg per count
    kp = 6.0 / 3.0 if kp is None else kp  # V per turntable degree
    kd = 0.10 if kd is None else kd  # V per (turntable deg/s)
    nctrl = int(round(1.0 / (p["ctrl_hz"] * dt)))
    th = 0.0  # gearbox-output angle, rad
    w = 0.0
    u = 0.0
    th_meas_prev = 0.0
    wm = 0.0
    ref = step_deg
    n = int(t_end / dt)
    tt = np.empty(n) if record else None
    ang = np.empty(n) if record else None
    cur = np.empty(n) if record else None
    Ipk, t90, t_set, over = 0.0, None, None, 0.0
    hold_I = []
    for k in range(n):
        t = k * dt
        if k % nctrl == 0:  # controller sample: quantised encoder, backward-difference rate
            th_tt = th / N * 180.0 / math.pi
            th_meas = math.floor(th_tt / q) * q
            wm = (th_meas - th_meas_prev) * p["ctrl_hz"]
            th_meas_prev = th_meas
            u = max(-V, min(V, kp * (ref - th_meas) - kd * wm))
        tauL_tt = lc["mean"] + lc["amp4P"] * math.sin(w4 * t)  # on the turntable
        # load at the gearbox output; gear losses depend on the power direction
        tauL = tauL_tt / N
        tauL = tauL / eta if (tauL * w <= 0.0) else tauL * eta
        I = (u - m["Ke"] * w) / m["R"]
        tau_m = m["Kt"] * I
        drive = tau_m + tauL
        if abs(w) < 1e-6 and abs(drive) <= m["tau_c"]:
            w = 0.0  # static friction holds
        else:
            fr = -m["tau_c"] * (math.copysign(1.0, w) if abs(w) >= 1e-6 else math.copysign(1.0, drive))
            w_new = w + (drive + fr) / J * dt
            if w != 0.0 and w * w_new < 0.0 and abs(drive) <= m["tau_c"]:
                w_new = 0.0
            w = w_new
        th += w * dt
        Ipk = max(Ipk, abs(I))
        a = th / N * 180.0 / math.pi
        if t90 is None and abs(a) >= 0.9 * abs(step_deg):
            t90 = t
        over = max(over, (a - step_deg) * math.copysign(1.0, step_deg))
        if abs(a - step_deg) > 1.0:
            t_set = None
        elif t_set is None:
            t_set = t
        if t > t_end - 0.3:
            hold_I.append(abs(I))
        if record:
            tt[k], ang[k], cur[k] = t, a, I
    res = {"step_deg": step_deg, "load": load, "V": V, "Jr_gcm2": Jr_gcm2, "t90_s": t90, "t_settle_1deg_s": t_set,
           "overshoot_deg": over, "final_err_deg": a - step_deg, "peak_current_A": Ipk,
           "hold_current_mean_A": float(np.mean(hold_I)) if hold_I else None}
    if record:
        res["_trace"] = (tt[::20], ang[::20], cur[::20])
    return res


def torque_budget():
    """Mean and peak torque at the gearbox output against Pololu's ratings, per load case."""
    p = INPUTS
    N = p["tt_teeth"] / p["pinion_teeth"]
    out = {}
    for k, lc in p["load_cases"].items():
        mean = abs(lc["mean"]) / N / p["gear_eff"] / KGCM
        peak = (abs(lc["mean"]) + lc["amp4P"]) / N / p["gear_eff"] / KGCM
        lo = lc["mean"] + lc["amp4P"]
        out[k] = {"mean_kgcm": mean, "peak_kgcm": peak,
                  "mean_vs_maxeff_margin": (p["gm_maxeff_kgcm"] / mean) if mean > 0 else None,
                  "peak_vs_gearbox_limit_margin": (p["gm_gearbox_limit_kgcm"] / peak) if peak > 0 else None,
                  "turntable_torque_range_Nm": [lc["mean"] - lc["amp4P"], lo],
                  "one_flank_loading": (lo <= 0.0 or lc["mean"] - lc["amp4P"] >= 0.0)}
    return out


def ripple_motion(Jr_gcm2):
    """Turntable angle ripple caused by the 4P torque, if the drive were rigid (inertia-limited)."""
    p = INPUTS
    N = p["tt_teeth"] / p["pinion_teeth"]
    J = Jr_gcm2 * 1e-7 * p["gm_ratio"] ** 2 * N * N  # at the turntable
    w4 = 4.0 * p["rotor_rpm"] * RPM
    return {lc: (v["amp4P"] / (J * w4 * w4)) * 180.0 / math.pi for lc, v in p["load_cases"].items()}


# ----------------------------------------------------------------------------- governor simulation
def governor_steady(R, Vb, Q):
    p = INPUTS
    Kt = 60.0 / (2.0 * math.pi * p["kv"])
    wm = p["set_rpm"] * RPM * p["belt_ratio"]
    tau_m = Q / p["belt_ratio"] / p["belt_eff"]
    I = tau_m / Kt + p["motor_I0_A"]
    Vneed = Kt * wm + I * R
    return {"I_A": I, "throttle": Vneed / Vb}


def governor(R=0.10, Vb=22.2, Q0=1.611, dist=0.10, t_end=3.0, dt=1.0e-4, kp=0.004, ki=0.04, record=False):
    """PI governor on telemetry rpm. At t=1 s the rotor torque steps by dist (e.g. +10 %); from t=1.8 s the
    battery sags 0.5 V/s (end-of-pack trend, exaggerated)."""
    p = INPUTS
    Kt = 60.0 / (2.0 * math.pi * p["kv"])
    nb = p["belt_ratio"]
    J = p["rotor_J_kgm2_cad"] + p["motor_bell_J_kgm2"] * nb * nb
    w0 = p["set_rpm"] * RPM
    w = w0
    integ = governor_steady(R, Vb, Q0)["throttle"]
    delay = int(p["telemetry_delay_s"] / dt)
    buf = [w] * (delay + 1)
    nctrl = int(round(1.0 / (1000.0 * dt)))
    d = integ
    sat = False
    devmax = 0.0
    n = int(t_end / dt)
    tr = [] if record else None
    for k in range(n):
        t = k * dt
        V = Vb - (0.5 * (t - 1.8) if t > 1.8 else 0.0)
        Q = Q0 * (1.0 + (dist if t >= 1.0 else 0.0)) * (w / w0) ** 2
        if k % nctrl == 0:
            e = (w0 - buf[0]) / RPM  # rpm error
            integ += ki * e * 0.001
            integ = min(1.0, max(0.0, integ))
            d = integ + kp * e
            sat = sat or d >= 1.0
            d = min(1.0, max(0.0, d))
        wm = w * nb
        I = (d * V - Kt * wm) / R
        tau = Kt * (I - p["motor_I0_A"]) if I > p["motor_I0_A"] else 0.0
        w += (tau * nb * p["belt_eff"] - Q) / J * dt
        buf.append(w)
        buf.pop(0)
        if t > 0.2:
            devmax = max(devmax, abs(w - w0) / RPM)
        if record and k % 10 == 0:
            tr.append((t, w / RPM, d, I))
    return {"R": R, "Vb": Vb, "Q0": Q0, "dist": dist, "max_dev_rpm": devmax, "throttle_saturated": sat,
            "final_throttle": d, "_trace": tr}


# ----------------------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"inputs": INPUTS, "gearmotor_model_check": gearmotor_check(), "torque_budget": torque_budget(),
           "ripple_turntable_deg": {str(j): ripple_motion(j) for j in INPUTS["gm_rotor_J_gcm2"]}}

    # gain choice: fastest settle with overshoot < 0.5 deg for the worst load, 90 deg against it
    best = None
    for kp in (1.0, 2.0, 3.0, 4.0):
        for kd in (0.02, 0.05, 0.08, 0.12):
            r = steer(90.0, "mu0.09", 6.0, 0.05, kp=kp, kd=kd, t_end=2.0, dt=2e-5)
            ok = r["overshoot_deg"] < 0.5 and r["t_settle_1deg_s"] is not None
            if ok and (best is None or r["t_settle_1deg_s"] < best[2]):
                best = (kp, kd, r["t_settle_1deg_s"])
    kp, kd = best[0], best[1]
    res["gains"] = {"kp_V_per_deg": kp, "kd_V_per_deg_s": kd, "chosen_by": "fastest 1-deg settle, overshoot < 0.5 deg, 90 deg against the mu 0.09 load, 6 V, 0.05 g cm2"}

    steps = []
    for load in ("mu0.09", "mu0", "rotor_stopped"):
        for s in (90.0, -90.0, 180.0, -180.0):
            for V in INPUTS["supply_V"]:
                for J in INPUTS["gm_rotor_J_gcm2"]:
                    r = steer(s, load, V, J, kp=kp, kd=kd, t_end=3.0, dt=2e-5)
                    steps.append(r)
    res["steps"] = steps

    gov = []
    for R in INPUTS["phase_R_ohm"]:
        for vk, Vb in INPUTS["battery_V"].items():
            for qk, Q in INPUTS["rotor_torque_Nm"].items():
                s = governor_steady(R, Vb, Q)
                gov.append({"R": R, "battery": vk, "Vb": Vb, "power": qk, **s})
    res["governor_steady"] = gov
    gdyn = []
    for R in INPUTS["phase_R_ohm"]:
        for dist in (0.10, -0.10):
            r = governor(R=R, Vb=22.2, Q0=INPUTS["rotor_torque_Nm"]["central"], dist=dist)
            r.pop("_trace")
            gdyn.append(r)
    res["governor_dynamic"] = gdyn

    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float))
    figures(kp, kd)
    return res


def figures(kp, kd):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for load, c in (("mu0.09", "#1f4e79"), ("mu0", "#2e86c1"), ("rotor_stopped", "#999999")):
        for s, ls in ((90.0, "-"), (-90.0, "--")):
            r = steer(s, load, 6.0, 0.05, kp=kp, kd=kd, t_end=1.6, dt=2e-5, record=True)
            t, a, i = r["_trace"]
            lab = f"{load}, {'+' if s > 0 else '-'}90°"
            ax[0].plot(t, a, ls, color=c, lw=1.3, label=lab)
            ax[1].plot(t, i, ls, color=c, lw=0.8, label=lab)
    ax[0].axhline(81, color="k", lw=0.5, ls=":"); ax[0].axhline(-81, color="k", lw=0.5, ls=":")
    ax[0].axvline(1.0, color="r", lw=0.6, ls=":")
    ax[0].set_xlabel("time (s)"); ax[0].set_ylabel("turntable angle (deg)")
    ax[0].set_title("90° steps at 2505 rpm, 6 V (dotted: 90 % and the 1.0 s target)", fontsize=9)
    ax[0].legend(fontsize=7)
    ax[1].set_xlabel("time (s)"); ax[1].set_ylabel("gearmotor current (A)")
    ax[1].axhline(INPUTS["gm_maxeff_A"], color="g", lw=0.6, ls=":")
    ax[1].set_title("gearmotor current (dotted: max-efficiency current 0.40 A)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "steering_steps.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for R, c in zip(INPUTS["phase_R_ohm"], ("#1f4e79", "#2e86c1", "#c0392b")):
        r = governor(R=R, Vb=22.2, Q0=INPUTS["rotor_torque_Nm"]["central"], dist=0.10, record=True)
        tr = np.array(r["_trace"])
        ax[0].plot(tr[:, 0], tr[:, 1], color=c, lw=1.0, label=f"R {R} Ω")
        ax[1].plot(tr[:, 0], tr[:, 2], color=c, lw=1.0, label=f"R {R} Ω")
    for y in (2485, 2505):
        ax[0].axhline(y, color="k", lw=0.5, ls=":")
    ax[0].set_ylim(2470, 2520)
    ax[0].set_xlabel("time (s)"); ax[0].set_ylabel("rotor speed (rpm)")
    ax[0].set_title("governor: +10 % rotor torque at 1.0 s, battery sag from 1.8 s (22.2 V start)", fontsize=9)
    ax[0].legend(fontsize=7)
    ax[1].axhline(0.85, color="k", lw=0.5, ls=":")
    ax[1].set_xlabel("time (s)"); ax[1].set_ylabel("throttle (duty)")
    ax[1].set_title("throttle (dotted: team rule 85 %)", fontsize=9)
    ax[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "governor.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("gearmotor_model_check", "torque_budget", "ripple_turntable_deg", "gains")},
                     indent=1, default=float))
