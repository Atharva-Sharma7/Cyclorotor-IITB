# Fresh Stage 2 Report (thesis-style figures) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a fresh Stage 2 report from the official template.
- Deliverables: `Stage2_CycloProp_Report_fresh.docx` plus an Edge-printed preview PDF.
- Figures follow the thesis's figure types, generated from our own CFD, kinematics, model and CAD data.

**Architecture:**
- One fact module (`facts.py`) holds every quoted number with its source.
- Figure scripts (Windows matplotlib, plus WSL pvpython for flow fields) write PNGs to `figures/`.
- A content model (`report/content.py`) feeds two writers: raw-OOXML .docx from the template's parts, and an HTML twin printed by Edge.
- A checker scans the result.

**Tech Stack:**
- Windows Python 3.12 with numpy, matplotlib, pandas, scipy, PIL and pytest. No new packages.
- WSL Ubuntu with OpenFOAM 14 (`reconstructPar`, `foamToVTK`) and ParaView 6.0.1 `pvpython`.
- Microsoft Edge (headless print) and Windows.Data.Pdf (`render_pdf.ps1`).

**Spec:** `C:\CycloProp\report_stage2_fresh\DESIGN.md`. Read sections 3, 6, 7, 12a and 12b. Working facts are in `NOTES.md`.

All paths below are relative to `C:\CycloProp\report_stage2_fresh\` unless they start with `repo/` (= `C:\CycloProp\Cyclorotor-IITB-main\`).
There is no git here, so each task ends with a verification step, not a commit.

## Global Constraints

- **Repository.** Never write inside `repo/`, `C:\CycloProp\report_v21_2\` or `C:\CycloProp\audit_2026-11-22\`. Read only.
- **Numbers.** Every number in report text comes from `facts.py`. No number is typed into `content.py`, except Stage 1 history values, which also live in `facts.py`.
- **Banned stale values** (DESIGN §3):
  - 343.4 W, 505.1 g, 2.937, 2.642, "2480 ± 25";
  - 81.6 % throttle, actuator 2.1×, vibration 10.2 %, crank 1.63, rods 2.96;
  - "every part passes", "within ±5 % of two measured rotors";
  - 178.8 W unless labelled orbital-only; FM 0.72 or 0.50;
  - "14 Nov", "build-ready" without "not yet" or "after".
- **Labelling.** Model results are labelled "2D CFD" or "LOM-1 (tuned low-order model)", never "measured" or "validated". There is no prototype data of any kind.
- **Air density.** 1.20 kg/m³ everywhere.
- **Field pictures.** Rotate the module frame so thrust (+x) points up: (x, y) → (−y, x). Captions say "thrust axis vertical, rotor turns clockwise".
- **Mass basis** (DESIGN §12b): equal pins + 2.0 mm rods + iglidur X are adopted. The mass is 531.104 + 1.92 + 2.95 − 2.02 = 533.954 g, quoted as 534.0 g. It assumes the balance masses go. The CAD and drawings not yet showing this is disclosed.
- **CFD basis.**
  - 2D production 13.01 N / 210.0 W at 2284 rpm. 1880 rpm O-grid 8.66 N / 115.1 W.
  - U_T 4.86 %, U_P 24.23 %.
  - k_T 0.90 / 0.95 / 1.00; k_P 1.55 / 1.35 / 1.15; tare 10 %.
- **Figures.** PNG at 220 dpi or more, at most 2400 px wide. Every caption names the case, rpm and source.
- **Rounding** (as in `values_v21_2.py`): thrust, T/W and margins round down; mass, power, current and rpm round up or outward.

## Review Focus

1. **Word rejects the .docx** because of unescaped `& < >`, a missing relationship or a bad content type. Test: Task 7 `test_docx_roundtrip_special_chars`.
2. **Greek letters, ½, ², ±, ° or · render as boxes** in the Arial MT fallback or Edge. Test: Task 7 `test_html_charset_utf8`, plus the Task 10 page review.
3. **Old values printed inside reused images** escape the text checker. Test: Task 9 `test_every_reused_image_has_checked_entry` against `SOURCES.md`.
4. **Wrong frame in field pictures** (thrust not up, or rotation sense flipped). Test: Task 3 `test_rotation_keeps_orientation_and_thrust_up`.
5. **The .docx is too large or slow to open** because of huge PNGs. Test: Task 7 `test_media_size_limits` (each image ≤ 1.5 MB, total ≤ 40 MB).

---

### Task 1: Fact module and figure style

**Files:**
- Create: `facts.py`, `figs/style.py`, `tests/test_facts.py`

**Interfaces:**
- Produces:
  - `Fact(key: str, value: float | str, unit: str, text: str, source: str)`, a frozen dataclass.
  - `FACTS: dict[str, Fact]`, `v(key) -> float`, `t(key) -> str` (formatted text, unit included).
  - `STRUCT_ROWS: list[dict]` with keys `part, case, value, limit, status, source`.
  - `LEVEL_CHECK: list[dict]` with keys `label, rpm, Z, kind, note, source`.
  - `figs/style.py`: `setup() -> None`, `save(fig, name: str) -> pathlib.Path` (writes `figures/<name>.png`), `PALETTE: dict`, `CMAP_SPEED = "turbo"`, `CMAP_DIV = "RdBu_r"`.

- [ ] **Step 1: Write the failing tests** (`tests/test_facts.py`):

```python
from facts import v, t, FACTS, STRUCT_ROWS, LEVEL_CHECK
def test_mass_basis():
    assert abs(v("mass_build_g") - 533.954) < 0.01 and t("mass_build_g") == "534.0 g"
def test_tw_at_2485():
    assert t("tw_central") == "2.785" and t("tw_low") == "2.510"
    assert t("mass_limit_g") == "536.1 g" and t("mass_spare_g") == "2.1 g"
def test_thrust_and_power():
    assert t("T_2485_c") == "14.58 N" and t("T_2485_low") == "13.14 N" and t("T_2485_high") == "16.11 N"
    assert t("P2D_2284") == "210.0 W" and t("P2D_2284_pitch") == "31.2 W" and t("T2D_1880") == "8.66 N"
    assert t("shaft_2495_c") == "411 W" and t("motor_I_high") == "42.8 A" and t("belt_sf_high") == "1.16"
def test_fm_ct_z():
    assert t("FM_2D") == "0.615" and t("FM_3D") == "0.42" and t("CT_3D") == "0.27"
    assert 0.53 < v("Z_3D_2284") < 0.56 and 0.56 < v("Z_2D_2284") < 0.58
def test_every_fact_has_source():
    assert all(f.source.strip() for f in FACTS.values())
    assert all(r["source"] for r in STRUCT_ROWS) and all(r["source"] for r in LEVEL_CHECK)
```

- [ ] **Step 2: Run.** Command: `python -m pytest tests/test_facts.py -q`. Expected: FAIL (no module `facts`).

- [ ] **Step 3: Implement `facts.py`.** Compute rather than copy where a formula exists.
  - **Thrust.** Reuse the `values_v21_2.py` method (U_new 0.0486, k_trim 0.9984, scaling (n/2480)², `dn`/`up` rounding) with m = 533.954 g.
    Also give the air-temperature limit for 2.5 at the low edge, V3115 (+35.2 g) and the 2400 rpm cap at the new mass.
  - **Shaft, electrical, current, ESC, belt:** from P2D 210.0, k_P band and U_P 0.2423, exactly as `values_v21_2.py`. These are mass-independent.
  - **Z.** Z = T / (0.5·1.20·(ΩR)²·2R·b).
    - Our values: 2D 13.01 N and 3D 12.36 N at 2284 rpm, with R 0.110 and b 0.250.
    - UMD quad: 1.91 N at 1800 rpm, R 0.0762, b 0.15875. UMD twin: 1.47 N at 2000 rpm, R 0.0762, b 0.1524 (`repo/docs/research/aerodynamic_findings.md` lines 19-20).
    - Thesis-quoted: "≈1.0-1.05" for the UMD all-terrain rotor at 800-1600 rpm, and "0.8-0.9" for the Kareer prototype at 300-800 rpm (kind `quoted`).
  - **FM_3D** = 0.615 × 0.95^1.5 / 1.35.
  - **STRUCT_ROWS** come from audit §2 and CHANGES §9: spar fatigue 2.52 pass; spar static re-run (est. 1.68); crank and crank pin not established; root foam unproven; rod 2.0 mm 3.13 (hand calc); iglidur X p·v 1.17 against 1.32 dry and about 2.6 greased; insert re-run (est. ≤ 1.3); shaft about 2.1 est.; bearings L10 about 3,900 h est.; frame (v20) 0.28° / 59 MPa re-run on v21.1; vibration unknown, re-run; limit speed not established (2390-2960 vs 2728 rpm).
  - **Also include:** actuator margins (1.07 / 0.90 / 0.67; gearbox 2.68 / 2.26 / 1.68; stall ≥ 3.35; slew 91 / 88 / 79 °/s), the uncertainty components (0.47, 4.40, 1.66, 1.14 thrust; 0.79, 24.1, 2.00, 1.83 power), geometry, the speed set-point and watchdog, the trim gate, and Stage 1 values from `repo/docs/research/stage1_vs_stage2.md`.
  - **Check first.** Run `python -P -E repo/cad/v21_2/checks/fixes_2026_11_25.py` once (read-only) and confirm +1.92 / +2.95 / −2.02 g in its section 4 before hard-coding them.

- [ ] **Step 4: Implement `figs/style.py`** as `setup()`, `save()` and the palette.
  - Fonts: DejaVu Sans 9 pt; axes in the colour ink #333.
  - Series colours, colour-blind-safe (Okabe-Ito): `#0072B2 #E69F00 #009E73 #D55E00 #CC79A7 #56B4E9 #000000`.

- [ ] **Step 5: Run.** Command: `python -m pytest tests/test_facts.py -q`. Expected: 5 passed.

### Task 2: CFD force data and force figures (N5, N6, N7)

**Files:**
- Create: `figs/cfd_forces.py`, `figs/fig_forces.py`, `tests/test_cfd_forces.py`
- Outputs: `data/forces/*.csv`, `figures/N5_thrust_history_blades.png`, `figures/N6_numerical_checks.png`, `figures/N7_thrust_power_rpm.png`

**Interfaces:**
- Consumes: `facts.v/t`, `style.setup/save`.
- Produces:
  - `per_rev(case_dir: Path) -> pandas.DataFrame[rev, T_N, P_W]`. These are 2D-equivalent at the 250 mm span and time-weighted. Power includes pitching work.
    It works by putting `repo/tools/cfd` on `sys.path` and calling `input_power.power_history` and `read_meta`, as `post_forces.py` does.
  - `blade_history(case_dir) -> pandas.DataFrame[t, psi_deg, Fx1..Fx4, Fy1..Fy4]`, from `postProcessing/forces_blade{1..4}/*/forces.dat`, × 250 for span.
    For restarted cases, later segments supersede earlier ones.
  - `data/forces/og_prod_blades.csv` is used by Task 4 (N1).

- [ ] **Step 1: Tests.**
  - `test_per_rev_prod`: last-2-rev mean T within 0.02 N of 13.01 and P within 0.2 W of 210.0, for `repo/cfd/results/cyclo2d_og_prod`.
  - `test_blades_sum`: summed blade Fx over the last 2 revs is within 1 % of the total.
- [ ] **Step 2: Run.** Command: `python -m pytest tests/test_cfd_forces.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement `figs/cfd_forces.py`.** Cache the CSVs for og_prod, og_1880, og_medium, og_dtcheck, og_outer6 and nobl/e15/e16 (archived dirs).
  The re-run case is read through `\\wsl.localhost\Ubuntu\home\atharv_kshatriya\OpenFOAM\atharv_kshatriya-14\run\cyclo2d_prod`.
- [ ] **Step 4: `figs/fig_forces.py`.**
  - **N5**, 3 panels:
    - (a) total 2D thrust against time over 12 turns, with turn-averaged markers (thesis 4.9);
    - (b) the four blade forces along the thrust axis against time over the last 2 turns, as 4 small panels (thesis 4.40-4.43);
    - (c) blade force against azimuth with all four blades overlaid.
  - **N6**, 3 panels:
    - (a) per-turn thrust for production, production re-run, medium grid, half time step and 6 outer iterations;
    - (b) the same for power;
    - (c) horizontal bars of the U_T and U_P components with their RSS 4.86 % / 24.23 %.
    - **No B0** (audit H07).
  - **N7**, 2 panels:
    - thrust and shaft power against rpm 1500-2700;
    - central curve with the k-factor and U bands;
    - 2D CFD points at 1880 and 2284 rpm;
    - shaded governed band 2485-2505 rpm; 10 N line; values from `facts`.
- [ ] **Step 5: Run the tests and the script.** Expected: tests pass and three PNGs exist. Open each PNG and check axes, labels and units by eye.

### Task 3: Flow-field and mesh extraction, field figures (N2, N3, N4, A1)

**Files:**
- Create: `wsl/export_slices.sh`, `wsl/slice_fields.py`, `wsl/slice_mesh.py`, `figs/frames.py`, `figs/fig_fields.py`, `figs/fig_cfd_setup.py`, `tests/test_frames.py`
- Outputs: `data/npz/<case>/t<time>.npz`, `data/npz/mesh_prod.npz`, `figures/N2_cfd_setup.png`, `N3_flow_one_passage.png`, `N4_mean_flow.png`, `A1a..A1e_*.png`, `A5_motion_code.png`

**Interfaces:**
- Produces:
  - Field npz: `x, y, ux, uy, p, wz, tri`. Point data at z0, as in `repo/cfd/results/cyclo2d_og_prod/render/slice_npz.py`.
  - Mesh npz: `seg` (N, 2, 2) edges at z0 and `patch_xy: dict-like` arrays of wall-patch outlines (blade walls, outer).
  - `figs/frames.py`: `to_display(x, y) -> (X, Y)`, the (x, y) → (−y, x) rotation.

- [ ] **Step 1: Test.** `test_rotation_keeps_orientation_and_thrust_up`:
  - `to_display(1, 0) == (0, 1)`;
  - the determinant of the rotation is +1;
  - the CFD mean force (Fx 12.85, Fy 2.06) maps to within 10° of +y.
- [ ] **Step 2: Run it.** Expected: FAIL. **Step 3:** implement `figs/frames.py`. Run again: PASS.
- [ ] **Step 4: WSL export.** Adapt `repo/.../render/extract_vtk.sh` into `wsl/export_slices.sh <case> <npz_out_dir> <times...>`.
  - Scratch copy under `/home/atharv_kshatriya/OpenFOAM/atharv_kshatriya-14/run/render_XXXX`.
  - `nice -n 19`, then reconstructPar, then foamToVTK `(U p)`, then pvpython `slice_fields.py`.
  - Delete the scratch copy.
  - Times:
    - cyclo2d_prod: `0.006567425569 0.01313485114 0.01970227671 0.02626970228` and the 8 times `0.2692644483 … 0.3152364273`;
    - cyclo2d_og_medium: the 8 times `0.1986646234 … 0.2101576182`.
  - Mesh: `slice_mesh.py` on prod at `0.3152364273`.
  - Run from Git Bash with `MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu -- bash "/mnt/c/Users/ATHARV KSHATRIYA/…"`, in the background. Expected: 21 field npz files + 1 mesh npz.
- [ ] **Step 5: `figs/fig_fields.py`.** Speed is |U|/U_tip on `turbo`, 0-1.2. Cp = p / (½ U_tip²) on `RdBu_r`, ±3. Vorticity ω_z·c/U_tip on `RdBu_r`.
  - **N3:** medium grid at 2284 rpm. Speed (top row) and Cp (bottom row) at 4 phases 0, 22.5, 45, 67.5° across one blade passage. Caption: "1/16-turn snapshots exist only for the grid-check run".
  - **A1a:** production, 8 quarter-turn snapshots, turns 10.25-12. All at the same blade phase, so the figure shows periodicity.
  - **A1b:** start-up turn ¼, ½, ¾, 1.
  - **A1c / A1d:** medium vorticity and Cp at 8 snapshots.
- [ ] **Step 6: N4 (`fig_fields.py`).**
  - Average the 8 medium snapshots on a 400 × 400 grid (scipy `griddata`, linear).
  - `streamplot` coloured by speed.
  - Arrows for the CFD net force direction (80.9°, so 9.1° off the design axis) and the wake.
  - Caption states "phase average of 8 snapshots over two blade passages; finer grid, not fully periodic (CFD_results_v18 §4)".
- [ ] **Step 7: `figs/fig_cfd_setup.py` → N2.**
  - (a) Domain and boundary-condition schematic, drawn from `patch_xy` radii. Labels: outer totalPressure / pressureInletOutletVelocity; walls movingWallVelocity; NCC interfaces rotor / far-field and blade / rotor; frontAndBack empty.
  - (b) Full mesh, (c) rotor region, (d) one blade O-grid, (e) trailing-edge close-up. Thin rasterized edges.
  - Cell count and y⁺ come from facts.
- [ ] **Step 7b: A5 (thesis 4.4).** `fig_cfd_setup.py` renders a monospace excerpt of the case's `constant/dynamicMeshDict` structure: multiSolidBody; the rotor table; blade *n* multiMotion {spin, pitch about the pivot (0.11, 0)}.
  Table values are elided as "…". Add the lines of `repo/tools/cfd/make_cyclo2d.py` that generate the pitch table from the four-bar.
- [ ] **Step 8: Verify.** Run all field scripts, then open every PNG. Check that blades sit on the 110 mm circle, thrust is up, the colour bars carry units, and none of the 4 N3 phases are duplicates.

### Task 4: Kinematics and LOM-1 figures (N1, N8, N10, N11, N12, A6)

**Files:**
- Create: `figs/fig_kinematics.py`, `figs/fig_lom1.py`, `tests/test_kinematics_figs.py`

**Interfaces:**
- Consumes: `repo/tools/cyclo/vectoring.py`, imported via `sys.path`. Uses `GEOM`, `pitch(az, g)`, `fourbar(g)`, `lom1(g, rpm, calib, e_span)` and `V18.with_(e=…)`.
  Also `data/forces/og_prod_blades.csv` (Task 2), and `facts`.
- Produces: `figures/N1_orbit.png`, `N8_pitch_amplitude.png`, `N10_linkage.png`, `N11_pitch.png`, `N12_steering.png`, `A6_thrust_rpm_e.png`.

- [ ] **Step 1: Tests.**
  - `test_design_pitch_range`: the max/min of `pitch` over 0-360° at GEOM is +45.70 / −27.13° (±0.02).
  - `test_lom1_fixed_rod_monotonic`: LOM-1 thrust at 1880 rpm with L fixed at 0.11508 rises from e 12 to 14 mm.
- [ ] **Step 2: Run them.** They should pass on the existing tools. If not, stop and report.
- [ ] **Step 3: `fig_kinematics.py`.**
  - **N1** (thesis 1.1, 1.2): 12 azimuths and NACA 0015 outlines (c 70, pivot 25 %) at their pitch. Each carries the phase-averaged CFD blade force vector (2284 rpm, last 2 turns). Rotation arrow, net force 9.1° off vertical, downwash arrow.
  - **N10:** labelled linkage geometry at a 60° azimuth: O, E, e = 14, R = 110, crank 25, rod 115.08, ψ, θ, tangent, chord.
  - **N11** (thesis 3.1-3.4, 5.1), three panels:
    - (a) pitch against azimuth for 4 blades, plus the least-squares 1-harmonic sinusoid, with dashed lines at 90/180/270°;
    - (b) top and bottom pitch against e from 8 to 16 mm at L = 115.08 and crank lengths 22, 25 and 28 mm;
    - (c) top and bottom pitch against crank length from 20 to 30 mm for e = 12, 14 and 16. In (c), L is re-solved so that the pitch at e = 0 equals the design value.
  - **N12** (thesis 6.17, 6.18): vertical and side thrust against turntable angle ε from −180 to 180° at 2000, 2284, 2485 and 2505 rpm.
    - T(n) is from facts; direction φ = ε + φ0 with φ0 = 9.1° (CFD) and a ±10° band.
    - Mark ε = −9.1° for maximum vertical thrust.
- [ ] **Step 4: `fig_lom1.py`.**
  - **N8:** LOM-1, both calibrations, thrust and power against top pitch amplitude at fixed L = 115.08 (e varied).
    Overlay the screening CFD points B0, E15 and E16 at 1880 rpm, labelled with "L 115.08 / 114.65 / 114.30 mm, 109k-cell screening mesh", plus the production O-grid point at 1880 rpm.
    The caption says this is not an offset effect (audit H08).
  - **A6:** thrust against rpm for e = 12-16 mm (LOM-1, fixed L).
- [ ] **Step 5: Verify.** Run the tests and scripts, then open every PNG.

### Task 5: Summary, level-check and appendix figures (N9, N13, N14, A3, A4, A7)

**Files:**
- Create: `figs/fig_summary.py`. Output: the 6 PNGs.

**Interfaces:**
- Consumes: `facts` (`LEVEL_CHECK`, mass and T/W keys, Stage 1 keys), `repo/cad/v21_2/cyclorotor_v21_2_mass_breakdown.csv`.

- [ ] **Step 1: N9.** Z against rpm, 0-3000 rpm.
  - Our 2D and 3D points at 1880 and 2284 rpm, plus the 3D band bar.
  - UMD quad and twin as filled squares (measured).
  - The thesis-quoted ranges as hatched spans (kind `quoted`).
  - Annotate each with pitch schedule and solidity. Title it "level check, different rotors, not validation".
- [ ] **Step 2: N13.** Grouped bars for thrust, mass and T/W: Stage 1 claim against Stage 2 (534.0 g, 2.785 / 2.510).
- [ ] **Step 3: N14.** Central and low-edge T/W against mass, 480-560 g.
  Lines for 2.5 (official) and 2.625 (team). Markers at 534.0 g and at the 536.1 g limit.
- [ ] **Step 4: A3.** Blade section: NACA 0015 at c 70 with the spar tube 8 × 6.4 on the 25 % pivot, the foam core and 2-ply CFRP skin (BOM rows 1-2). Dimension labels.
  **A4:** mass by subsystem, in the order CSV → corrections → likely items → fixes = 534.0 g, as a waterfall. Subsystem mapping is by part-name prefix and is written in the script.
  **A7:** motor current against rpm, 2300-2550, at the low, central and high power edges. Lines for the 41.4 A 10-s rating and the team 60 % and 80 % rules.
- [ ] **Step 5: Verify.** Run, then open each PNG. Check the numbers on the plots against `t()` values.

### Task 6: Redraws, reused images and SOURCES.md

**Files:**
- Create: `figs/fig_redraw.py`, `figs/reuse.py`, `SOURCES.md`

**Interfaces:**
- Produces:
  - Redraws: `figures/E_workflow.png`, `E_power_signal.png`, `E_control_logic.png`, `E_architecture.png`.
  - Copied or patched images with the prefix `E_`.
  - `SOURCES.md`: one table row per figure with `file | thesis analogue | source data/script | checked (date, what was checked)`.

- [ ] **Step 1: Redraw the three diagrams** (boxes and arrows in matplotlib) with current content.
  - **Workflow:** v21.2, 534.0 g, 2.785 / 2.510, 2495 ± 10 rpm, corrected power, no Campbell claim. Vibration is "re-run (audit C07)".
  - **Power and signal:** V2812 KV925, BLITZ E55 55 A, 2MGT 12 mm 130T belt 16T/88T 5.5:1, Pololu #5200 380:1 + DRV8838, 68T/15T, hall index, Pico 2 controller, 6S battery off-module.
  - **Control logic:** governor 2495 ± 10 rpm, watchdog 2515, trim gate e_eff 14.0-14.4 mm at 2495 rpm, 14.58 N at 2485 rpm.
- [ ] **Step 2: `E_architecture.png`.** Re-annotate `repo/docs/research/figures/v21_1_architecture_base.png` using its anchors CSV and labels JSON.
  - New title: "CAD v21.1 geometry; expected build 534.0 g with the v21.2 fixes".
  - Label 5: "Four-bar: 7075 cranks + CFRP rods (2.0 mm in v21.2; CAD shows 1.5 mm)".
- [ ] **Step 3: `reuse.py`.** Copy the CAD renders, assembly steps (r7, r9), exploded view, drive section, vectoring views and pitch mechanism, the test-rig schematic (`testplan/test_rig_schematic.png`, A8, checked for stale values like the rest), and the FEA plots: blade skin, crank, eccentric insert as-built, frame struts.
  - Do not use the Campbell or safe-window plots: the vibration result is invalid (C07).
  - For drawings 01-09 (RevV21.1), find the pixel boxes of stale fields (505.1 g, 2480 or 2490 rpm, 1.5 mm rods) by opening each image.
  - Draw a visible amber patch reading "superseded: see Table 10.x" and record each box in `reuse.py`.
- [ ] **Step 4: Verify.** Open every `E_` image. Each must have a `SOURCES.md` row with a "checked" note naming what was checked.

### Task 7: Writers (OOXML .docx and HTML twin)

**Files:**
- Create: `report/model.py`, `report/ooxml.py`, `report/html_twin.py`, `tests/test_writers.py`

**Interfaces:**
- Produces (`report/model.py`):
  - dataclasses `Heading(text: str, level: int, numbered: bool = True)`, `Para(text: str, style: str = "BodyText")`, `Bullets(items: list[str])`, `Table(header: list[str], rows: list[list[str]], widths: list[float] | None = None, caption: str | None = None)`, `Figure(path: str, width_in: float, caption: str, fig_id: str)`, `PageBreak()`, `TOC()`;
  - `Block = Heading | Para | Bullets | Table | Figure | PageBreak | TOC`;
  - inline markup in `text`: `**bold**`, `*italic*`, `^{sup}`, `_{sub}`.
- Produces (writers):
  - `report/ooxml.py`: `build_docx(blocks: list[Block], template: Path, out: Path) -> None`.
  - `report/html_twin.py`: `build_html(blocks, out_html: Path) -> None` and `print_pdf(out_html: Path, out_pdf: Path) -> None` (Edge, own `--user-data-dir`, Start-Process).

- [ ] **Step 1: Tests.**
  - `test_docx_roundtrip_special_chars`: blocks containing `& < > ± ½ θ ψ ² °` give a zip with `[Content_Types].xml`, a `word/document.xml` that parses with `xml.etree`, and the text intact after unescape.
  - `test_images_resolve`: every `r:embed` id exists in `word/_rels/document.xml.rels`, and its target exists in the zip.
  - `test_headings_numbered`: `Heading(level=1)` carries `<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/>` and level 2 carries `ilvl 1`, copied from the template.
  - `test_media_size_limits`.
  - `test_html_charset_utf8`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `build_docx`.**
  - Copy every template part except `word/document.xml`.
  - Write a new body. Keep the template's first-section `sectPr` with its header and footer references (Letter, margins as in the template).
  - Styles: `Title`, `Heading1` with `numPr` (levels 0 and 1, from the template's pPr), `BodyText` 11 pt, `TableParagraph` 9 pt.
  - Tables: borders 4/8 pt grey and a header fill `#D9E2F3`.
  - Images inline (`wp:inline`) at `width_in`. Captions in 9 pt italic.
  - Add `<w:updateFields w:val="true"/>` to `settings.xml`. Add the `png` Default to the content types.
- [ ] **Step 4: Implement `build_html` and `print_pdf`.** Letter page, Arial, the same numbering text as the docx (the builder computes the numbers).
- [ ] **Step 5: Run.** Command: `python -m pytest tests/test_writers.py -q`. Expected: all pass.
  Then open the test .docx once in Word on screen (`Start-Process`). Expected: no "unreadable content" prompt. Close it.

### Task 8: Report content

**Files:**
- Create: `report/content.py`

**Interfaces:**
- Consumes: `facts.t/v`, `STRUCT_ROWS`, `LEVEL_CHECK`, the model classes, and the figure files from Tasks 2-6.
- Produces: `build_blocks() -> list[Block]`.

- [ ] **Step 1: Front matter and template blocks.**
  - Title, the team table (VAYU CRAFT, TM-68617291604, date "to be entered by the team leader", design "CycloDrone-M2, CAD v21.2 change package on v21.1 geometry").
  - The weightage table, verbatim. Then TOC.
- [ ] **Step 2: Sections 1-4.** Keep each template prompt as an italic lead-in, then our answer.
  - §1: the template table filled from facts, and the top-3 reasons and risks.
  - §2: evolution table, assumptions, open questions, N13.
  - §3: requirements table, N1 and E_architecture, CAD views reference D.
  - §4: E_workflow, the tool table, cross-links.
- [ ] **Step 3: Section 5** (18 marks), in the thesis's figure-led explanatory style. N2, N3, N4, N5, N6, N7, N8 and N9 inline.
  - The template tables (methodology, matrix with P1, P2-grid, dt, outer, 1880, screening) and required outputs.
  - Model roles. The 3D band presented as an assumption (H12).
- [ ] **Step 4: Section 6.**
  - N10, N11 and N12 inline, plus E_vectoring CAD views and E_control_logic.
  - The kinematics table: trim gate; actuator option A margins disclosed; BT-8 is the gate.
- [ ] **Step 5: Section 7.**
  - Setup table. Results table from `STRUCT_ROWS` with an honest status column.
  - FEA plots captioned with their run geometry and rpm.
  - Conclusion: what is safe, what is open, and the re-runs before build.
- [ ] **Step 6: Sections 8-11.**
  - §8: component table, power table (central and high edges disclosed, BT-11 is the gate), E_power_signal.
  - §9: DFMA table, E_exploded, assembly figures. H20 assembly issues and H18 pulley locking stated as open items.
  - §10: package table pointing to report sections; corrected BOM summary with the v21.2 rows; top-8 risks (H15 list); test-plan gates; N14. The build-readiness statement is conditional.
  - §11: references (cite the Kareer thesis as the figure-style reference and the source of the quoted Z values), AI tools (Claude and ChatGPT, H13), and the declaration table left for signature.
- [ ] **Step 7: Template end pages and appendices.**
  - The Rubric and Philosophy pages, verbatim from the template.
  - Appendix A: supplementary files, current only. B: glossary. C: compact evidence matrix. D: atlas (A1-A9, remaining drawings).
- [ ] **Step 8: Verify.** `python -c "from report.content import build_blocks; b=build_blocks(); print(len(b))"` runs, and every `Figure.path` exists.

### Task 9: Checker

**Files:**
- Create: `report/check_report.py`, `tests/test_check.py`

**Interfaces:**
- Produces: `check(blocks: list[Block], sources_md: Path) -> list[str]`, where an empty list means clean. CLI: `python report/check_report.py` exits with 1 on problems.

- [ ] **Step 1: Tests.**
  - `test_banned_found`: "mass 505.1 g" is reported.
  - `test_clean_passes`: a paragraph built from `t("tw_low")` passes.
  - `test_tw_values_whitelisted`: "T/W 2.9" is flagged unless its key is in facts.
  - `test_every_reused_image_has_checked_entry`.
  - `test_figures_referenced`: every `Figure.fig_id` appears in some Para text.
- [ ] **Step 2: Run.** Expected: FAIL. **Step 3: Implement.**
  - The banned regex list from the Global Constraints.
  - Numeric whitelist for T/W, mass (g), thrust (N) and power (W) patterns, taken from `FACTS` values and Stage 1 keys.
  - Figure existence and reference checks, and a `SOURCES.md` row check.
- [ ] **Step 4: Run.** Command: `python -m pytest tests/test_check.py -q`. Expected: pass.

### Task 10: Build, review and deliver

**Files:**
- Create: `report/build_report.py`. Outputs: `out/Stage2_CycloProp_Report_fresh.docx`, `out/Stage2_CycloProp_Report_fresh_preview.pdf`, `out/pages/p###.png`.

- [ ] **Step 1: Build.** `python report/build_report.py` builds the blocks, runs `check`, writes the docx and HTML, prints the PDF with Edge, and renders the pages with `scratchpad/render_pdf.ps1` (copy it to `tools/render_pdf.ps1`).
  Expected: check clean; page count printed.
- [ ] **Step 2: Review every preview page.** Look for figure legibility, broken tables, orphan headings and glyph boxes. Fix, then rebuild until clean.
- [ ] **Step 3: Spot-check by hand.** Ten numbers in the text against the source files (values script, CHANGES, audit).
- [ ] **Step 4: Final review.** A fresh reviewer (most capable model) gets DESIGN.md, PLAN.md, the docx text dump and the page PNGs. It checks the integrity rules and consistency. Fix the findings.
- [ ] **Step 5: Deliver.** Send the docx and preview PDF with SendUserFile.
  - Tell the user: open in Word, accept "update fields", then File > Save As PDF.
  - List what was not verified: Word's own pagination, and images not re-checked after any rebuild.
