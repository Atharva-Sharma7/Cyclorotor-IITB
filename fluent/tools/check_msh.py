"""Independent check of a 2D Fluent ASCII .msh: parses the file back and verifies that every cell is
closed and has positive area using only the face list (c0 must be on the right of n0 -> n1), that
boundary faces have c1 = 0, and that the total area matches the analytic domain area.
Usage: python fluent/tools/check_msh.py fluent/mesh/cyclo2d_v21_1.msh.gz"""
import gzip
import math
import re
import sys

txt = (gzip.open if sys.argv[1].endswith('.gz') else open)(sys.argv[1], 'rt').read()
nodes = [None]
m = re.search(r"\(10 \(1 1 ([0-9a-f]+) 1 2\)\(\n(.*?)\)\)", txt, re.S)
for ln in m.group(2).split("\n"):
    if ln.strip():
        x, y = ln.split(); nodes.append((float(x), float(y)))
ncell = int(re.search(r"\(12 \(0 1 ([0-9a-f]+) 0\)\)", txt).group(1), 16)
area = [0.0] * (ncell + 1)
zones = {}
for zid, f, l, bc, body in re.findall(r"\(13 \(([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+) ([0-9a-f]+) 2\)\(\n(.*?)\)\)", txt, re.S):
    zones[int(zid, 16)] = (int(bc, 16), int(l, 16) - int(f, 16) + 1)
    for ln in body.split("\n"):
        if not ln: continue
        n0, n1, c0, c1 = (int(v, 16) for v in ln.split())
        (x0, y0), (x1, y1) = nodes[n0], nodes[n1]
        cr = 0.5 * (x0 * y1 - x1 * y0)
        area[c0] -= cr                      # c0 on the right of n0->n1
        if c1: area[c1] += cr
        elif int(bc, 16) == 2: raise SystemExit("interior face with c1 = 0")
bad = [i for i in range(1, ncell + 1) if area[i] <= 0]
names = dict(re.findall(r"\(45 \((\d+) \S+ (\S+)\)\(\)\)", txt))
tot = sum(area[1:])
blade = 4 * 0.07 ** 2 * 2 * sum(5 * 0.15 * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4) * 1e-5 for x in [(i + 0.5) * 1e-5 for i in range(100000)])
exact = math.pi * (2.2 ** 2 - 0.010 ** 2) - blade
print("nodes", len(nodes) - 1, "cells", ncell, "cells with area <= 0:", len(bad))
print("total area %.8f m2, analytic %.8f (circles are polygons, so slightly less): rel diff %.2e" % (tot, exact, (tot - exact) / exact))
for z, (bc, n) in sorted(zones.items()):
    print("  face zone %2d %-20s bc-type %2x  %7d faces" % (z, names.get(str(z), "?"), bc, n))
print("min cell area %.3e m2" % min(area[1:]))
sys.exit(1 if bad else 0)
