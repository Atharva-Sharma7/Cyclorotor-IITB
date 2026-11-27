"""Where is the foam overstress, and is it at an applied load or support? Read-only, streaming."""
import sys, re, math, collections
import numpy as np

inp, dat = sys.argv[1], sys.argv[2]
N, el, es, nset, cl = {}, {}, {}, collections.defaultdict(set), {}
mode = name = None
buf = []
with open(inp) as fh:
    for ln in fh:
        s = ln.strip()
        if not s or s.startswith("**"):
            continue
        if s.startswith("*"):
            u = s.upper()
            mode = None
            if u.startswith("*NODE") and not u.startswith(("*NODE PRINT", "*NODE FILE")):
                mode = "n"
            elif u.startswith("*ELEMENT"):
                mode, name, buf = "e", re.search(r"ELSET=(\w+)", u).group(1), []
            elif u.startswith("*NSET"):
                mode, name = "s", re.search(r"NSET=(\w+)", u).group(1)
            elif u.startswith("*CLOAD"):
                mode = "c"
            continue
        v = [q.strip() for q in s.split(",") if q.strip()]
        if mode == "n":
            N[int(v[0])] = np.array([float(q) for q in v[1:4]])
        elif mode == "e":
            buf += v
            if len(buf) >= 16:
                i = int(buf[0]); el[i] = [int(q) for q in buf[1:16]]; es[i] = name; buf = []
        elif mode == "s":
            nset[name].update(int(q) for q in v)
        elif mode == "c":
            cl.setdefault(int(v[0]), [0.0, 0.0, 0.0])[int(v[1]) - 1] += float(v[2])
A = np.array(list(N.values()))
print("bbox", A.min(0).round(2), A.max(0).round(2))
sp = sorted({n for e, s in es.items() if s == "ESPAR" for n in el[e]})
cx, cy = np.mean([N[n][:2] for n in sp], axis=0)
zlo, zhi = A[:, 2].min(), A[:, 2].max()
mem = collections.defaultdict(set)
for e, ns in el.items():
    for n in ns:
        mem[n].add(es[e])
for k in nset:
    pts = [n for n in nset[k] if n in N]
    print("NSET", k, len(pts), dict(collections.Counter("+".join(sorted(mem[n])) for n in pts)))
print("CLOAD", len(cl), "nodes by part", dict(collections.Counter("+".join(sorted(mem[n])) for n in cl)),
      "z", sorted({round(float(N[n][2]), 1) for n in cl})[:8])
rows, mode, eig = {}, None, False
with open(dat) as fh:
    for ln in fh:
        s = ln.strip()
        if not s:
            continue
        l = s.lower()
        if l.startswith("e i g e n"):
            break
        if l.startswith("stresses"):
            mode = "s"; continue
        if l[0].isalpha():
            mode = None; continue
        if mode != "s":
            continue
        p = s.split()
        if len(p) != 8 or not p[0].isdigit() or es.get(int(p[0])) != "ECORE":
            continue
        x, y, z, xy, xz, yz = map(float, p[2:])
        w = np.linalg.eigvalsh([[x, xy, xz], [xy, y, yz], [xz, yz, z]])
        idx = max(-w[0] / .4, (w[2] - w[0]) / 2 / .4, w[2] / 1.0)
        e = int(p[0])
        rows[e] = max(rows.get(e, 0), float(idx))
def vol(e):
    p = [N[n] for n in el[e][:6]]
    ar = .5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
    return float(ar * np.linalg.norm(np.mean(p[3:6], 0) - np.mean(p[:3], 0)))
core = [e for e, s in es.items() if s == "ECORE"]
V = {e: vol(e) for e in core}; Vt = sum(V.values())
cen = {e: np.mean([N[n] for n in el[e][:6]], 0) for e in core}
over = [e for e in core if rows.get(e, 0) > 1]
print("core elements", len(core), "over limit", len(over), "volume %.4f %% of core" % (100 * sum(V[e] for e in over) / Vt))
loaded = set(cl) | nset.get("NLO", set())
print("over-limit elements touching a loaded / supported node:", sum(1 for e in over if loaded & set(el[e])), "/", len(over))
for e in sorted(core, key=lambda q: -rows.get(q, 0))[:8]:
    p = cen[e]
    print("  el %d index %.2f  z-from-end %.1f mm  r-from-spar-axis %.1f mm" % (e, rows.get(e, 0), min(p[2] - zlo, zhi - p[2]), math.hypot(p[0] - cx, p[1] - cy)))
for d in (2, 5, 10, 20, 50):
    q = [rows.get(e, 0) for e in core if min(cen[e][2] - zlo, zhi - cen[e][2]) > d]
    print("more than %2d mm from either end: max index %.2f -> FOS %.2f" % (d, max(q), 1 / max(q)))
