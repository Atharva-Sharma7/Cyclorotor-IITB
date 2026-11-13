# Task: correct the CycloProp CAD model (v16 → v17) in AutoCAD

You are working in the Techfest project folder (`C:\Users\athar\OneDrive\Desktop\Techfest`) on our entry for the IIT Bombay PUSHPAK "CycloProp" Grand Challenge. Stage 2 (detailed design) is due **2 December 2026**. The CAD model is a standalone AutoLISP/ActiveX file, `cyclorotor_v16.lsp`, built in **AutoCAD Mechanical 2027** through the project's AutoCAD MCP server (`mcp__autocad__*` tools: `autocad_status`, `autocad_new_drawing`, `autocad_load_lisp`, `autocad_eval_lisp`, `autocad_screenshot`, `autocad_save`).

Your job is a **correction pass**: fix the defects listed below, carry already-decided analysis results into the CAD, re-verify everything, and document it. It is not a redesign. Where something needs an engineering decision that is not written down here, report it and leave it for the team.

## Read first
1. `docs/research/README.md`: project index and conventions (origin tags [CALC]/[CFD]/[FT]…; never overwrite findings, add dated notes).
2. `docs/research/cad_v16_report.md`: current architecture, verification method, and the lessons in §8.
3. `docs/research/FEA_report_v16.md`: especially §8 (joint checks, eccentric pin) and §9 (crank).
4. `docs/research/CFD_results_v16.md` §4 and §4a, and risks R7, R10 and R11 in `docs/research/design_recommendation.md`.
5. `cyclorotor_v16.lsp`, all of it.

## Ground rules
- **Do not modify `cyclorotor_v16.lsp` or anything in `cad/` named v16.** Copy the LISP to `cyclorotor_v17.lsp` and work there. Rename the prefixes consistently (`c16:` → `c17:`, `C16_` → `C17_`, `*c16-` → `*c17-`, layer `C16_MODEL` → `C17_MODEL`, commands `CY16*` → `CY17*`) so both files can be loaded without clashing.
- Build in a **new drawing** (`autocad_new_drawing`). Never edit or overwrite `cad/cyclorotor_v16.dwg`.
- AutoCAD lessons already paid for (see `cad_v16_report.md` §8). Interactive commands (STEPOUT, PNGOUT, SAVEAS, -VIEW…) go only through `(command ...)` inside AutoLISP, followed by a check that `CMDACTIVE` is 0. Never send them as raw command strings, because a prompt left open blocks COM for every later call. Force `UCS World` before building.
- If `autocad_status` says AutoCAD is not running, or a call times out, stop and tell me. Don't work around it.
- Every number you report carries an origin tag. Don't present hand calculations as FEA results.

## Corrections to make

### 1. Load-blocking bug: two parameters are only defined inside a comment (must fix)
Line 48 of v16 reads:
```
C16_SIDE_GAP 10.0  C16_PLATE_T 6.0   ; FEA: CFRP sandwich 0.5/5/0.5 (Rohacell core)  C16_CART_RO 14.5  C16_CART_L 25.0
```
`C16_CART_RO` and `C16_CART_L` are therefore **never assigned**, yet the build uses them on lines 231, 233, 263, 264 and 269. In a fresh AutoCAD session `(c16:build 0.0)` fails. The saved v16 DWG only worked because the values were still in memory from an earlier load. Fix: move them onto a real `setq` line (14.5 = cartridge for 6802 bearings, OD 29; 25.0 = cartridge length). Then **audit every `C17_` symbol the code reads and confirm each one is assigned somewhere**: write a small LISP check that lists any nil parameter before building, and run it.

### 2. Eccentric pin overstressed: risk R10 (must fix)
`C16_EPIN_R 2.0` is a Ø4 steel pin cantilevered about 18 mm from the turntable. It carries a ≈ 60 N resultant that rotates with the rotor, so it is fully reversed: σ = 32M/(πd³) with M = 60 × 18 = 1080 N·mm gives **≈ 172 MPa** at Ø4 [CALC; FEA_report §8].
- Change to **Ø5** (`EPIN_R 2.5` → ≈ 88 MPa, about half) [CALC]. The rod-eye bores already follow `EPIN_R + 0.1` (line 226), so check that the rod eye (`C16_EYE_R 4.5`) still leaves enough wall: re-do the eye bearing / net-tension check in FEA_report §8 with the new bore and report it.
- The FEA report also mentions supporting the pin top with a bridge. Assess it, but expect a bridge to collide with the rods, which sweep all the way round the pin. If it collides, record that and keep the Ø5 cantilever pin (hardened dowel, BOM note).

### 3. Stale text and data (fix)
- Comments still say "two 6800 bearings" (header line 10, line 258) and "press fit on 10 mm shaft" (line 338). The model now uses **6802 (15 × 24 × 5)** main bearings on a **15 × 13** shaft. Correct the comments.
- `cad/cyclorotor_v16_mass_breakdown.csv` is stale: it shows 436.7 g and `MainBearing_6800`, while the current model reports 457.3 g. Generate a fresh `cad/cyclorotor_v17_mass_breakdown.csv` from `c17:mass`. Leave the v16 CSV untouched, but note in the v17 report that it is stale.

### 4. Belt drive made explicit (parameterise only, no selection)
CFD moved the rated speed for 12 N to ≈ 2290 rpm (e = 14) or ≈ 2135 rpm (e = 15). The belt is hard-coded as pulley radii (`C16_PUL_R 19.1`, `C16_MPUL_R 5.1` = GT2 60T/16T). Replace these with tooth-count parameters (`C17_PUL_TEETH 60`, `C17_MPUL_TEETH 16`, pitch 2 mm, pitch radius = teeth × 2 / 2π) that reproduce today's geometry exactly. Report the motor speed each option needs (rotor rpm × ratio). **Do not choose a motor or change the ratio.** That is open risk R2.

### 5. Eccentricity range: check and report, don't redesign
The design notes claim a slotted eccentric adjustable over 12–16 mm, but v16 models a single pin at `C16_ECC 14` with fixed rods (115.08 mm). CFD used a different rod length for each eccentricity (14 → 115.08, 15 → 114.65, 16 → 114.30). With the rods fixed at 115.08 mm, run `c17:pitch-range` at e = 12, 13, 14, 15 and 16 and report max/min pitch for each, plus a full collision sweep at e = 12 and e = 16. Restore e = 14 afterwards. **Do not change the linkage**: whether to use e = 14 or 15 is the team's decision.

## Explicitly out of scope (report, don't change)
- **4P vibration margin.** At 2135–2290 rpm, blade-passing (4P) sits only ≈ 3.5–5 % from a rotor mode near 146–152 Hz (`CFD_results_v16.md` §4a, `campbell_v16.csv`). Fixing it needs the mode shape from FEA first. If any change you make plausibly affects rotor stiffness or mass, say so.
- Crank downsizing (10 × 4 → 8 × 3): FEA says it is possible, but it conflicts with the mechanical research and must be reconciled first.
- Motor, ESC or servo selection; the 3-blade variant; any change to the e = 14 linkage.

## Verification (all must pass before you call it done)
Run these in a fresh drawing after loading `cyclorotor_v17.lsp`:
1. The nil-parameter check from item 1 reports nothing.
2. `(c17:build 0.0)` succeeds. Report the solid count; v16 had 51.
3. `(c17:pitch-range)` = **(45.70 −27.13)** at e = 14, unchanged from v16.
4. `(c17:check 5.0)` returns **no collisions** at eccentric angle 0°. Run a 15° sweep at eccentric angles 90°, 180° and 270° (set `C17_ECC_ANG`, rebuild, check). Return the eccentric angle to 0° afterwards.
5. `(c17:mass)`: module total and rotating mass. The Ø5 pin should add about 1.7 g [CALC], so expect about 459 g. Explain any other change. Report T/W at 12 N = 12 / (m × 9.80665).
6. `(c17:bbox)`.

## Deliverables
- `cyclorotor_v17.lsp` (v16 untouched).
- `cad/cyclorotor_v17.dwg`, `.stp` (STEP AP214) and `.SAT` exports, plus `cad/cyclorotor_v17_mass_breakdown.csv`.
- Iso, top and front screenshots in `docs/research/figures/cad/v17_iso.png`, `v17_top.png` and `v17_front.png`.
- `docs/research/cad_v17_report.md`, following the structure of `cad_v16_report.md`: what changed and why (items 1–5), the verification table, mass table and delta vs v16, the item 5 eccentricity table, and open items.
- Dated notes (never overwrite) in `docs/research/research_progress_log.md`, and on R10 in `design_recommendation.md`. Add a row to the README index.

## When you finish, reply with
A short table of every parameter or geometry change (old → new, reason, evidence), the verification results 1–6, the mass and T/W, the item 5 table, and a list of anything you found but did not change. If a check failed or you skipped something, say so plainly.
