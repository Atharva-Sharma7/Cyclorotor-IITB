"""Plots for one Fluent cyclorotor run, from the files post_cyclo.py writes.

Usage: python plot_cyclo.py --tag F2
Reads  <tag>_cyclo_forces.csv, <tag>_summary.json (fluent\\results) and, if given, a pitch_check.csv.
Writes <tag>_plots.png (4 panels) next to this script.
"""
import argparse
import json
from pathlib import Path

import os
import numpy as np
# keep matplotlib's font cache inside the project, never in the user profile
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parents[2] / "tools" / "mplconfig")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True)
ap.add_argument("--pitch", default=None, help="pitch_check.csv to plot the kinematic error")
a = ap.parse_args()

here = Path(__file__).parent
d = np.genfromtxt(here / ("%s_cyclo_forces.csv" % a.tag), delimiter=",", names=True)
S = json.loads((here / ("%s_summary.json" % a.tag)).read_text())
revs = d["revs"]
OKABE = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00"]   # colour-blind-safe, fixed order: blade 1..5
NB = sum(1 for n in d.dtype.names if n.startswith("Fx_b"))
INK, MUTED = "#222222", "#888888"

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
fig, ax = plt.subplots(2, 2, figsize=(11, 7.5), constrained_layout=True)
lo, hi = S["avg_window_revs"]

# 1. total thrust vs revolutions, with per-rev means
p = ax[0, 0]
p.plot(revs, d["thrust_N"], color=OKABE[0], lw=1)
for r in S["per_rev"]:
    p.hlines(r["T"], r["rev"] - 1, r["rev"], color=INK, lw=2)
p.axvspan(lo, hi, color="#f2f2f2", zorder=0)
p.set(title="Total thrust |F| (span 0.25 m); bars = per-rev mean, grey = averaging window",
      xlabel="rotor revolutions", ylabel="N")

# 2. per-blade force magnitude over the last revolution, vs azimuth
p = ax[0, 1]
m = (revs > hi - 1) & (revs <= hi)
az = (d["rotor_deg"][m] % 360)
o = np.argsort(az)
for j in range(1, NB + 1):
    f = np.hypot(d["Fx_b%d" % j], d["Fy_b%d" % j])[m]
    p.plot(az[o], f[o], color=OKABE[j - 1], lw=1.5, label="blade %d" % j)
p.legend(frameon=False, ncol=NB, loc="upper center")
p.set(title="Blade force over the last revolution", xlabel="rotor angle (deg, CW)", ylabel="N", xlim=(0, 360))

# 3. aero shaft power
p = ax[1, 0]
p.plot(revs, d["P_aero_W"], color=OKABE[0], lw=1)
for r in S["per_rev"]:
    p.hlines(r["P"], r["rev"] - 1, r["rev"], color=INK, lw=2)
p.axvspan(lo, hi, color="#f2f2f2", zorder=0)
p.set(title="Aero shaft power Mz*omega (2D, span-scaled); bars = per-rev mean", xlabel="rotor revolutions", ylabel="W")

# 4. pitch-kinematics check or thrust direction
p = ax[1, 1]
if a.pitch and Path(a.pitch).exists():
    k = np.loadtxt(a.pitch, delimiter=",")
    p.plot(k[:, 1] / 360, k[:, 4], color=OKABE[0], lw=1)
    p.set(title="Blade 1 pitch error: measured - four-bar target", xlabel="rotor revolutions", ylabel="deg")
else:
    p.plot(revs, d["direction_deg"], color=OKABE[0], lw=1)
    p.set(title="Thrust direction atan2(Fx, Fy)", xlabel="rotor revolutions", ylabel="deg")

txt = "T2D %.2f N   dir %.1f deg   P %.1f W   FM2D %s   (%s, %.0f rpm, revs %.2f)" % (
    S["T2D_N"], S["direction_deg"], S["P_aero_W"],
    "%.2f" % S["FM2D"] if S["FM2D"] else "-", a.tag, S["rpm"], S["revs_simulated"])
fig.suptitle(txt, color=INK)
out = here / ("%s_plots.png" % a.tag)
fig.savefig(out, dpi=140)
print("wrote", out)
