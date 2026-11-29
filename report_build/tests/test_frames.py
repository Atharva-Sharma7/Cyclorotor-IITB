import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "figs"))

from frames import to_display  # noqa: E402


def test_rotation_keeps_orientation_and_thrust_up():
    X, Y = to_display(np.array([1.0]), np.array([0.0]))
    assert abs(X[0]) < 1e-12 and abs(Y[0] - 1.0) < 1e-12          # module +x (thrust axis) -> up
    ex = np.array(to_display(np.array([1.0]), np.array([0.0]))).ravel()
    ey = np.array(to_display(np.array([0.0]), np.array([1.0]))).ravel()
    assert abs(np.linalg.det(np.column_stack([ex, ey])) - 1.0) < 1e-12   # proper rotation: clockwise stays clockwise
    fx, fy = to_display(np.array([12.85]), np.array([2.06]))           # CFD mean force at 2284 rpm
    ang = math.degrees(math.atan2(fx[0], fy[0]))                      # angle from +y (display up)
    assert abs(ang) < 10.0
