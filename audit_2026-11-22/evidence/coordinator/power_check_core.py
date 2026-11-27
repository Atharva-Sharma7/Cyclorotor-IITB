import sys, re, math
from pathlib import Path
import numpy as np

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


