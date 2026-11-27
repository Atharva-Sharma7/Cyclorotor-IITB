"""One consistent set of corrected values (coordinator).

Rounding follows the team's rule: thrust, T/W, margins, FOS down; mass, power, current, torque up.
Margins use one convention:  upper limit -> (limit - value)/limit ;  lower limit -> value/limit - 1.
Usage: python -I master_values.py [out.json]
"""
import sys, json, math

G = 9.80665
RPM0, RPM = 2284.0, 2480.0
R3 = (RPM / RPM0) ** 3
W = RPM * math.pi / 30


def up(x, n=1):
    return math.ceil(round(x * 10**n, 6)) / 10**n


def dn(x, n=1):
    return math.floor(round(x * 10**n, 6)) / 10**n


P_orb, P_pitch = 178.79, 31.16      # W, 2D at 2284 rpm, coordinator's integrals (motion_check.py)
UP = 0.0805940                      # numerical allowance carried by the report
KP = dict(low=1.15, c=1.35, high=1.55)
F = dict(low=1 - UP, c=1.0, high=1 + UP)
out = {}


def shaft(method):
    r = {}
    for k in KP:
        p = (P_orb + P_pitch) * KP[k] if method == "A" else P_orb * KP[k] + P_pitch
        r[k] = p / 0.9 * R3 * F[k]
    return r


def drive(P, i0):
    Q = P / W
    tm = Q / 5.5 / 0.95
    i = tm / (60 / (2 * math.pi * 925)) + i0
    return dict(Q=Q, Tm=tm, I=i, pct=i / 41.4 * 100, esc=i / 55 * 100, SF=0.500 / tm, Pel=P / 0.95 / 0.80)


for m in ("A", "B"):
    p = shaft(m)
    o = dict(P_shaft=dict(low=dn(p["low"], 0), c=up(p["c"], 1), high=up(p["high"], 0)))
    for i0, tag in ((1.0, "I0_1.00_as_report"), (1.16, "I0_1.16_maker")):
        c, h = drive(p["c"], i0), drive(p["high"], i0)
        o[tag] = dict(
            P_elec=up(c["Pel"], 1), Q=[up(c["Q"], 3), up(h["Q"], 3)], Tm=[up(c["Tm"], 3), up(h["Tm"], 3)],
            I=[up(c["I"], 1), up(h["I"], 1)], pct=[up(c["pct"], 1), up(h["pct"], 1)],
            esc=[up(c["esc"], 1), up(h["esc"], 1)], belt=[dn(c["SF"], 2), dn(h["SF"], 2)],
            margin_60=dn((0.6 * 41.4 - c["I"]) / (0.6 * 41.4) * 100, 1),
            margin_80=dn((0.8 * 41.4 - h["I"]) / (0.8 * 41.4) * 100, 1),
            margin_esc=[dn((50 - c["esc"]) / 50 * 100, 1), dn((70 - h["esc"]) / 70 * 100, 1)],
            margin_belt=[dn((c["SF"] / 1.5 - 1) * 100, 1), dn((h["SF"] / 1.4 - 1) * 100, 1)])
    out["power_method_" + m] = o

Pid2 = 13.01 ** 1.5 / math.sqrt(2 * 1.2 * 0.055)
Pid3 = (13.01 * 0.95) ** 1.5 / math.sqrt(2 * 1.2 * 0.055)
out["FM"] = dict(two_D=round(Pid2 / (P_orb + P_pitch), 3), three_D_A=round(Pid3 / ((P_orb + P_pitch) * 1.35), 3),
                 three_D_B=round(Pid3 / (P_orb * 1.35 + P_pitch), 3))

masses = {
    "report": 505.07,
    "maker motor mass (78.6 g) only": 507.67,
    "+ panel epoxy": 505.07 + 10.78,
    "+ spacer": 505.07 + 10.78 + 6.07,
    "specified items, net of small credits (step A)": 519.88,
    "step A + ballast as specified": 560.94,
    "step A + likely, ballast withdrawn": 539.04,
    "step A + ballast + likely": 596.94,
    "fallback V3115, delta on CAD motor (+32.6)": 505.1 + 32.6,
    "fallback V3115, maker masses (+35.2)": 505.1 + 35.2,
}
tw = {}
for k, m in masses.items():
    g = up(m, 1)
    tw[k] = dict(mass=g, central=dn(14.55 / (g / 1000 * G), 3), low=dn(13.09 / (g / 1000 * G), 3),
                 low_vs_2_5=dn((13.09 / (g / 1000 * G) / 2.5 - 1) * 100, 1),
                 central_vs_2_5=dn((14.55 / (g / 1000 * G) / 2.5 - 1) * 100, 1),
                 low_vs_2_625_g=dn(13.09 / (2.625 * G) * 1000 - g, 1))
out["mass_TW"] = tw

out["limits"] = dict(
    mass_2_5=dn(13.09 / (2.5 * G) * 1000, 1), mass_2_625=dn(13.09 / (2.625 * G) * 1000, 1),
    mass_2_5_central=dn(14.55 / (2.5 * G) * 1000, 1),
    thrust_margin=[dn((14.55 / 10 - 1) * 100, 1), dn((13.09 / 10 - 1) * 100, 1)],
    cap_rpm=up(2480 * math.sqrt(2.5 * 0.5051 * G / 13.09), 0),
    tw_at_2400=dn(13.09 * (2400 / 2480) ** 2 / (0.5051 * G), 3),
    throttle_margin=dn((85 - 81.6) / 85 * 100, 1), vib_margin=dn((10.2 / 10 - 1) * 100, 1))


def act(t):
    k = t / (68 / 15 * 0.85) / (G / 100)
    return dict(tau=t, kgcm=up(k, 2), vs_maxeff=dn(1.0 / k, 2), vs_inst=dn(2.5 / k, 2), vs_stall=dn(5.0 / k, 2))


out["actuator"] = {"report": act(0.163), "pitch moment added, report's masses": act(0.346),
                   "as drawn (masses, unequal pins)": act(0.571), "as drawn + friction (auditor model)": act(0.714)}
out["fos"] = dict(spar_150=dn(150 / 65.91039718758418, 2), spar_300=dn(300 / 65.91039718758418, 2),
                  spar_fatigue=dn(1 / (13.358744999999999 / (300 * 1e7 ** -0.1) + 51.907375 / 300), 2))

txt = json.dumps(out, indent=1)
print(txt)
if len(sys.argv) > 1:
    open(sys.argv[1], "w", encoding="utf-8").write(txt)
