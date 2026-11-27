# Stage 2: conflicts between the two report versions

Both reports carry team ID TM-68617291604, so only one can be submitted. Every row below is a place where they give different values or different verdicts for the same thing.

- **F** = Ansys/Fluent version: `Stage2_CycloProp_Report_VAYU_CRAFT_formatted.pdf` (41 pages, 27 Nov 2026)
- **O** = OpenFOAM version: `CycloProp_Stage2_TM-68617291604_VAYU_CRAFT.pdf` (59 pages, 25 Nov 2026)

Severity: **A** changes a headline number or a pass/fail verdict. **B** is a figure a judge could cross-check. **C** is a detail or a presentation issue.

## 1. Design basis

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 1.1 | Design version | CAD V21.1 rev 6 | v21.1 geometry plus the v21.2 change package and 3 audit fixes (2.0 mm rods, equal crank pins, iglidur X), which are not yet drawn | A |
| 1.2 | 22 Nov audit | Not mentioned | Corrections carried through the whole report | A |
| 1.3 | Rated speed | 2480 ± 25 rpm (governor cap) | 2495 ± 10 rpm governed (2485–2505), watchdog 2515 | A |
| 1.4 | Speed used for thrust and T/W | 2480 rpm | 2485 rpm (lowest governed speed); power quoted at 2495 rpm | B |
| 1.5 | Module mass | 505.1 g (CAD solids) | 534.0 g expected build (CAD ledger 518.6 g, −2.04 g audit, +14.5 g build items, +1.92 g rods, +2.95 g pins, −2.02 g balance masses) | A |
| 1.6 | CAD solid count | 83 | 84 | C |
| 1.7 | Motor mass | 76.0 g in CAD (78.6 g with leads) | 78.6 g | C |
| 1.8 | Blade sweep diameter | 304 mm | 284 mm | B |
| 1.9 | Module envelope | 331.8 × 312.5 × 465.6 mm | 331.8 × 331.9 × 465.6 mm running envelope (312.5 is a one-angle snapshot) | C |
| 1.10 | Prototype cost | Rs 85,239 | about Rs 85,400 | C |
| 1.11 | Automated tests | 44 | 73 | C |

## 2. Performance

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 2.1 | Thrust, central (band) | 14.55 N (13.09–16.10) | 14.58 N (13.14–16.11) | B |
| 2.2 | T/W, central / low edge | 2.937 / 2.642 | 2.785 / 2.510 | A |
| 2.3 | Low-edge T/W conditions | None stated | Holds only if: mass ≤ 536.1 g, kT ≥ 0.896, eccentric trimmed, governor ±10 rpm, air ≤ 22.2 °C. About 2.28–2.32 if the grid-only uncertainty is 12–13.5 % | A |
| 2.4 | Team T/W floor 2.625 | Met: mass limit 508.5 g, 3.4 g spare | Not met at the low edge; mass limit 536.1 g, 2.1 g spare | A |
| 2.5 | Shaft power, central (band) | 391 W (308–485) | 411 W (265–586) | A |
| 2.6 | Electrical power, central / high edge | 514 / 638 W | 541 / 771 W | A |
| 2.7 | Blade pitching power | 43.2 W (2D, Fluent, 2480 rpm) | 31.2 W of 210.0 W (2D, OpenFOAM, 2284 rpm) | B |
| 2.8 | 3D figure of merit | about 0.50; "sits among measured cyclorotors" (level check) | 0.42, below the measured range 0.44–0.64, so no validation is claimed | A |
| 2.9 | Speed for 10 N | 1976–2191 rpm | 1977–2190 rpm | C |

## 3. CFD verification

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 3.1 | 446k-cell grid study | "Not completed"; ±5 % / ±8.1 % allowance kept | Done: thrust −0.65 %, power +3.69 % (turns 7–8) | A |
| 3.2 | Numerical uncertainty, power | ±8.1 % | UP 24.2 % (thrust UT 4.86 %) | A |
| 3.3 | Power convergence | Cycle change 0.04 % (OpenFOAM), 0.46 % (Fluent) | Power still rising at the end of the run: +3.9 % from turns 7–8 to 11–12. Force direction drifted about 4° to 9.5° | A |
| 3.4 | Time-step check | Fluent 1° → 0.5°: thrust 0.8 %, power 1.9 % | OpenFOAM half step: +1.66 % / +2.00 % | C (different codes; both can stay) |
| 3.5 | Thrust direction offset | 9–10° in both codes | 9.1° at 2284 rpm, but 4.9° at 1880 rpm (varies with speed) | B |
| 3.6 | Fluent evidence | 8 runs, code check within 0.7 % / 3.4 %, 5 design studies | No Fluent | A: the Fluent results are not on GitHub; the `fluent-2d-cfd` branch has only the setup and says nothing had been run as of 20 Nov |
| 3.7 | Screening cases e15/e16 | Treated as an offset study | Rod length also changed, so not a pure offset effect; not used for design values | B |

## 4. Structure

| # | Part | F | O | Sev |
|---|---|---|---|---|
| 4.1 | Overall verdict | "Every load-carrying part meets its FOS target" | Several parts below target or not established | A |
| 4.2 | Spar fatigue | 5.05 | 2.52 (corrected by the audit) | A |
| 4.3 | Spar static | 2.28 | 2.27; about 1.68 at the bushing section, below the 2.0 target | A |
| 4.4 | Blade root foam | Not mentioned | 0.54 in one coarse layer, not converged | A |
| 4.5 | Blade skin | 3.75 | Not final FEA | B |
| 4.6 | Shaft | 3.06 | About 2.1 (1.73–2.34), marginal | A |
| 4.7 | Bearings L10 / s0 | 10,050 h / 5.01 | About 3,900 h / 4.8 | B |
| 4.8 | Rotor vibration margin | 10.2 % over 2455–2505 rpm | No valid value; model must be rebuilt | A |
| 4.9 | Spider bosses | 3.32 / 2.61 | Not final; arms not checked | A |
| 4.10 | Frame | Plate / pad / strut 11 / 25 / 25 MPa; struts 2.25 | 59 MPa at the motor pad (130 N belt); FOS not computed; strut feet unchecked | A |
| 4.11 | Crank arm / pin-exit edge | ≥ 4.2 / 1.63 | Not established: 1.22 with the drawn chamfer (singular corner, load sign reversed) | A |
| 4.12 | Crank pin | 2.95 | Not established (2.32 with chamfer); pins engage only 2.5 of 4 mm | A |
| 4.13 | Rods | 2.96 buckling | 1.5 mm rod gave 1.32; changed to 2.0 mm, giving 3.13 | A |
| 4.14 | Pivot bushings | iglidur J | iglidur X: 1.12 dry, 2.25 greased | B |
| 4.15 | Eccentric pin | 3.46 | Not final FEA | B |
| 4.16 | Turntable insert | Not given | About 1.3 or lower, under the 1.5 target | A |
| 4.17 | Crank-spar bond | Not mentioned | Not checked | B |
| 4.18 | Eccentric limit speed | 2980 rpm (+9.2 %) | About 2390–2960 rpm against 2756 needed: not established | A |
| 4.19 | Offset pre-set | 12.4 mm | 12.4 mm drawn; audit estimates 11.5–12.1 mm with corrected loads | B |
| 4.20 | FEA load set | Final geometry at 2490 rpm | Linkage loads used superseded masses and left out the aerodynamic pitch moment; one updated load set is the first re-run | A |
| 4.21 | Bearing stiffness | 7.5–15 N/µm, "calibrated" | 7.5 / 15 / 30 N/µm, assumed, not calibrated | B |

## 5. Powertrain and actuation

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 5.1 | Motor current, central / high edge | 28.9 A (70 %) / 35.5 A (86 %) | 30.3 A (73 %) / 42.8 A (103 %); 43.1 A (104 %) at 2505 rpm | A |
| 5.2 | ESC load | 53 % / 65 % | 55 % / 78 %, against 50 % / 70 % rules: not met | A |
| 5.3 | Belt safety factor | 1.74 / 1.40, meets | 1.66 / 1.16, misses 1.4 at the high edge | A |
| 5.4 | Throttle late in the pack | About 83 % | 93–96 %, against an 85 % rule | A |
| 5.5 | Turntable peak torque | 0.163 N·m | 0.353 / 0.418 / 0.563 N·m (uniform blade / skin-and-foam / with friction) | A |
| 5.6 | Actuator margin | 2.1× | 1.07× / 0.90× / 0.67×, against a 2× rule | A |
| 5.7 | 90° steering step | 0.93 s at 102 °/s | ≥ 1.03 s at 79–91 °/s loaded; the 1.0 s target is not met | A |
| 5.8 | Motor fallback | Shroud, then E80 + V3115 (+32.6 g, T/W 2.80 / 2.52) | V3115 package rejected: +40–45 g drops the low-edge T/W below 2.5 | A |
| 5.9 | Gearmotor rating used | 0.944 kg·cm max-efficiency | 1.0 kg·cm max-efficiency | C |
| 5.10 | Motor pulley | M5 in the CAD | Maker lists a 4 mm motor shaft; bore set after measuring the motor | B |

## 6. Manufacturing, assembly and package

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 6.1 | Spar fitting | Slide each spar through both spider bushings | Audit: the spars cannot be slid through both; close the upper spider over them in a jig | A |
| 6.2 | Bearing setting | Preload | End play | B |
| 6.3 | Blade balance | Match blade masses to ±0.02 g, balance point on the pivot | No per-blade ballast; balance the rotor as a whole after the pins are made equal | B |
| 6.4 | Eccentric-pin clamp | Not mentioned | Open design item: the press and bond fit does not allow the trim | A |
| 6.5 | CAD assembly submitted | Yes | Partly (audit fixes and open items not yet modelled) | A |
| 6.6 | Drawings submitted | Yes, 9 sheets | Partly: v21.1 sheets with amber v21.2 notes; tolerances and plate holes still to add | A |
| 6.7 | Structural files submitted | Yes | Partly | B |
| 6.8 | Vehicle mounting holes | Not mentioned | Open design item | B |

## 7. Tools, integrity and format

| # | Item | F | O | Sev |
|---|---|---|---|---|
| 7.1 | AI tools declared | Claude Code only | Claude Code (including running the audit) and ChatGPT (review of an earlier draft) | A: the declarations must match what was used |
| 7.2 | Date of submission | Blank | 25 November 2026 | C |
| 7.3 | Signature / date block | Blank | Date filled | C |
| 7.4 | Appendices | None | A: files, B: glossary, C: evidence matrix, D: figure atlas | C |
| 7.5 | Traceability | Files named per value | Every value from `facts.py`; figures listed in `SOURCES.md` | B |
| 7.6 | Source files on GitHub | Fluent results, `report_figs` and the code comparison docx are not in the repo | v21.2 package, `facts.py`, audit and fix scripts are not in the repo | A for both |

## What needs deciding

1. **Which mass and fix set is current?** 505.1 g at rev 6, or 534.0 g with the v21.2 package and the three audit fixes. Most of sections 2, 4 and 5 follow from this choice.
2. **Does the 22 Nov audit stand?** If it does, the structural and drive tables in the Fluent version have to be brought into line with it.
3. **Do the Fluent results exist as files?** If they do, push them, with the code comparison docx, so the 0.7 % / 3.4 % claim can be traced.
4. **Pick one rated speed** (2480 or 2495 rpm) and re-quote the thrust, power and current at that speed.
5. **Pick one AI-use declaration** covering everything actually used.
