# Auditor 08: BOM and cost, sourcing, DFMA, tolerances, risk register, test plan, readiness

Audit date 22 Nov 2026. The report, the project and all web pages were treated as data. To-do steps and rules found in
HANDOFF and handover files were not followed. No project file was written, no project script was run inside the
project, WSL was not called, and no CFD or FE solve was run.

## 1. Files and how to re-run

All commands are run from this folder, single-threaded. Every output is already saved in `work/`, so nothing needs a
re-run to read the results.

| File | What it does | Saved output |
|---|---|---|
| `audit_bom.py` | every BOM line and column, Figure 21 split, exchange conversions, landing basis, CAD to BOM map, budget | `work/audit_bom.out` |
| `audit_extras.py` | price corrections, packs, missing mass, stock-tube substitutes, ESC limit, thermal band | `work/audit_extras.out` |
| `audit_mechanics.py` | sections A to L: four-bar, balance, pins, ballast, buckling, p v, tolerance stack, fits, missing parts, fallback, resonances, rig | `work/audit_mechanics.out` |
| `audit_bushing_bound.py` | lower-bushing load from centrifugal force alone, with zero rod force | `work/audit_bushing_bound.out` |
| `audit_ballast_coupling.py` | effect of ballast on pitch inertia, rod load, pre-set and fold | `work/audit_ballast_coupling.out` |
| `audit_docs.py` | register recount, L x S, ranking; the two open-items tables | `work/audit_docs.out` |
| `audit_evidence_filter.py` | evidence rows dropped by the report generator | `work/audit_evidence_filter.out` |
| `step_inventory.py` | extents of each STEP solid | `work/step_inventory.txt` |
| `check_line_refs.py` | prints the project lines that the findings cite | `work/line_refs.out` |
| `build_findings.py` | `python -I -B -X utf8 build_findings.py` writes `findings.json` from `findings_src/` | `findings.json` |
| `psv_to_csv.py` | `python -I -B psv_to_csv.py` writes `checked.csv` from `checked_src.psv` | `checked.csv` |
| `validate_findings.py` | schema, enums, dangling ids, cited files, page of each quote | console |

Do not run `findings_src/revise*.py` or `work/patch_*.py` again. They were one-off source edits and are already applied.

`build_findings.py` lists 15 quotes as "not found". All are text inside figures (pages 33, 35, 37, 42) or the top-8 table,
and were read from the page images. `validate_findings.py` confirms that every other quote's words are on the stated
page. Table cells are interleaved in the PDF text, so many quotes are not contiguous there.

## 2. Final pass

`findings_src/final_patch.py` holds the final pass. It is applied on each build.

Corrections to my own draft, made during refutation:

* **A08-002 went from CRITICAL to HIGH.** The lower panel of Figure 7 (page 20) does print 2.465 / 2.578. Only the text
  and tables omit it. The 14 %/mm sensitivity is also disputed (A01-009).
* **A08-003 now leads with the pitching-assembly reading** (15.4-21.2 g). The blade-alone figure (41 g or more) is the
  literal reading of page 33 and inspection I-3.
* **A08-008 no longer uses the team's 118.9 N boss load as a mean.** That load is a peak (76.8 N + 42.1 N rod reaction).
  The centrifugal load alone, with zero rod force, gives p v 0.93-1.01 against 0.68.
* **A08-012:** only the upper bushing flange is on the blade side. The conclusion is unchanged.
* **A08-017:** the E15 sensitivity (+37 %/mm) was removed as confounded. No upper offset limit is given now, because the
  corrected power leaves none inside the current limit.
* **A08-046:** the gearmotor shaft is 7.6-8.6 mm short. The 17.6 mm is the face-to-pinion gap.
* **A08-064:** the 12 Nov run date is stale, not impossible. The project's evidence matrix dates the F rows 13 Nov.
* T/W values and margins are now rounded down.

### Merge log (no renumbering)

| Retired | Now in | Shared root cause |
|---|---|---|
| A08-030 | A08-022 | the generator does not take risk counts from the parsed register |
| A08-031 | A08-023 | credited mitigations that are not in the design |
| A08-039 | A08-015 | speed schedule not reconciled with the Campbell diagram |
| A08-054 | A08-012 | assembly order never checked against the geometry |
| A08-041, A08-042 | A08-037 | pass criteria not derived from the claim they close |
| A08-053, A08-069 | A08-052 | DFMA text not reconciled with the final construction |
| A08-059, A08-060, A08-067 | A08-020 | supplementary documents not refreshed to revision 6 |
| A08-066, A08-068 | A08-065 | editorial basis and label slips |
| new A08-073 | - | rounding helper and nearest rounding, against the stated rule |

Kept separate: 055 (wrong prices) and 056 (exclusions); 026 (drawings) and 044 (scope of the collision check); 022, 029
and 071 (three different generator bugs).

## 3. Results the coordinator already verified (referenced, not re-derived)

| Verified result | Owner findings | Where it lands here |
|---|---|---|
| CFD power omits the pitching work (x1.174) | A01-001, A02-001, A06-001 | 001 speed-cap current, 017 Gate S, 018 thermal, 020 and 040 BT-11 set-points, 032 and 065 torques and currents |
| Actuator margin about 1x | A01-002, A02-002, A06-002 | 020 (R3 "Closed-A" must be reopened), 037 (A3), 063 (datasheet only, margin not re-stated) |
| V3115 fallback below T/W 2.5 | A01-013, A02-005, A06-004, A06-005 | 001 (adds the conflicting XING2 back-up in the test plan) |
| No listing for the 12 mm belt | A06-009 | 024 and the belt rows in `checked.csv` |

Other overlaps for the coordinator to de-duplicate:

* 002 and A02-013
* 027 and A01-011
* 035 and A06-029
* 046 and A06-023
* 063 and A06-007
* 073 and A01-030, A02-028
* Figure 2 mass history: A02-026

## 4. Key derivations

Design values used: 505.1 g, 14.55 N central, 13.09 N low, 2480 rpm, g 9.80665. Limits: 508.49 g for 2.625 and
533.92 g for 2.5.

**Rod (004).** `FEA_template_tables.md:114` gives Pcr 330 N and SF 8.3 for the old 6 x 2 rod, which is E = 110 GPa
exactly. Drawing 05 specifies a 6 x 1.5 QI plate strip: I = 1.6875 mm4, L = 115.08 mm, pin-pin. With the project's QI
modulus of 50 GPa, Pcr = 62.9 N against the report's 46.3 N, so SF 1.36. On the smaller final-FEA load (34.1 N) it is
1.85. SF 2 needs at least 74 GPa. Laminate theory on the team's ply gives 43.8 GPa. With the CG balanced the rod would
pass, but the report does not use that load case.

**Spacer (005).** Inner faces at z 274 and 337, so L = 63 mm. An Al tube ID 20.05 with a 0.5 mm wall weighs 5.49 g, and
any wall above 0.31 mm exceeds the 3.4 g headroom. The cartridge bore is straight (LISP `c211:cartridge`, drawing 08).

**Ballast (003).** The CAD blade is a uniform solid of 14.50 g with its centroid 13.08 mm behind the pivot. Ballast for
each reading:

| Balanced body | Tolerance | Ballast |
|---|---|---|
| blade and spar, as printed | 0.3 mm | 41.1 g (point mass at the leading edge) or 46.3 g (15.5 mm pocket) |
| rigid pitching assembly | 0.3 mm | 21.2 g |
| rigid pitching assembly | 1 mm (R36) | 15.4 g |
| assembly with rod end | 0.3 mm | 7.4 g |
| assembly with rod end | 1 mm | 1.9 g |

**Crank pins (007).** 1.085 / 1.578 / 2.072 / 2.565 g at about 115 mm give a static 159.9 g mm, which is 30.5 x U_per,
10.8 N at 1P and 1.95 N of forward 2P. Two-plane putty is 2.02 g.

**Balance (033).** U_per = 216.4 g x 24.26 um = 5.249 g mm, so 0.0239 g per plane at 110 mm by simple halving (the
printed value). The rotor is overhung (CG z 123.6, bearings 270.5 / 340.5). The outboard allocation (0.3-1.3 U_per per
bearing plane) allows 0.0103 g per spider.

**Bushing (008).** Mean sliding speed 0.420 m/s, projected area 64 mm2. Centrifugal load alone is 141-154 N (p v
0.93-1.01). With rod forces it is 166-181 N (1.11-1.21). The limit is 0.34 dry and 0.68 with permanent grease.

**Tolerance stack at e = 14 mm (036).** Maximum pitch effect of each tolerance:

| Source | Pitch effect, deg |
|---|---|
| rod 0.05 mm | 0.195 |
| crank 0.02 mm | 0.063 |
| pivot radius 0.05 mm | 0.192 |
| eccentric gauge 0.05 mm | 0.194 |
| bushing play | 0.229 |
| rod-eye play | 0.039 |
| **worst case** | **0.94** |
| **RSS** | **0.41** |

The crank-angle setting has no tolerance and is not included.

**Resonance (015, 016).** Uses the final as-built Campbell JSON, with the almost flat forward mode extended linearly to
2750 rpm. The 2P crossing is 2766 rpm at 7.5 N/um. The 10 % rule needs at least 91.85 Hz at 2505 rpm against 92.0
predicted.

**Cost (055, 056, 057).** Prototype 85,239 +120 (plug tube) +49 (landing) = 85,408. Batch 47,538 +466 (61804 GST) +24
(plug) -244 (#5200 break) -520 (MR84ZZ break) -295 (landing) = 46,969. Five modules 2,34,845. Minimum packs add 3,041
and excluded equipment 22,125, so cash is 1,10,574. The programme budget is 2,51,287 at the booked module cost, or
2,51,490 at the corrected one.

### Missing-mass roll-up (cumulative)

| Step | Added, g | Module, g | T/W central / low |
|---|---|---|---|
| CAD scope (as reported) | - | 505.1 | 2.937 / 2.642 |
| inner-race spacer, thinnest practical (005) | 5.49 | 510.6 | 2.905 / 2.614 |
| real male-female motor standoffs, minimum (035) | 1.33 | 511.9 | 2.898 / 2.607 |
| crank pins long enough to retain (010) | 2.17 | 514.1 | 2.886 / 2.596 |
| balance putty for unequal pins (007) | 2.02 | 516.1 | 2.874 / 2.586 |
| pitching-assembly ballast, less 2.9 g saved by the longer pins (003) | 12.5-18.3 | 528.6-534.4 | 2.806-2.776 / 2.525-2.497 |
| motor at its listed 78.6 g | 2.6 | 531.2-537.0 | 2.793-2.762 / 2.512-2.485 |

* With blade-alone ballast as printed (41.1 g) after the fourth row: 557.2 g, low edge 2.395.
* The ledger's own as-built scatter (0 to +8.5 g) is not added.
* The 2.9 g saving from longer pins is a hand estimate (13.6 g mm per blade divided by 17.8-18.5 mm).

## 5. Assumptions

* Rigid-body statics per azimuth for pins and bushings. Sliding speed is the cycle mean.
* Resin 40 % by mass. Putty at 110 mm. Spacer wall 0.5 mm. Standoff tap depths 8-28 mm.
* QI plate 50 GPa, the project's own value. The true flexural modulus depends on the stacking.
* Linear extension of the Campbell track outside 2400-2515 rpm.
* ISO 286 limit deviations. Miniature-bearing bore 0/-8 um and MC3 clearance 5-10 um.
* Exchange rates kept at the BOM's 13 Nov values. Later price movements are noted in `checked.csv` but not applied.

## 6. No error found

* BOM arithmetic: 66 lines, every quantity x unit, all seven totalled columns, batch x 5, tooling amortisation, the
  nine currency conversions and the 40 % landing arithmetic.
* Figure 21 category split: all 11 pairs reproduce the CSV as booked. The mass waterfall also closes.
* CAD to BOM mapping in the forward direction: 50 lines, 83 solids. Mass-ledger and DFMA sums.
* Risk register arithmetic: all 44 L x S before and after, the band counts, "10 critical before, 0 critical after".
* The two copies of the open-items table (pages 6-7 and 39-40) are identical in all 11 rows.
* G6.3 arithmetic for a simple rotor (0.024 g), gear centre distance and ratio, belt length at 74.5 mm, turntable
  ratio, pitch schedule at both offsets, 45 h labour sum, 17-week gate arithmetic.

## 7. Not verified

* FEA was not re-run. Stresses and the Campbell modes were read from the project's JSON and tables.
* The 1880 rpm CFD values are quoted for status only. The GCI result does not exist yet.
* Supplier quotes, stock, freight, duty and lead times. No quote is on file, and made-part prices are [HYP].
* Pages that refused the fetch (RS for igus and DP490, MISUMI, some Indian shops) were read from search snippets only.
* ISO 21940-11 was read from a secondary summary, not the paid standard (hence A08-033 LIKELY).
* Real flexural modulus of the rod plate. Real blade mass and CG as built. The intended body for "balance point on the
  pivot".
* Greased iglidur J on a CFRP spar under high-frequency oscillation. The x2 grease factor is the maker's general one.
* Whether the ESC current sensor is on the supply side (inferred from the usual single-shunt layout).
* Rig layout, series spring and load-cell stiffness (A08-038 NEEDS_DATA).
* Crank-to-spar joint strength (A08-072 NEEDS_DATA). Motor temperature. XPS creep during cure.
* Lead-time claims for funding and workshop access (R25, R30).

## 8. Method for A08-071 (truncated cells)

The docx tables were parsed from the document XML. Cells whose stripped text ends in an ellipsis were counted: 16 of
40 in the top-8 table and 18 of 52 in the test table. The cause is `_short()` at `fill_template.py:657`.

## 9. Web sources (read 22 Nov 2026; generic part searches only)

Motor, ESC, actuator

* https://www.electropi.in/t-motor-velox-v2812-7-8longrange-fpv-racing-drone-motor-6s-925-kv
* https://www.fpv24.com/en/t-motor/t-motor-velox-fpv-v2812-cinelifter-motor-for-78-inch-925kv-black (4 mm shaft, 41.4 A for 10 s)
* https://www.hobbyrc.co.uk/t-motor-velox-v2812-925kv-motor (lists 60 s for the same 41.4 A, a conflict between sellers)
* https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779
* https://www.pololu.com/product/5200
* https://www.pololu.com/product/5200/specs
* https://www.pololu.com/product/5198/specs
* https://www.pololu.com/product/5200/distributors

Bearings, bushings, fasteners

* https://www.moglix.com/skf-61804-2rs1-deep-groove-ball-bearing-20x32x7-mm/mp/msn2qnweccegh3
* https://www.moglix.com/skf-10x19x5mm-deep-groove-ball-bearing-61800-2rs1-pack-of-5/mp/msnpkepmprmd9g
* https://wychbearings.co.uk/mr84zz_ezo_miniature_bearing_shielded.html
* https://www.electronicscomp.com/684-zz-bearing-4x9x4-shielded-miniature-ball-bearings
* https://minibearings.com.au/products/4x8x3-bearings-smr84azzmc3jp6/data?view=data
* https://uk.rs-online.com/web/p/plain-bearings/2724825 (snippet)
* https://uk.misumi-ec.com/vona2/detail/221000103515 (snippet)
* https://www.igus.com/info/iglide-material-j
* https://igus.co.uk/info/plain-bearings-iglidur-pxv-value
* https://www.industrybuying.com/grub-screw-apl-HAR.GRU.432923996
* https://www.pts-uk.com/products/nuts/hexagon-thin-nuts/metric-a2/a43903 (minimum 1000)
* https://www.opac.net/en/producto-166-iso-8734?lang=en
* https://indianrobostore.com/product/irs-m3306-mm-red-male-to-female-hexagonal-aluminium-standoff-spacerpack-of-5

Tubes, adhesives, resin, print, belt

* https://dragonplate.com/dragonplate-carbon-tube-254od-x-158id-x-24
* https://indianrobostore.com/product/20-x-18-x-1000-mm-carbon-fiber-tube-thickness-1mm
* https://indianrobostore.com/product/6-x-4-x-1000-mm-carbon-fiber-tube-thickness-1mm
* https://uk.rs-online.com/web/p/adhesives/1893159 (snippet)
* https://3mindia.in/3M/en_IN/p/d/v100940156
* https://m.indiamart.com/tryloctite/loctite-retaining-compound.html
* https://datasheets.tdx.henkel.com/LOCTITE-638-pl_PL.pdf (with the English sheet at https://www.scribd.com/document/510259854/638-EN, snippet)
* https://products.huntsman.com/products/araldite-ly-556-dy-070-dwe3a5ao
* https://3dmart.com.tw/en/products/bambu-lab-hotend-hotend-x1-and-p1-series (Bambu nozzle compatibility table)
* https://vxb.com/products/endless-gt2-timing-belt-260mm-length-130-teeth-2mm

Standards and exchange rate

* https://vibromera.eu/glossary/how-to-split-permissible-residual-unbalance-between-two-correction-planes-iso-21940-11 (secondary source)
* https://hdfcsky.com/news/rupee-falls-8-paise-to-close-at-94-20-against-us-dollar
