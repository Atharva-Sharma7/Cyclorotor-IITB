import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "figs"))

from kin import V, GEOM, pitch_deg, lom1_point  # noqa: E402


def test_design_pitch_range():
    az = np.radians(np.arange(0, 360, 0.05))
    th = pitch_deg(az, GEOM)
    assert abs(th.max() - 45.70) < 0.02 and abs(th.min() + 27.13) < 0.02


def test_lom1_fixed_rod_monotonic():
    t12 = lom1_point(GEOM.with_(e=0.012), 1880.0)["T"]
    t14 = lom1_point(GEOM.with_(e=0.014), 1880.0)["T"]
    assert t14 > t12 > 0
