"""Read-only audit of the archived 1880 result: revolution 8, restart overlaps, blade spread, scaling."""
import math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "cfd"))
from input_power import power_history, read_meta  # noqa: E402

RES = Path(__file__).resolve().parents[1] / "results"
NUM = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def meta(case):
    d = dict(l.split(" = ", 1) for l in (RES / case / "case_meta.txt").read_text().splitlines() if " = " in l)
    return float(d["period"]), float(d["omega"])


def segments(case, name="forces_total"):
    out = []
    files = sorted((RES / case / "postProcessing" / name).glob("*/forces*.dat"), key=lambda p: (float(p.parent.name), p.name))
    for f in files:
        rows = []
        for line in f.read_text().splitlines():
            if line.startswith("#") or not line.strip():
                continue
            v = [float(x) for x in re.findall(NUM, line)]
            if len(v) >= 13:
                rows.append((v[0], v[1] + v[4], v[2] + v[5], v[9] + v[12]))
        out.append((f, rows))
    return out


def clean(segs):
    # a later segment supersedes everything the killed segment wrote after the restart time
    rows = []
    for f, s in segs:
        if s:
            rows = [r for r in rows if r[0] < s[0][0] - 1e-12] + s
    return rows


def as_tool(segs):
    # what post_forces.py did until 2026-11-22: forces.dat only, sort, merge exact repeats
    rows = sorted([r for f, s in segs if f.name == "forces.dat" for r in s], key=lambda r: r[0])
    out = []
    for r in rows:
        if out and abs(r[0] - out[-1][0]) < 1e-12:
            out[-1] = r
        else:
            out.append(r)
    return out


def mean(rows, t0, t1):
    n = [0.0] * 3
    den = 0.0
    for a, r in zip(rows, rows[1:]):
        if t0 < r[0] <= t1 + 1e-9:
            w = r[0] - a[0]
            den += w
            for i in range(3):
                n[i] += w * r[i + 1]
    return [250 * x / den for x in n]


def pmean(series, t0, t1):
    num = den = 0.0
    for a, b in zip(series, series[1:]):
        if t0 < b[0] <= t1 + 1e-9:
            num += (b[0] - a[0]) * b[1]
            den += b[0] - a[0]
    return num / den


out = {}
for case, last in (("cyclo2d_og_1880", 8), ("cyclo2d_og_prod", 12)):
    p, w = meta(case)
    segs = segments(case)
    tot, _, orb, pit = power_history(RES / case, read_meta(RES / case))
    series = [(r[0], 250 * (o + q)) for r, o, q in zip(tot, orb, pit)]   # input power, pitching work included
    print("==", case)
    for f, s in segs:
        print("  file %s/%s t %.10g..%.10g (rev %.3f..%.3f) n=%d" % (f.parent.name, f.name, s[0][0], s[-1][0], s[0][0] / p, s[-1][0] / p, len(s)))
    for label, rows in (("exact-repeat merge", as_tool(segs)), ("overlap removed", clean(segs))):
        pr = [math.hypot(*mean(rows, k * p, (k + 1) * p)[:2]) for k in range(last)]
        print("  [%s] samples %d, per-rev %s" % (label, len(rows), ", ".join("%.3f" % x for x in pr)))
        print("     last change rev %d->%d: %+.2f %%" % (last - 1, last, 100 * (pr[-1] / pr[-2] - 1)))
        for end in sorted({8, last}):
            fx, fy, mz = mean(rows, (end - 2) * p, end * p)
            out[case, label, end] = T, P = math.hypot(fx, fy), pmean(series, (end - 2) * p, end * p)
            print("     revs %d-%d: T %.4f P %.3f" % (end - 1, end, T, P))
    mags = [math.hypot(*mean(clean(segments(case, "forces_blade%d" % j)), (last - 2) * p, last * p)[:2]) for j in range(1, 5)]
    print("  blade |F|", ["%.3f" % x for x in mags], "max/min-1 = %.2f %%" % (100 * (max(mags) / min(mags) - 1)))

r = 1880 / 2284
T1, P1 = out["cyclo2d_og_1880", "overlap removed", 8]
for end in (12, 8):
    T0, P0 = out["cyclo2d_og_prod", "overlap removed", end]
    print("vs prod revs %d-%d: dT %+.3f %% dP %+.3f %% exponents %.3f %.3f" % (
        end - 1, end, 100 * (T1 / (T0 * r * r) - 1), 100 * (P1 / (P0 * r ** 3) - 1),
        math.log(T1 / T0) / math.log(r), math.log(P1 / P0) / math.log(r)))
print("vs B0: dT %+.3f %% dP %+.3f %%" % (100 * (T1 / 8.40 - 1), 100 * (P1 / 112.75 - 1)))
