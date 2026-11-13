"""Parse CalculiX .dat output (line-by-line header tracking).
Returns per-set nodal displacements, max von Mises per element set, eigenfrequencies.
NOTE: CalculiX reaction forces on (expanded) BEAM nodes are not reliable - verified
on a single-spar test (total RF ~0 for a 100 N load) - so RF is not used for beams.
Usage: python tools/fea/parse_dat.py <job.dat> [<job.inp>]
"""
import math
import re
import sys
from pathlib import Path

NUM = r"[-+]?\d*\.?\d+(?:[EeDd][-+]?\d+)?"


def element_sets(inp):
    e2set, cur = {}, None
    for line in Path(inp).read_text().splitlines():
        if line.startswith("*ELEMENT"):
            m = re.search(r"ELSET=(\w+)", line, re.I)
            cur = m.group(1) if m else None
        elif line.startswith("*"):
            cur = None
        elif cur and line.strip():
            e2set[int(line.split(",")[0])] = cur
    return e2set


def parse(dat, inp=None):
    e2set = element_sets(inp) if inp else {}
    out = {"disp": {}, "smax": {}, "freq": []}
    mode, cur, in_eig = None, None, False
    # CalculiX carries *NODE/EL PRINT requests into later steps, so eigenmode shapes are
    # printed under the same headers: static results are taken only before eigen output.
    for line in Path(dat).read_text(errors="replace").splitlines():
        s = line.strip()
        if not s:
            continue
        low = s.lower()
        if low.startswith("e i g e n"):
            in_eig = True
        if in_eig and low.startswith(("displacements", "stresses")):
            mode = None
            continue
        if low.startswith("displacements"):
            mode, cur = "disp", re.search(r"set (\w+)", s).group(1)
            out["disp"].setdefault(cur, [])
            continue
        if low.startswith("stresses"):
            mode = "stress"
            continue
        if low.startswith(("forces", "total force", "step", "e i g e n", "p a r t", "mode no")):
            mode = "eig" if low.startswith(("e i g e n", "mode no")) else None
            continue
        p = s.split()
        if mode == "disp" and len(p) == 4 and p[0].isdigit():
            out["disp"][cur].append((int(p[0]), *map(float, p[1:])))
        elif mode == "stress" and len(p) == 8 and p[0].isdigit():
            e = int(p[0])
            sx, sy, sz, txy, txz, tyz = map(float, p[2:])
            vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2)
                           + 3 * (txy ** 2 + txz ** 2 + tyz ** 2))
            k = e2set.get(e, "?")
            if vm > out["smax"].get(k, (0, 0))[0]:
                out["smax"][k] = (vm, e)
        elif mode == "eig" and len(p) == 5 and p[0].isdigit():
            out["freq"].append(float(p[3]))
    return out


if __name__ == "__main__":
    r = parse(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    for s, v in r["disp"].items():
        if not v:
            continue
        lat = [math.hypot(a, b) for _, a, b, c in v]
        mags = [math.sqrt(a * a + b * b + c * c) for _, a, b, c in v]
        print(f"U {s:10s} max|U| {max(mags):.3f} mm  max lateral {max(lat):.3f} mm")
    for s, (vm, e) in sorted(r["smax"].items()):
        print(f"S {s:10s} max von Mises {vm:8.2f} MPa (elem {e})")
    if r["freq"]:
        print("freq Hz:", ", ".join(f"{f:.1f}" for f in r["freq"]))
