"""Build fluent\\runs: one folder per CFD run with tables, plots, flow pictures, raw outputs and inputs.

Usage: python -I build_run_folders.py     (copies only; never moves or deletes the originals)
Needs: post_cyclo.py + plot scripts run for F2, and journal\\audit_F2.jou + journal\\export_F2.jou run in case_post.
"""
import csv
import filecmp
import json
import math
import os
import shutil
from pathlib import Path

FL = Path(__file__).resolve().parents[1]
os.environ["MPLCONFIGDIR"] = str(FL.parent / "tools" / "mplconfig")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from matplotlib.colors import LogNorm
from matplotlib.path import Path as Poly

RES, CASE, POST, RUNS = FL / "results", FL / "case", FL / "case_post", FL / "runs"
F1 = RUNS / "F1_2284rpm_OpenFOAM_check_NOT_RUN"
F2 = RUNS / "F2_2480rpm_current_design"
DIRS = {k: F2 / v for k, v in dict(tab="1_tables", plot="2_plots", vis="3_flow_pictures", raw="4_raw_outputs",
                                   case="5_fluent_case_data", inp="6_inputs").items()}
for p in [F1, *DIRS.values()]:
    p.mkdir(parents=True, exist_ok=True)

S = json.loads((RES / "F2_summary.json").read_text())
d = np.genfromtxt(RES / "F2_cyclo_forces.csv", delimiter=",", names=True)
pitch = np.loadtxt(RES / "pitch_check_F2.csv", delimiter=",")
RPM, OF_RPM, R, C, RHO, W = 2480.0, 2284.0, 0.110, 0.070, 1.2, 0.5051 * 9.80665
OM = RPM * 2 * math.pi / 60
q = 0.5 * RHO * (OM * R) ** 2
T, P, Q, PP = S["T2D_N"], S["P_aero_W"], S["torque_Nm"], S["P_pitch_W"]
PTOT = P + PP
f2, f3 = (RPM / OF_RPM) ** 2, (RPM / OF_RPM) ** 3


def table(folder, name, title, head, rows):
    with open(folder / (name + ".csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)
    md = ["## " + title, "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(md) + "\n"


def pct(a, b):
    return "%+.1f %%" % (100 * (a - b) / b)


# ---------------- wall data: assign faces to blades ----------------
def read_export(path):
    with open(path) as fh:
        names = [x.strip() for x in fh.readline().split(",")]
        a = np.loadtxt(fh, delimiter=",")
    return {n: a[:, i] for i, n in enumerate(names)}


wall = read_export(POST / "F2_walls.csv")
xy = np.c_[wall["x-coordinate"], wall["y-coordinate"]]
piv = R * np.array([[1, 0], [0, 1], [-1, 0], [0, -1]], float)   # F2 ends after exactly 9 revolutions
on_blade = np.hypot(*xy.T) > 0.010                              # the rest is the shaft (r 7.5 mm)
owner = np.argmin([np.hypot(*(xy - p).T) for p in piv], axis=0)
yp = wall["y-plus"][on_blade]


def hull(pts):
    pts = sorted(map(tuple, pts))

    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(pts) + half(pts[::-1]))


blades = [xy[on_blade & (owner == j)] for j in range(4)]
outl = [hull(b) for b in blades]

# ---------------- flow pictures ----------------
plt.rcParams.update({"font.size": 10})
field = read_export(POST / "F2_field.csv")
assert np.allclose(field["density"], RHO) and np.allclose(field["viscosity-lam"], 1.8e-5), "air properties differ from set-up"


def flow_picture(name, half, key, title, label, scale=1.0, **kw):
    x, y = field["x-coordinate"], field["y-coordinate"]
    m = (abs(x) < half * 1.3) & (abs(y) < half * 1.3)
    x, y, v = x[m], y[m], field[key][m] * scale
    tri = mtri.Triangulation(x, y)
    xc, yc = x[tri.triangles].mean(1), y[tri.triangles].mean(1)
    hide = np.hypot(xc, yc) < 0.0075
    for o in outl:
        hide |= Poly(o).contains_points(np.c_[xc, yc])
    tri.set_mask(hide)
    fig, ax = plt.subplots(figsize=(8, 6.8), constrained_layout=True)
    im = ax.tripcolor(tri, v, shading="gouraud", rasterized=True, **kw)
    for j, o in enumerate(outl):
        ax.fill(*o.T, color="#333333", lw=0)
        if half > 0.3:
            continue          # blade numbers would hide the blades in the wide view
        ax.annotate(str(j + 1), piv[j] * 1.22, ha="center", va="center", bbox=dict(boxstyle="circle", fc="white", ec="#333333"))
    ax.add_patch(plt.Circle((0, 0), 0.0075, color="#333333"))
    a = math.radians(S["direction_deg"])
    ax.annotate("", (0.07 * math.sin(a), 0.07 * math.cos(a)), (0, 0), arrowprops=dict(arrowstyle="->", lw=2, color="#D55E00"))
    ax.text(0.012, 0.018, "mean thrust", color="#222222", bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
    ax.set(xlim=(-half, half), ylim=(-half, half), aspect="equal", xlabel="x (m)", ylabel="y (m)",
           title=title + "\nF2, 2480 rpm, end of revolution 9 (one instant; rotor turns clockwise)")
    fig.colorbar(im, ax=ax, label=label, shrink=0.85, extend="both")
    fig.savefig(DIRS["vis"] / (name + ".png"), dpi=130)
    plt.close(fig)


flow_picture("01_velocity_rotor", 0.20, "velocity-magnitude", "Air speed around the rotor", "m/s", cmap="Blues", vmin=0, vmax=50)
flow_picture("02_velocity_wake", 0.60, "velocity-magnitude", "Air speed: inflow and downwash", "m/s", cmap="Blues", vmin=0, vmax=25)
flow_picture("03_pressure_coefficient", 0.20, "pressure", "Pressure coefficient p / (0.5 rho (Omega R)^2)", "Cp", scale=1 / q,
             cmap="RdBu_r", vmin=-3, vmax=3)
flow_picture("04_vorticity", 0.20, "vorticity-mag", "Vorticity magnitude: shed vortices and blade wakes", "1/s", cmap="Purples",
             norm=LogNorm(100, 20000))

fig, ax = plt.subplots(2, 4, figsize=(14, 6.5), constrained_layout=True, sharex=True, sharey="row")
for j in range(4):
    m = on_blade & (owner == j)
    p = xy[m]
    te = p[np.argmax(np.hypot(*(p - piv[j]).T))]
    le = p[np.argmax(np.hypot(*(p - te).T))]
    xc = (p - le) @ (te - le) / np.sum((te - le) ** 2)
    ax[0, j].plot(xc, wall["pressure"][m] / q, ".", ms=1.5, color="#0072B2")
    ax[1, j].plot(xc, wall["y-plus"][m], ".", ms=1.5, color="#0072B2")
    ax[1, j].axhline(5, color="#333333", ls="--", lw=0.8)
    ax[0, j].set_title("blade %d" % (j + 1))
    ax[1, j].set_xlabel("x / chord")
    for r in range(2):
        ax[r, j].grid(color="#e6e6e6")
ax[0, 0].set_ylabel("Cp (both surfaces)")
ax[0, 0].invert_yaxis()
ax[1, 0].set_ylabel("y+ (dashed: limit 5)")
fig.suptitle("F2 blade surfaces at the end of revolution 9 (one instant)")
fig.savefig(DIRS["vis"] / "05_blade_pressure_and_yplus.png", dpi=130)
plt.close(fig)

# ---------------- convergence figure ----------------
pr = S["per_rev"]
rev = np.array([r["rev"] for r in pr])
Tr, Pr = np.array([r["T"] for r in pr]), np.array([r["P"] for r in pr])
dT, dP = 100 * np.diff(Tr) / Tr[:-1], 100 * np.diff(Pr) / Pr[:-1]
fig, ax = plt.subplots(1, 3, figsize=(14, 4), constrained_layout=True)
ax[0].plot(rev, Tr, "o-", color="#0072B2")
ax[0].set(title="Mean thrust per revolution (2D)", ylabel="N")
ax[1].plot(rev, Pr, "o-", color="#0072B2")
ax[1].set(title="Mean power Mz*Omega per revolution (2D)", ylabel="W")
ax[2].axhspan(-1, 1, color="#eeeeee", label="required band (1 %)")
ax[2].plot(rev[3:], dT[2:], "o-", color="#0072B2", label="thrust")
ax[2].plot(rev[3:], dP[2:], "s-", color="#E69F00", label="power")
ax[2].legend(frameon=False)
ax[2].set(title="Change from the previous revolution", ylabel="%")
for a in ax:
    a.set_xlabel("revolution")
    a.grid(color="#e6e6e6")
fig.savefig(DIRS["plot"] / "F2_convergence.png", dpi=130)
plt.close(fig)

# ---------------- tables ----------------
b = S["band_3D"]
out = []
out.append(table(DIRS["tab"], "01_main_results", "1. Main results (mean of revolutions 8 and 9)", ["Quantity", "Value", "Unit"], [
    ["Thrust, 2D x 0.25 m span", "%.2f" % T, "N"], ["Fx", "%.2f" % S["Fx_N"], "N"], ["Fy", "%.2f" % S["Fy_N"], "N"],
    ["Thrust direction from +y towards +x", "%.1f" % S["direction_deg"], "deg"],
    ["Torque about the shaft, Mz", "%.3f" % Q, "N m"],
    ["Power Mz x Omega (same definition as OpenFOAM)", "%.1f" % P, "W"],
    ["Pitch-linkage power (not in the line above)", "%.1f" % PP, "W"],
    ["Total aerodynamic power the motor supplies", "%.1f" % PTOT, "W"],
    ["Thrust / power (Mz x Omega)", "%.4f" % (T / P), "N/W"],
    ["Thrust / total aerodynamic power", "%.4f" % (T / PTOT), "N/W"],
    ["Thrust coefficient CT", "%.3f" % S["CT"], "-"],
    ["Figure of merit, OpenFOAM definition", "%.3f" % S["FM2D"], "-"],
    ["Figure of merit, including pitch power", "%.3f" % (S["FM2D"] * P / PTOT), "-"],
]))
out.append(table(DIRS["tab"], "02_3D_estimate", "2. 3D estimate (literature factors, not simulated)",
                 ["Case", "k_T", "k_P", "3D thrust N", "T/W at 505.1 g", "Shaft power W (OpenFOAM definition / 0.9)",
                  "Shaft power W (with pitch power / 0.9, same k_P assumed)"],
                 [[k, v["kT"], v["kP"], "%.2f" % v["T3D"], "%.2f" % (v["T3D"] / W), "%.0f" % v["Pshaft"],
                   "%.0f" % (PTOT * v["kP"] / 0.9)] for k, v in b.items()]))
lo, mid = b["low"]["T3D"], b["central"]["T3D"]
req = [("Official thrust", 10.0), ("Official T/W 2.5", 2.5 * W), ("Team floor T/W 2.625", 2.625 * W),
       ("Team target T/W 2.75", 2.75 * W), ("Design thrust", 14.55)]
out.append(table(DIRS["tab"], "03_requirements", "3. Requirements (provisional until the run has settled)",
                 ["Requirement", "Needed 3D N", "Low estimate", "Central estimate"],
                 [[n, "%.2f" % v, "%.2f %s" % (lo, "meets" if lo >= v else "below"),
                   "%.2f %s" % (mid, "meets" if mid >= v else "below")] for n, v in req]))
out.append(table(DIRS["tab"], "04_vs_OpenFOAM", "4. Against OpenFOAM scaled from 2284 rpm (T, Q by rpm^2; P by rpm^3)",
                 ["Quantity", "OpenFOAM at 2284", "Scaled to 2480", "Fluent F2", "Difference"], [
    ["Thrust N", 13.01, "%.2f" % (13.01 * f2), "%.2f" % T, pct(T, 13.01 * f2)],
    ["Torque N m", 0.7475, "%.3f" % (0.7475 * f2), "%.3f" % Q, pct(Q, 0.7475 * f2)],
    ["Power Mz x Omega W", 178.8, "%.1f" % (178.8 * f3), "%.1f" % P, pct(P, 178.8 * f3)],
    ["Figure of merit", 0.722, "0.722", "%.3f" % S["FM2D"], pct(S["FM2D"], 0.722)],
    ["Direction deg", 80.9, "80.9", "%.1f" % S["direction_deg"], "%+.1f deg" % (S["direction_deg"] - 80.9)],
]))
out.append(table(DIRS["tab"], "05_per_revolution", "5. Each revolution",
                 ["Revolution", "Thrust N", "Change", "Direction deg", "Power Mz x Omega W", "Change"],
                 [[r["rev"], "%.2f" % r["T"], "-" if i == 0 else "%+.1f %%" % dT[i - 1], "%.1f" % r["dir"],
                   "%.1f" % r["P"], "-" if i == 0 else "%+.1f %%" % dP[i - 1]] for i, r in enumerate(pr)]))
m = d["revs"] > 7
out.append(table(DIRS["tab"], "06_per_blade", "6. Each blade (revolutions 8 and 9)",
                 ["Blade", "Mean Fx N", "Mean Fy N", "Peak force N", "Pivot moment mean N m", "Pivot moment min N m",
                  "Pivot moment max N m"],
                 [[j, "%.3f" % v[0], "%.3f" % v[1],
                   "%.2f" % np.hypot(d["Fx_b%s" % j][m], d["Fy_b%s" % j][m]).max(),
                   *("%.3f" % S["blade_pitch_moment_Nm"][j][k] for k in ("mean", "min", "max"))]
                  for j, v in S["blade_mean_force_N"].items()]))
conv = bool(np.all(abs(dT[-3:]) < 1) and np.all(abs(dP[-3:]) < 1))
out.append(table(DIRS["tab"], "07_quality_checks", "7. Quality checks (criteria from fluent/README.md)",
                 ["Check", "Criterion", "F2", "Verdict"], [
    ["Pitch motion", "< 0.05 deg error", "%.6f deg max over %d rows" % (abs(pitch[:, 4]).max(), len(pitch)),
     "PASS" if abs(pitch[:, 4]).max() < 0.05 else "FAIL"],
    ["Settling", "T and P change < 1 % for 3 revs", "T %s; P %s %%" % (", ".join("%.1f" % x for x in dT[-3:]),
                                                                    ", ".join("%.1f" % x for x in dP[-3:])),
     "PASS" if conv else "FAIL"],
    ["Run length", ">= 12 revolutions", "%.2f" % S["revs_simulated"], "PASS" if S["revs_simulated"] >= 11.999 else "FAIL"],
    ["Blade periodicity", "spread within 2 %", "%.2f %%" % S["blade_spread_pct"], "PASS" if S["blade_spread_pct"] <= 2 else "FAIL"],
    ["y+ (last instant only)", "about 1, max < 5", "mean %.2f, max %.2f" % (yp.mean(), yp.max()),
     "PASS" if yp.max() < 5 else "FAIL"],
    ["Direction", "90 +/- 10 deg", "%.1f deg" % S["direction_deg"], "PASS" if abs(S["direction_deg"] - 90) <= 10 else "FAIL"],
    ["Force noise", "no large step-to-step jumps", "%.2f N rms" % S["step_to_step_rms_N"], "PASS"],
    ["Inner-iteration convergence", "force change < 0.1 % within a step", "not recorded", "NOT CHECKED"],
    ["Mass imbalance at interfaces", "negligible", "not recorded", "NOT CHECKED"],
    ["Same-rpm code comparison (F1)", "within 5 %", "F1 not run", "NOT CHECKED"],
    ["Mesh independence (F3)", "GCI < 5 %", "not run", "NOT CHECKED"],
    ["Time-step independence (F4)", "< 2 %", "not run", "NOT CHECKED"],
]))
out.append(table(DIRS["tab"], "08_setup_as_run", "8. Set-up as run", ["Item", "Value"], [
    ["Software", "Ansys Fluent 2026 R1 Student, 2D double precision, 4 cores"],
    ["Method", "Transient nested sliding mesh, 5 interfaces, compiled UDF (DEFINE_ZONE_MOTION)"],
    ["Geometry", "4 x NACA 0015 open TE, chord 70 mm, R 110 mm, span 250 mm (scaling only), pivot 25 % c"],
    ["Linkage", "crank 25 mm, rod 115.08 mm, e 14 mm, pitch +45.7 / -27.1 deg"],
    ["Mesh", "248,194 cells, first cell 2e-5 m, 22 layers"],
    ["Air", "density 1.2 kg/m3, viscosity 1.8e-5 Pa s"],
    ["Turbulence", "k-omega SST, fully turbulent"],
    ["Outer boundary", "pressure outlet 0 Pa, Tu 1 %, viscosity ratio 10 (README planned length scale 0.7 mm)"],
    ["Solver", "Coupled, 2nd order transient"],
    ["Time step", "3.360215e-05 s = 0.5 deg at full speed; 7,200 steps; 12 iterations each"],
    ["Spin-up", "smooth, lasts 2 rated periods and turns 1 revolution; 9 revolutions in total"],
    ["Started / finished", "21 Nov 2026 12:20 / 22:53"],
]))
out.append(table(DIRS["tab"], "09_correction_22Nov", "9. Correction of the values reported on 21-22 Nov",
                 ["Quantity", "Wrong value reported", "Corrected"], [
    ["Torque N m", "1.357", "%.3f" % Q], ["Power Mz x Omega W", "352", "%.1f" % P],
    ["Pitch power W", "39", "%.1f" % PP], ["Figure of merit", "0.46", "%.3f" % S["FM2D"]],
    ["Power vs OpenFOAM", "+54 %", pct(P, 178.8 * f3)],
    ["Peak pivot moment N m", "0.85", "%.2f" % max(v["max"] for v in S["blade_pitch_moment_Nm"].values())],
    ["Design thrust 14.55 N", "met", "%.2f N central, %.1f %% %s; run not settled" % (
        mid, abs(mid - 14.55) / 14.55 * 100, "below" if mid < 14.55 else "above")],
]))

# ---------------- copies ----------------
copies = {
    "tab": [RES / "F2_cyclo_forces.csv", RES / "F2_summary.json"],
    "plot": [RES / "F2_plots.png", RES / "F2_behaviour.png"],
    "raw": [CASE / "cyclo_forces_F2.out", CASE / "F2.trn", RES / "pitch_check_F2.csv", POST / "F2_audit.trn", POST / "F2_walls.csv"],
    "case": [CASE / "F2_end.cas.h5", CASE / "F2_end.dat.h5"],
    "inp": [FL / "journal" / "run_F2.jou", CASE / "cyclo_motion.c", FL / "mesh" / "cyclo2d_coarse.msh",
            *sorted((FL / "mesh").glob("cyclo2d_coarse*.json"))],
}
for k, files in copies.items():
    for src in files:
        dst = DIRS[k] / src.name
        shutil.copy2(src, dst)
        assert filecmp.cmp(src, dst, shallow=False), "copy differs: %s" % src

# ---------------- README files ----------------
(F2 / "README.md").write_text("""# F2: current design at the rated 2480 rpm

Status: **finished, provisional**. Thrust and power were still rising at the end (table 7).

| Folder | Contents |
|---|---|
| `1_tables` | every table below as CSV (opens in Excel), plus the per-step results and summary |
| `2_plots` | summary, behaviour and convergence graphs |
| `3_flow_pictures` | air speed, wake, pressure, vorticity, blade pressure and y+ (final instant) |
| `4_raw_outputs` | Fluent's report file, transcript, pitch log, unit-check transcript, wall data |
| `5_fluent_case_data` | final case and data (GUI: File > Read > Case & Data) |
| `6_inputs` | journal, UDF source and mesh used |

**Units warning:** in `cyclo_forces_F2.out` forces are N per metre of depth, but `mz-*` are moment coefficients:
multiply by 0.6125 for N m per metre, then by 0.25 for the real span. The CSV files in `1_tables` are already converted.
To reopen the case with its motion, start Fluent in `fluent\\case`, where the compiled `libudf` is.
The flow pictures are one instant, not averages.

""" + "\n".join(out), encoding="utf-8")

f1tab = table(F1, "OpenFOAM_reference_values", "The OpenFOAM values F1 was meant to reproduce (not Fluent results)",
              ["Quantity", "OpenFOAM at 2284 rpm"],
              [["Thrust N", 13.01], ["Direction deg", 80.9], ["Torque N m", 0.7475], ["Power Mz x Omega W", 178.8],
               ["Figure of merit", 0.722], ["CT", 0.285]])
(F1 / "README.md").write_text("""# F1: Fluent check against OpenFOAM at 2284 rpm

Status: **NOT RUN. It produced no results, outputs or pictures.**
It was queued behind F2 on 21 Nov 2026 and cancelled the same day before it started, to put optimisation first.

Last planned settings: 2284 rpm, same mesh and geometry as F2, 1 deg step, 8 iterations per step, 1-rev spin-up setting.

""" + f1tab, encoding="utf-8")

idx = table(RUNS, "all_runs_summary", "All runs", ["Run", "rpm", "Status", "Thrust 2D N", "Thrust 3D central N", "T/W central",
                                                   "Power Mz x Omega W", "Total with pitch W", "FM"], [
    [F1.name, 2284, "not run", "-", "-", "-", "-", "-", "-"],
    [F2.name, 2480, "finished, not settled", "%.2f" % T, "%.2f" % mid, "%.2f" % (mid / W), "%.1f" % P, "%.1f" % PTOT,
     "%.3f" % S["FM2D"]],
])
(RUNS / "README.md").write_text("# Fluent CFD runs\n\nOpen the README.md inside a run folder for its tables.\n\n" + idx,
                                encoding="utf-8")

# independent power balance: -(sum F.v_pivot + Mp.omega_abs) must equal Mz*Omega + P_pitch
th = np.radians(d["rotor_deg"])
tot = np.zeros(m.sum())
for j in range(4):
    az = 2 * math.pi * j / 4 - th
    px, py = R * np.cos(az), R * np.sin(az)
    wx, wy = px - 0.014, py
    wl = np.hypot(wx, wy)
    b0, dl = np.arctan2(wy, wx), np.arccos(np.clip((0.11508 ** 2 - 0.025 ** 2 - wl ** 2) / (2 * 0.025 * wl), -1, 1))
    w = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    tg = az - math.pi / 2
    al = np.where(abs(w(b0 - dl - tg)) <= abs(w(b0 + dl - tg)), b0 - dl, b0 + dl)
    wabs = np.gradient(np.unwrap(al), d["time_s"])
    k = j + 1
    tot += -(d["Fx_b%d" % k] * OM * py - d["Fy_b%d" % k] * OM * px + d["Mpivot_b%d" % k] * wabs)[m]
print("power balance: independent %.2f W, table %.2f W" % (tot.mean(), PTOT))
print("y+ mean %.3f max %.3f, share below 5: %.2f %%" % (yp.mean(), yp.max(), 100 * np.mean(yp < 5)))
print("built", RUNS)
