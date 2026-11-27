"""A05 r16: frame / standoff modes of v21.1 against the mounting actually available (six M3 points), beam model.
The pad-local mode is taken from r08 (shell); this script is for the global, plate and standoff modes."""
import json
import math

import numpy as np

from frame3d import Frame, sandwich, tube

ANG = [math.radians(a) for a in (90, 210, 330)]
ZU, ZL = 282.3, -61.3
EZ = (0, 0, 1)
MU = (0.6 * 20 * 1.55e-9 + 14 * 20 * 52e-12)


def build(top="fixed", bot="fixed", kbolt=None):
    """top / bot: 'fixed' (6 DOF), 'pin' (translations only), 'free'.  kbolt: mount spring (N/mm) at every held point."""
    f = Frame()
    up, lo, col = f.node(0, 0, ZU), f.node(0, 0, ZL), f.node(0, 0, 341.5)
    f.beam(up, col, (1, 0, 0), **tube(17.2, 16.0, 70000.0), n=2)
    f.point(up, 80e-6)
    f.point(up, (0, 0, 216.4e-6))
    f.point(col, 5.1e-6)
    f.point(lo, 41e-6, (0.03, 0.03, 0.02))
    m = f.node(74.5 * math.cos(math.radians(30)), 74.5 * math.sin(math.radians(30)), 334.7)
    f.rigid(m, up)                                         # motor on a rigid pad here (its local modes are in r08)
    f.point(m, 88e-6)
    springs = []
    for a in ANG:
        e = np.array([math.cos(a), math.sin(a), 0])
        t, b = f.node(180 * e[0], 180 * e[1], ZU), f.node(180 * e[0], 180 * e[1], ZL)
        for hub, end, sec, z in ((up, t, sandwich(20, 0.3, 14), ZU), (lo, b, sandwich(20, 0.3, 12), ZL)):
            p = f.node(20.5 * e[0], 20.5 * e[1], z)
            f.rigid(p, hub)
            f.beam(p, end, EZ, **sec, mu=MU, n=6)
        f.beam(b, t, e, **tube(3.0, 2.5, 110000.0), mu=math.pi * (9 - 6.25) * 1.55e-9, n=12)
        s0, s1 = f.node(22.5 * e[0], 22.5 * e[1], 341.5), f.node(176 * e[0], 176 * e[1], 292.6)
        f.rigid(s0, col)
        f.rigid(s1, t)
        f.beam(s0, s1, EZ, **tube(2.25, 1.25, 110000.0), mu=math.pi * (2.25 ** 2 - 1.25 ** 2) * 1.55e-9, n=4)
        for n, kind in ((t, top), (b, bot)):
            if kind == "free":
                continue
            if kbolt:
                g = f.node(*(f.X[n] + np.array([0, 0, 10.0])))
                EI = 1e11 if kind == "fixed" else 1.0
                f.beam(g, n, (1, 0, 0), EA=kbolt * 10.0, EIy=EI, EIz=EI, GAy=kbolt * 10.0, GAz=kbolt * 10.0, GJ=1e9 if kind == "fixed" else 1.0)
                f.clamp(g)
            else:
                f.clamp(n, range(6) if kind == "fixed" else range(3))
    f.build()
    return f.modes(8)[0]


res = {}
for name, kw in (("both plates, all DOF fixed (the project's BC)", {}),
                 ("both plates, M3 bolts as pins", dict(top="pin", bot="pin")),
                 ("both plates fixed, each mount 5 N/um", dict(kbolt=5000.0)),
                 ("both plates fixed, each mount 1 N/um", dict(kbolt=1000.0)),
                 ("upper plate only, fixed", dict(bot="free")),
                 ("lower plate only, fixed", dict(top="free"))):
    f = build(**kw)
    print("%-48s %s" % (name, np.round(f, 1).tolist()))
    res[name] = f.tolist()
open("r16_mounting.json", "w").write(json.dumps(res, indent=1))
