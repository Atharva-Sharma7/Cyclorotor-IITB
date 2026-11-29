"""Content of the fresh Stage 2 report. Every number comes from facts.py (t / v); figures from figures/."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import facts as F  # noqa: E402
from report.model import Bullets, Figure, Heading, PageBreak, Para, Table, TOC  # noqa: E402
from report.supplementary import PACKAGE  # noqa: E402

t = F.t
FIG = ROOT / "figures"
REPO = Path(__import__("os").environ.get("CYCLOPROP_REPO") or Path(__file__).resolve().parents[2])


def fig(name, width, caption, fid):
    return Figure(str(FIG / f"{name}.png"), width, f"Figure {fid}. {caption}", fid)


def H1(x):
    return Heading(x, 1)


def H2(x):
    return Heading(x, 2)


def H3(x):
    return Heading(x, 3)


def P(x, **k):
    return Para(x, **k)


SUBMISSION_DATE = "25 November 2026"


# ---------------------------------------------------------------------------------------------- front matter
def front():
    return [
        Para("CycloProp: Advanced UAV Propulsion Challenge", style="Title"),
        Para("Stage 2: Detailed CAE-Supported Design Report", style="Subtitle"),
        Heading("Team and Submission Information", 1, numbered=False, toc=False),
        Table(["Particular", "Details"], [["Team ID", "TM-68617291604"], ["Team Name", "VAYU CRAFT"],
                                          ["Date of Submission", SUBMISSION_DATE],
                                          ["Design Name / Version", "CycloDrone-M2: CAD v21.1 geometry with the v21.2 change package"]],
              widths=[1, 2.2], bold_first_col=True),
        Heading("Report Structure and Section Weightage", 1, numbered=False, toc=False),
        Table(["Section", "Weight"], [["1. Executive Design Summary", "5"], ["2. Stage 1 Baseline and Design Evolution", "8"],
                                      ["3. Updated Design Requirements and Architecture", "7"],
                                      ["4. Integrated Design Methodology and Workflow", "8"],
                                      ["5. Aerodynamic Modelling and CAE Analysis", "18"],
                                      ["6. Pitch Kinematics, Thrust Vectoring, and Control Logic", "12"],
                                      ["7. Structural Design and CAE Assessment", "14"],
                                      ["8. Powertrain, Actuation, and Electronics Selection", "8"],
                                      ["9. Design for Manufacturing and Assembly", "8"],
                                      ["10. Final Build-Ready Design Package", "7"],
                                      ["11. References, Data Traceability, and Design Integrity", "5"], ["Total", "100"]],
              widths=[3, 0.6]),
        PageBreak(),
        TOC(),
        PageBreak(),
    ]


# ---------------------------------------------------------------------------------------------- 1
def sec1():
    rows = [
        ["Rotor diameter", "220 (pivot circle); blade sweep 284", "mm", "Section 3, Figure 3.1"],
        ["Rotor width", "250", "mm", "Section 3"],
        ["Number of blades", "4", "-", "Section 3"],
        ["Blade chord", "70", "mm", "Section 3, Figure D.2"],
        ["Blade profile / airfoil", f"NACA 0015, pitch axis at 25 % chord", "-", "Section 3"],
        ["Operating RPM range", f"{t('rpm_band')} (2485-2505); watchdog {t('rpm_watchdog')}", "rpm", "Section 6.1, Figure 6.5"],
        ["Pitch amplitude / range", f"{t('pitch_top')} / {t('pitch_bot')} at e_eff 14 mm; trim window {t('trim_pitch_top')} top", "deg", "Section 6, Figure 6.2"],
        ["Maximum vectoring angle", "360 (continuous turntable)", "deg", "Section 6, Figures 6.3-6.4"],
        ["Predicted thrust", f"{t('T_2485_c')} at 2485 rpm (band {t('T_2485_band')}); 2D CFD + 3D factor", "N", "Section 5.3, Figure 5.5"],
        ["Predicted shaft power", f"{t('shaft_2495_c')} at 2495 rpm (band {t('shaft_2495_band')})", "W", "Sections 5.3 and 8"],
        ["Estimated electrical power", f"≈ {t('elec_2495_c')} central ({t('elec_2495_high')} at the high-power edge)", "W", "Section 8"],
        ["Estimated module mass", f"{t('mass_build_kg')} ({t('mass_build_g')} expected build with the three fixes; not yet weighed)", "kg", "Section 10, Table 10.3, Figures 10.4, D.3"],
        ["Estimated thrust-to-weight ratio", f"{t('tw_central')} central; {t('tw_low')} at the low edge (conditional, see below)", "-", "Table 10.2, Figure 10.4"],
        ["Primary manufacturing method", "CFRP wet lay-up in closed moulds, vacuum-bagged CFRP sandwich panels (CNC-routed), CNC aluminium, PA-CF prints; bought drive and bearings", "-", "Section 9"],
    ]
    return [
        H1("Executive Design Summary [5 Marks]"),
        fig("E_cad_iso", 3.8, "CycloDrone-M2 module, CAD v21.1 geometry (the v21.2 changes are internal and not visible). "
            "Four blades on a 220 mm pivot circle, belt drive on the upper plate, eccentric turntable and gearmotor below the rotor.", "1.1"),
        P(f"CycloDrone-M2 is a four-blade cyclorotor module. NACA 0015 blades (chord 70 mm, span 250 mm) pitch through an exact "
          f"four-bar linkage from one eccentric pin: {t('pitch_top')} at the top of the orbit and {t('pitch_bot')} at the bottom. "
          f"Turning the pin on a gearmotor-driven turntable steers the thrust through 360° at constant magnitude. A T-Motor V2812 "
          f"drives the rotor through a 5.5 : 1 belt, and a closed-loop governor holds {t('rpm_band')}."),
        P(f"At the lowest governed speed, 2485 rpm, the 2D CFD with the 3D factor predicts **{t('T_2485_c')}** "
          f"(band {t('T_2485_band')}). With the expected build mass of **{t('mass_build_g')}**, "
          f"T/W is **{t('tw_central')}** central and **{t('tw_low')}** at the low edge of the band. Stage 1 claimed {t('S1_T')} "
          f"at {t('S1_rpm')} and T/W {t('S1_TW')}; re-evaluated with LOM-1 (2D), that design gives {t('S1_reeval_T')}, so Stage 2 changed the rotor size, blade "
          f"section, pitch schedule, speed and every mass (Section 2)."),
        P(f"**Basis of the values.** Thrust and T/W are given at the lowest governed speed, 2485 rpm, with air density "
          f"1.20 kg/m³ and the expected build mass of {t('mass_build_g')}: CAD v21.2 with the three fixes adopted after the "
          f"22 Nov audit (2.0 mm rods, equal crank pins, iglidur X bushings), which are not yet drawn in the CAD, the "
          f"drawings or the BOM. The official T/W note lists the rotor blades, frame, pitch mechanism, motor, actuator "
          f"and associated mounting hardware; this mass also counts the ESC, wiring and hall sensor "
          f"({t('mass_offlist_g')}), which the note does not list, and on the official list alone the module is "
          f"{t('mass_official_g')} and T/W {t('tw_central_official')} / {t('tw_low_official')}. "
          f"Each value names its source: **2D CFD** (OpenFOAM), **LOM-1** (our tuned low-order rotor "
          f"model), hand and script calculations, FEA or maker data. No hardware has been built, so no value is a "
          f"measurement on this rotor. Appendix B explains the version names (v21.1, v21.2), the 22 Nov audit and the "
          f"symbols; Appendix D holds the full figure sets (flow fields, CAD views and drawings)."),
        Table(["Parameter", "Final Stage 2 Value", "Unit", "Evidence / Section Reference"], rows, widths=[1.35, 2.5, 0.55, 1.1],
              caption="Table 1.1. Final design summary (template table)"),
        H3("Top three reasons why the design is considered build-ready"),
        Bullets([f"**Thrust margin.** The central prediction is {t('over_10N_c')} above the 10 N requirement and the low edge "
                 f"{t('over_10N_low')}. The central T/W is above 2.5 at 2485 rpm; the low edge reaches 2.5 only under the "
                 f"conditions listed below (Section 5.3, Table 10.2).",
                 f"**Scripted definition, with its gaps listed.** {t('cad_solids')} CAD solids generated by script, a mass "
                 f"ledger, nine drawing sheets, a costed BOM with Indian suppliers and a build-and-test plan of "
                 f"{t('schedule_weeks')} (Sections 9 and 10). The open CAD items (the three fixes, the eccentric-pin clamp, the gearmotor "
                 f"mount and the mounting holes) are listed in Section 9.",
                 f"**Reproducible analysis.** CFD, kinematics, loads and sizing run from version-controlled scripts with "
                 f"{t('tests_count')} automated tests. The CFD numerics were checked for grid, time step, solver iterations and "
                 f"cycle statistics: thrust is settled, while power and force direction were still drifting slowly (Section 5.6)."]),
        H3("Top three remaining uncertainties or risks"),
        Bullets([f"**Thrust is predicted, not measured.** It is 2D CFD with an assumed 3D factor. The low-edge T/W "
                 f"{t('tw_low')} holds only if: the module is at most {t('mass_limit_g')}, which assumes that the balance "
                 f"masses ({t('d_bal_g')}) can be dropped after a balance check (if they stay: {t('mass_with_bal_g')} and T/W "
                 f"{t('tw_low_with_bal')}); the 3D thrust factor is at least {t('kT_needed')}, at the edge of the assumed "
                 f"{t('kT_low')}-{t('kT_high')} band (a first draft of the band went down to {t('kT_draft')}; Table 5.1 "
                 f"gives the reason for the change); the eccentric is "
                 f"trimmed; the governor holds ±10 rpm; and the air is no warmer than {t('air_limit_C')} at sea level. If the "
                 f"grid-only thrust uncertainty is as large as {t('U_T_gridonly')} (an inference), the low edge is "
                 f"{t('tw_low_gridonly')}. The thrust stand (BT-7) decides.",
                 f"**Drive and actuator margins miss the team's own rules.** Motor current is {t('motor_pct_c')} of the "
                 f"10-second rating at the central point and {t('motor_pct_high')} at the high-power edge (team rules "
                 f"{t('rule_motor')}). The ESC ({t('esc_pct_c')} / {t('esc_pct_high')} against {t('rule_esc')}), the belt at "
                 f"the high-power edge ({t('belt_sf_high')} against {t('rule_belt_high')}) and the throttle late in the pack "
                 f"({t('throttle_late')} against {t('rule_throttle')}) also miss them, and the pitch gearmotor has "
                 f"{t('act_m_uniform')} on its maximum-efficiency torque against a 2× rule. All are disclosed and gated by "
                 f"bench tests BT-11 and BT-8 (Sections 6 and 8).",
                 "**Structure and assembly need close-outs.** Several structural results are not yet established (crank, "
                 "turntable insert, spiders, blade-root foam, frame, rotor modes), and the 22 Nov audit found assembly steps that "
                 "do not work as drawn, such as the eccentric-pin clamp. These are listed with their re-runs and CAD fixes (Sections 7 and 9)."]),
    ]


# ---------------------------------------------------------------------------------------------- 2
def sec2():
    evo = [
        ["Rotor diameter", t("S1_D"), "220 mm (pivot circle)", "Yes", "Larger rotor reaches 10 N at lower speed and lower blade acceleration; room for a strong spar and crank"],
        ["Rotor width", t("S1_span"), "250 mm", "Yes", "Shorter span with a wider chord; flow area 0.042 → 0.055 m²"],
        ["Number of blades", t("S1_blades"), "4", "Yes", "Symmetric linkage loads and rotor balance; the measured Maryland quad rotor (Figure 5.8) also has four blades"],
        ["Blade chord/profile", f"{t('S1_chord')}, NACA 0012", "70 mm, NACA 0015, pivot at 25 % chord", "Yes", "The 10.5 mm section houses an 8 × 6.4 mm CFRP spar; c/R 0.64 lies in the measured optimum 0.5-0.8 [3]"],
        ["Operating RPM range", t("S1_rpm"), f"{t('rpm_band')} (governed)", "Yes", f"Thrust margin at {t('rpm_frac_S1')} of the Stage 1 speed; governed band set in v21.2"],
        ["Pitch law / amplitude", "±20° sinusoid", f"four-bar {t('pitch_top')} / {t('pitch_bot')} (first harmonic {t('pitch_h1')})", "Yes", "The inflow uses about 15° of a ±20° schedule; asymmetric schedules of the 45°/25° class gave the best power loading in measurements on MAV rotors, at lower Reynolds numbers than ours [2]"],
        ["Pitch mechanism", "eccentric ring with push-rods; linear actuator", "exact four-bar on one eccentric pin; gearmotor-driven turntable", "Yes", "Same principle, refined: an exact linkage and continuous 360° steering at constant speed"],
        ["Motor / actuator choice", "≈ 270 KV direct drive; micro linear actuator", "V2812 KV925 + 5.5 : 1 belt + 55 A ESC; Pololu #5200 380 : 1 + 68T/15T", "Yes", "Named parts sized on the CFD duty; margins disclosed (Section 8)"],
        ["Predicted thrust", f"{t('S1_T')} at {t('S1_rpm')} (fixed lift coefficient)", f"{t('T_2485_c')} at 2485 rpm (band {t('T_2485_band')})", "Yes", "Method changed: 2D CFD with an assumed 3D factor band replaces the fixed coefficient (Section 5)"],
        ["Predicted power", f"{t('S1_P')} shaft", f"{t('shaft_2495_c')} shaft at 2495 rpm (band {t('shaft_2495_band')})", "Yes", "CFD input power including blade-pitching work, 3D factor, 10 % losses"],
        ["Estimated module mass", f"{t('S1_mass')} (estimate)", f"{t('mass_build_g')} expected build", "Yes", "CAD solids, catalogue parts, estimated build items and the v21.2 fixes (Figure D.3)"],
        ["Estimated T/W ratio", t("S1_TW"), f"{t('tw_central')} central / {t('tw_low')} low edge", "Yes", "CFD thrust over the expected mass"],
        ["Material / manufacturing", "CF spar + foam/balsa blades; Al 6061 end discs and frame; Al 7075 Ø4 shaft; steel push-rods", "CFRP-skinned foam blades on CFRP tube spars; CFRP sandwich spiders and plates; CFRP 20 × 17.5 shaft; CNC Al; PA-CF", "Yes", "Stiffness per gram for the loads found by FEA"],
    ]
    assum = [
        ["1. Air density 1.225 kg/m³", "Revised", "All CFD and predictions use 1.20 kg/m³, 2 % lower and conservative for thrust; the tests correct to the measured density", "CFD case files; build-and-test plan"],
        ["2. Lift coefficient 0.9 × thrust factor 0.5", "Rejected", "The rotor inflow reduces the effective incidence; the Stage 1 geometry gives " + t("S1_reeval_T") + " at " + t("S1_rpm") + " in LOM-1 (2D)", "Stage 1 re-evaluation note; Figure 2.1"],
        ["3. Profile drag coefficient 0.03", "Revised", "Cyclic pitching raises profile drag; LOM-1 is tuned with 0.05-0.12 and the CFD resolves it directly", "Aerodynamic findings note"],
        ["4. Motor 85 %, ESC 95 %, 10 % mechanical loss", "Retained (updated)", f"Motor + ESC 0.80, belt 0.95, 10 % tare: {t('shaft_2495_c')} shaft and ≈ {t('elec_2495_c')} electrical at 2495 rpm", "Section 8"],
        ["5. Component masses are first estimates", "Completed", f"Replaced by CAD solids, catalogue masses and an itemised ledger: {t('S1_mass')} → {t('mass_build_g')}", "Figure D.3; Section 10"],
    ]
    openq = [
        ["1. Check the lift coefficient and thrust factor with BEMT, CFD or test", "LOM-1 and 2D URANS on a wall-resolved O-grid, with grid, time-step and solver checks", f"{t('T2D_2284')} (2D) at 2284 rpm → {t('T_2485_c')} (3D band) at 2485 rpm", "3D factor assumed; thrust stand BT-7"],
        ["2. Detail the cam/ring geometry and confirm the pitch waveform", "Exact four-bar solver checked against the CAD; clearance sweeps", f"{t('pitch_top')} / {t('pitch_bot')}, identical in solver and CAD (Figure 6.2)", "Pitch measured on the rig (BT-8); rod centres ±0.05 mm"],
        ["3. FEA of blade, hub and end discs", "CalculiX models of blade, crank, insert, frame and rotor cage", "Spar fatigue 2.52 meets 1.5; several other results not yet established (Table 7.2)", "Re-runs before the build (Section 7.2)"],
        ["4. Confirm motor, ESC and actuator from datasheets", "Maker data at the rated torque and speed", "V2812 + BLITZ E55 + Pololu #5200 selected; team-rule margins not met and disclosed", "BT-11 (motor), BT-8 (actuator)"],
        ["5. Vibration and balance", "Rotor beam model with gyroscopic modes; balance grade G6.3", "The stored vibration margin is not valid (audit); the model is to be rebuilt", "Run-up test BT-6 after the re-run"],
        ["6. Bearing life under combined loads", "ISO 281 with the linkage loads", "L10 about 3,900 h (estimate) against the 500 h target", "One updated load set (Section 7)"],
    ]
    return [
        H1("Stage 1 Baseline and Design Evolution [8 Marks]"),
        P("Stage 1 (CycloDrone-M1) set the concept that Stage 2 keeps: one eccentric point drives the cyclic pitch of all blades, "
          "and one slow actuator turns that point to steer the thrust through 360° at constant speed. Re-running the Stage 1 "
          "geometry with the Stage 2 tools showed that its thrust estimate was about twice too high, because the fixed lift "
          "coefficient ignored the air drawn through the rotor. Figure 2.1 compares the Stage 1 claim, the re-evaluated Stage 1 "
          "design and the Stage 2 design; Table 2.1 lists every change and its reason."),
        fig("N13_evolution", 6.4, f"Stage 1 claim, Stage 1 design re-evaluated with the Stage 2 tools (LOM-1, 2D), and the Stage 2 "
            f"design (2D CFD + 3D factor at 2485 rpm, error bars to the low edge). Stage 2 mass is the expected build, "
            f"{t('mass_build_g')}.", "2.1"),
        Table(["Item", "Stage 1 Value / Approach", "Stage 2 Value / Approach", "Change Made?", "Reason / Evidence"], evo,
              widths=[1.0, 1.25, 1.55, 0.6, 2.1], caption="Table 2.1. Stage 1 baseline against the Stage 2 design", font_size=8),
        H2("Stage 1 Assumptions Revisited"),
        Table(["Stage 1 Assumption", "Retained / Revised / Rejected", "Reason", "Supporting Evidence"], assum,
              widths=[1.4, 0.8, 2.6, 1.1], caption="Table 2.2. Stage 1 assumptions", font_size=8),
        H2("Stage 1 Open Questions Addressed"),
        Table(["Open Question from Stage 1", "How Addressed in Stage 2", "Result / Evidence", "Remaining Uncertainty"], openq,
              widths=[1.4, 1.6, 1.8, 1.2], caption="Table 2.3. Stage 1 open questions", font_size=8),
    ]


# ---------------------------------------------------------------------------------------------- 3
def sec3():
    req = [
        ["Thrust", ">= 10 N", f"{t('T_2485_c')} at 2485 rpm", f"Predicted to meet (2D CFD + 3D factor): central {t('over_10N_c')} above 10 N, low edge {t('T_2485_low')} ({t('over_10N_low')}); 10 N is reached at {t('rpm_10N')}. Not yet measured."],
        ["Thrust-to-weight ratio", "> 2.5", f"> 2.5 (team floor {t('tw_team')})", f"Central {t('tw_central')} ({t('tw_margin_c')}). Low edge {t('tw_low')} ({t('tw_margin_low')}), conditional: module ≤ {t('mass_limit_g')} (balance masses dropped), k_T ≥ {t('kT_needed')}, eccentric trimmed, governor ±10 rpm, air ≤ {t('air_limit_C')}; {t('tw_low_gridonly')} if the grid-only thrust uncertainty is {t('U_T_gridonly')}. On the official list alone ({t('mass_official_g')}, without the ESC, wiring and hall sensor): {t('tw_central_official')} / {t('tw_low_official')}; spare {t('mass_spare_official_g')}, air ≤ {t('air_limit_official_C')}. The team floor {t('tw_team')} is not met at the low edge."],
        ["Rotor type", "Cycloidal rotor with blade-pitch variation", "4-blade cyclorotor, four-bar cyclic pitch", f"Met in CAD and in the linkage solver: {t('pitch_top')} / {t('pitch_bot')}"],
        ["Thrust vectoring", "Required", "360° direction control at constant thrust", "Kinematics: the thrust direction follows the turntable 1 : 1 with an offset φ₀; steering to be measured in BT-8"],
        ["Design outcome", "Build-ready CAE-supported design", "CAD, CFD, FEA and kinematics linked and scripted", "Aerodynamic and kinematic analyses done (CFD power and direction still drifting slightly); structural re-runs and CAD fixes open (Sections 7 and 9)"],
        ["Manufacturability", "Practical for subsequent prototype build", "Team processes plus outsourced CNC", f"Planned (build-and-test plan of {t('schedule_weeks')}); drawings need critical tolerances and plate holes before release"],
    ]
    return [
        H1("Updated Design Requirements and Architecture [7 Marks]"),
        Table(["Requirement / Target", "Challenge Target", "Final Team Target", "Status / Comment"], req,
              widths=[1.1, 1.1, 1.3, 3.0], caption="Table 3.1. Requirements and status", font_size=8),
        H3("Final design architecture"),
        fig("E_architecture", 5.4, "Module architecture with labelled parts (CAD v21.1 render; labels updated for v21.2). "
            "", "3.1"),
        Bullets([
            "**Rotor.** Four NACA 0015 blades (chord 70 mm, span 250 mm) on 8 × 6.4 mm CFRP tube spars at a 110 mm radius. "
            "Two CFRP-foam sandwich spiders carry the spars in greased iglidur X bushings and are bonded to aluminium hubs on a "
            "20 × 17.5 mm CFRP shaft.",
            "**Pitch control.** Each spar carries a 25 mm 7075 crank. A 115.08 mm CFRP rod (2.0 mm quasi-isotropic plate, ball-bearing "
            "eyes) joins each crank pin to one hardened Ø4 mm eccentric pin below the rotor. The four crank pins are equal.",
            "**Thrust steering.** The eccentric pin sits in a slotted 6061 insert (offset 10-16 mm, pre-set and trimmed; the clamp that holds the pin after trimming is an open design item, Figure 9.2) in a "
            "PA-CF 68-tooth turntable on a 6800 bearing, turned by a Pololu #5200 380 : 1 gearmotor with encoder through a "
            "15-tooth pinion (4.53 : 1).",
            "**Drive and bearings.** The V2812 motor on four aluminium standoffs drives an 88-tooth shaft pulley from a 16-tooth "
            "pulley through a 12 mm 2MGT belt (5.5 : 1). Two SKF 61804 bearings sit 70 mm apart in a 6061 cartridge with a "
            "stepped spacer; the rotor hangs from them.",
            "**Frame and mounting.** Two CFRP sandwich side plates, three CFRP standoffs and three CFRP struts from the cartridge "
            "collar to the standoff tops. Mounting bosses are on both plates; the vehicle mounting holes and inserts are an "
            "open design item (Figure 9.2)."]),
        H3("How the rotor makes thrust"),
        P(f"Figure 3.2 draws the blades at twelve positions around the orbit, each at the pitch the four-bar gives it there, "
          f"with the mean force on a blade at that position from the production CFD. The pitch is highest near the top "
          f"({t('pitch_top')}) and most negative near the bottom ({t('pitch_bot')}). In the quarter after the top "
          f"(ψ ≈ 15-75°) the force on the blade points down, against the thrust, by up to {t('blade_down_N')} along the "
          f"thrust axis. Around ψ ≈ 90° the blade carries its largest force, {t('blade_side_N')}, pointing almost straight "
          f"inward. Through most of the lower half (ψ ≈ 105-255°) the force points up and inward, with up to "
          f"{t('blade_up_N')} along the thrust axis, and near ψ ≈ 285-360° it is small. Averaged over a turn, each blade "
          f"gives {t('blade_mean_N')} along the thrust axis (2D-equivalent): what the upward lobe leaves after the downward "
          f"one. The four blades together give a net force {t('tilt_2284')} off the design axis, and the downwash leaves the "
          f"rotor on the opposite side."),
        fig("N1_orbit", 5.0, "How the rotor makes thrust: blade outlines at twelve positions ψ with their four-bar pitch θ, and "
            "the mean 2D CFD force on a blade at each position (2284 rpm, last two turns, 2D-equivalent for the 250 mm span). "
            "Display frame: thrust axis vertical, rotor turning clockwise.", "3.2"),
    ]


# ---------------------------------------------------------------------------------------------- 4
def sec4():
    tools = [
        ["Kinematics", "Python linkage solver (exact four-bar, LOAD-1 link loads)", "radius, crank, rod, offset, turntable angle; blade inertia", "pitch against azimuth, rates, link and pin loads, steering map", f"Equals the CAD pitch range; part of the {t('tests_count')} automated tests"],
        ["Aerodynamics", "OpenFOAM v14 2D URANS (k-ω SST, wall-resolved O-grid, exact pitch tables); LOM-1 (tuned low-order model)", "geometry, CAD pitch table, rpm, ρ 1.20 kg/m³", "thrust, input power (orbital + pitching), direction, blade loads, flow fields", f"Grid, time step, outer iterations and statistics: U_T {t('U_T')}, U_P {t('U_P')}; level check against measured rotors"],
        ["Structural analysis", "Gmsh + CalculiX 2.23: solid and beam models, rotor modes", "CAD geometry; spin, aero, linkage and belt loads", "stresses, deflections, modes, bearing loads", "Beam vs hand formula 0.3 %; force balance 2 %; superseded runs listed for re-run (Section 7)"],
        ["Mass / T-W estimation", "CAD mass function and an itemised ledger", "CAD solids, density table, catalogue masses, estimated build items", "module and rotating mass, T/W, mass limit", f"Ledger sums re-added: {t('mass_cad_g')} CAD, {t('mass_build_g')} expected"],
        ["Powertrain sizing", "Motor current model, Gates belt method, ISO 281 bearings", "CFD shaft power, KV, ratios, maker ratings", "current, ESC load, belt factor, bearing life", "Maker data: 41.4 A (10 s), 1.16 A no-load"],
        ["DFMA", "Process plan, ISO 286 fits, jigs, BOM", "CAD parts, suppliers, tolerances", "process per part, assembly order, cost", "Every CAD solid has a BOM line; assembly order corrected after the audit"],
    ]
    return [
        H1("Integrated Design Methodology and Workflow [8 Marks]"),
        fig("E_workflow", 5.4, "Design workflow: tools, forward data flow and the feedback loops that changed the design. "
            "", "4.1"),
        P("Figure 4.1 shows the tools, the forward data flow and the loops that sent results back into the design; Table 4.1 "
          "lists each tool with its inputs, outputs and checks."),
        Table(["Sub-domain", "Tool / Code / Method", "Main Inputs", "Main Outputs", "How Verified / Checked"], tools,
              widths=[0.9, 1.6, 1.3, 1.3, 1.6], caption="Table 4.1. Tools, inputs, outputs and checks", font_size=8),
        H3("How results in one sub-domain changed the others"),
        Bullets([
            "**Aerodynamics → speed → structure.** Screening CFD set the first rated speed; the production CFD and the margin "
            f"study moved it to the governed {t('rpm_band')}. Earlier speed changes re-ran the spin loads, the shaft and the "
            "vibration window; the governed band keeps the 2505 rpm top, so the checks made at that speed still apply, "
            "although the rotor vibration model itself must be rebuilt (Section 7.2).",
            "**Aerodynamics → powertrain.** The CFD duty set the belt ratio. When the power was corrected to include the work of "
            f"pitching the blades ({t('P2D_2284_pitch')} of the {t('P2D_2284')} at 2284 rpm), the motor load rose to "
            f"{t('motor_pct_c')} of its 10-second rating; the drive was kept and disclosed rather than replaced, because the "
            f"compliant package (a V3115 motor with a larger ESC) adds {t('d_drive_pkg_g')} and would take the low-edge T/W below 2.5.",
            "**Kinematics ↔ structure.** The linkage model gives a steady force on the eccentric pin. FEA showed that the rotor and "
            "frame flex under it and open the working offset, so the bearings moved 70 mm apart, struts were added, and the "
            "offset is pre-set statically and trimmed to 14.0-14.4 mm at 2495 rpm.",
            f"**Structure and powertrain → mass → T/W.** Every change is booked in the mass ledger. The v21.2 mass cuts and the "
            f"governed speed recovered the low-edge T/W. The three audit fixes then add {t('d_rods_g')} (rods) and "
            f"{t('d_pins_g')} (pins) and, if a balance check allows, remove the balance masses ({t('d_bal_g')}), giving "
            f"{t('mass_build_g')} and T/W {t('tw_central')} / {t('tw_low')}.",
            "**22 Nov audit → design.** A ten-discipline review on 22 Nov, run with Claude Code (Section 11), corrected the power "
            "pipeline and found the rod buckling, pivot-bushing and unequal-pin issues that the v21.2 fixes are meant to "
            "close (Sections 7 and 9)."]),
    ]


# ---------------------------------------------------------------------------------------------- 5
def sec5():
    meth = [
        ["Method used", f"2D unsteady RANS (URANS) of the rotor mid-span section with the exact four-bar pitch history. Forces are scaled to the 250 mm span and corrected to 3D with an assumed factor band taken from published 2D/3D results [5]. With the pitching work included, the resulting 3D figure of merit ({t('FM_3D')}) lies below the range measured on other cyclorotors of different geometry ({t('FM_meas')}; [2], [4]), so no validation is claimed from it. LOM-1, a tuned low-order rotor model, is used for fast sweeps."],
        ["Software / code", "OpenFOAM Foundation v14 (incompressibleFluid, k-ω SST) and Gmsh 4.15. The team's Python scripts write the case and the motion tables and compute the forces and the input power; LOM-1 is also in Python (Appendix A)."],
        ["Geometry used", f"4 × NACA 0015 (blunt trailing edge), chord 70 mm, radius 110 mm, span 250 mm, pivot at 25 % chord; exact CAD pitch table {t('pitch_top')} / {t('pitch_bot')} at e 14 mm. Rotor zone r 0.178 m, blade zones r 0.06 m, far field r 2.2 m (20 R) (Figure 5.1)."],
        ["Boundary / operating conditions", f"Hover in still air; ρ 1.20 kg/m³, ν 1.5 × 10⁻⁵ m²/s; far field at total pressure p₀ = 0 with pressureInletOutletVelocity; moving no-slip blade walls; non-conformal interfaces between the zones. Production at 2284 rpm (U_tip {t('Utip_2284')}, chord Reynolds number {t('Re_chord')}), check at 1880 rpm. Fully turbulent k-ω SST; {t('cells_prod')} cells, first-cell y⁺ {t('yplus')}; maxCo 12; 12 turns including a 2-turn smooth spin-up."],
        ["Verification checks", f"Finer O-grid ({t('cells_medium')} cells, turns 7-8): thrust {t('medium_dT')}, power {t('medium_dP')}. Half time step: {t('dt_dT')} / {t('dt_dP')}. Six outer iterations: {t('outer_dT')} / {t('outer_dP')}. Cycle statistics: {t('U_T_stat')} / {t('U_P_stat')}. Root-sum-square U_T {t('U_T')}, U_P {t('U_P')} (Figure 5.7). A full re-run reproduces the production result within {t('rerun_dev')}. Power was still rising at the end of the run ({t('power_drift')} from turns 7-8 to 11-12, thrust {t('thrust_drift')}) and the force direction drifted ({t('dir_drift')}): thrust is settled, but power and direction are not fully converged, and the 8-turn 1880 rpm power may be low by a similar amount."],
        ["Limitations", f"No tip or end-frame effects in 2D: the 3D factor (thrust {t('kT_low')}-{t('kT_high')}, power {t('kP_high')}-{t('kP_low')}) is an assumption. Fully turbulent flow at Re 1.2 × 10⁵ and URANS treatment of dynamic stall. The grid comparison also changed the time step, so the grid-only thrust uncertainty may be larger ({t('U_T_gridonly')}, inference). The thrust edge of the band was narrowed from {t('kT_draft')} to {t('kT_low')} in revision, before the grid study and without reference to its result. The {t('kT_low')} is the lowest 3D-to-2D thrust ratio in [5] ({t('kT_pub_min')}, closed ends) less {t('kT_model_pct')} for the model error of 2D URANS; the first-draft edges (thrust {t('kT_draft')}, power {t('kP_draft')}) had no such anchor and would give a 3D figure of merit of {t('FM_3D_draft')}, against {t('FM_3D_low')} for the revised edges and {t('FM_meas')} measured on other cyclorotors. Not validated against this rotor; the thrust stand (BT-7) does that."],
    ]
    matrix = [
        ["P1 production", "2284", "e 14 mm (+45.7 / −27.1°)", f"2D URANS, {t('cells_prod')} cells, 12 turns", "design thrust and power", f"{t('T2D_2284')} (2D); {t('P2D_2284')} = {t('P2D_2284_orb')} orbital + {t('P2D_2284_pitch')} pitching; FM {t('FM_2D')} (2D)"],
        ["P1 re-run", "2284", "same", "same", "reproducibility, restart source", f"within {t('rerun_dev')} of P1"],
        ["P2 finer grid", "2284", "same", f"{t('cells_medium')} cells, 8 turns", "grid study", f"{t('medium_dT')} thrust, {t('medium_dP')} power (turns 7-8)"],
        ["P3 half time step", "2284", "same", "restart, maxCo 6", "time-step check", f"{t('dt_dT')} / {t('dt_dP')}"],
        ["P4 six outer iterations", "2284", "same", "restart", "solver check", f"{t('outer_dT')} / {t('outer_dP')}"],
        ["P5", "1880", "e 14 mm", f"{t('cells_prod')} cells, 8 turns", "speed scaling", f"{t('T2D_1880')}, {t('P2D_1880')}"],
        ["S1-S3 screening", "1880", f"B0: e 14, rod {t('L_B0')}; E15: e 15, rod {t('L_E15')}; E16: e 16, rod {t('L_E16')}", f"{t('cells_screen')}-cell mesh without near-wall layers", "pitch-schedule screening", f"{t('T_B0')} / {t('T_E15')} / {t('T_E16')}; {t('P_B0')} / {t('P_E15')} / {t('P_E16')}"],
        ["L1 LOM-1", "1500-3000", "e 10-16 mm at fixed rod; turntable 0-360°", "low-order, tuned", "sweeps", "Figures 5.6, D.10"],
    ]
    outputs = [
        ["Thrust prediction", f"{t('T2D_2284')} (2D) at 2284 rpm → {t('T3D_2284_c')} in 3D (band {t('T3D_2284_band')}). Scaled with rpm² and the offset-speed coupling: {t('T_2485_c')} at 2485 rpm (band {t('T_2485_band')}); 10 N at {t('rpm_10N')} (Figure 5.5)."],
        ["Power prediction", f"{t('P2D_2284')} 2D input power at 2284 rpm, including {t('P2D_2284_pitch')} of blade-pitching work. With the 3D power factor {t('kP_c')} (band {t('kP_high')}-{t('kP_low')}), {t('tare_pct')} losses and U_P {t('U_P')}: {t('shaft_2284_c')} shaft at 2284 rpm and {t('shaft_2495_c')} at 2495 rpm (band {t('shaft_2495_band')}); electrical ≈ {t('elec_2495_c')} (belt 0.95, motor + ESC 0.80)."],
        ["Aerodynamic loading", f"Each blade pushes down in the quarter after the top (up to {t('blade_down_N')} against the thrust) and up through most of the lower half (up to {t('blade_up_N')}; instantaneous peaks {t('blade_peak')}); its largest force, {t('blade_side_N')}, points inward at ψ ≈ 90°. Averaged over a turn each blade gives {t('blade_mean_N')} along the thrust axis (2D-equivalent), and the mean forces of the four blades agree within {t('blade_spread')} (Figures 3.2, 5.2). The blade loads feed the linkage and structural models."],
        ["Flow / pressure / force plots", "Figures 5.2-5.4 here; Appendix D adds the start-up turn (Figure D.6) and the speed, pressure and vorticity at eight rotor positions (Figures D.7-D.9)."],
        ["Sensitivity", f"Speed: thrust scales with rpm² and power with rpm³; the two production-grid CFD points (1880 and 2284 rpm) follow both within {t('speed_scale_dev')} (Figure 5.5). Pitch amplitude: at a fixed rod, LOM-1 thrust rises up to the e 14 mm schedule and then flattens while power keeps rising; the screening CFD (each case with its own rod length) gains {t('scr_dT_e15')} thrust for {t('scr_dP_e15')} more power from e 14 to e 15 mm and then flattens (Figure 5.6)."],
        ["Confidence statement", f"The 2D thrust is numerically verified (U_T {t('U_T')}); power (U_P {t('U_P')}) and force direction were still drifting slowly. The 3D factor is an assumption from other rotors. In the level check (Figure 5.8) our non-dimensional thrust lies between those of the two measured Maryland rotors, and per unit solidity it is about half of theirs. No same-geometry measurement exists; the thrust stand (BT-7) calibrates the band."],
    ]
    return [
        H1("Aerodynamic Modelling and CAE Analysis [18 Marks]"),
        H2("Aerodynamic Methodology"),
        P("A cyclorotor blade sees large, fast changes of incidence and a curved oncoming flow, so quasi-steady blade-element "
          "models miss part of its lift. We therefore solve the unsteady flow around all four moving blades in 2D, with the "
          "exact pitch history of our linkage, and use a low-order model only for fast trends. Each blade sits in its own "
          "circular mesh zone that rotates with the rotor and pitches about the blade pivot; these zones slide inside a rotor "
          "zone that turns at the rotor speed, coupled by non-conformal interfaces (Figure 5.1; the motion definition is in "
          "Figure D.4)."),
        Table(["Item", "Details"], meth, widths=[1.1, 5.0], caption="Table 5.1. Aerodynamic methodology (template table)", font_size=8),
        fig("N2_cfd_setup", 6.6, f"CFD set-up. (a) Domain and boundary conditions (schematic, not to scale). (b) Whole mesh, "
            f"{t('cells_prod')} cells. (c) Rotor region with the four blade O-grids. (d) Blade 1 O-grid. (e) Trailing edge with "
            "the structured wall layers (first cell 2 × 10⁻⁵ m). Production case, t = 0.3152 s.", "5.1"),
        H2("Simulation / Calculation Matrix"),
        Table(["Case", "RPM", "Pitch / Phase Setting", "Model Fidelity", "Purpose", "Output"], matrix,
              widths=[0.9, 0.55, 1.4, 1.2, 0.9, 1.9], caption="Table 5.2. Simulation and calculation matrix", font_size=7.6),
        P("The screening cases set the pitch schedule but are not used for the design values: they ran on a mesh without "
          "near-wall layers, and the 15 mm and 16 mm cases also changed the rod length, so their differences are not pure "
          "offset effects."),
        H2("Required Aerodynamic Outputs"),
        Table(["Output", "Result"], outputs, widths=[1.1, 5.0], caption="Table 5.3. Required aerodynamic outputs", font_size=8),
        H2("Flow Field and Blade Loads"),
        P(f"Figure 5.2(a) follows the thrust from rest. After the two-turn spin-up the turn-averaged thrust settles; the last "
          f"two turns give {t('T2D_2284')}. The short spikes in the instantaneous signal are numerical noise in the force "
          f"output: replacing only the spikes changes the averages by {t('burst_d')}, and a median filter of the whole signal raises the last-two-turn thrust by {t('spike_dT')} and the orbital power by {t('spike_dP')}. Panels (b) and (c) "
          f"show the force on each blade: plotted against blade position the four traces fall on one curve, so the rotor is "
          f"loaded symmetrically and the flow is periodic."),
        fig("N5_thrust_history_blades", 6.4, "Forces in the production 2D CFD at 2284 rpm. (a) Force along the thrust axis "
            "over 12 turns with turn averages. (b) Force on each blade over the last two turns. (c) The same against blade "
            "position ψ (from the top of the orbit, in the direction of rotation). 2D-equivalent for the 250 mm span. "
            "Data: production 2D CFD run.", "5.2"),
        P("Figure 5.3 follows the flow through one blade passage (a quarter turn) in four snapshots 22.5° apart, on the finer "
          "grid that saved snapshots at this spacing. The air inside the orbit is accelerated toward the bottom of the "
          "rotor and leaves as one wake; each blade sheds a thin wake as it passes through the lower half, and the strongest "
          "suction on the blades (blue in the pressure row) appears where the blades carry the most force. Appendix D shows "
          "that the production solution repeats closely every quarter turn (Figure D.5)."),
        fig("N3_flow_one_passage", 6.6, "Flow through one blade passage at 2284 rpm: speed |U|/U_tip (top) and pressure "
            "coefficient Cp (bottom) at four rotor angles 22.5° apart (turn 7.56-7.75, 446,224-cell grid; quarter-turn "
            "snapshots of the production grid are in Appendix D). Thrust axis vertical, rotor turning clockwise; the dotted "
            "circle is the 110 mm pivot orbit.", "5.3"),
        P(f"Averaging eight snapshots over two blade passages gives the mean flow through the rotor (Figure 5.4). Air is drawn "
          f"in from above and from both sides, passes through the orbit and leaves as a contracting jet below the rotor, with "
          f"recirculating flow at its edges. The jet leans to one side; its reaction is the {t('tilt_2284')} tilt of the net "
          f"force, which the turntable command removes (Section 6)."),
        fig("N4_mean_flow", 4.4, "Mean flow through the rotor at 2284 rpm: phase average of eight snapshots over two blade "
            "passages (finer grid; the flow inside the orbit is not meaningful in a phase average because the blades sweep "
            "through it; the 8-turn finer-grid run is not fully cycle-converged). Streamlines over |U|/U_tip; red arrow: net rotor "
            "force from the 2D CFD. Thrust axis vertical, rotor turning clockwise.", "5.4"),
        H2("Thrust, Power and Sensitivity"),
        P(f"Figure 5.5 carries the production result over the speed range. The 3D band combines the thrust factor 0.90-1.00 "
          f"with the computed numerical uncertainty. In the governed band the central thrust is {t('T_2485_c')} at 2485 rpm "
          f"and the shaft power {t('shaft_2495_c')} at 2495 rpm. The power band is wide (U_P {t('U_P')}) because the finer grid "
          f"predicted more power; this widens the drive check (Section 8) but not the thrust."),
        fig("N7_thrust_power_rpm", 6.6, "Thrust (a) and shaft power (b) against rotor speed: 3D central curve and band (lines "
            "and shading), 2D CFD points at 1880 and 2284 rpm (open markers, no 3D factor), governed band 2485-2505 rpm (green). "
            "", "5.5"),
        P(f"Figure 5.6 shows the effect of pitch amplitude. At a fixed rod length LOM-1 thrust rises steeply up to the e 14 mm "
          f"schedule ({t('pitch_top')} top) and then flattens, while power keeps rising. The screening CFD differs in detail: "
          f"its thrust rises {t('scr_dT_e15')} from e 14 to e 15 mm for {t('scr_dP_e15')} more power and then flattens, but "
          f"those cases also changed the rod length, so they are not a pure offset study. LOM-1 and the CFD also differ in "
          f"level: at e 14 mm and 1880 rpm LOM-1 gives {t('lom1_T_1880')} against {t('T2D_1880')} from the production 2D "
          f"CFD, but {t('lom1_P_1880')} against {t('P2D_1880')}, so LOM-1 is used for trends only."),
        fig("N8_pitch_amplitude", 6.6, "Thrust (a) and aerodynamic power (b) at 1880 rpm against the top pitch angle. Lines: "
            "LOM-1 (two drag calibrations) with the rod fixed at 115.08 mm and the eccentricity varied from 10 to 16 mm. Squares: "
            "screening 2D CFD labelled with their own rod lengths (not a pure offset effect). Diamond: production O-grid at "
            "e 14 mm.", "5.6"),
        H2("Verification and Level Check"),
        P(f"Figure 5.7 collects the numerical checks. Panels (a) and (b) show thrust and power for each turn of the production "
          f"run, its re-run, the finer grid and the two restarts. Panels (c) and (d) give the uncertainty components. The "
          f"thrust uncertainty is small ({t('U_T')}); the power uncertainty ({t('U_P')}) comes almost entirely from the "
          f"grid-plus-time-step comparison. Both checks that changed only one setting made the production run read slightly "
          f"low, in thrust and in power. Panel (b) also shows that the turn-averaged power was still rising at the end of the "
          f"run ({t('power_drift')} from turns 7-8 to 11-12, against {t('thrust_drift')} for thrust), so power is less "
          f"settled than thrust."),
        fig("N6_numerical_checks", 6.6, "Numerical verification of the production CFD: turn-averaged thrust (a) and input power "
            "(b) for the production run, its re-run, the finer grid and the half-time-step and six-outer-iteration restarts "
            "(grey bands: comparison windows); (c, d) uncertainty components and their root-sum-square. Data: the archived "
            "2D CFD runs.", "5.7"),
        P(f"Figure 5.8 compares rotors through the non-dimensional thrust Z = T / (½ρ(ΩR)² · 2R·b): the thrust divided "
          f"by the tip dynamic pressure and the projected rotor area. Our rotor gives Z = {t('Z_2D_2284')} in 2D and "
          f"{t('Z_3D_2284')} with the central 3D factor (band {t('Z_3D_band')}). The two measured Maryland rotors [2] give "
          f"{t('Z_UMD_quad')} (quad rotor) and {t('Z_UMD_twin')} (twin-rotor vehicle, its {t('umd_twin_mass')} hover "
          f"weight shared by two rotors), so our value lies between them. Per unit solidity (σ = Nc/2πR: "
          f"{t('sigma_ours')} for ours, {t('sigma_quad')} and {t('sigma_twin')} for the two Maryland rotors) our Z is "
          f"about half of theirs (Z/σ {t('zs_ours')} against {t('zs_umd')}). The rotors also differ in pitch schedule "
          f"(±40° on the Maryland rotors, {t('pitch_top')} / {t('pitch_bot')} on ours) and in Reynolds number "
          f"({t('Re_UMD')} against {t('Re_chord')}). The check therefore neither confirms nor rules out our predicted "
          f"level, and we do not use it as validation. The thrust stand (BT-7) measures it."),
        fig("N9_levelcheck", 6.4, "Level check (not validation): non-dimensional thrust Z against rotor speed for this design "
            "(2D CFD, and 3D with its band) and two measured Maryland rotors [2] (quad rotor; twin-rotor vehicle at hover "
            "weight ÷ 2). Air density 1.20 kg/m³ for the computed points.", "5.8"),
    ]


# ---------------------------------------------------------------------------------------------- 6
def sec6():
    kin = [
        ["Mean pitch range", f"{t('pitch_mean')} mean over a turn at e 14 mm; first harmonic {t('pitch_h1')}", "deg", "Figure 6.2(a)"],
        ["Pitch amplitude range", f"{t('pitch_top')} / {t('pitch_bot')} at e 14 mm; slot 10-16 mm gives top {t('top_e10')} to {t('top_e16')}; trim window {t('trim_pitch_top')}", "deg", "Figure 6.2(b); drawing 06"],
        ["Phase control range", "0-360, continuous", "deg", "Figures 6.3, 6.4"],
        ["Maximum actuator displacement", "turntable rotation unlimited (continuous); eccentric slot 10-16 mm (set at build)", "deg / mm", "drawing 06"],
        ["Maximum actuator force/torque", f"turntable peak {t('act_peak_uniform')} (uniform blade), {t('act_peak_foam')} (skin-and-foam blade), {t('act_peak_fric')} with pivot friction μ 0.09; mean {t('act_mean')}; at 2505 rpm", "N m", "v21.2 fix calculations"],
        ["Maximum vectoring angle", "360", "deg", "Figure 6.4"],
        ["Operating bandwidth / response estimate", f"90° step ≈ {t('act_step')} (estimate, uniform blade, no friction); with pivot friction the {t('act_slew_fric')} slew alone needs {t('act_step_fric')} for 90 % of a 90° step, so the 1.0 s target is not met on paper", "s, deg/s", "BT-8 measures"],
    ]
    work = [
        ["Turntable angle ε (counter-clockwise, as φ)", "eccentric pin turns about the axis; each blade's schedule shifts: θ_j(ψ) = θ(ψ + ε), with ψ measured clockwise in the direction of rotation", "thrust direction φ_T = ε + φ₀; magnitude unchanged", "Figures 6.3, 6.4"],
        ["Rotor speed (governor)", f"Ω within {t('rpm_band')}", f"|T| scales with Ω²; φ₀ varies with speed (2D CFD: {t('tilt_1880')} at 1880 rpm, {t('tilt_2284')} at 2284 rpm)", "Figure 5.5"],
        ["Eccentric pre-set and trim", f"pitch amplitude: top pitch {t('pitch_slope')} of e near the design point", "|T| and power change; small change of φ₀", "Figures 6.2(b), 5.6"],
        ["φ₀ compensation in the controller", f"ε_cmd = φ_T − φ₀(rpm); φ₀ {t('tilt_2284')} at 2284 rpm (2D CFD, ±10° band)", "thrust points where commanded", "Figure 6.5; BT-8"],
    ]
    return [
        H1("Pitch Kinematics, Thrust Vectoring, and Control Logic [12 Marks]"),
        H3("Pitch-control mechanism"),
        P("Each blade has its own four-bar linkage (Figure 6.1). The blade pivots on its spar at P, 110 mm from the rotor axis O. "
          "A 25 mm crank fixed to the spar ends at C, and a 115.08 mm rod joins C to the eccentric pin E, 14 mm from the axis. "
          "As the rotor turns, the distance from P to E changes once per turn, so the rod rocks the crank and the blade "
          f"pitches between {t('pitch_top')} and {t('pitch_bot')}. All four blades follow the same schedule, 90° apart."),
        fig("N10_linkage", 4.4, "Four-bar pitch linkage of one blade at ψ = 60° drawn at the design dimensions: O rotor axis, "
            "E eccentric pin (e = 14 mm), P pivot (R = 110 mm), C crank pin (crank 25 mm), rod 115.08 mm; θ is the chord angle "
            "to the tangent. The closure |CE| = 115.08 mm is checked numerically.", "6.1"),
        Table(["Parameter", "Value", "Unit", "Basis / Evidence"], kin, widths=[1.4, 3.0, 0.6, 1.1],
              caption="Table 6.1. Kinematic and actuation parameters (template table)", font_size=8),
        P(f"Figure 6.2(a) gives the pitch around the orbit. The schedule is not a pure sinusoid: the maximum is sharper and "
          f"comes just before the top, the minimum is flatter and comes before the bottom, and the mean is {t('pitch_mean')}. "
          f"Panels (b) and (c) show how the pitch limits move with the eccentricity and the crank length. Increasing e raises "
          f"the top pitch almost linearly and lowers the bottom pitch; a longer crank reduces both. The dots mark the design "
          f"point (e 14 mm, crank 25 mm) used in the CAD and the production CFD."),
        fig("N11_pitch", 6.6, "(a) Pitch against blade position at e 14 mm with the first-harmonic sinusoid of the same schedule. "
            "(b) Top (solid) and bottom (dashed) pitch against eccentricity for three crank lengths, rod 115.08 mm. (c) The "
            "same against crank length for three eccentricities, with the rod re-solved to keep the zero-offset pitch. Dots: "
            "design.", "6.2"),
        H2("Kinematic and Control Workflow"),
        Table(["Control / Kinematic Input", "Expected Mechanical Output", "Expected Thrust-Vector Response", "Evidence / Plot"], work,
              widths=[1.2, 2.0, 1.7, 1.0], caption="Table 6.2. Control inputs and responses", font_size=8),
        fig("E_vectoring_cad", 6.6, "Thrust steering in the CAD: the rotor seen obliquely at turntable angles ε = 0, 90, "
            "180 and 270°; the eccentric pin and the pitch pattern turn with the turntable (CAD v21.1).", "6.3"),
        P(f"Turning the turntable turns the whole pitch pattern, so the thrust vector turns with it at constant magnitude "
          f"(ε and φ are measured counter-clockwise, as in the linkage solver). Because the flow tilts the force by φ₀, the "
          f"vertical component peaks at ε = −{t('tilt_2284')}, not at zero (Figure 6.4, an ideal rigid rotation with the "
          f"2284 rpm offset applied at every speed; the CFD gives {t('tilt_1880')} at 1880 rpm). The controller therefore "
          f"commands ε = φ_T − φ₀(rpm); φ₀ is a calibrated term in the control law, measured on the rig in BT-8. "
          f"Figure 6.4 also leaves out the frame, which the 2D CFD does not model: the three {t('standoff_d_mm')} CFRP "
          f"standoffs stand at a {t('standoff_r_mm')} radius, outside the {t('D_sweep_mm')} blade sweep, so for some "
          f"thrust directions one of them sits in the downwash and the thrust magnitude may vary somewhat with direction. "
          f"The BT-8 phase sweep measures the thrust magnitude every 15° of turntable angle (pass gate: variation over "
          f"the turn ≤ {t('bt8_T_var')})."),
        fig("N12_steering", 6.6, f"Ideal steering: vertical (a) and side (b) components of the predicted 3D thrust against "
            f"turntable angle at four speeds, with the thrust vector rotated rigidly and the 2284 rpm CFD offset "
            f"φ₀ = {t('tilt_2284')} applied at every speed (the 1880 rpm CFD gives {t('tilt_1880')}). The dashed line marks "
            "the maximum vertical thrust at ε = −φ₀ and the grey band the ±10° uncertainty of φ₀.", "6.4"),
        fig("E_control_logic", 6.4, "Control logic: direction by turntable angle (left), magnitude by rotor speed (right). "
            "", "6.5"),
        H3("Actuator sizing and control feasibility"),
        Bullets([
            f"**Actuator torque.** The turntable torque now includes the blade pitching moment from the CFD. With equal crank pins "
            f"the peak is {t('act_peak_uniform')} for a uniform blade, {t('act_peak_foam')} for the skin-and-foam blade and "
            f"{t('act_peak_fric')} with pivot friction (μ 0.09), at 2505 rpm. On the gearmotor's maximum-efficiency torque that "
            f"is {t('act_m_uniform')}, {t('act_m_foam')} and {t('act_m_fric')}, against the team's 2× rule: not met, disclosed.",
            f"**No stall or gearbox overload predicted.** The gearbox's instantaneous limit is {t('act_gb_uniform')}, "
            f"{t('act_gb_foam')} and {t('act_gb_fric')} the peak, and the theoretical stall torque at least "
            f"{t('act_stall_fric')}.",
            "**Alternative rejected.** The 1000 : 1 version of the same gearmotor reaches about 2× without friction but slows a "
            "90° direction change from about 0.94 s to about 2.1 s against the 1.0 s target, and adds no gearbox margin.",
            f"**Response.** Loaded slew {t('act_slew_band')} at 6 V; with friction a 90° step takes at least {t('act_step_fric')}, "
            f"so the 1.0 s target is not met on paper. The flight model still uses 102°/s "
            "and must be re-run. BT-8 measures the turntable torque (sensor range widened to at least 0.75 N·m) and the 90° step.",
            "**Speed loop.** Closed-loop speed from ESC eRPM telemetry with a hall index; the governor holding ±10 rpm is a "
            "pass/fail gate in BT-4."]),
    ]


# ---------------------------------------------------------------------------------------------- 7
def sec7():
    setup = [
        ["Components analysed", "Blade (3D solid: skin, foam core, spar); rotor cage and shaft (beam model; mode results withdrawn until the model is corrected); spider boss (sub-model); frame with struts and motor pad; crank and crank pin (3D solid); eccentric pin and turntable insert; rods (buckling, hand calculation); pivot bushings (p·v); bearings (ISO 281)."],
        ["Loads applied", "Spin, pitch inertia and air loads on each blade; thrust; rotor torque; linkage forces from LOAD-1; belt pull " + t("fea_belt_N") + "; 3 g lateral on the frame. The audit found that the linkage loads used superseded masses and omitted the aerodynamic pitch moment; one updated load set is the first re-run."],
        ["Constraints / boundary conditions", "Rotor on the two 61804 bearings as springs of 7.5, 15 and 30 N/µm (assumed bearing + frame stiffness cases, not calibrated); torque reacted at the pulley; blade spar held at the crank; spider bonded at the hub; frame held at both plates."],
        ["Material properties", "Woven CFRP 60 GPa, CFRP tube 110 GPa, quasi-isotropic plate 50 GPa (rods), PMI foam, PA-CF 3.86 GPa / 92 MPa, aluminium 6061-T6 and 7075-T6, hardened steel. Composite strengths halved for screening (handbook values); coupons planned (BT-3)."],
        ["Mesh / element choice", "Blade 60,758 nodes (quadratic wedges, v19 model); spider boss at three mesh levels (point stress within 6 %); crank 32,162 nodes (v19 model); frame layered solid; beam models of rotor and frame. Checks: beam deflection against a hand formula within 0.3 %, reactions against the force balance within 2 %."],
        ["Failure criteria", "CFRP 300 MPa static, 150 MPa at holes and in fatigue; Tsai-Wu ratio > 1.5; aluminium Goodman ≥ 1.5; buckling ≥ 2; bushing p·v within the maker limit; bearings L10 ≥ 500 h and static factor ≥ 1.5; modes ≥ 10 % from every excitation in the speed band."],
    ]
    res = [[f"{r['group']}: {r['part']}", r["case"], r["stress"], r["defl"], r["fos"], r["status"]] for r in F.STRUCT_ROWS]
    return [
        H1("Structural Design and CAE Assessment [14 Marks]"),
        H2("Structural Model Setup"),
        Table(["Item", "Details"], setup, widths=[1.1, 5.0], caption="Table 7.1. Structural model set-up (template table)", font_size=8),
        H2("Structural Results Summary"),
        P("Table 7.2 uses the template's columns and gives each part's current status after the 22 Nov audit and the "
          "v21.2 fixes. A stress or deflection is given only where a current model provides it; the others come from "
          "older geometry or loads and are not repeated, and the factors are the audit-corrected ones. Estimates are "
          "labelled, and parts without an established value are listed for re-run. Figure 7.1 shows representative stress "
          "plots from the earlier runs; their colour-bar maxima are not current values."),
        Table(["Component", "Critical Load Case", "Max Stress", "Max Deflection", "FOS (target)", "Design Action / Status"], res,
              widths=[1.3, 1.2, 0.8, 0.75, 1.55, 1.4], caption="Table 7.2. Structural results and status (template columns; a blank stress or deflection cell means no current value)",
              font_size=7.4),
        fig("E_fea", 6.6, "Representative CalculiX results from earlier runs (von Mises stress): (a) blade skin, v19; (b) blade spar, "
            "then 8 × 6 (now 8 × 6.4); (c) crank with a Ø3 crank pin, v19 (the current pin is Ø4); (d) PA-CF turntable, "
            "v18; (e) frame with cartridge struts, v20 (the audit's value for this frame at the 130 N belt load is 59 MPa "
            f"at the motor pad, Table 7.2); (f) v19 rotor cage with an earlier, smaller shaft ({t('fea_net_N')} net, "
            f"{t('fea_belt_N')} belt) and a pin-section input error found by the audit. None of these maxima is a "
            "current value; the current status of each part is in Table 7.2. Source: the team's earlier CalculiX runs.", "7.1"),
        H3("Structural conclusion"),
        Bullets([
            f"**Meet their targets on the loads used so far (re-checked with the updated load set before the build):** "
            f"blade spar in fatigue (2.52 against 1.5, at 2490 rpm); main bearings (L10 about 3,900 h, estimate); pitch rods "
            f"after the change to 2.0 mm plate ({t('rod_sf_20')} in buckling at {t('rod_comp_N')}, hand calculation; 1.5 mm gave "
            f"{t('rod_sf_15')}); pivot bushings after the change to iglidur X ({t('bush_sf_grease')} greased, {t('bush_sf_dry')} dry).",
            "**Marginal or below target:** main shaft at peak load (about 2.1 against 2, estimate, marginal); blade spar "
            "static at the bushing section (about 1.68 against 2, estimate, below target).",
            "**Not yet established (re-run or check before the build):** crank and crank pin (single points at a singular "
            "corner with the load sign reversed), turntable insert with the Ø4 seat, blade-root foam (refined root model), "
            "spider arms and bosses, the crank-spar bond, the strut feet, the blade skin and the eccentric pin (not final "
            "FEA), frame and struts on the v21.1 geometry, rotor vibration modes (the stored margin was invalid), and the "
            "eccentric limit speed and pre-set. The order is: one updated linkage load set → crank, pin and insert → blade "
            "root and spiders → frame → rotor modes → limit speed.",
            "**Design changes made because of FEA:** a larger shaft (now 20 × 17.5 mm) and bearings 6802 → 61804 at 70 mm "
            "(critical speed, bearing life); solid → sandwich plates and spiders (stiffness per gram); spider core 4 → 6 mm "
            "(separation from the blade-passing frequency); three frame struts; spar root plugs; and, after the audit, 2.0 mm rods, "
            "iglidur X bushings and equal crank pins."]),
    ]


# ---------------------------------------------------------------------------------------------- 8
def sec8():
    comp = [
        ["Motor", "T-Motor Velox V2812 KV925, 6S", "41.4 A for 10 s; no continuous rating published", f"{t('m_motor_g')} listed", f"{t('motor_I_c')} ({t('motor_pct_c')}) central and {t('motor_I_high')} ({t('motor_pct_high')}) at the high-power edge, at 2495 rpm. Kept and disclosed: the compliant package (a V3115 motor with a larger ESC) adds {t('d_drive_pkg_g')} and drops the low-edge T/W below 2.5. Gate: BT-11."],
        ["ESC", "iFlight BLITZ E55 Single, BLHeli_32", "55 A continuous, 60 A for 10 s", f"{t('m_esc_g')} with capacitor", f"{t('esc_pct_c')} central, {t('esc_pct_high')} at the high-power edge; eRPM telemetry for the speed governor"],
        ["Battery / supply assumption", "6S LiPo, off-module", "22.2 V nominal, about 21 V late in the pack", "off-module", f"≈ {t('elec_2495_c')} electrical at the central point; throttle {t('throttle')} (audit estimate from maker data)"],
        ["Pitch actuator", "Pololu #5200 380 : 1 HPCB 6 V with 12 CPR encoder; DRV8838 driver; 68T/15T gear (4.53 : 1)", "1.0 kg·cm max-efficiency; 5.0 kg·cm stall; gearbox 2.5 kg·cm", f"{t('m_act_g')}", f"Margins {t('act_m_uniform')} / {t('act_m_foam')} / {t('act_m_fric')} against the 2× rule (disclosed); gearbox {t('act_gb_uniform')}; gate BT-8"],
        ["Bearings", "2 × SKF 61804-2RS1 70 mm apart; 6800 turntable; 684ZZ / MR84ZZ rod eyes; iglidur X pivot bushings", "L10 about 3,900 h (estimate)", f"{t('m_brg_g')} (pair)", "Sized by the steady linkage force, not the thrust"],
        ["Controller / electronics", "Raspberry Pi Pico 2 (RP2350); hall index sensor", "n/a", f"{t('m_ctrl_g')} (off-module)", "Speed governor, gearmotor position loop, turntable homing; the vehicle flight controller takes these roles in flight"],
    ]
    qty = [
        ["Required shaft power", f"{t('shaft_2495_c')} (band {t('shaft_2495_band')})", "W", f"Production CFD input power scaled to 2495 rpm, 3D factor {t('kP_c')}, {t('tare_pct')} losses, U_P {t('U_P')}"],
        ["Estimated electrical power", f"≈ {t('elec_2495_c')} ({t('elec_2495_high')} high-power edge)", "W", "Shaft ÷ 0.95 belt ÷ 0.80 motor and ESC"],
        ["Peak current", f"{t('motor_I_high')} at 2495 rpm; {t('motor_I_2505_high')} ({t('motor_pct_2505_high')}) at the 2505 rpm top", "A", f"High-power edge; {t('motor_I_c')} central at 2495 rpm"],
        ["Motor margin", f"{t('motor_rule_c')} / {t('motor_rule_high')}", "%", f"Against the team's {t('rule_motor')} rules (central / high-power edge) on the 41.4 A rating: not met, disclosed; BT-11 sets the continuous capability"],
        ["ESC load", f"{t('esc_pct_c')} / {t('esc_pct_high')}", "%", f"Of the 55 A rating, central / high-power edge; team rules {t('rule_esc')}: not met, disclosed"],
        ["Belt safety factor", f"{t('belt_sf_c')} / {t('belt_sf_high')}", "-", f"Gates rating at the motor pulley; team rules {t('rule_belt_c')} (central, met) and {t('rule_belt_high')} (high-power edge, not met)"],
        ["Throttle late in the pack", t("throttle_late"), "%", f"Audit estimate from maker data; team rule {t('rule_throttle')}: not met"],
        ["Actuator torque/force margin", f"{t('act_m_uniform')} / {t('act_m_foam')} / {t('act_m_fric')}", "-", "Max-efficiency torque against the peak demand (uniform blade / skin-and-foam / with friction); team rule 2×"],
        ["Estimated total electronics mass", f"≈ {t('m_elec_kg')}", "kg", f"ESC {t('m_esc_g')} + gearmotor {t('m_act_g')} + hall sensor {t('m_hall_g')} + wiring {t('m_wiring_g')} (BOM); controller off-module"],
    ]
    return [
        H1("Powertrain, Actuation, and Electronics Selection [8 Marks]"),
        Table(["Component", "Selected Model / Specification", "Key Rating", "Mass", "Reason for Selection"], comp,
              widths=[0.9, 1.6, 1.2, 0.7, 2.2], caption="Table 8.1. Selected components", font_size=7.8),
        Table(["Quantity", "Value", "Unit", "Basis"], qty, widths=[1.3, 1.5, 0.4, 3.0],
              caption="Table 8.2. Power, current and margins", font_size=8),
        fig("E_power_signal", 6.6, "Power and signal flow of the module (current selection).", "8.1"),
        P(f"Figure 8.1 shows how power and signals pass through the module. The drive check uses the whole power band. At "
          f"the central point the belt factor is {t('belt_sf_c')} (team rule {t('rule_belt_c')}, met), but the ESC load is "
          f"{t('esc_pct_c')} (team rules {t('rule_esc')} at the central and high-power points). At the high-power edge the "
          f"motor exceeds its 10-second rating ({t('motor_pct_high')}; {t('motor_pct_2505_high')} at the 2505 rpm top), the "
          f"ESC is at {t('esc_pct_high')}, the belt factor falls to {t('belt_sf_high')} against {t('rule_belt_high')}, and the "
          f"throttle late in the pack is estimated at {t('throttle_late')} against {t('rule_throttle')}. These are the team's "
          f"own design rules, not official requirements; they are not met, and they are disclosed here rather than hidden. "
          f"The gate before flight is BT-11, the motor continuous and thermal bench test, with the fallbacks listed in the "
          f"build-and-test plan. Figure D.11 plots the predicted motor current against speed."),
    ]


# ---------------------------------------------------------------------------------------------- 9
def sec9():
    dfma = [
        ["Blade", "CFRP skin (2 plies ≈ 93 g/m², ±45 / 0-90) over XPS / Rohacell-31 core on an 8 × 6.4 CFRP tube spar", "Hot-wire core; wet lay-up in a closed two-part mould; vacuum bag; 60 °C post-cure; spar bonded", f"Profile ±0.2 mm; mass matched {t('blade_mass_tol')}; spar straightness", "Fabric and epoxy: TNT Ecomp / IndiaMART; foam local"],
        ["Frame", "CFRP sandwich plates (0.3/14/0.3 upper, 0.3/12/0.3 lower) with potted Al inserts; CFRP standoffs and struts", "Vacuum-bagged flat panels with 100 g/m² epoxy film; CNC routing; bonding in a jig", "Insert and bore positions per drawing 07; standoff lengths matched within 0.05 mm", "CFRP plate and CNC: Carbonmatrix / local shops"],
        ["Shaft", "Roll-wrapped CFRP tube 20 × 17.5", "Buy and cut to length; no grinding (a CFRP tube cannot be ground); bearing inner rings held with Loctite 638", "Shaft 20 −0.005/−0.025 at the 61804 seats; run-out", "TNT Ecomp / Indian Robo Store"],
        ["Hub", "6061-T6 hubs and bearing cartridge; stepped spacer", "CNC turning; both bearing seats in one set-up", "Seats 32 H7 coaxial within 0.01 mm; spacer length matched within 0.02 mm", "Karkhana.io / local job shops"],
        ["Pitch mechanism", "PA-CF 68T turntable with a 6061 insert (slot e 10-16 mm), hardened Ø4 dowel, 6800 bearing, #5200 + 15T pinion", "FDM (dried, annealed); CNC insert; the pin is pressed and bonded today (light press + Loctite 638), which does not allow the trim: a pin clamp is an open design item", "Slot and pin fits per drawing 06; trim e_eff 14.0-14.4 mm at 2495 rpm", "Pololu import; bearings via Moglix"],
        ["Linkages", "7075-T6 cranks 10 × 4.5 with equal Ø4 pins; 2.0 mm QI CFRP rods; 684ZZ / MR84ZZ eyes", "CNC cranks; CNC-routed rods; bearings bonded", "Rod centres 115.08 ± 0.05 mm; pin fits m6 / H7; crank-pin engagement to be increased (2.5 of 4 mm today)", "Local CNC; bearings via Moglix"],
    ]
    return [
        H1("Design for Manufacturing and Assembly [8 Marks]"),
        Table(["Component", "Material", "Manufacturing Method", "Critical Tolerance / Feature", "Supplier / Availability"], dfma,
              widths=[0.8, 1.7, 1.6, 1.4, 1.1], caption="Table 9.1. Materials, processes, tolerances and suppliers", font_size=7.8),
        H3("Assembly sequence and difficult steps"),
        fig("E_exploded", 5.0, "Exploded view of the module with numbered parts (CAD v21.1; the frame standoffs and struts "
            "are hidden in this view).", "9.1"),
        P("Figure 9.1 shows the module exploded into its parts and Figure 9.3 the drive end in section. Figure 9.2 gives the assembly sequence: six sub-assemblies, the final top-down assembly and the checks. It is "
          "corrected for v21.2 and for the audit: the blades are matched by mass without ballast, the upper spider is closed "
          "over the four spars in a jig before its hub is bonded (the spars cannot be slid through both bushings), the "
          "bearing pair is set for end play rather than preload, and the rotor is balanced as a whole after the crank pins "
          "are made equal. The steps the audit found difficult or still undefined, including the eccentric-pin clamp, the "
          "crank-pin engagement and the motor shaft size for the pulley, are listed in the red box and are closed in "
          "the CAD before the drawings are released."),
        fig("E_assembly_sequence", 6.6, "Assembly sequence (sub-assemblies SA1-SA6, final assembly, checks) and the open steps. "
            "", "9.2"),
        fig("E_section_drive", 4.6, "Drive end in half-section: bearing pair 70 mm apart in the cartridge, pulleys, plate and "
            "motor standoffs (CAD v21.1). The amber note replaces the CAD's 'M5' pulley entry: the maker lists a 4 mm motor "
            "shaft, so the bore is set after measuring the motor.", "9.3"),
        H3("How DFMA shaped the design"),
        Bullets([
            "**Part-count reduction:** four identical blades, cranks and rods; one spider design for both ends; the same standoff "
            "for all three positions.",
            "**Manufacturable tolerances:** tight tolerances only where they matter: the bearing seats (one set-up), the rod "
            "centres (jig) and the eccentric slot; everything else is routed or printed to normal shop tolerances.",
            "**Simplifications:** a passive four-bar replaces individual blade actuators; one slow gearmotor steers the thrust.",
            "**Changes to reduce risk:** equal crank pins remove a built-in unbalance; iglidur X bushings and 2.0 mm rods are "
            "meant to close two load checks (on the present loads); the stepped spacer replaces a plain tube; the per-blade ballast step is withdrawn; the motor "
            "pulley gets positive locking because a right-hand thread loosens in the drive sense."]),
    ]


# ---------------------------------------------------------------------------------------------- 10
def _ledger_groups():
    groups = {
        "Blades and spars": ("Blade", "Spar", "SparRootPlug", "PivotBushing"),
        "Pitch linkage and eccentric": ("Crank", "Rod", "EccentricPin", "EccStop"),
        "Spiders and hubs": ("UpperSpider", "LowerSpider", "UpperHub", "LowerHub", "BossDoubler"),
        "Shaft, bearings, cartridge": ("MainShaft", "MainBearing", "BearingCartridge", "BearingSpacer"),
        "Drive (motor, belt, pulleys, mounts)": ("Motor_", "ShaftPulley", "MotorPulley", "MotorStandoff", "MotorPad", "purchased:Gates"),
        "ESC, wiring, hall index": ("purchased:ESC", "purchased:Wiring", "purchased:Hall"),
        "Fasteners and adhesives": ("purchased:Fasteners", "purchased:Panel_film"),
        "Frame (plates, standoffs, struts)": ("UpperSidePlate", "LowerSidePlate", "Standoff_", "Strut"),
        "Vectoring (gearmotor, turntable)": ("VectorServo", "VectorTurntable", "TurntableInsert", "TurntableBearing",
                                             "TurntableSpigot", "ServoPinion", "ServoOutputShaft"),
    }
    tot = {g: 0.0 for g in groups}
    for r in csv.reader(open(REPO / "cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv")):
        if len(r) == 4 and r[0] != "part":
            g = next(g for g, ks in groups.items() if any(r[0].startswith(k) for k in ks))
            tot[g] += float(r[1])
    return tot


def sec10():
    pkg = [
        ["Final CAD assembly", "Partly", "cad/cyclorotor_v21_1.stp and the v21.2 change package (cad/v21_2, with the stepped spacer). Not yet modelled: the three audit fixes (2.0 mm rods, equal crank pins, iglidur X bushings) and the open items of Figure 9.2; Figures 1.1, 3.1, D.1"],
        ["Dimensioned drawings for key parts", "Partly", "Nine sheets (v21.1) with the v21.2 changes marked in amber; critical tolerances, plate holes and the open items of Figure 9.2 are added at drawing release; Figures 10.1-10.3, D.13-D.18"],
        ["Aerodynamic analysis files / scripts / plots", "Yes (supplementary package)", "cfd/results (archived cases), tools/cfd, report figure scripts; Section 5, Appendix D"],
        ["Structural analysis files / plots", "Partly", "tools/fea and fea_template plots; re-runs listed in Section 7.2"],
        ["Kinematic/control model or plots", "Yes (supplementary package)", "tools/cyclo/vectoring.py; Section 6"],
        ["Bill of materials", "Yes (supplementary package)", f"BOM v21.1 with the v21.2 rows (stepped spacer, film adhesive); the three fixes are booked in the mass build-up (Table 10.3); prototype cost {t('cost_proto')} at BOM v21.1 prices; Table 10.3, Figure D.3"],
        ["Manufacturing and assembly notes", "Yes", "Section 9 (process table, corrected sequence, open steps)"],
        ["Risk register", "Yes (supplementary package)", "44 risks; the top eight, updated after the audit, are in Table 10.4"],
        ["Final performance summary", "Yes", "Table 10.2, Figure 10.4"],
    ]
    perf = [
        ["Predicted thrust >= 10 N?", f"Yes (prediction): {t('T_2485_c')} central, {t('T_2485_low')} low edge at 2485 rpm", "Section 5.3, Figure 5.5"],
        ["Predicted T/W > 2.5?", f"Yes at the central value ({t('tw_central')}); low edge {t('tw_low')}, conditional on ≤ {t('mass_limit_g')} (balance masses dropped), k_T ≥ {t('kT_needed')}, trim, ±10 rpm and air ≤ {t('air_limit_C')}; {t('tw_low_gridonly')} with the inferred grid-only uncertainty; {t('tw_central_official')} / {t('tw_low_official')} on the official list alone ({t('mass_official_g')}, without the ESC, wiring and hall sensor)", "Sections 1 and 3, Figure 10.4"],
        ["Maximum predicted stress acceptable?", "Partly: spar fatigue, rods, bushings and bearings meet their targets on the present loads; spar static at the bushing section is below target; crank, insert, root foam, spiders, frame and vibration to be re-run", "Section 7, Table 7.2"],
        ["Motor and actuator margins acceptable?", f"No against the team's rules (motor {t('motor_pct_c')} / {t('motor_pct_high')}, ESC {t('esc_pct_c')} / {t('esc_pct_high')}, belt {t('belt_sf_c')} / {t('belt_sf_high')}, actuator {t('act_m_uniform')}); disclosed, gated by BT-11 and BT-8", "Sections 6 and 8"],
        ["Materials and components available?", "Mostly: imports and some CFRP parts are not yet quoted (12 mm belt, tubes)", "Section 9, risk R27"],
        ["Design can be fabricated within next phase?", f"Yes, after the CAD close-outs: build-and-test plan of {t('schedule_weeks')}", "Section 9, Table 10.5"],
    ]
    tot = _ledger_groups()
    bom = [[g, f"{m:.1f}"] for g, m in sorted(tot.items(), key=lambda kv: -kv[1])]
    bom += [["CAD ledger total (v21.2)", t("mass_cad_g")], ["Audit corrections", t("mass_corr_g")],
            ["Estimated build items", f"+{t('mass_likely_g')}"], ["2.0 mm rods / equal pins / balance masses dropped (if the balance check allows)",
                                                                   f"{t('d_rods_g')} / {t('d_pins_g')} / {t('d_bal_g')}"],
            ["Expected build", t("mass_build_g")]]
    risks = [
        ["R2", f"Motor continuous and thermal capability (drive kept at {t('motor_pct_c')} / {t('motor_pct_high')} of the 10-second rating)", "BT-11 bench test before any flight-length run; back-up motor or lower speed (both cost T/W)"],
        ["R39", "Eccentricity runaway: rotor compliance lets the pin load move the hub and open the offset", "Stiff 20 × 17.5 shaft, struts, static pre-set and trim gate; limit speed to be re-established"],
        ["R1", "Mass growth beyond the estimate", f"Weigh-in gate per part (BT-2); limit {t('mass_limit_g')}, spare {t('mass_spare_g')}"],
        ["R4", "Absolute aerodynamic prediction (2D CFD + 3D factor)", "Numerical checks done; thrust stand BT-7 calibrates the band"],
        ["R27", "Imported or thin-stock parts (#5200, BLITZ E55, 12 mm belt, 61804, V2812)", "Order first; alternates listed in the BOM"],
        ["R15", "Delamination or disbond (blade skin-core, spar-bushing, hub-spider bonds)", "Coupons and peel tests (BT-3), staged spin test (BT-6)"],
        ["R17", "2D-to-3D uncertainty (end effects)", f"Band k_T {t('kT_low')}-{t('kT_high')}, k_P {t('kP_high')}-{t('kP_low')}; BT-7"],
        ["R21", "Composite and bushing properties are handbook values", "Supplier data, coupons, wear test on a real CFRP spar"],
    ]
    gates = [
        ["BT-2", "Goods-in weighing of every part against the ledger", f"No part over its ledger row; module at most {t('mass_limit_g')}"],
        ["BT-3", "Coupons and components: bonds, inserts, sandwich, bushing wear on a CFRP spar", "Coupon factors ≥ 1.5; boss coupons ≥ 2× load; spar plug and crank pin 10⁶ cycles"],
        ["BT-4", "Rig build, calibration and governor check", f"Governor holds ±10 rpm at {t('rpm_set')}"],
        ["BT-6", "Staged spin test inside the guard", f"e_eff within {t('trim_gate')} at {t('rpm_set')}; no resonance in the run-up (after the modal re-run); bearings ≤ 60 °C"],
        ["BT-7", "Static thrust stand (Figure D.12), speed sweep", "Thrust and T/W requirements met; φ₀ measured; k_T and k_P calibrated"],
        ["BT-8", "Vectoring: phase sweep, 90° steps, turntable torque", "Vectoring requirement met; φ₀(rpm) trim table stored; 90° step to 90 % in ≤ 1.0 s; torque sensor range ≥ 0.75 N·m"],
        ["BT-9", "Endurance and thermal", "30 min at rated power (6 × 5 min) and 20 start-stop cycles without damage"],
        ["BT-11", "Motor continuous current and temperature at hover power", "Case ≤ 80 °C and winding ≤ 100 °C with no ESC throttling"],
    ]
    return [
        H1("Final Build-Ready Design Package [7 Marks]"),
        P("Table 10.1 lists the design package. The files it names are in the supplementary package that accompanies "
          "this report (Appendix A gives its file name and layout)."),
        Table(["Required Item", "Submitted? Yes / No", "File Name / Section Reference"], pkg, widths=[1.5, 0.7, 3.9],
              caption="Table 10.1. Design package", font_size=8),
        fig("E_dwg_01_general_arrangement", 6.6, "Drawing 01, general arrangement (v21.1). The superseded notes are covered by "
            "an amber box with the v21.2 values. The overall box printed on the sheet is a one-angle snapshot; the running "
            "envelope is 331.8 × 331.9 × 465.6 mm.", "10.1"),
        fig("E_dwg_06_turntable_insert", 6.6, f"Drawing 06, vectoring turntable with the slotted aluminium insert; trim notes "
            f"updated to the v21.2 gate. Open on this sheet (Figure 9.2): the 12.4 mm nominal pre-set (the audit estimates "
            f"about {t('preset_audit')} with corrected loads) and the pin clamp, which replaces the M4 clamp drawn.", "10.2"),
        fig("E_dwg_08_bearing_cartridge", 6.6, "Drawing 08, main-bearing cartridge: 61804 seats 70 mm apart. The v21.2 "
            "stepped spacer and its shoulders are in the CAD change package but not yet on this sheet.", "10.3"),
        Table(["Performance / Build Readiness Item", "Final Value / Status", "Evidence"], perf, widths=[1.5, 3.5, 1.0],
              caption="Table 10.2. Performance and build readiness", font_size=8),
        fig("N14_tw_mass", 5.6, "Thrust-to-weight against module mass at 2485 rpm (central and low-edge thrust), with the "
            "official 2.5 and the team's 2.625 floor, the expected build, the mass limit and the mass on the official list "
            "alone (without the ESC, wiring and hall sensor).", "10.4"),
        Table(["Subsystem (CAD ledger rows) and build-up", "Mass (g)"], bom, widths=[4, 1.2],
              caption="Table 10.3. Bill of materials, mass summary (the full BOM with costs and suppliers is in the supplementary package)", font_size=8),
        Table(["Risk", "Description", "Mitigation / gate"], risks, widths=[0.5, 2.8, 2.8],
              caption="Table 10.4. Top eight risks of the 44 in the register", font_size=8),
        Table(["Test", "What is tested", "Pass gate"], gates, widths=[0.6, 2.8, 2.8],
              caption="Table 10.5. Bench tests that gate the build and the first flight", font_size=8),
        H3("Final build-readiness statement"),
        P(f"CycloDrone-M2 is predicted to meet the official thrust requirement with a large margin ({t('T_2485_c')} central, "
          f"{t('T_2485_low')} at the low edge) and the T/W requirement at its central value ({t('tw_central')}); the low edge "
          f"of {t('tw_low')} holds only under the conditions stated in Section 1. Every part except the open items in Section 9 is defined "
          f"in a scripted CAD with a ledger, drawings, a costed BOM and a test plan. The 2D CFD thrust is numerically "
          f"verified, while power and force direction were still drifting slowly, and the remaining uncertainties are named, "
          f"estimated and gated. Before the build, the team closes the CAD and analysis items listed in Section 7.2 and Section 9 (load set and "
          f"structural re-runs, assembly fixes, drawing tolerances); the thrust stand then measures the one quantity no analysis "
          f"here can settle, the absolute thrust of this rotor."),
    ]


# ---------------------------------------------------------------------------------------------- 11
def sec11():
    refs = [[str(k + 1)] + r for k, r in enumerate([
        ["IIT Bombay PUSHPAK, CycloProp: Advanced UAV Propulsion Challenge (official page)", "https://www.aero.iitb.ac.in/pushpak", "Requirements"],
        ["Benedict, M., Fundamental Understanding of the Cycloidal-Rotor Concept for MAV Applications, PhD thesis, University of Maryland, 2010", "https://drum.lib.umd.edu/handle/1903/11257", "Measured rotors (level check), pitch schedules, virtual camber, test methods"],
        ["Benedict, M., Jarugumilli, T., Chopra, I., Effect of Rotor Geometry and Blade Kinematics on Cycloidal Rotor Hover Performance, J. Aircraft, 2013", "doi:10.2514/1.C031461", "c/R optimum 0.5-0.8; asymmetric pitch"],
        ["Li et al., Hovering efficiency optimization of the cycloidal propeller with end plates, arXiv:2512.24258, 2025", "doi:10.48550/arXiv.2512.24258", "Measured figure of merit with and without end plates; 3D factor cross-check"],
        ["Dekterev et al., Effects of end faces design on parameters of cycloidal rotor, J. Phys. Conf. Ser. 1105, 2018", "doi:10.1088/1742-6596/1105/1/012029", "2D-to-3D ratios behind the k_T and k_P band"],
        ["Irwin, Toal, Krishna, A Low-Fidelity Method for Aerofoil Shape Optimisation for Curvilinear Blade Kinematics, arXiv:2608.20951, 2026", "doi:10.48550/arXiv.2608.20951", "Single-streamtube inflow basis of LOM-1"],
        ["Irwin, Toal, Krishna, The Role of Dynamic Stall in Aerofoil Shape Optimisation for Curvilinear Blade Kinematics, arXiv:2603.08277, 2026", "doi:10.48550/arXiv.2603.08277", "URANS method and the limits of 2D CFD"],
        ["Celik, I. B. et al., Procedure for Estimation and Reporting of Uncertainty Due to Discretization in CFD Applications, J. Fluids Eng., 2008", "J. Fluids Eng. 130(7): 078001", "Two-grid uncertainty index"],
        ["Parsons, E., Investigation and Characterization of a Cycloidal Rotor for Application to a MAV, MS thesis, University of Maryland, 2005", "http://hdl.handle.net/1903/3068", "Four-bar validation; test-rig lessons"],
        ["T-Motor Velox V2812 KV925 data", "https://www.ligpower.com/product/v2812-fpv-motor.html", "Motor rating 41.4 A (10 s), 78.6 g"],
        ["iFlight BLITZ E55 Single 55A ESC", "https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779", "ESC rating and telemetry"],
        ["Pololu #5200 380:1 micro metal gearmotor HPCB 6 V with encoder; DRV8838 carrier", "https://www.pololu.com/product/5200/specs", "Actuator torque, stall and gearbox limit"],
        ["Gates, Light Power & Precision Drive Manual (PowerGrip 2MGT)", "gates.com (drive manual)", "Belt rating at the motor pulley"],
        ["SKF 61804-2RS1 catalogue data; igus iglidur X material data; ISO 281", "https://www.igus.eu/plain-bearing/materials/high-temperatures/iglidur-x-material-data", "Bearing life; bushing p·v limits"],
        ["OpenFOAM Foundation v14; Gmsh; CalculiX 2.23; ParaView 6.0.1", "openfoam.org; gmsh.info; calculix.de; paraview.org", "CAE tools"],
        ["Team VAYU CRAFT, CycloDrone-M1 Stage 1 report, 27 Sep 2026", "supplementary package, stage1/", "Stage 1 baseline (Section 2)"],
        ["Migliore, P. G., Wolfe, W. P., Flow curvature effects on Darrieus turbines, 1980", "doi:10.2172/5049529", "Virtual camber, scope of LOM-1"],
        ["Kareer, S., Design & Development of a Cyclorotor, ME 594 Dual Degree Project II report, Dept. of Mechanical Engineering, IIT Bombay, June 2024", "IIT Bombay (DDP report)", "Background reading: cyclorotor design, pitch kinematics and CFD"],
    ])]
    ai = [
        ["AutoCAD Mechanical 2027 + AutoLISP", "Parametric 3D CAD, mass, clearance sweeps, STEP, drawings", "Whole model generated by script", "Rebuilt in a fresh start; parameter and material audits; pitch range equal to the Python solver"],
        ["OpenFOAM v14, Gmsh, ParaView 6.0.1", "2D URANS, meshes, flow-field extraction for the figures", "Production, verification and screening cases", f"checkMesh; grid, time-step and solver checks; re-run reproduces within {t('rerun_dev')}"],
        ["CalculiX 2.23", "Solid and beam FEA, rotor modes", "Scripted decks", "Hand-formula and force-balance checks; audit corrections listed in Section 7"],
        ["Python (numpy, scipy, matplotlib, pytest)", "Rotor model, kinematics, loads, sizing, figures, this report's build", "Core of the analysis chain", f"{t('tests_count')} automated tests; figure checks in SOURCES.md"],
        ["Claude Code (Anthropic AI assistant)", "Wrote and ran scripts and solvers, searched literature and catalogues, ran the 22 Nov audit, drafted documents, generated the figures and drafted this report", "Extensive, under team direction", "Numbers come from facts.py and were traced to their sources in a separate check (25 Nov); team review confirmed by the signed declaration (Section 11.2)"],
        ["ChatGPT (OpenAI)", "External review of an earlier report draft (13 Nov)", "Review comments only", "Comments assessed by the team"],
    ]
    return [
        H1("References, Data Traceability, and Design Integrity [5 Marks]"),
        Table(["No.", "Reference / Source", "Link / DOI / Datasheet", "Application in Design"], refs, widths=[0.35, 2.9, 1.6, 1.6],
              caption="Table 11.1. References", font_size=7.6),
        P("**Data traceability.** Every performance, mass, CFD, uncertainty and margin value in this report is produced by "
          "one file, facts.py, which reads or recomputes it from the source named beside it (the v21.2 value script, the CFD "
          "results and uncertainty study, the 22 Nov audit and the fix calculations). Geometry, catalogue ratings, tolerances "
          "and test gates are typed from the BOM, CAD, drawings and build-and-test plan; they were traced to those documents "
          "on 25 Nov. Every figure is listed with its script, data and the checks made in SOURCES.md. The supplementary "
          "package (Appendix A) holds the CAD, CFD cases, analysis scripts and tests."),
        H2("Digital / AI / CAE Tools Used"),
        Table(["Tool", "Purpose", "Nature / Extent of Use", "Team Verification Performed"], ai, widths=[1.2, 2.0, 1.1, 2.0],
              caption="Table 11.2. Digital, AI and CAE tools", font_size=8),
        PageBreak(),                       # the declaration and its signature block on one page
        H2("Design Integrity Declaration"),
        P("We confirm that the engineering design, calculations, CAD development, CAE setup, interpretation of results, and "
          "technical decisions presented in this report have been reviewed and verified by the team. The team accepts "
          "responsibility for the technical accuracy, validity, and integrity of the submitted work. The evaluation committee "
          "may request supporting calculation files, CAD models, scripts, solver files, design-history records, or other "
          "technical evidence and may require the team to explain, reproduce, modify, or defend the technical work presented "
          "in this report.", keep_next=True),
        Table(["Particular", "Details"], [["Team ID", "TM-68617291604"], ["Team Leader Signature", ""], ["Date", SUBMISSION_DATE]],
              widths=[1, 2.2], bold_first_col=True),
    ]


# ---------------------------------------------------------------------------------------------- end pages and appendices
DWG_NOTE = {"05_crank_rod": " The rod is drawn 1.5 mm thick; the amber note gives the adopted 2.0 mm.",
            "07_side_plate": f" The 'FOS >= 2 at {t('dwg07_strut_N')}' note on the strut feet is not established: the strut feet are unchecked."}


def appendices():
    files = [["Package file", f"{PACKAGE}.zip; README.md inside indexes it and MANIFEST.txt lists the size and "
                              f"SHA-256 checksum of every file"],
             ["CAD", "cad/cyclorotor_v21_1.stp (with .dwg, .SAT and the mass breakdown); cad/v21_2/ (CHANGES.md, "
                     "cyclorotor_v21_2.stp, mass ledger, checks/); AutoLISP source cyclorotor_v21_1*.lsp"],
             ["Drawings", "docs/report/figures/drawings/CycloDrone-M2_RevV21.1_01-09 at full size (the copies with the "
                          "v21.2 notes are in report_build/figures)"],
             ["CFD", "cfd/results/cyclo2d_og_prod, _og_prod_rerun, _og_medium, _og_dtcheck, _og_outer6, _og_1880, cyclo2d_nobl/e15/e16; tools/cfd"],
             ["Kinematics and rotor model", "tools/cyclo (vectoring.py, aero.py, kinematics.py); tools/tests"],
             ["FEA", "tools/fea (scripts, CalculiX decks and result summaries); docs/research/FEA_template_tables.md and "
                     "docs/research/figures/fea_template"],
             ["Uncertainty and design studies", "docs/research/CFD_results_v18.md Section 4; cfd/og_checks/compare_runs.py; "
                                                "docs/research/design_margin_study.md and aerodynamic_findings.md"],
             ["BOM, risks, tests", "docs/research/BOM_v21_1.csv; risk_register.md; build_test_plan.md"],
             ["Stage 1 report", "stage1/ (reference 16)"],
             ["This report", "report_build/ (facts.py, figs/, report/, SOURCES.md, figures/, data/forces/)"]]
    gloss = [["LOM-1", "our tuned low-order rotor model (momentum + quasi-steady blade elements)"],
             ["URANS, k-ω SST", "unsteady Reynolds-averaged Navier-Stokes with the SST turbulence model"],
             ["O-grid, NCC", "body-fitted mesh around each blade; non-conformal coupling between moving mesh zones"],
             ["U_T, U_P", "numerical uncertainty of thrust and power (root-sum-square of the checks)"],
             ["k_T, k_P", "assumed 3D-to-2D ratios of thrust and power"],
             ["e, e_eff", "eccentricity of the pin; effective value under load"],
             ["ψ, θ, ε, φ₀", "blade position (clockwise from the top); pitch angle (nose-out positive); turntable angle and thrust direction (counter-clockwise); flow-induced direction offset"],
             ["Z, C_T, FM", "non-dimensional thrust Z = T / (½ρ(ΩR)² · 2R·b), thrust coefficient (= Z/2), figure of merit"],
             ["BT-n", "bench test in the build-and-test plan"],
             ["v21.1, v21.2", "v21.1 is the CAD revision that is drawn; v21.2 is its change package (stepped bearing spacer, "
                              "film adhesive, governed speed 2495 ± 10 rpm, trim gate, no per-blade ballast). The three later "
                              "fixes (2.0 mm rods, equal crank pins, iglidur X bushings) are counted in the mass but not yet drawn"],
             ["22 Nov audit", "the team's internal ten-discipline review of the design and the report draft on 22 Nov 2026, "
                              "run with an AI assistant (Section 11); its corrections are carried through this report"],
             ["Amber boxes", "notes placed over the v21.1 drawing sheets and reused figures that give the current value where "
                             "the drawn note is superseded"]]
    ev = [[f"Thrust {t('T_2485_c')} at 2485 rpm", "CFD_results_v18.md; values_v21_2.py; facts.py", "2D CFD + assumed 3D factor; thrust numerics verified"],
          [f"T/W {t('tw_central')} / {t('tw_low')}", f"facts.py (mass {t('mass_build_g')} from fixes_2026_11_25.py Section 4)", "Prediction; low edge conditional"],
          [f"Shaft power {t('shaft_2495_c')} ({t('shaft_2495_band')}) at 2495 rpm", "post_forces.py (corrected); values_v21_2.py", "Prediction; drive margins disclosed"],
          [f"Pitch {t('pitch_top')} / {t('pitch_bot')}", "vectoring.py; CAD", "Same in the solver and the CAD"],
          [f"U_T {t('U_T')}, U_P {t('U_P')}", "compare_runs.py; CFD_results_v18.md Section 4", "Numerical uncertainty from the CFD checks"],
          ["Structural status", "audit 22 Nov Section 2; fixes_2026_11_25.py", "Mixed: see Table 7.2"],
          ["Figures", "SOURCES.md; the figure scripts (figs folder)", "Each figure checked against its data (25 Nov)"]]
    atlas = [
        fig("A2_cad_views", 6.4, "CAD views of the module: (a) front, (b) top, (c) isometric, (d) pitch mechanism (CAD v21.1).", "D.1"),
        fig("A3_blade_section", 6.4, "Blade cross-section: NACA 0015, chord 70 mm, spar on the 25 % pitch axis, foam core and "
            "CFRP skin (from drawing 02 and the BOM).", "D.2"),
        fig("A4_mass", 6.4, f"Mass: (a) from the CAD ledger ({t('mass_cad_g')}) to the expected build ({t('mass_build_g')}); "
            "(b) the CAD ledger by subsystem.", "D.3"),
        fig("A5_motion_code", 6.0, "Blade-motion definition in OpenFOAM: the dynamicMeshDict structure (tables elided) and the "
            "generator lines that compute the four-bar pitch and the spin-up.", "D.4"),
        fig("A1a_prod_periodicity", 6.6, "Production CFD at 2284 rpm: speed at eight quarter-turn positions over the last two "
            "turns. With four blades every quarter turn shows the same blade arrangement, and the flow repeats: the solution "
            "is periodic. Data: production 2D CFD run.", "D.5"),
        fig("A1b_startup", 6.6, f"Start-up: speed at four instants in the first 0.026 s of the smooth spin-up (production grid, "
            f"2284 rpm target); the rotor has turned {t('spinup_angle')} by the last panel.", "D.6"),
        fig("A1e_speed_medium", 6.6, "Speed at eight rotor angles 22.5° apart over two blade passages (finer grid, 2284 rpm). Data: finer-grid 2D CFD run.", "D.7"),
        fig("A1d_cp", 6.6, "Pressure coefficient at the same eight rotor angles (finer grid, 2284 rpm).", "D.8"),
        fig("A1c_vorticity", 6.6, "Vorticity (ω_z c/U_tip) at the same eight rotor angles (finer grid, 2284 rpm): blade wakes and shed vortices.", "D.9"),
        fig("A6_thrust_rpm_e", 6.0, "LOM-1 thrust against speed for eccentricities 12-16 mm (rod fixed), with the production CFD "
            "points at e 14 mm. LOM-1 is a trend model.", "D.10"),
        fig("A7_motor_current", 6.0, "Predicted motor current against rotor speed at the low, central and high power edges, "
            "with the 10-second rating and the team rules.", "D.11"),
        fig("A8_test_rig", 6.4, "Planned thrust stand (no hardware built yet).", "D.12"),
    ] + [fig(f"E_dwg_{n}", 5.4, f"Drawing {n[:2]}, {lbl} (revision v21.1; amber boxes carry the v21.2 changes where needed).{DWG_NOTE.get(n, '')}",
             f"D.{13 + i}")
         for i, (n, lbl) in enumerate((("02_blade", "blade"), ("03_spider", "spider"), ("04_shaft", "main shaft"),
                                       ("05_crank_rod", "crank and pitch rod"), ("07_side_plate", "side plate"),
                                       ("09_parts_list", "parts list")))]
    return [
        PageBreak(),
        Heading("Appendix A. Supplementary Files", 1, numbered=False),
        P("All items below are in the supplementary package that accompanies this report."),
        Table(["Item", "Location in the supplementary package"], files, widths=[1.3, 4.8], font_size=8),
        P("Where a supplementary file differs from this report, this report governs."),
        Heading("Appendix B. Glossary", 1, numbered=False),
        Table(["Term", "Meaning"], gloss, widths=[1.3, 4.8], font_size=8),
        Heading("Appendix C. Evidence Matrix", 1, numbered=False),
        Table(["Claim", "Evidence", "Status"], ev, widths=[1.8, 2.6, 1.7], font_size=8),
        PageBreak(),
        Heading("Appendix D. Flow-Field and Design-Study Atlas", 1, numbered=False),
        P("The full figure sets behind Sections 3-10. All are generated from the team's own CAD, CFD and analysis scripts; "
          "SOURCES.md in the supplementary package lists the script and data behind every figure in this report."),
    ] + atlas


def build_blocks():
    return front() + sec1() + sec2() + sec3() + sec4() + sec5() + sec6() + sec7() + sec8() + sec9() + sec10() + sec11() \
        + appendices()
