# CAD v21.2: mass cuts and specification fixes for Stage 2

- **22 Nov 2026:** mass cuts. The team chose mass cuts only, with no new design CFD.
- **24 Nov 2026:** after the grid CFD, three specification fixes, approved by the user ("Yes, apply them").
- **25 Nov 2026:** drive decision: keep the V2812 drive and disclose it as an open item (user: "Keep drive, disclose"). Section 4 and the report text in section 6.
- **25 Nov 2026:** actuator decision: keep the Pololu #5200 gearmotor, equalise the crank pins and disclose the torque margin (user: "A: keep motor"). Section 9 and the report text in section 6.

No v21.1 file, design point, BOM or report was changed. This folder is the v21.2 change package.

## 1. Result

All values are for the **expected build mass of 531.1 g**, which includes the likely extra items found by the audit (estimates, not weighed).

T/W is quoted at the **lowest governed speed, 2485 rpm**, with the eccentric at the edge of its trim window. This is the lowest value the rotor can give at 1.20 kg/m3.

| | Report (v21.1) | Corrected, no cuts or fixes | **v21.2, as quoted** |
|---|---|---|---|
| Mass | 505.1 g | 539.1 g | **531.1 g** (516.6 g as specified) |
| Rotor speed | 2480 +/- 25 rpm | 2480 +/- 25 rpm | **2495 +/- 10 rpm** (top 2505, as before) |
| Thrust central / low edge | 14.55 / 13.09 N | 14.55 / 13.09 N | **14.58 / 13.19 N** |
| T/W central | 2.937 | 2.752 | **2.800** (+12.0 %) |
| T/W low edge | 2.642 | 2.475 | **2.533** (+1.3 %) |
| Spare mass to T/W 2.5, low edge | 28.8 g | -5.1 g | **7.2 g** |
| Low-edge thrust error allowance | 5.0 % placeholder | 5.0 % placeholder | **4.5 %**, from the two-grid CFD |

At the nominal set-point of 2495 rpm with e_eff 14.0 mm the values are 14.72 / 13.32 N and T/W 2.827 / 2.558.

**The low edge still fails in warm air.** At 30 C it is 2.458, so it holds only up to about 25 C at sea level. The central value passes at 30 C.

**Why the low edge holds now:**
- On the finer grid, thrust is 0.66 % lower than on the coarse grid over revolutions 7-8.
- The grid uncertainty is therefore 4.5 %, slightly below the 5 % placeholder.
- This was read with the rule fixed on 22 Nov, before the result was known.

**It is still not final:**
- Thrust per revolution on the finer grid still moves by about +/-2-3 %.
- The two grids also used different time-step limits (maxCo 17 against 12). The time-step check runs from 24 Nov.
- Thrust is a 2D CFD prediction with an assumed 3D factor. It is not validated by test.

## 2. Mass cuts (22 Nov)

| Cut | Before | After | Saving | Status |
|---|---|---|---|---|
| Bearing inner-ring spacer, still aluminium | plain tube 22 x 20.1 x 63: 10.69 g | stepped: body 21.2, two 2 mm abutments 22, bore 20.1: 6.36 g | **4.33 g** | Adopted. Modelled, no interference |
| Panel adhesive | laminating epoxy 150 g/m2 per face: 10.78 g | epoxy film 100 g/m2: 7.19 g | **3.59 g** | Adopted, subject to a peel coupon |
| Cartridge lightening slots | estimated 5.1 g | 2.3-3.7 g possible | 0 | **Rejected by FEA** |

### Spacer
- Length and material are unchanged, so the spacing and thermal behaviour match the planned aluminium spacer.
- At an assumed 150 N clamp load the body stress is 4.2 MPa (yield safety factor 57).
- A wall error of +/-0.05 mm changes the mass by about +/-0.5 g, so weigh it.
- The 22 mm abutment is the minimum shoulder Schaeffler lists for a similar 20 x 32 x 7 bearing. Confirm it on the SKF 61804-2RS1 data sheet.
- Chamfer the bore at both ends to clear the bearing fillet.

### Adhesive film
- Gurit lists SA 75-90 unsupported at 100 g/m2, cured 8 h at 70 C or 4 h at 80 C: https://www.gurit.com/wp-content/uploads/2025/09/PDS-SA75-90-02-0725.pdf. These figures were read from a search summary, so confirm them with the supplier.
- The sheet covers prepreg skins on honeycomb. Cured skins on PMI foam are outside that use, and no uptake figure was found for Rohacell 51 IG-F. **Make a peel and core-shear coupon before the panels.**
- Indian availability and price are not checked. Check that the bought CFRP plate tolerates 70-80 C.

### Rejected cartridge slots
Linear FEA of the real v21.1 solid with 10-node tetrahedra.
- **Loads:** 100 N at the pin level, 16.5 N thrust and 130 N belt.
- **Material:** 6061-T6, yield about 240 MPa.
- **Conservative:** the struts are not modelled.

| Variant | Saving | Added pin-level compliance, % of 0.0426 mm/N | Stress in the slotted wall, p99.5 |
|---|---|---|---|
| Intact, bonded in the plate | 0 | 0 | 68 MPa |
| 3 slots 14 x 34 | 3.62 g | +13 % (+27 % with flange bolts only) | 240 MPa (353) |
| 6 slots 8 x 30 | 3.70 g | +11 % (+18 %) | 243 MPa (313) |
| 3 slots 10 x 30 | 2.29 g | +6 % (+12 %) | 196 MPa (261) |

## 3. Specification fixes (24 Nov)

None of these changes the geometry or the mass.

### Fix 1: rotor speed 2495 +/- 10 rpm instead of 2480 +/- 25 rpm
- **The top stays 2505 rpm.** Every load, stress and vibration check made at the 2505 rpm top is unaffected.
- **The bottom rises from 2455 to 2485 rpm.** The low edge stays above 2.5 down to 2467 rpm at e_eff 14.0 mm.
- **Control:** closed-loop speed from ESC eRPM telemetry with the hall index, governor set-point 2495 rpm, and the watchdog trip unchanged at 2515 rpm.
- **Must be shown on the rig:** that the governor holds +/-10 rpm. On 13 Nov the team kept +/-25 rpm because a tighter band cannot be shown without hardware. Add it to BT-4 as a pass/fail gate. If the gate fails, the low edge falls to 2.477 at 2455 rpm.
- **Cost:** about 1.8 % more average power than at 2480 rpm.

### Fix 2: trim gate e_eff 14.0-14.4 mm at 2495 rpm
- Replaces the 14.0-14.5 mm window.
- **Top-pitch window:** about +45.7 to +47.3 deg at 3.9 deg per mm.
- The nominal static pre-set stays 12.4 mm, which gives about 14.02 mm at 2495 rpm.
- **Measure it** with a pitch encoder or high-speed camera before any thrust result is claimed.
- Without trim, the low edge is not established (about 2.38-2.51).

### Fix 3: per-blade CG ballast withdrawn
- Blades are matched by mass only (+/-0.02 g). There is no tungsten putty for chordwise CG.
- The rotor is balanced as a whole. That mass (about 2 g) is already in 531.1 g.
- **Loads for the unbalanced blade** (LOAD-1 with v21.1 masses at 2505 rpm, without aerodynamic moment): pin force is unchanged within 1 %. The rods carry up to about 46 N compression instead of about 46 N tension.
- **Rod buckling must be checked at this compression** (audit C09: about 1.3-2.5 with pinned ends). UD rods or partly fixed ends are the planned remedy.
- Keeping the per-blade ballast would make the module 557.6 g as specified, with low edge 2.393, a fail.

## 4. Power and drive at 2495 rpm

The finer grid gives 3.6 % more power, so the power uncertainty grows from 8.1 % to about 24 %. This hits the high-power edge.

| | Central | High-power edge |
|---|---|---|
| Shaft power at 2495 / 2505 rpm | 411 / 416 W | **585 / 592 W** |
| Electrical power at 2495 rpm | 540 W | 770 W |
| Motor current at 2495 rpm (V2812, 41.4 A 10-s rating) | 30.3 A (73 %) | **42.7 A (103 %)** |
| ESC (55 A) | 55 % | 78 % |
| Belt safety factor | 1.66 | **1.17** |

**The high-power edge exceeds the motor's 10-second rating, and the belt is below the team's 1.4.** It does not change thrust or T/W.

**Decision, 25 Nov: keep the drive and disclose.**
- **Why.** The only identified package that meets the team's drive rules at the high-power edge is the V3115 900KV with a larger ESC and a 12 mm belt (`docs/research/handover/drivetrain-select.md`). It adds about 40-45 g. At 531.1 g, the low-edge T/W would fall to about 2.35, below the official 2.5. The V3115 alone (+32.6 g) already gives 2.369 (section 7). T/W 2.5 is an official requirement; the motor, ESC and belt limits are the team's own rules.
- **What stays failed and is disclosed.**
  - Central: motor current 73 % (team rule 60 %); ESC 55 % (team rule 50 %).
  - High-power edge: motor 103 % of the 10-second rating (team rule 80 %); ESC 78 % (team rule 70 %); belt safety factor 1.17 (team rule 1.4).
  - Throttle: likely above the team's 85 % near the end of the battery (audit C13).
- **Gate.** BT-11, the motor continuous and thermal bench test, decides before flight. The V2812's continuous rating is not published. Its fallbacks are in `build_test_plan.md`; the back-up motor and a lower speed both cost T/W margin.
- **CFD update (25 Nov, `docs/research/CFD_results_v18.md` §4).**
  - The time-step and outer-iteration checks put the measured power uncertainty at 24.2 %. The high-power edge above stands.
  - The 24 % comes from a grid comparison that also changed the time step. Separating the two suggests the grid-only power uncertainty is lower (inference, not measured). It is kept at 24 % until measured.

## 5. Files in this folder

| File | Content | Checked |
|---|---|---|
| `cyclorotor_v21_2.stp` | v21.1 solids plus the spacer, 84 solids | Re-imported: the 83 old solids are unchanged and the spacer overlaps nothing |
| `cyclorotor_v21_2.lsp` | CAD source with both cuts and notes on the fixes | Brackets only. **Not run: AutoCAD is not on this laptop** |
| `cyclorotor_v21_2_mass_breakdown.csv` | CAD ledger, 518.6 g, rotating 222.8 g | Sums re-added |
| `checks/` | build, verify and slot-FEA scripts | |

- The CSV total is 518.6 g. The audit's small corrections (-2.04 g) give 516.6 g, and the likely items (+14.5 g) give 531.1 g.
- The folder sits below `cad/` on purpose. The report, plot and package scripts pick the newest CSV directly in `cad/`, so they still read v21.1.

To repeat the checks from the repository root:

    python -P -E cad/v21_2/checks/verify_v21_2.py
    python -P -E cad/v21_2/checks/cartridge_slots_fea.py cad/cyclorotor_v21_1.stp 2.5
    python -P -E cad/v21_2/checks/cartridge_slots_fea_bonded.py cad/cyclorotor_v21_1.stp 2.5

## 6. Text for the report (draft)

**Thrust-to-weight ratio**

> The module mass is estimated at 531.1 g. This is the CAD v21.2 mass with corrected densities (516.6 g) plus 14.5 g of estimated build items: blade lay-up, inserts, gearmotor cradle, cable, rotor balance and pin length. The rotor is governed at 2495 +/- 10 rpm, and thrust-to-weight is quoted at the lowest governed speed, 2485 rpm, with the eccentric at the edge of its trim window.
>
> The central thrust prediction is 14.58 N, giving T/W 2.800, 12.0 % above the required 2.5. At the lower edge of the modelled thrust band the thrust is 13.19 N and T/W is 2.533 (+1.3 %). The lower edge combines the lowest 3D correction (0.90) with a 4.5 % numerical uncertainty from a two-grid CFD study.
>
> The lower-edge value assumes:
> - air density 1.20 kg/m3, about 21 C at sea level (at 30 C it is 2.458);
> - the eccentric trimmed at build;
> - the governor holding +/-10 rpm, to be shown in bench test BT-4;
> - a finished mass of no more than 538.3 g.
>
> Thrust is predicted by 2D CFD with an assumed 3D factor and has not been validated by experiment. The grid and time-step studies were still being completed at the time of writing.

**Manufacturing plan, section 2.1, step 5 (replaces the CG ballast step)**

> Weigh each blade to 0.01 g and match all four within +/-0.02 g. Record each blade's chordwise CG on the knife-edge fixture (T3) for the load model; no CG ballast is added. Balance the complete rotor in two planes to G6.3 or better.

**Manufacturing plan, section 2.2**

> Bond the skins to the core with a 100 g/m2 epoxy film adhesive, vacuum-bagged and cured to the supplier's 70-80 C cycle. A peel and core-shear coupon qualifies the process before the panels are made.

**Manufacturing plan, section 3, pair spacing**

> Stepped Al 6061-T6 spacer tube between the inner rings: bore 20.1, body OD 21.2, 2 mm abutments OD 22 at both ends, length 63 matched to the bearing spacing within 0.02 mm. Maximum mass 6.5 g.

**Speed and trim (design point, build and test plan)**

> The governor set-point is 2495 rpm with a band of +/-10 rpm (2485-2505 rpm). The watchdog trips at 2515 rpm. Holding +/-10 rpm is a pass/fail gate in BT-4. At build, e_eff is trimmed to 14.0-14.4 mm, measured at 2495 rpm; the nominal static pre-set is 12.4 mm.

**Weight control**

> The finished module shall weigh no more than 538.3 g, the limit for T/W 2.5 at the lower thrust edge at 2485 rpm. The expected mass leaves 7.2 g.

**Drive (open item; decision of 25 Nov)**

> The drive is unchanged from v21.1: T-Motor V2812 motor, 55 A ESC and belt reduction. The maker publishes a 10-second rating of 41.4 A but no continuous rating.
>
> At the central operating point (2495 rpm, 411 W shaft) the predicted motor current is 30.3 A, 73 % of the 10-second rating. This is above the team's design rule of 60 %. The ESC is at 55 %, against the team's 50 %.
>
> At the high-power edge of the prediction band the shaft power is 585 W. This edge combines the open-end 3D power factor with a 24 % numerical uncertainty. There the motor current is 42.7 A, 103 % of the 10-second rating. The ESC is at 78 % (team rule 70 %) and the belt safety factor is 1.17 (team rule 1.4). The motor throttle is likely above the team's 85 % near the end of the battery.
>
> The drive is kept. The only package found that meets these rules at the high-power edge (T-Motor V3115 900KV with a larger ESC and a 12 mm belt) adds about 40-45 g. That brings the lower-edge thrust-to-weight to about 2.35, below the required 2.5.
>
> The motor's continuous capability is therefore an open item. Bench test BT-11 (continuous current and winding temperature at hover power) closes it before flight. If BT-11 fails, the fallbacks in the build and test plan apply. The back-up motor and a lower rotor speed both reduce the thrust-to-weight margin.

**Pitch actuator (open item; decision of 25 Nov)**

> The thrust-direction actuator is unchanged from v21.1: a Pololu 380:1 micro metal gearmotor (#5200, 6 V) driving the turntable through a 68T/15T gear stage. The four crank pins are made equal; as drawn in v21.1 they differ, which raises the turntable torque.
>
> The turntable torque now includes the blade pitching moment from the CFD. At the top governed speed, 2505 rpm, the peak is 0.353 N·m with a uniform blade and 0.418 N·m with the skin-and-foam blade. With an estimated pivot friction (μ 0.09) it is 0.563 N·m. At the gearmotor these are 0.93, 1.11 and 1.49 kg·cm.
>
> Against the gearmotor's maximum-efficiency torque of 1.0 kg·cm, the margins are 1.07, 0.90 and 0.67. The team's design rule is 2. The gearbox's instantaneous limit of 2.5 kg·cm is 2.68, 2.26 and 1.68 times the peak, and the theoretical stall torque at least 3.3 times, so the actuator is not predicted to stall or to overload the gearbox.
>
> The 1000:1 version of the same gearmotor was considered. It reaches about 2 without pivot friction (1.99-2.36) but 1.48 with it. It does not add gearbox margin, because the gearbox output torque is set by the turntable. It would slow a 90° direction change from about 0.94 s to about 2.1 s, against the team's target of 1.0 s. It was therefore not adopted.
>
> The actuator torque is therefore an open item. Bench test BT-8 measures the turntable torque and the 90° step time before flight; its torque sensor range is widened to at least 0.75 N·m.

**BOM rows to add** (prices to be quoted): BearingSpacer, Al 6061-T6, turned, 6.36 g; Panel_film_adhesive, 100 g/m2 epoxy film, 7.19 g installed.

## 7. Replacements in the report

These supersede the same row numbers in `audit_2026-11-22/CycloProp_Stage2_Audit.md`. All other audit rows still apply.

| Audit rows | Pages | Quantity | Report | Use now |
|---|---|---|---|---|
| 3, 20, 40, 91, 103, 122, 139, 157, 314, 369, 387, 433, 489 | 4, 5, 7, 9, 11, 12, 15, 30, 37, 38, 40, 49 | Module mass | 505.1 g | 531.1 g expected (516.6 g as specified) |
| 4, 22, 27, 91, 105, 122, 131, 159, 370, 379, 407, 433, 490 | 4, 5, 7, 9, 11, 12, 15, 37, 38, 39, 40, 49 | T/W central | 2.937 | 2.800 at 2485 rpm |
| 4, 22, 27, 131, 159, 370, 380, 407, 434, 490, 516 | 4, 5, 12, 15, 37, 38, 39, 40, 49 | T/W low edge | 2.642 | 2.533 at 2485 rpm, conditional |
| 23 | 5 | T/W basis | 14.6 N and 13.09 N | 14.58 N and 13.19 N / (0.5311 kg x 9.80665) |
| 24, 27, 85, 379, 380, 417 | 5, 7, 38, 40 | Margin to 2.5 | +17.4 % / +5.6 % | +12.0 % / +1.3 % |
| 29, 424, 491 | 5, 40, 49 | Headroom to the team's 2.625 | 3.3-3.4 g | -18.4 g, team floor not met |
| 30, 424, 491 | 5, 40, 49 | Headroom to 2.5 | 28.8 g | 7.2 g |
| 31 | 5 | Likely further mass | not in the report | included in 531.1 g; state that it is estimated |
| 61 | 6 | k_T needed | not stated | at least 0.888 |
| 66, 211 | 6, 20 | Without eccentric trim | not stated | not established (about 2.38-2.51); trim is a build gate |
| 71, 323, 392 | 6, 31, 39 | Speed-cap fallback, 2400 rpm | T/W 2.5 held | 2.367 low edge; 2.5 needs 2467 rpm low edge, 2347 rpm central |
| 84, 416 | 7, 40 | Short of the team's 2.75, low edge | 3.9 % | 7.9 % |
| 95 | 8 | Figure 1 | old values | redraw with 531.1 g, 2.800 and 2.533 |
| 133 | 12 | Requirements margin | +6.7 % vs 2.75 | +1.8 % vs 2.75; low edge +1.3 % vs 2.5 |
| C06 | 6, 31, 39 | V3115 backup (+32.6 g) | 2.52 low edge | 2.369 low edge, below 2.5 (central 2.619) |
| CFD band (C01, H06) | 16-19 | Numerical uncertainty | +/-5 % thrust, +/-8.1 % power (placeholders) | 4.5 % thrust, about 24 % power (two-grid) |
| all speed mentions | throughout | Rated speed | 2480 +/- 25 rpm | 2495 +/- 10 rpm, top 2505; mean power and current +1.8 % |
| power rows (audit section 2) | 5, 31, 32 | High-power edge | 426 W (audit 501 W) | 585 W shaft, 42.7 A (103 % of motor rating), belt SF 1.17 |

**Project files that still say 2480 +/- 25 rpm** and must follow when the team adopts v21.2:
- `docs/research/design_point.json`, `design_margin_study.md` section 9.8, `build_test_plan.md` (BT-4, BT-6 to BT-8), `risk_register.md` (R34, R40), `manufacturing_assembly_plan.md`, `FEA_template_tables.md`, `kinematics_template_tables.md`, `DFMA_template_tables.md`, `BOM_v21_1.csv` notes and the handover notes.
- The scripts `tools/cyclo/optimise_v21_1.py`, `plot_summary.py`, `plot_workflow.py`, `tools/flight/*` and `docs/report/*`.
- Regenerate rather than hand-edit. **Never run `optimise_v21_1.py --final` without `--as-built`.**

## 8. Still open

- Weigh the spacer, one film-bonded panel, the motor and the first blade. 7.2 g of margin is small against normal build scatter.
- **Done 25 Nov:** the time-step check (og_dtcheck) and the solver check (og_outer6) (`docs/research/CFD_results_v18.md` §4).
  - The measured thrust uncertainty, the RSS of grid, statistics, time step and outer iterations, is 4.9 %. That puts the low edge at about 2.52.
  - The grid result also changed the time step. Separating the two suggests a grid-only thrust uncertainty of about 12-13.5 % (inference), which would put the low edge near 2.3.
  - **The 2.533 low edge is therefore not secure.** The T/W text in section 6 still says the studies were being completed, and needs a wording decision.
- **Drive, decided 25 Nov:** keep the V2812 and disclose (section 4; report text in section 6). BT-11 is the gate.
- Rod buckling at about 47.6 N compression: fix proposed 25 Nov (section 9: 2.0 mm rods).
- Pivot bushing p·v: fix proposed 25 Nov (section 9: iglidur X).
- **Actuator, decided 25 Nov:** option A, keep the #5200 and equalise the crank pins; disclose the margin (section 9; report text in section 6). BT-8 is the gate. The equal pins still need CAD and a balance check, and the flight model's 102 °/s slew is now too high (about 79-91 °/s).
- The bearing axial-location scheme in v21.1 is incomplete (audit H20). The spacer alone does not close it.
- Re-run the rotor model with the spacer. The vibration margin was already invalid before this change (audit C07).
- The other audit findings (crank, root foam, limit speed, turntable insert, spar section, struts) still need their re-runs.

## 9. Paper fixes proposed on 25 Nov (audit C11, C09, C02)

The user asked to start the bushing, actuator and rod fixes ("Yes, start them"). These are hand calculations in `checks/fixes_2026_11_25.py`, plus Pololu data for the actuator. They are **proposed**: they are not yet in the CAD (no AutoCAD here), the BOM, `design_point.json` or the report. The user chose actuator option A on 25 Nov ("A: keep motor").

| Fix | Change | Result at 2505 rpm | Mass |
|---|---|---|---|
| **Pivot bushings (C11)** | iglidur J → **iglidur X**, same size. The four lower bushings must change; changing all eight avoids mixing them up at assembly | Lower-bushing p·v up to 1.17 MPa·m/s. iglidur X allows 1.32 dry (1.12×) and about 2.6 greased (2.25×). iglidur J greased gave 0.58× | about 0 g |
| **Rods (C09)** | **2.0 mm** quasi-isotropic CFRP plate instead of 1.5 mm; same 6 mm width, eyes and bearings | Buckling at 47.6 N, pinned ends: 1.32 → **3.13** (target 2) | **+1.73 g** (reverses the v21.1 rod cut) |
| **Actuator (C02)** | **Option A, chosen 25 Nov:** keep the #5200 380:1 gearmotor and equalise the four crank pins | Margin on max-efficiency torque 0.65× → **1.07×** (0.90× skin-and-foam blade, 0.67× with pivot friction; team rule 2× not met, disclosed). Gearbox limit 1.62× → 2.68× | 0 g, plus 0 to +3 g for the pins (estimate) |

With the rods alone the low-edge T/W goes from 2.533 to **2.525**, and the spare mass from 7.2 to 5.5 g. With the pins at their +3 g estimate as well, the low edge is about 2.511.

**Correction, 25 Nov evening** (`checks/fixes_2026_11_25.py` section 4; the CAD steps are in `HANDOFF_CAD.md` at the repository root):
- **Rods.** From the LISP geometry the rods add about **1.92 g**, not 1.73 g. Only the strip outside the two eyes thickens; the 1.73 g BOM figure came from v21, which had a smaller eccentric boss.
- **Pins.** Equal pins are 27.5 mm long, through the full width of the lowest bearing: 10.85 g against 7.30 g drawn. That is +2.95 g over the mass already booked in 531.1 g.
- **Balance masses.** Equal pins remove the 2.02 g of balance masses booked for the unequal pins (audit A07-015). This is to be confirmed by a balance check.
- **T/W.** On the report-copy basis (U_T 4.86 %, low edge 2.523 at 531.1 g, limit 536.1 g), rods + pins give **534.0 g, low edge 2.510, 2.1 g spare**. If the balance masses stay, it is 536.0 g, 2.500, 0.1 g.

### Bushings
- **Fit.** Same nominal size; confirm the igus X part number against the 11 mm housing bore and the 14 × 1 flange.
- **Speed and friction.** igus rates iglidur X for 1.1 m/s in long-term oscillating motion; the pivot surface runs at roughly 0.4 m/s on average (estimate). Friction greased is 0.09. Sources: https://www.igus.eu/plain-bearing/materials/high-temperatures/iglidur-x-material-data and the J, Z and L250 material-data pages.
- **Rejected alternatives.**
  - iglidur Z passes greased (1.43×) but fails dry (0.72×).
  - A longer J bushing would need 13.8 mm and does not fit the spider.
  - Ball bearings were rejected in `docs/research/component_selection.md` §5.3 for their mass.
- **Caveat.** igus p·v limits assume a steel shaft. The pivots run on the CFRP spar, so the planned wear test must use a real spar. Keep greasing.

### Rods
- 2.0 mm was the v21 rod thickness, so the routing process is unchanged.
- Out-of-plane end fixity from the ball bearings is not relied on (pinned, K = 1).
- **UD alternative.** A pultruded UD strip 6 × 1.5 mm would give 2.9–3.4 at no extra mass, but only with a supplier datasheet showing E ≥ 110 GPa. One supplier lists only 28–40 GPa for its strips (https://www.easycomposites.co.uk/6mm-x-1mm-carbon-fibre-strip). UD strip also needs reinforced eyes.

### Actuator: options (option A chosen 25 Nov)
Demand at 2505 rpm (audit values × (2505/2480)²) through 68T/15T, η 0.85 (`docs/research/kinematics_template_tables.md`):
- Turntable peak 0.353 N·m with equal pins (0.418 N·m with the as-drawn blade mass), 0.583 N·m with the pins as drawn. That is 0.93 / 1.11 / 1.54 kg·cm at the gearmotor.
- Mean 0.154 N·m.

Pololu data: #5200 380:1, max efficiency 1.0 kg·cm, stall 5.0 kg·cm (https://www.pololu.com/product/5200/specs); #5202 1000:1 (986.41:1), max efficiency 2.2 kg·cm, stall 11 kg·cm, 33 rpm no-load (https://www.pololu.com/product/5202). Both gearboxes share a 2.5 kg·cm instantaneous limit.

| Option | Margin on max-efficiency torque (team rule 2×) | Gearbox limit | 90° step to 90 % (team target ≤ 1.0 s) | Mass |
|---|---|---|---|---|
| Today: #5200, pins as drawn | 0.65× | 1.62× | 1.09 s | 0 |
| **A. Equal pins, keep #5200** | 1.07× (0.90× with as-drawn blade mass) | 2.68× | 0.94 s | 0 (pins: 0 to +3 g) |
| **B. Equal pins + #5202 1000:1** | 2.36× (1.99×) | 2.68× (same gearbox) | **2.1 s** | +1 g (pins: 0 to +3 g); body 3.5 mm longer |
| C. Keep #5200, 12T pinion (5.67:1) | 1.34× | 3.35× | 1.11 s | about 0; new gear centre (CAD) |
| D. Larger 20D gearmotor | not published | — | — | +33 g: low-edge T/W about 2.38, fails |
| E. Self-locking worm | about 2.2× (estimate) | — | over 3.5 s | +2 to 5 g; wear under load reversals: rejected |

- **With pivot friction** (audit estimate, μ 0.09) the peak rises to 0.563 N·m with equal pins. B then falls to about 1.48×, so its 2× is not secure either.
- **B does not add gearbox margin.** The gearbox output torque is set by the turntable and the 68T/15T stage, so its margin on the 2.5 kg·cm limit is the same as in A. B only unloads the motor, at the cost of speed.
- **B needs follow-up.** The BT-8 step target (`docs/research/build_test_plan.md`, row A3) would have to be relaxed to about 2.3 s. The flight simulation, which used 102 °/s, would have to be re-run.
- **Either way.** Measure the turntable torque in BT-8. The torque sensor range (0–0.4 N·m) must be widened to at least 0.75 N·m.

### Actuator: decision of 25 Nov
The user chose **option A** ("A: keep motor"). All torque numbers below are printed by `checks/fixes_2026_11_25.py`, section 3.
- **Why.** The gearbox, the part that would actually break, has the same margin in A and B (2.68×). Neither option stalls. B meets the 2× rule only without pivot friction, and it more than doubles the step time.
- **What stays failed.** The 2× team rule on the max-efficiency torque: 1.07× with a uniform blade, 0.90× with the skin-and-foam blade, 0.67× with pivot friction. With friction the gearbox limit is 1.68× and the theoretical stall 3.35× the peak.
- **Slew speed.** On the linear torque-speed line at 6 V (the method in `docs/research/kinematics_template_tables.md`), the loaded turntable slew is 91 °/s (uniform blade), 88 °/s (skin-and-foam) and 79 °/s (with friction). `tools/flight/model.py` uses 102 °/s, from the old 0.163 N·m torque. It has not been re-run.
- **Step time.** The 0.94 s figure (about 1.1 s at 5 V) is the helper estimate for the uniform blade without friction. With friction it will be longer; BT-8 measures it.
- **Still to do.** Equalise the crank pins in CAD (0 to +3 g, estimate) and re-check the rotor balance. Widen the BT-8 torque sensor range. BT-8 is the gate.
