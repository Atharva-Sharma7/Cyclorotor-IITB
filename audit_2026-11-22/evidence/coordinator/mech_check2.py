"""Reconcile the turntable-torque estimates: blade mass distribution and unequal crank pins.

Own derivation, no project imports.  Turntable torque by virtual work:
    tau = sum_j  M_rod_j * d(theta_j)/d(eps)          (rotor angle fixed)
which for this linkage equals E x F_pin.
Usage: python mech_check2.py <repo root>
"""
import sys, math
import numpy as np

sys.argv = [sys.argv[0], sys.argv[1]]
import importlib.util, pathlib, io, contextlib

spec = importlib.util.spec_from_file_location("mc", pathlib.Path(__file__).with_name("mech_check.py"))
mc = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(mc)

c, a, R, N = mc.c, mc.a, mc.R, mc.N
x = 0.5 * (1 - np.cos(np.linspace(0, np.pi, 6000)))
y = 0.75 * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x**2 + 0.2843 * x**3 - 0.1015 * x**4)
ds = np.hypot(np.diff(x), np.diff(y))
xm, ym = (x[1:] + x[:-1]) / 2, (y[1:] + y[:-1]) / 2
skin = (float(((xm - 0.25) * ds).sum() / ds.sum() * c), float((((xm - 0.25) ** 2 + ym**2) * ds).sum() / ds.sum() * c * c))
hole = math.pi * (0.004 / c) ** 2
An = mc.A - hole
solid = (((mc.A * mc.xc - hole * 0.25) / An - 0.25) * c, (mc.J - hole * (0.004 / c) ** 2 / 2) / An * c * c)
print("uniform solid: x_cg %.2f mm  k %.2f mm" % (solid[0] * 1e3, math.sqrt(solid[1]) * 1e3))
print("skin only    : x_cg %.2f mm  k %.2f mm" % (skin[0] * 1e3, math.sqrt(skin[1]) * 1e3))
fr = 3.5 / 14.5025          # foam share if the core is 31 kg/m3 x 113 cm3
mix = tuple(fr * s + (1 - fr) * k for s, k in zip(solid, skin))

PINS_UNEQ = (1.085e-3, 1.578e-3, 2.071e-3, 2.565e-3)
PINS_EQ = (0.0073 / 4,) * 4
ms, mcr, mb = 0.03226 / 4, 0.01401 / 4, 0.05801 / 4
mend = 0.004 / 4 + 0.00863 / 8
ch = np.array([np.cos(mc.alpha), np.sin(mc.alpha)])
C = np.array([R * np.cos(mc.az), R * np.sin(mc.az)]) + a * ch
u = np.array([mc.e - C[0], -C[1]])
u /= np.hypot(u[0], u[1])
arm = a * (ch[0] * u[1] - ch[1] * u[0])


def run(dist, pins, rpm, aero, balance=False):
    w = rpm * math.pi / 30
    out, mass_add = [], 0.0
    for pin in pins:
        tip = pin + mend
        I = mb * dist[1] + 0.5 * ms * (0.004**2 + 0.0032**2) + mcr * a * a / 3 + tip * a * a
        first = mb * dist[0] - mcr * a / 2 - tip * a
        if balance:
            m_b = mb * dist[0] / 0.016
            first -= m_b * 0.016
            I += m_b * 0.016**2
            mass_add += m_b
        Mr = I * w * w * mc.d2 + first * w * w * R * np.cos(mc.theta) - aero * mc.harmonic_filter(mc.Mcfd, 12) * (rpm / 2284.0) ** 2
        out.append((-Mr / arm * u, Mr / arm))
    fp = sum(np.roll(f, -j * N // 4, axis=1) for j, (f, _) in enumerate(out))
    tau = mc.e * fp[1]
    T = np.array([t for _, t in out])
    G = np.abs(np.fft.rfft(tau)) * 2 / N
    return np.abs(tau).max(), tau.mean(), np.sqrt(np.mean(tau**2)), G[1], G[4], np.hypot(*fp.mean(axis=1)), np.hypot(fp[0], fp[1]).max(), T.max(), -T.min(), mass_add


print("%-34s %6s %7s %6s %6s %6s | %5s %5s | %5s %5s | %6s %7s %6s" % (
    "case at 2480 rpm", "tau_pk", "mean", "rms", "1P", "4P", "Fmean", "Fpk", "Tten", "Tcmp", "kg.cm", "margin", "bal g"))
for dn, dist in (("uniform", solid), ("skin+foam", mix)):
    for pn, pins in (("equal pins", PINS_EQ), ("as drawn pins", PINS_UNEQ)):
        for an, aero in (("no aero", 0.0), ("CFD x0.95", 0.95)):
            for bal in ((False, True) if pn == "equal pins" and aero else (False,)):
                r = run(dist, pins, 2480, aero, bal)
                k = r[0] / (68 / 15 * 0.85) / 0.0980665
                print("%-34s %6.3f %7.3f %6.3f %6.3f %6.3f | %5.1f %5.1f | %5.1f %5.1f | %6.3f %6.2fx %6.1f" % (
                    f"{dn}, {pn}, {an}{', balanced' if bal else ''}", r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], k, 1.0 / k, r[9] * 1e3))
