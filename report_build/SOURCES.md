# Figure sources and checks (Stage 2 report)

- Every figure in the report is listed here with its data source or script and what was checked by eye on 25 Nov 2026.
- Repo paths are relative to `C:\CycloProp\Cyclorotor-IITB-main\`.
- Scripts are in `figs/`.

| file | source data / script | checked |
|---|---|---|
| N1_orbit.png | `fig_kinematics.n1`: vectoring.pitch, data/forces/og_prod_blades.csv | checked 25 Nov: pitch labels match N11; net force 9.1° left, downwash right; 10 N scale arrow; re-drawn 26 Nov: the downwash arrow and the net-force leader moved off the ψ 180° and ψ 330° labels, typographic minus in the θ labels, checked by eye |
| N2_cfd_setup.png | `fig_cfd_setup.n2`: data/npz/prod/mesh.npz (cyclo2d_prod, t 0.3152 s) | checked 25 Nov: 248,194 cells; far field 2.2 m; TE wall layers visible; BC labels match case files |
| N3_flow_one_passage.png | `fig_fields.n3`: data/npz/medium (og_medium, 1/16-turn snapshots) | checked 25 Nov: thrust up, clockwise, blades on the 110 mm orbit, 4 distinct phases |
| N4_mean_flow.png | `fig_fields.n4`: 8 medium snapshots, griddata average | checked 25 Nov: force arrow 9.1° left of vertical, wake leans right (consistent) |
| N5_thrust_history_blades.png | `fig_forces.n5`: data/forces/og_prod_{total,per_rev,blades}.csv | checked 25 Nov: turn means reach 13.01 N; blade sum 13.09 N (forces_total includes the shaft) |
| N6_numerical_checks.png | `fig_forces.n6`: per-rev CSVs of og_prod, og_prod_rerun, og_medium, og_dtcheck, og_outer6; facts U components | checked 25 Nov: no B0 (audit H07); RSS 4.86 % / 24.2 % |
| N7_thrust_power_rpm.png | `fig_forces.n7`: facts.thrust, facts.PB | checked 25 Nov: 14.58 N at 2485 rpm; 411 W (265-586 W) at 2495 rpm |
| N8_pitch_amplitude.png | `fig_lom1.n8`: vectoring.lom1 (fixed rod 115.08), facts T/P of B0/E15/E16 | checked 25 Nov: screening points labelled with rod lengths (audit H08); LOM-1 vs CFD gap as audit H04 |
| N9_levelcheck.png | `fig_summary.n9`: facts.LEVEL_CHECK | checked 25 Nov: Z 0.57 / 0.54 ours; UMD 0.64 / 0.41 (the two measured rotors only) |
| N10_linkage.png | 1.4, 1.5 | `fig_kinematics.n10`: vectoring.fourbar | checked 25 Nov: \|C-E\| = 115.08 mm; θ +14.3° at ψ 60° |
| N11_pitch.png | `fig_kinematics.n11`: vectoring.pitch | checked 25 Nov: +45.71° / −27.13°; design dots on the e 14 curves |
| N12_steering.png | `fig_kinematics.n12`: facts.thrust, φ0 9.1° | checked 25 Nov: maximum vertical thrust at ε = −9.1° |
| N13_evolution.png | `fig_summary.n13`: facts S1_* and Stage 2 keys | checked 25 Nov: 534.0 g, 2.785 / 2.510; Stage 1 values from stage1_vs_stage2.md |
| N14_tw_mass.png | `fig_summary.n14`: facts.thrust(2485); facts.mass_official_g | checked 25 Nov: limit 536.1 g; 531.1 g and 534.0 g marked; 26 Nov: official-list mass 521.3 g (534.0 g without the ESC, wiring and hall sensor) added as a green drop line with markers at T/W 2.853 / 2.571 on the two curves, label clear of the lines and the legend, checked by eye; the script reproduced the previous image pixel for pixel before the change |
| A1a_prod_periodicity.png | `fig_fields.a1`: data/npz/prod turns 10.25-12 | checked 25 Nov: same blade phase every quarter turn; flow repeats |
| A1b_startup.png | `fig_fields.a1`: data/npz/prod first turn | checked 25 Nov: ramp start-up; titles legible |
| A1c_vorticity.png | `fig_fields.a1`: medium 8 snapshots | checked 25 Nov |
| A1d_cp.png | `fig_fields.a1`: medium 8 snapshots | checked 25 Nov |
| A1e_speed_medium.png | `fig_fields.a1`: medium 8 snapshots | checked 25 Nov |
| A2_cad_views.png | `reuse.py`: v21_1_front/top/iso/pitch_mechanism renders | checked 25 Nov: no numbers in the images |
| A3_blade_section.png | `fig_summary.a3`: drawing 02 and BOM rows 1-2 | checked 25 Nov: chord 70, pivot 17.5, spar 8 × 6.4, NACA 0015 |
| A4_mass.png | `fig_summary.a4`: cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv, facts | checked 25 Nov: ledger rows sum to 518.6 g; running total 534.0 g |
| A5_motion_code.png | `fig_cfd_setup.a5`: excerpts of cyclo2d_prod/constant/dynamicMeshDict and tools/cfd/make_cyclo2d.py | checked 25 Nov: text fits; excerpts condensed, tables elided |
| A6_thrust_rpm_e.png | `fig_lom1.a6`: vectoring.lom1 at 2284 rpm, scaled with rpm² | checked 25 Nov: end labels separated |
| A7_motor_current.png | `fig_summary.a7`: facts.PB, KV925, 1.16 A no-load | checked 25 Nov: 30.3 A (73 %), 42.8 A (103 %) at 2495 rpm |
| A8_test_rig.png | `fig_redraw.test_rig`: redrawn from testplan/test_rig_schematic.png with 5.5:1, gearmotor encoder, BT-8 sensor ≥ 0.75 N·m | checked 25 Nov: old 4.5:1 and XL330 removed |
| E_workflow.png | `fig_redraw.workflow` (replaces stale workflow/w1) | checked 25 Nov: no 505.1 g, 2.937, 2480 ± 25 or Campbell claim |
| E_power_signal.png | `fig_redraw.power_signal` (replaces stale power_signal_flow) | checked 25 Nov: BLITZ E55, 12 mm belt 5.5:1, #5200 + DRV8838 |
| E_control_logic.png | `fig_redraw.control_logic` (replaces stale w5) | checked 25 Nov: 2495 ± 10 rpm, watchdog 2515, trim gate 14.0-14.4 mm |
| E_assembly_sequence.png | `fig_redraw.assembly_sequence` (replaces r7; audit rows 359-362) | checked 25 Nov: no CG ballast; upper spider closed over spars; open steps listed; 26 Nov: audit finding codes removed from the box title |
| E_architecture.png | `fig_redraw.architecture`: v21_1_architecture_base.png + anchors CSV | checked 25 Nov: title no longer 505.1 g; rod and mounting labels corrected |
| E_cad_iso.png | `reuse.py`: v21_1_iso.png | checked 25 Nov: no text |
| E_vectoring_cad.png | `reuse.py`: v21_1_vectoring_0/90/180/270 | checked 25 Nov: no text |
| E_exploded.png | `fig_redraw.exploded`: v21_1_exploded.png with numbered part labels; part groups from c211f:views in cyclorotor_v21_1_figures.lsp | checked 26 Nov: 18 callouts land on the named parts; names against the LISP groups and Figure 9.3 |
| E_section_drive.png | `reuse.py`: v21_1_section_drive.png | checked 25 Nov: part labels only (61804 centres 70) |
| E_fea.png | `reuse.py`: fea_template blade_skin, blade_spar, crank, ecc_asbuilt_tt, frame_struts, cage_v19 | checked 25 Nov: titles show v18/v19 geometry and old loads; captions say so and point to Table 7.2 |
| E_dwg_01_general_arrangement.png | `reuse.py` patch | checked 25 Nov: 505.1 g / 2480 rpm / mounting note covered by an amber box; 26 Nov: audit finding code removed from the amber note |
| E_dwg_02_blade.png | `reuse.py` (no patch) | checked 25 Nov: notes current (14.50 g per blade CAD) |
| E_dwg_03_spider.png | `reuse.py` patch | checked 25 Nov: iglidur J → X |
| E_dwg_04_shaft.png | `reuse.py` (no patch) | checked 25 Nov: notes current |
| E_dwg_05_crank_rod.png | `reuse.py` patch | checked 25 Nov: Goodman 1.63 and spar root FOS covered; rod 2.0 mm note (dimension still drawn 1.5) |
| E_dwg_06_turntable_insert.png | `reuse.py` patch | checked 25 Nov: trim gate 14.0-14.4 mm at 2495 rpm |
| E_dwg_07_side_plate.png | `reuse.py` patch | checked 25 Nov: "BOLTED AT BOTH PLATES" covered; 26 Nov: audit finding code removed from the amber note |
| E_dwg_08_bearing_cartridge.png | `reuse.py` (no patch) | checked 25 Nov: notes current |
| E_dwg_09_parts_list.png | `reuse.py` patch | checked 25 Nov: totals 505.1 g, 2480 rpm, 2.937 / 2.642 covered |

Re-drawn after the final review (25 Nov), re-checked by eye: N6 ("total" label), N7 (legends, U_P 24.2 %), N8 (legend), N9 (twin rotor = vehicle hover weight ÷ 2; label offsets), N10 (title without "as built"), N11 (legends), N12 (in-plot note removed; caption states the ideal model), A4 (panels stacked), A7 (rule label), A8 (DAQ text), E_control_logic (θ_j(ψ) = θ(ψ + ε); pre-set to be re-established), E_assembly_sequence (open items H18, H19, H20), E_architecture (standoffs 6 × 5).

Polish pass (25 Nov, user request), all figures regenerated and re-checked by eye:
- Every chart: plain-typed symbols (U_T, U_P, k_T, k_P, e_eff, θ_max, C_p, U_tip, φ_T, ε_cmd, θ_j, f_n) now print as real subscripts (style.mathsub in save(); A5 code excerpt exempt).
- E_workflow: loop labels A-C right of every line, E line moved, D label next to its own dashed line.
- E_power_signal: 6 V rail (vehicle / bench supply, off-module) feeds the gearmotor; hall-index line re-routed; duplicate "15T pinion" label removed.
- E_section_drive (reused CAD image): amber note replaces the "(M5)" legend entry (maker lists a 4 mm shaft, audit H16/H18); the "61804 centres 70" label is re-drawn above the leader line that crossed it (text and position unchanged).

Final pass (25 Nov, user request): N9 re-drawn with the two measured Maryland rotors only; drawing notes 01, 07 and 09 re-worded as revision notes ("REVISION v21.2", "open design item"); all re-checked by eye.
