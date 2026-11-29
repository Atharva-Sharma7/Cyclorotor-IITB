"""Re-extract the foam-core stresses of the archived blade run with a correct element-set parser.

Streams blade.inp / blade.dat (19 MB), keeps only maxima.  Read-only.
Usage: python -I core_stress_check.py <blade.inp> <blade.dat>
"""
import sys, math, re
import numpy as np

NNODE = {"C3D8": 8, "C3D8I": 8, "C3D8R": 8, "C3D20": 20, "C3D20R": 20, "C3D15": 15, "C3D6": 6, "C3D10": 10, "C3D4": 4,
         "B32R": 3, "B32": 3, "S8R": 8, "S6": 6}
inp, dat = sys.argv[1], sys.argv[2]
e2s, naive = {}, {}
et = es = None
buf = []
with open(inp) as fh:
    for ln in fh:
        s = ln.strip()
        if s.startswith("*"):
            et = es = None
            if s.upper().startswith("*ELEMENT"):
                mt = re.search(r"TYPE=([\w]+)", s, re.I)
                ms = re.search(r"ELSET=(\w+)", s, re.I)
                et = mt.group(1).upper() if mt else None
                es = ms.group(1) if ms else None
                buf = []
            continue
        if es and s:
            vals = [v for v in s.replace(" ", "").split(",") if v]
            naive[int(vals[0])] = es
            buf += vals
            if len(buf) >= 1 + NNODE.get(et, 10 ** 6):
                e2s[int(buf[0])] = es
                buf = []

best, tnaive = {}, {}
mode, eig, step = None, False, 0
with open(dat) as fh:
    for ln in fh:
        s = ln.strip()
        if not s:
            continue
        low = s.lower()
        if low.startswith("e i g e n"):
            eig = True
        if low.startswith("stresses"):
            mode = None if eig else "s"
            continue
        if low[0].isalpha():
            mode = None
            continue
        if mode != "s":
            continue
        p = s.split()
        if len(p) != 8 or not p[0].isdigit():
            continue
        e = int(p[0])
        sx, sy, sz, txy, txz, tyz = map(float, p[2:])
        vm = math.sqrt(0.5 * ((sx - sy) ** 2 + (sy - sz) ** 2 + (sz - sx) ** 2) + 3 * (txy * txy + txz * txz + tyz * tyz))
        k = e2s.get(e, "?")
        kn = naive.get(e, "?")
        tnaive[kn] = max(tnaive.get(kn, 0.0), vm)
        b = best.setdefault(k, dict(vm=0.0, tmax=0.0, s3=0.0, elem=None, n=0))
        b["n"] += 1
        if vm > b["vm"]:
            b["vm"], b["elem"] = vm, e
        if vm > 0.2:
            w = np.linalg.eigvalsh([[sx, txy, txz], [txy, sy, tyz], [txz, tyz, sz]])
            b["tmax"] = max(b["tmax"], float(w[2] - w[0]) / 2)
            b["s3"] = min(b["s3"], float(w[0]))
print("elements mapped correctly:", len(e2s), "| ids labelled by the project's line-based parser:", len(naive))
print("ids whose set differs under the project's parser:", sum(1 for e, s in e2s.items() if naive.get(e) != s))
print("project-parser maxima (vM):", {k: round(v, 3) for k, v in tnaive.items()})
for k, b in best.items():
    extra = ""
    if k.upper().endswith("CORE"):
        extra = "  -> FOS compression %.2f, shear %.2f on 0.4 MPa (ROHACELL 31 strengths)" % (
            0.4 / abs(b["s3"]) if b["s3"] else float("inf"), 0.4 / b["tmax"] if b["tmax"] else float("inf"))
    print("%-8s vM max %9.3f (el %s) tau_max %.3f sigma3 %.3f%s" % (k, b["vm"], b["elem"], b["tmax"], b["s3"], extra))
