"""Behaviour plots for one Fluent cyclorotor run: how forces, pitch, loads and power vary around the revolution.

Usage: python plot_behaviour.py --tag F2 [--trn ..\\case\\F2.trn] [--pitch pitch_check_F2.csv] [--ecc 0.014]
Reads <tag>_cyclo_forces.csv and <tag>_summary.json (written by post_cyclo.py) next to this script.
Writes <tag>_behaviour.png (6 panels).
Position on the circle psi: angle of the blade pivot from +x, anticlockwise (mesh axes); the rotor turns clockwise.
"""
import argparse
import json
import math
import os
import re
from pathlib import Path

import numpy as np
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parents[2] / "tools" / "mplconfig")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--trn", default=None)
ap.add_argument("--pitch", default=None)
ap.add_argument("--ecc", type=float, default=0.014)
a = ap.parse_args()

R, CRANK, ROD = 0.110, 0.025, 0.11508
here = Path(__file__).parent
d = np.genfromtxt(here / ("%s_cyclo_forces.csv" % a.tag), delimiter=",", names=True)
NB = sum(1 for n in d.dtype.names if n.startswith("Fx_b"))
S = json.loads((here / ("%s_summary.json" % a.tag)).read_text())
OK = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00"]
INK = "#222222"


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def pitch_deg(az):
    """four-bar pitch (deg) of a blade whose pivot is at math angle az; + = nose out of the tangent direction"""
    px, py = R * np.cos(az), R * np.sin(az)
    tg = az - math.pi / 2
    wx, wy = px - a.ecc, py
    wl = np.hypot(wx, wy)
    r = np.clip((ROD ** 2 - CRANK ** 2 - wl ** 2) / (2 * CRANK * wl), -1, 1)
    b, dl = np.arctan2(wy, wx), np.arccos(r)
    a1, a2 = b - dl, b + dl
    al = np.where(np.abs(wrap(a1 - tg)) <= np.abs(wrap(a2 - tg)), a1, a2)
    return np.degrees(wrap(al - tg))


revs, rot = d["revs"], d["rotor_deg"]
last = revs > revs[-1] - 1                       # last full revolution
last2 = revs > revs[-1] - 2
th = np.radians(rot)
dirn = math.radians(S["direction_deg"]) if S["direction_deg"] == S["direction_deg"] else 0.0
u = (math.sin(dirn), math.cos(dirn))             # unit vector of the mean thrust (direction = atan2(Fx, Fy))

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
fig, ax = plt.subplots(3, 2, figsize=(12, 11), constrained_layout=True)
psi_ticks = dict(xticks=[0, 90, 180, 270, 360], xlim=(0, 360))
psi_lab = "blade position angle (deg, from +x, anticlockwise)"


def sort_psi(j, m):
    psi = (np.degrees(2 * math.pi * (j - 1) / NB - th[m])) % 360
    o = np.argsort(psi)
    return psi[o], o


# 1. total force through the last two revolutions
p = ax[0, 0]
x = rot[last2] - rot[last2][0]
p.plot(x, d["Fx_tot"][last2], color=OK[1], lw=1.2, label="Fx (design thrust axis)")
p.plot(x, d["Fy_tot"][last2], color=OK[0], lw=1.2, label="Fy (across it)")
p.plot(x, d["thrust_N"][last2], color=INK, lw=1.6, label="thrust |F|")
p.legend(frameon=False, ncol=3, loc="lower center")
p.set(title="1. Total force over the last 2 revolutions (%d pulses per rev = %d blades)" % (NB, NB),
      xlabel="rotor angle (deg)", ylabel="N", xticks=np.arange(0, 721, 90))

# 2. where around the circle each blade makes thrust
p = ax[0, 1]
for j in range(1, NB + 1):
    psi, o = sort_psi(j, last)
    f = (d["Fx_b%d" % j][last] * u[0] + d["Fy_b%d" % j][last] * u[1])[o]
    p.plot(psi, f, color=OK[j - 1], lw=1.4, label="blade %d" % j)
p.axhline(0, color=INK, lw=0.8)
p.legend(frameon=False, ncol=NB, loc="upper center")
p.set(title="2. Each blade's force along the mean thrust direction (last rev)", xlabel=psi_lab, ylabel="N", **psi_ticks)

# 3. blade pitch vs position
p = ax[1, 0]
psi = np.arange(0, 360.5, 0.5)
p.plot(psi, pitch_deg(np.radians(psi)), color=INK, lw=1.6, label="four-bar target")
if a.pitch and Path(a.pitch).exists():
    k = np.loadtxt(a.pitch, delimiter=",", ndmin=2)
    az = -np.radians(k[:, 1])                     # blade 1 pivot
    meas = np.degrees(wrap(np.radians(k[:, 2]) - (az - math.pi / 2)))
    sel = slice(None, None, max(1, len(k) // 400))
    p.plot((np.degrees(az) % 360)[sel], meas[sel], ".", color=OK[0], ms=3, label="measured in Fluent (blade 1)")
p.legend(frameon=False)
p.set(title="3. Blade pitch angle around the circle (e = %.0f mm)" % (a.ecc * 1000), xlabel=psi_lab, ylabel="pitch (deg)", **psi_ticks)

# 4. moment about each pivot (linkage load)
p = ax[1, 1]
for j in range(1, NB + 1):
    psi, o = sort_psi(j, last)
    p.plot(psi, d["Mpivot_b%d" % j][last][o], color=OK[j - 1], lw=1.4, label="blade %d" % j)
p.axhline(0, color=INK, lw=0.8)
p.legend(frameon=False, ncol=NB, loc="upper center")
p.set(title="4. Aerodynamic moment about each blade pivot (linkage load, last rev)", xlabel=psi_lab, ylabel="N m", **psi_ticks)

# 5. instantaneous power
p = ax[2, 0]
x = rot[last] - rot[last][0]
p.plot(x, d["P_aero_W"][last], color=OK[0], lw=1.4, label="Mz*omega (excludes pitch)")
p.plot(x, d["P_pitch_W"][last], color=OK[1], lw=1.4, label="pitch-linkage power")
p.axhline(S["P_aero_W"], color=OK[0], lw=0.8, ls="--", label="mean Mz*omega %.0f W" % S["P_aero_W"])
p.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3)
p.set(title="5. Instantaneous power over the last revolution (2D, span 0.25 m)", xlabel="rotor angle (deg)", ylabel="W",
      xticks=np.arange(0, 361, 90))

# 6. residuals
p = ax[2, 1]
if a.trn and Path(a.trn).exists():
    rx = re.compile(r"^\s*(\d+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+\d+:\d+:\d+\s+(\d+)")
    rows = [m.groups() for m in map(rx.match, Path(a.trn).read_text(errors="ignore").splitlines()) if m]
    r = np.array(rows, float)
    end = np.append(np.diff(r[:, 6]) > 0, True)          # last iteration of each time step
    r = r[end]
    step = np.arange(1, len(r) + 1)
    for i, (nm, c) in enumerate(zip(["continuity", "x-velocity", "y-velocity", "k", "omega"], OK)):
        p.semilogy(step, r[:, i + 1], color=c, lw=0.7, label=nm)
    p.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.13))
    p.set(title="6. Residuals at the end of each time step", xlabel="time step", ylabel="scaled residual")
else:
    p.set_axis_off()

fig.suptitle("%s behaviour: T2D %.2f N at %.1f deg, P %.0f W  (%.0f rpm, %.2f revs simulated)" % (
    a.tag, S["T2D_N"], S["direction_deg"], S["P_aero_W"], S["rpm"], S["revs_simulated"]), color=INK)
out = here / ("%s_behaviour.png" % a.tag)
fig.savefig(out, dpi=130)
print("wrote", out)
