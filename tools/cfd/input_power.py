"""Force histories and mechanical input power of the 2D cyclorotor CFD cases.

Power (CFD_methodology.md, "Required outputs", item 2):
    P = -sum_b [ F_b . v_pivot,b + M_p,b * (Omega + d theta/dt) ]
      = omega * Mz_total - sum_b M_p,b * d theta_b/dt          (clockwise rotor, omega > 0)
The second term is the work of pitching the blades through the four-bar. |Mz| * omega alone misses it.

The forces functionObject writes each blade moment about a FIXED CofR (the initial pivot position). It is
moved to the moving pivot with  M_p = M_C + (C - P) x F. Using M_C directly gives a wrong pitching term.

The motion (ramp, four-bar) is the one make_cyclo2d.py prescribes. case_meta.txt is checked against its
own pitch0_deg, so a wrong eccentric or rod length is refused and never used silently.
"""
import ast
import math
import re
from pathlib import Path

NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
N_BLADES, R, CRANK = 4, 0.110, 0.025        # as make_cyclo2d.py


def read_meta(case):
    lines = (Path(case) / "case_meta.txt").read_text().splitlines()
    return dict(line.split(" = ", 1) for line in lines if " = " in line)


def read_history(case, name):
    """Return (rows, CofR). rows = [(t, (Fx, Fy, Fz), (Mx, My, Mz))], pressure + viscous.

    Every segment (forces.dat, forces_<time>.dat) is read. A restart supersedes whatever the killed
    segment wrote after the restart time. Incomplete last lines of a running case are ignored.
    """
    segments, cofr = [], None
    for f in (Path(case) / "postProcessing" / name).glob("*/forces*.dat"):
        rows = []
        for line in f.read_text().splitlines():
            if line.startswith("#"):
                if "CofR" in line:
                    cofr = tuple(float(x) for x in NUM.findall(line.split(":", 1)[1])[:3])
                continue
            if not line.rstrip().endswith("))"):
                continue
            v = [float(x) for x in NUM.findall(line)]
            if len(v) >= 13:
                rows.append((v[0], (v[1] + v[4], v[2] + v[5], v[3] + v[6]), (v[7] + v[10], v[8] + v[11], v[9] + v[12])))
        if rows:
            segments.append((rows[0][0], float(f.parent.name), f.name, rows))
    if not segments:
        raise ValueError(f"no {name} data under {Path(case) / 'postProcessing'}")
    merged = []
    for start, _, _, rows in sorted(segments):
        while merged and merged[-1][0] >= start - 1e-12:
            merged.pop()
        merged.extend(rows)
    return merged, cofr


def _wrap(angle):
    return (angle + math.pi) % (2 * math.pi) - math.pi


class Motion:
    """Prescribed rotor angle and blade pitch of one case."""

    def __init__(self, meta):
        self.omega, self.period = float(meta["omega"]), float(meta["period"])
        self.ramp = float(meta.get("ramp_revs", 0.0)) * self.period
        self.e = float(meta.get("ecc_mm", 14.0)) / 1000       # cases older than these keys used 14 / 115.08
        self.rod = float(meta.get("rod_mm", 115.08)) / 1000
        if "pitch0_deg" not in meta:
            raise ValueError("case_meta.txt has no pitch0_deg, so the prescribed motion cannot be verified")
        stored = ast.literal_eval(meta["pitch0_deg"])
        for j, want in enumerate(stored):
            got = math.degrees(self.pitch(2 * math.pi * j / N_BLADES))
            if abs(got - want) > 1e-3:
                raise ValueError(f"blade {j + 1}: pitch from ecc_mm / rod_mm is {got:.4f} deg but pitch0_deg says "
                                 f"{want:.4f} deg; case_meta.txt does not describe this case's motion")

    def pitch(self, az):
        """Nose-out pitch at azimuth az (same branch as make_cyclo2d.alpha)."""
        wx, wy = R * math.cos(az) - self.e, R * math.sin(az)
        w = math.hypot(wx, wy)
        c = (self.rod ** 2 - CRANK ** 2 - w ** 2) / (2 * CRANK * w)
        b, d = math.atan2(wy, wx), math.acos(max(-1.0, min(1.0, c)))
        tangent = az - math.pi / 2
        return min(_wrap(b - d - tangent), _wrap(b + d - tangent), key=abs)

    def spin(self, t):
        """(rotor angle, angular speed), both positive clockwise."""
        if t < self.ramp:
            x = math.pi * t / self.ramp
            return 0.5 * self.omega * (t - self.ramp / math.pi * math.sin(x)), 0.5 * self.omega * (1 - math.cos(x))
        return 0.5 * self.omega * self.ramp + self.omega * (t - self.ramp), self.omega

    def blade(self, j, angle, speed, h=1e-6):
        """Pivot position and pitch rate of blade j."""
        az = 2 * math.pi * j / N_BLADES - angle
        slope = _wrap(self.pitch(az + h) - self.pitch(az - h)) / (2 * h)
        return R * math.cos(az), R * math.sin(az), -speed * slope


def power_history(case, meta, t_end=None):
    """Return (total, blades, orbital, pitching): histories cut at the time that every file has reached,
    and the two power terms [W per 2D span] at each sample of the total. Input power = orbital + pitching."""
    motion = Motion(meta)
    total, _ = read_history(case, "forces_total")
    blades = [read_history(case, f"forces_blade{j + 1}") for j in range(N_BLADES)]
    end = min([total[-1][0]] + [rows[-1][0] for rows, _ in blades] + ([] if t_end is None else [t_end]))
    total = [r for r in total if r[0] <= end + 1e-12]
    for j, (rows, cofr) in enumerate(blades):
        if cofr is None:
            raise ValueError(f"forces_blade{j + 1}: no CofR in the file header; the pivot moment cannot be formed")
    blades = [([r for r in rows if r[0] <= end + 1e-12], cofr) for rows, cofr in blades]

    orbital, pitching, at = [], [], [0] * N_BLADES
    for t, _, M in total:
        angle, speed = motion.spin(t)
        orbital.append(speed * M[2])
        work = 0.0
        for j, (rows, cofr) in enumerate(blades):
            k = at[j]
            while k + 1 < len(rows) and rows[k + 1][0] <= t:
                k += 1
            at[j] = k
            t0, F0, M0 = rows[k]
            t1, F1, M1 = rows[min(k + 1, len(rows) - 1)]
            f = (t - t0) / (t1 - t0) if t1 > t0 and t > t0 else 0.0
            fx = F0[0] + f * (F1[0] - F0[0])
            fy = F0[1] + f * (F1[1] - F0[1])
            mc = M0[2] + f * (M1[2] - M0[2])
            px, py, rate = motion.blade(j, angle, speed)
            mp = mc + (cofr[0] - px) * fy - (cofr[1] - py) * fx
            work -= mp * rate
        pitching.append(work)
    return total, blades, orbital, pitching
