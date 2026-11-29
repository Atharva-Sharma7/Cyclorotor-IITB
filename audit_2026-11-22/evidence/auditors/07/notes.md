# Auditor 07 notes: CAD, mass, centre of mass, packaging, drawings, mass side of T/W

Findings are in `findings.json`, the coverage ledger is `checked.csv`, and the cumulative mass ledger is `mass_ledger_corrected.csv`.

## 1. Verdict

* The bookkeeping is right. The 83 STEP bodies, the LISP dimensions and the LISP densities reproduce every one of the
  45 CSV rows within 0.005 g, the total (505.072 g), the rotating mass (216.431 g) and the solid count.
* The mass model is incomplete. Items that the project itself specifies are booked at zero: balance ballast,
  laminating epoxy and the bearing spacer. Each one alone breaks the 2.625 team floor. The ballast alone breaks the
  official 2.5 at the low edge.

### Cumulative mass and T/W (14.55 N central / 13.09 N low edge, g = 9.80665, T/W rounded down)

| Step | Evidence | Mass g | T/W central | T/W low | Margin to 2.5, low edge |
|---|---|---:|---:|---:|---:|
| Report | | 505.07 | 2.937 | 2.642 | +28.9 g |
| A. Omissions and corrections, net of credits | PROVEN | 519.88 | 2.853 | 2.567 | +14.0 g |
| A+B. **Proven only, module as documented** (B = ballast lower bound) | PROVEN | 560.94 | 2.645 | **2.379** | -27.0 g |
| A+B+C. **Proven + likely** | + LIKELY | 596.94 | **2.485** | **2.236** | -63.0 g |
| A+B+C+D. **Worst plausible** (all highs together) | + PLAUSIBLE | 705.43 | 2.103 | 1.892 | -171.5 g |
| A+C. Balance requirement withdrawn | + LIKELY | 539.04 | 2.752 | **2.476** | -5.1 g |
| A+C+D. Balance requirement withdrawn, worst plausible | + PLAUSIBLE | 614.53 | 2.414 | 2.172 | -80.6 g |

Defensible statements:
* "As documented" is at least **561 g**, with a likely value near **597 g** (range 561-705 g).
* If the team withdraws the balance requirement, and re-analyses for an unbalanced blade, it is at least **520 g**,
  with a likely value near **539 g** (range 520-615 g).
* 505.1 g can only be described as "CAD solids plus five lumps", not as the module mass.
* Official limits: 593.4 g at the central thrust and 533.9 g at the low edge. The 2.625 floor is 508.4 g and the
  2.75 target is 485.3 g, both at the low edge.
* The worst case is a bound, not a prediction: it takes a wet lay-up at 45 % fibre weight, its ballast, and every
  other high value at the same time.

### What is proven and what is growth

* A (proven): epoxy +10.78, spacer at minimum wall +6.07, spider density +0.14, bushing density +0.32,
  capacitor +0.92, overlap credit -1.38, PAHT-CF credit -2.04. Net +14.81 g.
* B (proven, conditional on the printed requirement): ballast +41.06 g, a physical lower bound.
* C (likely, one assumption each): spacer abutment, encoder cable, cured blade plies, their extra ballast, rotor
  balance masses, minimum inserts and bonds, minimum cradle and coupler, crank-pin extension.
* D (plausible growth): high lay-up, resin uptake, seams, edge sealing, wiring, brackets, flanges, longer leads.
* Step A moves neither T/W below 2.5. Step B fails the low edge. Step C also fails the central value, by 3.5 g,
  so that central failure is LIKELY and not PROVEN.

## 2. Official definition as applied

"The thrust-to-weight ratio shall be estimated based on the complete cyclorotor module, including rotor blades,
frame, pitch mechanism, motor, actuator, and associated mounting hardware." (challenge_requirements.md)

* Counted: all of these, with their fasteners, bonds, ballast, spacer, cables inside the module, driver and mounts.
* The ESC, capacitor, wiring and index sensor are not named. The team counts them, and I keep that choice for
  consistency. Without ESC and capacitor (6.6 g) the proven case still fails at the low edge (554.3 g, 2.408).
  Two LIKELY cases would then sit just over 2.5: 590.3 g central 2.513, and 532.4 g low edge 2.507 without ballast.
  Those two flips are therefore definition-sensitive and must not be presented as proven.
* Outside, as the team declares: battery, Pico 2 (3 g), 5/6 V regulator, vehicle bracket. Counting only the Pico
  gives 508.1 g, 2.920 / 2.627, on the team's own subtotal.

## 3. Method

1. `step_brep.py`: own STEP reader (planes, cylinders, lines, circles, two B-spline edges). Volumes and centroids
   come from boundary integrals, and point membership from a three-ray majority.
2. `mass_rebuild.py`: route A uses STEP volumes. Route B uses closed forms and 2D scan-line unions from numbers
   parsed out of the LISP. Where both exist they agree to better than 1e-4. Catalogue parts are the LISP's assigned masses.
3. `interference.py`: all 3403 pairs are screened and the 127 candidates are point tested. It finds 20 real overlaps.
   Bounding boxes are never a hit. Coincident fits have zero volume and are never a hit. Thread and envelopes are clear.
4. `motion_interference.py`: rigid transforms of the exported bodies with my own four-bar. It ran 72 positions at
   e 14 and 72 over e 10 / 12.4 / 16. No collision above 1 mm3 appears beyond the 20 static ones.
5. `geometry_audit.py`: sweep, envelope, belt, axial gaps, pin engagement, nut, gearmotor, lug and hole probes.
5b. `linkage_clearance.py`: closed-form gaps that close the sampling resolution of the motion sweep.
6. `mass_scenarios.py`: ballast under three definitions, lay-up, lamination, hardware lump, balance, CoM, scenarios.
7. `drawings_extract.py`: SHX text annotations of the nine PDFs, plus rendered vector streams in `work/sheetNN.png`.
8. `build_deliverables.py`: arithmetic on saved results only. It is cheap to re-run.

Re-run order: mass_rebuild, interference, geometry_audit, mass_scenarios, build_deliverables. The motion sweep
takes about 3 CPU minutes per 72 positions and is not needed to rebuild the deliverables.

## 4. Derivations

* Blade: area 499.93 mm2. The centroid without the spar hole is 30.58 mm from the leading edge (43.7 % c). The STEP
  gives 13.079 mm aft of the pivot. The perimeter centroid, which is where the skins are, is at 49.0 % c.
* Ballast bound: m >= (m_shell d - delta M)/(17.5 + delta), with d = 13.079, delta = 0.3, M = 23.17 g. This gives
  10.27 g per blade. No material can do better without a mass ahead of the leading edge.
* Ballast cannot be inside the 14.5 g: a balanced 14.5 g leaves 8.30 g for structure, and dry fibre plus foam
  alone is 10.13 g.
* Lay-up: cured ply = dry areal weight / fibre weight fraction. The team's O1 formula gives its 14.5 g only when
  93 g/m2 of dry fabric replaces 150 g/m2 of cured ply.
* Lamination: 0.035943 m2 of panels x 2 faces x 150 g/m2 = 10.78 g.
* Balance: U = |sum m r| averaged over a revolution = 159.9 g.mm, against 5.25 g.mm for G6.3.
* Module centre of mass, rotor at 0°: solids (13.0, 6.8, 179.1) mm. With the five lumps at assumed positions it is
  (13.5, 7.1, 182.2) mm. That is about 50-53 mm from the mid-span thrust plane (z 129) toward the drive end, or
  0.73-0.77 N.m at the rated thrust. The report gives no centre of mass.
* Sweep: in this CAD positive pitch is leading edge outward. The outer point is the trailing edge at -27.13°.

## 5. Results of other auditors that are referenced, not re-derived

* A01-001, A02-001, A06-001: CFD power omits pitching work. The mass consequence is that the heavier motor
  fallback becomes more likely. Nothing here depends on the power.
* A06-007: Pololu publishes 11 g for #5200. The booked 11.0 g is right, but "not published" is false
  (pages 7, 31, 40). The cable and mount are my additions (A07-005, A07-013).
* A06-011 and the coordinator's check: V2812 KV925 is 78.6 g with cable and has a 4 mm shaft. The CAD envelope,
  shaft and stack come from another motor. Only the lead-mass consequence is mine (A07-025).
* A01-013, A02-005, A06-004: the V3115 fallback is below T/W 2.5. A06-005: the speed cap is wrong. On top of any
  step of my ledger both are further below 2.5.
* A06-022: the 50 V capacitor. Only its mass is in my ledger.
* Independent agreement: A08-003 / A10-005 (ballast), A08-005 (spacer), A08-007 (unbalance).

## 6. Not verified

* No weighing. Lay-up fibre fraction, resin uptake, insert count, bracket and wiring lengths are assumptions and
  are kept in tiers C and D.
* The DWG was not opened (no reader). The SAT was checked only for 83 bodies, 83 lumps and 967 faces, the same
  counts as the STEP. The STEP was the geometry audited.
* Motion sweep: turntable angles other than 0° were not run by me. They follow from the z and radius separation
  of the fixed parts (moving linkage bottom -42.5 against pinion top -46 and plate -55; moving radius up to 141.9
  against standoffs at 177; set screw 0.16 mm above the pinion). Tooth geometry is not modelled.
* Elastic deflection, thermal growth and tolerance stacks in the clearances.
* Earlier v21.1 exports (501.56, 502.62 g) were overwritten and cannot be re-added.
* Vendor masses were read from public pages on 22 Nov 2026 and not from physical parts. The official drawing of
  the V2812 KV925 was not seen.
* The structural, vibration and actuator effects of added mass need re-runs by their owners. None were run here.

## 7. Public sources used

* Pololu #5200: https://www.pololu.com/product/5200/specs ; DRV8838: https://www.pololu.com/product/2990/specs ;
  encoder cable: https://www.pololu.com/product/4764/specs
* V2812: https://www.ligpower.com/product/v2812-fpv-motor.html ,
  https://www.studiosport.fr/moteur-velox-v2812-6s-t-motor-a29589.html ,
  https://www.readymaderc.com/products/details/85902-t-motor-velox-v2812-7-8-long-range-fpv-racing-drone-motor-6s-925kv
* The drawing the project used (another motor): https://uav-en.tmotor.com/2026/Motor_0126/1335.html
* ESC: https://shop.iflight.com/BLITZ-E55-Single-55A-ESC-Pro1779
* Capacitor mass: https://nl.farnell.com/en-NL/panasonic/eeufr1h221/cap-220-f-50v-20/dp/2508133
* MR84ZZ: https://www.oss.nsk.com/mr84zzmc5-apn.html ; 61804: https://www.motion.com/products/sku/00139123
* iglidur J: https://www.igus.com/ContentData/Products/Downloads/iglide_J_product_data_sheet.pdf ;
  JFM-0810-07: https://uk.rs-online.com/web/p/plain-bearings/2724825
* Cured-ply check: https://www.easycomposites.co.uk/learning/hand-laminate-vacuum-bag-simple-part
* Wire and connector: https://oscarliang.com/wires-connectors ,
  https://www.servocity.com/xt60-connector-pack-mh-fc-x-5-fh-mc-x-5/

Disagreement with another auditor: A08-044 lists the gearmotor output shaft as crossing the lower plate. The
exported shaft (x 31.7-34.7) is outside the plate outline and the overlap is zero. The other overlaps agree.

`mass_scenarios.txt` keeps the raw scenario sweep (S0-S6, credit -1.16 g on the lighter solid). The tiers above
and `mass_ledger_corrected.csv` supersede it for quoting (credit -1.38 g on the part that gets the hole).

Nothing under C:/CycloProp was written. No project script was run.
