"""Rotating-frame finite-element library for the CycloDrone-M2 rotor modal re-run (26 Nov 2026).

Units: mm, N, t (tonne), s.  Frequencies inside are rad/s.

Formulation (frame rotating with the rotor at signed speed Om about +z; CW rotor => Om < 0):
    M q'' + Om * G1 q' + ( Ke + Om^2 * (Ksig1 + Klink1 + Ksoft1) ) q = 0
  * Ke     : elastic stiffness (3D Timoshenko frame elements) + support springs (stationary, isotropic in x/y,
             so they are time-invariant in the rotating frame).
  * M      : every mass is a point mass on a rigid link to a master node (beam masses: a 6-point cloud per node
             that reproduces the lumped segment's mass and second moments; rigid parts: a 6-point cloud that
             reproduces mass, centre of mass and inertia tensor exactly).
  * G1     : Coriolis matrix per unit Om, sum over points of T_i^T (2 m S) T_i, S = [[0,-1,0],[1,0,0],[0,0,0]].
  * Ksoft1 : spin softening per Om^2, sum over points of -m T_i^T diag(1,1,0) T_i.
  * Klink1 : second-order rigid-link kinematics under the centrifugal force f_i = m (x_i, y_i, 0) per Om^2:
             (d.f) I - (d f^T + f d^T)/2 on the master rotation block (exact second-order expansion of the
             centrifugal potential; the remaining second-order velocity term is a total time derivative).
  * Ksig1  : beam geometric stiffness from the axial forces of a linear static centrifugal solve per Om^2.
For point masses on rigid links this is the exact linearisation (a rigid disc reproduces the classical
stationary-frame gyroscopic result; see checks.py, test K1).  Beam elements carry no own geometric stiffness
in torsion and no bending-moment geometric stiffness (standard simplification).
"""
from __future__ import annotations

import math

import numpy as np
import scipy.linalg as la
import scipy.sparse as sp
import scipy.sparse.linalg as sla

S3 = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 0.]])
P3 = np.diag([1., 1., 0.])
TAU = 2 * math.pi


def skew(d):
    return np.array([[0., -d[2], d[1]], [d[2], 0., -d[0]], [-d[1], d[0], 0.]])


def cloud_from_moments(m, cg, S):
    """6 point masses (m/6 each) reproducing mass m, centre cg and second-moment tensor S = sum m x x^T about cg."""
    w, V = np.linalg.eigh(0.5 * (S + S.T))
    pts, ms = [], []
    for k in range(3):
        a = math.sqrt(max(w[k], 0.0) * 3.0 / m) if m > 0 else 0.0
        for s in (1.0, -1.0):
            pts.append(np.asarray(cg, float) + s * a * V[:, k])
            ms.append(m / 6.0)
    return np.array(pts), np.array(ms)


def moments_of(points, masses):
    """mass, centre and second-moment tensor about the centre of a point set."""
    m = float(masses.sum())
    cg = (points * masses[:, None]).sum(0) / m
    d = points - cg
    S = (d[:, :, None] * d[:, None, :] * masses[:, None, None]).sum(0)
    return m, cg, S


def beam_local_K(L, s):
    EA, EIy, EIz, GJ, GAy, GAz = (s[k] for k in ("EA", "EIy", "EIz", "GJ", "GAy", "GAz"))
    K = np.zeros((12, 12))
    k = EA / L
    K[0, 0] = K[6, 6] = k
    K[0, 6] = K[6, 0] = -k
    k = GJ / L
    K[3, 3] = K[9, 9] = k
    K[3, 9] = K[9, 3] = -k
    ph = 12 * EIz / (GAy * L * L) if GAy else 0.0          # bending in the local x-y plane (v, theta_z), uses EIz
    c = EIz / ((1 + ph) * L ** 3)
    idx = [1, 5, 7, 11]
    K[np.ix_(idx, idx)] += c * np.array([[12, 6 * L, -12, 6 * L],
                                         [6 * L, (4 + ph) * L * L, -6 * L, (2 - ph) * L * L],
                                         [-12, -6 * L, 12, -6 * L],
                                         [6 * L, (2 - ph) * L * L, -6 * L, (4 + ph) * L * L]])
    ph = 12 * EIy / (GAz * L * L) if GAz else 0.0          # bending in the local x-z plane (w, theta_y), uses EIy
    c = EIy / ((1 + ph) * L ** 3)
    idx = [2, 4, 8, 10]
    K[np.ix_(idx, idx)] += c * np.array([[12, -6 * L, -12, -6 * L],
                                         [-6 * L, (4 + ph) * L * L, 6 * L, (2 - ph) * L * L],
                                         [-12, 6 * L, 12, 6 * L],
                                         [-6 * L, (2 - ph) * L * L, 6 * L, (4 + ph) * L * L]])
    return K


def beam_local_Kg(L, N):
    """Geometric stiffness of a beam with axial force N (tension positive), both bending planes."""
    K = np.zeros((12, 12))
    g = N / (30.0 * L)
    idx = [1, 5, 7, 11]
    K[np.ix_(idx, idx)] += g * np.array([[36, 3 * L, -36, 3 * L], [3 * L, 4 * L * L, -3 * L, -L * L],
                                         [-36, -3 * L, 36, -3 * L], [3 * L, -L * L, -3 * L, 4 * L * L]])
    idx = [2, 4, 8, 10]
    K[np.ix_(idx, idx)] += g * np.array([[36, -3 * L, -36, -3 * L], [-3 * L, 4 * L * L, 3 * L, -L * L],
                                         [-36, 3 * L, 36, 3 * L], [-3 * L, -L * L, 3 * L, 4 * L * L]])
    return K


def frame_axes(x1, x2, vref):
    e1 = np.asarray(x2, float) - np.asarray(x1, float)
    L = float(np.linalg.norm(e1))
    e1 /= L
    v = np.asarray(vref, float)
    e2 = v - (v @ e1) * e1
    if np.linalg.norm(e2) < 1e-9:
        v = np.array([1.0, 0.0, 0.0]) if abs(e1[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e2 = v - (v @ e1) * e1
    e2 /= np.linalg.norm(e2)
    e3 = np.cross(e1, e2)
    return L, np.vstack([e1, e2, e3])


class Model:
    def __init__(self, name=""):
        self.name = name
        self.X = []                 # node coordinates
        self.beams = []             # (n1, n2, sec dict, vref, tag)
        self.clouds = []            # (master node, pts (k,3), masses (k,), tag)
        self.ties = {}              # slave -> (master, mask of 6 tied dofs)
        self.springs = []           # (node_list, dof, Kmat)   grounded coupled springs on one dof of several nodes
        self.fixed = set()          # (node, dof)
        self.sets = {}              # named node lists / info

    # ---------------------------------------------------------------- building
    def node(self, x):
        self.X.append(np.asarray(x, float))
        return len(self.X) - 1

    def line(self, n1, n2, nel, sec, vref, tag):
        """nel beam elements between existing nodes n1 and n2; returns the node list."""
        x1, x2 = self.X[n1], self.X[n2]
        ids = [n1]
        for k in range(1, nel):
            ids.append(self.node(x1 + (x2 - x1) * k / nel))
        ids.append(n2)
        for a, b in zip(ids[:-1], ids[1:]):
            self.beams.append((a, b, sec, np.asarray(vref, float), tag))
        return ids

    def cloud(self, master, pts, ms, tag):
        self.clouds.append((master, np.atleast_2d(np.asarray(pts, float)), np.atleast_1d(np.asarray(ms, float)), tag))

    def rigid_body(self, master, m, cg, S, tag):
        p, w = cloud_from_moments(m, cg, S)
        self.cloud(master, p, w, tag)

    def tie(self, slave, master, mask=(1, 1, 1, 1, 1, 1)):
        assert slave != master and slave not in self.ties and master not in self.ties
        self.ties[slave] = (master, tuple(bool(x) for x in mask))

    def spring(self, nodes, dof, Kmat):
        self.springs.append((list(nodes), int(dof), np.atleast_2d(np.asarray(Kmat, float))))

    def bar(self, a, b, EA, tag="bar"):
        """Pin-ended two-force member (axial stiffness only, with geometric stiffness from its static force)."""
        if not hasattr(self, "bars"):
            self.bars = []
        self.bars.append((a, b, float(EA), tag))

    def fix(self, n, dof):
        self.fixed.add((int(n), int(dof)))

    # ---------------------------------------------------------------- beam lumped masses as clouds
    def lump_beam_masses(self):
        """Half of each beam element's mass to each end node as a 6-point cloud (mass, zero offset, the segment's
        second moments along the axis and the section's second moments across it)."""
        for a, b, sec, vref, tag in self.beams:
            mpl = sec.get("mpl", 0.0)
            if mpl <= 0:
                continue
            L, R = frame_axes(self.X[a], self.X[b], vref)
            mh = 0.5 * mpl * L
            r2y, r2z = sec.get("r2y", 0.0), sec.get("r2z", 0.0)    # section second moment per mass along e2, e3
            S_loc = np.diag([mh * (L / 2) ** 2 / 3.0, mh * r2y, mh * r2z])
            S = R.T @ S_loc @ R
            for n in (a, b):
                p, w = cloud_from_moments(mh, self.X[n], S)
                self.cloud(n, p, w, "beam:" + tag)

    # ---------------------------------------------------------------- assembly
    def assemble(self):
        X = np.array(self.X)
        nn = len(X)
        self.nfull = 6 * nn
        rows, cols, vals = [], [], []

        def add(dofs, Kblk, store):
            r, c = np.meshgrid(dofs, dofs, indexing="ij")
            store[0].append(r.ravel())
            store[1].append(c.ravel())
            store[2].append(Kblk.ravel())

        Ke = ([], [], [])
        self.elem = []
        for a, b, sec, vref, tag in self.beams:
            L, R = frame_axes(X[a], X[b], vref)
            T = np.kron(np.eye(4), R)
            Kl = beam_local_K(L, sec)
            dofs = np.r_[6 * a:6 * a + 6, 6 * b:6 * b + 6]
            add(dofs, T.T @ Kl @ T, Ke)
            self.elem.append((a, b, L, R, T, sec.get("EA", 0.0), dofs, tag))
        for nodes, dof, Km in self.springs:
            dofs = np.array([6 * n + dof for n in nodes])
            add(dofs, Km, Ke)
        self.bar_el = []
        for a, b, EA, tag in getattr(self, "bars", []):
            d = X[b] - X[a]
            L = float(np.linalg.norm(d))
            e = d / L
            ee = np.outer(e, e)
            dofs = np.r_[6 * a:6 * a + 3, 6 * b:6 * b + 3]
            add(dofs, EA / L * np.block([[ee, -ee], [-ee, ee]]), Ke)
            self.bar_el.append((a, b, L, e, EA, dofs, tag))
        M, G1, Ks1, Kl1 = ([], [], []), ([], [], []), ([], [], []), ([], [], [])
        F1 = np.zeros(self.nfull)
        for master, pts, ms, tag in self.clouds:
            dofs = np.arange(6 * master, 6 * master + 6)
            xm = X[master]
            Mb, Gb, Sb, Lb = (np.zeros((6, 6)) for _ in range(4))
            for p, m in zip(pts, ms):
                d = p - xm
                Ti = np.hstack([np.eye(3), -skew(d)])
                Mb += m * Ti.T @ Ti
                Gb += m * Ti.T @ (2.0 * S3) @ Ti
                Sb += -m * Ti.T @ P3 @ Ti
                f = m * np.array([p[0], p[1], 0.0])
                F1[dofs] += Ti.T @ f
                Lb[3:, 3:] += (d @ f) * np.eye(3) - 0.5 * (np.outer(d, f) + np.outer(f, d))
            add(dofs, Mb, M)
            add(dofs, Gb, G1)
            add(dofs, Sb, Ks1)
            add(dofs, Lb, Kl1)
        mk = lambda s: sp.coo_matrix((np.concatenate(s[2]), (np.concatenate(s[0]), np.concatenate(s[1]))),
                                     shape=(self.nfull, self.nfull)).tocsr() if s[0] else sp.csr_matrix((self.nfull, self.nfull))
        self.Kf, self.Mf, self.G1f, self.Ks1f, self.Kl1f, self.F1f = mk(Ke), mk(M), mk(G1), mk(Ks1), mk(Kl1), F1
        self._build_T()

    def _build_T(self):
        """Transformation full dofs = T @ free dofs (ties eliminated, fixed dofs removed)."""
        nn = len(self.X)
        X = np.array(self.X)
        indep = []
        for n in range(nn):
            if n in self.ties:
                master, mask = self.ties[n]
                indep += [(n, k) for k in range(6) if not mask[k]]
            else:
                indep += [(n, k) for k in range(6)]
        indep = [x for x in indep if x not in self.fixed]
        col = {x: i for i, x in enumerate(indep)}
        r, c, v = [], [], []
        for n in range(nn):
            if n in self.ties:
                master, mask = self.ties[n]
                d = X[n] - X[master]
                A = np.eye(6)
                A[:3, 3:] = -skew(d)
                for k in range(6):
                    if mask[k]:
                        for j in range(6):
                            if A[k, j] != 0 and (master, j) in col:
                                r.append(6 * n + k)
                                c.append(col[(master, j)])
                                v.append(A[k, j])
                    elif (n, k) in col:
                        r.append(6 * n + k)
                        c.append(col[(n, k)])
                        v.append(1.0)
            else:
                for k in range(6):
                    if (n, k) in col:
                        r.append(6 * n + k)
                        c.append(col[(n, k)])
                        v.append(1.0)
        self.T = sp.csr_matrix((v, (r, c)), shape=(self.nfull, len(indep)))
        self.free = indep
        self.nfree = len(indep)

    def red(self, A):
        return (self.T.T @ A @ self.T).tocsr()

    # ---------------------------------------------------------------- prestress
    def prestress(self):
        """Static centrifugal solve per unit Om^2 -> beam axial forces -> Ksig1 (reduced)."""
        K = self.red(self.Kf)
        F = self.T.T @ self.F1f
        u = sla.spsolve(K.tocsc(), F)
        uf = self.T @ u
        self.u1 = uf
        rows, cols, vals = [], [], []
        self.N1 = []
        for a, b, L, R, T, EA, dofs, tag in self.elem:
            du = uf[6 * b:6 * b + 3] - uf[6 * a:6 * a + 3]
            N = EA / L * (R[0] @ du)
            self.N1.append(N)
            Kg = T.T @ beam_local_Kg(L, N) @ T
            rr, cc = np.meshgrid(dofs, dofs, indexing="ij")
            rows.append(rr.ravel())
            cols.append(cc.ravel())
            vals.append(Kg.ravel())
        self.Nbar1 = []
        for a, b, L, e, EA, dofs, tag in self.bar_el:
            N = EA / L * (e @ (uf[6 * b:6 * b + 3] - uf[6 * a:6 * a + 3]))
            self.Nbar1.append(N)
            P = np.eye(3) - np.outer(e, e)
            Kgb = N / L * np.block([[P, -P], [-P, P]])
            rr, cc = np.meshgrid(dofs, dofs, indexing="ij")
            rows.append(rr.ravel())
            cols.append(cc.ravel())
            vals.append(Kgb.ravel())
        Kg = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                           shape=(self.nfull, self.nfull)).tocsr()
        self.Ksig1 = self.red(Kg)
        self.K0 = K
        self.M = self.red(self.Mf)
        self.G1 = self.red(self.G1f)
        self.K2 = self.Ksig1 + self.red(self.Kl1f) + self.red(self.Ks1f)
        self.Kl1 = self.red(self.Kl1f)
        self.Ks1 = self.red(self.Ks1f)
        return uf

    def K(self, om):
        return (self.K0 + om * om * self.K2).tocsc()

    # ---------------------------------------------------------------- eigen
    def real_modes(self, om, n):
        """Lowest n modes of (K(om), M): rotating-frame modes without Coriolis (prestress and spin softening in).
        Small models are solved densely (also when M is singular, e.g. massless test beams)."""
        if self.nfree <= 1200:
            K = self.K(om).toarray()
            M = self.M.toarray()
            mu, V = la.eigh(0.5 * (M + M.T), 0.5 * (K + K.T))      # M x = mu K x, mu = 1 / w^2 (K must be PD)
            keep = mu > 1e-12 * mu.max()
            mu, V = mu[keep], V[:, keep]
            w2 = 1.0 / mu
            o = np.argsort(w2)[:n]
            return w2[o], V[:, o]
        # small negative shift: robust also when K has a rigid-body mode (free drive rotation)
        w2, V = sla.eigsh(self.K(om), k=n, M=self.M.tocsc(), sigma=-10.0, which="LM")
        o = np.argsort(w2)
        return w2[o], V[:, o]

    def basis(self, oms, n):
        """M-orthonormal Ritz basis from the lowest n modes at the speeds oms."""
        Q = np.hstack([self.real_modes(o, n)[1] for o in oms])
        Mq = Q.T @ (self.M @ Q)
        Kq = Q.T @ (self.K(oms[len(oms) // 2]) @ Q)
        w, Y = la.eigh(0.5 * (Kq + Kq.T), 0.5 * (Mq + Mq.T))
        Phi = Q @ Y
        self.Phi = Phi
        self.Kr0 = Phi.T @ (self.K0 @ Phi)
        self.Kr2 = Phi.T @ (self.K2 @ Phi)
        self.Gr1 = Phi.T @ (self.G1 @ Phi)
        self.Mr = Phi.T @ (self.M @ Phi)
        return Phi

    def solve_reduced(self, om, nkeep=None, vectors=True):
        """Gyroscopic eigen-solution in the reduced basis. Returns rotating-frame frequencies (rad/s, > 0) and,
        optionally, full-dof complex mode shapes (columns)."""
        n = self.Phi.shape[1]
        K = 0.5 * (self.Kr0 + om * om * self.Kr2)
        K = K + K.T
        G = om * 0.5 * (self.Gr1 - self.Gr1.T)
        Mi = np.eye(n)
        A = np.block([[np.zeros((n, n)), Mi], [-K, -G]])
        lam, Z = la.eig(A)
        keep = lam.imag > 1e-6
        lam, Z = lam[keep], Z[:, keep]
        o = np.argsort(lam.imag)
        lam, Z = lam[o], Z[:, o]
        w = lam.imag
        if nkeep:
            w, Z = w[:nkeep], Z[:, :nkeep]
        if not vectors:
            return w, None
        Y = Z[:n, :]
        return w, Y

    def full_shapes(self, Y):
        return self.T @ (self.Phi @ Y)

    def real_reduced(self, om):
        K = self.Kr0 + om * om * self.Kr2
        return la.eigvalsh(0.5 * (K + K.T))

    def solve_full(self, om, f_target_hz, n=40):
        """Gyroscopic eigenvalues of the FULL model near a frequency (sparse shift-invert on the first-order form).
        Used only to verify the reduced solution."""
        K = self.K(om)
        M = self.M.tocsc()
        G = (om * self.G1).tocsc()
        nf = K.shape[0]
        I = sp.identity(nf, format="csc")
        Z = sp.csc_matrix((nf, nf))
        A = sp.bmat([[Z, I], [-K, -G]], format="csc").astype(complex)
        B = sp.bmat([[I, Z], [Z, M]], format="csc").astype(complex)
        sigma = 1j * TAU * f_target_hz
        lu = sla.splu((A - sigma * B).tocsc())
        op = sla.LinearOperator(A.shape, matvec=lambda x: lu.solve(B @ x), dtype=complex)
        mu, V = sla.eigs(op, k=n, which="LM")
        lam = sigma + 1.0 / mu
        keep = lam.imag > 1e-6
        return np.sort(lam[keep].imag)
