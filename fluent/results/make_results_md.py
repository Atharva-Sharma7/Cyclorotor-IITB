"""Write fluent/RESULTS.md from the run summaries (27-11-2026). Every number is read from
fluent/results/<TAG>_summary.json (post_cyclo.py / post_cyclo_switch.py) and fluent/parts/<TAG>/run_info.json."""
import json
from pathlib import Path

F = Path(__file__).resolve().parent.parent
RES = F / "results"
RUNS = [  # tag, report name, purpose
    ("F1", "FL-F1", "code-to-code check vs OpenFOAM (2284 rpm)"),
    ("A_e13", "FL-A13", "offset study, e 13 mm"),
    ("A_e14", "FL-A14", "design baseline, e 14 mm"),
    ("A_e15", "FL-A15", "offset study, e 15 mm"),
    ("B_c60", "FL-B60", "chord study, 60 mm"),
    ("C_n5", "FL-C5", "blade-count study, 5 blades"),
    ("P_p33", "FL-P33", "pivot study, 33 % chord"),
    ("F2ext", "FL-F2ext", "design point (v21.1 speed) + time-step check; revs 1–9 at 1°/step × 8 it, revs 10–12 as listed"),
    ("A2_2485", "FL-A2-2485", "v21.3 thrust point (A2), continued from F2ext"),
    ("A2_2495", "FL-A2-2495", "v21.3 power point (A2), continued from F2ext"),
    ("W3", "FL-W3", "3 m/s wind along the thrust axis (updraft case); power still rising, FM not meaningful in a freestream"),
]


def step_text(tag):
    ri = F / "parts" / tag / "run_info.json"
    if not ri.exists():
        return "1°/step (case folder)"
    r = json.loads(ri.read_text())
    return "%g°/step × %d it" % (r["deg"], r["iters"])


rows, missing = [], []
for tag, name, what in RUNS:
    p = RES / ("%s_summary.json" % tag)
    if not p.exists():
        missing.append(name)
        continue
    s = json.loads(p.read_text())
    Pa, Pp = s["P_aero_W"], s["P_pitch_W"]
    fm = s["FM2D"] * Pa / (Pa + Pp) if s.get("FM2D") else float("nan")
    w = s["avg_window_revs"]
    rows.append("| %s | %s | %g | %s | %g | %g–%g | %.2f | %.1f | %.1f | %.1f | %.3f | %.1f° | %+.2f %% |" % (
        name, what, s["rpm"], step_text(tag), round(s["revs_simulated"], 2), w[0] + 1, w[1], s["T2D_N"], Pa, Pp, Pa + Pp,
        fm, s["direction_deg"], s["last_rev_change_pct"]))

a2 = {t: json.loads((RES / ("%s_summary.json" % t)).read_text()) for t in ("A2_2485", "A2_2495") if (RES / ("%s_summary.json" % t)).exists()}
lines = [
    "# Fluent results (CycloDrone-M2)",
    "",
    "Ansys Fluent 2026 R1 Student, 2D double precision, k-ω SST, sliding mesh, compiled motion UDF "
    "(`udf/cyclo_motion.c`; the A2 runs use `udf/cyclo_motion_switch.c`, identical except a speed switch). "
    "Mesh: wall-resolved O-grid, 248 k cells (`mesh/`). Air 1.2 kg/m³. Values are **2D, scaled to the 250 mm span**; "
    "3D thrust = T2D × k_T (0.95 central, 0.90–1.00 band). Means are time-weighted over the listed revolutions.",
    "",
    "Columns: thrust T2D (N); aerodynamic power P_aero = Mz·Ω (W); blade pitching power P_pitch (W); "
    "FM includes the pitching power; direction = atan2(Fx, Fy); last-rev = change of thrust between the last two revolutions.",
    "",
    "| Run | Purpose | rpm | Time step | Revs simulated | Revs averaged | T2D (N) | P_aero (W) | P_pitch (W) | P_total (W) | FM | Direction | Last-rev |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
] + rows + [""]
if missing:
    lines += ["Not yet available: %s." % ", ".join(missing), ""]
lines += [
    "## Design point for CAD v21.3 (A2)",
    "",
    "The rotor geometry of v21.3 is unchanged from v21.1 (blades, R 110, chord 70, span 250, pivot 25 %, crank 25, "
    "rod 115.08, e 14), so the v21.1 mesh and UDF are used as they are.",
    "",
    "- **Method.** A2_2485 and A2_2495 restart from the converged F2ext state (2480 rpm, 12 revolutions, 0.5°/step × 12 "
    "iterations) and continue for 3 revolutions at the new speed with the same settings; the first revolution after the "
    "switch is discarded and revolutions 14–15 are averaged. The time step is reset to 0.5° at the new speed. "
    "`journal/make_a2_runs.py` builds the run folders; `results/post_cyclo_switch.py` post-processes them.",
    "- **Check.** The 10-step test `parts/A2_smoke` (2495 rpm): the rotor advances exactly 0.5° per step from 4320.000°, "
    "and the blade pitch error stays 0.000000° every step (`parts/A2_smoke/pitch_check.csv`). The force shows a "
    "one-step transient at the switch (second-order time scheme with a new step size) and settles within 2 steps.",
]
for t, s in a2.items():
    lines.append("- **%s:** T2D %.3f N → 3D %.2f N at k_T 0.95 (band %.2f–%.2f N); P_aero %.1f W + P_pitch %.1f W; "
                 "T/W at 535.7 g: %.3f central, %.3f at k_T 0.90." % (
                     t, s["T2D_N"], 0.95 * s["T2D_N"], 0.90 * s["T2D_N"], s["T2D_N"], s["P_aero_W"], s["P_pitch_W"],
                     s["TW_3D_at_535_7g"]["central"], s["TW_3D_at_535_7g"]["low"]))
if not a2:
    lines.append("- Results: running (27 Nov); this file is updated when they finish.")
lines += [
    "",
    "## Files",
    "",
    "| Folder | Content |",
    "|---|---|",
    "| `journal/` | set-up template, run builders (`make_parts.py`, `make_a2_runs.py`), check journals |",
    "| `udf/` | `cyclo_motion.c` (motion + pitch check), `cyclo_motion_switch.c` (A2 speed switch) |",
    "| `mesh/` | meshes (`.msh.gz`) and their parameter files (`.json`); `make_mesh_fluent.py` |",
    "| `parts/<run>/` | per run: journals, `run_info.json`, force reports (`forces_partNN.out`, merged `cyclo_forces_<run>.out`), `pitch_check.csv`, `STATUS.txt` |",
    "| `runs/F2_2480rpm_current_design/` | the first design-point run with tables, plots and flow pictures |",
    "| `results/` | post-processing (`post_cyclo.py`, `merge_parts.py`), per-run `<run>_summary.json` and `<run>_cyclo_forces.csv`, figures (`report_figs/`), reports and `CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx` |",
    "| `scripts/` | report and figure builders (they use absolute paths on the original laptop, D:\\CYCLOROTOR_CLAUDE) |",
    "",
    "**Case and data files** (`.cas.h5` / `.dat.h5`, about 45 MB each, 3.2 GB in total) are not in git. "
    "Link: _to be added by the team (zip uploaded to Google Drive / OneDrive)_.",
    "",
]
(F / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
print("RESULTS.md: %d runs, missing %s" % (len(rows), missing or "none"))
