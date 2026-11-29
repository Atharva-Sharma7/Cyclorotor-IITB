"""Compare the motion tables of two dynamicMeshDict files over their common time range.

    python compare_tables.py OLD_dynamicMeshDict NEW_dynamicMeshDict

Every table (rotor rotation, then spin and pitch of blades 1-4) is read in file order. The new table is
linearly interpolated at the old table's times (OpenFOAM interpolates tables linearly too) and the largest
difference in degrees is printed per table. Exit code 1 if any difference exceeds --tol (default 1e-3 deg).
"""
import argparse
import re
import sys

import numpy as np

ROW = re.compile(r"^\s*\(([-+0-9.eE]+)\s+\(0 0 ([-+0-9.eE]+)\)\)\s*$")


def tables(path):
    out, cur = [], None
    for line in open(path, encoding="ascii"):
        m = ROW.match(line)
        if m:
            if cur is None:
                cur = []
            cur.append((float(m.group(1)), float(m.group(2))))
        elif cur is not None:
            out.append(np.array(cur))
            cur = None
    if cur is not None:
        out.append(np.array(cur))
    return out


ap = argparse.ArgumentParser()
ap.add_argument("old")
ap.add_argument("new")
ap.add_argument("--tol", type=float, default=1e-3)
a = ap.parse_args()
told, tnew = tables(a.old), tables(a.new)
names = ["rotor"] + ["blade%d %s" % (j, k) for j in range(1, 5) for k in ("spin", "pitch")]
if len(told) != len(tnew):
    sys.exit("different number of tables: %d vs %d" % (len(told), len(tnew)))
worst = 0.0
for name, o, n in zip(names, told, tnew):
    t_end = min(o[-1, 0], n[-1, 0])
    sel = o[:, 0] <= t_end
    d = np.abs(np.interp(o[sel, 0], n[:, 0], n[:, 1]) - o[sel, 1])
    worst = max(worst, d.max())
    print("%-14s old %6d rows to %.6f s, new %6d rows to %.6f s, max |diff| %.2e deg over %d rows"
          % (name, len(o), o[-1, 0], len(n), n[-1, 0], d.max(), sel.sum()))
print("largest difference %.2e deg (tolerance %.1e)" % (worst, a.tol))
sys.exit(0 if worst <= a.tol else 1)
