"""A05 r14: Campbell of the rotor with exact Coriolis, correcting one input at a time, finally with the linkage dynamics.
Run in the background (several minutes)."""
import gc
import json
import math

import numpy as np

import linkage as lk
import linkage_dyn as ld
from a05common import classify, qep
from a05model import replica

FR = json.load(open("r08_plate_shell.json"))
KB = np.eye(2) / 60000.0
CS = np.array(FR["nominal"]["flex_mean"]) + KB
C60 = np.array(FR["E60"]["flex_mean"]) + KB
C80 = np.array(FR["strut_E80"]["flex_mean"]) + KB
RPMS = [1976, 2100, 2191, 2455, 2480, 2505, 2750]

CASES = [
    ("A project inputs, 7.5", "project", dict(k=7500.0, shell=15.11), None),
    ("A project inputs, 15", "project", dict(k=15000.0, shell=15.11), None),
    ("A project inputs, 30", "project", dict(k=30000.0, shell=15.11), None),
    ("B project + O4 pins, 7.5", "project", dict(k=7500.0, shell=15.11, circ=2.0), None),
    ("C CAD masses + geometry, 7.5", "fixed", dict(k=7500.0), None),
    ("C CAD masses + geometry, 15", "fixed", dict(k=15000.0), None),
    ("C CAD masses + geometry, 30", "fixed", dict(k=30000.0), None),
    ("D + frame seat stiffness", "fixed", dict(C_seat=CS), None),
    ("D frame, plate skin E 60", "fixed", dict(C_seat=C60), None),
    ("D frame, strut E 80", "fixed", dict(C_seat=C80), None),
    ("D frame, pinned spar bushings", "fixed", dict(C_seat=CS, pinned=True), None),
    ("D frame, shaft E 90", "fixed", dict(C_seat=CS, E_shaft=90000.0), None),
    ("D frame, shaft E 130", "fixed", dict(C_seat=CS, E_shaft=130000.0), None),
    ("D frame, spar EI x3 (skin)", "fixed", dict(C_seat=CS, E_spar=330000.0), None),
    ("D frame, spider E x0.5", "fixed", dict(C_seat=CS, E_plate=25000.0), None),
    ("E project inputs 7.5 + project LOAD-1 linkage", "project", dict(k=7500.0, shell=15.11), lk.load1()),
    ("E project inputs 15 + project LOAD-1 linkage", "project", dict(k=15000.0, shell=15.11), lk.load1()),
    ("E CAD 7.5 + linkage CAD parts", "fixed", dict(k=7500.0), lk.assemble("uniform")),
    ("E CAD 15 + linkage CAD parts", "fixed", dict(k=15000.0), lk.assemble("uniform")),
    ("E frame + linkage CAD parts", "fixed", dict(C_seat=CS), lk.assemble("uniform")),
    ("E frame + linkage real shell", "fixed", dict(C_seat=CS), lk.assemble("skin_core")),
    ("E frame pinned + linkage CAD parts", "fixed", dict(C_seat=CS, pinned=True), lk.assemble("uniform")),
    ("E frame shaft E 130 + linkage CAD parts", "fixed", dict(C_seat=CS, E_shaft=130000.0), lk.assemble("uniform")),
]


def solve(kind, kw, link, rpm, sign=-1):
    R, M = replica(kind, rpm=rpm, **kw)
    if link is not None and kind == "fixed":
        share = lk.rod_body()[1] / lk.L * 1e-3
        for i, s in enumerate(M.spars):
            assert R.points[4 * i][0] == s[0]
            R.pt_m[4 * i] -= share                      # the rod is now carried by the linkage terms
    om = sign * rpm * 2 * math.pi / 60
    R.static(om * om, cload=False)
    R.tangent()
    R.mass_matrix()
    R.modes(18)
    R.whirl(om)
    md = classify(R, M, R.w2, R.cc, om)
    out = dict(rpm=rpm, modes=md[:12])
    if link is not None:
        Phi, rows = [], []
        for foot, ids, a, pin in M.spars:
            o, ir = R.o2n[foot], R.rig[foot][0]
            u = (R.T[[3 * o, 3 * o + 1, 3 * o + 2]] @ R.Z)
            th = (R.T[[3 * ir, 3 * ir + 1]] @ R.Z)
            dz = M.nodes[pin][2] - M.nodes[foot][2]
            Phi.append(np.array([u[0] + th[1] * dz, u[1] - th[0] * dz]))
            rows.append((np.asarray(u), a))
        ns = 300
        terms, Kw, Fw = ld.rotor_terms(link, [a for *_, a, _ in M.spars], om, 2 * ns)
        mu, Q, t = ld.floquet(R.w2, R.cc, Phi, terms, om, ns)
        hub = sum(u[:2] for u, _ in rows) / 4
        tor = (sum(-math.sin(a) * u[0] + math.cos(a) * u[1] for u, a in rows) / 4)[None, :]
        res = {}
        for nm, probe, w, nw in (("whirl", hub, True, 2), ("torsion", tor, False, 1)):
            f, amp, share = ld.spectrum_mode(mu, Q, om, np.vstack([probe, np.zeros_like(probe)])[:2], w)
            got = []
            for i in np.argsort(-amp):
                if f[i] > 220 or any(abs(f[i] - g[0]) < 0.05 for g in got):
                    continue
                got.append((float(f[i]), float(amp[i]), float(share[i])))
                if len(got) == nw:
                    break
            res[nm] = got
        res["max_growth"] = float(mu.real.max())
        res["Kw"] = Kw.tolist()
        res["Fw"] = Fw.tolist()
        out["linked"] = res
    del R
    gc.collect()
    return out


all_ = {}
for name, kind, kw, link in CASES:
    rows = []
    for rpm in (RPMS if link is None else [1976, 2100, 2455, 2480, 2505, 2750]):
        o = solve(kind, kw, link, rpm)
        md = o["modes"]
        F = next(x["fs"] for x in md if x["n"] == 1)
        B = next(x["fs"] for x in md if x["n"] == -1)
        To = next(x["fs"] for x in md if x["n"] == 0)
        line = "%-46s %4d | F %6.2f B %6.2f torsion %6.2f" % (name, rpm, F, B, To)
        if link is not None:
            L = o["linked"]
            line += " | linked whirl %s torsion %s growth %.3f" % (
                " ".join("%.2f(%.2f)" % (g[0], g[2]) for g in L["whirl"]), " ".join("%.2f" % g[0] for g in L["torsion"]), L["max_growth"])
        print(line, flush=True)
        rows.append(o)
    all_[name] = rows
    open("r14_campbell_corrected.json", "w").write(json.dumps(all_, indent=1, default=float))
