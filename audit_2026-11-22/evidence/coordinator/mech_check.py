"""Coordinator's independent linkage / turntable torque check (read-only, no project imports).

Moment balance of one pitching assembly about its moving pivot (rotor speed constant):
    M_rod = I * theta_dd + m * x_cg * w^2 * R * cos(theta) - M_aero
Rod = two-force member. Turntable torque = E x (sum of rod forces on the pin).
M_aero comes from the CFD blade force files, moved from the fixed CofR to the pivot.
Usage: python -I mech_check.py <repo root>
"""
import sys, re, math
from pathlib import Path
import numpy as np
import power_check_core as pc

ROOT = Path(sys.argv[1])
R, a, e, L, c = 0.110, 0.025, 0.014, 0.11508, 0.070
N = 720
az = np.arange(N) * 2 * np.pi / N
alpha = pc.chord_angle(az, e, L)
theta = (alpha - (az - np.pi / 2) + np.pi) % (2 * np.pi) - np.pi
F = np.fft.rfft(theta)
k = np.fft.rfftfreq(N, 1 / N)
d1 = np.fft.irfft(1j * k * F, N)
d2 = np.fft.irfft(-k * k * F, N)
print("pitch max/min %.3f %.3f deg  mean %.3f  amp1 %.3f" % (
    np.degrees(theta.max()), np.degrees(theta.min()), np.degrees(theta.mean()), np.degrees(abs(F[1]) * 2 / N)))


def section():
    x = 0.5 * (1 - np.cos(np.linspace(0, np.pi, 4000)))
    y = 0.75 * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1015 * x**4)
    A = np.trapezoid(2 * y, x)
    xc = np.trapezoid(2 * y * x, x) / A
    J = np.trapezoid(2 * y * (x - 0.25) ** 2 + 2 * y**3 / 3, x)
    return A, xc, J


A, xc, J = section()


def assembly(mb, ms, mc, mtip, ro, ri):
    hole = math.pi * (ro / c) ** 2
    An = A - hole
    xn = (A * xc - hole * 0.25) / An
    Jn = J - hole * (ro / c) ** 2 / 2
    first = mb * (xn - 0.25) * c - mc * a / 2 - mtip * a
    m = mb + ms + mc + mtip
    I = mb * Jn / An * c * c + 0.5 * ms * (ro**2 + ri**2) + mc * a * a / 3 + mtip * a * a
    return m, first, I


def cfd_moment(case, nrev=2):
    d = ROOT / "cfd" / "results" / case
    m = pc.meta(d)
    w, T = float(m["omega"]), float(m["period"])
    scale = 0.25 / float(m["span"])
    Tr = float(m.get("ramp_revs", 0)) * T
    grid_M = np.zeros(N)
    n_used = 0
    for j in range(4):
        b = pc.load(d, f"forces_blade{j+1}")
        t = b[:, 0]
        n = round(t[-1] / T)
        # rotor angle after the ramp
        C = np.array([math.cos(j * math.pi / 2), math.sin(j * math.pi / 2)]) * R
        for r in range(n - nrev, n):
            tt = r * T + (j * np.pi / 2 + (np.arange(N) * 2 * np.pi / N)) % (2 * np.pi) / w
            psi = j * np.pi / 2 - (0.5 * w * Tr + w * (tt - Tr))
            Fx, Fy, Mc = [np.interp(np.minimum(tt, t[-1]), t, b[:, q]) * scale for q in (1, 2, 3)]
            Px, Py = R * np.cos(psi), R * np.sin(psi)
            Mp = Mc + (C[0] - Px) * Fy - (C[1] - Py) * Fx
            order = np.argsort(psi % (2 * np.pi))
            grid_M += np.interp(az, (psi % (2 * np.pi))[order], Mp[order], period=2 * np.pi)
            n_used += 1
    return grid_M / n_used, w


Mcfd, wref = cfd_moment("cyclo2d_og_prod")
print("CFD M_p at pivot: mean %.4f  max %.4f  min %.4f N m ; -<Mp thdot>*4 = %.2f W" % (
    Mcfd.mean(), Mcfd.max(), Mcfd.min(), -4 * np.mean(Mcfd * (-wref * d1))))


def harmonic_filter(y, kmax):
    G = np.fft.rfft(y)
    G[kmax + 1:] = 0
    return np.fft.irfft(G, len(y))


def loads(m, first, I, Ma, rpm):
    w = rpm * math.pi / 30
    Mrod = I * w * w * d2 + first * w * w * R * np.cos(theta) - Ma
    ch = np.array([np.cos(alpha), np.sin(alpha)])
    C = np.array([R * np.cos(az), R * np.sin(az)]) + a * ch
    u = np.array([e - C[0], -C[1]])
    u /= np.hypot(u[0], u[1])
    Tr = Mrod / (a * (ch[0] * u[1] - ch[1] * u[0]))
    f = -Tr * u
    fp = sum(np.roll(f, -j * N // 4, axis=1) for j in range(4))
    tau = e * fp[1]
    return dict(Mmax=np.abs(Mrod).max(), Tten=Tr.max(), Tcomp=-Tr.min(), Fmean=np.hypot(*fp.mean(axis=1)),
                Fpk=np.hypot(fp[0], fp[1]).max(), tmean=tau.mean(), tpk=np.abs(tau).max(),
                trms=math.sqrt(np.mean(tau**2)))


sets = {
    "v18 masses (vectoring.V18)": assembly(0.0652 / 4, 0.03913 / 4, 0.01245 / 4, 0.00433 / 4, 0.004, 0.003),
    "v19 blade 14.5 g, v18 rest": assembly(0.05801 / 4, 0.03913 / 4, 0.01245 / 4, 0.00433 / 4, 0.004, 0.003),
    "v21.1 CSV, crank+pin": assembly(0.05801 / 4, 0.03226 / 4, 0.01401 / 4, 0.00730 / 4, 0.004, 0.0032),
    "v21.1 CSV, + eye brg + half rod": assembly(0.05801 / 4, 0.03226 / 4, 0.01401 / 4,
                                               0.00730 / 4 + 0.004 / 4 + 0.00863 / 8, 0.004, 0.0032),
}
m, f, I = sets["v21.1 CSV, + eye brg + half rod"]
sets["v21.1, perfectly balanced"] = (m, 0.0, I)
hdr = "%-34s %7s | %6s %6s %6s %7s %7s | %8s %8s %8s"
for rpm in (2290, 2480, 2505):
    print("\n### rpm", rpm)
    print(hdr % ("inertia set / aero", "gmm", "Mpk", "Tten", "Tcomp", "Fpin", "Fpk", "tau_mean", "tau_pk", "tau_rms"))
    s = (rpm / 2284) ** 2
    for nm, (m, f, I) in sets.items():
        for lab, Ma in (("none", 0 * Mcfd), ("cfd h<=8", harmonic_filter(Mcfd, 8) * s), ("cfd h<=20", harmonic_filter(Mcfd, 20) * s)):
            r = loads(m, f, I, Ma, rpm)
            print("%-25.25s %-8s %7.1f | %6.3f %6.1f %6.1f %7.2f %7.2f | %8.4f %8.4f %8.4f" % (
                nm, lab, f * 1e6, r["Mmax"], r["Tten"], r["Tcomp"], r["Fmean"], r["Fpk"], r["tmean"], r["tpk"], r["trms"]))
