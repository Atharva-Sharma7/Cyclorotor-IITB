"""CFD force histories for the report figures, using the repository's corrected power routine (read-only).

per_rev(case)        -> DataFrame[rev, T_N, P_W]: time-weighted per-revolution means, 2D-equivalent at the
                        250 mm span; P includes the blade-pitching work (input_power.power_history).
total_history(case)  -> DataFrame[t, psi_deg, Fx, Fy, P_W]
blade_history(case)  -> DataFrame[t, psi_deg, Fx1..Fx4, Fy1..Fy4]
cache_all()          -> writes data/forces/<name>_{per_rev,total,blades}.csv for every case used.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "forces"
sys.path.insert(0, str(REPO / "tools" / "cfd"))
from input_power import power_history, read_meta  # noqa: E402

WSL_RUN = Path(r"\\wsl.localhost\Ubuntu\home\atharv_kshatriya\OpenFOAM\atharv_kshatriya-14\run")
CASES = {
    "og_prod": REPO / "cfd/results/cyclo2d_og_prod",
    "og_prod_rerun": WSL_RUN / "cyclo2d_prod",
    "og_1880": REPO / "cfd/results/cyclo2d_og_1880",
    "og_medium": REPO / "cfd/results/cyclo2d_og_medium",
    "og_dtcheck": REPO / "cfd/results/cyclo2d_og_dtcheck",
    "og_outer6": REPO / "cfd/results/cyclo2d_og_outer6",
    "B0": REPO / "cfd/results/cyclo2d_nobl",
    "E15": REPO / "cfd/results/cyclo2d_e15",
    "E16": REPO / "cfd/results/cyclo2d_e16",
}

_cache: dict = {}


def _load(case):
    case = Path(case)
    if case not in _cache:
        meta = read_meta(case)
        tot, blades, orbital, pitching = power_history(case, meta)
        scale = 0.250 / float(meta["span"])
        _cache[case] = (meta, tot, blades, np.asarray(orbital), np.asarray(pitching), scale)
    return _cache[case]


def _weights(t: np.ndarray) -> np.ndarray:
    """post_forces.py rule: each sample weighted by its own step t_i - t_(i-1); the first sample gets 0."""
    return np.diff(t, prepend=t[0])


def total_history(case) -> pd.DataFrame:
    meta, tot, _, orb, pit, s = _load(case)
    t = np.array([r[0] for r in tot])
    return pd.DataFrame({"t": t, "psi_deg": np.degrees(float(meta["omega"]) * t),
                         "Fx": np.array([r[1][0] for r in tot]) * s, "Fy": np.array([r[1][1] for r in tot]) * s,
                         "P_W": (orb + pit) * s})


def per_rev(case) -> pd.DataFrame:
    meta = _load(case)[0]
    h = total_history(case)
    period = float(meta["period"])
    t = h["t"].to_numpy()
    w = _weights(t)
    tol = 1e-6 * period
    rows = []
    for k in range(int(t[-1] / period + 1e-6)):
        m = (t > k * period) & (t <= (k + 1) * period + tol)
        if not m.any() or w[m].sum() < 0.9 * period:
            continue
        ww = w[m] / w[m].sum()
        fx, fy, p = (h.loc[m, "Fx"] * ww).sum(), (h.loc[m, "Fy"] * ww).sum(), (h.loc[m, "P_W"] * ww).sum()
        rows.append((k + 1, math.hypot(fx, fy), p, fx, fy))
    return pd.DataFrame(rows, columns=["rev", "T_N", "P_W", "Fx", "Fy"])


def blade_history(case) -> pd.DataFrame:
    meta, _, blades, _, _, s = _load(case)
    out = None
    for j, (rows, _) in enumerate(blades, 1):
        d = pd.DataFrame({"t": [r[0] for r in rows], f"Fx{j}": [r[1][0] * s for r in rows],
                          f"Fy{j}": [r[1][1] * s for r in rows]})
        out = d if out is None else out.merge(d, on="t", how="inner")
    out.insert(1, "psi_deg", np.degrees(float(meta["omega"]) * out["t"]))
    return out


def cache_all(names=None) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    for name in names or CASES:
        case = CASES[name]
        per_rev(case).to_csv(DATA / f"{name}_per_rev.csv", index=False)
        if name in ("og_prod", "og_1880"):
            total_history(case).to_csv(DATA / f"{name}_total.csv", index=False)
            blade_history(case).to_csv(DATA / f"{name}_blades.csv", index=False)
        print("cached", name)


if __name__ == "__main__":
    cache_all(sys.argv[1:] or None)
