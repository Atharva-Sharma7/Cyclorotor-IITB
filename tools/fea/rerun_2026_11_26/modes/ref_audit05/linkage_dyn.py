"""A05: linearised four-bar linkage (pitch inertia, rod inertia, CG offset) as a time-periodic addition to the rotor model,
in the rotating frame, plus a Floquet solver.  Units mm, N, t, s.

For each linkage the cage feels, in world axes, the force  -[g P + S (a'' n - a'^2 c)]  with P = I a'' + S n.aP
(a = absolute crank angle, g = da/dxP from |C - E| = L).  It is linearised about the periodic orbit."""
import math

import numpy as np

import linkage as lk

J2 = np.array([[0.0, -1.0], [1.0, 0.0]])
TAU = 2 * math.pi


def blade_terms(body, rod, psi0, om, nt, e=14.0):
    """M, C, K (nt x 2 x 2) vs time t = k T / nt in rotating axes, and the orbit force on the cage (world)."""
    Om = abs(om)
    T = TAU / Om
    a, L = lk.A * 1e3, lk.L * 1e3
    N = nt
    k = lk.kin(e * 1e-3, N)
    sh = int(round((-psi0) / TAU * N)) % N                   # phase phi = -azimuth = Omega t - psi0
    pick = lambda x: np.roll(np.asarray(x), -sh, axis=-1)
    P = pick(k["P"]) * 1e3
    D = pick(k["D"]) * 1e3
    c = pick(k["c"])
    n = np.array([-c[1], c[0]])
    ald = Om * (pick(k["dth"]) - 1)
    aldd = Om * Om * pick(k["d2th"])
    bd = Om * (pick(k["dbp"]) - 1)
    bdd = Om * Om * pick(k["d2bp"])
    aP = -Om * Om * P
    Dn = (D * n).sum(0)
    g = -D / (a * Dn)
    Dc = (D * c).sum(0)
    Jc = np.eye(2)[:, :, None] + a * np.einsum("it,jt->ijt", n, g)
    H = -(np.einsum("kit,kjt->ijt", Jc, Jc) - a * Dc * np.einsum("it,jt->ijt", g, g)) / (a * Dn)
    w = np.array([-D[1], D[0]]) / L ** 2
    h = np.einsum("kit,kt->it", Jc, w)
    x, y = D
    Hb = np.array([[2 * x * y, y * y - x * x], [y * y - x * x, -2 * x * y]]) / L ** 4
    HB = a * (w * n).sum(0) * H - a * (w * c).sum(0) * np.einsum("it,jt->ijt", g, g) + np.einsum("kit,klt,ljt->ijt", Jc, Hb, Jc)
    m, S, I = body
    S, I = S * 1.0, I * 1e3                                  # kg m -> t mm ; kg m2 -> t mm2
    mr, Sr, Ir = rod
    Ir = Ir * 1e3
    M, C, K, F = np.zeros((N, 2, 2)), np.zeros((N, 2, 2)), np.zeros((N, 2, 2)), np.zeros((N, 2))
    for (g_, H_, I_, S_, add, adot) in ((g, H, I, S, aldd, ald), (h, HB, Ir, 0.0, bdd, bd)):
        gd = lk.ddt(g_, Om)
        gdd = lk.ddt(g_, Om, 2)
        o = lambda p, q: np.einsum("it,jt->tij", p, q)
        P0 = I_ * add + S_ * (n * aP).sum(0)
        v = I_ * g_ + S_ * n
        M += I_ * o(g_, g_) + S_ * (o(g_, n) + o(n, g_))
        C += 2 * o(v, gd) - 2 * S_ * o(adot * c, g_)
        K += (o(v, gdd) + np.moveaxis(P0 * H_, 2, 0) - S_ * o((c * aP).sum(0) * g_, g_) - S_ * o(add * c, g_)
              - 2 * S_ * o(adot * c, gd) - S_ * o(adot * adot * n, g_))
        F += -(g_ * P0 + S_ * (add * n - adot * adot * c)).T
    return M, C, K, F, T


def rotor_terms(bodies, psis, om, nt, e=14.0):
    ang = om * np.arange(nt) * (TAU / abs(om)) / nt
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]).transpose(2, 0, 1)
    Rt = R.transpose(0, 2, 1)
    out = []
    Kw_mean, Fw_mean = np.zeros((2, 2)), np.zeros(2)
    for (body, rod), p in zip(bodies, psis):
        M, C, K, F, T = blade_terms(body, rod, p, om, nt, e)
        Mr, Cr, Kr = Rt @ M @ R, Rt @ C @ R, Rt @ K @ R
        out.append((Mr, Cr + 2 * om * Mr @ J2, Kr + om * Cr @ J2 - om * om * Mr))
        Kw_mean += K.mean(0)
        Fw_mean += F.mean(0)
    return out, Kw_mean, Fw_mean


def floquet(w2, cc, Phi, terms, om, nstep=360):
    """Phi: list (one per blade) of 2 x nmode pivot-displacement rows.  terms sampled at 2 nstep points per revolution."""
    nm = len(w2)
    T = TAU / abs(om)
    h = T / nstep
    nt = 2 * nstep
    M = np.broadcast_to(np.eye(nm), (nt, nm, nm)).copy()
    C = np.broadcast_to(cc, (nt, nm, nm)).copy()
    K = np.broadcast_to(np.diag(w2), (nt, nm, nm)).copy()
    for P, (Mr, Cr, Kr) in zip(Phi, terms):
        M += P.T @ Mr @ P
        C += P.T @ Cr @ P
        K += P.T @ Kr @ P
    Mi = np.linalg.inv(M)
    A = np.zeros((nt, 2 * nm, 2 * nm))
    A[:, :nm, nm:] = np.eye(nm)
    A[:, nm:, :nm] = -Mi @ K
    A[:, nm:, nm:] = -Mi @ C
    Y = np.eye(2 * nm)
    hist = np.empty((nstep, nm, 2 * nm))
    for s in range(nstep):
        hist[s] = Y[:nm]
        a0, a1, a2 = A[2 * s], A[2 * s + 1], A[(2 * s + 2) % nt]
        k1 = a0 @ Y
        k2 = a1 @ (Y + h / 2 * k1)
        k3 = a1 @ (Y + h / 2 * k2)
        k4 = a2 @ (Y + h * k3)
        Y = Y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    lam, V = np.linalg.eig(Y)
    mu = np.log(lam.astype(complex)) / T
    t = np.arange(nstep) * h
    Q = np.einsum("snj,jm->smn", hist, V).transpose(0, 2, 1) * np.exp(-mu * t[:, None])[:, None, :]
    return mu, Q, t                                          # Q[s, mode of the basis, exponent] periodic


def spectrum_mode(mu, Q, om, q_rows, world):
    """For a probe q_rows (k x nm, rotating axes; world=True rotates it into the stationary frame) return per exponent
    (frequency of the strongest line, its amplitude relative to the modal amplitude, share of that line)."""
    ns = len(Q)
    x = np.einsum("kn,snj->skj", q_rows, Q)
    if world:
        ang = om * np.arange(ns) * (TAU / abs(om)) / ns
        c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
        x = np.stack([c * x[:, 0] - s * x[:, 1], s * x[:, 0] + c * x[:, 1]], 1)
    X = np.fft.fft(x, axis=0) / ns
    k = np.fft.fftfreq(ns, 1.0 / ns)
    P = (abs(X) ** 2).sum(1)
    i = np.argmax(P, axis=0)
    fr = abs(mu.imag / TAU + k[i] * abs(om) / TAU)
    nrm = np.sqrt((abs(Q) ** 2).sum(1).mean(0))
    return fr, np.sqrt(P[i, np.arange(P.shape[1])]) / nrm, P[i, np.arange(P.shape[1])] / P.sum(0)


def blade_terms_span(body, parts, rod, psi0, om, nt, e=14.0):
    """As blade_terms, but the CG coupling acts where each part really is.
    Degrees of freedom X = [x_r, x_1 .. x_k] (2 each): x_r = pivot axis in the rod plane (constraint, pitch torque),
    x_k = pivot displacement at part k with first moment parts[k] (sum(parts) = body's S)."""
    m, S, I = body
    assert abs(sum(parts) - S) < 1e-12
    M0, C0, K0, F, T = blade_terms((m, 0.0, I), rod, psi0, om, nt, e)
    Om = abs(om)
    k = lk.kin(e * 1e-3, nt)
    sh = int(round((-psi0) / TAU * nt)) % nt
    pick = lambda x: np.roll(np.asarray(x), -sh, axis=-1)
    a = lk.A * 1e3
    D, c = pick(k["D"]) * 1e3, pick(k["c"])
    aP = -Om * Om * pick(k["P"]) * 1e3
    n = np.array([-c[1], c[0]])
    ald, aldd = Om * (pick(k["dth"]) - 1), Om * Om * pick(k["d2th"])
    Dn, Dc = (D * n).sum(0), (D * c).sum(0)
    g = -D / (a * Dn)
    gd, gdd = lk.ddt(g, Om), lk.ddt(g, Om, 2)
    Jc = np.eye(2)[:, :, None] + a * np.einsum("it,jt->ijt", n, g)
    H = -(np.einsum("kit,kjt->ijt", Jc, Jc) - a * Dc * np.einsum("it,jt->ijt", g, g)) / (a * Dn)
    o = lambda p, q: np.einsum("it,jt->tij", p, q)
    nd = 2 + 2 * len(parts)
    M, C, K = np.zeros((nt, nd, nd)), np.zeros((nt, nd, nd)), np.zeros((nt, nd, nd))
    M[:, :2, :2], C[:, :2, :2] = M0, C0
    K[:, :2, :2] = K0 + np.moveaxis((S * (n * aP).sum(0)) * H, 2, 0) - S * o((c * aP).sum(0) * g, g)
    for i, s in enumerate(parts):
        z = slice(2 + 2 * i, 4 + 2 * i)
        M[:, :2, z] += s * o(g, n)
        M[:, z, :2] += s * o(n, g)
        C[:, z, :2] += 2 * s * o(n, gd) - 2 * s * o(ald * c, g)
        K[:, z, :2] += s * (o(n, gdd) - o(aldd * c, g) - 2 * o(ald * c, gd) - o(ald * ald * n, g))
    return M, C, K, T


def rotor_terms_span(bodies, parts, psis, om, nt, e=14.0):
    ang = om * np.arange(nt) * (TAU / abs(om)) / nt
    nd = 2 + 2 * len(parts[0])
    R = np.zeros((nt, nd, nd))
    J = np.zeros((nd, nd))
    for i in range(0, nd, 2):
        R[:, i, i] = R[:, i + 1, i + 1] = np.cos(ang)
        R[:, i, i + 1], R[:, i + 1, i] = -np.sin(ang), np.sin(ang)
        J[i:i + 2, i:i + 2] = J2
    Rt = R.transpose(0, 2, 1)
    out = []
    for (body, rod), pp, p in zip(bodies, parts, psis):
        M, C, K, T = blade_terms_span(body, pp, rod, p, om, nt, e)
        Mr, Cr, Kr = Rt @ M @ R, Rt @ C @ R, Rt @ K @ R
        out.append((Mr, Cr + 2 * om * Mr @ J, Kr + om * Cr @ J - om * om * Mr))
    return out
