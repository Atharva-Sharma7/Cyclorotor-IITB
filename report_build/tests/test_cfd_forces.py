import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))

from cfd_forces import per_rev, blade_history, REPO  # noqa: E402

PROD = REPO / "cfd" / "results" / "cyclo2d_og_prod"


def test_per_rev_prod():
    d = per_rev(PROD)
    last2 = d.tail(2)
    # time-weighted per-revolution means; the two-revolution average reproduces post_forces.py
    assert abs(last2["T_N"].mean() - 13.01) < 0.02
    assert abs(last2["P_W"].mean() - 210.0) < 0.2
    assert list(d["rev"])[:3] == [1, 2, 3] and len(d) == 12


def test_blades_sum():
    b = blade_history(PROD)
    period = 60 / 2284
    win = b[b["t"] > b["t"].iloc[-1] - 2 * period]
    dt = win["t"].diff().fillna(0)
    total = sum((win[f"Fx{j}"] * dt).sum() for j in range(1, 5)) / dt.sum()
    # forces_total = blade walls + shaft, so compare with the blade means post_forces.py prints:
    # 3.28 + 3.27 + 3.29 + 3.25 = 13.09 N
    assert abs(total - 13.09) / 13.09 < 0.01
