"""A05 r08: upper side plate + motor pad of CAD v21.1 as a 2D sandwich shell FE (membrane + bending + core shear),
coupled to a rigid cartridge on three struts, the motor on its four-post riser.  It replaces the beam idealisation of
the plate and pad (which cannot represent membrane stiffness and restrained-warping torsion at the same time).

Element: 4-node, 5 DOF (u, v, w, a, b), u(z) = u + z a, v(z) = v + z b; MITC4 transverse shear (square cells).
Calibrated on the project's layered-solid runs (plates.json K = 674 N m/rad; pad_v20 tilt 0.28 deg at 130 N).
"""
import json
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

ANG = [math.radians(a) for a in (90, 210, 330)]
G2 = 1 / math.sqrt(3)


def skew(d):
    return np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]], float)


def elem(h_, E, nu, tf, tc, Gc, Ec, rhoA):
    Q = E / (1 - nu * nu) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    Qc = Ec / (1 - 0.35 ** 2) * np.array([[1, .35, 0], [.35, 1, 0], [0, 0, .325]])
    h = tf + tc
    A = 2 * tf * Q + tc * Qc
    D = (tf * h * h / 2 + tf ** 3 / 6) * Q + tc ** 3 / 12 * Qc
    S = Gc * h * h / tc
    Ka, Kb, Ks, M = np.zeros((20, 20)), np.zeros((20, 20)), np.zeros((20, 20)), np.zeros((20, 20))
    xn = np.array([-1, 1, 1, -1.])
    yn = np.array([-1, -1, 1, 1.])
    dA = h_ * h_ / 4
    for x in (-G2, G2):
        for y in (-G2, G2):
            dx = xn * (1 + yn * y) / (2 * h_)
            dy = yn * (1 + xn * x) / (2 * h_)
            for o, K_, D_ in ((0, Ka, A), (3, Kb, D)):
                B = np.zeros((3, 20))
                B[0, o::5] = dx
                B[1, o + 1::5] = dy
                B[2, o::5] = dy
                B[2, o + 1::5] = dx
                K_ += B.T @ D_ @ B * dA
            B = np.zeros((2, 20))
            for (i, j), w in (((0, 1), (1 - y) / 2), ((3, 2), (1 + y) / 2)):
                B[0, 5 * i + 2] -= w / h_
                B[0, 5 * j + 2] += w / h_
                B[0, 5 * i + 3] += w / 2
                B[0, 5 * j + 3] += w / 2
            for (i, j), w in (((0, 3), (1 - x) / 2), ((1, 2), (1 + x) / 2)):
                B[1, 5 * i + 2] -= w / h_
                B[1, 5 * j + 2] += w / h_
                B[1, 5 * i + 4] += w / 2
                B[1, 5 * j + 4] += w / 2
            Ks += S * B.T @ B * dA
            N = (1 + xn * x) * (1 + yn * y) / 4
            for d, r in ((0, rhoA), (1, rhoA), (2, rhoA), (3, rhoA * h * h / 6), (4, rhoA * h * h / 6)):
                M[np.ix_(range(d, 20, 5), range(d, 20, 5))] += r * np.outer(N, N) * dA
    return Ka + Kb + Ks, M


def beam6(d, EA, EI, GA, GJ):
    """12 x 12 of a z-aligned symmetric beam of length d."""
    k = np.zeros((12, 12))
    for i, v in ((2, EA / d), (5, GJ / d)):
        k[i, i] = k[i + 6, i + 6] = v
        k[i, i + 6] = k[i + 6, i] = -v
    P = 12 * EI / (GA * d * d)
    c = EI / ((1 + P) * d ** 3)
    for t, r, s in ((0, 4, 1.0), (1, 3, -1.0)):
        A = c * np.array([[12, 6 * d * s, -12, 6 * d * s], [6 * d * s, (4 + P) * d * d, -6 * d * s, (2 - P) * d * d],
                          [-12, -6 * d * s, 12, -6 * d * s], [6 * d * s, (2 - P) * d * d, -6 * d * s, (4 + P) * d * d]])
        ix = [t, r, t + 6, r + 6]
        k[np.ix_(ix, ix)] += A
    return k


class Plate:
    def __init__(self, p):
        self.p = p
        h = p["h"]
        xs = np.arange(-168, 168 + h / 2, h)
        ys = np.arange(-102, 192 + h / 2, h)
        x, y = np.meshgrid(0.5 * (xs[:-1] + xs[1:]), 0.5 * (ys[:-1] + ys[1:]), indexing="ij")
        ins = np.hypot(x, y) <= 24.0
        for a in ANG:
            s, n = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
            ins |= ((s >= 0) & (s <= 180) & (abs(n) <= 10)) | (np.hypot(s - 180, n) <= p["boss"])
        ma = math.radians(30)
        s, n = x * math.cos(ma) + y * math.sin(ma), -x * math.sin(ma) + y * math.cos(ma)
        w2 = p["pad_w"] / 2
        ins |= ((s >= 0) & (s <= p["Rm"]) & (abs(n) <= w2)) | (np.hypot(s - p["Rm"], n) <= p["pad_disc"])
        inpad = (((s >= p.get("pad_r0", 0)) & (s <= p["Rm"]) & (abs(n) <= w2)) | (np.hypot(s - p["Rm"], n) <= p["pad_disc"]))
        root = inpad & (s <= p["root"])
        ny = len(ys)
        i, j = np.nonzero(ins)
        en = np.c_[i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1]
        used, inv = np.unique(en, return_inverse=True)
        inv = inv.reshape(en.shape)
        X, Y = xs[used // ny], ys[used % ny]
        kinds = {False: elem(h, p["E"], 0.3, p["tf"], p["tc"], p["Gc"], 52.0, 2 * p["tf"] * 1.55e-9 + p["tc"] * 52e-12),
                 True: elem(h, p["E"], 0.3, p["tf"], p["tc"], 150.0, 350.0, 2 * p["tf"] * 1.55e-9 + p["tc"] * 205e-12)}
        r = root[i, j] if p["root"] > 0 else np.zeros(len(i), bool)
        dd = (5 * inv[:, :, None] + np.arange(5)).reshape(len(en), 20)
        Kd = np.where(r[:, None], kinds[True][0].ravel(), kinds[False][0].ravel())
        Md = np.where(r[:, None], kinds[True][1].ravel(), kinds[False][1].ravel())
        I, J = np.repeat(dd, 20, 1).ravel(), np.tile(dd, (1, 20)).ravel()
        nd = 5 * len(used) + 18                    # + cartridge master, motor seat master, motor node
        self.c, self.s, self.m = 5 * len(used), 5 * len(used) + 6, 5 * len(used) + 12
        K = sp.csr_matrix((Kd.ravel(), (I, J)), shape=(nd, nd))
        M = sp.csr_matrix((Md.ravel(), (I, J)), shape=(nd, nd))
        em = np.array([math.cos(ma), math.sin(ma)])
        self.Xm = p["Rm"] * em
        self.em = em
        R2 = np.hypot(X, Y)
        sc, nc = X * em[0] + Y * em[1], -X * em[1] + Y * em[0]
        mast_c = R2 <= p["bore"]
        if p["lug"]:
            mast_c |= (sc >= 0) & (sc <= p["lug"]) & (abs(nc) <= 5.0)
        mast_s = np.hypot(X - self.Xm[0], Y - self.Xm[1]) <= p["base"]
        held = np.zeros(len(used), bool)
        for a in ANG:
            held |= np.hypot(X - 180 * math.cos(a), Y - 180 * math.sin(a)) <= 4.0
        rows, cols, val = [], [], []
        q = 0
        self.idx = np.full(nd, -1)
        for k in range(len(used)):
            if mast_c[k] or mast_s[k] or held[k]:
                continue
            for d in range(5):
                rows.append(5 * k + d)
                cols.append(q)
                val.append(1.0)
                self.idx[5 * k + d] = q
                q += 1
        ms = []
        if not p.get("clamp_bore"):
            ms.append(self.c)
        ms += [self.s] + ([self.m] if p.get("riser") else [])
        for m in ms:
            for d in range(6):
                rows.append(m + d)
                cols.append(q)
                val.append(1.0)
                self.idx[m + d] = q
                q += 1
        zs = p["seat_z"]
        for k in np.nonzero(mast_c | mast_s)[0]:
            if mast_c[k]:
                if p.get("clamp_bore"):
                    continue
                o, m = np.array([0, 0, 0.0]), self.c
            else:
                o, m = np.array([self.Xm[0], self.Xm[1], zs]), self.s
            L = np.zeros((5, 6))
            L[:3, :3] = np.eye(3)
            L[:3, 3:] = -skew(np.array([X[k], Y[k], 0.0]) - o)
            L[3, 4] = 1.0                           # a = theta_y
            L[4, 3] = -1.0                          # b = -theta_x
            for a in range(5):
                for b in range(6):
                    if L[a, b]:
                        rows.append(5 * k + a)
                        cols.append(self.idx[m + b])
                        val.append(L[a, b])
        self.T = sp.csr_matrix((val, (rows, cols)), shape=(nd, q))
        self.q = q
        I, J, V, Im, Jm, Vm = [], [], [], [], [], []

        def add(k, dof, mass=False):
            for a in range(len(dof)):
                for b in range(len(dof)):
                    if k[a, b]:
                        (Im if mass else I).append(dof[a])
                        (Jm if mass else J).append(dof[b])
                        (Vm if mass else V).append(k[a, b])
        for (p0, p1, EA) in p.get("struts", ()):
            d = np.asarray(p1) - np.asarray(p0)
            L = np.linalg.norm(d)
            u = d / L
            v = np.r_[u, np.cross(np.asarray(p0), u)]
            add(EA / L * np.outer(v, v), range(self.c, self.c + 6))
        if p.get("riser"):
            add(beam6(p["riser"], 70000 * 4 * 15.715, 70000 * 15.715 * 180.5, 3790 * 32.8, 1.12e7), range(self.s, self.s + 12))
        for m, d, mass, Jd in p.get("masses", ()):
            m = {"c": self.c, "s": self.s, "m": self.m}[m]
            L = np.eye(6)
            L[:3, 3:] = -skew(np.asarray(d, float))
            k = np.diag(np.r_[np.broadcast_to(mass, 3), Jd])
            add(L.T @ k @ L, range(m, m + 6), True)
        K = K + sp.csr_matrix((V, (I, J)), shape=(nd, nd))
        M = M + sp.csr_matrix((Vm, (Im, Jm)), shape=(nd, nd))
        self.K = (self.T.T @ K @ self.T).tocsc()
        self.M = (self.T.T @ M @ self.T).tocsc()
        self.lu = spla.splu(self.K)
        self.nd = nd

    def solve(self, loads):
        """loads: (master 'c'|'s'|'m', offset from the master, force, moment)."""
        f = np.zeros(self.nd)
        for m, d, F, Mo in loads:
            m = {"c": self.c, "s": self.s, "m": self.m}[m]
            f[m:m + 3] += F
            f[m + 3:m + 6] += np.cross(d, F) + np.asarray(Mo)
        return self.T @ self.lu.solve(self.T.T @ f)

    def modes(self, k=6):
        op = spla.LinearOperator(self.K.shape, matvec=self.lu.solve, dtype=float)
        w, V = spla.eigsh(self.K, k=k, M=self.M, sigma=0.0, OPinv=op, v0=np.ones(self.q), tol=1e-8)
        o = np.argsort(w)
        return np.sqrt(w[o]) / 2 / math.pi, self.T @ V[:, o]


Z0 = 282.3
em30 = np.array([math.cos(math.radians(30)), math.sin(math.radians(30)), 0.0])


def v211(**kw):
    p = dict(h=2.0, E=50000.0, tf=0.3, tc=14.0, Gc=19.0, boss=7.0, pad_w=46.0, pad_disc=23.0, Rm=74.5, root=42.0,
             bore=17.55, lug=26.5, base=16.0, seat_z=7.3, riser=32.8)
    Es = kw.pop("E_strut", 110000.0)
    ea = Es * math.pi * (2.25 ** 2 - 1.25 ** 2)
    p["struts"] = [(np.array([22.5 * math.cos(a), 22.5 * math.sin(a), 341.5 - Z0]),
                    np.array([176 * math.cos(a), 176 * math.sin(a), 292.6 - Z0]), ea) for a in ANG]
    ms = [("c", (0, 0, 305.5 - Z0), 26.59e-6, (0.0147, 0.0147, 0.0070)), ("c", (0, 0, 270.5 - Z0), 18e-6, (0, 0, 0)),
          ("c", (0, 0, 340.5 - Z0), 18e-6, (0, 0, 0)), ("c", (0, 0, 341.5 - Z0), 5.11e-6, (0, 0, 0)),
          ("s", (0, 0, 16.4), 5.57e-6, (0.0005, 0.0005, 0.0005)),
          ("m", (0, 0, 334.7 - 322.4), 76e-6, (0.00895, 0.00895, 0.0103)), ("m", (0, 0, 354 - 322.4), 4.56e-6, (0, 0, 0))]
    lump = kw.pop("rotor", "axial")
    if lump == "axial":
        ms.append(("c", (0, 0, 270.5 - Z0), (0, 0, 216.4e-6), (0, 0, 0)))
    elif lump == "project":
        ms.append(("c", (0, 0, 270.5 - Z0), 216.4e-6, (0, 0, 0)))
    p["masses"] = ms
    p.update(kw)
    return Plate(p)


if __name__ == "__main__":
    out = {}
    # calibration A: plates.json c14/t0.3/w30, rigid cartridge bond r <= 23
    c = Plate(dict(h=2.0, E=50000.0, tf=0.3, tc=14.0, Gc=19.0, boss=8.0, pad_w=30.0, pad_disc=25.0, Rm=75.9, root=0.0,
                   bore=23.0, lug=0.0, base=19.0, seat_z=7.3))
    u = c.solve([("c", (0, 0, 0), (0, 0, 0), (1e4, 0, 0))])
    Kt = 10.0 / u[c.c + 3]
    print("calibration plate tilt: shell %.0f vs project layered solid 674.4 N m/rad" % Kt)
    out["cal_tilt"] = [float(Kt), 674.4]
    # calibration B: pad_v20 as built, 0.5/10/0.5, bore 14.1 + lug to 23 held, root insert to 42, base r 16
    c = Plate(dict(h=1.5, E=50000.0, tf=0.5, tc=10.0, Gc=19.0, boss=8.0, pad_w=46.0, pad_disc=23.0, Rm=75.9, root=42.0,
                   bore=14.1, lug=23.0, base=16.0, seat_z=5.5, clamp_bore=True))
    F = -130.0 * em30
    u = c.solve([("s", (0, 0, 0), F, np.cross(np.array([0, 0, 50 - 5.5]), F))])
    th = math.degrees(np.linalg.norm(u[c.s + 3:c.s + 5]))
    print("calibration pad tilt v20.1: shell %.3f deg vs project layered solid 0.28 deg" % th)
    out["cal_pad"] = [th, 0.28]
    del c
    var = dict(nominal={}, base_r13=dict(base=13.0), no_motor_lug=dict(lug=0.0), E60=dict(E=60000.0),
               Gc_minus30=dict(Gc=13.3), Gc_plus30=dict(Gc=24.7), rotor_lumped_lateral=dict(rotor="project"),
               mesh_1p5=dict(h=1.5), strut_E80=dict(E_strut=80000.0))
    for name, kw in var.items():
        P = v211(**kw)
        e = np.eye(3)
        C = np.zeros((2, 2, 2))
        for d in range(2):
            for j, zj in enumerate((270.5, 340.5)):
                u = P.solve([("c", np.array([0, 0, zj - Z0]), e[d], (0, 0, 0))])
                for i, zi in enumerate((270.5, 340.5)):
                    C[d, i, j] = (u[P.c:P.c + 3] + np.cross(u[P.c + 3:P.c + 6], [0, 0, zi - Z0]))[d]
        f, V = P.modes(6)
        desc = []
        for k in range(3):
            v = V[:, k]
            um = v[P.m:P.m + 3]
            rm = v[P.m + 3:P.m + 6]
            ucg = um + np.cross(rm, [0, 0, 12.3])
            et = np.cross([0, 0, 1], em30)
            nn = np.linalg.norm(ucg)
            desc.append([round(float(ucg @ em30 / nn), 2), round(float(ucg @ et / nn), 2), round(float(ucg[2] / nn), 2)])
        B = 100.0
        u = P.solve([("m", np.array([0, 0, 354 - 322.4]), -B * em30, (0, 0, 0)),
                     ("c", np.array([0, 0, 354 - Z0]), B * em30, (0, 0, 0))])
        et = np.cross([0, 0, 1], em30)
        t_pad = math.degrees(abs(u[P.s + 3:P.s + 6] @ et))
        t_mot = math.degrees(abs(u[P.m + 3:P.m + 6] @ et))
        lean = float((u[P.m:P.m + 3] + np.cross(u[P.m + 3:P.m + 6], [0, 0, 354 - 322.4])) @ em30)
        Cm = C.mean(0)
        print("%-22s seats %.2f / %.2f N/um cross %+.5f | modes %s dir(r,t,z) %s | 100 N belt: pad %.3f deg, motor %.3f deg, lean %.3f mm" % (
            name, 1e-3 / Cm[0, 0], 1e-3 / Cm[1, 1], Cm[0, 1] * 1e3, np.round(f[:5], 1).tolist(), desc, t_pad, t_mot, abs(lean)), flush=True)
        out[name] = dict(k_lower=1e-3 / Cm[0, 0], k_upper=1e-3 / Cm[1, 1], flex=C.tolist(), flex_mean=Cm.tolist(),
                         modes=f.tolist(), mode_dir=desc, pad_tilt_100N=t_pad, motor_tilt_100N=t_mot, lean_100N=lean)
        del P
    open("r08_plate_shell.json", "w").write(json.dumps(out, indent=1))
