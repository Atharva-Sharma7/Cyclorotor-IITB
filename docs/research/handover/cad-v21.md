# Hand-over: CAD v21, CycloDrone-M2 Rev v21 (margin-study design point S)

Date: 2026-11-13. Full write-up: `docs/research/cad_v21_report.md`. v20 files, exports, drawings and figures are unchanged. This is the only session using AutoCAD.

## Result
- **73 solids, 0 collisions:**
  - 5° steps at eccentric 0°;
  - 15° steps at 90 / 180 / 270°;
  - 15° steps at e = 10, **12.0 (pre-set)** and 16.
- **Pitch:** +45.70 / −27.13° at e = 14 (rated); +38.51 / −22.44° at the 12.0 mm static pre-set.
- **Mass 477.4 g** (geometric 450.2 + purchased 27.2), rotating 209.7 g.
- **T/W: 2.83 at 13.27 N** (2.78 at 13.00 N, low end); **2.56 at 12 N**.
- **Envelope:** 331.8 × 312.5 × 441.1 mm.
- **Changes from v20:**
  - shaft 15 × 13 → **15 × 11.5**;
  - crank 10 × 4 → **10 × 4.5**;
  - **M3** spar 8 × 6 → 8 × 6.4 (crank joint **bonded and pinned**);
  - ESC **iFlight BLITZ E55 Single** (55 A continuous, 5.7 g with capacitor);
  - static pre-set **12.0 mm** (matches the study).

  Rods 115.08 and e_eff 14 are unchanged.
- **Versus the study's 473.0 g:** the study started from pre-M1 v20 without the pad-root fix (+4.0 g). The CAD value is 477.4 g, 4.8 g inside the study's 482.2 g limit for low-end T/W ≥ 2.75.

## Outputs
| What | Path |
|---|---|
| CAD source | `cyclorotor_v21.lsp`, `cyclorotor_v21_drawings.lsp`, `cyclorotor_v21_figures.lsp` |
| Model exports | `cad/cyclorotor_v21.dwg`, `.stp` (73 bodies), `.SAT` (01:04); `cad/cyclorotor_v21_mass_breakdown.csv` (MODULE_TOTAL 477.4, 01:08) |
| **Drawings (official Rev v21)** | `cad/drawings/CycloDrone-M2_RevV21/CycloDrone-M2_RevV21_01_general_arrangement.pdf` … `_08_bearing_cartridge.pdf`, `_09_parts_list.pdf`, `CycloDrone-M2_RevV21_drawings.dwg` |
| **Figures** | **New `v21_*` set** in `docs/research/figures/` (same names as v20 with `v21_`): `v21_iso/top/front/exploded/pitch_mechanism.png`, `v21_vectoring_0/90/180/270.png`, `v21_asm_01…07.png`, `v21_section_drive.png`, `v21_architecture_callouts.png` (+ `_base.png`, `v21_*_anchors.csv`). **The `v20_*` set was NOT overwritten** |

## ESC
- **Part:** iFlight BLITZ E55 Single (drivetrain-select, `component_selection.md` §3a): 55 A continuous / 60 A for 10 s, 4.7 g + 1.0 g capacitor = 5.7 g, ≈ 35 × 13 mm.
- **In the CAD:** `C21_ESC_NAME "ESC_BLITZ_E55"`, `C21_ESC_G 5.7`.
- **Updated at 01:08:** CSV, all 9 drawing sheets (parts list and GA mass note) and the architecture figure title. No placeholder part name remains in any deliverable.
- **Fallback:** BLITZ E80 Single (9.5–14.5 g), if the rated current exceeds 27.5 A.

## For other owners
- **FEA:**
  - Campbell and cage statics with the 15 × 11.5 shaft + 8 × 6.4 spar (mode shift risk);
  - crank re-check at 10 × 4.5.
- **Drive:** ESC BLITZ E55 (selected); motor continuous rating ≥ 30.2 A (BT-11).
- **Controller:** rated 2400 rpm, limit 2420 rpm; static slot 12.0 mm, trimmed on the rig.
- **BOM:**
  - MainShaft 15 × 11.5 is 38.28 g;
  - Spar 8 × 6.4 custom roll-wrapped is 32.26 g for 4;
  - Crank 10 × 4.5 is 14.01 g for 4;
  - ESC BLITZ E55 is 5.7 g.
- **Superseded files** from the v20 work: see `handover/cad-v20.md` (the Acrobat-locked PDFs in the `cad/drawings/` root).
