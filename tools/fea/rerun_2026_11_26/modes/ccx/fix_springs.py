"""Make the prepared CalculiX cross-check decks runnable (27 Nov 2026).

Two defects found on the first CalculiX run of xcheck_K7.5_f0.inp / xcheck_K7.5_ps2505.inp (CalculiX 2.21):

1. Every *RIGID BODY lists its own REF NODE inside its NSET. CalculiX then makes the reference node a dependent
   node of its own rigid body. The bearing springs sit on two such reference nodes (59 and 74), so their
   stiffness lands on constrained degrees of freedom:
     - f0: the job "finished" with 12 modes at 0.01 Hz (a free rigid body, no bearings);
     - ps2505: the static prestress step stops with "*ERROR in add_sm_st: coefficient should be 0".
   Fix: remove each reference node from its rigid-body NSET (the reference node is the master; the other
   nodes follow it).
2. (kept as written) the grounded SPRINGA bearing springs act along the line to a ground node offset in x or y;
   they are left as they are.

Usage:  python fix_springs.py IN.inp OUT.inp
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
nsets = {}
for m in re.finditer(r"^\*NSET,NSET=(\S+)\n(.*?)(?=^\*)", s, re.M | re.S):
    nsets[m.group(1)] = (m.start(), m.end(), [int(v) for v in re.findall(r"\d+", m.group(2))])
fixed = 0
for m in re.finditer(r"^\*RIGID BODY,NSET=(\S+),REF NODE=(\d+)", s, re.M):
    ns, ref = m.group(1), int(m.group(2))
    if ns in nsets and ref in nsets[ns][2]:
        a, b, ids = nsets[ns]
        nsets[ns] = (a, b, [i for i in ids if i != ref])
        fixed += 1
# rewrite the NSET blocks (from the end, so positions stay valid)
for ns, (a, b, ids) in sorted(nsets.items(), key=lambda kv: -kv[1][0]):
    if not ids:
        sys.exit("rigid-body set %s would be empty" % ns)
    body = "\n".join(",".join(str(i) for i in ids[k:k + 10]) for k in range(0, len(ids), 10))
    s = s[:a] + "*NSET,NSET=%s\n%s\n" % (ns, body) + s[b:]
open(dst, "w").write(s)
print("%s: reference node removed from %d rigid-body sets -> %s" % (src, fixed, dst))
