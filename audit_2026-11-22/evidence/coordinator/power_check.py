"""Independent rate-of-work check on the archived CFD force files (read-only).

Nothing is imported from the project. Kinematics are rebuilt from first principles:
  pivot P on a circle, crank tip on circle(P, a) and circle(E, L).

Input power = -sum over blades of (F . V_pivot + M_about_pivot * d(chord angle)/dt)
The forces functionObject writes moments about a FIXED point C (the initial pivot), so
  M_about_pivot = M_C + (C - P) x F
Usage: python -I power_check.py <repo root>
"""
import sys, re, math
from pathlib import Path
import numpy as np

ROOT = Path(sys.argv[1])
RES = ROOT / "cfd" / "results"
R, a = 0.110, 0.025
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def meta(d):
    m = {}
    for ln in (d / "case_meta.txt").read_text().splitlines():
        if " = " in ln:
            k, v = ln.split(" = ", 1)
            m[k.strip()] = v.strip()
    return m


def load(d, name):
    segs = sorted((d / "postProcessing" / name).glob("*/forces.dat"), key=lambda p: float(p.parent.name))
    out = np.empty((0, 4))
    for f in segs:
        rows = []
        for ln in f.read_text().splitlines():
            if ln.startswith("#"):
                continue
            v = NUM.findall(ln)
            if len(v) == 13:
                x = [float(i) for i in v]
                rows.append((x[0], x[1] + x[4], x[2] + x[5], x[9] + x[12]))
        s = np.array(rows)
        if s.size:
            out = np.vstack([out[out[:, 0] < s[0, 0] - 1e-12], s])
    return out


def chord_angle(az, e, L):
    P = np.stack([R * np.cos(az), R * np.sin(az)])
    w = np.stack([e - P[0], -P[1]])          # pivot -> eccentric
    d = np.hypot(w[0], w[1])
    g = np.arccos((a * a + d * d - L * L) / (2 * a * d))
    b = np.arctan2(w[1], w[0])
    tg = az - np.pi / 2                      # direction of motion, clockwise rotor
    wr = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
    c1, c2 = b + g, b - g
    return np.where(np.abs(wr(c1 - tg)) < np.abs(wr(c2 - tg)), c1, c2)


def run(case):
    d = RES / case
    m = meta(d)
    w, T = float(m["omega"]), float(m["period"])
    e = float(m.get("ecc_mm", 14)) / 1000
    L = float(m.get("rod_mm", 115.08)) / 1000
    Tr = float(m.get("ramp_revs", 0)) * T
    scale = 0.25 / float(m["span"])
    tot = load(d, "forces_total")
    n = round(tot[-1, 0] / T)
    t = tot[:, 0]

    def spin(tt):
        if Tr == 0:
            return w * tt, w * np.ones_like(tt)
        ang = np.where(tt < Tr, 0.5 * w * (tt - Tr / np.pi * np.sin(np.pi * tt / Tr)), 0.5 * w * Tr + w * (tt - Tr))
        rate = np.where(tt < Tr, 0.5 * w * (1 - np.cos(np.pi * tt / Tr)), w)
        return ang, rate

    def mean(y, k0, k1):
        # trapezoid over an exact window
        t0, t1 = k0 * T, min(k1 * T, t[-1])
        q = (t > t0) & (t < t1)
        xx = np.r_[t0, t[q], t1]
        yy = np.r_[np.interp(t0, t, y), y[q], np.interp(t1, t, y)]
        return np.trapezoid(yy, xx) / (t1 - t0)

    th, om = spin(t)
    p_orbit = np.zeros_like(t)
    p_pitch = np.zeros_like(t)
    p_direct = np.zeros_like(t)
    p_naive = np.zeros_like(t)
    tau_rot = np.zeros_like(t)
    resid = tot[:, 3].copy()
    fx = fy = 0
    for j in range(4):
        b = load(d, f"forces_blade{j+1}")
        Fx, Fy, Mc = [np.interp(t, b[:, 0], b[:, k]) for k in (1, 2, 3)]
        az = j * np.pi / 2 - th
        Px, Py = R * np.cos(az), R * np.sin(az)
        Cx, Cy = R * round(math.cos(j * math.pi / 2)), R * round(math.sin(j * math.pi / 2))
        Mp = Mc + (Cx - Px) * Fy - (Cy - Py) * Fx
        h = 1e-5
        raw = chord_angle(az + h, e, L) - chord_angle(az - h, e, L)
        dalpha_daz = ((raw + np.pi) % (2 * np.pi) - np.pi) / (2 * h)
        alpha_dot = -om * dalpha_daz
        theta_dot = alpha_dot + om
        Vx, Vy = om * Py, -om * Px
        p_direct += -(Fx * Vx + Fy * Vy + Mp * alpha_dot) * scale
        p_orbit += om * (Px * Fy - Py * Fx + Mp) * scale
        p_pitch += -Mp * theta_dot * scale
        p_naive += -Mc * theta_dot * scale
        Mo = Mc + Cx * Fy - Cy * Fx
        resid -= Mo
    Fx, Fy = tot[:, 1] * scale, tot[:, 2] * scale
    print(f"== {case}: rpm {w*30/np.pi:.1f} e {e*1e3:g} L {L*1e3:g} revs {n} samples {len(t)}")
    print(f"   identity sum(Mc + C x F) vs Mz_total: rms residual / rms Mz = "
          f"{np.sqrt(np.mean(resid**2))/np.sqrt(np.mean(tot[:,3]**2)):.2e}")
    for k in range(max(2, n - 4), n):
        print("   rev %2d T %.3f  orbit %.2f  pitch %.2f  total %.2f" % (
            k + 1, math.hypot(mean(Fx, k, k + 1), mean(Fy, k, k + 1)),
            mean(p_orbit, k, k + 1), mean(p_pitch, k, k + 1), mean(p_direct, k, k + 1)))
    k0, k1 = n - 2, n
    Th = math.hypot(mean(Fx, k0, k1), mean(Fy, k0, k1))
    Pold = w * abs(mean(tot[:, 3] * scale, k0, k1))
    Pp, Pd = mean(p_pitch, k0, k1), mean(p_direct, k0, k1)
    Pid = Th ** 1.5 / math.sqrt(2 * 1.2 * 0.055)
    print(f"   LAST 2: T {Th:.3f} N  phi {math.degrees(math.atan2(mean(Fy,k0,k1), mean(Fx,k0,k1))):.2f} deg CCW from +x")
    print(f"           |Mz|*omega {Pold:.2f} W | pitch work {Pp:.2f} W | true input {Pd:.2f} W | ratio {Pd/Pold:.4f}")
    print(f"           torque on turntable (mean) {Pp/w:.4f} N m | FM old {Pid/Pold:.3f} new {Pid/Pd:.3f}"
          f" | wrong-if-fixed-CofR pitch term {mean(p_naive,k0,k1):.2f} W")


for c in ("cyclo2d_og_prod", "cyclo2d_og_1880", "cyclo2d_nobl", "cyclo2d_e15", "cyclo2d_e16"):
    try:
        run(c)
    except Exception as ex:
        print("FAILED", c, repr(ex))
