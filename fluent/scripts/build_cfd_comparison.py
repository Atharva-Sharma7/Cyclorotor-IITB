"""Report 1: OpenFOAM v14 vs Ansys Fluent 2026 R1 on the CycloDrone-M2 rotor (2D).
Numbers: fluent\\results (F1, A_e14, F2ext summaries and force CSVs);
OpenFOAM: Git_files\\Cyclorotor-IITB-main\\docs\\research\\CFD_results_v18.md and cfd\\og_prod\\case_meta.txt."""
import json
import sys
from pathlib import Path

import numpy as np
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Cm, RGBColor

sys.path.insert(0, str(Path(__file__).parent))
from docx_helpers import add_table, para, caption, picture

R = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\results")
FIG = R / "report_figs"
FLOW = Path(r"D:\CYCLOROTOR_CLAUDE\fluent\runs\F2_2480rpm_current_design\3_flow_pictures")
OUT = R / "CFD_Code_Comparison_OpenFOAM_vs_Fluent.docx"
rho, A = 1.2, 0.055


def load(t):
    return np.genfromtxt(R / ("%s_cyclo_forces.csv" % t), delimiter=",", names=True)


def win(d, a, b):
    dt = np.diff(np.concatenate([[0.0], d["time_s"]]))
    k = (d["revs"] > a) & (d["revs"] <= b)
    mu = {c: np.sum(d[c][k] * dt[k]) / np.sum(dt[k]) for c in ("Fx_tot", "Fy_tot", "P_aero_W", "P_pitch_W")}
    return float(np.hypot(mu["Fx_tot"], mu["Fy_tot"])), mu["P_aero_W"], mu["P_pitch_W"]


s1 = json.loads((R / "F1_summary.json").read_text())
T1, Pa1, Pp1 = win(load("F1"), 10, 12)
Q1 = Pa1 / (2284 * 2 * np.pi / 60)
Te, Pae, Ppe = win(load("A_e14"), 10, 12)
Tf, Paf, Ppf = win(load("F2ext"), 10, 12)
OF = dict(T=13.01, dir=80.9, Q=0.7475, P=178.8, FM=0.722, CT=0.285)
r = 2284 / 2480.0
pc = lambda a, b: 100 * (a - b) / b

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10.5)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin = s.bottom_margin = Cm(2.0)
for lvl, size in ((1, 14), (2, 12)):
    h = doc.styles["Heading %d" % lvl]
    h.font.name = "Calibri"
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1F, 0x3A, 0x68)

t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.LEFT
rr = t.add_run("CFD code comparison: OpenFOAM v14 and Ansys Fluent 2026 R1")
rr.bold, rr.font.size = True, Pt(18)
rr.font.color.rgb = RGBColor(0x1F, 0x3A, 0x68)
para(doc, "CycloDrone-M2 cyclorotor, 2D unsteady CFD at 2284 rpm, same geometry, same pitch law, same mesh layout", 11.5, italic=True)
para(doc, "Team VAYU CRAFT (TM-68617291604) · CycloProp Stage 2 supporting document · 26 November 2026", 9.5)

doc.add_heading("1. Summary", 1)
para(doc, "The rotor was computed twice, with two independent CFD codes: OpenFOAM v14 (the original production run) and "
          "Ansys Fluent 2026 R1 (run F1). Both runs model the same four-blade rotor at 2284 rpm. They use the same "
          "four-bar pitch schedule, the same 248,194-cell mesh layout and the same air properties. The solvers, time "
          "stepping and blade-motion implementation are different.")
add_table(doc, [
    ["Result (2D, 250 mm span, mean of revolutions 11-12)", "Fluent F1", "OpenFOAM", "Fluent - OpenFOAM"],
    ["Thrust", "%.2f N" % T1, "%.2f N" % OF["T"], "%+.1f %%" % pc(T1, OF["T"])],
    ["Thrust direction", "%.1f°" % s1["direction_deg"], "%.1f°" % OF["dir"], "%+.1f°" % (s1["direction_deg"] - OF["dir"])],
    ["Rotor torque", "%.3f N·m" % Q1, "%.4f N·m" % OF["Q"], "%+.1f %%" % pc(Q1, OF["Q"])],
    ["Aerodynamic power Mz × Ω", "%.1f W" % Pa1, "%.1f W" % OF["P"], "%+.1f %%" % pc(Pa1, OF["P"])],
    ["Thrust coefficient CT", "%.3f" % s1["CT"], "%.3f" % OF["CT"], "%+.1f %%" % pc(s1["CT"], OF["CT"])],
    ["Figure of merit (aero power only)", "%.3f" % s1["FM2D"], "%.3f" % OF["FM"], "%+.1f %%" % pc(s1["FM2D"], OF["FM"])],
], widths_cm=[7.2, 3.2, 3.2, 3.4])
para(doc, "")
para(doc, "**Verdict.** The two codes agree:")
para(doc, "• Thrust and CT are within **0.7 %**, and the thrust direction is within **1.6°**.", after=1)
para(doc, "• Torque and power are within **3.4 %**. Fluent is slightly more efficient.", after=1)
para(doc, "• These differences are well inside the ±5 % (thrust) and ±8 % (power) numerical allowance that the "
          "Stage 2 design band already carries.", after=1)
para(doc, "• Fluent also passes two internal checks:", after=1)
para(doc, "– Halving the time step changes the result by under 2 %.", after=1)
para(doc, "– Its results follow the expected rpm scaling within 1.4 %.", after=4)
para(doc, "So the 2D aerodynamic numbers in the Stage 2 design do not depend on the choice of CFD code or time step.")

doc.add_heading("2. Why a second code", 1)
para(doc, "The Stage 2 thrust, power and T/W are built on 2D unsteady CFD. Before this comparison, every CFD number "
          "came from one code (OpenFOAM). A second, independent commercial solver checks for errors that one code "
          "alone cannot reveal:")
for b in ["the blade-motion implementation, a different program in each code;",
          "the sliding-interface treatment;",
          "the pressure–velocity coupling;",
          "the post-processing."]:
    para(doc, "• " + b, after=1)
para(doc, "This is **verification**: it checks that the equations of the 2D model are solved correctly. It is not "
          "**validation**, which needs measured data from the real rotor. Validation remains the thrust-stand test "
          "BT-7 (section 7).")

doc.add_heading("3. Rotor and operating point (identical in both codes)", 1)
add_table(doc, [
    ["Item", "Value"],
    ["Blades", "4 × NACA 0015, chord 70 mm, pivot at 25 % chord, pivot radius R = 110 mm, span 250 mm (forces scaled from 2D)"],
    ["Pitch law", "Exact four-bar linkage, eccentric offset e = 14 mm, crank 25 mm, rod 115.08 mm: pitch +45.7° / −27.1°; "
                  "starting pitch of the four blades 45.14 / 10.59 / −26.41 / −3.92° in both codes"],
    ["Speed", "2284 rpm (Ω = 239.18 rad/s, tip speed 26.3 m/s, chord Reynolds number ≈ 1.2 × 10⁵)"],
    ["Air", "ρ = 1.2 kg/m³, kinematic viscosity 1.5 × 10⁻⁵ m²/s (Fluent: μ = 1.8 × 10⁻⁵ Pa·s); hover in still air"],
    ["Definitions", "Thrust = |mean force|; aero power = Mz × Ω (Mz = moment of all blade forces about the rotor axis); "
                    "FM = T^1.5 / (P √(2ρA)), A = 2R × span = 0.055 m²"],
], widths_cm=[3.2, 13.8])

doc.add_heading("4. The two set-ups", 1)
add_table(doc, [
    ["Item", "OpenFOAM (production run)", "Ansys Fluent (run F1)"],
    ["Version", "OpenFOAM Foundation v14, foamRun incompressibleFluid", "Ansys Fluent 2026 R1 Student, 2D double precision"],
    ["Pressure–velocity", "PIMPLE, 3 outer × 2 pressure correctors (+1 non-orthogonal)", "Pressure-based coupled solver"],
    ["Time scheme", "Backward (2nd order)", "Second-order implicit (dual time stepping)"],
    ["Time step", "Adaptive, max Courant 12: 0.05–0.28° of rotation per step (median 0.16°)",
     "Fixed 1° per step (7.30 × 10⁻⁵ s), 8 iterations per step"],
    ["Turbulence", "k-ω SST, low-Re wall treatment", "k-ω SST"],
    ["Mesh", "Gmsh O-grid, 248,194 cells: 22 wall layers, first cell 2 × 10⁻⁵ m (y⁺ ≈ 1), "
             "150 points per blade side; far field at 20 R",
     "Same generator settings: 248,194 cells, same O-grid layers and zones (rotor disc 0.178 m, blade discs 0.06 m, "
     "domain 2.2 m)"],
    ["Blade motion", "Exact pitch tables; moving zones with non-conformal couples",
     "Compiled UDF (cyclo_motion.c) solving the four-bar every step; nested sliding-mesh interfaces"],
    ["Pitch check", "Tables equal to the linkage solver", "Logged every step: pitch error 0.0000° against the four-bar target"],
    ["Spin-up", "Speed ramped over the first 2 revolutions", "Speed ramped over the first revolution"],
    ["Length and averaging", "12 rotor periods; time-weighted mean of the last 2 revolutions",
     "12 revolutions (4500 steps); time-weighted mean of revolutions 11–12"],
    ["Compute", "8 MPI ranks, 10.9 h", "4 processes, about 3.8 h"],
], widths_cm=[3.0, 7.0, 7.0])
para(doc, "")
para(doc, "Sources: OpenFOAM, docs/research/CFD_results_v18.md §2 and cfd/og_prod/case_meta.txt; Fluent, "
          "fluent/parts/F1 (journal, run_info.json, transcripts) and fluent/journal/setup_template.jou.", 9, italic=True)

doc.add_heading("5. Results", 1)
picture(doc, FIG / "C1_fluent_vs_openfoam.png", 16.5)
caption(doc, "Figure 1. Left: thrust per revolution in both codes; OpenFOAM's spin-up ramp is one revolution longer, "
             "so revolutions 1–4 differ. Both settle on the same level from revolution 6. Right: differences over the "
             "averaging window (revolutions 11–12).")
para(doc, "Convergence. Over its last four revolutions the Fluent thrust is 12.93, 12.93, 12.90 and 12.95 N. "
          "Revolution-to-revolution change is 0.46 %, and the four blades differ by 2.0 %. The OpenFOAM run "
          "ended at +0.04 % over its last two full revolutions, with blades within 1.2 %.")
para(doc, "Per-revolution thrust (N), 2D:")
f1rev = [win(load("F1"), k - 1, k)[0] for k in range(1, 13)]
ofrev = [2.44, 12.16, 10.64, 11.22, 11.92, 12.75, 12.89, 12.87, 12.83, 12.93, 13.01, 13.01]
add_table(doc, [["Revolution"] + [str(k) for k in range(1, 13)],
                ["Fluent F1"] + ["%.2f" % v for v in f1rev],
                ["OpenFOAM"] + ["%.2f" % v for v in ofrev]], size=8)

doc.add_heading("6. Supporting checks on the Fluent side", 1)
doc.add_heading("6.1 Speed scaling", 2)
picture(doc, FIG / "C2_rpm_scaling.png", 16.5)
caption(doc, "Figure 2. Fluent at 2284 and 2480 rpm against OpenFOAM scaled with rpm² (thrust) and rpm³ (power).")
add_table(doc, [
    ["Quantity", "Fluent A_e14 at 2480 rpm", "Scaled to 2284 rpm", "Fluent F1 at 2284 rpm", "F1 vs scaled"],
    ["Thrust (N)", "%.2f" % Te, "%.2f" % (Te * r ** 2), "%.2f" % T1, "%+.1f %%" % pc(T1, Te * r ** 2)],
    ["Aero power (W)", "%.1f" % Pae, "%.1f" % (Pae * r ** 3), "%.1f" % Pa1, "%+.1f %%" % pc(Pa1, Pae * r ** 3)],
    ["Pitching power (W)", "%.1f" % Ppe, "%.1f" % (Ppe * r ** 3), "%.1f" % Pp1, "%+.1f %%" % pc(Pp1, Ppe * r ** 3)],
    ["Total power (W)", "%.1f" % (Pae + Ppe), "%.1f" % ((Pae + Ppe) * r ** 3), "%.1f" % (Pa1 + Pp1),
     "%+.1f %%" % pc(Pa1 + Pp1, (Pae + Ppe) * r ** 3)],
], widths_cm=[3.4, 3.6, 3.2, 3.6, 2.4])
para(doc, "")
para(doc, "The rotor behaves as expected: thrust grows with the square of speed, and power with the cube, within 1.4 %. "
          "Scaled to 2480 rpm the same way, OpenFOAM gives 15.34 N. Fluent gives 15.39 N (1° steps) and 15.27 N "
          "(0.5° steps).")
doc.add_heading("6.2 Time step", 2)
picture(doc, FIG / "C3_time_step_check.png", 16.5)
caption(doc, "Figure 3. Fluent at 2480 rpm with 0.5° per step and 12 iterations (F2ext) against 1° per step and "
             "8 iterations (A_e14).")
add_table(doc, [
    ["2480 rpm, revolutions 11–12", "0.5° per step (F2ext)", "1° per step (A_e14)", "Difference"],
    ["Thrust (N)", "%.2f" % Tf, "%.2f" % Te, "%+.1f %%" % pc(Tf, Te)],
    ["Aero power (W)", "%.1f" % Paf, "%.1f" % Pae, "%+.1f %%" % pc(Paf, Pae)],
    ["Pitching power (W)", "%.1f" % Ppf, "%.1f" % Ppe, "%+.1f %%" % pc(Ppf, Ppe)],
    ["Total power (W)", "%.1f" % (Paf + Ppf), "%.1f" % (Pae + Ppe), "%+.1f %%" % pc(Paf + Ppf, Pae + Ppe)],
], widths_cm=[5.0, 4.0, 4.0, 3.0])
para(doc, "")
para(doc, "Halving the time step changes thrust by under 1 % and total power by under 2 %, so the 1° step used for the "
          "Fluent design studies is adequate. The fine step gives slightly less power for the same thrust, so the "
          "coarse-step design numbers are on the cautious side.")
doc.add_heading("6.3 Flow field", 2)
picture(doc, FLOW / "04_vorticity.png", 12.5)
caption(doc, "Figure 4. Fluent vorticity at 2480 rpm (one instant): attached flow on the upper and lower blades and the "
             "shed vortices crossing the rotor interior. The OpenFOAM snapshots (CFD_results_v18.md §3.4) show the "
             "same pattern.")

doc.add_heading("7. Why the small differences, and what the comparison does not show", 1)
para(doc, "**Likely contributors to the 3.4 % power difference.** These are not separately proven:")
for b in ["Time stepping. OpenFOAM ran with an adaptive Courant limit of 12 and three PIMPLE outer iterations, which "
          "left a small, zero-mean step-to-step oscillation in its force signal. Filtering that signal raises its "
          "mean power by 1.6 % (CFD_results_v18.md §3.3a). Fluent used a fixed 1° step with a fully coupled solver.",
          "Spin-up. The ramps differ (2 revolutions against 1), so the two runs reach the averaging window after "
          "different histories. Both are cycle-converged by then.",
          "Interfaces and discretisation. Non-conformal couples in OpenFOAM and mesh interfaces in Fluent, plus "
          "different default spatial schemes.",
          "Thrust is the less sensitive quantity, and it agrees to 0.7 %."]:
    para(doc, "• " + b, after=2)
para(doc, "**Blade pitching power: a finding from the Fluent runs.** The power Mz × Ω compared above has the same "
          "definition in both codes. It does not include the power the linkage needs to pitch the blades, which "
          "equals the pivot moment × the pitch rate, summed over the blades.")
para(doc, "• Fluent logs this term:", after=1)
para(doc, "– %.1f W at 2284 rpm (%.0f %% of the aero power);" % (Pp1, 100 * Pp1 / Pa1), after=1)
para(doc, "– %.1f W at 2480 rpm." % Ppf, after=1)
para(doc, "• The motor supplies it through the shaft, so the total shaft power is the sum of the two terms.", after=1)
para(doc, "• The Stage 2 report carries this total. Figures of merit marked 'aero' leave it out.", after=4)
para(doc, "**What remains open.** Both codes solve the same 2D model:")
for b in ["Neither code includes tip and end-frame effects. These enter the design through the 2D→3D factor band.",
          "Both codes use fully turbulent SST.",
          "Agreement between them therefore says nothing about the 3D correction.",
          "The thrust stand (BT-7) measures thrust and shaft power against speed, which calibrates that factor."]:
    para(doc, "• " + b, after=1)

doc.add_heading("8. Conclusion", 1)
para(doc, "Two independent CFD codes, run by different methods on the same rotor, give the same thrust within 0.7 %, the "
          "same direction within 1.6° and the same aerodynamic power within 3.4 %. Fluent's own time-step and "
          "speed-scaling checks agree within 2 %. The 2D CFD basis of the Stage 2 design is therefore verified "
          "independently of the code. The remaining uncertainty is the 2D→3D step, which the design already carries "
          "as a band and which the thrust stand will calibrate.")

doc.add_heading("Appendix: files", 1)
add_table(doc, [
    ["Content", "Location (project folder)"],
    ["Fluent F1 run: journals, transcripts, force file, pitch log", "fluent/parts/F1/"],
    ["Fluent results and plots", "fluent/results/F1_*, A_e14_*, F2ext_*; report_figs/"],
    ["Fluent comparison table (text)", "fluent/results/F1_OPENFOAM_COMPARISON.md"],
    ["Fluent motion UDF and set-up journal", "fluent/udf/cyclo_motion.c; fluent/journal/setup_template.jou"],
    ["OpenFOAM production case and results", "Git_files/Cyclorotor-IITB-main/cfd/og_prod/; docs/research/CFD_results_v18.md"],
    ["Figure script", "tools/tmp/make_report_figs.py; this document: tools/tmp/build_cfd_comparison.py"],
], widths_cm=[7.0, 10.0])

doc.save(OUT)
print("wrote", OUT)
