# Hand-over: CAD v20, CycloDrone-M2 (FEA fixes, 3-strut stiffening + pad-root fix, mass round 2 + M1)

Date: 2026-11-13 (final state: M1 + pad-root fix). Full write-up: `docs/research/cad_v20_report.md`. v19 files and exports are unchanged. This is the only session using AutoCAD.

## Result (final, exports 2026-11-13 00:30)
- **73 solids, 0 collisions:**
  - 5° steps at eccentric 0°;
  - 15° steps at 90 / 180 / 270°;
  - 15° steps at the slot ends e = 10 and e = 16.
- **Pitch:** +45.70 / −27.13° at e = 14 (loaded); **+36.18 / −20.82° at the 11.3 mm static pre-set**.
- **Mass 468.4 g** (geometric 440.1 + purchased 28.3), rotating 199.7 g → **T/W 2.61 at 12 N**, 2.2 g inside the 2.6 target.
- **Envelope:** 331.8 × 312.5 × 440.6 mm.
- **Applied:**
  - 3-strut + 46 mm motor pad **with the pad-root fix**: pad bonded round the cartridge OD, a cartridge lug pair at 30° on the pad top and bottom skins, and the `MotorPadRoot` dense core (Rohacell 200 WF class) to s = 42. Frame FEA: **PASS with the pad-root fix** (pad tilt 0.26°, lean 0.23 mm; pre-set 11.3 mm, modes 188/190 Hz). As first drawn, the pad failed (20° tilt). The fix costs +4.0 g against the ≈ 2.5 g estimate;
  - lower plate 0.3/12/0.3;
  - lower-spider boss doublers;
  - Ø4 hardened crank pin + 684ZZ;
  - cuts L9–L15;
  - **M1** (standoffs 6 × 5, −11.46 g).
- **M1 conditions, both met:**
  - (1) strut-foot bond: an 8 mm spigot bonded in the standoff bore, 123 mm² × 8 MPa (DP460 derated for CFRP) = 985 N vs 252 N → **FOS 3.9**. No saddle or through-bolt needed;
  - (2) **bolted at both plates** (M3 through each standoff end plug, 6 places), stated on drawing sheets 1 and 7 and in the report §2c.
- **Not applied:** M2 (advised against for v20), M3, M4.

## Outputs (official)
| What | Path |
|---|---|
| CAD source | `cyclorotor_v20.lsp` (`(c20:foot-bond)` added); generators `cyclorotor_v20_drawings.lsp`, `cyclorotor_v20_figures.lsp`; tools `tools/cad/annotate_figure.py`, `tools/cad/whiten_png.py` |
| Model exports | `cad/cyclorotor_v20.dwg`, `.stp` (73 bodies), `.SAT`, `cad/cyclorotor_v20_mass_breakdown.csv` (MODULE_TOTAL 468.4), 00:30 |
| **Drawings (official set)** | `cad/drawings/CycloDrone-M2_RevV20/CycloDrone-M2_RevV20_01_general_arrangement.pdf`, `_02_blade`, `_03_spider`, `_04_shaft`, `_05_crank_rod`, `_06_turntable_insert`, `_07_side_plate`, `_08_bearing_cartridge`, `_09_parts_list.pdf`, `CycloDrone-M2_RevV20_drawings.dwg` (2026-11-13 00:40) |
| Figures (white background) | `docs/research/figures/v20_iso.png`, `v20_top.png`, `v20_front.png`, `v20_exploded.png`, `v20_pitch_mechanism.png`, `v20_vectoring_0/90/180/270.png`, `v20_asm_01…07.png`, `v20_section_drive.png`, `v20_architecture_callouts.png` (+ `v20_architecture_base.png`, `v20_*_anchors.csv`) |

## SUPERSEDED: exclude from packaging (Acrobat-locked; move to `cad/drawings/superseded/` once Acrobat is closed)
- `cad/drawings/cyclorotor_v20_01_general_arrangement.pdf` … `cyclorotor_v20_09_parts_list.pdf` (9 files): old title block, pre-M1.
- `cad/drawings/CycloDrone-M2_RevV20_01_general_arrangement.pdf` … `_09_parts_list.pdf` in the **drawings root** (9 files, 23:43): pre-M1; sheet 7 dimensions a 20.92 chord.
- `cad/drawings/cyclorotor_v20_drawings.dwg` (+ `.dwl`/`.dwl2`): pre-restyle drawing DWG.

These could not be moved or deleted on the night of 2026-11-12/13 because Acrobat Reader held them open; nothing was deleted. The v19 PDFs stay where they are.

## Swap parameters (one edit + re-verify/re-export)
- `C20_STRUT_N`, `C20_STRUT_RO/RI`, `C20_COLLAR_*`, `C20_FOOT_R/H/SPIGOT_L`, `C20_PAD_W/CORE/SKIN/R0`;
- `C20_STANDOFF_RI`;
- `C20_PAD_R0`, `C20_PAD_ROOT_S`, `C20_PAD_ROOT_CORE_RHO`, `C20_PAD_LUG_W` (pad-root fix);
- `C20_STRUT_LOAD`, `C20_BOND_TAU` (bond check).

Re-run sequence: `(load "cyclorotor_v20.lsp")` → `(c20:param-check)`, `(c20:table-check)`, `(c20:build 0.0)`, `(c20:check 5.0)` etc. → exports. Then, in a scratch drawing, `(c20f:views dir)`, `(c20f:assembly dir)`, `(c20f:section dir)`, `(c20f:arch dir)`, and `(c20d:all stagingdir)`. Plot to a staging folder, then copy: Acrobat locks every PDF it opens.

## For other owners
- **FEA:** Campbell with the 2 mm rods and doublers is still open. The frame PASSES with the pad-root fix. The confirmation run on the as-modelled root also PASSES (tilt 0.28° at 130 N, skin p99 ≤ 45 MPa, root-core shear p99 0.3 MPa), on condition that the 30° lug pair is integral with the cartridge. The CAD and drawing sheets 7 and 8 state this.
- **BOM:** parts changed relative to v19:
  - new: `MotorPad`, `MotorPadRoot` (dense-core insert, sandwich 327 kg/m³), `StrutCollar`, `Strut_90/210/330`, `StrutFoot_90/210/330` (with spigot), `BossDoubler` × 4;
  - renamed: `RodBrg684` (was `RodBrg693`);
  - changed: `Standoff_*` are now 6 × 5 (4.67 g each);
  - removed: `MotorRiser`.
- **Manufacturing:** the 30° lug pair is machined integral with the one-piece 6061 cartridge (not separate plates) and bonded to both motor-pad skins.
- **Assembly:** strut feet are bonded (structural epoxy, DP460 class) into the standoff ends. The module is bolted to the vehicle at both plates.
- **[HYP] to confirm:** 684ZZ mass, V2812 shaft stick-out ≥ 18 mm, XL330 orientation, an epoxy lap-shear coupon on the actual CFRP tube, and Rohacell 200 WF availability.
