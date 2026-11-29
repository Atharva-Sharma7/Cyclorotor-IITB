"""Join the per-part files of fluent\\parts\\<TAG> into one force file for post_cyclo.py.

Usage: python merge_parts.py RUN_FOLDER [--before ..\\case\\cyclo_forces_F2.out]
Writes RUN_FOLDER\\cyclo_forces_<TAG>.out. A step that appears twice (a part that was redone) keeps the later value.
Works on a run folder copied back from the second laptop.
"""
import argparse
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--before", help="force file of the run this one continues")
a = ap.parse_args()
d = Path(a.folder).resolve()
files = ([Path(a.before)] if a.before else []) + sorted(d.glob("forces_part*.out"))
assert files, "no force files in %s" % d
head, rows = None, {}
for f in files:
    lines = f.read_text().splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith('("'))
    assert head is None or lines[i] == head, "columns differ in %s" % f
    head = lines[i]
    for l in lines[i + 1:]:
        if l.strip() and not l.startswith("("):
            rows[int(float(l.split()[0]))] = l
steps = sorted(rows)
missing = steps[-1] - steps[0] + 1 - len(steps)
assert missing == 0, "%d time steps are missing" % missing
out = d / ("cyclo_forces_%s.out" % d.name)
out.write_text("\n".join([head] + [rows[s] for s in steps]) + "\n")
print("wrote", out, "steps", steps[0], "to", steps[-1])
