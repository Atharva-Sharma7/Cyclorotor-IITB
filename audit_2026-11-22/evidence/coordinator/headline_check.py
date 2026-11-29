"""Coordinator's independent arithmetic on the printed headline numbers.

Every input is either a number printed in the report or a constant whose origin is in the comment.
No project code or JSON is read.  Prints PRINTED vs RECOMPUTED.
"""
import math

G = 9.80665
PI = math.pi
rows = []


def chk(page, name, printed, value, tol, note=""):
    ok = "ok  " if printed is not None and abs(value - printed) <= tol else ("DIFF" if printed is not None else "info")
    rows.append((ok, page, name, printed, value, note))


n0, n = 2284.0, 2480.0
r = n / n0
w = n * PI / 30
T2, P2 = 13.01, 178.8              # p17, 2D
kT = (0.90, 0.95, 1.00)
kP = (1.55, 1.35, 1.15)
UT, UP = 0.0502178, 0.0805940      # p6: +/-5 % and +/-8.1 %
kc = 0.99892                       # p48 coupling factor
m = 505.1

Tc = T2 * kT[1] * r**2 * kc
Tl = T2 * kT[0] * (1 - UT) * r**2 * kc
Th = T2 * kT[2] * (1 + UT) * r**2 * 0.99979
chk(5, "thrust central N", 14.6, Tc, 0.005, "rule: round thrust down")
chk(5, "thrust low edge N", 13.09, Tl, 0.01)
chk(5, "thrust high edge N", 16.10, Th, 0.01)
chk(5, "margin over 10 N, central %", 45.5, (14.55 / 10 - 1) * 100, 0.05)
chk(38, "margin over 10 N, central % (p38)", 46, (14.55 / 10 - 1) * 100, 0.05)
chk(38, "margin over 10 N, low % (p38)", 31, (13.09 / 10 - 1) * 100, 0.05)
chk(5, "margin over 10 N, low %", 30.8, (13.09 / 10 - 1) * 100, 0.05)
chk(5, "T/W central", 2.937, 14.55 / (m / 1000 * G), 0.001)
chk(5, "T/W central from the printed 14.6 N", 2.937, 14.6 / (m / 1000 * G), 0.001)
chk(5, "T/W low", 2.642, 13.09 / (m / 1000 * G), 0.001)
chk(5, "mass limit at 2.625", 508.5, 13.09 / (2.625 * G) * 1000, 0.05)
chk(49, "headroom to 2.625 g (p49)", 3.3, 13.09 / (2.625 * G) * 1000 - m, 0.05)
chk(40, "BT-2 hard gate 513 g: low-edge T/W", 2.625, 13.09 / (0.513 * G), 0.001)

m2 = m + 32.6
chk(6, "fallback V3115 mass g", 534, m2, 0.5)
chk(6, "fallback V3115 low-edge T/W", 2.52, 13.09 / (m2 / 1000 * G), 0.005)
chk(6, "fallback V3115 rated T/W", 2.80, 14.55 / (m2 / 1000 * G), 0.005)
ncap = n * math.sqrt(2.5 * m / 1000 * G / 13.09)
chk(6, "fallback speed cap rpm (n^2)", 2400, ncap, 5)
chk(6, "low-edge T/W at 2400 rpm", 2.5, 13.09 * (2400 / n) ** 2 / (m / 1000 * G), 0.002)
chk(9, "Stage 2 T/W from 14.6 N", 2.937, 14.6 / (m / 1000 * G), 0.001)
chk(31, "T/W with 78.6 g motor", 2.922, 14.55 / ((m + 2.6) / 1000 * G), 0.001)
chk(31, "low T/W with 78.6 g motor", 2.629, 13.09 / ((m + 2.6) / 1000 * G), 0.001)

# thresholds of the thrust argument
k25 = 2.5 * m / 1000 * G / (T2 * (1 - UT) * r**2 * kc)
k2625 = 2.625 * m / 1000 * G / (T2 * (1 - UT) * r**2 * kc)
chk(16, "k_T at which low-edge T/W = 2.5", None, k25, 0, "with -5 % U_num")
chk(16, "k_T at which low-edge T/W = 2.625", None, k2625, 0, "with -5 % U_num")

# powertrain
KT = 60 / (2 * PI * 925)
ETA_B = 0.95
TAU_LIM = 0.500


def drive(Psh, rpm=n, label=""):
    q = Psh / (rpm * PI / 30)
    tm = q / 5.5 / ETA_B
    I = tm / KT + 1.0
    return dict(Psh=Psh, Q=q, Tm=tm, I=I, pct=I / 41.4 * 100, esc=I / 55 * 100, SF=TAU_LIM / tm,
                Pel=Psh / 0.95 / 0.80, mot_ok=(0.8 * 41.4 - I) / (0.8 * 41.4) * 100)


old = [P2 * kP[1] / 0.9 * r**3, P2 * kP[0] / 0.9 * r**3 * (1 + UP), P2 * kP[2] / 0.9 * r**3 * (1 - UP)]
d = drive(old[0]); de = drive(old[1])
chk(5, "shaft power W (as defined)", 343.4, old[0], 0.3)
chk(5, "electrical W", 451.8, d["Pel"], 0.5)
chk(32, "motor current A", 25.6, d["I"], 0.05)
chk(31, "ESC % design", 47, d["esc"], 0.5)
chk(5, "belt SF design", 1.97, d["SF"], 0.01)
chk(39, "belt SF design (p39)", 1.96, d["SF"], 0.005)
chk(44, "belt SF high edge (p44)", 1.57, de["SF"], 0.005)
chk(31, "motor rpm", 13640, n * 5.5, 0.5)
chk(44, "motor rpm (p44)", 13695, n * 5.5, 0.5)
chk(5, "throttle margin % of limit", 4.1, (85 - 81.6) / 85 * 100, 0.06)
chk(32, "throttle margin % (p32)", 3.6, (85 - 81.6) / 85 * 100, 0.06)
chk(5, "ESC margin %, normalised to limit", 7.8, (50 - d["esc"]) / 50 * 100, 0.06)
chk(5, "motor edge margin, normalised to limit", 5.2, de["mot_ok"], 0.06)

# bearings: are L10 and s0 from one load?
C, C0 = 4030.0, 2320.0
P_l10 = C / (10050 * 60 * n / 1e6) ** (1 / 3)
P_s0 = C0 / 5.01
chk(5, "bearing load implied by L10 N", None, P_l10, 0)
chk(5, "bearing load implied by s0 N", None, P_s0, 0)
chk(5, "L10 at the load implied by s0", 10050, (C / P_s0) ** 3 * 1e6 / (60 * n), 50)

# actuator as printed
ratio = 68 / 15
kgcm = lambda x: x / (G / 100)
chk(25, "gearmotor demand kg cm from 0.163 N m", 0.432, kgcm(0.163 / (ratio * 0.85)), 0.002)
chk(21, "actuator margin", 2.1, 0.944 / kgcm(0.163 / (ratio * 0.85)), 0.05)

# kinetics
chk(9, "blade accel g at 2480", 756, w * w * 0.110 / G, 1)
chk(26, "chord Re", 1.2e5, 2284 * PI / 30 * 0.110 * 0.070 / 1.5e-5, 5e3)

print("%-5s %4s %-48s %12s %14s  %s" % ("", "page", "quantity", "printed", "recomputed", "note"))
for ok, p, nm, pr, v, note in rows:
    print("%-5s %4d %-48s %12s %14.4f  %s" % (ok, p, nm, "-" if pr is None else pr, v, note))

print("\n=== propagation of a corrected 2D input power (pitching work added) ===")
for P2new, lab in ((209.86, "2284 rpm, my integral"),):
    dP = P2new - 178.67
    for meth in ("A: k_P on the whole", "B: k_P on orbital only"):
        out = []
        for i, f in ((1, 1.0), (0, 1 + UP), (2, 1 - UP)):
            base = (178.8 + dP) * kP[i] if meth[0] == "A" else 178.8 * kP[i] + dP
            out.append(drive(base / 0.9 * r**3 * f))
        c, e, l = out
        print("%-24s central P=%.1f (band %.0f-%.0f) Pel=%.1f Q=%.3f/%.3f I=%.2f/%.2f (%.1f/%.1f %%) "
              "ESC=%.1f/%.1f %% belt=%.3f/%.3f" % (meth, c["Psh"], l["Psh"], e["Psh"], c["Pel"], c["Q"], e["Q"],
                                                  c["I"], e["I"], c["pct"], e["pct"], c["esc"], e["esc"], c["SF"], e["SF"]))
    Pid = (T2 * 0.95) ** 1.5 / math.sqrt(2 * 1.2 * 0.055)
    print("FM rotor 3D central: old %.3f, A %.3f, B %.3f" % (
        Pid / (178.8 * 1.35), Pid / ((178.8 + dP) * 1.35), Pid / (178.8 * 1.35 + dP)))
