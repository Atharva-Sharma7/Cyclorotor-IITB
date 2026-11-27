"""Display frame for the report pictures: the module thrust axis (+x) points up.

Module frame (CAD, CFD, vectoring.py): x-y rotor plane, azimuth CCW from +x, rotor turns clockwise.
Display frame: (X, Y) = (-y, x), a +90 deg rotation (det +1), so clockwise rotation stays clockwise."""
from __future__ import annotations

import numpy as np


def to_display(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    return -y, x
