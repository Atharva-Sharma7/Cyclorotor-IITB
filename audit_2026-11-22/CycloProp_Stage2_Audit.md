# CycloProp Stage 2 audit: previous results and corrected results

Audited on 22 Nov 2026: the uploaded Cycloprop-Atharva.pdf (54 pages, the same content as docs/report/Stage2_CycloProp_Report.pdf) and the project in C:\CycloProp. Ten independent auditors covered one discipline each; their findings were then merged and the critical ones re-checked. Revision 2 (22 Nov, night) corrects verdicts that were too strong and records the CFD power-script fix. No CFD or CalculiX case was re-run.

## 1. Verdict

**Do not submit or sign the current PDF. The thrust prediction stands as an unvalidated model result. Power, mass and vibration values are wrong or invalid, and several structural results are not established.**

| Official requirement | Verdict | Basis |
|---|---|---|
| Thrust at least 10 N | Predicted to meet | 14.55 N central, 13.09 N low edge. The 2D-to-3D band is an assumption and is not validated. |
| T/W above 2.5 | Central meets; low edge is conditional | Central 2.853 (2.644 with per-blade ballast). Low edge 2.567 with the specified items, and 2.379 if the per-blade ballast is kept. Only the worst stack (ballast + all likely extra mass) takes the central value to 2.485. |
| Cyclic blade pitch | Meets | +45.70 / -27.13 deg is correct in the linkage, the CAD and the CFD motion. |
| Thrust vectoring shown | Meets as kinematics | 360 deg steering is correct for the ideal linkage. The actuator misses the team's 2x margin but is not predicted to stall. |
| CAD and CAE support, build-ready | Not supported as written | The vibration result is invalid, the lower bushings exceed their limit, several structural results need re-runs, and the published assembly order does not work. |

The 10 auditors returned **428 findings** from **3,351 checked quantities** (with overlap). They merge into **53 root causes** (8 critical, 32 high, 12 medium, 1 low) and **591 changes** in the report.

### Corrected in revision 2 of this audit

These first-audit verdicts were too strong. Root-cause IDs are unchanged, so a C-number can now have HIGH severity.

| Item | First audit said | Now |
|---|---|---|
| Crank | Fails at 1.22 | Unproven: singular single-point value with the load sign reversed. Re-run |
| Blade-root foam | Fails at 0.54 | Unproven: one coarse layer at the model's support. Re-run |
| Limit speed | Likely fails at 2675 rpm | Unproven: that paired new loads with the old pre-set. About 2390-2960 rpm |
| T/W without trim | Falls to 2.465 (proven) | Unproven: that used an invalid CFD slope. About 2.43-2.56 at 519.9 g |
| Actuator | Too small | Misses the team's 2x margin. Not predicted to stall |
| Backup motor | Fails the official 2.5 | Fails only at the low edge. Central 2.746 passes |
| Vibration | Listed with the failures | Unknown: an invalid calculation does not prove resonance |
| Rods | Fails at 1.34 | Likely below target: about 1.3-2.5, depends on load and end fixity |
| Throttle | About 97 %, fails | Likely over at end of pack (93-96 %) and nominal. A full pack passes |
| Belt | Fails at 1.35 | Depends on the 3D power method (1.35 or 1.43 against 1.4) |
| Pivot bushing | 0.87-1.21 | 0.96-1.14 in the re-check. Still over the limit |

## 2. Main results: previous and corrected

| Quantity | Previous (report) | Corrected | Limit | Result | Confidence | Cause |
|---|---|---|---|---|---|---|
| Thrust at 2480 rpm, central / low edge | 14.6 / 13.09 N | 14.55 / 13.09 N | >= 10 N | Pass | Proven | M01 |
| 2D input power at 2284 rpm | 178.8 W | 210.0 W | - | Changed | Proven | C01 |
| Shaft power at 2480 rpm (band) | 343.4 W (268-426) | 403.2 W (315-501) | - | Changed | Proven | C01 |
| Electrical power | 451.8 W | 530.5 W | - | Changed | Proven | C01 |
| Rotor torque, central / high edge | 1.322 / 1.640 N·m | 1.553 / 1.926 N·m | - | Changed | Proven | C01 |
| Figure of merit, 2D / 3D | 0.72 / 0.50 | 0.615 / 0.42 | measured 0.44-0.64 | Below the quoted range, inside the wider 0.32-0.72 | Proven | H05 |
| Module mass | 505.1 g | 519.9 g | <= 508.4 g (team), 533.9 g (official) | Fails team limit | Omissions proven; amounts from the team's specification | C03 |
| Module mass, balance ballast as specified | 505.1 g | 561.0 g | <= 533.9 g | Over, if kept | Proven if the per-blade step is kept | C04 |
| T/W central | 2.937 | 2.853 (2.644 with ballast) | > 2.5 | Pass | Proven | C03 |
| T/W low edge | 2.642 | 2.567 (2.379 with ballast) | > 2.5; team 2.625 | Conditional; fail with per-blade ballast | Proven | C03 |
| T/W low edge, no trim, -25 % compliance | not in the text | about 2.43-2.56 at 519.9 g | > 2.5 | Not established | Model-dependent | C05 |
| Motor current, design point | 25.5 A (62 %) | 30.0 A (72.4 %) | <= 60 % (team) | Fail (team rule) | Proven | C01 |
| Motor current, high-power edge | 31.4 A (76 %) | 36.9 A (89.1 %) | <= 80 % (team) | Fail (team rule) | Proven | C01 |
| ESC load, design / high edge | 47 / 57 % | 54.5 / 67.1 % | <= 50 / 70 % (team) | Fail / pass (team rule) | Proven | C01 |
| Belt safety factor, design / high edge | 1.97 / 1.59 | 1.68 / 1.35-1.43 | >= 1.5 / 1.4 (team) | Pass / depends on 3D method | Depends on 3D method (1.43 passes) | C01 |
| Motor throttle | 81.6 % | 93-96 % end of pack; 78-80 % full pack | <= 85 % (team) | Likely over | Estimate from maker data | C13 |
| Turntable peak torque | 0.163 N·m | >= 0.346 N·m (0.571 as drawn) | - | Changed | Proven with 2D CFD moments | C02 |
| Turntable mean torque | about 0 | about 0.15 N·m | - | Changed | Proven | C02 |
| Actuator margin | 2.1x | <= 1.09x (0.66x as drawn) | >= 2x (team) | Fail (team margin); no stall predicted | Proven with 2D CFD moments | C02 |
| Vibration margin | 10.2 %, verified | no valid value | >= 10 % | Unknown; re-run | Error proven; result unknown | C07 |
| Crank edge, Goodman | 1.63 | not established (1.22 with chamfer, 1.63 without) | >= 1.5 | Unproven; re-run | Singular point, reversed load | C08 |
| Crank pin, Goodman | 2.95 | not established (2.32 with chamfer) | >= 1.5 | Re-run | Reversed load | C08 |
| Rod buckling | 2.96 | about 1.3-2.5 | >= 2 | Likely below target | Modulus error proven; result depends on load and fixity | C09 |
| Blade-root foam | called an artefact | local 0.54, not converged | >= 1 | Unproven; re-run | One layer at the model support | C10 |
| Pivot bushing p·v | no margin given | 0.96-1.14 MPa·m/s (lower bushing) | <= 0.68 (maker, continuous grease) | Fail | Reproduced in re-check | C11 |
| Blade spar, static | 2.28 | 2.27 (bushing section missing: estimate 1.68) | >= 2 | Re-run | Omission found | H03 |
| Blade spar, fatigue | 5.05 | 2.52 | >= 1.5 | Pass | Proven | H02 |
| Turntable insert | 1.86 | re-run (estimate 1.3 or lower) | >= 1.5 | Re-run (estimate below target) | Estimate | H03 |
| Steady pin force | about 37 N | about 44-58 N | - | Changed | Estimate | C12 |
| Eccentric pre-set | 12.4 mm | about 11.5-12.1 mm | - | Changed | Estimate | C12 |
| Limit speed, +25 % compliance | 2980 rpm | about 2390-2960 rpm | >= 2728 rpm | Not established | Depends on load and pre-set | C12 |
| Shaft factor at peak | 3.06 | about 2.1 (1.73-2.34) | >= 2 | Marginal | Estimate | C12 |
| Main bearings, L10 / s0 | 10 050 h / 5.01 | about 3 900 h / 4.8 | >= 500 h / 1.5 | Pass | Estimate | C12 |
| As-drawn unbalance | G6.3 | about 160 g·mm (30x) | <= 5.25 g·mm | Over before balancing | Proven | H01 |
| V3115 fallback, low-edge T/W | 2.52 | 2.470 (central 2.746) | > 2.5 | Low edge fails; central passes | Proven | C06 |
| Speed-cap fallback | T/W 2.5 down to 2400 rpm | 2.474 at 2400 rpm (low edge) | > 2.5 | Low edge fails | Proven | C06 |
| Low-order model vs CFD | 9-21 % less T, 38-78 % more P | -7 to +2 % T, +17 to +52 % P | - | Changed | Proven | H04 |
| Low-order model calibration | within 5 % | +2.7 to -17.8 % | - | Changed | Proven | H05 |
| 1880 rpm CFD | in progress | 8.66 N, 115.1 W | - | Done 21 Nov | Proven | H09 |
| Automated tests | 44 | 73 passed (54 + 19 new) | - | Changed | Proven | M08 |
| Blade sweep diameter | 304 mm | 284 mm | - | Changed | Proven | M02 |
| Risks in register | 34 and 42 | 44 | - | Changed | Proven | H15 |

Notes:

- Power uses the report's own definition (3D factor x 2D input power). If the factor excludes pitching work, shaft power is 387.7 W (309-474 W): the motor and ESC rules still fail and the belt passes (1.43).
- Motor currents use T-Motor's published 1.16 A no-load current. With the report's assumed 1.0 A they are 29.8 / 36.8 A.
- Thrust is kept at the CFD density of 1.20 kg/m³. At 1.225 both thrust and power rise by 2.1 %.
- 519.9 g = 505.1 g + specified epoxy + thinnest credible spacer + small catalogue corrections and credits. 561.0 g adds the least possible ballast.
- The report's two direction budgets on page 26 (mechanism, and total) are different quantities and are not a contradiction.
- The fixed scripts print 151.6 W for E15 and give 403.3 W at 2480 rpm, against 151.5 and 403.2 W in this list. The difference is the averaging rule and the rounding of the intermediate value (under 0.1 %).
- Motor, ESC, belt, throttle, actuator and the 2.625 / 508.4 g floor are the team's own rules. The official numeric limits are thrust of at least 10 N and T/W above 2.5.

## 3. Decisions for the team

| Decision | Recommendation | Reason |
|---|---|---|
| Blade balance | Withdraw 'balance point on the pivot' and analyse the unbalanced blade. | Balancing each blade alone adds at least 41 g, takes the low-edge T/W to 2.379 and raises rod tension sharply. |
| Which T/W to claim | Claim the central value as the estimate (2.853) and show the low edge with its three conditions. | The official text asks for an estimated T/W. Presenting 2.642 as a secure lower edge cannot be defended. |
| Drive | Report the failed team rules openly and list a motor and ratio re-size as an open item. | Speed alone cannot fix it: the 60 % motor rule needs 2249 rpm or less, the central T/W 2.5 at least 2321 rpm and the low edge at least 2447 rpm (at 519.9 g). |
| Cheap design fixes before 2 Dec | Use UD rods, compensate the unequal crank pins and lock the motor pulley. | These are low-mass or zero-mass changes. Each still has to go through CAD and re-analysis before a margin is claimed. |
| Actuator | Select a larger gearmotor or gear ratio, and book its mass. | It misses the 2x margin under every load set examined, although no stall is predicted. |
| Integrity declaration | Sign only after the six team checks in the AI-use table are done and recorded, and ChatGPT is declared. | The files do not show those checks. |

## 4. Script fixes: done, and still open

| Status / when | File | Line | Previous | Corrected | Cause |
|---|---|---|---|---|---|
| FIXED 22 Nov (tested) | `tools/cfd/post_forces.py` | 78 | `P = abs(Mz * omega)` | P = -sum(F·V_pivot + M_pivot·blade angular rate). First move each blade moment from the fixed CofR to the moving pivot: M_pivot = M_C + (C - P) x F. Skipping that step gives a wrong, negative pitching term | C01 |
| FIXED 22 Nov (tested) | `tools/cfd/post_forces.py` | 84 | `while (k + 1) * period <= tend + 1e-12` | use a tolerance near the output step, so that the last period is not dropped | H06 |
| FIXED 22 Nov (tested) | `cfd/results/cyclo2d_og_prod/analyse_v18.py` | 107 | `two-grid result written into the design band` | fixed: a shorter medium run no longer replaces the baseline, the coarse-grid index is used on the coarse baseline, and per-revolution power includes pitching. The medium case still mixes time-step and grid effects (maxCo 17 against 12) | H06 |
| Before anyone follows the hand-over | `HANDOFF.md (both copies: C:/CycloProp and the repository root)` | 110 | `optimise_v21_1.py --final` | never run --final alone: it overwrites the 505.1 g / 2480 rpm point. It needs --as-built | H14 |
| Before the report rebuild | `cfd/results/cyclo2d_og_prod/analyse_v18.py` | 157 | `asym(45.7, 27.1), Polar default eta 0.9` | use vectoring.lom1 (exact schedule, eta 1.0, mirrored frame) at the same density | H04 |
| Before any FEA re-run | `tools/fea/parse_dat.py` | 24 | `first number of every line is read as an element id` | read full connectivity records across continuation lines | C10 |
| Before any FEA re-run | `tools/fea/cage_netload.py` | 187 | `SECTION=CIRC with the radius (1.5)` | CalculiX takes diameters for CIRC: pass the pin diameter (4.0). Also correct hub, crank and pin masses | C07 |
| Before any FEA re-run | `tools/fea/cage_netload.py` | 235 | `*COMPLEX FREQUENCY,CORIOLIS on expanded beams` | use a solver route that passes the eigenvalue bound, and test it on a known rotor | C07 |
| Before any FEA re-run | `tools/fea/final_checks_v21_1.py` | 313 | `-T_rod * u on the crank pin` | +T_rod * u | C08 |
| Before any FEA re-run | `tools/fea/final_checks_v21_1.py` | 243 | `S_ult = 600.0` | S_ult = 300.0, as the report states | H02 |
| Before any FEA re-run | `tools/cyclo/optimise_v21_1.py` | 263 | `only the eccentric pin is scaled for PIN4` | re-run the insert for the 4 mm seat | H03 |
| Before the report rebuild | `docs/report/report_lib.py` | 699 | `rows containing 'Not yet' are skipped` | delete the filter and the text substitutions in tidy() | C14 |
| Before the report rebuild | `docs/report/fill_template.py` | 664 | `re.match(r"R\d+", r[0])` | also accept bold ids such as **R39** | H15 |
| Before the report rebuild | `docs/report/evidence_repro.py` | 333 | `only check() results can fail the run` | fail on any non-zero return code, test failure or missing input | H14 |
| FIXED 22 Nov (tested) | `cfd/rerun/audit_1880.py` | 75 | `abs(mz * w)` | uses the corrected input power | C01 |
| Before the report rebuild | `docs/report/evidence_repro.py` | 241 | `Pp == 178.8 hard-coded` | now fails 'cfd_production' (18/19), as it should: regenerate summary_v18.json and design_point.json, then read the expected value from the file | C01 |
| Before the report rebuild | `tools/cyclo/vectoring.py` | 80 | `CFD_2D powers 101.9 / 140.3 / 159.1` | stored copies of the old powers: replace with 112.8 / 151.6 / 169.6 | C01 |

Analyses that must be re-run:

1. Rotor-dynamics model with correct sections, masses, linkage and a validated gyroscopic solution.
2. One v21.1 linkage load set (current masses, unequal pins, CFD pitch moment, friction).
3. Crank, crank pin, eccentric pin and insert FEA with that load set.
4. Blade FEA including the bare spar at the lower bushing, the drawn lay-up and the root foam.
5. Frame, struts and strut feet on v21.1, and the spider arms and bosses.
6. Eccentric pre-set, limit speed, shaft and bearings with the new loads.
7. CFD grid, time-step and outer-corrector checks (running), post-processed with the corrected power. At the 22 Nov evening rate the grid case ends about 25 Nov and the two checks about 26-27 Nov (IST).

## 5. Root causes

### Critical

| ID | Error | Effect | Fix | Checked | Pages |
|---|---|---|---|---|---|
| C01 | CFD power leaves out the work of pitching the blades | 2D power 178.8 -> 210.0 W and shaft power 343.4 -> 403.2 W. Motor and ESC team rules are missed. The high-edge belt factor becomes 1.35-1.43 against its 1.4 target. Thrust is unchanged. | Fix post_forces.py to P = \|Mz\|*omega - sum(Mp*theta_dot), then regenerate every power-derived number. If the 3D factor is applied only to the orbital part the result is 387.7 W (309-474 W): motor and ESC still fail and the belt passes. | Reproduced in re-check | 5, 6, 8, 9, 11, 15, 16, 17, 18, 19, 26, 31, 32, 39, 40, 41, 44, 48, 49, 50, 51 |
| C02 | Turntable torque leaves out the aerodynamic pitch moment and the as-drawn linkage | Peak 0.163 -> at least 0.346 N·m (0.571 as drawn); mean about 0.15 N·m, not zero. Margin 2.1x -> at most 1.09x (0.66x as drawn). It misses the 2x team target but is not predicted to stall (1.3x or more on the 2.5 kg·cm limit). | Re-size for the margin, equalise the crank pins, and measure torque and friction. | Reproduced in re-check | 5, 9, 11, 12, 21, 25, 26, 31, 32, 39, 44, 50, 51 |
| C03 | Specified panel epoxy and bearing spacer are not in the mass | 505.1 -> 519.9 g net. T/W 2.937/2.642 -> 2.853/2.567, under the team's 2.625 floor. | Book both items in CAD, BOM and ledger, then find mass or state the lower margin. | Reproduced in re-check | 4, 5, 7, 9, 11, 12, 15, 30, 31, 37, 38, 39, 40, 41, 43, 45, 49, 54 |
| C04 | Blade-balance ballast that the plan requires is not in the mass or the loads | At least 41 g when each blade is balanced alone, as the plan says: 561.0 g and low-edge T/W 2.379. Balancing the whole pitching assembly would need about 10-22 g (low edge about 2.47-2.52). | Withdraw the per-blade balance step and analyse the unbalanced blade, or redesign it. Putty also raises rod tension sharply. | Reproduced in re-check | 33, 34 |
| C07 | The 10.2 % vibration margin is not a valid result | Stored eigenvalues break a mathematical lower bound, and the model has half-diameter pins and wrong masses. This makes the margin unknown. It does not prove resonance. | Withdraw 'verified', rebuild the rotor model and re-run. | Reproduced in re-check | 4, 6, 7, 11, 15, 22, 26, 30, 39, 49, 52 |
| C11 | Lower pivot bushings exceed their p·v limit | 0.96-1.14 against 0.68 MPa·m/s with continuous grease (0.44 if greased only at installation). | Re-size the bushing or use a bearing. Short runs may be allowed more: ask the maker. | Reproduced in re-check | 11, 27, 31, 37 |
| C14 | Report builder drops and rewrites evidence rows | Rows F11, F16 (untrimmed case below the T/W floor) and F17 are missing. Some re-run texts are altered by string replacement. | Remove the filter and the substitutions, restore the rows and regenerate Appendix C. | Confirmed in source in re-check | 49 |
| C15 | 'Every load-carrying part meets its target' is not supported | Lower bushings exceed their limit, rods are likely below target, and crank, foam, limit speed and several other checks are not established. | Replace the sentence everywhere and list the unverified parts. | Confirmed in source in re-check | 4, 6, 11, 12, 15, 30, 38, 39 |

### High

| ID | Error | Effect | Fix | Checked | Pages |
|---|---|---|---|---|---|
| C05 | Low-edge T/W above 2.5 is conditional | It needs k_T of at least 0.851 (0.876 at 519.9 g), no more than 533.9 g, and the eccentric trim. Without re-trim it is about 2.43-2.56 at 519.9 g. The 2.465 of the first audit used an invalid offset slope and is withdrawn as a proven value. | State the conditions next to the low-edge value. | Reproduced in re-check | 6, 7, 18, 20, 22, 39, 40 |
| C06 | Motor fallbacks are misdescribed at the low edge | V3115: 2.470 at the low edge, not 2.52; its central value (2.746) passes. A 2400 rpm cap gives 2.474 at the low edge. | Correct the numbers. No listed rung keeps the low edge and every motor rule together. | Reproduced in re-check | 6, 31, 39 |
| C08 | Crank fatigue value is not established | The team's FEA gives 1.63 without and 1.22 with the drawn chamfer, only the first is reported, and the rod-load sign is reversed. Both values are single points at a singular corner, so failure is not proven. | Disclose both, then re-run with the sign, loads and press fit corrected and a converged hot-spot method. | Confirmed in source in re-check | 6, 7, 11, 27, 30, 38, 39, 49, 52 |
| C09 | Rod buckling uses a tube modulus for a flat strip | The calculation is wrong. Corrected: about 1.3-2.5 with pinned ends (target 2), so likely but not certainly below target. Partly fixed ends would pass. | Use a UD rod or resize, and justify the end fixity. | Reproduced in re-check | 6, 27, 30, 49, 52 |
| C10 | Blade-root foam is not verified | The '20.9 MPa artefact' is a parser bug. The true local overstress (0.54) is confined to one coarse layer at the model's support, so failure is not proven. | Fix parse_dat.py and re-run a refined root model with a realistic support. | Reproduced in re-check | 27, 51 |
| C12 | Linkage loads come from superseded masses | Pin force 37 -> about 44-58 N. Pre-set about 11.5-12.1 mm. Limit speed is not established (about 2390-2960 rpm against 2728). Shaft 3.06 -> about 2.1. The first audit's 2675 rpm paired new loads with the old pre-set. | Make one v21.1 load set, then re-run pre-set, adjuster range, limit speed, shaft, bearings and pins. | Reproduced in re-check | 5, 6, 7, 11, 15, 20, 22, 23, 26, 27, 30, 31, 38, 39, 40, 41, 44, 49, 51 |
| C13 | Throttle contradicts the motor maker's bench table | 81.6 % -> 93-96 % at end of pack, 88-91 % at nominal and 78-80 % on a full pack (limit 85 %). | Change the KV or ratio, and confirm on BT-11. Inferred, not measured. | Reproduced in re-check | 5, 31, 32, 39, 49 |
| H01 | Four unequal crank pins build in unbalance | About 160 g·mm before balancing, against 5.25 allowed for G6.3. About 1.4-2 g of balance mass can cancel the shaking force, but not the 1P rod force and torque. | Equalise the pin assemblies, or book the balance mass and re-analyse. | Reproduced in re-check | 11, 34, 37, 41 |
| H02 | Spar fatigue uses the unhalved strength | 5.05 -> 2.52. | Use 300 MPa as the report states. | Reproduced in re-check | 6, 11, 26, 27, 30, 38, 49 |
| H03 | Other factors of safety are scaled or incomplete | Insert was never scaled to Ø4. Spar root section, spider arms, crank bond and strut feet are unchecked. Skin, bosses and eccentric pin are not final FEA. | Re-run or label as unverified. Auditor estimates are screening values only. | 1 auditor, not re-checked | 6, 11, 15, 26, 27, 28, 29, 30, 38, 40, 49 |
| H04 | Low-order model cross-check used wrong settings and a mirrored axis | '9-21 % less thrust, 38-78 % more power, other side' -> -7 to +2 %, +17 to +52 %, same side. | Regenerate the table, Figure 5 right and the related sentences. | Reproduced in re-check | 4, 19, 45, 50, 53 |
| H05 | Calibration and validation are overstated | 'Within 5 %' -> +2.7 to -17.8 %. 3D FM 0.50 -> 0.42, below the quoted measured range, part of which is CFD. | Call the model tuned, withdraw the validation claim and label URANS data correctly. | Reproduced in re-check | 4, 6, 7, 16, 18, 44, 48, 53 |
| H06 | Convergence and 'solved reliably' are overstated | Only mean thrust is converged. Power rose about 4 % over periods 7-12 and direction drifts 4 -> 9.5 deg. | Report thrust, power and direction separately and mark numerics as open. | Reproduced in re-check | 6, 16, 17, 18, 24, 26, 40, 45, 50, 51, 53 |
| H07 | The second near-wall check is not a check | B0 has no layer cells and no momentum wall function. | Delete it as verification. | Confirmed in source in re-check | 6, 15, 16, 17, 18, 19, 51, 53 |
| H08 | Offset study changed the rod length too | '+14 % thrust per mm' and 'stall at 16 mm' are not offset effects. | Label the cases with their rod lengths and re-run at a fixed rod. | Reproduced in re-check | 17, 19, 50 |
| H09 | CFD status is stale | The 1880 rpm run finished on 21 Nov (8.66 N, 115.1 W). Grid and time-step results do not exist yet. | Report the 1880 point and replace every '14 Nov'. | Reproduced in re-check | 6, 16, 17, 39, 40, 49, 51, 53 |
| H10 | Figures show superseded designs | Figures 2, 4, 5, 10, 12-16 and the drawings carry 2490 rpm, old parts or old values. | Regenerate after the corrections. | Confirmed in source in re-check | 10, 14, 18, 24, 28, 33, 40, 44 |
| H11 | Air density is misreported | All CFD forces use 1.20 kg/m³, yet the report says 1.225 is retained. Power would be 2.1 % higher at 1.225. | State 1.20 and give the sensitivity. | Confirmed in source in re-check | 10, 16 |
| H12 | 2D-to-3D factors have weak support | The only source has 2D FM above 1. k_P 1.55 is its lowest open-end value, not a bound. | Present the band as an assumption and disclose the narrowing from 0.85 to 0.90. | Confirmed in source in re-check | 16, 44, 53 |
| H13 | Integrity declaration is not supported by the files | The team's AI-use table lists six checks still to do, and the external ChatGPT review is not declared. | Do and record the checks, declare both AI tools, and only then sign. Checks done outside the files cannot be seen. | Confirmed in source in re-check | 45 |
| H14 | Evidence checker and package do not prove what is claimed | The checker passes with failing steps and tests. The package does not exist and its self-test fails. | Make every block able to fail, fix the builder, then build and test the package. | Confirmed in source in re-check | 48, 49, 52 |
| H15 | Top-8 risks and risk counts are wrong | A parser bug drops 10 of 44 risks, so R39 (25 -> 8, second by residual score) is missing. | Regenerate with 44 risks: R2, R39, R1, R4, R27, R15, R17, R21. Then re-score for this audit. | Reproduced in re-check | 38, 40 |
| H16 | Gearmotor and motor data are misreported | Pololu publishes 1.0 kg·cm and 11 g. T-Motor lists 1.16 A no-load, 78.6 g and a 4 mm shaft, but the CAD uses another motor's 5 mm drawing. | Use the maker values and measure the motor before the pulley is made. | Confirmed in source in re-check | 7, 15, 31, 40, 44, 50 |
| H17 | 'Parts orderable, three imports in 2-3 weeks' is not true | The 12 mm belt has no listing or quote. Several tubes and imports are unquoted. | Get quotes, or state these as open. | Confirmed in source in re-check | 6, 34, 39 |
| H18 | Threaded motor pulley unscrews in the CAD rotation sense | Drive torque loosens it, assuming a standard right-hand M5 thread. | Add positive locking or reverse the sense, and check on the received motor. | Confirmed in source in re-check | 12, 50 |
| H19 | Adjusters, threaded pins and clamps in the report are not in the design | Rods are fixed strips, crank pins are plain and engage 2.5 of 4 mm, and the eccentric clamp does not fit. | Change the CAD or change the report. | Confirmed in source in re-check | 11, 21, 22, 27, 34, 37, 42, 49 |
| H20 | The design cannot be assembled as published | Blades cannot slide into the bonded cage. The cartridge, gearmotor mount and shaft, mounting holes and axial location do not work or do not exist. | Fix CAD and the assembly sequence before claiming build-ready. | 2+ auditors, not re-checked | 13, 33, 34, 35, 36, 37, 39 |
| H21 | Collision-free claim is too wide | The sweep checks selected pairs. The STEP has 20 permanent overlaps (joints without holes). | Model the holes and run an all-pairs check. | 2+ auditors, not re-checked | 6, 11, 21, 45, 49, 52, 54 |
| H22 | Test plan cannot verify what it gates | Zero offset gives +5.4 deg, not zero pitch. The safe speed for the proof run is unknown until the modal model is fixed, and several gates are stale or too loose. | Rewrite gates after the re-runs. Do not do the 2750 rpm run as planned. | 2+ auditors, not re-checked | 37, 40, 41 |
| H23 | Frame and pad values quote the lighter, older case | 0.21 deg and 25 MPa -> 0.28 deg and 59 MPa at 130 N on the v20 frame. | Re-run the v21.1 frame. | 2+ auditors, not re-checked | 27, 29 |
| H24 | Operating envelope is a one-angle snapshot | 312.5 -> 331.9 mm in y while running. | Correct the envelope and drawing 01. | 1 auditor, not re-checked | 4, 41 |
| H25 | Further mass items are likely | Blade lay-up, inserts, cradle and cable add about 19 g before ballast: 539.1 g, low-edge T/W 2.475. | Weigh a first blade and panel before submission if possible. These values are estimates. | 2+ auditors, not re-checked | 5 |

### Medium

| ID | Error | Effect | Fix | Checked | Pages |
|---|---|---|---|---|---|
| M01 | Rounding and margin conventions favour the design | 14.6 N for 14.55, mixed percentage conventions, FOS rounded up, and 25.5/25.6 A, 1.96/1.97, 508.4/508.5 g. | Use one convention and one source. | Reproduced in re-check | 4, 5, 6, 9, 11, 12, 17, 18, 30, 32, 38, 39, 49 |
| M02 | Blade sweep diameter uses the wrong pitch sign | 304 -> 284 mm. | Correct page 4. | Reproduced in re-check | 4 |
| M03 | FEA speeds, meshes and old values are misquoted | Runs were at 2490, not 2480 rpm. Meshes, twist and spin load are from old runs. | Correct, and use 2505 rpm as the governed case. | Confirmed in source in re-check | 4, 6, 11, 17, 26, 27, 29, 30, 51, 54 |
| M04 | Vectoring accuracy and response are overstated | 1:1 and constant thrust are ideal-model identities. Offset varies with speed, and slew figures assume 6 V and no mean torque. | Label them as ideal and give the wider budget. | 2+ auditors, not re-checked | 4, 7, 12, 20, 21, 22, 25, 26, 40 |
| M05 | Stage 1 comparison and citations are mislabelled | The 3240-3380 rpm rotor is not Stage 1. Literature optima are overstated. | Relabel the comparison. | 2+ auditors, not re-checked | 7, 8, 9, 50 |
| M06 | History rows marked 're-run: Yes' do not reproduce | v20 mass, cost, solids and the 219 W comparison differ from the cited files. | Delete the history rows or correct them. | 2+ auditors, not re-checked | 50, 51, 52, 54 |
| M07 | Four BOM unit prices are mis-copied | Rs 85,239 -> 85,408 and Rs 47,538 -> 46,969. The sums themselves are correct. | Re-check the supplier pages and update. | 1 auditor, not re-checked | 6, 37, 38, 39, 49 |
| M08 | Test count is stale | 44 -> 54 at the audit, 73 after the 19 power regression tests of 22 Nov. | Update, and say which areas the tests cover. | Reproduced in re-check | 4, 12, 14, 38, 45, 48, 53 |
| M09 | References are wrong or uncited | Two titles and two links are wrong, and 17 of 21 entries are never cited. | Fix the list. | 2+ auditors, not re-checked | 43, 44, 45 |
| M10 | Submission fields and cells are incomplete | Date and signature are blank, and 34 risk or test cells are cut mid-sentence. | Fill, un-truncate and re-export from Word with links. | Confirmed in source in re-check | 1, 9, 40, 46 |
| M11 | Electronics and drive details are inconsistent | Battery current, capacitor rating, supply voltage, hall sensor and firmware support are not consistent. | Correct the electronics specification. | 2+ auditors, not re-checked | 31, 32 |
| M12 | Wording and model scope are overstated | 'Verified', 'measured', 'as built', 'independent' and 'every mass from CAD' exceed the evidence. | Use 'predicted' and 'as modelled', and state the CFD shaft size and the 10 N model dependence. | 2+ auditors, not re-checked | 4, 5, 6, 7, 9, 12, 16, 17, 20, 38, 45, 48, 49 |

### Low

| ID | Error | Effect | Fix | Checked | Pages |
|---|---|---|---|---|---|
| L01 | Small slips, labels and cross-references | Encoder counts, travel, figure captions, cross-references and stale names. | Editorial pass. | 2+ auditors, not re-checked | 12, 13, 17, 21, 23, 25, 31, 42, 50 |

## 6. Change list, page by page

Every previous value below was machine-matched to the text of the page it cites, except figure content and additions. An ellipsis (…) joins two pieces of one table cell.

| Action | Meaning | Count |
|---|---|---|
| REPLACE | Proven: paste now | 277 |
| PROVISIONAL | Estimate: label provisional until re-run | 63 |
| WITHDRAW | No valid number: withdraw until re-run | 58 |
| REWORD | Change the wording | 129 |
| ADD | Missing: add | 15 |
| DELETE | Remove | 32 |
| FIGURE | Redraw the figure | 17 |

### Page 1

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 1 | Team table, date of submission | date of submission (team leader) | The real submission date | ADD | M10 |

### Page 2

No change needed.

### Page 3

No change needed.

### Page 4

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 2 | The design | makes 14.6 N | makes 14.55 N | REPLACE | M01 |
| 3 | The design | weighs 505.1 g | weighs 519.9 g with the specified epoxy and spacer (561.0 g if the blade ballast is kept) | REPLACE | C03 |
| 4 | The design, T/W | 2.937 as the design value (central CFD), and 2.642 | 2.853 as the design value and 2.567 at the low edge, valid only if the balance requirement is withdrawn, the eccentric is trimmed and k_T is at least 0.876. With ballast as specified: 2.644 / 2.379, and the low edge is below 2.5 | REPLACE | C03 |
| 5 | Evidence, kinematics | 44 automated tests | 73 automated tests | REPLACE | M08 |
| 6 | Evidence, kinematics | physical direction budget is ±1.14° RSS | estimated direction budget is at least ±1.16° RSS | PROVISIONAL | M04 |
| 7 | Evidence, structure | every load-carrying part predicted to meet its factor-of-safety target at 2480 rpm | structure not yet verified: the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target | REWORD | C15 |
| 8 | Evidence, vibration | the vibration margin (10.2 %) is verified on the final geometry | the vibration margin is withdrawn until the rotor model is corrected and re-run | WITHDRAW | C07 |
| 9 | Evidence, model comparison | which predicts 9–21 % less thrust and 38–78 % more power | which predicts 7 % less to 2 % more thrust and 17–52 % more power | REPLACE | H04 |
| 10 | Key table, rotor diameter | blade sweep Ø ≈ 304 | blade sweep Ø ≈ 284 | REPLACE | M02 |
| 11 | Key table, rotor width | 331.8 × 312.5 × 465.6 | 331.8 × 331.9 × 465.6 (running envelope) | REPLACE | H24 |
| 12 | Key table, operating rpm | 10 N from 1976–2191 | 10 N from 1976–2191 (model-dependent; up to about 2228 with the other offset sensitivity) | REWORD | M12 |
| 13 | Evidence, thrust and power | compared with an independent calibrated model | compared with a tuned low-order model | REWORD | H05 |
| 14 | FEA speed | conservative | 10 rpm above rated, but 15 rpm below the 2505 rpm governor top: not conservative for the governed band | REWORD | M03 |

### Page 5

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 15 | Key table, thrust | 14.6 at 2480 rpm (CFD band 13.1–16.1) | 14.55 at 2480 rpm (band 13.09–16.10) | REPLACE | M01 |
| 16 | Key table, thrust margin | +30.8 % at the low edge | +30.9 % at the low edge | REPLACE | M01 |
| 17 | Key table, shaft power | 343.4 (band 268–426) | 403.2 (band 315–501); 387.7 (309–474) if the 3D factor excludes pitching work | REPLACE | C01 |
| 18 | Key table, electrical power | ≈ 451.8 | ≈ 530.5 on the same 0.95 and 0.80 efficiencies (about 580 on the motor maker's bench data) | REPLACE | C01 |
| 19 | Key table, electrical basis | 343.4 W ÷ 0.95 belt ÷ 0.80 motor + | 403.2 W ÷ 0.95 belt ÷ 0.80 motor + ESC | REPLACE | C01 |
| 20 | Key table, module mass | 0.5051 | 0.5199 (0.5610 with ballast as specified) | REPLACE | C03 |
| 21 | Key table, mass basis | geometric 476.6 g + purchased | CAD subtotal 505.1 g (342.1 g volume × density + 134.5 g catalogue + 28.5 g allowances), plus the omitted specified items | REWORD | M12 |
| 22 | Key table, T/W | 2.937 design value; 2.642 at the lower | 2.853 design value; 2.567 at the lower edge (2.644 / 2.379 with ballast as specified) | REPLACE | C03 |
| 23 | Key table, T/W basis | 14.6 N and 13.09 N | 14.55 N and 13.09 N ÷ (0.5199 kg × 9.80665) | REPLACE | M01 |
| 24 | Key table, T/W margin | +17.4 % and +5.6 % | +14.1 % and +2.6 % (+5.7 % and −4.9 % with ballast) | REPLACE | C03 |
| 25 | Margins heading | values rounded against the design | state one convention: value/limit − 1 for minimum limits, (limit − value)/limit for maximum limits, rounded against the design | REWORD | M01 |
| 26 | Margins, thrust | 14.6 / 13.09 N at 2480 rpm | 14.55 / 13.09 N at 2480 rpm; +45.5 % / +30.9 % | REPLACE | M01 |
| 27 | Margins, T/W | 2.937 / 2.642 | 2.853 / 2.567; +14.1 % / +2.6 % (2.644 / 2.379; +5.7 % / −4.9 % FAIL with ballast) | REPLACE | C03 |
| 28 | Margins, mass limit for 2.625 | ≤ 508.5 g | ≤ 508.4 g | REPLACE | M01 |
| 29 | Margins, headroom to 2.625 | 3.4 g | −11.5 g FAIL (−52.6 g with ballast) | REPLACE | C03 |
| 30 | Margins, headroom to 2.5 | 28.8 g | +14.0 g (−27.1 g FAIL with ballast) | REPLACE | C03 |
| 31 | Margins, mass, row to add | (not in the report) | likely further mass of about 19 g before ballast (blade lay-up, inserts, cradle, cable): 539.1 g and low-edge T/W 2.475, to be settled by weighing | ADD | H25 |
| 32 | Margins, motor, high-power edge | 31.4 A … +5.2 % | 36.9 A; −11.4 % misses the team limit (35.0 A, −5.7 % by the alternative 3D method) | REPLACE | C01 |
| 33 | Margins, motor, design point | 25.5 A (62 % of the 10 s rating) | 30.0 A (72.4 % of the 10 s rating); −20.6 % misses the team limit | REPLACE | C01 |
| 34 | Margins, throttle | 81.6 % … +4.1 % | 93–96 % at end of pack, over the 85 % limit (88–91 % at nominal, 78–80 % on a full pack) | PROVISIONAL | C13 |
| 35 | Margins, ESC | 47 % / 57 % … +7.8 % / +22.5 | 54.5 % / 67.1 %; −8.9 % misses the team limit / +4.2 % | REPLACE | C01 |
| 36 | Margins, belt | 1.97 / 1.59 … +31.3 % / +13.5 | 1.68 / 1.35 (1.75 / 1.43 by the other 3D method): the high edge is at the 1.4 team target and passes or misses with the method | PROVISIONAL | C01 |
| 37 | Margins, actuator | 0.944 vs 0.432 kg·cm … 2.1× (target 2×) | 1.0 vs at least 0.92 kg·cm (1.52 as drawn); at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 38 | Margins, main bearings | 10 050 h / 5.01 … 20× / 3.3× | about 3 900 h / 4.8 in one load case; 7.8× / 3.2× (still passes) | PROVISIONAL | C12 |
| 39 | Margins, shaft | 3.06 … +53 % | about 2.1 (1.73–2.34); about +5 % | PROVISIONAL | C12 |
| 40 | Margins, module mass, both rows, design value | 505.1 g | 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 41 | Margins, thrust, low edge | +30.8 | +30.9 | REPLACE | M01 |

### Page 6

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 42 | Margins, spar | 2.28 (mid-span; root 44.7 MPa) | 2.27 at mid-span. Add: the bare tube at the lower bushing is not in the FEA (estimate 1.68) | REPLACE | H03 |
| 43 | Margins, spar fatigue | 5.05 … +236 % | 2.52; +68 % | REPLACE | H02 |
| 44 | Margins, skin | 3.75 … +88 % | re-run on the final spar and lay-up (estimate 3.29) | WITHDRAW | H03 |
| 45 | Margins, spider bosses | 3.32 / 2.61 | re-run with the overhang load and contact (estimates 2.59 / 1.8–2.7) | WITHDRAW | H03 |
| 46 | Margins, crank | 4.2 / 2.47 / 1.63 | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run. Withdraw 4.2 and 2.47 | WITHDRAW | C08 |
| 47 | Margins, crank margin | +8.6 % (edge | delete until re-run | WITHDRAW | C08 |
| 48 | Margins, pins and insert | 3.46 / 2.95 / 1.86 | crank pin not established (2.95 without and 2.32 with the chamfer, load sign reversed): re-run. Eccentric pin (estimate 2.10–2.77) and insert (estimate 1.3 or lower) also need a re-run | WITHDRAW | H03 |
| 49 | Margins, rods / struts | 2.96 / 2.25 | rods about 1.3–2.5 with pinned ends (depends on load and end fixity): likely below the 2.0 target, re-check. Struts need a re-run on v21.1 | PROVISIONAL | C09 |
| 50 | Margins, vibration | 10.2 % over 2455–2505 rpm | no valid value until re-run (3.0–11.2 % in the corrected replica over 7.5–30 N/µm) | WITHDRAW | C07 |
| 51 | Margins, vibration margin | +2.0 % | delete | DELETE | C07 |
| 52 | Margins, limit speed | 2980 rpm | not established: about 2390–2960 rpm at +25 % compliance, depending on load and pre-set, against a 2728 rpm target | WITHDRAW | C12 |
| 53 | Margins, limit speed margin | +9.2 % | delete until re-run | WITHDRAW | C12 |
| 54 | Margins, rows to add | (not in the report) | lower pivot bushing p·v 0.96–1.14 against 0.68 MPa·m/s with continuous grease (0.44 if greased only at installation): exceeds it. Root foam not established: a local overstress (0.54 at 2290 rpm) in one coarse layer at the model's support. Refine and re-run. Spider arms, crank bond and strut feet are unchecked | ADD | C15 |
| 55 | Build-ready reason (1) | no collisions in any rotor or | no collisions among the part pairs swept. Twenty static overlaps (joints without holes) remain | REWORD | H21 |
| 56 | Build-ready reason (1) | parts orderable from India | parts to be sourced. The 12 mm belt and several tubes have no listing or quote | REWORD | H17 |
| 57 | Build-ready reason (1) | prototype Rs 85,239 | prototype Rs 85,408 (after re-checking four supplier prices) | PROVISIONAL | M07 |
| 58 | Build-ready reason (2) | cycle-converged within 0.04 % | mean thrust converged within 0.1 %; power and direction still drifting | REWORD | H06 |
| 59 | Build-ready reason (2) | cross-checked by a second near-wall treatment (within 5 | delete this cross-check | DELETE | H07 |
| 60 | Build-ready reason (3) | every part meets | not every part is verified: the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target | REWORD | C15 |
| 61 | Risk (1) | the report carries the full band | the report carries an assumed band. Low-edge T/W falls below 2.5 at k_T below 0.851 (505.1 g) or 0.876 (519.9 g) | REWORD | C05 |
| 62 | Risk (1) | still +30.8 % over 10 N | still +30.9 % over 10 N | REPLACE | M01 |
| 63 | Risk (1) | are in progress with results on 14 Nov | 1880 rpm is complete (8.66 N, 115.1 W). Grid and time-step runs are still running | REWORD | H09 |
| 64 | Risk (2) | eccentric pre-set of 12.4 mm | eccentric pre-set of about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 65 | Risk (2) | limit speed is 2980 rpm | limit speed not established: about 2390–2960 rpm at +25 % compliance, depending on load and pre-set, against a 2728 rpm target | WITHDRAW | C12 |
| 66 | Risk (2), condition to add | (not in the report) | without re-trim the low-edge T/W is about 2.43–2.56 at 519.9 g, depending on pre-set and loads: not established | ADD | C05 |
| 67 | Risk (3) | it draws 25.5 | it draws 30.0 A, 72.4 % of the rating and above the 60 % rule. The high edge is 36.9 A and fails the 80 % rule | REPLACE | C01 |
| 68 | Open items, motor | 25.5 A at the design point | 30.0 A at the design point = 72.4 %; high edge 36.9 A = 89.1 % | REPLACE | C01 |
| 69 | Fallback rung 2 | +32.6 g, 534 g, T/W | +35.2 g: 540.3 g, T/W 2.470 low / 2.746 rated on the printed mass (555.1 g, 2.404 / 2.672 on the corrected mass) | REPLACE | C06 |
| 70 | Fallback rung 2 | above 2.5 but | above 2.5 at the central value (2.746) but below it at the low edge (2.470) | REPLACE | C06 |
| 71 | Fallback speed cap | 24.1 A … 2400 rpm | at 2400 rpm the low-edge T/W is 2.474. 2.5 needs about 2417 rpm (505.1 g) or 2447 rpm (519.9 g), where the motor rule is missed. The central value allows about 2321 rpm | REPLACE | C06 |
| 72 | Open items, numerical uncertainty | Results 14 Nov | grid result pending; state the real date or 'not complete at submission' | REWORD | H09 |
| 73 | Build-ready reason (2) | independent calibrated model | tuned low-order model, which is not a validation | REWORD | H05 |
| 74 | Build-ready reason (3) | every load-carrying part drove | several load-carrying parts drove | REWORD | C15 |
| 75 | Risk (2), margin | +9.2 % over | margin not established: re-run | WITHDRAW | C12 |
| 76 | Risk (3), percentage | 62 % of its only published | 72.4 % of its only published | REPLACE | C01 |
| 77 | Open items, motor, percentage | 62 % of the | 72.4 % of the | REPLACE | C01 |
| 78 | Fallback rung 2, T/W | 2.52 | 2.470 at the low edge (2.746 central) | REPLACE | C06 |
| 79 | FEA speed | conservative | 10 rpm above rated, but 15 rpm below the 2505 rpm governor top: not conservative for the governed band | REWORD | M03 |
| 80 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |

### Page 7

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 81 | Open items, vibration | 10.2 % verified by FEA | withdrawn: the rotor model must be corrected and re-run | WITHDRAW | C07 |
| 82 | Open items, crank edge | 1.63 at the singular | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 83 | Open items, steering | ±1.14° RSS | at least ±1.16° RSS | PROVISIONAL | M04 |
| 84 | Open items, T/W target | 2.642 vs the 2.75 team target (3.9 % short) | 2.567 vs 2.75 (6.7 % short) | REPLACE | C03 |
| 85 | Open items, T/W official | official 2.5 predicted met (+5.6 %) | official 2.5 at the low edge met only conditionally (+2.6 %); not met with ballast (−4.9 %) | REWORD | C05 |
| 86 | Open items, pre-set | 12.4 mm static pre-set predicted for 14 mm | about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9), predicted for 14 mm | PROVISIONAL | C12 |
| 87 | Open items, masses | #5200 mass not published | #5200: 11 g published by Pololu | REPLACE | H16 |
| 88 | Section 2, thrust | within ±5 % of two measured rotors | tuned on two measured rotors (+2.7 to −17.8 % across the two calibrations) | REPLACE | H05 |
| 89 | Section 2, thrust | against 3240–3380 rpm for the Stage 1 rotor | against 3240–3380 rpm for a Stage 1-size rotor with four blades and the Stage 2 pitch law | REWORD | M05 |
| 90 | Section 2, mass | Stage 2 takes every mass from CAD solids | Stage 2 estimates mass from CAD volumes with assumed densities, catalogue values and allowances | REWORD | M12 |
| 91 | Section 2, mass | 505.1 g, T/W 2.937 | 519.9 g, T/W 2.853 (561.0 g and 2.644 with ballast) | REPLACE | C03 |
| 92 | Open items, crank, other values | 2.47 at 0.25 mm | delete: no output supports it | DELETE | C08 |
| 93 | Open items, crank arm | 4.2 | re-run: the printed value is a whole-part percentile | WITHDRAW | C08 |
| 94 | Section 2, 10 N speed | 1976 | keep the range and label it model-dependent | REWORD | M12 |

### Page 8

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 95 | Figure 1 | (figure) shaft power 344; mass 505.1; T/W 2.937 and 2.642 | redraw: 404 W (315–501); 519.9 g; 2.853 and 2.567 | FIGURE | C01 |
| 96 | Rotor diameter, reason | instead of 3240–3380 rpm | instead of 3240–3380 rpm for the same pitch law and four blades (not the Stage 1 rotor) | REWORD | M05 |

### Page 9

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 97 | Pitch law, reason | is the measured optimum | gave the best power loading in the cited small-rotor test | REWORD | M05 |
| 98 | Pitch mechanism, change made | Refined | Yes | REPLACE | M10 |
| 99 | Motor, reason | 1.32 N·m at 2480 rpm, 1.64 N·m | 1.56 N·m at 2480 rpm, 1.93 N·m at the high-power edge | REPLACE | C01 |
| 100 | Motor, reason | 2.1× on Pololu's max-efficiency torque | at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 101 | Predicted thrust | 14.6 N at ≈ 2480 rpm | 14.55 N at 2480 rpm | REPLACE | M01 |
| 102 | Predicted power | 343.4 W shaft / ≈ 451.8 | 403.2 W shaft / ≈ 530.5 | REPLACE | C01 |
| 103 | Module mass | 0.5051 kg (CAD solids | 0.5199 kg (0.5610 kg with ballast) | REPLACE | C03 |
| 104 | Module mass, reason | carry the measured loads | carry the predicted loads | REWORD | M12 |
| 105 | T/W | 2.937 at 14.6 N | 2.853 at 14.55 N | REPLACE | C03 |
| 106 | T/W, reason | Verified CAD mass | Estimated CAD mass | REWORD | M12 |

### Page 10

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 107 | Figure 2 | (figure) v19 476.7 g / 2.56; #5198; 2490 rpm | 465.5 g / 2.62; #5200; 2480 rpm; add the corrected mass step | FIGURE | H10 |
| 108 | Assumption 1, density | 1.225 | Revised: all CFD forces and design values use 1.20 kg/m³. At 1.225 thrust and power are 2.1 % higher | REPLACE | H11 |

### Page 11

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 109 | Assumption 3 | figure of merit 0.50 | figure of merit 0.42 | REPLACE | C01 |
| 110 | Open question 2 | 14.6 N (3D) at 2480 rpm | 14.55 N (3D estimate) at 2480 rpm | REPLACE | M01 |
| 111 | Open question 2 | Rod length set to ±0.05 mm | fixed bonded rods, jig-set to ±0.05 mm. They are not adjustable | REWORD | H19 |
| 112 | Open question 3 | Factors of safety at or above target | not all verified: the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target | REWORD | C15 |
| 113 | Open question 3 | shaft 3.06 | shaft about 2.1 | PROVISIONAL | C12 |
| 114 | Open question 3 | 5.05 | 2.52 | REPLACE | H02 |
| 115 | Open question 3 | geometry runs at 2480 rpm | final-geometry runs at 2490 rpm | REPLACE | M03 |
| 116 | Open question 4 | margin on its max-efficiency torque | at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall: re-size | REPLACE | C02 |
| 117 | Open question 5 | Worst separation … 10.2 % | withdrawn until the rotor model is re-run | WITHDRAW | C07 |
| 118 | Open question 5 | balance grade G6.3 | not met as drawn: unequal crank pins give about 160 g·mm against 5.25 allowed | REPLACE | H01 |
| 119 | Open question 6 | L10 10 050 | L10 about 3 900 h | PROVISIONAL | C12 |
| 120 | Open question 6 | greased pivot bushings | pivot bushings over their p·v limit: re-size | REWORD | C11 |
| 121 | Assumption 4 | 343.4 W shaft … 451.8 W | 403.2 W shaft, about 530.5 W electrical | REPLACE | C01 |
| 122 | Assumption 5 | 505.1 g; T/W 4.87 | 519.9 g (561.0 g with ballast); T/W 4.87 → 2.853 | REPLACE | C03 |
| 123 | Open question 2 | adjustable ends | fixed bonded ends | REPLACE | H19 |
| 124 | Open question 2 | no collisions | no collisions among the swept pairs | REWORD | H21 |
| 125 | Open question 3, spar | 2.28 with the root plug | 2.27 at mid-span with the root plug | REPLACE | H03 |
| 126 | Open question 5, value | 10.2 % | delete until re-run | DELETE | C07 |
| 127 | Open question 3, crank | crank arm ≥ 4.2 | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 128 | Open question 4, value | 2.1× | at most 1.09× | REPLACE | C02 |

### Page 12

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 129 | Requirements, thrust | 14.6 N rated | 14.55 N rated | REPLACE | M01 |
| 130 | Requirements, thrust margin | edge +30.8 % | edge +30.9 % | REPLACE | M01 |
| 131 | Requirements, T/W status | (2.937). The lower edge | (2.853; 2.644 with ballast). The lower edge is 2.567, conditional, or 2.379 (FAIL) with ballast | REPLACE | C03 |
| 132 | Requirements, T/W status | 3.9 % under the 2.75 | 6.7 % under the 2.75 | REPLACE | C03 |
| 133 | Requirements, T/W margin | +6.7 % vs 2.75 | +3.7 % vs 2.75; low edge +2.6 % vs 2.5 | REPLACE | C03 |
| 134 | Requirements, vectoring | actuator 2.1× | actuator at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 135 | Requirements, design support | 44 automated | 73 automated | REPLACE | M08 |
| 136 | Thrust steering | a drop-in for the #5198 modelled in the | the #5200 is the part modelled in the CAD | REWORD | L01 |
| 137 | Drive | hubless, threaded | threaded 16T pulley. Positive locking is needed, because drive torque unscrews a right-hand thread in this rotation sense | REWORD | H18 |
| 138 | Requirements, thrust status | 14.6 | 14.55 | REPLACE | M01 |
| 139 | Requirements, T/W status, mass | 505.1 g | 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 140 | Requirements, vectoring, budget | ±1.14° RSS | at least ±1.16° RSS | PROVISIONAL | M04 |
| 141 | Requirements, design support | Verified: scripts | scripts and checks exist. The vibration and several structural results need re-runs | REWORD | C15 |
| 142 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |

### Page 13

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 143 | Figure 3 | (figure) leader labels; mounting bosses | move the gearmotor, spider and belt leaders. Mark the mounts as not yet modelled | FIGURE | L01 |
| 144 | Mounting | The module bolts to the vehicle at both plates | mounting holes and inserts are still to be designed. Add the centre of mass (13.0, 6.8, 179.1 mm for the CAD solids) | REWORD | H20 |

### Page 14

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 145 | Figure 4 | (figure) 77 solids; Rs 75.4 k; torque 0.17 N·m; 476.7 g | redraw: 83 solids, current cost and mass, corrected torque | FIGURE | H10 |
| 146 | Methodology, kinematics | 44 … automated tests pass | 73 automated tests pass. They do not test loads, power or the actuator | REPLACE | M08 |

### Page 15

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 147 | Methodology, aero check | treatments within 5 % | delete the near-wall agreement | DELETE | H07 |
| 148 | Methodology, structural check | force balance within 2 % | state as a v19 method check, not a final-model check | REWORD | H03 |
| 149 | Methodology, mass check | Ledger matches the CAD | ledger arithmetic matches the CAD, but specified items are missing from both | REWORD | C03 |
| 150 | Methodology, powertrain check | matches the rated torque | delete: the maker publishes no torque, and its bench rows contradict the throttle model | DELETE | H16 |
| 151 | Coupling item 1 | worst 4P separation is 12.3 % | withdraw (10.0 % with the as-built struts in the project's own frame model) | WITHDRAW | C07 |
| 152 | Coupling item 2 | 343.4 W and 1.32 N·m | 403.2 W and 1.56 N·m | REPLACE | C01 |
| 153 | Coupling item 2 | 1.64 N·m | 1.93 N·m | REPLACE | C01 |
| 154 | Coupling item 2 | keeps the motor at 62 % | puts the motor at 72.4 % and the high-edge belt SF at 1.35–1.43 against its 1.4 target | REPLACE | C01 |
| 155 | Coupling item 3 | 37 N | about 46 N (up to 59 N with a realistic blade inertia) | PROVISIONAL | C12 |
| 156 | Coupling item 3 | pre-set of 12.4 mm … 2980 rpm | pre-set about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9); limit speed not established: about 2390–2960 rpm at +25 % compliance, depending on load and pre-set, against a 2728 rpm target | PROVISIONAL | C12 |
| 157 | Coupling item 4 | the final design is 505.1 g | the specified design is 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 158 | Coupling item 4 | all hold their margins | do not all hold their margins, and several are not yet established | REWORD | C15 |
| 159 | Coupling item 4, T/W | 2.937 (design) and 2.642 | 2.853 (design) and 2.567 (conditional) | REPLACE | C03 |

### Page 16

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 160 | Method | independent calibrated rotor model | low-order model tuned on two rotors | REWORD | H05 |
| 161 | Geometry, add | (not in the report) | the CFD shaft is Ø15. The final CAD shaft is Ø20 and its effect is not computed | ADD | M12 |
| 162 | Boundary and operating conditions | 12 turns | 12 rotor periods (11 turns after the 2-period ramp) | REWORD | H06 |
| 163 | Verification | turns 6–12 within 2 %, last change 0.04 % | thrust only. Over periods 7–12 power rose about 4 %, and from 6 to 12 the direction moved 4° to 9.5° | REPLACE | H06 |
| 164 | Verification | runs agree within 5 % (thrust) and 2 % (power) | delete: the comparison mesh has no layer cells and no momentum wall function | DELETE | H07 |
| 165 | Verification | equal force within 1.2 | equal force within 1.5 % (1.43 %) | REPLACE | H06 |
| 166 | Verification | results 14 Nov | 1880 rpm complete: 8.66 N, 115.1 W, within 2 % of the rpm laws. Grid and time-step results pending | REWORD | H09 |
| 167 | Validation | figure of merit 0.50 lies among measured | figure of merit 0.42 lies below the quoted 0.44–0.64, so no validation is claimed | REPLACE | H05 |
| 168 | Limitations | thrust 0.90 | assumed band k_T 0.90–1.00, k_P 1.15–1.55. Disclose that an earlier 0.85 limit gives T/W 2.495 | REWORD | H12 |
| 169 | Case B0 | 101.9 W, FM | 112.8 W, FM 0.59 | REPLACE | C01 |
| 170 | Case B0, direction | direction +0.5° | φ₀ +0.5°, not converged | REWORD | H06 |
| 171 | Operating conditions, density | so conservative | delete: 1.20 is not conservative for power, or for thrust on a warm day | DELETE | H11 |
| 172 | Verification, allowance | ±5 % (thrust) / ±8.1 % (power) | keep, labelled as a placeholder that is not derived from a grid or time-step study | REWORD | H06 |

### Page 17

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 173 | Case E15 | 9.59 N, 140 W, FM 0.58 | 9.59 N, 151.5 W, FM 0.54; rod 114.65 mm (also changed) | REPLACE | C01 |
| 174 | Case E16 | 9.49 N, 159 W, FM 0.51 | 9.49 N, 169.6 W, FM 0.47; rod 114.30 mm (also changed) | REPLACE | C01 |
| 175 | Case P1 | 13.01 N (2D), 178.8 W, FM | 13.01 N (2D), 210.0 W, FM 0.615 | REPLACE | C01 |
| 176 | Case P2 | verification run in progress | grid run in progress. The 1880 rpm case is done (8.66 N, 115.1 W, FM 0.61) | REWORD | H09 |
| 177 | Thrust prediction | 14.6 N (band 13.1–16.1 N) | 14.55 N (band 13.09–16.10 N) | REPLACE | M01 |
| 178 | Power prediction | 2D aerodynamic power 178.8 W | 2D aerodynamic input power 210.0 W, including 31.2 W of blade pitching work | REPLACE | C01 |
| 179 | Power prediction | give 268 W shaft at 2284 rpm and 343.4 W | give 315 W shaft at 2284 rpm and 403.2 W at 2480 rpm (band 315–501 W) | REPLACE | C01 |
| 180 | Aerodynamic loading | peaking near 16 N | resultant peaking near 22 N | REPLACE | H06 |
| 181 | Aerodynamic loading | 194 N | 172 N for blade, spar and plug (about 219 N with the crank parts) | REPLACE | M03 |
| 182 | Flow plots | at four azimuths | at one rotor angle | REPLACE | L01 |
| 183 | Sensitivity, speed | follow both within 5 | follow both within 2 % (same mesh, periods 7–8 vs 11–12) | REPLACE | H09 |
| 184 | Sensitivity, offset | +14 % thrust | withdraw: those cases also changed the rod length | WITHDRAW | H08 |
| 185 | Sensitivity, near-wall | wall-resolved vs wall-function | delete | DELETE | H07 |
| 186 | Power prediction, electrical | Electrical ≈ 451.8 W | Electrical ≈ 530.5 W | REPLACE | C01 |
| 187 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |
| 188 | Power prediction, band | 268–426 | 315–501 | REPLACE | C01 |
| 189 | Case P2, date | results 14 Nov | state the real status on the submission date | REWORD | H09 |

### Page 18

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 190 | Confidence, verification | This shows the 2D equations are solved reliably | the 2D numerical error is not yet quantified (grid, time step, outer iterations) | REWORD | H06 |
| 191 | Confidence, verification | independent near-wall treatment within 5 % | delete | DELETE | H07 |
| 192 | Confidence, validation | The figure of merit sits | the corrected figure of merit (0.42) is below the quoted measured range | REWORD | H05 |
| 193 | Confidence, band | T/W stays above 2.5 | T/W stays above 2.5 only under the stated mass, trim and k_T conditions | REWORD | C05 |
| 194 | Figure 5 caption | 14.6 N (band 13.1–16.1 N), | 14.55 N (band 13.09–16.10 N), 403.2 W (band 315–501 W) | REPLACE | C01 |
| 195 | Figure 5 | (figure) 2490 rpm; 14.7 N (13.2–16.2); 348 W (272–431) | redraw: 2480 rpm; 14.55 N; 403.2 W; add the 1880 rpm O-grid point; corrected LOM-1 curves | FIGURE | H10 |
| 196 | Confidence, thrust surplus | 30.8 % more | 30.9 % more | REPLACE | M01 |
| 197 | Figure 5 caption, band | 268–426 W | 315–501 W | REPLACE | C01 |

### Page 19

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 198 | Introduction | agree within 5 % in thrust and 2 % in power | delete | DELETE | H07 |
| 199 | Introduction | predicts 9–21 % less … thrust and 38–78 % more power | predicts 7 % less to 2 % more thrust and 17–52 % more power | REPLACE | H04 |
| 200 | Introduction | independent lower bound on thrust | low-order comparison, not a bound | REWORD | H04 |
| 201 | Introduction | the other way | on the same side (CFD +9°, not converged; LOM-1 +21 to +22°) | REPLACE | H04 |
| 202 | Method table, O-grid | 13.0 … 178.8 … 80.9° | 13.0 N; 210.0 W; 80.9° (φ₀ +9.1°, not converged) | REPLACE | C01 |
| 203 | Method table, B0 | 12.4 … 182.7 | 12.4 N; 202.2 W (not a verification case) | REPLACE | C01 |
| 204 | Method table, LOM-1 optimistic | 11.8 … 246.2 … 105.6° | 13.3 N; 246.3 W; 68.2° | REPLACE | H04 |
| 205 | Method table, LOM-1 conservative | 10.3 … 318.4 … 104.7° | 12.1 N; 318.5 W; 68.6° | REPLACE | H04 |
| 206 | Trust table, thrust | under-predicts by 9–21 % | differs by −7 to +2 % | REPLACE | H04 |
| 207 | Trust table, power | over-predicts by 38–78 | differs by +17 to +52 %; not a bound | REPLACE | H04 |
| 208 | Trust table, direction | 25° to the other side | 12–13° further to the same side | REPLACE | H04 |
| 209 | Trust table, sweeps | CFD confirms the e | delete: the CFD cases changed rod length and do not confirm the ranking | DELETE | H08 |
| 210 | Trust table, thrust, reason | two near-wall treatments | delete | DELETE | H07 |

### Page 20

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 211 | Figure 7 caption | so the rated thrust is unchanged | true only with trim at build: without re-trim the low-edge T/W is about 2.43–2.56 at 519.9 g, depending on pre-set and loads: not established. The figure's 2.465 uses an invalid offset slope | REWORD | C05 |
| 212 | Figure 7 | (figure) mass 505.1 g; pin force 37 N; pre-set 12.4 mm | redraw with current loads, mass and pre-set | FIGURE | C12 |
| 213 | Section 6 text | one degree for one degree, at constant magnitude | one degree for one degree in the ideal rigid model | REWORD | M04 |
| 214 | Section 6 text | pre- … set to 12.4 mm | pre-set to about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 215 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |

### Page 21

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 216 | Figure 8 | (figure) clipped title and overlapping labels | redraw legibly | FIGURE | L01 |
| 217 | Mean pitch | adjustable rod ends (±1 mm) give 3.4–8.8° | delete, or add real adjusters (they would give 3.5–8.9°) | DELETE | H19 |
| 218 | Mean pitch | +0.15° per mm | +0.14° per mm over the slot | REPLACE | L01 |
| 219 | Phase control | 20 670 counts | 20 630 counts | REPLACE | L01 |
| 220 | Actuator displacement | ±815° | ±816° | REPLACE | L01 |
| 221 | Actuator torque, value | 0.163 N·m | at least 0.346 N·m peak, 0.571 N·m as drawn | REPLACE | C02 |
| 222 | Actuator torque, mean | (average ≈ 0) | (mean about 0.15 N·m, one direction) | REPLACE | C02 |
| 223 | Actuator torque, gearmotor | 0.432 kg·cm at the gearmotor | at least 0.92 kg·cm at the gearmotor (1.52 as drawn) | REPLACE | C02 |
| 224 | Actuator torque, margins | 0.944 kg·cm … 2.1× | 1.0 kg·cm (published): at most 1.09× (0.66× as drawn) | REPLACE | C02 |
| 225 | Actuator torque, limits | 5.8× … 11.5× | instantaneous at most 2.7× (1.6×); stall 5.4× (3.3×) | REPLACE | C02 |
| 226 | Maximum vectoring | ±1.14° RSS (±2.11° worst) | at least ±1.16° RSS (±2.27° worst) | PROVISIONAL | M04 |
| 227 | Maximum vectoring | uses ±19° | ±19° is prescribed in the animation only | REWORD | M04 |
| 228 | Bandwidth | 3.2 Hz (small- | slew-rate limit about 3 Hz at 6 V, not a closed-loop bandwidth | REWORD | M04 |
| 229 | Bandwidth | 102 °/s | about 96–104 °/s at 6 V (77–85 °/s at 5 V) | PROVISIONAL | M04 |
| 230 | Bandwidth | 8.9 … % of stall | recompute against the mean load (at least 8 % of stall continuous) | PROVISIONAL | C02 |
| 231 | Actuator torque, margin | 2.1× | at most 1.09× | REPLACE | C02 |
| 232 | Phase control, clearance | no collisions at 0/90/180/270° | no collisions among the swept pairs at 0/90/180/270° | REWORD | H21 |
| 233 | Actuator torque, basis | Turntable torque peak 0.163 N·m | Turntable torque peak at least 0.346 N·m (0.571 as drawn) | REPLACE | C02 |

### Page 22

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 234 | Turntable row | \|T\| | \|T\| unchanged in the ideal model only | REWORD | M04 |
| 235 | Rotor speed, magnitude | 14.55 N at 2480 | keep 14.55 N. Add 14.25 N (12.82 low edge) at the 2455 rpm governor floor | ADD | C05 |
| 236 | Rotor speed, evidence | as-built | as-modelled Campbell (withdrawn until re-run) | REWORD | C07 |
| 237 | Slot | set to 12.4 | set to about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 238 | Slot, response | Direction unchanged | the direction shifts about 2° with speed | PROVISIONAL | M04 |
| 239 | Speed step | 0.06 s | about 0.23 s with the corrected current and the 31.4 A limit, which must itself be revised | PROVISIONAL | M04 |
| 240 | Rod length | threaded rod | delete, or design adjusters: the CAD rods are fixed bonded strips | DELETE | H19 |
| 241 | Opposite turntable angles | ±19° used in the showcase | ±19° prescribed in the showcase animation | REWORD | M04 |
| 242 | Rotor speed, offset | 12.4 → 14.0 mm | about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) → 14.0 mm under load | PROVISIONAL | C12 |

### Page 23

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 243 | Figure 9 caption | 12.4 mm static pre-set | static pre-set about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 244 | Figure 9 caption | (left) … (right) | (top) and (bottom) | REPLACE | L01 |

### Page 24

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 245 | Figure 10 | (figure) screening φ₀, speed and thrust; unlabelled CAD views | redraw with the production case and label the angles | FIGURE | H10 |
| 246 | Figure 10 caption | the production CFD gives 9° | the production CFD gives about 9°, still drifting | REWORD | H06 |

### Page 25

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 247 | Actuator sizing | averages zero and ripples four times per turn | has a mean of about 0.15 N·m and ripples once and four times per turn | REPLACE | C02 |
| 248 | Actuator sizing | peak of 0.163 N·m | peak of at least 0.346 N·m (0.571 as drawn) | REPLACE | C02 |
| 249 | Actuator sizing | this is 0.432 kg·cm | this is at least 0.92 kg·cm (1.52 as drawn) | REPLACE | C02 |
| 250 | Actuator sizing | 298:1 #5198 gives only 1.6× | the 298:1 #5198 gives at most 0.8× | REPLACE | C02 |
| 251 | Actuator sizing | 2.1× on its 0.944 kg·cm | at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall; re-size for the margin | REPLACE | C02 |
| 252 | Homing | 20 670 | 20 630 | REPLACE | L01 |
| 253 | Homing | sets home at power- | finds home by a search of up to one turn before spin-up | REWORD | M04 |

### Page 26

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 254 | Error budget | ±0.54° RSS (±1.09° worst case) | ±0.59° RSS (±1.25° worst case) | PROVISIONAL | M04 |
| 255 | Direction | The production CFD puts the thrust 9° | the production CFD puts the thrust about 9°, still drifting | REWORD | H06 |
| 256 | Torque ripple | handles the four-per-turn torque ripple | is not enough on its own: there is a steady torque plus 1P and 4P ripple | REWORD | C02 |
| 257 | Components analysed | rotor and shaft (beam model with gyroscopic | rotor and shaft (beam model; results withdrawn until corrected) | REWORD | C07 |
| 258 | Loads | 1.32 N·m (1.64 | 1.56 N·m (1.93 N·m high-power). The archived decks did not apply these torques | REPLACE | C01 |
| 259 | Loads | 37 N | about 46 N mean and 77 N peak, above the 60 N 'design' force | PROVISIONAL | C12 |
| 260 | Loads | geometry at 2480 rpm with 25 load steps | geometry at 2490 rpm with 25 load steps | REPLACE | M03 |
| 261 | Constraints | springs of 7.5–15 N/µm | state 7.5–30 N/µm as assumed, not calibrated (the stored value is from the v20 frame) | REWORD | C07 |
| 262 | Constraints | blade spar held at the crank | spar pinned at both blade end faces. The crank overhang and bushings are not modelled | REWORD | H03 |
| 263 | Material | composite strengths halved for screening | apply the halving in fatigue too (spar 2.52) | REWORD | H02 |
| 264 | Mesh | 60 758 nodes | give the final-run meshes (blade 71 280, crank 36 979 nodes) | REPLACE | M03 |
| 265 | Failure criteria | Tsai | delete: not evaluated for the final parts. List every target, including any lowered from 3 to 2 | REWORD | H03 |
| 266 | Error budget, total | ±1.14° RSS (±2.11° worst case) | at least ±1.16° RSS (±2.27° worst case) | PROVISIONAL | M04 |

### Page 27

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 267 | Blade, spar | Spar 2.28 | Spar 2.27 at mid-span (bushing section to be added; estimate 1.68) | REPLACE | H03 |
| 268 | Blade, fatigue | fatigue 5.05 | fatigue 2.52 | REPLACE | H02 |
| 269 | Blade, deflection | Tip twist 0.58° | re-run: 0.58° is the 2290 rpm v19 value | WITHDRAW | M03 |
| 270 | Blade, skin | skin 3.75 | re-run (estimate 3.29) | WITHDRAW | H03 |
| 271 | Blade, core to add | (not in the report) | root foam not established: a local overstress (0.54 at 2290 rpm) in one coarse layer at the model's support. Refine and re-run | ADD | C10 |
| 272 | Shaft | 3.06 … (peak) | about 2.1 vs 150 MPa at the current peak load | PROVISIONAL | C12 |
| 273 | Shaft | 3.72 vs 240 | 3.72 vs an assumed 240 MPa at 70.9 N, not 60 N (2.32 vs the 150 MPa screen) | REPLACE | C12 |
| 274 | Bearings | L10 10 050 h, s0 5.01 | L10 about 3 900 h, s0 about 4.8 | PROVISIONAL | C12 |
| 275 | Spider bosses | 3.32 / 2.61 | re-run (estimates 2.59 / 1.8–2.7) | WITHDRAW | H03 |
| 276 | Frame, tilt | Pad tilt 0.21° | 0.28° at the 130 N design belt load on the v20 frame; re-run on v21.1 | REPLACE | H23 |
| 277 | Frame, stress | 11 / 25 | pad 59 MPa at 130 N (v20 plate model); re-run on v21.1 | REPLACE | H23 |
| 278 | Frame, buckling | 2.25 (strut | re-run on v21.1 and check the strut-foot joint | WITHDRAW | H03 |
| 279 | Crank, static | Static 6.4 | not established (6.4 without and 5.4 with the chamfer, load sign reversed): re-run | WITHDRAW | C08 |
| 280 | Crank, edge | 1.63 at the | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 281 | Crank, load | 34.3 … +20.1 N | the load was applied with the sign reversed: re-run | WITHDRAW | C08 |
| 282 | Crank pin | 2.95 | not established (2.95 without and 2.32 with the chamfer, load sign reversed): re-run | WITHDRAW | C08 |
| 283 | Eccentric pin and insert | 3.46 / 1.86 | re-run (estimates 2.10–2.77 / 1.3 or lower) | WITHDRAW | H03 |
| 284 | Rods | 2.96 (buckling) | about 1.3–2.5 with pinned ends (depends on load and end fixity): likely below the 2.0 target, re-check | PROVISIONAL | C09 |
| 285 | Rods, design action | 1.5 mm wall | flat 6 × 1.5 mm strip | REPLACE | H19 |
| 286 | Rows to add | (not in the report) | lower pivot bushing p·v 0.96–1.14 against 0.68 MPa·m/s with continuous grease (0.44 if greased only at installation): exceeds it. Spider arms, crank-to-spar bond, hub bonds and strut feet are unchecked | ADD | C11 |
| 287 | Crank, arm | 4.2 arm | re-run | WITHDRAW | C08 |
| 288 | Crank, 0.25 mm | 2.47 | delete: no output supports it | DELETE | C08 |
| 289 | Bearings, value | 10 050 h | about 3 900 h | PROVISIONAL | C12 |

### Page 28

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 290 | Figure 12 | (figure) v19/v20 parts at 2290 rpm | replace with final-geometry plots after the re-run | FIGURE | H10 |
| 291 | Figure 12 caption | Final factors at 2480 rpm are scaled | delete: not true for the crank, and it does not hold for parts whose loads changed | DELETE | H03 |

### Page 29

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 292 | Figure 13 caption | FOS 1.30 against the 150 MPa | FOS 0.80 against 150 MPa. It is not a bound (clamped ends were assumed) | PROVISIONAL | H03 |
| 293 | Figure 13 caption | 2.6 against the 300 MPa | 1.60 against 300 MPa | PROVISIONAL | H03 |
| 294 | Figure 13 caption | 74.1 MPa at the root: FOS 2.02 | 65.9 MPa with the plug: FOS 2.27 against 150 MPa and 4.55 against 300 MPa | REPLACE | M03 |
| 295 | Figure 14 | (figure) v20 frame | re-run and redraw for v21.1 | FIGURE | H23 |

### Page 30

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 296 | Figure 15 | (figure) invalid mode map; 12.4 mm; 2980 rpm | delete until both analyses are re-run | FIGURE | C07 |
| 297 | Figure 15 caption | limit speed 2980 rpm | limit speed not established: about 2390–2960 rpm at +25 % compliance, depending on load and pre-set, against a 2728 rpm target | WITHDRAW | C12 |
| 298 | Conclusion | are predicted to meet their targets | not all targets are shown to be met: the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target | REWORD | C15 |
| 299 | Conclusion, spar | blade spar 2.28 | blade spar 2.27 at mid-span | REPLACE | H03 |
| 300 | Conclusion, spar fatigue | 5.05 | 2.52 | REPLACE | H02 |
| 301 | Conclusion, crank | with 1.63 only | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 302 | Conclusion, crank pin | crank pin 2.95 | crank pin not established (2.95 without and 2.32 with the chamfer, load sign reversed): re-run | WITHDRAW | C08 |
| 303 | Conclusion, vibration | 10.2 % over 2455 | withdrawn until re-run | WITHDRAW | C07 |
| 304 | Conclusion, shaft | shaft 3.06 | shaft about 2.1 | PROVISIONAL | C12 |
| 305 | Conclusion, bearings | L10 10 050 h | L10 about 3 900 h | PROVISIONAL | C12 |
| 306 | Conclusion, bosses | spider bosses 3.32 | re-run | WITHDRAW | H03 |
| 307 | Conclusion, rods | rods 2.96 | rods about 1.3–2.5 with pinned ends (depends on load and end fixity): likely below the 2.0 target, re-check | PROVISIONAL | C09 |
| 308 | Conclusion, twist | 0.58°, below | re-run | WITHDRAW | M03 |
| 309 | Conclusion, bosses | mesh-converged sub-models | three-level sub-models (lower boss not monotone; criterion to be revised) | REWORD | H03 |
| 310 | Conclusion, plug | lifts the spar from 2.02 to 2.28 | lifts the mid-span spar from 2.02 to 2.27 | REPLACE | M01 |
| 311 | Conclusion, chamfer | gives no gain in the model | changes the singular peak from 1.63 to 1.22. Neither is a converged value | REWORD | C08 |
| 312 | Conclusion, rated speed | With the plug mass the rated speed moved to 2480 rpm | delete the vibration-window justification until re-run | DELETE | C07 |
| 313 | Design changes | eccentric pre-set 12.4 mm | eccentric pre-set about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 314 | Conclusion, mass | 505.1 g | 519.9 g | REPLACE | C03 |
| 315 | Conclusion, crank arm | 4.2 and … 2.47 | re-run the arm; delete 2.47 | WITHDRAW | C08 |
| 316 | Conclusion, shaft | 3.72 | 3.72 at 70.9 N against an assumed 240 MPa | REPLACE | C12 |
| 317 | Conclusion, bosses, both mentions | 2.61 | re-run (estimate 1.8–2.7) | WITHDRAW | H03 |
| 318 | Conclusion, eccentric pin | eccentric pin 3.46 | eccentric pin: re-run (estimate 2.10–2.77) | WITHDRAW | H03 |
| 319 | Conclusion, struts | struts 2.25 | struts: re-run | WITHDRAW | H03 |
| 320 | FEA speed | conservative | 10 rpm above rated, but 15 rpm below the 2505 rpm governor top: not conservative for the governed band | REWORD | M03 |

### Page 31

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 321 | Fallback rung 2 | +32.6 g, 534 g, T/W | +35.2 g: 540.3 g, T/W 2.470 low / 2.746 rated on the printed mass (555.1 g, 2.404 / 2.672 on the corrected mass) | REPLACE | C06 |
| 322 | Fallback rung 2 | above 2.5 but | above 2.5 at the central value (2.746) but below it at the low edge (2.470) | REPLACE | C06 |
| 323 | Fallback speed cap | 24.1 A … 2400 rpm | at 2400 rpm the low-edge T/W is 2.474. 2.5 needs about 2417 rpm (505.1 g) or 2447 rpm (519.9 g), where the motor rule is missed. The central value allows about 2321 rpm | REPLACE | C06 |
| 324 | Motor, current | 25.6 A (62 % | 30.0 A (72.4 % | REPLACE | C01 |
| 325 | Motor, throttle | 81.6 % | 93–96 % at end of pack, over the 85 % limit (88–91 % at nominal, 78–80 % on a full pack) | PROVISIONAL | C13 |
| 326 | Motor, high edge | 31.4 A (76 %) | 36.9 A (89.1 %), over the 80 % rule | REPLACE | C01 |
| 327 | Motor, mass | the module is 507.7 g and T/W 2.922 / 2.629 | the module is 522.5 g and T/W 2.839 / 2.554 with the omitted items | REPLACE | C03 |
| 328 | ESC, mass | 5.7 g | 6.6 g with the 50 V capacitor that the ESC maker requires | PROVISIONAL | M11 |
| 329 | ESC, loading | 47 % of rating | 54.5 % of rating (misses the team's 50 % rule; still within the 55 A rating) | REPLACE | C01 |
| 330 | ESC, loading | 57 % at the | 67.1 % at the | REPLACE | C01 |
| 331 | Battery, add | (not in the report) | battery current: about 28 A at the design point and 36 A at the high edge. Size the bench supply for at least 40 A | ADD | M11 |
| 332 | Pitch actuator, rating | 0.94 kg·cm | 1.0 kg·cm (published) | REPLACE | H16 |
| 333 | Pitch actuator, demand | 0.432 kg·cm at the gearmotor: 2.1× | at least 0.92 kg·cm (1.52 as drawn): at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 334 | Pitch actuator, reason | Drop-in for the #5198 in the CAD | delete: the CAD models the #5200 | DELETE | L01 |
| 335 | Bearings | L10 10 050 | L10 about 3 900 h | PROVISIONAL | C12 |
| 336 | Bearings | static … factor 5.01 | static factor about 4.8 | PROVISIONAL | C12 |
| 337 | Bearings, pivots | greased iglidur J | iglidur J pivots over their p·v limit: re-size | REWORD | C11 |
| 338 | Fallback rung 2, T/W | 2.52 | 2.470 at the low edge (2.746 central) | REPLACE | C06 |
| 339 | Battery, electrical input | ≈ 451.8 W | ≈ 530.5 W | REPLACE | C01 |

### Page 32

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 340 | Required shaft power | 343.4 | 403.2 (387.7 by the alternative 3D method) | REPLACE | C01 |
| 341 | Shaft power basis | band 268–426 W | band 315–501 W, including blade pitching work | REPLACE | C01 |
| 342 | Electrical power | 343.4 W ÷ 0.95 belt | 403.2 W ÷ 0.95 belt ÷ 0.80 = 530.5 W | REPLACE | C01 |
| 343 | Peak current | 31.4 | 36.9 | REPLACE | C01 |
| 344 | Peak current, basis | 25.6 A at the | 30.0 A at the | REPLACE | C01 |
| 345 | Motor margin | −2.7 / +5.2 | −20.6 / −11.4 (both misses the team limit) | REPLACE | C01 |
| 346 | Motor margin, throttle | 81.6 % (limit | 93–96 % at end of pack, over the 85 % limit (88–91 % at nominal, 78–80 % on a full pack) | PROVISIONAL | C13 |
| 347 | Motor margin, throttle | +3.6 % | delete (it was also the 2490 rpm value; 81.6 % gives +4.0 %) | DELETE | M01 |
| 348 | Actuator margin | 2.1× (target 2×) | at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 349 | Actuator margin, basis | 0.944 kg·cm against | 1.0 kg·cm against at least 0.92 kg·cm (1.52 as drawn) | REPLACE | C02 |
| 350 | Electronics mass | 0.0240 | at least 0.0250, to be weighed | PROVISIONAL | M11 |
| 351 | Electrical power, value | 451.8 | 530.5 | REPLACE | C01 |
| 352 | Actuator basis, demand | 0.432 kg·cm | at least 0.92 kg·cm (1.52 as drawn) | REPLACE | C02 |
| 353 | Actuator basis, limits | 5.8× … 11.5× | at most 2.7× (1.6× as drawn); stall 5.4× (3.3×) | REPLACE | C02 |

### Page 33

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 354 | Figure 16 | (figure) 2490 rpm; 13 695 rpm; 0.255 / 0.317 N·m; 5 V / 6 V | redraw: 2480 rpm; 13 640 rpm; 0.298 / 0.369 N·m; regulated 6 V | FIGURE | H10 |
| 355 | DFMA, blade | balance point on the pivot | withdraw, or book at least 41 g and re-analyse | REWORD | C04 |
| 356 | DFMA, frame | struts bolted | struts and upper standoff ends are bonded. Holes and inserts are not yet modelled | REWORD | H20 |

### Page 34

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 357 | DFMA, pitch mechanism | gearmotor and driver … imported | gearmotor imported (driver stocked in India) | REWORD | H17 |
| 358 | DFMA, linkages | 1.5 mm … wall | flat 6 × 1.5 mm strips | REPLACE | H19 |
| 359 | Assembly, blades | with the balance point on the pivot | delete unless the ballast is booked and the loads are re-run | DELETE | C04 |
| 360 | Assembly, cage | sliding each spar … through both spider bushings | close the second spider over the four spars in the jig before bonding its hub. Sliding is impossible | REPLACE | H20 |
| 361 | Assembly, bearings | bearing preload (0.1–0.2 mm | bearing end play (0.1–0.2 mm | REPLACE | H20 |
| 362 | Assembly, balance | G6.3 | about 160 g·mm as drawn, against 5.25 allowed: equalise the crank pins first | REWORD | H01 |

### Page 35

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 363 | Figure 18 | (figure) SA2 bonds the cage before the blades; preload wording | redraw in a buildable order | FIGURE | H20 |

### Page 36

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 364 | Figure 19 | (figure) impossible order; no gearmotor mount, spacer or coupler | redraw after the CAD fix | FIGURE | H20 |

### Page 37

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 365 | Fewer unique parts | both side plates from one panel | each side plate has its own panel (different core thickness) | REPLACE | H20 |
| 366 | Fewer unique parts | cranks and rods are identical | cranks and rods are identical. The four crank pins differ (1.08–2.57 g) | REWORD | H01 |
| 367 | Lower risk | threaded crank pins that cannot walk out | pressed, bonded plain pins (engaging 2.5 of 4 mm today) | REPLACE | H19 |
| 368 | Lower risk | greased … 8 mm pivot bushings | pivot bushings to be re-sized | REWORD | C11 |
| 369 | Mass | The final design is 505.1 g | the specified design is 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 370 | Mass | T/W 2.937 design | T/W 2.853 design, 2.567 lower edge (2.644 / 2.379 with ballast) | REPLACE | C03 |
| 371 | Cost | Prototype Rs 85,239; Rs 47,538 | Prototype Rs 85,408; Rs 46,969 (after re-checking four supplier prices) | PROVISIONAL | M07 |
| 372 | Figure 21 | (figure) mass 505.1 g; old costs; v16 457 g | redraw | FIGURE | C03 |
| 373 | Package table, drawings | Yes (9 sheets) | 9 sheets, not yet buildable: most critical tolerances, plate holes and several parts are missing | REWORD | H22 |

### Page 38

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 374 | Package table, kinematics | (44 tests) | (73 tests) | REPLACE | M08 |
| 375 | Package table, BOM | prototype Rs 85,239 | prototype Rs 85,408 (after re-checking prices) | PROVISIONAL | M07 |
| 376 | Package table, risk register | 42 risks; 10 critical before mitigation, 0 after | 44 risks; 10 critical before, 0 after on the old scores (re-score after this audit) | REPLACE | H15 |
| 377 | Readiness, thrust | 14.6 N at 2480 rpm (+46 | 14.55 N at 2480 rpm (+45.5 %) | REPLACE | M01 |
| 378 | Readiness, thrust | edge (+31 %) | edge (+30.9 %) | REPLACE | M01 |
| 379 | Readiness, T/W | 2.937 … design value (+17.4 %) | 2.853 design value (+14.1 %); 2.644 with ballast | REPLACE | C03 |
| 380 | Readiness, T/W low edge | 2.642 at the lower edge | 2.567 at the lower edge (+2.6 %), conditional; 2.379 (FAIL) with ballast | REPLACE | C03 |
| 381 | Readiness, stress | every factor of safety … meets its target | not fully: the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target | REWORD | C15 |
| 382 | Readiness, spar | spar 2.28 with the | spar 2.27 at mid-span with the | REPLACE | H03 |
| 383 | Readiness, spar fatigue | 5.05 | 2.52 | REPLACE | H02 |
| 384 | Readiness, crank pin | pin 2.95 | crank pin not established (2.95 without and 2.32 with the chamfer, load sign reversed): re-run; crank edge also to be re-run | WITHDRAW | C08 |
| 385 | Readiness, shaft | 3.06 | about 2.1 | PROVISIONAL | C12 |
| 386 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |
| 387 | Readiness, mass | 505.1 g | 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 388 | Readiness, crank arm | 4.2 | re-run | WITHDRAW | C08 |

### Page 39

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 389 | Open items, motor | 25.5 A at the design point | 30.0 A at the design point = 72.4 %; high edge 36.9 A = 89.1 % | REPLACE | C01 |
| 390 | Fallback rung 2 | +32.6 g, 534 g, T/W | +35.2 g: 540.3 g, T/W 2.470 low / 2.746 rated on the printed mass (555.1 g, 2.404 / 2.672 on the corrected mass) | REPLACE | C06 |
| 391 | Fallback rung 2 | above 2.5 but | above 2.5 at the central value (2.746) but below it at the low edge (2.470) | REPLACE | C06 |
| 392 | Fallback speed cap | 24.1 A … 2400 rpm | at 2400 rpm the low-edge T/W is 2.474. 2.5 needs about 2417 rpm (505.1 g) or 2447 rpm (519.9 g), where the motor rule is missed. The central value allows about 2321 rpm | REPLACE | C06 |
| 393 | Open items, numerical uncertainty | Results 14 Nov | grid result pending; state the real date or 'not complete at submission' | REWORD | H09 |
| 394 | Open items, vibration | 10.2 % verified by FEA | withdrawn: the rotor model must be corrected and re-run | WITHDRAW | C07 |
| 395 | Open items, crank edge | 1.63 at the singular | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 396 | Readiness, motor and actuator | Predicted yes, with one | not on the team's own rules: motor, ESC and actuator targets are missed; throttle is likely over, and the belt depends on the 3D method | REWORD | C01 |
| 397 | Readiness, motor | 31.4 … +5.2 % | 36.9 A, −11.4 % (misses the team limit) | REPLACE | C01 |
| 398 | Readiness, throttle | Throttle 81.6 % | throttle 93–96 % at end of pack, over the 85 % limit (88–91 % at nominal, 78–80 % on a full pack) | PROVISIONAL | C13 |
| 399 | Readiness, ESC | ESC 47 % | ESC 54.5 % (misses the team limit) | REPLACE | C01 |
| 400 | Readiness, belt | 1.96 | 1.68 design; 1.35–1.43 at the high edge (target 1.4, depends on the 3D method) | PROVISIONAL | C01 |
| 401 | Readiness, actuator | actuator 2.1× | actuator at most 1.09× (0.66× as drawn): misses the team's 2× target, not predicted to stall | REPLACE | C02 |
| 402 | Readiness, bearings | L10 10 050 h | L10 about 3 900 h | PROVISIONAL | C12 |
| 403 | Readiness, availability | imported in 2–3 weeks | at least five imports or special orders. The 12 mm belt has no listing or quote | REWORD | H17 |
| 404 | Readiness, fabrication | 5–7 days of | 1–2 weeks of (as on page 33), after the CAD and assembly sequence are fixed | REPLACE | H20 |
| 405 | Build-readiness statement | makes 14.6 N | makes a predicted 14.55 N | REPLACE | M01 |
| 406 | Build-readiness statement | carries a structure in which every load-carrying part is | has a structure that still needs re-analysis (the lower bushings exceed their limit; crank, root foam and limit speed are unproven and rods are likely below target). Not every part is | REWORD | C15 |
| 407 | Build-readiness statement | 2.937 as the design value and 2.642 | 2.853 as the design value and 2.567, conditional | REPLACE | C03 |
| 408 | Build-readiness statement | both above the official 2.5 | the central value is above 2.5. The low edge is above 2.5 only under the stated conditions | REWORD | C05 |
| 409 | Build-readiness statement | the fallback plans show that a path exists | the fallbacks do not meet every team rule at the low edge | REWORD | C06 |
| 410 | Open items, motor, percentage | 62 % of the | 72.4 % of the | REPLACE | C01 |
| 411 | Fallback rung 2, T/W | 2.52 | 2.470 at the low edge (2.746 central) | REPLACE | C06 |
| 412 | Open items, crank, other values | 2.47 at 0.25 mm | delete: no output supports it | DELETE | C08 |
| 413 | Open items, crank arm | 4.2 | re-run: the printed value is a whole-part percentile | WITHDRAW | C08 |
| 414 | Readiness, cost | prototype Rs 85,239 | prototype Rs 85,408 (after re-checking prices) | PROVISIONAL | M07 |

### Page 40

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 415 | Open items, steering | ±1.14° RSS | at least ±1.16° RSS | PROVISIONAL | M04 |
| 416 | Open items, T/W target | 2.642 vs the 2.75 team target (3.9 % short) | 2.567 vs 2.75 (6.7 % short) | REPLACE | C03 |
| 417 | Open items, T/W official | official 2.5 predicted met (+5.6 %) | official 2.5 at the low edge met only conditionally (+2.6 %); not met with ballast (−4.9 %) | REWORD | C05 |
| 418 | Open items, pre-set | 12.4 mm static pre-set predicted for 14 mm | about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9), predicted for 14 mm | PROVISIONAL | C12 |
| 419 | Open items, masses | #5200 mass not published | #5200: 11 g published by Pololu | REPLACE | H16 |
| 420 | Top risks, heading | 34 risks | 44 risks | REPLACE | H15 |
| 421 | Top risks, missing row | (not in the report) | insert R39, offset runaway (5×5 = 25 -> 8), in second place and drop R24 | ADD | H15 |
| 422 | Risk R2 | 343 W | 403.2 W shaft central (501 W high edge) | REPLACE | C01 |
| 423 | Risk R2 | 13 695 rpm | 13 640 rpm | REPLACE | H10 |
| 424 | Risk R1 | margin 3.3 g | headroom −11.5 g to 2.625 (+14.0 g to 2.5; −27.1 g with ballast) | REPLACE | C03 |
| 425 | Risk R4 | cycle-converged (+0.04 | thrust converged; power and direction are not | REWORD | H06 |
| 426 | Risk R4 | results 14 Nov | 1880 rpm done; grid study pending | REWORD | H09 |
| 427 | Risk R27 | no published mass | mass published: 11 g | REPLACE | H16 |
| 428 | Risk R15 | FOS 6.7 vs 300 MPa | re-run with the overhang load (estimate 5.0–5.2) | WITHDRAW | H03 |
| 429 | Risk R15 | Closed-A for the bosses | Open | REPLACE | H03 |
| 430 | Risk R17 | 268–426 W shaft | 315–501 W shaft | REPLACE | C01 |
| 431 | Test BT-2 | (hard 513 g | (hard limit: 508.4 g for 2.625 or 533.9 g for 2.5; state which) | REPLACE | H22 |
| 432 | Risk and test tables | … | print every cell in full, including pass criteria | REWORD | M10 |
| 433 | Risk R1, values | 505.1 g … T/W 2.937 | 519.9 g, T/W 2.853 central | REPLACE | C03 |
| 434 | Risk R1, low edge | 2.642 | 2.567 (2.379 with ballast) | REPLACE | C03 |
| 435 | Risk R4, power | 178.8 | 210.0 | REPLACE | C01 |
| 436 | Risk R2, high edge | 426 W at | 501 W at | REPLACE | C01 |
| 437 | Test BT-2, goal | 505.1 g | reset after the mass budget is corrected | REWORD | C03 |

### Page 41

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 438 | Gate B | pitch within ±1° | pitch within ±0.5°, as on page 34 | REPLACE | H22 |
| 439 | Gate B | 505.1 g goal, ≤ 508.4 g hard | reset after the mass budget is corrected | REWORD | C03 |
| 440 | Gate B | balance ≤ G6.3 | keep G6.3, but it cannot pass until the crank pins are equalised | REWORD | H01 |
| 441 | Gate S | blades at e = 0 (no pitch) | use a lock fixture: zero offset gives +5.4° of pitch and the slot starts at 10 mm | REPLACE | H22 |
| 442 | Gate S | 14.0–14.5 mm | re-derive from the corrected load and current limits | WITHDRAW | C12 |
| 443 | Gate A | k_P calibrated against the CFD 2D values | use 210.0 W as the 2D power reference | REWORD | C01 |
| 444 | Gate A, trim | −0.7° | delete the internal code token and stale value | DELETE | H22 |
| 445 | Next phase | 2750 rpm proof run | delete until vibration, limit speed, spar, belt and current are re-checked | DELETE | H22 |
| 446 | Next phase | passing the 2P crossing | delete: at 2750 rpm 4P (183 Hz) is near the modelled frame mode, and the safe crossing speeds are unknown until the modal model is corrected | DELETE | H22 |
| 447 | Figure 22 caption | 331.8 × 312.5 × 465.6 | 331.8 × 331.9 × 465.6 running | REPLACE | H24 |

### Page 42

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 448 | Figure 23 caption | sheets 02–05, 07 and 08 are in the drawing set | sheets 02–05 and 07 are in the drawing set (08 is Figure 24) | REPLACE | L01 |
| 449 | Figures 23 and 24 | (figure) drawings without spacer, shoulders or pin clamp | redraw after the CAD fix | FIGURE | H19 |

### Page 43

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 450 | Figure 25, parts list | (figure) 505.1 g; old part masses; missing spacer, epoxy and ballast | regenerate from the corrected CAD and BOM | FIGURE | C03 |
| 451 | Reference 4, use | end-plate FM | state: 0.54 is NACA 0020 without plates and 0.72 is NACA 0015 with thick stationary plates | REWORD | M09 |
| 452 | References | (not in the report) | cite references 1, 3, 6, 7 and 9–21 where they are used; add Celik 2008, material data and the fallback motor | ADD | M09 |

### Page 44

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 453 | Reference 5, title | Effects of end faces | Investigation of the effects of end faces design on parameters of cycloidal rotor | REPLACE | M09 |
| 454 | Reference 5, use | design … band k_T 0.90–1.00 | assumed band 0.90–1.00, narrowed from the earlier 0.85. The source is unvalidated CFD | REWORD | H12 |
| 455 | Reference 6, use | validation … benchmark | inflow approach only; the benchmark was not run | REWORD | H05 |
| 456 | Reference 12, use | 0.255 N·m | 0.298 N·m | REPLACE | C01 |
| 457 | Reference 12, use | 0.317 N·m high-power edge | 0.369 N·m high-power edge | REPLACE | C01 |
| 458 | Reference 12, use | 13 … 695 rpm | 13 640 rpm | REPLACE | H10 |
| 459 | Reference 14, use | scaled from the | published by Pololu: 1.0 kg·cm | REPLACE | H16 |
| 460 | Reference 14, use | 2.1× margin | at most 1.09× margin | REPLACE | C02 |
| 461 | Reference 15, use | belt SF 1.96 | belt SF 1.68 | REPLACE | C01 |
| 462 | Reference 15, use | 1.57 | 1.35 | REPLACE | C01 |
| 463 | Reference 16, use | L10 10 050 h | L10 about 3 900 h, s0 about 4.8 | PROVISIONAL | C12 |
| 464 | Reference 16, link | igus.eu | add the SKF 61804-2RS1 product page | ADD | M09 |
| 465 | Reference 14, torque | 0.94 kg·cm | 1.0 kg·cm | REPLACE | H16 |
| 466 | Reference 15, speed | 13 695 rpm | 13 640 rpm | REPLACE | H10 |

### Page 45

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 467 | Reference 21, title | curvature effects on Darrieus turbines | The effects of flow curvature on the aerodynamics of Darrieus wind turbines | REPLACE | M09 |
| 468 | Tools, AutoCAD | mass 505.1 g from the solids | CAD subtotal 505.1 g; specified items are missing | REWORD | C03 |
| 469 | Tools, AutoCAD | no collisions in any sweep | no collisions among the swept pairs | REWORD | H21 |
| 470 | Tools, OpenFOAM | Per-turn convergence < 1 % | thrust converged in production. E15 still changed 1.5 % per turn | REWORD | H06 |
| 471 | Tools, OpenFOAM | agreement with the calibrated model | thrust comparison with a tuned low-order model | REWORD | H04 |
| 472 | Tools, Python | 44 passed (12 | 73 passed (give the date of the last run; 22 Nov in this audit) | REPLACE | M08 |
| 473 | Tools, Claude | every report number is traced to its source file | state the checks team members actually did, with name and date | REWORD | H13 |
| 474 | Tools, row to add | (not in the report) | ChatGPT: external review that shaped the revisions; state the team's verification of it | ADD | H13 |
| 475 | Declaration | have been reviewed | keep only after the team has done and recorded the six checks and these corrections | REWORD | H13 |
| 476 | Tools, AutoCAD, solver | independent Python solver | second Python implementation | REWORD | M12 |

### Page 46

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 477 | Signature block | signature of the team leader | signature and date, after the corrections | ADD | M10 |

### Page 47

No change needed.

### Page 48

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 478 | Appendix A | All proof-of-concept evidence is supplied as one folder | true only after the package is built and passes its self-test. Today it does not exist | REWORD | H14 |
| 479 | Appendix A | 44 automated tests | 73 automated tests | REPLACE | M08 |
| 480 | Glossary, LOM-1 | within ±5 % of two measured rotors | tuned on two rotors (+2.7 to −17.8 %) | REPLACE | H05 |
| 481 | Appendix C, introduction | All light checks are re-run by one script | one script runs 19 consistency checks. Its other steps are only logged | REWORD | H14 |
| 482 | Appendix C, introduction | last on 12 Nov 2026 | the date of a re-run after the final rebuild | REPLACE | H14 |
| 483 | F1, command | optimise_v21_1.py | add --as-built. '--final' alone overwrites the design with 2490 rpm / 501.4 g | REWORD | H14 |
| 484 | F2 | 343.4 W central (268–426 W) | 403.2 W central (315–501 W) | REPLACE | C01 |
| 485 | F2 | 1.322 / 1.640 | 1.553 / 1.926 | REPLACE | C01 |
| 486 | F2 | electrical … 451.8 W | electrical 530.5 W | REPLACE | C01 |
| 487 | F2, re-run cell | 268.9 / 343.3 / 426.0 W | regenerate: 315.8 / 403.1 / 500.2 W, quoted 315 / 403.2 / 501 | REPLACE | C01 |
| 488 | 10 N speed | 1976 | keep the range and label it model-dependent (up to about 2228 rpm with the other offset sensitivity) | REWORD | M12 |

### Page 49

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 489 | F3 | Mass 505.1 g | Mass 519.9 g (561.0 g with ballast) | REPLACE | C03 |
| 490 | F3 | 2.937 central / 2.642 low edge | 2.853 / 2.567 (2.644 / 2.379 with ballast) | REPLACE | C03 |
| 491 | F3 | 3.3 g of headroom | −11.5 g to 2.625; +14.0 g to 2.5 | REPLACE | C03 |
| 492 | F3 | fails if any … report file quotes another T/W | delete: the checker does not do this | DELETE | H14 |
| 493 | F4 | Rs 85,239, small batch | Rs 85,408; small batch Rs 46,969 (after re-checking prices) | PROVISIONAL | M07 |
| 494 | F5 | 25.51 A central | 29.95 A central (72.4 %) | REPLACE | C01 |
| 495 | F5 | 31.41 A | 36.87 A (89.1 %) | REPLACE | C01 |
| 496 | F5 | throttle 81.6 | throttle 93–96 % at end of pack, over the 85 % limit (88–91 % at nominal, 78–80 % on a full pack) | PROVISIONAL | C13 |
| 497 | F6 | SF 1.97 / 1.59 | SF 1.68 / 1.35 | REPLACE | C01 |
| 498 | F7 | Spider bosses closed | spider bosses open: re-run with the overhang load | WITHDRAW | H03 |
| 499 | F8 | Vibration margin 10.2 % | withdrawn | WITHDRAW | C07 |
| 500 | F8 | 92.0 Hz | delete: not a valid eigenvalue | DELETE | C07 |
| 501 | F8 | 2980 rpm | not established: about 2390–2960 rpm at +25 % compliance, depending on load and pre-set, against a 2728 rpm target | WITHDRAW | C12 |
| 502 | F8 | 3346 rpm nominal | not established: re-run (about 2670–3070 rpm in the screening range) | WITHDRAW | C12 |
| 503 | F8 | pre-set 12.42 mm | pre-set about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9) | PROVISIONAL | C12 |
| 504 | F9 | L10 10 050 h | L10 about 3 900 h | PROVISIONAL | C12 |
| 505 | F9 | 3.06 / 4.90 | about 2.1 / 3.4 | PROVISIONAL | C12 |
| 506 | F11, F16, F17 | (not in the report) | restore the three deleted rows verbatim, with their 'not yet' status | ADD | C14 |
| 507 | F12 | Running, results 14 Nov | 1880 rpm done (8.66 N, 115.1 W); grid study running | REPLACE | H09 |
| 508 | F13, spar | 2.28 vs 150 | 2.27 vs 150 | REPLACE | M01 |
| 509 | F13, spar fatigue | Goodman 5.05 | Goodman 2.52 | REPLACE | H02 |
| 510 | F13, crank | 1.63 (singular | not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |
| 511 | F13, crank pin | crank pin 2.95 | crank pin not established (2.95 without and 2.32 with the chamfer, load sign reversed): re-run | WITHDRAW | C08 |
| 512 | F13, rods | Euler 2.96 | Euler about 1.3–2.5 with pinned ends (depends on load and end fixity): likely below the 2.0 target, re-check | PROVISIONAL | C09 |
| 513 | F13, insert | 1.86 | re-run (estimate 1.3 or lower) | WITHDRAW | H03 |
| 514 | F3, geometric split | geometric 476.6 | 342.1 g volume × density + 134.5 g catalogue | REPLACE | M12 |
| 515 | F3, re-run cell | 0.5051 × 9.80665) = 2.937 | regenerate with the corrected mass | REPLACE | C03 |
| 516 | F3, re-run cell, low edge | 2.642 | regenerate: 2.567 | REPLACE | C03 |
| 517 | F4, re-run cell | 85,239 / 47,538 | regenerate after the price corrections | PROVISIONAL | M07 |
| 518 | F5, re-run cell | 25.51 A (61.6 %) | regenerate: 29.95 A (72.4 %) | REPLACE | C01 |
| 519 | F8, re-run cell | 10.2 % | withdraw | WITHDRAW | C07 |
| 520 | F10 | 0 collisions | 0 collisions among the swept pairs | REWORD | H21 |
| 521 | F10, pre-set | 12.4 mm pre-set | repeat the sweep at the corrected pre-set | REWORD | C12 |
| 522 | F13, crank arm | 4.2 | re-run | WITHDRAW | C08 |
| 523 | F13, crank, 0.25 mm | 2.47 | delete: no output supports it | DELETE | C08 |
| 524 | F13, skin | skin 3.75 | skin: re-run (estimate 3.29) | WITHDRAW | H03 |
| 525 | F13, rods geometry | 1.5 mm wall | flat 6 × 1.5 mm strip | REPLACE | H19 |
| 526 | F13, struts | 2.25 | re-run | WITHDRAW | H03 |
| 527 | F13, re-run cell, spar | 2.28 | regenerate: 2.27 | REPLACE | M01 |
| 528 | F13, re-run cell, fatigue | 5.05; | regenerate: 2.52 | REPLACE | H02 |
| 529 | F13, re-run cell, crank | 1.63, coupon | regenerate after re-run: not established: the FEA gives 1.63 without and 1.22 with the drawn chamfer, both single points at a singular corner with the load sign reversed. Disclose both and re-run | WITHDRAW | C08 |

### Page 50

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 530 | F14 | 0.165 N·m | at least 0.346 N·m (0.571 as drawn) | REPLACE | C02 |
| 531 | F14 | 0.436 | at least 0.92 (1.52 as drawn) | REPLACE | C02 |
| 532 | F14 | 2.16× | at most 1.09× | REPLACE | C02 |
| 533 | F14 | drop-in for the #5198 | delete | DELETE | L01 |
| 534 | F15 | closed by … design | open: rotation sense, thread locking and the real shaft size | REWORD | H18 |
| 535 | A1 | 101.9 W, FM 0.66 | 112.8 W, FM 0.59 | REPLACE | C01 |
| 536 | A2 | 9.59 N, 140 W, FM 0.58 | 9.59 N, 151.5 W, FM 0.54 | REPLACE | C01 |
| 537 | A2 | +0.6 %/rev | +1.5 %/rev | REPLACE | H06 |
| 538 | A3 | 9.49 N, 159 W, FM 0.51 | 9.49 N, 169.6 W, FM 0.47 | REPLACE | C01 |
| 539 | A3 | rejected (stall) | rejected (rod length also changed; stall not shown) | REWORD | H08 |
| 540 | A4 | Independent model | tuned low-order model; aerodynamic power 137–178 W against the CFD's 112.8 W | REWORD | H04 |
| 541 | A5, A6, A6b | Superseded | mark their powers invalid (pitching work omitted) or delete these history rows | REWORD | M06 |
| 542 | A6b | gives 219 W | gave 209 W at that point (245 W with corrected power) | REPLACE | M06 |
| 543 | A7 | Stage 1 re-evaluated | keep. No error found | REWORD | M05 |
| 544 | F14, re-run cell | 0.165 / (4.533 × 0.85) | regenerate with the corrected torque | REPLACE | C02 |
| 545 | F14, limits | 5.7× | at most 2.7× | REPLACE | C02 |
| 546 | F14, rating | 0.944 | 1.0 (published) | REPLACE | H16 |
| 547 | F14, rating in claim | (0.94 kg·cm) | (1.0 kg·cm) | REPLACE | H16 |
| 548 | F14, margin in claim | 2.1× | at most 1.09× | REPLACE | C02 |
| 549 | F15, pulley | threaded 16T | threaded 16T with positive locking | REWORD | H18 |
| 550 | A1, re-run cell | 101.9 W, FM 0.657 | 112.8 W, FM 0.594 | REPLACE | C01 |
| 551 | A6b, figure of merit | FM rotor 0.50 | FM rotor 0.42 (history) | REPLACE | C01 |
| 552 | F14, margin, re-run cell | quoted 2.1× | regenerate: at most 1.09× | REPLACE | C02 |

### Page 51

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 553 | A8 | 178.8 W, FM 0.72 | 210.0 W, FM 0.615 | REPLACE | C01 |
| 554 | A8 | last-cycle change +0.6 % | last-cycle change below 0.1 % (thrust), +0.5 % (power) | REPLACE | H06 |
| 555 | A8 | 3.25–3.29 N each | 3.30–3.35 N each | REPLACE | H06 |
| 556 | A8 | running, results 14 | 1880 rpm done; grid study running | REWORD | H09 |
| 557 | M2, M4 | 474.7 g | 468.4 g in the cited file, or delete the history rows | REPLACE | M06 |
| 558 | K7 | 31.6 N mean | state the current load set: about 46 N mean at 2480 rpm | PROVISIONAL | C12 |
| 559 | K8 | Turntable peak torque 0.165 N·m | at least 0.346 N·m (0.571 as drawn); mean about 0.15 N·m | REPLACE | C02 |
| 560 | S1 | 20.9 MPa (mesh artefact | true core maximum 1.16 MPa, at the model's support (local FOS 0.54, not mesh-converged). The 20.9 MPa was a parser bug: re-run | WITHDRAW | C10 |
| 561 | A8, near-wall comparison | within 5 % / 2 % | delete | DELETE | H07 |
| 562 | K7, speed-scaled values | 2490 rpm | quote the current load set at 2480 rpm | REWORD | C12 |
| 563 | K8, gearmotor demand | 0.436 kg·cm | at least 0.92 kg·cm | REPLACE | C02 |
| 564 | K8, margin | 2.1× | at most 1.09× | REPLACE | C02 |
| 565 | S1, twist | 0.58° | label as the v19 value at 2290 rpm | REWORD | M03 |
| 566 | K2 | 12.4 mm pre-set | repeat at the corrected pre-set (about 11.5–12.1 mm (provisional; may need more adjuster range than 12.0–12.9)) | REWORD | C12 |

### Page 52

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 567 | S2, S8–S10 | Yes: | 'not re-run': post_final.py does not run from the repository | REPLACE | H14 |
| 568 | S5 | (Goodman 1.6) | method run with the load sign reversed | REWORD | C08 |
| 569 | S7 | SF 28 | SF about 12.7 at the plate modulus | PROVISIONAL | C09 |
| 570 | S9 | 1P margin | delete: invalid eigenvalues | DELETE | C07 |
| 571 | C1 | 0 collisions in every sweep | 0 collisions among the swept pairs; 20 static overlaps | REWORD | H21 |
| 572 | C2 | v20 72 | v20 73 | REPLACE | M06 |
| 573 | S7, final value | 1.5 mm wall: Euler 2.96 | flat strip: Euler about 1.3–2.5 with pinned ends (depends on load and end fixity): likely below the 2.0 target, re-check | PROVISIONAL | C09 |

### Page 53

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 574 | T1 | 44 unit tests pass | 73 unit tests pass | REPLACE | M08 |
| 575 | C.8, LOM-1 against measured rotors | Passed (thrust) | calibration, not validation: +2.7 to −17.8 % | REPLACE | H05 |
| 576 | C.8, CFD against LOM-1 | 8.40 N inside the LOM-1 | thrust inside 8.23–8.99 N at equal density; power 18–37 % below LOM-1 | REPLACE | H04 |
| 577 | C.8, CFD against published data | measured 0.39–0.65 | 0.39–0.65 is URANS; measured 0.54–0.72 [Li] | REPLACE | H05 |
| 578 | C.8, CFD against published data | k_P 1.0–1.4 | k_P 1.15–1.55 | REPLACE | H12 |
| 579 | C.8, CFD numerics | +0.2 / +0.6 / | +0.2 / +1.5 / +0.8 % | REPLACE | H06 |
| 580 | C.8, CFD numerics | equal within ±5 % | spread −11 to +8 % in the screening runs | REPLACE | H06 |
| 581 | C.8, CFD production | last two full … +0.04 % | thrust below 0.1 %; power +0.5 % per turn | REPLACE | H06 |
| 582 | C.8, CFD production | 3.25–3.29 N mean | 3.30–3.35 N mean | REPLACE | H06 |
| 583 | C.8, CFD production | Wall-resolved vs wall-function | delete | DELETE | H07 |
| 584 | T1, re-run cell | 44 passed | 73 passed | REPLACE | M08 |
| 585 | C.8, CFD numerics, status | 14 Nov | 1880 rpm done; grid study running | REWORD | H09 |
| 586 | C.8, CFD against LOM-1, label | independent | second model, tuned (not independent evidence) | REWORD | H05 |

### Page 54

| # | Where | Previous | Corrected | Action | Cause |
|---|---|---|---|---|---|
| 587 | C.8, FEA meshes | 60 758 | give the final-run meshes | REPLACE | M03 |
| 588 | C.8, collision sweeps | Interference check of all | check of selected moving pairs; 20 static overlaps found | REWORD | H21 |
| 589 | C.8, mass bookkeeping | 505.05 vs 505.1 g | sums agree, but specified epoxy, spacer and ballast are missing from both | REWORD | C03 |
| 590 | C.8, mass history | 474.66 vs 474.7 g | 468.43 vs 468.4 g | REPLACE | M06 |
| 591 | C.8, collision sweeps, result | 0 collisions on the final | 0 collisions among the swept pairs on the final | REWORD | H21 |

## 7. Checked, no error found

The re-check reproduced the raw thrust, kinematics, mass and BOM sums, risk products and tests. The other items were checked by the auditors.

- Raw CFD thrust and force components of all five cases, span and moment scaling, and the prescribed blade motion.
- Central thrust arithmetic at 2480 rpm (14.55 N) and the band arithmetic (13.09-16.10 N).
- Four-bar kinematics: pitch range, harmonics, closure, and agreement with the CAD and CFD motion.
- CAD mass arithmetic (505.05 g, 83 solids) and both BOM column totals (Rs 85,239 / 47,538).
- Gates belt rating, gear geometry, SKF catalogue ratings and Stage 1 re-evaluation arithmetic.
- The L x S products of all 44 risks, and 73 of 73 automated tests passing (54 + 19 new).
- All 21 references exist (auditor check; some titles, links and uses are wrong).

## 8. Not verified

- No CFD or CalculiX case was re-run. Corrected structural values marked PROVISIONAL are screening estimates.
- The true 2D-to-3D factors, the 3D pitching moment and the absolute thrust and power need 3D CFD or the thrust stand.
- Grid and time-step uncertainty: those runs are not finished.
- Nothing was weighed. Blade lay-up, inserts, wiring and adhesive beyond the specified amounts are estimates.
- Throttle and motor heating are inferred from the maker's propeller bench table. BT-11 must measure them.
- Supplier prices and lead times, the official challenge page, and the full text of reference 5 were not confirmed.
- Team checks done outside these files cannot be seen.
- Findings marked '1 auditor, not re-checked' or '2+ auditors, not re-checked' were not reproduced in the re-check. Where a cause groups many findings, the re-check covers its main claim, not every member.
- The script fix does not regenerate summary_v18.json, design_point.json, the figures or the report. They still hold the old power.

## 9. Proof files

- `CycloProp_Stage2_Change_List.xlsx`: the same list with a status column, all auditor findings and the coverage ledger.
- `evidence/coordinator/`: the re-check scripts and their output (`outputs.txt`).
- `evidence/script_fix.diff` and `backup_before_fix/`: the script change and the originals.
- `evidence/auditors/NN/`: each auditor's findings, checked-quantity ledger and notes.

These are internal working files. Do not put them in the submission package.

| Auditor | Area | Findings | Quantities checked |
|---|---|---|---|
| 01 | CFD | 30 | 308 |
| 02 | Aerodynamics and design point | 29 | 253 |
| 03 | Kinematics and vectoring | 44 | 378 |
| 04 | Component FEA | 54 | 196 |
| 05 | Rotor dynamics, frame, bearings | 31 | 159 |
| 06 | Powertrain and electronics | 29 | 237 |
| 07 | CAD and mass | 30 | 302 |
| 08 | BOM, DFMA, risks, tests | 60 | 397 |
| 09 | Page-by-page report check | 74 | 798 |
| 10 | Code, reproducibility, references | 47 | 323 |
