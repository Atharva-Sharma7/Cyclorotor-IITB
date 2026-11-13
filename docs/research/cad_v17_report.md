# CAD v17: Correction Pass on the v16 Flight Module (AutoCAD Mechanical 2027)

Date: 2026-11-08. Supersedes `cad_v16_report.md` as the current module description; v16 files are kept unchanged for history.
Status: **correction pass, not a redesign.** Load-blocking bug fixed, eccentric pin Ø4 → Ø5 (risk R10), stale text and data corrected, belt drive parameterised, eccentricity range characterised. **51 solids, pitch +45.70° / −27.13°, 0 collisions, module 458.8 g → T/W 2.67 at 12 N.** All six verification checks pass in a fresh drawing on the final file (§4).

## 1. Files
| File | Purpose |
|---|---|
| `cyclorotor_v17.lsp` | Standalone parametric AutoLISP/ActiveX model (copy of v16 with prefixes `c17:` / `C17_` / `*c17-` / layer `C17_MODEL` / commands `CY17*`, so both files load side by side). Commands `CY17`, `CY17ANGLE`, `CY17VECTOR`, `CY17MASS`, `CY17CSV`. Data functions `c17:build`, `c17:mass`, `c17:check`, `c17:pitch-range`, `c17:bbox`; new: `c17:param-check`, `c17:belt`, `c17:eye-check`, `c17:epin`, `c17:ecc-ranges`, `c17:bridge-trial`, `c17:write-mass-csv`, `c17:view`, `c17:pngout`, `c17:stepout`, `c17:satout` |
| `cad/cyclorotor_v17.dwg` | Saved model (rotor 0°, eccentric 0°, e = 14), 51 solids on layer `C17_MODEL`, built in a new drawing |
| `cad/cyclorotor_v17.stp` | **STEP AP214** (`AUTOMOTIVE_DESIGN`), 51 `MANIFOLD_SOLID_BREP`, 961 kB |
| `cad/cyclorotor_v17.SAT` | ACIS solids, 1.05 MB |
| `cad/cyclorotor_v17_mass_breakdown.csv` | Per-part mass and material from `c17:mass` (same layout as the v16 CSV). **`cad/cyclorotor_v16_mass_breakdown.csv` is stale** (436.7 g, `MainBearing_6800`): it predates the FEA-driven changes of `cad_v16_report.md` §9–10 and was left untouched |
| `docs/research/figures/cad/v17_iso.png`, `v17_top.png`, `v17_front.png` | Views (viewport PNGOUT, Realistic visual style) |
| `cyclorotor_v16.lsp`, `cad/cyclorotor_v16.*` | **Unchanged** (SHA-256 of the LISP checked before and after: `7e29d94f…82a4f`) |

## 2. What changed and why (brief items 1–5)

### Item 1: load-blocking bug (fixed)
v16 line 48 put `C16_CART_RO 14.5  C16_CART_L 25.0` after a `;` comment, so the reader never saw them. The build reads both (cartridge ring, shaft length, pulley height, motor pulley height), so in a fresh session the build dies at the bearing cartridge. **Reproduced here:** a new drawing with only v16 loaded has `C16_CART_RO` = nil, `(c16:build 0.0)` returned **nil after creating 1 solid** (the upper side plate). It gives no error message because of a Visual LISP quirk recorded in §8. The saved v16 DWG was fine only because the values were still in memory from an earlier load.

Fix: both parameters are on a real `setq` line (`C17_CART_RO 14.5` = Al cartridge for the 6802 pair, OD 29; `C17_CART_L 25.0`).

Audit: `(c17:param-check)` scans the **source file** (comments and string literals skipped), collects every `C17_*` token the code reads (72 symbols) and returns those that are nil. AutoLISP does not distinguish nil from unbound, so `atoms-family` cannot find such symbols; this was tried first and gave a false pass. Result on v17: **none**. Sensitivity test: with `C17_CART_RO` set to nil the check returns `("C17_CART_RO")`; restored, it returns nil again.

### Item 2: eccentric pin overstressed, risk R10 (fixed: Ø4 → Ø5)
| Quantity | Ø4 (v16) | **Ø5 (v17)** | Origin |
|---|---|---|---|
| Bending stress, M = 60 N × 18 mm = 1080 N·mm, fully reversed | 172 MPa | **88 MPa** | [CALC], σ = 32M/πd³, arm as in `FEA_report_v16.md` §8 |
| Same with the CAD arm (turntable top face to rod-stack centroid = 15 mm; pin top is 26 mm above the face) | 143 MPa | 73 MPa | [CALC], `c17:epin` |
| Pin mass (30 mm long, steel) | 2.96 g | 4.62 g | CAD |
| Hardened dowel endurance limit | ≥ 400 MPa | | `FEA_report_v16.md` §8 [HYP, typical] |

Rod eye at the eccentric end (CFRP strip 6 × 3, eye Ø9, bore now Ø5.2), rod force 46 N worst case [CALC, `c17:eye-check`]:
| | Ø4.2 bore (v16) | **Ø5.2 bore (v17)** | Screening allowable (`FEA_report_v16.md` §2, §8) | SF |
|---|---|---|---|---|
| Wall each side of the bore | 2.4 mm | **1.9 mm** | | |
| Bearing stress F/(d·t) | 3.7 MPa | **2.9 MPa** | 150 MPa (open hole, knocked down) | > 50 |
| Net tension through the eye F/((D−d)·t) | 3.2 MPa | **4.0 MPa** | 150 MPa | > 35 |
| Shear-out F/(2·(R−r)·t) | 3.2 MPa | **4.0 MPa** | 45 MPa (woven S = 90 × 0.5 knock-down) | ≈ 11 |

The eye still leaves enough wall for the loads (all stresses < 5 MPa). Note for the team: the edge-distance ratio e/d = 4.5/5.2 = **0.87** is below the 2–3 normally used for pinned composite joints, so the eye should get a bonded metal or PA-CF eyelet (or `C17_EYE_R` 6) in the build phase. Not changed here (geometry decision).

Bridge support for the pin top (alternative in the FEA report): **assessed in CAD and rejected.** `c17:bridge-trial` adds a Ø4 post on the turntable (r = 21 mm) rising to the pin top plus a 5 mm arm over the pin, both as fixed parts, and runs the 15° collision sweep: **24 of 24 steps collide**, always `Rod_j` vs `Bridge_Post` (each rod sweeps past the post over about 90° of rotor angle); the parts are then deleted. The reason is topological, so no other bridge geometry helps: the pin top (z = −19 mm) is enclosed by the rod band below it (z −39 … −21, rods reach from the pin to r ≈ 138 mm in every direction), the crank pins (r 85–135 mm) in the 4 mm band above the rods, the cranks and spars (r ≥ 80 mm) above z = −17 and the lower spider at z −5 … 0. Nothing stationary can reach the pin top from the turntable or the frame. **Decision: keep the Ø5 cantilever pin as a hardened dowel (BOM note).**

Found but not changed: the pin is embedded only **4 mm in the printed PA-CF turntable**. Reacting 1080 N·mm over 4 mm gives a bearing couple of roughly 400 N on about 10 mm² of projected hole area, ≈ 40 MPa on PA-CF, under fully reversed load [CALC, rough]. That is marginal for a printed polymer and will fret; a pressed steel or Al insert or a local boss (+1–2 g) is recommended. Team decision.

### Item 3: stale text and data (fixed)
- Comments corrected: header ("two 6800 bearings" → "two 6802 bearings (15 × 24 × 5)", shaft "15 × 13"), `c17:build-fixed` comment, `c17:allowed` comment ("press fit on 10 mm shaft" → "15 mm CFRP shaft (6802 bore)").
- `cad/cyclorotor_v17_mass_breakdown.csv` generated by `c17:write-mass-csv` from the final build (§5). The v16 CSV is stale (436.7 g; the final v16 model was 457.3 g) and was left as is.

### Item 4: belt drive made explicit (parameterised only)
`C17_PUL_R 19.1` / `C17_MPUL_R 5.1` replaced by `C17_PUL_TEETH 60`, `C17_MPUL_TEETH 16`, `C17_BELT_PITCH 2.0`, with pitch radius = teeth × pitch / 2π computed in the same `setq`: **19.099 mm** and **5.093 mm** (v16 had rounded 19.1 / 5.1; the pulley masses change by < 0.01 g). Part names follow the tooth counts (`ShaftPulley_GT2_60T`, `MotorPulley_GT2_16T`). `c17:belt` reports [CALC]:
| Quantity | Value |
|---|---|
| Ratio | 60/16 = **3.75** |
| Centre distance (`C17_MOTOR_DIST`) | 75 mm |
| Belt pitch length ≈ 2C + π(R + r) + (R − r)²/C | ≈ 228.6 mm ≈ 114 teeth (nearest stock length to be chosen with the motor) |

Motor shaft speed = rotor rpm × 3.75:
| Rotor case | Rotor rpm | Motor rpm |
|---|---|---|
| LOM-1 design point (`aerodynamic_findings.md`) | 1880 | 7 050 |
| CFD, e = 15 for 12 N (`CFD_results_v16.md` §4a) | ≈ 2135 | ≈ 8 006 |
| CFD, e = 16 for 12 N | ≈ 2150 | ≈ 8 063 |
| CFD, e = 14 for 12 N (recommended in §4) | ≈ 2290 | ≈ 8 588 |

**No motor, ESC or ratio was chosen (risk R2).** For orientation only: 8 000–8 600 rpm at the motor on a 6S pack (22.2 V) corresponds to kV ≈ 400–430 at about 10 % load slip [CALC]; the actual choice must come from the torque/current check in R2.

### Item 5: eccentricity range (checked and reported, linkage unchanged)
Rods fixed at `C17_ROD` = 115.08 mm, eccentric angle 0°, `c17:pitch-range` (blade 1, 1° steps):
| e (mm) | Max pitch | Min pitch | 5° collision sweep | CFD case with its own rod length, for comparison [CFD] |
|---|---|---|---|---|
| 12 | +38.51° | −22.44° | **0 collisions** | — |
| 13 | +41.99° | −24.77° | — | — |
| **14 (as built)** | **+45.70°** | **−27.13°** | **0 collisions** (and 15° sweeps at eccentric 90/180/270°: 0) | B0, L 115.08: +45.7 / −27.1 |
| 15 | +49.72° | −29.51° | — | E15, L 114.65: +47.9 / −30.6 |
| 16 | +54.13° | −31.92° | **0 collisions** | E16, L 114.30: +50.6 / −33.8 |

Reading: with the rods fixed, raising e increases the top pitch faster than the bottom pitch (bias grows: +9.3° mean at e = 14 → +11.1° at e = 16), whereas the CFD cases re-tuned the rod length and kept the schedule nearer symmetric. At e = 16 with fixed rods the top pitch (54°) is past the 50° stall onset seen in CFD E16. So a slotted eccentric only reproduces the CFD schedules if the rod length is adjustable too (threaded rod ends or a second rod length). The linkage closes and clears at every e from 12 to 16. **Whether to use e = 14 or 15 remains the team's decision** (26 W vs 155 rpm, `CFD_results_v16.md` §4a); e = 14 was restored after the study and is what the saved files contain.

## 3. Parameter and geometry changes v16 → v17
| Parameter / item | v16 | v17 | Reason | Evidence |
|---|---|---|---|---|
| `C17_CART_RO`, `C17_CART_L` | in a comment (nil at run time) | **14.5, 25.0 assigned** | fresh-session build failed | §2 item 1, reproduced |
| `C17_EPIN_R` (eccentric pin radius) | 2.0 (Ø4) | **2.5 (Ø5)** | 172 → 88 MPa fully reversed | [CALC], `FEA_report_v16.md` §8 |
| Rod eye bore at the eccentric pin (`EPIN_R + 0.1`) | Ø4.2 | **Ø5.2** (follows automatically) | | eye check above |
| Pulley definition | `PUL_R 19.1`, `MPUL_R 5.1` | **60T / 16T, pitch 2 mm → 19.099 / 5.093** | belt explicit, ratio unchanged | GT2 pitch geometry |
| Pulley part names | `…_60T`, `…_16T` literal | derived from tooth counts | consistency | — |
| Comments (bearings, shaft) | 6800 / 10 mm shaft | 6802 / 15 × 13 shaft | stale | `cad_v16_report.md` §9 |
| Everything else (rotor, linkage e = 14 / rod 115.08 / crank 25, spiders, shaft, plates, standoffs, servo, motor envelope) | | **identical** | correction pass | diff of the two files (renames aside: 10 edited lines + added functions) |

## 4. Verification (fresh drawing, `cyclorotor_v17.lsp` loaded, final file)
| # | Check | Result |
|---|---|---|
| 1 | `(c17:param-check)` nil-parameter audit (72 `C17_*` symbols read by the code) | **none nil** ✓ (detector proven on a nil `C17_CART_RO`) |
| 2 | `(c17:build 0.0)` | **51 solids** ✓ (v16: 51); model-space count 51, no orphans |
| 3 | `(c17:pitch-range)` at e = 14 | **(45.70 −27.13)** ✓ unchanged from v16 |
| 4 | `(c17:check 5.0)` at eccentric 0°: every moving × fixed pair plus blade/spar/crank/pin/rod pairs between blades; then `C17_ECC_ANG` 90°, 180°, 270° rebuilt and swept at 15°; eccentric returned to 0° | **0 collisions** at all four angles ✓; pitch range invariant with eccentric angle |
| 5 | `(c17:mass)` | **458.8 g** module total (geometric 421.8 + purchased 37.0), **rotating 196.2 g**; **T/W at 12 N = 12 / (0.4588 × 9.80665) = 2.67** ✓ (expected ≈ 459 g) |
| 6 | `(c17:bbox)` | (−165.9, −117.0, −90.0) to (165.9, 190.0, 317.0): **331.8 × 307.0 × 407.0 mm** including standoffs, motor and servo (unchanged from the final v16 geometry; the v16 report's 326 × 305 × 394 predates the §9–10 plate changes) |
| extra | `CMDACTIVE` after every scripted command (STEPOUT, ACISOUT, PNGOUT, UCS, ERASE) | 0 ✓ |

Detector integrity: every long-running check returns an explicit `("ok" …)` list; a bare nil would mean the LISP aborted (see §8), so none of the "no collision" results above is a silent failure.

## 5. Mass
Per-part masses in `cad/cyclorotor_v17_mass_breakdown.csv`. The v16 baseline below was **rebuilt in the same session with the v17 code and the three v16 values** (`EPIN_R 2.0`, `PUL_R 19.1`, `MPUL_R 5.1`): it reproduces the v16 report's 457.3 g / 196.3 g exactly, which also confirms that nothing else in the geometry changed.
| Part | v16 (g) | **v17 (g)** | Δ (g) |
|---|---|---|---|
| EccentricPin (steel, 30 mm) | 2.96 | **4.62** | +1.66 |
| Rod × 4 (CFRP, larger eye bore) | 13.42 | **13.28** | −0.14 |
| ShaftPulley_GT2_60T / MotorPulley_GT2_16T | 4.41 / 1.54 | 4.41 / 1.54 | 0.00 (−0.004 from the exact pitch radii) |
| All other parts | 398.95 | 398.95 | 0 |
| **Geometric total** | 420.3 | **421.8** | +1.5 |
| Purchased (ESC 10, wiring 10, fasteners/adhesive 15, belt 2) | 37.0 | 37.0 | 0 |
| **Module total** | **457.3** | **458.8** | **+1.5** |
| Rotating | 196.3 | 196.2 | −0.1 |

Largest items (v17): motor envelope 68.0 (catalogue mass, UNVERIFIED), blades 65.2, spars 38.6, upper side plate 25.1, servo envelope 21.9 (UNVERIFIED), 6802 bearing pair 21.6 (solid steel rings, conservative), main shaft 21.6, lower side plate 21.0.
- **T/W at 12 N = 2.67** (requirement > 2.5); minimum thrust for 2.5 is **11.25 N** [CALC].
- The pin change adds 1.7 g of **stationary** mass on the turntable and changes no rotating part's stiffness, so it does not move the rotor modes of the Campbell analysis (§6, 4P margin).

## 6. Explicitly out of scope: reported, not changed
- **4P vibration margin (R11 / Campbell):** at 2135–2290 rpm the blade-passing excitation sits ≈ 3.5–5 % from the 146–152 Hz rotor mode (`CFD_results_v16.md` §4a). Nothing in v17 changes rotor stiffness or rotating mass (rotating mass 196.3 → 196.2 g from the rod bores), so the margin is as before and still needs the FEA mode shape.
- **Crank 10 × 4 → 8 × 3:** possible per `FEA_report_v16.md` §9 (SF ≥ 7), conflicts with the mechanical research; not touched.
- **Motor, ESC, servo, 3-blade variant, e = 14 linkage:** untouched. Belt data (§2 item 4) is input to R2, not a decision.

## 7. Open items (found during this pass)
1. Eccentric pin embedment: 4 mm in PA-CF, ≈ 40 MPa bearing, fully reversed [CALC, rough] → add a metal insert or boss (item 2).
2. Rod eye e/d = 0.87 → eyelet or larger eye in the build phase (item 2).
3. Slotted eccentric needs rod-length adjustment to reproduce the CFD schedules (item 5).
4. R10 BOM note: Ø5 hardened dowel (e.g. ISO 8734 class), length 30 mm, light press fit in the turntable insert.
5. The v16 mass CSV is stale; use the v17 CSV.
6. Bearing masses are modelled as solid steel rings (conservative); replace by catalogue masses once the part numbers are fixed (carried from v16).

## 8. Lessons recorded (continues `cad_v16_report.md` §8)
- **`atoms-family` cannot audit parameters.** AutoLISP has no unbound-vs-nil distinction and `atoms-family` lists only symbols with a value, so a parameter that is nil never appears. Scan the source text for the symbols the code reads and test `boundp` on each (`c17:source-symbols`, `c17:param-check`).
- **Errors after a `(command …)` call are swallowed inside `vl-catch-all-apply`.** An ActiveX error (`Parameter not optional`, from the nil radius) is reported normally, but if the same function has executed any `(command …)` first (`UCS`, `ERASE`), `vl-catch-all-apply` returns plain nil and the function silently stops. That is why the v16 fresh-session failure showed no message. All MCP evaluations now return tagged lists, so nil means "aborted", never "passed".
- **Export prompt orders on AutoCAD Mechanical 2027 with `FILEDIA` 0 and `CMDDIA` 0:** `STEPOUT` asks only `STEP Filename:` and exports the whole drawing (feeding a selection set first cancels the translation: "Translation Cancelled"); `ACISOUT` is selection → Enter → `Enter SAT file name`; `PNGOUT` is file name → Enter (select objects). Each is run through `(command …)` and followed by `c17:cmd-clean`, which cancels anything left open and returns `CMDACTIVE`.
- Views are set through the ActiveX viewport (`c17:view`), so no `-VIEW` command and no UCS side effects; `c17:init` still forces `UCS World`.
