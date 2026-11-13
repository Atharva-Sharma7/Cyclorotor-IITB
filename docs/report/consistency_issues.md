# Consistency issues found while assembling the Stage 2 report

Date: 2026-11-12, updated ≈ 20:15 after the 19:55–20:00 revisions of `BOM_v18.csv` (rev. 2), `mass_ledger_v18.md` (rev. 2), `manufacturing_assembly_plan.md` (rev. 2), `risk_register.md` (v1.1), `build_test_plan.md` (v1.1) and `kinematics_vectoring_report.md`. Draft: `Stage2_report.md` v0.1.

Every issue below is a disagreement between source documents in `docs/research/`, or a gap that one document raises and another has not absorbed. **No source file was changed.** "Used in the report" says which value the draft quotes and why. The owner role is the one that should fix the source.

Severity: **H** changes a headline number or a pass/fail claim; **M** changes a chapter's content or a design decision; **L** wording, rounding or history. Status: **Open**, or **Resolved** (by the source revisions of 12 Nov evening; kept for the record).

## Summary

| # | Sev | Status | Topic | Owner |
|---|---|---|---|---|
| C-1 | M | Resolved | BOM and ledger carried the v18 placeholder motor, servo and ESC | BOM / MF |
| C-2 | **H** | **Open** | As-built mass: three different estimates (≈ 478–482 g, ≈ 489.9 g, ≈ 491.2 g); the largest is over the T/W 2.5 limit | PM / MF / risk |
| C-3 | **H** | Open | Main-bearing load from the rod resultant: not in the FEA rotor model (net-load FEA running) | ST |
| C-4 | M | Open (one file) | Servo torque demand: `component_selection.md` still uses 6 / 12 kg·cm; kinematics and risk v1.1 use 1.4 / 2.8 | ME |
| C-5 | M | Open (two files) | Thrust-direction offset quoted as "≈ 90° ahead of the eccentric"; physical offset is +0.5° | AE / ME |
| C-6 | L | Open | B0 2D thrust 8.36 / 8.38 / 8.40 N; E15 twice (9.54 / 9.59 N) | AE |
| C-7 | M | Open (wording) | "LOM-1 7.8–9.2 N for the same first-harmonic schedule": reproducible, but from a different schedule | AE |
| C-8 | M | Open | Spar stress at the rated speed: 83, 99 or ≈ 102 MPa | ST |
| C-9 | **H** | Open | 2D→3D thrust factor: k_T 0.95–0.99 (CFD results) vs 0.80–1.00 (CFD methodology) | AE |
| C-10 | — | **Closed** | `figures/cfd_v18/` spin-up plots (≈ 6 N) — not a result; awaiting the converged run | AE |
| C-11 | M | Open | Power band (202–364 W) against the drive sized for 223 W | PE / AE |
| C-12 | M | Resolved | Pivot bushings dry vs greased | ME / MF |
| C-13 | M | Resolved | Rod eyes plain/eyelet vs ball bearings | ME / MF |
| C-14 | M | Resolved (CAD pending) | Vectoring gear m 1.0 54T/12T vs m 0.8 68T/15T | ME |
| C-15 | M | Open | 2P crosses cage modes inside the operating band; Part 3 reports only 1P and 4P | ST |
| C-16 | L | Open (one file) | Belt SF 1.85 / 1.35 vs 1.95 / 1.43 inside `component_selection.md` | PE |
| C-17 | L | Resolved | Test-plan budget used a Rs 1,00,000 placeholder | PM |
| C-18 | L | Open | Rated speed 2284 vs 2290 rpm | AE |
| C-19 | L | Open | Blade centrifugal load 100–110 N (1880 rpm) still quoted beside the 2290 rpm design | ST / MF |
| C-20 | L | Open | `design_recommendation.md` §2/§7 still show superseded values without a mark | PM |
| C-21 | L | Open | Turntable bearing catalogue mass 5.0 vs 5.5 g | MF |
| C-22 | L | Open | Duplicate entries in `paper_library.bib` | research |
| C-23 | L | Open | v19 projected mass 473.8 g (selection) vs 476.7 g (BOM: brass pinion) | PE / MF |

## Details

### C-1 Placeholder parts in BOM and ledger (M, resolved)
- Revision 1 of `BOM_v18.csv` / `mass_ledger_v18.md` held MN4006 (68 g, Rs 8,500), HS-5085MG (21.9 g, Rs 5,000) and a 10 g ESC (Rs 2,500).
- Revision 2 (19:55) applies `component_selection.md`: v19 projected mass 476.7 g, prototype Rs 61,229, 5-off Rs 32,602 per module.
- **Used in the report:** revision 2.

### C-2 As-built mass estimate (H, open)
| Source | As-built estimate | T/W at 12 N | Basis |
|---|---|---|---|
| `mass_ledger_v18.md` rev. 2 §5; `handover/bom-manufacturing.md` | **≈ 491.2 g** | **2.49** | v19 projection 476.7 + blades +10 + insert +2 + flange +1.5 + hubbed pulley +2.6 + longer shaft +1.4 − trimmed leads 3 |
| `risk_register.md` v1.1 §1, R1; `build_test_plan.md` v1.1 scope and A2 | ≈ 478–482 g | 2.54–2.56 | rev. 1 ledger as-built (469 g) "combined" with the drivetrain changes, "rough" |
| This report, first pass (superseded) | ≈ 489.9 g | 2.50 | selection 473.8 + blades + pulley hub + insert + flange |
- The risk register and test plan read the BOM at 19:55 but used the revision-1 ledger as-built figure. Their 7–11 g headroom statement and the R1 residual are therefore optimistic; on the ledger's own figure the headroom is **−1.7 g**.
- **Used in the report:** 476.7 g projected, 491.2 g as-built (ledger rev. 2, the most complete itemisation); T/W band 2.49–2.57; mass actions and the 12.5 N rating option.
- **Fix:** risk register R1 and §1 margin text; build-and-test plan scope and A2; then decide the mass action. The first blade's weight decides most of it (a CAD-mass blade gives ≈ 481 g).

### C-3 Main-bearing load from the rod resultant (H, open)
- `component_selection.md` §5.1: the 33 N nominal / 60 N design rod resultant acts ≈ 305–325 mm below the bearings: 1,151 N per bearing, L10 33 h, s0 0.96 at 20 mm spacing → **fails**; 139 MPa rotating shaft bending. Fix: centres ≥ 40 mm. Now risk R35 (25 → 8).
- `FEA_report_v16.md` §3 (cage model) applies 46 N at each spar foot; these cancel, so no net load reaches the bearings. The frame model (§4) applies a 60 N eccentric resultant to the stationary frame only.
- `mass_ledger_v18.md` revision 1 §4 said bearing life was "not critical (12 N + 2 N + 0.3 N unbalance)"; revision 2 now carries the 590 N design load and the ≥ 40 mm spacing. What remains open is the FEA side.
- **Used in the report:** the selection finding (§6.5) and a `[[PENDING]]` for `FEA_report_v19_netload.md`.

### C-4 Vectoring-servo torque demand (M, open in one file)
| Source | Demand at the turntable | Basis |
|---|---|---|
| `kinematics_vectoring_report.md` §5–6; `risk_register.md` v1.1 R3 | ±0.14 N·m ripple, zero mean → **1.4 kg·cm, 2.8 with SF 2** | link-load model at 2290 rpm |
| `component_selection.md` §0, §4.1, §4.3 | **6 kg·cm, 12 with SF 2**; margin "3.4× / 1.7×" | `mechanical_design_research.md` §4.7 bound (shown 4–8 × too high) |
| `risk_register.md` v1.0 R3; `build_test_plan.md` v1.0 BT-3 (superseded) | 8.9 / 18 kg·cm | bound scaled × 1.48 |
- **Used in the report:** the kinematics value; the XL330 has margin on all three; the turntable torque is measured on the spin rig before freezing.

### C-5 Thrust-direction offset φ₀ (M, open in two files)
- Still "≈ 90° ahead": `CFD_results_v16.md` §4 ("≈ 91–95° from +y … roughly 90° ahead of the eccentric offset direction") and `component_selection.md` §6 ("turntable angle + the calibrated offset (≈ 90° ahead of the eccentric)").
- `kinematics_vectoring_report.md` §4.2: 89–95° is the raw atan2(Fx, Fy) from +y; in the turntable frame **φ₀ = +0.5° (B0)**, +1.0° (E15), −4.5° (E16); LOM-1 +21.8°. `build_test_plan.md` v1.1 A3 and risk R38 now use this.
- **Risk:** a controller written from the selection text would point the thrust 90° wrong.
- **Used in the report:** φ₀ ∈ [−5°, +22°], trimmed on the stand.

### C-6 Small CFD number spreads (L)
- B0 2D thrust: 8.38 N (table, `CFD_results_v16.md` §2), 8.36 N (cross-check text and §4a), 8.40 N (2-rev average re-run in the kinematics report). E15 appears twice in the §2 table: 9.54 N / 139.0 W and 9.59 N / 140 W.
- **Used in the report:** 8.38 N; 9.59 N.

### C-7 LOM-1 cross-check wording (M)
- `CFD_results_v16.md` §2: "LOM-1 with the same first-harmonic schedule predicts 7.8–9.2 N".
- Revised `handover/kinematics-vectoring.md`: the number is reproducible with `aero.asym(45.7, 27.1)` (θ = 9.3° + 36.4° cos ψ, a fit to the extremes), but that is not the four-bar schedule (mean 6.1°, first harmonic 35.5°). The exact schedule, converged, gives 8.40–9.18 N; the conclusion (CFD inside the LOM-1 band) holds either way. The earlier "cannot be reproduced" claim is withdrawn.
- The `aero.hover()` non-convergence and the `fourbar()` sign error reported earlier are **fixed** in code (kinematics report §8).
- **Used in the report:** 8.40–9.18 N, with the note.

### C-8 Spar stress at the rated speed (M)
- `CFD_results_v16.md` §4: "Spar 69 → ≈ 102 MPa" (scaled ×1.48); §7 table: "99 MPa (FEA)" for B0.
- `FEA_report_v16.md` Part 3: **83 MPa** at 2284 rpm with the 6 mm spider core (Tsai–Wu ≈ 4). Ledger, test plan A7 use 83 MPa.
- **Used in the report:** 83 MPa (latest model, matches v18).

### C-9 2D→3D thrust correction band (H)
- `CFD_results_v16.md` §3–§7: k_T 0.95–0.99, k_P 1.03–1.20, taken directly from [PAPER_0208].
- `CFD_methodology.md` §4 item 3: PAPER_0208 is a 1.2 m rotor, so "carry a wider band: k_T 0.85–1.00 and k_P 1.0–1.4 for stationary or closed end plates; k_T 0.8–1.0 and k_P 1.5–2 for no plates".
- `build_test_plan.md` A1 and `risk_register.md` R17 quote the narrow band (11.7–12.3 N at 2290 rpm).
- Effect: with k_T 0.80 the module gives 10.0 N at 2290 rpm and needs ≈ 2515 rpm for 12 N. Also open: which end condition applies (rotating open-frame spiders are neither "closed" nor "no plates").
- **Used in the report:** both bands; the 10 N claim is made on the wide band.

### C-10 Spin-up CFD figures already in `figures/cfd_v18/` (closed 12 Nov evening)
- **Closed per the CFD session: not a result; awaiting the converged run.** The text below is kept for the record.
- `f1_convergence.png` has a single point (revolution 1, inside the spin-up ramp). `f3_band_vs_rpm.png` shows a 3D central thrust of ≈ 6.2 N at 2284 rpm and places the 12 N point at ≈ 3000–3450 rpm; `f2`, `f4` are similar.
- No `CFD_results_v18.md` exists yet; the CFD session note expects the run to end ≈ 21:00–23:00 today. These plots are **not** used in the report.
- **Watch:** if the converged wall-resolved result is anywhere near these plots, the thrust feasibility at 2290 rpm, the rated speed, power, drive and vibration margins all change. Check the first converged number against 12 N before updating anything else.

### C-11 Power band against the selected drive (M)
- Drive sized for 223 W at the rated point and 306 W at the e = 15 slot (`component_selection.md` §1).
- LOM-1 gives 282–364 W shaft at 2290 rpm (`kinematics_vectoring_report.md` §4.4); the wide CFD k_P band gives up to ≈ 283 W.
- At ≈ 364 W the phase current is ≈ 36 A [CALC, scaled from 22 A at 223 W], close to the motor's 41 A / 10 s peak.
- **Used in the report:** stated as an open check pending the production CFD power.

### C-12 Pivot-bushing lubrication (M, resolved)
- Revision 1 of the ledger, BOM and manufacturing plan said dry running; `component_selection.md` §5.3 showed dry p·v 0.49 > 0.34 at 2290 rpm and chose grease. Revision 2 of all three and risk v1.1 R16 now say greased.
- **Remaining note:** ledger revision 1 had rejected grease because of fling at ≈ 700 g; the wear-rig test (BT-3) should include fling/retention.

### C-13 Rod-eye bearings (M, resolved)
- Revision 1: plain eyes with a bonded Al eyelet. `component_selection.md` §5.4: MR85ZZ (eccentric end) and 693ZZ (crank end), because plain p·v is 2–5 × the limit. Revision 2 of BOM/manufacturing and risk v1.1 R3 now use the bearings.

### C-14 Vectoring gear (M, resolved in documents; CAD pending)
- Revision 1 of manufacturing/BOM: module 1.0, 54T/12T, PA-CF pinion. Selection and revision 2: **m 0.8, 68T/15T, brass pinion** (centre distance 33.2 mm, not 33.0). The kinematics report's 2 : 1 recommendation applies only to a 120° hobby servo. CAD v18 still has untoothed 27 / 6 mm discs; CAD v19 to apply.

### C-15 2P crossings inside the operating band (M)
- `FEA_report_v16.md` §6 (older spiders) notes 2P inside the band and calls the forcing weak. Part 3 (6 mm core) reports only 1P and 4P margins.
- In `campbell_v16_core6.csv` the two lowest stationary images are ≈ 66–72 Hz; 2P crosses them between ≈ 2050 and 2290 rpm, i.e. near the rated speed. 2P also crosses the 57.9 Hz frame mode at ≈ 1740 rpm.
- **Used in the report:** stated in §6.4 with a run-up check (BT-6). **Fix:** structures owner to state the 2P margin at rated and whether it needs action.

### C-16 Belt safety factor (L, one file)
- `component_selection.md` §0: SF **1.85 / 1.35**; §2.6 and the hand-over: **1.95 / 1.43**. Risk v1.1 R13 uses 1.95 / 1.43. The revision-1 references to 60T/16T (3.75 : 1) in the risk register and test plan are gone in v1.1.
- **Used in the report:** 1.95 / 1.43.

### C-17 Test-plan budget (L, resolved)
- `build_test_plan.md` v1.1 §6 now uses the BOM total (Rs 61,229) plus Rs 20,000 spares; total ≈ Rs 2,22,500.

### C-18 Rated speed 2284 vs 2290 rpm (L)
- `CFD_results_v16.md` §7 and `FEA_report_v16.md` Part 3: 2284 rpm. Most other documents: 2290 rpm. **Used:** "≈ 2290 rpm (2284 exact)".

### C-19 Blade centrifugal load (L)
- `design_recommendation.md` §2: 100–107 N at 1830–1880 rpm; `mass_ledger_v18.md` §4: "centrifugal 110 N/blade". `risk_register.md` R12 and `build_test_plan.md` §5: 165 N at 2290 rpm, 238 N at 2750 rpm. **Used:** 165 / 238 N.

### C-20 Superseded values in `design_recommendation.md` (L)
- §2 still shows the MN4006-class drive at 3.5–3.7 : 1, 427 g, T/W 2.86 and 1830–1880 rpm; §3 and §7 list FreeCAD and `cyclorotor_industry_v15*.py` as the CAD route. The §6 R-rows and the §7 status line are updated; the parameter table and deliverable map are not marked superseded.

### C-21 Turntable bearing mass (L)
- 5.0 g (`component_selection.md` §5.2/§7) vs ≈ 5.5 g (`mass_ledger_v18.md` rev. 1 §5). 0.5 g.

### C-22 Bibliography duplicates (L)
- `paper_library.bib`: PAPER_0211 and PAPER_0311 are the same paper (Hu et al. 2019, aspect ratio); PAPER_0215 and PAPER_0411 are the same paper (Gagnon et al. 2018). The report cites PAPER_0311.

### C-23 Two "v19" masses (L)
- `component_selection.md` §7 and the drivetrain hand-over: 473.8 g, T/W 2.58. BOM rev. 2 / ledger rev. 2: 476.7 g, T/W 2.57 (adds the brass pinion, +3.0 g, which the selection table leaves out). `design_recommendation.md` R2 row quotes "≈ 474 g → 2.58".
- **Used in the report:** 476.7 g (more complete); 473.8 g shown as an intermediate step.

### C-24 Mass story after FEA v19 and the mass plan (H, added ≈ 21:00)
- `FEA_report_v19_netload.md` §6: cartridge 55 mm → ≈ 478 g, T/W 2.56 (from the 473.8 g selection figure, without the brass pinion).
- `handover/bom-manufacturing.md` rev. 3: realistic baseline 498.6 g (T/W 2.45) → 466.4 g (T/W 2.62) with low-risk reductions L1–L8 for CAD v19.
- `template_tables_traceability.md`: reference value 491.2 g (2.49), BOM projection 476.7 g (2.57).
- **Used in the Word report:** 481 g projected, 466 g target with L1–L8, 498.6 g without (exec, requirements, evolution tables); table 25 is parsed from the traceability file and still shows its values. Resolve when CAD v19 publishes its mass.

### C-25 Eccentric-pin stress (M)
- ≈ 130 MPa (risk register R10, 88 MPa at 60 N/1880 rpm scaled) vs ≈ 73 MPa (template_tables_traceability.md, from the 50 N LOAD-1 peak). Word report table 19 uses 130 MPa (conservative).

**C-24 update (≈ 22:00): resolved for the Word report.** CAD v19 headline is final: 465.5 g (geometric 434.7 + purchased 30.8), rotating 198.7 g, 61 solids → T/W 2.63 at 12 N. All mass/T/W cells of `Stage2_CycloProp_Report.docx` now use it; 498.6 g / 2.45 appears only as the pre-reduction history. `template_tables_traceability.md` still carries the older figures in its own text.
