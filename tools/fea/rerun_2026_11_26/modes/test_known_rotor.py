"""Check K1: the rotating-frame solver of rotor_fe.py against the classical stationary-frame solution of a rigid disc
on a massless cantilever shaft (Jeffcott / overhung-disc rotor), at several speeds and for both spin senses.

Analytic (stationary frame, axisymmetric rotor, tip deflection W and slope Psi in complex form):
    ( K_tip - w^2 [[m, m h], [m h, J_d + m h^2]] +/- w Om [[0, 0], [0, J_p]] ) [W, Psi] = 0
  + : forward whirl, - : backward whirl; K_tip = inverse of the cantilever tip flexibility; h = offset of the disc
  centre from the shaft tip along the axis (the disc hangs below the tip).
FE: the same shaft as 8 massless Euler-Bernoulli beam elements, the disc as a ring of 12 point masses on a rigid link,
solved in the rotating frame (rotor_fe.Model), stationary frequency from the whirl sense of the tip motion.
Pass: every analytic root matched to 1e-6 relative.
Usage: python test_known_rotor.py   -> prints and writes test_known_rotor.json
"""
import json
import math
from pathlib import Path

import numpy as np

import rotor_fe as fe

HERE = Path(__file__).resolve().parent
E, D, Lb = 210000.0, 10.0, 150.0                 # steel shaft, dia 10 mm, 150 mm long (test values, not the rotor)
I = math.pi * D ** 4 / 64
mdisc, rdisc, h = 0.5e-3, 60.0, 20.0             # 0.5 kg disc ring, radius 60 mm, centre 20 mm beyond the tip


def analytic(Om):
    C = np.array([[Lb ** 3 / (3 * E * I), Lb ** 2 / (2 * E * I)], [Lb ** 2 / (2 * E * I), Lb / (E * I)]])
    K = np.linalg.inv(C)
    Jp, Jd = mdisc * rdisc ** 2, mdisc * rdisc ** 2 / 2
    # tip slope positive for positive tip deflection; disc centre beyond the tip: u_c = W + h Psi
    Mm = np.array([[mdisc, mdisc * h], [mdisc * h, Jd + mdisc * h * h]])
    out = {}
    for name, s in (("F", 1.0), ("B", -1.0)):
        # det(K - w^2 Mm + s w Om Gp) as a polynomial in w
        Gp = np.array([[0, 0], [0, Jp]])
        # entries: a(w) = K - w^2 Mm + s w Om Gp; determinant is quartic
        c = np.zeros(5)
        A0, A1, A2 = K, s * Om * Gp, -Mm
        # det(A0 + w A1 + w^2 A2) for 2x2
        def dd(X, Y):
            return X[0, 0] * Y[1, 1] + Y[0, 0] * X[1, 1] - X[0, 1] * Y[1, 0] - Y[0, 1] * X[1, 0]
        c[4] = np.linalg.det(A0)
        c[3] = dd(A0, A1)
        c[2] = dd(A0, A2) + np.linalg.det(A1)
        c[1] = dd(A1, A2)
        c[0] = np.linalg.det(A2)
        r = np.roots(c)
        r = np.sort(r[(abs(r.imag) < 1e-6 * abs(r).max()) & (r.real > 0)].real)
        out[name] = r
    return out


def fe_model():
    m = fe.Model("known rotor")
    n0 = m.node([0, 0, 0])
    tip = m.node([0, 0, -Lb])
    sec = dict(EA=E * math.pi * D * D / 4, EIy=E * I, EIz=E * I, GJ=E / 2.6 * 2 * I, GAy=0.0, GAz=0.0, mpl=0.0)
    m.line(n0, tip, 8, sec, [1, 0, 0], "shaft")
    a = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    pts = np.c_[rdisc * np.cos(a), rdisc * np.sin(a), np.full(12, -Lb - h)]
    m.cloud(tip, pts, np.full(12, mdisc / 12), "disc")
    for k in range(6):
        m.fix(n0, k)
    m.assemble()
    m.prestress()
    return m, tip


def stationary(m, tip, om, w, Y):
    """Whirl modes only (tip lateral translation + tilt carry most of the tip motion); stationary frequency and sense."""
    q = m.full_shapes(Y)
    px, py = q[6 * tip], q[6 * tip + 1]
    tx, ty = q[6 * tip + 3], q[6 * tip + 4]
    out = []
    for k in range(len(w)):
        lat = abs(px[k]) ** 2 + abs(py[k]) ** 2 + (Lb * abs(tx[k])) ** 2 + (Lb * abs(ty[k])) ** 2
        tot = lat + abs(q[6 * tip + 2, k]) ** 2 + (Lb * abs(q[6 * tip + 5, k])) ** 2
        if lat < 0.5 * tot:
            continue
        cp = abs(px[k] + 1j * py[k]) + Lb * abs(tx[k] + 1j * ty[k])
        cm = abs(px[k] - 1j * py[k]) + Lb * abs(tx[k] - 1j * ty[k])
        rate = w[k] + om if cp >= cm else om - w[k]         # stationary rotation rate, +z sense
        out.append((abs(rate), "F" if rate * om > 0 else "B", w[k]))
    return out


if __name__ == "__main__":
    m, tip = fe_model()
    m.basis([0.0], 6)
    res = []
    worst = 0.0
    for rpm in (0.0, 3000.0, 9000.0, 20000.0):
        for sense in (1.0, -1.0):
            om = sense * rpm * fe.TAU / 60
            w, Y = m.solve_reduced(om)
            st = stationary(m, tip, om, w, Y)
            an = analytic(abs(om))
            got = {"F": sorted(x[0] for x in st if x[1] == "F"), "B": sorted(x[0] for x in st if x[1] == "B")}
            if rpm == 0:
                allf = np.array(sorted(x[0] for x in st))
                ref = sorted(list(an["F"]) + list(an["B"]))
                err = max(abs(allf - b).min() / b for b in ref)
            else:
                err = max(max(abs(np.array(got[k]) - b).min() / b for b in an[k]) for k in ("F", "B"))
            worst = max(worst, err)
            res.append(dict(rpm=rpm, sense=sense, fe_F_hz=[x / fe.TAU for x in got["F"][:2]],
                            fe_B_hz=[x / fe.TAU for x in got["B"][:2]],
                            an_F_hz=[x / fe.TAU for x in an["F"][:2]], an_B_hz=[x / fe.TAU for x in an["B"][:2]],
                            rel_err=err))
            print("%6.0f rpm sense %+d  FE F %s B %s | analytic F %s B %s | rel err %.1e" % (
                rpm, sense, np.round(np.array(got["F"][:2]) / fe.TAU, 4), np.round(np.array(got["B"][:2]) / fe.TAU, 4),
                np.round(an["F"][:2] / fe.TAU, 4), np.round(an["B"][:2] / fe.TAU, 4), err))
    print("K1 known-rotor check:", "PASS" if worst < 1e-6 else "FAIL", "max rel err %.2e" % worst)
    (HERE / "test_known_rotor.json").write_text(json.dumps(dict(cases=res, max_rel_err=worst,
                                                                pass_=bool(worst < 1e-6)), indent=1))
