"""A05 r18: separations over 2455-2505 rpm from r14 (post-processing of stored results only, no solve)."""
import json

import numpy as np

D = json.load(open("r14_campbell_corrected.json"))
BAND = (2455, 2480, 2505)


def sep(pts, h):
    """worst |f - hP| / hP over the band, piecewise linear in rpm (0 at a crossing)"""
    d = np.array([f - h * n / 60.0 for n, f in pts])
    if d.min() < 0 < d.max():
        return 0.0
    return float(min(abs(x) / (h * n / 60.0) for x, (n, _) in zip(d, pts))) * 100


out = {}
print("case                                            lower whirl  upper whirl  torsion | 1P    2P    3P    4P   (% over band)")
for name, rows in D.items():
    r = {o["rpm"]: o for o in rows}
    s = []
    for n in BAND:
        o = r[n]
        if "linked" in o:
            w = sorted(x[0] for x in o["linked"]["whirl"])
            t = o["linked"]["torsion"][0][0]
        else:
            md = o["modes"]
            w = sorted([next(x["fs"] for x in md if x["n"] == 1), next(x["fs"] for x in md if x["n"] == -1)])
            t = next(x["fs"] for x in md if x["n"] == 0)
        s.append((n, w[0], w[1], t))
    m = {}
    for h in (1, 2, 3, 4):
        m[h] = min(sep([(q[0], q[i]) for q in s], h) for i in (1, 2, 3))
    out[name] = dict(band=s, sep={str(k): v for k, v in m.items()})
    print("%-48s %6.2f %12.2f %9.2f | %5.1f %5.1f %5.1f %5.1f" % (name, s[1][1], s[1][2], s[1][3], m[1], m[2], m[3], m[4]))
open("r18_margins.json", "w").write(json.dumps(out, indent=1))
