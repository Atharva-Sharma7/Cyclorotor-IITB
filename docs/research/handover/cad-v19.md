# Hand-over: CAD v19 (module with selected drivetrain, FEA spacing, mass cuts, drawings)

Date: 2026-11-12. Full write-up: `docs/research/cad_v19_report.md`. Only session using AutoCAD. v18 and older LISP/DWG/STEP files were not modified.

## Result
- **61 solids, 0 collisions:**
  - 5° sweep at eccentric 0°;
  - 15° sweeps at 90 / 180 / 270°;
  - 15° sweeps at the slot ends e = 10 and e = 16.
- **Pitch:** +45.70 / −27.13° at e = 14 (loaded, operating point); **+34.25 / −19.43° at e = 10.7** (static pre-set).
- **Mass 465.5 g** (geometric 434.7 + purchased 30.8), rotating 198.7 g → **T/W 2.63 at 12 N** (minimum thrust for 2.5: 11.41 N).
- **Bounding box:** 331.8 × 307.0 × 435.0 mm.
- **6802 centres:** 50 mm (`C19_BRG_SPAN`, per `FEA_report_v19_netload.md` §6), cartridge 55 mm. The cartridge hangs 8 mm below the upper plate, so the motor riser is only 5 mm and the lower bearing sits at z 269.5 instead of 283.5, a shorter overhang than the FEA modelled.
- **Mass cuts applied:** L1, L2, L3, L4, L6, L7 and L8.
- **L5 skipped:** the pulley hub fills stack height that would otherwise be riser, so a hub-less pulley saves nothing.

## Outputs to insert in the report
| What | Path |
|---|---|
| CAD source | `cyclorotor_v19.lsp` (`CY19`, `(c19:build 0.0)`), drawing generator `cyclorotor_v19_drawings.lsp` |
| Model exports | `cad/cyclorotor_v19.dwg`, `cad/cyclorotor_v19.stp` (61 bodies), `cad/cyclorotor_v19.SAT` |
| Mass table | `cad/cyclorotor_v19_mass_breakdown.csv` |
| A3 drawings (PDF) | `cad/drawings/cyclorotor_v19_01_general_arrangement.pdf`, `_02_blade`, `_03_spider`, `_04_shaft`, `_05_crank_rod`, `_06_turntable_insert`, `_07_side_plate`, `_08_bearing_cartridge` |
| Parts list (one page, A3 PDF) | `cad/drawings/cyclorotor_v19_09_parts_list.pdf` |
| Drawing DWG (model + 9 sheets) | `cad/drawings/cyclorotor_v19_drawings.dwg` |
| Screenshots (PNGOUT, shaded, no RENDER) | `docs/research/figures/v19_iso.png`, `v19_top.png`, `v19_front.png`, `v19_exploded.png`, `v19_pitch_mechanism.png`, `v19_vectoring_0.png`, `v19_vectoring_90.png`, `v19_vectoring_180.png`, `v19_vectoring_270.png` |

## For other owners
- **FEA:** re-run the following:
  - Campbell / `cage_model.py` for L1 (lighter blades) and L4 (upper hub OD 23);
  - `cage_netload.py` with the lower 6802 at z 269.5.

  The Ø3 crank pins (≈ 350 MPa rough estimate) are unchanged.
- **BOM:** build `BOM_v19.csv` / the ledger from the v19 mass CSV. Part names have changed:
  - `Motor_V2812_KV925`, `VectorServo_XL330_M288`;
  - `ShaftPulley_2MGT_72T`, `MotorPulley_2MGT_16T`;
  - `VectorTurntable_Gear_m08_68T`, `ServoPinion_m08_15T`;
  - `TurntableInsert_6061`, `MotorRiser`, `RodBrg693`, `RodBrgMR85`.
- **Purchasing / [HYP] to confirm:**
  - the V2812 shaft must stick out ≥ 18 mm above the bell for the hubbed 16T pulley to line up with the 72T rim;
  - the XL330 envelope orientation.
- **Not applied:** module 1.0 gear (superseded by m 0.8 68T/15T); igus standard bushing size.
- **Drawings limitation:**
  - views are sections, cut faces only, with no hidden lines or hatching;
  - sheet 1 has 2.5 mm dimension text, because Acrobat locked the file during the re-plot. Re-run `(c19d:all "C:/Users/athar/OneDrive/Desktop/Techfest/cad/drawings/")` after closing Acrobat to get 3 mm text.

## Added 2026-11-12 (evening): DFMA and architecture figures
These were made in a scratch drawing; the v19 geometry and exports did not change. Sources: `cyclorotor_v19_figures.lsp` (`c19f:assembly`, `c19f:section`, `c19f:arch`) and `tools/cad/annotate_figure.py` (matplotlib callouts). All are viewport PNGOUT screenshots, Realistic visual style, no RENDER. Folder: `docs/research/figures/`.

| File | Content (caption suggestion) |
|---|---|
| `v19_asm_01.png` | SA1 Blades: 4 blades with spars (new parts orange) |
| `v19_asm_02.png` | SA2 Rotor cage: + spiders, hubs, CFRP shaft, pivot bushings, 72T pulley (earlier parts grey) |
| `v19_asm_03.png` | SA3 Pitch linkage: + cranks, crank pins, rods, 693ZZ / MR85ZZ rod-eye bearings |
| `v19_asm_04.png` | SA4 Upper plate group: + upper side plate, flanged cartridge, 2 × 6802, V2812 on riser, 16T pulley |
| `v19_asm_05.png` | SA5 Lower plate group: + lower side plate, spigot, 6800, turntable + 6061 insert + eccentric pin, XL330 + pinion |
| `v19_asm_06.png` | SA6 Standoffs: + 3 CFRP standoffs |
| `v19_asm_07.png` | Final assembly, model colours (belt not modelled) |
| `v19_section_drive.png` | Half-section through the shaft axis and the motor (30°): 6802 pair at 50 mm centres (dimensioned), cartridge with lands, relief and flange, 72T / 16T pulleys, shaft, riser, plate, upper spider. Annotated |
| `v19_architecture_callouts.png` | Iso view with 12 callouts: blades, spiders, four-bar, eccentric turntable + insert, servo, side plates, motor, belt drive, main bearings, mounting interface (standoff bosses on the plate arms), standoffs |
| `v19_architecture_base.png`, `v19_architecture_anchors.csv`, `v19_section_drive_anchors.csv` | Raw screenshot and the anchor pixels used for the callouts (to re-annotate) |

The asm figures use the same iso direction, but each is zoomed to the parts present in that step, so the scale differs between steps. The "mounting interface" callout marks the plate-arm standoff bosses: no separate airframe bracket is modelled in v19.
