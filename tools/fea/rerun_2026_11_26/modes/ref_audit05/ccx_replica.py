"""Auditor 05: independent Python re-implementation of the CalculiX 2.23 expanded-beam (B32R -> C3D20R)
model that tools/fea/cage_netload.py builds, so that the project's rotor-cage results can be checked
without WSL / CalculiX.

Implemented from the public CalculiX 2.23 source (Debian mirror, sources.debian.org, calculix-ccx 2.23-1):
  gen3dnor.f / gen3dfrom1d.f  expansion, normal groups, rigid knots
  knotmpc.f                   u_n = u_r + eps d + theta x d
  gen3dboun.f / gen3dforc.f / gen3dconnect.f   u1+u2+u3+u4 = 4 U couplings, mean rotation
  beamintscheme.f / gauss.f   16-point PIPE rule, 2 x 5 x 5 rule for RECT / CIRC
  e_c3d.f                     linear static, perturbation stiffness (large displacement + stress + spin softening)
  e_corio.f                   element Coriolis matrix 2 rho Omega N N [p x]
  mafillcorio.f               assembly. coriolis(om, as_ccx=True) reproduces the branch
                                  "if(jdof1.le.0) then idof1=jdof2; idof2=jdof1 ..."
                              which swaps row and column of a SKEW matrix without changing the sign.
                              coriolis(om, as_ccx=False) is the exact congruence T' G T.

Units: mm, N, t, s.  Reads nothing from and writes nothing to the project.
"""
from __future__ import annotations

import math
import re

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

# ------------------------------------------------------------------ reference element
NAT = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
                [0, -1, -1], [1, 0, -1], [0, 1, -1], [-1, 0, -1], [0, -1, 1], [1, 0, 1], [0, 1, 1], [-1, 0, 1],
                [-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)
# kon(1..20) -> (section node 1..8, beam node 0 = start, 1 = middle, 2 = end)
KON = [(1, 0), (1, 2), (2, 2), (2, 0), (4, 0), (4, 2), (3, 2), (3, 0), (1, 1), (5, 2), (2, 1), (5, 0), (4, 1),
       (7, 2), (3, 1), (7, 0), (8, 0), (8, 2), (6, 2), (6, 0)]
# section nodes 1..8 in units of the half thicknesses along n1, n2
SEC = np.array([[-1, 1], [-1, -1], [1, -1], [1, 1], [-1, 0], [0, -1], [1, 0], [0, 1]], float)


def shape20(p):
    N, D = np.zeros(20), np.zeros((20, 3))
    for a, n in enumerate(NAT):
        z = np.nonzero(n == 0)[0]
        f = 1 + n * p
        if len(z) == 0:
            g = float(n @ p) - 2
            N[a] = 0.125 * f.prod() * g
            for i in range(3):
                D[a, i] = 0.125 * n[i] * np.prod(np.delete(f, i)) * (g + f[i])
        else:
            i0 = z[0]
            o = [i for i in range(3) if i != i0]
            q = 1 - p[i0] ** 2
            N[a] = 0.25 * q * f[o[0]] * f[o[1]]
            D[a, i0] = 0.25 * (-2 * p[i0]) * f[o[0]] * f[o[1]]
            D[a, o[0]] = 0.25 * q * n[o[0]] * f[o[1]]
            D[a, o[1]] = 0.25 * q * f[o[0]] * n[o[1]]
    return N, D


def rule(kind, rho=0.0):
    g = 1 / math.sqrt(3.0)
    pts, w = [], []
    if kind == "PIPE":
        r, dt = math.sqrt((rho * rho + 1) / 2), math.pi / 4
        for xi in (-g, g):
            for j in range(8):
                pts.append((xi, r * math.cos(j * dt), r * math.sin(j * dt)))
                w.append(dt * (1 - rho * rho) / 2)
    else:
        a, b = 0.925820099772551, 0.577350269189626
        xs = (-a, -b, 0.0, b, a)
        ws = (0.197979797979798, 0.490909090909091, 0.622222222222222, 0.490909090909091, 0.197979797979798)
        for xi in (-g, g):
            for i in range(5):
                for j in range(5):
                    pts.append((xi, xs[i], xs[j]))
                    w.append(ws[i] * ws[j])
    S = [shape20(np.array(p)) for p in pts]
    return np.array([s[0] for s in S]), np.array([s[1] for s in S]), np.array(w)


def unit(v):
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------ deck
class Deck:
    def __init__(self, text):
        self.node, self.el, self.mass_el, self.spr_el = {}, [], [], []
        self.mat, self.sec, self.mass, self.kspr, self.nset, self.bc, self.cload = {}, {}, {}, {}, {}, [], []
        self.om2 = 0.0
        blocks, cur = [], None
        for ln in text.splitlines():
            if ln.startswith("**"):
                continue
            if ln.startswith("*"):
                cur = [ln.strip(), []]
                blocks.append(cur)
            elif cur is not None:
                cur[1].append(ln.strip())
        mat, step = None, 0
        for head, data in blocks:
            kw = head.split(",")[0].upper()
            par = dict(re.findall(r"(\w+)=([^,]+)", head))
            rows = [[x.strip() for x in d.split(",") if x.strip() != ""] for d in data]
            if kw == "*STEP":
                step += 1
            if kw == "*NODE":
                for r in rows:
                    self.node[int(r[0])] = np.array([float(x) for x in r[1:4]])
            elif kw == "*ELEMENT":
                for r in rows:
                    ids = [int(x) for x in r]
                    if par["TYPE"] == "B32R":
                        self.el.append((ids[0], par["ELSET"], ids[1], ids[2], ids[3]))
                    elif par["TYPE"] == "MASS":
                        self.mass_el.append((par["ELSET"], ids[1]))
                    elif par["TYPE"] == "SPRINGA":
                        self.spr_el.append((par["ELSET"], ids[1], ids[2]))
            elif kw == "*MATERIAL":
                mat = par["NAME"]
                self.mat[mat] = {}
            elif kw == "*ELASTIC":
                self.mat[mat].update(E=float(rows[0][0]), nu=float(rows[0][1]))
            elif kw == "*DENSITY":
                self.mat[mat]["rho"] = float(rows[0][0])
            elif kw == "*BEAM SECTION":
                self.sec[par["ELSET"]] = dict(kind=par["SECTION"], mat=par["MATERIAL"], dim=[float(x) for x in rows[0]],
                                              n1=np.array([float(x) for x in rows[1]]))
            elif kw == "*MASS":
                self.mass[par["ELSET"]] = float(rows[0][0])
            elif kw == "*SPRING":
                self.kspr[par["ELSET"]] = float([r for r in rows if r][0][0])
            elif kw == "*NSET":
                self.nset[par["NSET"]] = [int(x) for r in rows for x in r]
            elif kw == "*BOUNDARY":
                for r in rows:
                    ns = self.nset[r[0]] if r[0] in self.nset else [int(r[0])]
                    a, b = int(r[1]), int(r[2]) if len(r) > 2 else int(r[1])
                    for n in ns:
                        for d in range(a, b + 1):
                            self.bc.append((n, d))
            elif kw == "*DLOAD" and step == 1:
                for r in rows:
                    if r[1].upper() == "CENTRIF":
                        self.om2 = float(r[2])
            elif kw == "*CLOAD" and step == 1:
                for r in rows:
                    self.cload.append((int(r[0]), int(r[1]), float(r[2])))
        self.el.sort()


# ------------------------------------------------------------------ model
class Replica:
    def __init__(self, text, circ_scale=1.0, pins=(), points=(), seats=()):
        """circ_scale 1.0 = CalculiX meaning of *BEAM SECTION,SECTION=CIRC (the value is the DIAMETER);
        2.0 = the meaning cage_netload.py intended (the value is the radius)."""
        self.circ_scale = circ_scale
        # optional departures from the project model (empty = exact replica):
        # pins   = beam nodes where the ESPAR section may rock about x, y relative to the knot (bushing pin joint)
        # points = [(beam node, mass)] with mass, centrifugal load, spin softening and Coriolis
        # seats  = [(node i, node j, k)] isotropic radial support stiffness matrix entries (N/mm)
        self.pins, self.points, self.seats = set(pins), list(points), list(seats)
        self.d = Deck(text) if isinstance(text, str) else text
        self._expand()
        self._constraints()
        self._elements()

    def _nid(self, x):
        self.X.append(np.asarray(x, float))
        return len(self.X) - 1

    def _expand(self):
        d = self.d
        ids = list(d.node)
        self.X = [d.node[i] for i in ids]
        self.o2n = {i: k for k, i in enumerate(ids)}
        use = {}
        info = []
        for k, (eid, es, a, m, b) in enumerate(d.el):
            s = d.sec[es]
            kind, dm = s["kind"], s["dim"]
            th = {"RECT": lambda: (dm[0], dm[1]), "PIPE": lambda: (2 * dm[0], 2 * dm[0]), "CIRC": lambda: (dm[0] * self.circ_scale, dm[0] * self.circ_scale)}[kind]()
            t = unit(d.node[b] - d.node[a])
            n2 = unit(np.cross(t, s["n1"]))
            info.append(dict(es=es, kind=kind, th=th, t=t, n2=n2, nd=(a, m, b), sec=[None] * 3))
            for j, n in enumerate((a, m, b)):
                use.setdefault(n, []).append((k, j))
        self.info, self.group, self.rig = info, {}, {}
        self.knots = []
        for n, lst in use.items():
            left, groups = list(lst), []
            while left:
                k0, _ = left[0]
                ref = info[k0]
                g = [x for x in left if info[x[0]]["kind"] == ref["kind"] and np.allclose(info[x[0]]["th"], ref["th"], atol=1e-10, rtol=0)
                     and info[x[0]]["n2"] @ ref["n2"] > 0.939693 and info[x[0]]["t"] @ ref["t"] > 0.939693]
                left = [x for x in left if x not in g]
                t = unit(sum(info[k]["t"] for k, _ in g))
                xn = sum(info[k]["n2"] for k, _ in g)
                n2 = unit(xn - (xn @ t) * t)
                n1 = np.cross(n2, t)
                f = np.ones(8) * 0.5
                if ref["kind"] == "CIRC":
                    f[:4] = 0.5 / math.sqrt(2.0)
                nn = [self._nid(d.node[n] + f[i] * (ref["th"][0] * SEC[i, 0] * n1 + ref["th"][1] * SEC[i, 1] * n2)) for i in range(8)]
                for k, j in g:
                    info[k]["sec"][j] = nn
                groups.append(nn)
            self.group[n] = groups[-1]
            if len(groups) > 1:
                ir, ie = self._nid(np.zeros(3)), self._nid(np.zeros(3))
                self.rig[n] = (ir, ie)
                joint = None
                if n in self.pins:
                    spar = set(x for k, j in lst if info[k]["es"] == "ESPAR" for x in info[k]["sec"][j])
                    joint = (self._nid(np.zeros(3)), spar)
                self.knots.append((n, [x for g in groups for x in g], joint))
        self.kon = np.array([[i["sec"][jb][js - 1] for js, jb in KON] for i in info])

    def _constraints(self):
        d, o = self.d, self.o2n
        mpc, fix = {}, set()
        X = self.X
        for n, nn, joint in self.knots:
            ir, ie = self.rig[n]
            r = o[n]
            for k in nn:
                q = X[k] - X[r]
                loose = joint is not None and k in joint[1]
                for j in range(3):
                    tt = [(3 * r + j, 1.0), (3 * ie, q[j])]
                    e = np.zeros(3)
                    for m in range(3):
                        e[:] = 0.0
                        e[m] = 1.0
                        c = np.cross(e, q)[j]
                        if c:
                            tt.append((3 * (joint[0] if loose and m < 2 else ir) + m, c))
                    mpc[3 * k + j] = tt

        def avg(n, j):
            g = self.group[n]
            dd = 3 * g[0] + j
            if dd not in mpc:
                mpc[dd] = [(3 * o[n] + j, 4.0)] + [(3 * g[i] + j, -1.0) for i in (1, 2, 3)]

        for n, dof in d.bc:
            beam = n in self.group
            if dof <= 3:
                fix.add(3 * o[n] + dof - 1)
                if beam and n not in self.rig:
                    avg(n, dof - 1)
            elif beam:
                if n in self.rig:
                    fix.add(3 * self.rig[n][0] + dof - 4)
                    continue
                g = self.group[n]
                for j in range(3):
                    for md, a, b in ((4, 0, 1), (5, 1, 2), (6, 2, 3), (7, 3, 0)):
                        mpc[3 * g[md] + j] = [(3 * g[a] + j, 0.5), (3 * g[b] + j, 0.5)]
                ax = np.eye(3)[dof - 4]
                terms = []
                for i in (3, 2, 1, 0):
                    q = X[g[i]] - X[o[n]]
                    q = q - (q @ ax) * ax
                    c = np.cross(ax, q) / (q @ q)
                    terms += [(3 * g[i] + j, c[j]) for j in range(3)]
                cm = max(abs(c) for _, c in terms)
                cof = dict(terms)
                # a dependent DOF that stays independent of the u1+u2+u3+u4 = 4U coupling of the same section
                dd, c0 = next((x, c) for x, c in terms if abs(c) > (1 - 1e-9) * cm and x not in mpc
                              and x // 3 != g[0] and abs(c - cof[3 * g[0] + x % 3]) > 0.1 * cm)
                mpc[dd] = [(x, -c / c0) for x, c in terms if x != dd and c != 0.0]
        for n, dof, _ in d.cload:
            if n in self.group and n not in self.rig:
                avg(n, dof - 1)
        self.nonbeam = [n for _, n in d.mass_el] + [x for s in d.spr_el for x in s[1:]]
        for n in self.nonbeam:
            if n in self.group and n not in self.rig:
                for j in range(3):
                    avg(n, j)
        self.mpc, self.fix = mpc, fix

        nd = 3 * len(X)
        act = np.zeros(nd, bool)
        for k in np.unique(self.kon):
            act[3 * k:3 * k + 3] = True
        for n in self.nonbeam:
            act[3 * o[n]:3 * o[n] + 3] = True
        for tt in mpc.values():
            for x, c in tt:
                act[x] = True
        self.dep = np.zeros(nd, bool)
        self.dep[list(mpc)] = True
        self.spc = np.zeros(nd, bool)
        self.spc[list(fix)] = True
        free = act & ~self.dep & ~self.spc
        self.free = free
        idx = np.full(nd, -1)
        idx[free] = np.arange(free.sum())
        self.neq = int(free.sum())
        # decascade (as cascade.c): substitute, move self references to the left hand side, back-substitute
        done, users = {}, {}
        for x, tt in mpc.items():
            ex = {}
            for t, c in tt:
                for q, v in (done[t].items() if t in done else ((t, 1.0),)):
                    ex[q] = ex.get(q, 0.0) + c * v
            a = ex.pop(x, 0.0)
            if a:
                ex = {q: v / (1.0 - a) for q, v in ex.items()}
            ex = {q: v for q, v in ex.items() if abs(v) > 1e-13}
            done[x] = ex
            for q in ex:
                if self.dep[q]:
                    users.setdefault(q, set()).add(x)
            for y in users.pop(x, ()):
                ey = done[y]
                c = ey.pop(x, 0.0)
                if not c:
                    continue
                for q, v in ex.items():
                    ey[q] = ey.get(q, 0.0) + c * v
                    if self.dep[q]:
                        users.setdefault(q, set()).add(y)
                b = ey.pop(y, 0.0)
                if b:
                    for q in ey:
                        ey[q] /= 1.0 - b

        def res(x):
            if x in done:
                return {idx[q]: v for q, v in done[x].items() if free[q]}
            return {idx[x]: 1.0} if free[x] else {}

        I, J, V = [], [], []
        for x in np.nonzero(act)[0]:
            for q, v in res(int(x)).items():
                I.append(x)
                J.append(q)
                V.append(v)
        self.T = sp.csr_matrix((V, (I, J)), shape=(nd, self.neq))
        self.nd = nd
        self.X = np.array(X)

    def _elements(self):
        d = self.d
        X = self.X
        bytype = {}
        for k, i in enumerate(self.info):
            s = d.sec[i["es"]]
            rho = (s["dim"][0] - s["dim"][1]) / s["dim"][0] if s["kind"] == "PIPE" else 0.0
            bytype.setdefault(("PIPE", round(rho, 12)) if s["kind"] == "PIPE" else ("50", 0.0), []).append(k)
        self.blocks = []
        for (kind, rho), els in bytype.items():
            els = np.array(els)
            N, dN, w = rule("PIPE" if kind == "PIPE" else "50", rho)
            kon = self.kon[els]
            xe = X[kon]                                          # ne,20,3
            J = np.einsum("eai,paj->epij", xe, dN)
            det = np.linalg.det(J)
            assert det.min() > 0, "negative Jacobian"
            G = np.einsum("paj,epji->epai", dN, np.linalg.inv(J))
            mats = [d.mat[d.sec[self.info[k]["es"]]["mat"]] for k in els]
            D = []
            for m in mats:
                E, nu = m["E"], m["nu"]
                mu, la = E / 2 / (1 + nu), E * nu / (1 + nu) / (1 - 2 * nu)
                q = np.zeros((6, 6))
                q[:3, :3] = la
                q[[0, 1, 2], [0, 1, 2]] += 2 * mu
                q[[3, 4, 5], [3, 4, 5]] = mu
                D.append(q)
            r = np.array([m["rho"] for m in mats])
            dv = det * w
            mab = np.einsum("e,ep,pa,pb->eab", r, dv, N, N, optimize=True)
            dof = (3 * kon[:, :, None] + np.arange(3)).reshape(len(els), 60)
            self.blocks.append(dict(els=els, kon=kon, dof=dof, G=G, N=N, dv=dv, D=np.array(D), m=mab,
                                    xp=np.einsum("pa,eai->epi", N, xe), rho=r))
        o = self.o2n
        I, J, V = [], [], []
        for es, a, b in d.spr_el:
            q = unit(d.node[b] - d.node[a])
            na, nb = o[a], o[b]
            kk = d.kspr[es] * np.outer(q, q)
            for p, sp_ in ((na, 1), (nb, -1)):
                for r_, sr in ((na, 1), (nb, -1)):
                    for i in range(3):
                        for j in range(3):
                            I.append(3 * p + i)
                            J.append(3 * r_ + j)
                            V.append(sp_ * sr * kk[i, j])
        self.Kspr = sp.csr_matrix((V, (I, J)), shape=(self.nd, self.nd))
        if self.seats:
            I, J, V = [], [], []
            for a, b, k in self.seats:
                for i in range(2):
                    I.append(3 * o[a] + i)
                    J.append(3 * o[b] + i)
                    V.append(k)
            self.Kspr = self.Kspr + sp.csr_matrix((V, (I, J)), shape=(self.nd, self.nd))
        I, J, V = [], [], []
        self.pt_m, self.pt_x = [], []
        for i, (n, m) in enumerate(self.points):
            sec = [o[n]] if n in self.rig else self.group[n][:4]
            for k in sec:
                for j in range(3):
                    I.append(3 * i + j)
                    J.append(3 * k + j)
                    V.append(1.0 / len(sec))
            self.pt_m.append(m)
            self.pt_x.append(d.node[n])
        self.Ppt = (sp.csr_matrix((V, (I, J)), shape=(3 * len(self.points), self.nd)) @ self.T) if self.points else None
        dm = np.zeros(self.nd)
        for es, n in d.mass_el:
            dm[3 * o[n]:3 * o[n] + 3] += d.mass[es]
        self.Mpt = dm

    def _assemble(self, key, reduce=True):
        I, J, V = [], [], []
        for b in self.blocks:
            K = key(b)
            I.append(np.repeat(b["dof"], 60, axis=1).ravel().astype(np.int32))
            J.append(np.tile(b["dof"], (1, 60)).ravel().astype(np.int32))
            V.append(K.ravel())
        A = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(self.nd, self.nd))
        return (self.T.T @ A @ self.T).tocsc() if reduce else A

    @staticmethod
    def _B(G, F=None):
        ne, np_, na, _ = G.shape
        if F is None:
            F = np.broadcast_to(np.eye(3), (ne, np_, 3, 3))
        B = np.empty((ne, np_, 6, 60))
        pairs = ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2))
        for i, (a, b) in enumerate(pairs):
            if a == b:
                v = F[:, :, None, :, a] * G[:, :, :, a, None]
            else:
                v = F[:, :, None, :, a] * G[:, :, :, b, None] + F[:, :, None, :, b] * G[:, :, :, a, None]
            B[:, :, i] = v.reshape(ne, np_, 60)
        return B

    def static(self, om2=None, cload=True):
        d = self.d
        om2 = d.om2 if om2 is None else om2

        def ke(b):
            B = self._B(b["G"])
            b["B0"] = B
            DB = np.einsum("eij,epjq,ep->epiq", b["D"], B, b["dv"], optimize=True)
            return np.einsum("epir,epiq->erq", B, DB, optimize=True)

        K = self._assemble(ke) + (self.T.T @ self.Kspr @ self.T).tocsc()
        self.lu0 = spla.splu(K.tocsc())
        f = np.zeros(self.nd)
        for b in self.blocks:
            xr = b["xp"].copy()
            xr[:, :, 2] = 0.0
            fe = np.einsum("e,ep,pa,epi->eai", b["rho"] * om2, b["dv"], b["N"], xr, optimize=True)
            np.add.at(f, b["dof"].ravel(), fe.ravel())
        if cload:
            for n, j, v in d.cload:
                f[3 * self.o2n[n] + j - 1] += v
        rhs = self.T.T @ f
        if self.points:
            rhs = rhs + self.Ppt.T @ np.ravel([m * om2 * np.array([x[0], x[1], 0.0]) for m, x in zip(self.pt_m, self.pt_x)])
        q = self.lu0.solve(rhs)
        self.u = self.T @ q
        for b in self.blocks:
            ue = self.u[b["dof"]]
            b["sig"] = np.einsum("eij,epjq,eq->epi", b["D"], b["B0"], ue, optimize=True)
            b["H"] = np.einsum("eai,epaj->epij", ue.reshape(-1, 20, 3), b["G"])
            del b["B0"]
        self.om2 = om2
        return self.u

    def centre(self, n):
        """Displacement of an original beam node (CalculiX map3dto1d: mean of the section nodes)."""
        if n in self.rig or (n in self.nonbeam):
            return self.u[3 * self.o2n[n]:3 * self.o2n[n] + 3]
        g = self.group[n]
        return np.mean([self.u[3 * k:3 * k + 3] for k in g[:4]], axis=0)

    def smax(self):
        out = {}
        for b in self.blocks:
            s = b["sig"]
            vm = np.sqrt(0.5 * ((s[..., 0] - s[..., 1]) ** 2 + (s[..., 1] - s[..., 2]) ** 2 + (s[..., 2] - s[..., 0]) ** 2)
                         + 3 * (s[..., 3:] ** 2).sum(-1)).max(1)
            for k, v in zip(b["els"], vm):
                es = self.info[k]["es"]
                out[es] = max(out.get(es, 0.0), float(v))
        return out

    def mass_matrix(self):
        def me(b):
            return np.einsum("eab,ij->eaibj", b["m"], np.eye(3)).reshape(-1, 60, 60)
        self.M = self._assemble(me) + (self.T.T @ sp.diags(self.Mpt) @ self.T).tocsc()
        if self.points:
            self.M = (self.M + self.Ppt.T @ sp.diags(np.repeat(self.pt_m, 3)) @ self.Ppt).tocsc()
        return self.M

    def tangent(self, large=True, stress=True, soft=True):
        om2 = self.om2

        def ke(b):
            F = np.eye(3) + (b["H"] if large else 0.0 * b["H"])
            B = self._B(b["G"], F)
            DB = np.einsum("eij,epjq,ep->epiq", b["D"], B, b["dv"], optimize=True)
            K = np.einsum("epir,epiq->erq", B, DB, optimize=True)
            if stress:
                s = b["sig"]
                S = s[..., [0, 3, 4, 3, 1, 5, 4, 5, 2]].reshape(s.shape[0], s.shape[1], 3, 3)
                GS = np.einsum("epai,epij,ep->epaj", b["G"], S, b["dv"], optimize=True)
                g = np.einsum("epaj,epbj->eab", GS, b["G"], optimize=True)
                K += np.einsum("eab,ij->eaibj", g, np.eye(3)).reshape(-1, 60, 60)
            if soft:
                K -= om2 * np.einsum("eab,ij->eaibj", b["m"], np.diag([1.0, 1.0, 0.0])).reshape(-1, 60, 60)
            return K

        self.K = self._assemble(ke) + (self.T.T @ self.Kspr @ self.T).tocsc()
        if soft and self.points:
            self.K = (self.K - om2 * self.Ppt.T @ sp.diags(np.repeat(self.pt_m, 3) * np.tile([1.0, 1.0, 0.0], len(self.points))) @ self.Ppt).tocsc()
        return self.K

    def modes(self, nev=16):
        if not hasattr(self, "M"):
            self.mass_matrix()
        lu = spla.splu(self.K.tocsc())
        op = spla.LinearOperator(self.K.shape, matvec=lu.solve, dtype=float)
        v0 = np.ones(self.neq)
        w, Z = spla.eigsh(self.K, k=nev, M=self.M, sigma=0.0, OPinv=op, v0=v0, tol=1e-9, ncv=max(3 * nev, 40))
        o = np.argsort(w)
        self.w2, self.Z = w[o], Z[:, o]
        self.Z = self.Z / np.sqrt(np.einsum("ij,ij->j", self.Z, self.M @ self.Z))
        return np.sqrt(self.w2) / 2 / math.pi

    def coriolis(self, om, as_ccx=False):
        """om = signed spin speed about +z (rad/s).  Matrix C of  M x'' + C x' + K x = 0."""
        P = np.array([[0.0, -1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
        up = np.triu(np.ones((60, 60)), 1)

        def ce(b):
            U = 2 * om * np.einsum("eab,ij->eaibj", b["m"], P).reshape(-1, 60, 60) * up
            if as_ccx:
                dof = b["dof"]
                flip = self.dep[dof][:, :, None] & self.free[dof][:, None, :]
                U = np.where(flip, -U, U)
            return U

        A = self._assemble(ce)
        C = A - A.T
        if self.points:
            C = C + self.Ppt.T @ sp.block_diag([2 * om * m * P for m in self.pt_m]) @ self.Ppt
        return C.tocsr()

    def whirl(self, om, as_ccx=False, C=None):
        C = self.coriolis(om, as_ccx) if C is None else C
        cc = self.Z.T @ (C @ self.Z)
        cc = 0.5 * (cc - cc.T)
        self.cc = cc
        return qep(self.w2, cc)


def qep(w2, cc, vectors=False):
    """Positive frequencies (Hz) of  q'' + cc q' + diag(w2) q = 0 (cc skew, w2 > 0)."""
    n = len(w2)
    s = np.sqrt(w2)
    H = np.block([[np.zeros((n, n)), np.diag(s)], [-np.diag(s), -cc]])
    w, V = np.linalg.eigh(1j * H)
    p = w > 0
    f = w[p] / 2 / math.pi
    if not vectors:
        return f
    return f, V[:n, p] / s[:, None]          # modal displacement amplitude (arbitrary scale), time exp(-i w t)
