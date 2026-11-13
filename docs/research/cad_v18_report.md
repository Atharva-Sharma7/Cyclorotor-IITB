# CAD v18: v17 + the 4P Resonance Fix (AutoCAD Mechanical 2027)

Date: 2026-11-12. Supersedes `cad_v17_report.md` and the v16 revision of 2026-11-12 (`cad_v16_report.md` §11) as the current module description. Both predecessors are kept unchanged.
Status: **merge of two diverged lines, not a redesign.** On 2026-11-12 the 4P resonance fix (spider sandwich core 4 → 6 mm, `FEA_report_v16.md` Part 3) was applied to the **v16** file, while **v17** (2026-11-08) carried the Ø5 eccentric pin, the tooth-count belt parameters and the load-bug fix. v18 is v17 with the spider change. **51 solids, pitch +45.70° / −27.13°, 0 collisions, module 460.9 g → T/W 2.65 at 12 N.** All checks run in a fresh AutoCAD session on the final file.

## 1. Files
| File | Content |
|---|---|
| `cyclorotor_v18.lsp` | Copy of v17 with prefixes `c18:` / `C18_` / `*c18-` / layer `C18_MODEL` / commands `CY18*`; `C18_SPD_T 7.0`, `SANDWICH_SP` density 264 kg/m³; new `c18:table-check` (§4) |
| `cad/cyclorotor_v18.dwg`, `.stp` (AP214, 51 solids, 961 kB), `.SAT` (1.05 MB), `cyclorotor_v18_mass_breakdown.csv` | Exports from the verified build (rotor 0°, eccentric 0°, e = 14) |
| `docs/research/figures/cad/v18_iso.png`, `v18_top.png`, `v18_front.png` | Views (viewport PNGOUT, Realistic) |
| `cyclorotor_v16.lsp`, `cyclorotor_v17.lsp`, `cad/*v16*`, `cad/*v17*` | Unchanged by this pass (v16 was changed earlier the same day by the 4P-fix session; v17 SHA-256 `26ad20cf…5b1c`) |

## 2. What is in v18 that the two predecessors lack
| Item | v16 (2026-11-12) | v17 (2026-11-08) | **v18** | Evidence |
|---|---|---|---|---|
| Spider sandwich (`SPD_T`) | 0.5/6/0.5 = 7 mm, density 264 | 0.5/4/0.5 = 5 mm, density 350 | **7 mm, 264 kg/m³** | FEA Part 3: 4P margin 3 % → 30 % at 2284 rpm, ≥ 13 % over 1700–2400 rpm; +1.1 g |
| Eccentric pin (`EPIN_R`) | Ø4 (172 MPa) | Ø5 (88 MPa) | **Ø5** | `cad_v17_report.md` §2, risk R10 |
| Belt | `PUL_R 19.1 / MPUL_R 5.1` | 60T / 16T, pitch 2 mm → 19.099 / 5.093 | **tooth counts** | `cad_v17_report.md` §2 item 4 |
| Cartridge parameters | assigned (fixed 2026-11-12) | assigned (fixed 2026-11-08) | assigned | both sessions found the same comment bug independently |
| Nil-parameter audit, belt/eye/pin data functions, exports through `(command …)` with `CMDACTIVE` checks | — | yes | yes | v17 |
| Rod eye bore | Ø4.2 | Ø5.2 | Ø5.2 | follows `EPIN_R` |

Geometry consequences of the thicker spiders (all automatic in the z-layout): the module grows 4 mm along the rotor axis (lower spider bottom −7 instead of −5 mm, everything above the upper spider +2 mm), so spars, shaft and standoffs are 4 mm longer. Bushings (8 mm) still sit inside the 7 mm spiders plus flange. Bounding box 331.8 × 307.0 × **411.0** mm (v17: 407.0).

## 3. Verification (fresh AutoCAD Mechanical 2027 session, final file)
| # | Check | Result |
|---|---|---|
| 1 | `(c18:param-check)` — every `C18_*` symbol the source reads (72) is assigned | **none nil** ✓ |
| 1b | `(c18:table-check)` — every material used by the build has a numeric density and a colour (new) | **none missing** ✓ (see §5) |
| 2 | `(c18:build 0.0)` | **51 solids** ✓, model-space count 51 |
| 3 | `(c18:pitch-range)` at e = 14 | **(45.70 −27.13)** ✓ unchanged (linkage untouched) |
| 4 | `(c18:check 5.0)` at eccentric 0°; 15° sweeps at `C18_ECC_ANG` 90°, 180°, 270°; eccentric returned to 0° | **0 collisions** at all four angles ✓, pitch range invariant |
| 5 | `(c18:mass)` | **460.9 g** (geometric 423.9 + purchased 37.0), rotating **197.9 g**; **T/W at 12 N = 12 / (0.4609 × 9.80665) = 2.65**; minimum thrust for T/W 2.5 = **11.30 N** |
| 6 | `(c18:bbox)` | (−165.9, −117.0, −92.0) to (165.9, 190.0, 319.0): 331.8 × 307.0 × 411.0 mm |
| — | `CMDACTIVE` after STEPOUT / ACISOUT / PNGOUT / UCS / ERASE | 0 ✓ |

## 4. Mass delta
| Part | v17 (g) | **v18 (g)** | Δ (g) | Why |
|---|---|---|---|---|
| LowerSpider + UpperSpider | 9.27 + 9.27 | **9.79 + 9.79** | +1.04 | 7 mm sandwich at 264 kg/m³ (FEA estimate +1.1 g) |
| Spar × 4 | 38.59 | **39.13** | +0.54 | 4 mm longer |
| Standoff × 3 | 24.75 | **25.05** | +0.30 | 4 mm longer |
| MainShaft | 21.61 | **21.75** | +0.14 | 4 mm longer |
| All other parts | 346.58 | 346.58 | 0 | — |
| **Module total** | **458.8** | **460.9** | **+2.1** | |
| Rotating | 196.2 | 197.9 | +1.7 | spiders, spars, shaft |
Cross-check against the v16 line of 2026-11-12 (459.3 g with the Ø4 pin): 459.3 + 1.66 (pin) − 0.14 (rod bores) = 460.8 ≈ 460.9 ✓, so the three files are mutually consistent.

## 5. Lesson recorded (adds to `cad_v17_report.md` §8)
- **The comment-swallowing bug struck again while making v18:** a note appended to the `C18_RHO` line hid `("POLY" . 1400.0)`, so `(c18:mass)` returned nil (silently, after the build's `(command …)` calls). The symbol-level audit cannot see an entry missing from an association list, so `c18:table-check` now verifies that every material used by the build has a density and a colour, and both audits are part of the verification set. Rule: in the parameter blocks, comments go on their own line.

## 6. Open items (unchanged from v17 unless noted)
1. 4P crossing near 1500 rpm during spin-up (below the operating band): pass quickly, confirm with the run-up test (`FEA_report_v16.md` Part 3).
2. Eccentric pin embedment 4 mm in PA-CF, rod-eye e/d 0.87, slotted eccentric needs rod-length adjustment, crank downsizing, motor/ESC/servo selection (R2).
3. **Showcase drone** (`cyclocopter_showcase.lsp`) still loads v17; switching it to v18 changes every module block by the 2 mm spider thickness and requires rebuilding, re-running the clearance sweep and re-rendering the animation (the animation was not finished on 2026-11-08).
4. The three CAD lines are now one: use **v18** for the Stage 2 report; keep v16/v17 only for history.
