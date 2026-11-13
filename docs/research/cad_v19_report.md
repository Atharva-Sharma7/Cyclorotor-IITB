# CAD v19: Selected Drivetrain, DFM Items, 50 mm Bearing Span and Mass Cuts (AutoCAD Mechanical 2027)

Date: 2026-11-12. Supersedes `cad_v18_report.md` as the current module description; v18 and older files are unchanged (`cyclorotor_v18.lsp` SHA-256 `ca56b4dc…49d9ac`, same before and after this pass).

**Status: 61 solids, pitch +45.70° / −27.13° at e = 14 (loaded) and +34.25° / −19.43° at e = 10.7 (static pre-set). 0 collisions in every sweep. Module 465.5 g → T/W 2.63 at 12 N.** All checks were run in a fresh AutoCAD drawing on the final file.

## 1. Files
| File | Content |
|---|---|
| `cyclorotor_v19.lsp` | Derived from v18 with prefixes `c19:` / `C19_` / `*c19-`, layer `C19_MODEL` and commands `CY19*`, plus the changes in §2. Parameter-block comments sit on their own lines |
| `cyclorotor_v19_drawings.lsp` | New. A3 drawing generator: `(c19d:all "…/cad/drawings/")`. Uses section views cut from the built solids, ActiveX dimensions and `-PLOT` to `DWG To PDF.pc3` through `(command …)` |
| `cad/cyclorotor_v19.dwg`, `.stp` (AP214, 61 bodies = 61 solids, 1.07 MB), `.SAT` (1.16 MB), `cyclorotor_v19_mass_breakdown.csv` | Exports from the verified build (rotor 0°, eccentric 0°, e = 14) |
| `cad/drawings/cyclorotor_v19_01…09_*.pdf`, `cyclorotor_v19_drawings.dwg` | 8 dimensioned A3 sheets plus the parts list (§6) |
| `docs/research/figures/v19_*.png` | Shaded viewport screenshots (PNGOUT, Realistic visual style; no RENDER), listed in §6 |

## 2. What changed from v18
### 2a. Drivetrain selection (`handover/drivetrain-select.md`, CAD table)
| Item | v18 | **v19** |
|---|---|---|
| Belt / pulleys | GT2 60T/16T, 7 mm | **2MGT (GT3) 72T / 16T = 4.5 : 1, 11 mm wide (9 mm belt)**, pitch radii 22.918 / 5.093, centre distance **75.9** → 244.0 mm = **122T** (`c19:belt`) |
| Motor | MN4006 class, R 23 × 25, 68 g | **`Motor_V2812_KV925`**: envelope R 17.5 × 32 [HYP, check drawing] plus a Ø5 shaft stub, **78.6 g** |
| Motor pulley | plain cylinder | **Real hubbed 16T** (DFM item 6): tip Ø9.68 × 11, flanges Ø13 × 1, hub Ø13 × 6, Ø5 bore |
| Main bearings | 20 mm centres, 21.64 g solid steel | **`C19_BRG_SPAN` = 50 mm** (single parameter; §3); catalogue **7.4 g each** (density set per material) |
| Turntable bearing | 8.05 g | **5.0 g** catalogue |
| Servo | HS-5085MG class, 21.9 g | **`VectorServo_XL330_M288`**, 26 × 20 × 34 envelope [M nominal, orientation HYP], **18.0 g** |
| Gear | rim r 27 / pinion r 6 | **m 0.8, 68T (pitch r 27.2) / 15T (r 6.0)**, centres 33.2; derived from module and teeth |
| Rod eyes | R 4.5, Ø5.2 plain bore | **R 6.0**, MR85ZZ (5×8×2.5) at the eccentric, 693ZZ (3×8×4) in a 4 mm boss at the crank; 8 bearing solids at catalogue mass |
| Purchased list | ESC 10, belt 2, wiring 10, fasteners 15 | ESC 6.8, belt 3.0, wiring 8, fasteners 12, Hall index 1.0. The rod-eye bearings are modelled, so they are not in the list |

### 2b. DFM items (`manufacturing_assembly_plan.md` §8)
1. **6061 turntable insert** (`TurntableInsert_6061`, R10):
   - skirt around the 6800 outer ring (Ø19 seat);
   - disc in the turntable plane, with spigot clearance Ø10.6;
   - web plus a **slotted boss**, slot 5 wide from e = 10 to 16 mm (FEA v19 §4.4), standing 3 mm above the turntable.

   The pin embedment is **7 mm in Al** (v18: 4 mm in PA-CF). The pin is a shouldered dowel clamped by an M5 thin nut under the web; the nut is not modelled. The PA-CF gear is pocketed to the insert outline.
2. **Cartridge 3-lug flange**: lugs at the plate-arm angles, M2.5 holes at r 19, flange 2.5 thick on the plate top.
3. Rod eyelets: replaced by the MR85ZZ / 693ZZ rod-eye bearings above, which the drivetrain p·v check requires.
4. Real motor-pulley geometry and catalogue bearing masses: done (2a).
5. Not applied:
   - **gear module 1.0 54T/12T** (plan §8.3) was superseded by the drivetrain choice of m 0.8 68T/15T;
   - **igus standard bushing size** (§8.5) was not changed (CAD OD 11 / flange 14 kept).

### 2c. Drive-end layout (new in v19)
- **Cartridge drop:** the cartridge passes through the upper plate and hangs **8 mm below it**, 2 mm above the rotating upper spider. `C19_CART_DROP` is derived in `c19:derive`, clamped to `C19_CART_DROP_MAX` 8.
- **Why:** with the 55 mm cartridge, the belt plane would otherwise sit 13 mm above a motor standing on the plate. The drop cuts the PA-CF motor riser to **5 mm** and shortens the shaft.
- **Effect on the FEA geometry:** the lower 6802 centre moves from z 283.5 (FEA geometry) to **269.5**. The overhang to the crank pins is about 5 % shorter, so bearing loads, shaft bending and hub shift are equal or lower than in `FEA_report_v19_netload.md`. This is conservative, and is mass cut L8 of the BOM session.
- **Cartridge wall:** 2 mm on the two 6 mm bearing lands and 1.5 mm between them (OD relief).
- **Motor stack (`c19:drive-stack`):** plate top 281 → riser 5 → motor 286–318 → 1 mm gap → pulley hub 319–325 → teeth **325–336**, exactly in line with the 72T rim (325–336). **The V2812 shaft must stick out ≥ 18 mm above the bell** [HYP]. If it is shorter, put the hub above the teeth and raise the riser, or bore the riser for a longer shaft.

### 2d. Mass cuts (`handover/bom-manufacturing.md` rev 3, low-risk list)
| # | Change | Applied as | Δ CAD (g) |
|---|---|---|---|
| L1 | Blade skins 2 × 93 gsm | `BLADE` density 145 → **129** | −7.19 |
| L2 | Ti screws | Fasteners 15 → **12** | −3.0 |
| L3 | 7075-T6 15T pinion | `C19_PINION_MAT` "AL7075" (brass 3.85 g → 1.27 g) | −2.58 vs brass |
| L4 | Upper hub OD 27 → 23 | new `C19_HUB_RO_UP` 11.5 (lower hub unchanged) | −2.54 |
| L5 | Hub-less 16T pulley | **skipped**: here the pulley hub fills stack height that would otherwise be riser, so a hub-less pulley needs a riser 6 mm taller (≈ +2 g PA-CF) for a ≈ −1.5 g pulley. No net gain | 0 |
| L6 | Wiring 10 → 8 | purchased | −2.0 |
| L7 | ESC capacitor 2 → 1 g | ESC 7.8 → **6.8** | −1.0 |
| L8 | Cartridge through the plate | §2c | riser 5.1 → 1.8 g, shaft −0.6 |

None of the cuts caused a collision or broke a check (§4). **L1 needs the FEA owner to re-run `cage_model.py` / Campbell**, because the blade mass moves the axial blade-translation (4P-fix) mode.

## 3. Bearing spacing decision
- The brief started from 45 mm. `FEA_report_v19_netload.md` §6 (read before the final export) recommends **50 mm centres, 55 mm cartridge**: L10 1 306 h at the 35 N steady resultant and 623 h at the 50 N peak, with 1P ≥ 50 % / 4P ≥ 19 % over 1700–2400 rpm.
- `C19_BRG_SPAN` is **50.0**. The cartridge length is derived as span + W = 55. As a check on the parameterisation, a 45 mm build (before the cuts) gave 480.6 g; the 50 mm build before the cuts gave 484.4 g (0 collisions, 5° sweep).
- The FEA §4.4 fix is also modelled:
  - the insert slot runs 10–16 mm;
  - `C19_ECC` stays the **loaded** eccentricity, 14, for the pitch schedule;
  - the static pre-set is ≈ 10.7 mm.

## 4. Verification (fresh drawing, final file)
| # | Check | Result |
|---|---|---|
| 1 | `(c19:param-check)`: all 107 `C19_*` symbols the code reads | **none nil** ✓ |
| 1b | `(c19:table-check)`: density + colour for all 16 materials | **none missing** ✓ |
| 2 | `(c19:build 0.0)` | **61 solids** ✓ (v18 51 + insert, riser, 4 × 693ZZ, 4 × MR85ZZ); STEP 61 bodies |
| 3 | `(c19:pitch-range)` e = 14 | **(45.70 −27.13)** ✓, invariant at eccentric angles 90/180/270 |
| 3b | `(c19:ecc-ranges)` | e 10: 32.07/−17.82 · **10.7: 34.25/−19.43** · 11: 35.21/−20.12 · 12: 38.51/−22.44 · 13: 41.99/−24.77 · 14: 45.70/−27.13 · 15: 49.72/−29.51 · 16: 54.13/−31.92 |
| 4 | `(c19:check 5.0)` at eccentric 0° | **0 collisions** ✓ (231 s) |
| 4b | `(c19:check 15.0)` at eccentric 90°, 180°, 270° | **0** ✓ |
| 4c | `(c19:check 15.0)` at e = 10 and e = 16 (slot ends), eccentric 0° | **0** ✓ |
| 5 | `(c19:mass)` | **465.5 g** (geometric 434.7 + purchased 30.8), rotating 198.7 g. **T/W at 12 N = 12 / (0.4655 × 9.80665) = 2.63**; minimum thrust for 2.5 = 11.41 N |
| 6 | `(c19:bbox)` | (−165.9, −117.0, −96.0) to (165.9, 190.0, 339.0) = **331.8 × 307.0 × 435.0 mm** (v18 411 tall: +24 from the taller drive stack) |
| — | `CMDACTIVE` after UCS / ERASE / PNGOUT / STEPOUT / ACISOUT / -PLOT | 0 ✓ |

**Clearances at the drive end** (bounding boxes, rotor 0°; the sweep covers the rotating parts):

| Pair | Clearance |
|---|---|
| 72T pulley (rotating) bottom face to cartridge top | **3.0 mm** axial |
| Cartridge / lower 6802 bottom to upper spider top (rotating) | **2.0 mm** axial |
| 72T rim to motor-pulley flange | **46.5 mm** radial |
| 72T rim to V2812 bell | 35.5 mm radial, and the bell top (318) is below the rim (325) |
| Cartridge lug to motor bell | ≈ 47 mm |
| Lowest rod to the insert boss top | 3 mm |
| MR85ZZ in its 3 mm rod | centred, 0.25 mm per side |

**Other derived checks:**
- **Eccentric pin (`c19:epin`):** 7 mm embedment in Al; arm to the rod-stack centroid 12 mm → 59 MPa at 60 N.
- **Rod eye (`c19:eye-check 60`):** bore 8 (bearing OD), wall 2, e/d 0.75. CFRP bearing stress 2.5 MPa.

## 5. Mass delta v18 → v19
| Part | v18 (g) | **v19 (g)** | Δ |
|---|---|---|---|
| Motor | 68.00 | 78.60 | +10.60 |
| Blades × 4 | 65.20 | 58.01 | −7.19 |
| MainBearing_6802 × 2 | 21.64 | 14.80 | −6.84 |
| BearingCartridge | 14.05 | 20.77 | +6.72 |
| Servo | 21.90 | 18.00 | −3.90 |
| ShaftPulley 60T → 72T | 4.41 | 7.90 | +3.49 |
| TurntableBearing_6800 | 8.05 | 5.00 | −3.05 |
| UpperHub | 6.37 | 3.83 | −2.54 |
| MotorPulley | 1.54 | 3.75 | +2.21 |
| UpperSidePlate (smaller motor pad, cartridge hole) | 25.14 | 23.29 | −1.85 |
| VectorTurntable_Gear (pocketed) | 10.57 | 8.95 | −1.62 |
| MainShaft | 21.75 | 23.11 | +1.36 |
| Rod × 4 | 13.28 | 14.29 | +1.01 |
| ServoPinion | 0.54 | 1.27 | +0.73 |
| New: TurntableInsert 5.18, RodBrg693 3.32, MotorRiser 1.81, RodBrgMR85 1.36 | — | 11.67 | +11.67 |
| All other parts | unchanged | | 0 |
| **Geometric** | 423.9 | **434.7** | +10.8 |
| Purchased | 37.0 | **30.8** | −6.2 |
| **Module** | **460.9** | **465.5** | **+4.6** |

Before the cuts, the same build weighed 484.4 g (T/W 2.53). The coordinating session's ≈ 499 g baseline assumed the 30 mm riser that the cartridge drop avoids.

## 6. Evidence for the report (all from the final build)
**Drawings, A3 PDF** (`cad/drawings/`). Title block: CycloProp module v19, Team VAYU CRAFT, Team ID TM-68617291604, drawn by A. R. Sharma.

| Sheet | File | Scale | Content |
|---|---|---|---|
| 1 | `cyclorotor_v19_01_general_arrangement.pdf` | 1:2.5 | Section A-A through the axis and motor (overall height 435, span 250, bearing centres 50, motor distance 75.9); plan section B-B at mid-span (pivot Ø220, standoff Ø360, width 331.8); key data |
| 2 | `…_02_blade.pdf` | 1:2 + 1:1 detail | NACA 0015 profile (chord 70, t 10.5, pivot 17.5 from LE, spar Ø8), chord-plane section (span 250) |
| 3 | `…_03_spider.pdf` | 1:2 | Plan (pivot Ø220, hub Ø34, bores Ø15.1 / Ø11.1, boss Ø14), section D-D (t 7) |
| 4 | `…_04_shaft.pdf` | 1:2 | Section through the shaft, hubs, bearings, cartridge and pulley (length 339, Ø15, bearing centres 50, hub 6, pulley 11) |
| 5 | `…_05_crank_rod.pdf` | 2:1 | Crank plan + section (25 centres, Ø8.1, Ø3); rod plan + section (115.08 centres, eye Ø12, bores Ø8, boss 4) |
| 6 | `…_06_turntable_insert.pdf` | 2:1 | Plan (pitch Ø54.4, insert Ø22, slot 10/16, centres 33.2), section F-F through the slot (6800 seat Ø19, boss 3, pin 30) |
| 7 | `…_07_side_plate.pdf` | 1:2 | Upper plate plan (R180, motor pad at 75.9 / 30°, Ø48 hub, Ø28.1 cartridge hole), section (t 6) |
| 8 | `…_08_bearing_cartridge.pdf` | 2:1 | Section G-G through a lug (L 55, Ø28 / Ø27 / Ø24, centres 50, drop 8, flange 2.5), plan at the flange (R19 lugs, Ø2.7) |
| 9 | `…_09_parts_list.pdf` | — | 37 lines: 32 CAD parts + 5 bought lumps, totals and T/W |

Limitations of the drawings:
- Views are **sections, cut faces only**: no hidden lines, no edges beyond the cut, no hatching.
- Tolerances and fits are given as notes, not GD&T.
- Sheet 1's dimension text is 2.5 mm; the other sheets use 3 mm. The re-plot was blocked because Acrobat Reader had the file open; re-run `(c19d:all …)` once it is closed.

**Screenshots** (`docs/research/figures/`, viewport PNGOUT 1500 × 742, Realistic visual style):
- `v19_iso.png`, `v19_top.png`, `v19_front.png`;
- `v19_exploded.png`: groups moved along z, standoffs hidden;
- `v19_pitch_mechanism.png`: close-up from below;
- `v19_vectoring_0.png`, `_90`, `_180`, `_270`: mechanism only, top view, eccentric at that angle.

## 7. Open items
1. **V2812 shaft stick-out ≥ 18 mm** and the bell envelope (R 17.5 × 32) are [HYP]: check the T-Motor drawing on receipt (§2c). The XL330 orientation and horn position are also nominal.
2. **The FEA owner must re-run** the following:
   - Campbell / `cage_model.py` with the lighter blades (L1) and the upper hub OD 23 (L4);
   - `cage_netload.py` with the lower bearing at z 269.5 (expected better).

   The Ø3 crank pins (≈ 350 MPa rough estimate, FEA v19 handover) are unchanged in CAD and need the structural owner's check.
3. Eccentric slot: the rpm limiter (≤ 2 400) and the rig trim of the 10.7 mm pre-set are test-plan items (`FEA_report_v19_netload.md` §4.4).
4. BOM / ledger: `BOM_v19.csv` and the mass ledger should take `cad/cyclorotor_v19_mass_breakdown.csv` (BOM session).
5. The showcase drone (`cyclocopter_showcase.lsp`) still loads v17.
6. Lessons from this pass:
   - SectionSolid of a solid that was pocketed by a copy of another solid leaves islands where the copy had voids: the first v19 STEP had 3 lumps in the turntable. The fix cuts the bore and slot explicitly. Check STEP body count = solid count.
   - An MCP call that runs more than about 5 minutes errors out while AutoCAD keeps evaluating. Run one sweep per call.
   - `DWG To PDF` opens each PDF in Acrobat, which then locks the file against re-plotting.
