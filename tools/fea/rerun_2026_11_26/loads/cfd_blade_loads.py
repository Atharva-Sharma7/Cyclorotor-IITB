"""Per-blade aerodynamic force and pivot moment from a 2D OpenFOAM case, phase-averaged against blade azimuth.

Reads postProcessing/forces_blade1..4 of a case (case_meta.txt checked by tools/cfd/input_power.Motion), moves each
blade moment from the fixed CofR (initial pivot) to the moving pivot, M_P = M_CofR + (CofR - P(t)) x F(t)
(input_power.py), and fits a band-limited Fourier series in the blade azimuth to the samples of the last
`revs` revolutions of all four blades together, each sample weighted by its own time step (the raw samples
carry a 0.5 deg numerical oscillation; auditor 03 notes section 3).  Values are per 1 mm depth (span = 0.001 m)
at the case rpm; the caller scales by span / depth and (rpm / rpm_case)^2.

Usage: python -P -E -B cfd_blade_loads.py <case_dir> <out.npz> [--revs 2] [--harm 36]
Checks printed: mean force per blade and of the sum (x 250) against post_forces / summary_v18.json, pitching
power from the fit against the sample-wise input_power value, fit residual, blade-to-blade spread.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "tools" / "cfd"))
import input_power as ip  # noqa: E402  (read-only use)

TWO_PI = 2 * math.pi


def design(az, H):
    cols = [np.ones_like(az)]
    for k in range(1, H + 1):
        cols += [np.cos(k * az), np.sin(k * az)]
    return np.stack(cols, axis=1)


def fit(az, y, w, H):
    A = design(az, H)
    sw = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(A * sw[:, None], y * sw, rcond=None)
    return coef


def evaluate(coef, az):
    H = (len(coef) - 1) // 2
    return design(az, H) @ coef


def samples(case, revs, t_end=None):
    meta = ip.read_meta(case)
    mo = ip.Motion(meta)
    per = float(meta["period"])
    out = []
    for j in range(4):
        rows, cofr = ip.read_history(case, f"forces_blade{j + 1}")
        t = np.array([r[0] for r in rows])
        F = np.array([r[1] for r in rows])
        M = np.array([r[2] for r in rows])
        te = t[-1] if t_end is None else t_end
        t0 = te - revs * per
        sel = (t > t0) & (t <= te + 1e-12)
        idx = np.nonzero(sel)[0]
        w = t[idx] - t[idx - 1]
        ang = np.array([mo.spin(x)[0] for x in t[idx]])
        az = (TWO_PI * j / 4 - ang) % TWO_PI
        Px, Py = 0.110 * np.cos(az), 0.110 * np.sin(az)
        Fx, Fy, Mc = F[idx, 0], F[idx, 1], M[idx, 2]
        MP = Mc + (cofr[0] - Px) * Fy - (cofr[1] - Py) * Fx
        rate = np.array([mo.blade(j, a_, mo.omega)[2] for a_ in ang])     # d theta / dt
        out.append(dict(t=t[idx], w=w, az=az, Fx=Fx, Fy=Fy, MP=MP, rate=rate, cofr=cofr))
    return meta, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("case")
    ap.add_argument("out")
    ap.add_argument("--revs", type=float, default=2.0)
    ap.add_argument("--harm", type=int, default=36)
    ap.add_argument("--n", type=int, default=3600)
    a = ap.parse_args()
    case = Path(a.case)
    meta, S = samples(case, a.revs)
    rpm = float(meta["rpm"]); depth = float(meta["span"])
    scale = 0.250 / depth
    az = np.concatenate([s["az"] for s in S]); w = np.concatenate([s["w"] for s in S])
    grid = TWO_PI * np.arange(a.n) / a.n
    res = {}
    rep = dict(case=str(case), rpm=rpm, depth_m=depth, revs=a.revs, harmonics=a.harm,
               samples=int(len(az)), t_window=[float(min(s["t"][0] for s in S)), float(max(s["t"][-1] for s in S))])
    for key in ("Fx", "Fy", "MP"):
        y = np.concatenate([s[key] for s in S])
        c = fit(az, y, w, a.harm)
        res[key] = evaluate(c, grid)
        resid = y - evaluate(c, az)
        rep[f"{key}_rms_resid_over_rms"] = float(np.sqrt(np.average(resid ** 2, weights=w))
                                                 / np.sqrt(np.average(y ** 2, weights=w)))
        # blade-to-blade spread of the per-blade fits
        per = [evaluate(fit(s["az"], s[key], s["w"], a.harm), grid) for s in S]
        rep[f"{key}_blade_spread_max_over_peak"] = float(np.max(np.ptp(np.array(per), axis=0)) / np.max(np.abs(res[key])))
        rep[f"{key}_per_blade_mean_x250"] = [float(np.average(s[key], weights=s["w"]) * scale) for s in S]
    # checks: time-weighted mean of the raw sum (as post_forces) and of the fitted per-blade mean x 4
    rep["thrust_components_x250_from_fit"] = [float(res["Fx"].mean() * 4 * scale), float(res["Fy"].mean() * 4 * scale)]
    rep["thrust_x250_from_fit"] = float(math.hypot(*rep["thrust_components_x250_from_fit"]))
    # pitching power: sample-wise  -sum M_P theta_dot (x 250), against the same from the fitted M_P
    Pp_samples = -sum(np.sum(s["MP"] * s["rate"] * s["w"]) for s in S) / (sum(np.sum(s["w"]) for s in S) / 4) * scale
    rep["pitching_power_W_samples_x250"] = float(Pp_samples)
    sys.path.insert(0, str(HERE))
    import linkage_model as lm
    k = lm.Kinematics(lm.Geometry(e=float(meta.get("ecc_mm", 14.0)), L=float(meta.get("rod_mm", 115.08))), n=a.n)
    rt = k.rates(rpm)
    rep["pitching_power_W_fit_x250"] = float(-4 * np.mean(res["MP"] * rt["theta_dot"]) * scale)
    rep["MP_mean_Nm_per_blade_x250"] = float(res["MP"].mean() * scale)
    rep["MP_peak_abs_Nm_x250"] = float(np.abs(res["MP"]).max() * scale)
    rep["F_peak_N_x250"] = float(np.hypot(res["Fx"], res["Fy"]).max() * scale)
    np.savez(a.out, az=grid, Fx=res["Fx"], Fy=res["Fy"], MP=res["MP"], rpm=rpm, depth=depth,
             ecc_mm=float(meta.get("ecc_mm", 14.0)), rod_mm=float(meta.get("rod_mm", 115.08)),
             report=json.dumps(rep))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
