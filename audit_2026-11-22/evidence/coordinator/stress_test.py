"""Does each 'fail' survive reasonable alternative assumptions? Own derivations, read-only."""
import sys, math, io, contextlib, importlib.util, pathlib
import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
ROOT = sys.argv[1]
sys.argv = [sys.argv[0], ROOT]
spec = importlib.util.spec_from_file_location("mc", HERE / "mech_check.py")
mc = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(mc)
pc = mc.pc
W = 2480 * math.pi / 30
R, a, L, c, N, az = mc.R, mc.a, mc.L, mc.c, mc.N, mc.az
KT = 60 / (2 * math.pi * 925)
G = 9.80665

print("=== A. motor / ESC / belt over every assumption (k_P method, no-load current, band)")
r3 = (2480 / 2284) ** 3
def drive(p, i0):
    tm = p / W / 5.5 / .95
    return tm / KT + i0, .5 / tm
for meth in "AB":
    for i0 in (1.0, 1.16):
        out = []
        for kp, f in ((1.15, .9194), (1.35, 1), (1.55, 1.0806)):
            p = ((178.79 + 31.16) * kp if meth == "A" else 178.79 * kp + 31.16) / .9 * r3 * f
            i, sf = drive(p, i0)
            out.append("P%4.0f I%5.1f (%4.1f%%) ESC%3.0f%% SF%4.2f" % (p, i, i / 41.4 * 100, i / 55 * 100, sf))
        print(meth, i0, " | ".join(out))

print("=== B. throttle: anchored on the maker's 80 % row (T7546: 24.9 V, 20.6 A, 14861 rpm)")
Vm, Im, nm = .8 * 24.9, 20.6 / .8, 14861.0
for nm_, P, I0 in (("report power", 343.4, 1.16), ("corrected A", 403.2, 1.16), ("corrected B", 387.7, 1.16)):
    i, _ = drive(P, I0)
    Reff = (Vm - nm / 925) / Im
    for lab, req in (("report model R .06", 13640 / 925 + i * .06), ("lower bound: dR .06 from the row", Vm + (13640 - nm) / 925 + .06 * (i - Im)),
                     ("R_eff from row", 13640 / 925 + i * Reff)):
        print("%-13s %-33s V=%.2f | throttle: end of pack %.0f %%, nominal 22.2 V %.0f %%, full 25.2 V %.0f %%" % (
            nm_, lab, req, req / (.95 * 21) * 100, req / (.95 * 22.2) * 100, req / (.95 * 25.2) * 100))

print("=== C. actuator against each kind of limit (kg cm)")
for lab, tau in (("report", .163), ("+aero, report masses", .346), ("as drawn", .571), ("as drawn + friction", .714), ("mean, no friction", .151), ("mean + friction", .286)):
    d = tau / (68 / 15 * .85) / .0980665
    h = tau / (68 / 15) * .85 / .0980665
    amp = .15 + d * (1.5 - .15) / 5.0
    print("%-22s drive %.2f hold %.2f | max-eff x%.2f (hold x%.2f) | gearbox 2.5 x%.2f | stall 5.0 x%.2f | %.2f A vs 0.375" % (
        lab, d, h, 1 / d, 1 / h, 2.5 / d, 5 / d, amp))

# ---------------------------------------------------------------- mass distributions
x = .5 * (1 - np.cos(np.linspace(0, np.pi, 5000)))
y = .75 * (.2969 * np.sqrt(x) - .1260 * x - .3516 * x**2 + .2843 * x**3 - .1015 * x**4)
ds = np.hypot(np.diff(x), np.diff(y)); xm, ym = (x[1:] + x[:-1]) / 2, (y[1:] + y[:-1]) / 2
skin = (((xm - .25) * ds).sum() / ds.sum() * c, (((xm - .25)**2 + ym**2) * ds).sum() / ds.sum() * c * c)
h = math.pi * (.004 / c)**2; An = mc.A - h
solid = (((mc.A * mc.xc - h * .25) / An - .25) * c, (mc.J - h * (.004 / c)**2 / 2) / An * c * c)
fr = 3.5 / 14.5
mix = tuple(fr * s + (1 - fr) * k for s, k in zip(solid, skin))
mb, ms, mcr = .05801 / 4, .03226 / 4, .01401 / 4
mend = .004 / 4 + .00863 / 8
PINS = (1.085e-3, 1.578e-3, 2.071e-3, 2.565e-3)
def body(dist, tip, blade=mb, spar=ms, crank=mcr):
    first = blade * dist[0] - crank * a / 2 - tip * a
    I = blade * dist[1] + .5 * spar * (.004**2 + .0032**2) + crank * a * a / 3 + tip * a * a
    return first, I

print("=== D. ballast: blade alone (as written) vs whole pitching assembly; T/W")
for dn, dist in (("uniform", solid), ("skin+foam", mix)):
    for lev in ("blade alone", "assembly"):
        for arm in (.0175, .0155):
            first = mb * dist[0] * 4 if lev == "blade alone" else sum(body(dist, p + mend)[0] for p in PINS)
            first -= 4 * .0003 * (mb + ms)      # tolerance used up
            b = max(first, 0) / arm * 1e3
            for base in (505.1, 519.9):
                m = base + b
                print("%-10s %-12s arm %.1f mm: ballast %5.1f g | base %.1f -> %.1f g T/W %.3f / %.3f" % (
                    dn, lev, arm * 1e3, b, base, m, 14.55 / (m * G) * 1000, 13.09 / (m * G) * 1000))

print("=== E. pre-set, limit speed, untrimmed offset (own pin-force curve; project's c and method)")
def Fpin(e, first, I, n=2290.0):
    w = n * math.pi / 30
    al = pc.chord_angle(az, e, L)
    th = (al - (az - np.pi / 2) + np.pi) % (2 * np.pi) - np.pi
    k = np.fft.rfftfreq(N, 1 / N)
    d2 = np.fft.irfft(-k * k * np.fft.rfft(th), N)
    M = I * w * w * d2 + first * w * w * R * np.cos(th)
    ch = np.array([np.cos(al), np.sin(al)]); C = np.array([R * np.cos(az), R * np.sin(az)]) + a * ch
    u = np.array([e - C[0], -C[1]]); u /= np.hypot(u[0], u[1])
    T = M / (a * (ch[0] * u[1] - ch[1] * u[0]))
    return float(np.hypot(*(4 * (-T * u).mean(axis=1))))
sets = {"project v19": body(solid, .00433 / 4, mb, .03913 / 4, .01245 / 4),
        "v21.1 uniform": body(solid, .0073 / 4 + mend), "v21.1 skin+foam": body(mix, .0073 / 4 + mend)}
E = np.linspace(8, 19.6, 59)
C0 = .04258
s = (2480 / 2290.0)**2
for nm_, (f, I) in sets.items():
    F = np.array([Fpin(e / 1e3, f, I) for e in E])
    for af in ((1.0,) if nm_ == "project v19" else (1.0, .969)):
        Ff = F * af
        FF = lambda e: np.interp(e, E, Ff)
        def eq(es, cc, n=2480):
            e = es
            for _ in range(300):
                e = min(es + cc * FF(e) * (n / 2290)**2, 19.6)
            return e
        def fold(es, cc):
            ee = np.linspace(es + 1e-3, 19.6, 6000)
            return 2290 * math.sqrt(((ee - es) / (cc * FF(ee))).max())
        pre = 14 - C0 * FF(14) * s
        pres = {k: 14 - C0 * k * FF(14) * s for k in (.75, 1.0, 1.25)}
        print("%-16s aero x%.3f F2480=%.1f N preset %.2f" % (nm_, af, FF(14) * s, pre))
        print("    left at 12.42: e_eff -25/0/+25%% = %.2f / %.2f / %.2f | limit nominal %.0f, +25%% %.0f" % (
            eq(12.42, .75 * C0), eq(12.42, C0), eq(12.42, 1.25 * C0), fold(12.42, C0), fold(12.42, 1.25 * C0)))
        print("    re-set at nominal: limit +25%% %.0f | trimmed at actual +25%% (set %.2f): limit %.0f | -25%% untrimmed e=%.2f" % (
            fold(pre, 1.25 * C0), pres[1.25], fold(pres[1.25], 1.25 * C0), eq(pre, .75 * C0)))

print("=== F. rods, bushings (per-azimuth statics, CFD forces and moments)")
d = pathlib.Path(ROOT) / "cfd/results/cyclo2d_og_prod"
w0 = 239.1799206933029; T0 = 2 * math.pi / w0
Fa = np.zeros((2, N))
for j in range(4):
    b = pc.load(d, f"forces_blade{j+1}")
    for r in (10, 11):
        tt = r * T0 + ((j * np.pi / 2 + az) % (2 * np.pi)) / w0
        psi = (j * np.pi / 2 - w0 * (tt - T0)) % (2 * np.pi)
        o = np.argsort(psi)
        for q in range(2):
            v = np.interp(np.minimum(tt, b[-1, 0]), b[:, 0], b[:, q + 1]) * 250
            Fa[q] += np.interp(az, psi[o], v[o], period=2 * np.pi) / 8
k = np.fft.rfftfreq(N, 1 / N)
def dd(y):
    return np.fft.irfft(-k * k * np.fft.rfft(y, axis=-1), N, axis=-1)
th, d1, d2 = mc.theta, mc.d1, mc.d2
ch = np.array([np.cos(mc.alpha), np.sin(mc.alpha)]); P = np.array([R * np.cos(az), R * np.sin(az)])
u = np.array([.014 - (P + a * ch)[0], -(P + a * ch)[1]]); u /= np.hypot(u[0], u[1])
arm = a * (ch[0] * u[1] - ch[1] * u[0]); td = np.abs(W * d1)
scale = (2480 / 2284)**2
for dn, dist in (("uniform", solid), ("skin+foam", mix)):
    for an, af in (("no aero", 0.0), ("CFD", .95)):
        comp, pvl, pvu = [], [], []
        for j, pin in enumerate(PINS):
            first, I = body(dist, pin + mend)
            M = I * W * W * d2 + first * W * W * R * np.cos(th) - af * mc.harmonic_filter(mc.Mcfd, 12) * scale
            T = M / arm; comp.append(-T.min())
            zr = -24.75 - 5 * j
            items = [(-mb * W * W * dd(P - dist[0] * ch), 129.0), (-ms * W * W * dd(P), 124.25),
                     (-mcr * W * W * dd(P + a / 2 * ch), -17.25), (-pin * W * W * dd(P + a * ch), (zr - 1.25 - 15) / 2),
                     (-mend * W * W * dd(P + a * ch), zr), (T * u, zr), (af * Fa * scale, 129.0)]
            zl, zu = -4.0, 262.0
            Fl = sum(f * (zu - z) for f, z in items) / (zu - zl)
            Fu = sum(f for f, _ in items) - Fl
            for lst, f in ((pvl, Fl), (pvu, Fu)):
                lst.append(float(np.mean(np.hypot(f[0], f[1]) / 64.0 * td * .004)))
        print("%-10s %-8s rod compression %s N | p.v lower %s upper %s (dry .34, greased .68)" % (
            dn, an, np.round(comp, 1), np.round(pvl, 2), np.round(pvu, 2)))
Iy = 6 * 1.5**3 / 12
for E_, El in ((50000, "QI 50 GPa"), (60000, "woven 60"), (110000, "report 110")):
    for K in (1.0, .7):
        Pc = math.pi**2 * E_ * Iy / (K * 115.08)**2
        print("rod %-11s K=%.1f Pcr %.1f N | SF at 46.7 N %.2f | at 25 N %.2f | at 40 N %.2f | at 50 N %.2f" % (El, K, Pc, Pc / 46.7, Pc / 25, Pc / 40, Pc / 50))

print("=== G. speeds: what each thrust need and each drive rule allows")
for lab, m, T in (("central, 505.1", 505.1, 14.55), ("central, 519.9", 519.9, 14.55), ("low, 505.1", 505.1, 13.09), ("low, 519.9", 519.9, 13.09)):
    print("T/W 2.5 needs %-16s %4.0f rpm" % (lab, 2480 * math.sqrt(2.5 * m * G / 1000 / T)))
for lab, lim, val in (("motor 60 %", .6 * 41.4, 29.95), ("motor 80 % high edge", .8 * 41.4, 36.87), ("ESC 50 %", 27.5, 29.95)):
    print("%-22s allows up to %4.0f rpm" % (lab, 2480 * math.sqrt((lim - 1.16) / (val - 1.16))))
