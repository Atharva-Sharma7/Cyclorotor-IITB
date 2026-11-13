# DFMA Tables for the Stage 2 Report Template

Date: 2026-11-13. Report-only submission (no hardware build). Ready to paste into the "Manufacturability and assembly" and "BOM" sections of the official template. Sources: `manufacturing_assembly_plan.md` (rev. 2), `mass_ledger_v21_1.md`, `BOM_v21_1.csv`, `cad/cyclorotor_v21_1_mass_breakdown.csv`, `cad_v21_1_report.md`, `design_point.json`, `component_selection.md`, `FEA_report_v16.md`, `FEA_report_v19_netload.md`. Part names follow the CAD (v18 solids, v19 selections). Tolerances are design values per ISO 286-1. Prices marked [HYP] are estimates, not quotes.

## 1. DFMA table

| Component | Material | Manufacturing method | Critical tolerance / feature | Supplier / availability (India) |
|---|---|---|---|---|
| **Blade** (×4, NACA 0015, c 70 × 250 mm) + spar | Foam core (XPS 30 kg/m³ prototype; Rohacell 31 IG-F flight) with a 2-ply ≈ 93 gsm 1K/spread-tow CFRP/epoxy skin (±45 inner ply for torsion); spar custom roll-wrapped CFRP tube **8 × 6.4** × 287 | Hot-wire cut core → wet layup in a closed 2-part mould with the spar located by mould bushes at 25 % c → vacuum bag, RT cure + 60 °C post-cure → trim, seal ends → weigh and CG-trim with LE tungsten putty | Profile ±0.2 mm; spar on 25 % c ±0.1 mm; twist < 0.2°; **set of 4 matched within ±0.02 g, CG at 25 % c ±0.3 mm** (G6.3 balance ≈ 0.025 g per plane at R 110) | CF fabric/epoxy: TNT Ecomp, IndiaMART sellers (stock); XPS local; Rohacell via Evonik India distributor (2–3 weeks); tubes TNT Ecomp / Indian Robo Store (3–7 days). Mould made in house |
| **Frame**: 2 side plates (3-arm stars), 3 standoffs, 3 stiffening struts, motor pad | Upper plate sandwich 0.3/14/0.3 (14.6 mm, motor pad included) round the cartridge, dense-core pad root and a cartridge lug pair bonded to both pad skins; lower plate 0.3/12/0.3; skins 3K CFRP, cores Rohacell 51 class; standoffs pultruded CFRP 6 × 5; struts CFRP 4.5 × 2.5 from an Al collar on the cartridge to Al feet on the standoff tops; motor on 4 Al M3 standoffs (Ø5.5 × 32.8 mm) | One flat vacuum-bagged panel gives both plates → outsourced CNC router (compression cutter, extraction) → edge sealing → potted Al inserts/compression sleeves → standoffs cut and bonded in a length jig, then **bolted** (removable); struts bonded into collar and feet in the frame jig | Standoffs matched within 0.05 mm (plate parallelism ≤ 0.2 mm); insert positions ±0.1; strut lengths matched within 0.1 mm; **module bolted at both side plates**. The struts hold the cartridge: frame compliance 0.005 mm/N instead of 0.27 mm/N | 0.5 mm CFRP plate: Carbonmatrix (IndiaMART) / TNT Ecomp; CNC routing: Karkhana.io or local router shop (5–7 days); 6 × 4 tube in stock (₹417–999/m) |
| **Shaft** + main bearings + cartridge | Roll-wrapped CFRP tube **20 × 17.5** × ≈ 370; 2 × **SKF 61804-2RS1** 20 × 32 × 7 at **70 mm span**; Al 6061-T6 cartridge **L 77, OD 35** | Tube cut to length, journals lapped; cartridge turned **with both bearing seats in one set-up**; bearings on Loctite 638 (shaft) / 641 (housing); Al seat sleeve or bonded fit on the CFRP | Journal 20 −0.005/−0.025; housing Ø32 H7; **seat coaxiality ≤ 0.01 over the 70 mm bearing spacing**; run-out ≤ 0.03 mm TIR; axial play 0.1–0.2 mm with wave-washer preload | Tubes TNT Ecomp (3–7 days); SKF 61804-2RS1 via Moglix (SKF India, availability on request: order first); cartridge at a local job shop |
| **Hub** (upper + lower) and spiders | Al 6061-T6 rings (bonded); spiders sandwich 0.5/6/0.5 CFRP + Rohacell 51 (4P resonance fix); iglidur J flange bushings (greased) | Hubs turned; spiders CNC-routed **both in one program**; bushings pressed; hubs bonded to shaft and spiders **in the rotor-cage jig** | Hub bore 15.1 ±0.02 (bond gap 0.05); **pivot circle R 110 ±0.05, upper/lower spiders coaxial within 0.05, spars parallel to the axis 0.05 over 250 mm**; bushing housing Ø11 H7 | Al bar: any job shop; igus India (1–2 weeks) |
| **Pitch mechanism** (vectoring turntable, eccentric, actuator) | PA-CF (Bambu PAHT-CF) turntable with **m 0.8 68T** rim, three web windows, Al insert; hardened ISO 8734 **Ø4** dowel; SKF 61800-2RS1; 15T m 0.8 pinion; **Pololu #5200** 380:1 gearmotor with encoder + **DRV8838** driver + hall index | FDM 0.2 mm nozzle, dried filament, annealed; insert pressed; pin light press; gearmotor in a clamped cradle on slotted holes; hall magnet bonded in the turntable | Eccentric pin bore at e = 14.00 ±0.02 (slot 10–16 mm, pre-set **12.4 mm** static for **2490 rpm** rated (`cad_v21_1_report.md`)); Ø19 M7 bearing seat; gear centre distance 33.2 +0.05/+0.10 (backlash 0.05–0.1); hall gap 1.5–2.5 mm | Filament: in-house printer or Think3D / 3Ding; dowels Unbrako via Moglix; **Pololu #5200 import (1–2 weeks + customs)**; DRV8838 Tenettech / robu.in (stock) |
| **Linkages** (cranks, crank pins, rods, rod-eye bearings) | Cranks Al 7075-T6 **10 × 4.5**, bonded and cross-pinned to the spar; crank pins **Ø4 hardened dowel** with thread + e-clip; rods CFRP 6 × 1.5 from 1.5 mm QI plate with bonded eye bosses; **MR84ZZ** (eccentric end) and **684ZZ** (crank end) | Cranks VMC-milled 4-up, bonded and cross-pinned to the spar; pins turned on the college lathe; rods CNC-routed, eyes reamed Ø8 H7, bearings bonded **in the rod-length jig** | **Rod centre distance 115.08 ±0.05 mm** (0.2 mm ≈ 0.5° pitch); crank c-c 25.00 ±0.02; pin hole Ø3 H7; MR84ZZ stack on the Ø4 m6 pin with 0.2 mm spacers; pitch schedule +45.7° / −27.1° ±0.5° at check | 7075 plate and CNC: Karkhana.io / VMC shop (5–7 days); 684ZZ / MR84ZZ local or Moglix (3–7 days); EZO import as fallback |

Drive (motor, belt, ESC) is catalogue: T-Motor Velox V2812 KV925 (Electropi, thin stock: long lead), **Gates 2MGT 12 mm 130T** belt (made to width, long lead: order first), **88T** PA-CF shaft pulley (printed, 14 mm face), hubless 16T 7075 pulley (M5, seated on the bell; V2812 shaft 14 mm per the T-Motor drawing), iFlight BLITZ E55 Single, 55 A (import).

## 2. Assembly sequence (difficult steps marked ⚠)

| Step | Operation | Fixture / check | Difficulty and mitigation |
|---|---|---|---|
| SA1 | Blades: cut core, lay up and cure in the mould, trim, weigh, CG-trim (×4 + spare) | Mould T1, knife-edge CG fixture | ⚠ **Mass matching to ±0.02 g and CG on the pivot.** This is the most skill-dependent step. Mitigation: closed mould with fixed resin quantity, weigh after cure, LE ballast pocket |
| SA2 | Rotor cage: press bushings into spiders; bond hubs to shaft and spiders; insert blade+spar through both spiders; bond the 88T pulley; grease pivots | **Rotor-cage jig F5** (spiders 258 mm apart, mandrel, dummy spars on R 110) | ⚠ **Coaxiality and parallelism of the 8 pivot bores** (0.05 mm). Mitigation: spiders cut in one CNC program, bonded in the jig so the jig sets the geometry rather than the adhesive |
| SA3 | Linkage: press and nut crank pins; bond rod-eye bearings in rods; clamp cranks on spars at the gauge angle; fit rods and e-clips | Rod jig F7, crank-angle gauge F8 | ⚠ **Crank angle sets pitch zero.** Set with gauge F8, verify in step F6 |
| SA4 | Upper plate: motor pad bonded; cartridge bonded + screwed; two 61804 pressed with inner spacer; collar on the cartridge top; motor on 4 Al M3 male-female standoffs (32.8 mm, matched within 0.05 mm; slotted holes); hubless 16T pulley threaded onto the motor shaft | Arbor press, dial gauge | ⚠ **Bearing-seat coaxiality over 70 mm.** Machine both seats in one set-up; check run-out on a mandrel |
| SA5 | Lower plate: spigot; 61800 + wave washer; turntable with insert, pin and magnet; Pololu gearmotor + pinion + DRV8838; hall sensor; encoder homing and ±180° check | Backlash feeler, actuator bench test | Gear backlash on a printed rim. Slotted actuator holes |
| SA6 | Standoffs: bond end plugs in the length jig | Jig F6 | Length matching ±0.05 |
| F1 | Slide SA4 over the shaft (Loctite 638), set axial play with shims and wave washer | Feeler / dial gauge | — |
| F2 | ⚠ **Drop the 4 rod-eye bearings over the eccentric pin in order (rod 4 bottom … rod 1 top) with 0.2 mm spacers, then fit the e-clip** | Rotor hung from SA4 in a stand | Blind, stacked fit under the rotor. Mitigation: the stand holds the rotor; spacer washers are pre-threaded on a pilot pin |
| F3 | Bolt the 3 standoffs between the plates, then bond the 3 struts between the collar and the standoff feet | Parallelism check; frame jig holds the strut ends | Struts go in last, with the frame square, so they lock the geometry rather than distort it |
| F4 | Fit the Gates belt and tension it via the motor slot | Span-deflection gauge | — |
| F5 | Wiring (no wire inside the r 152 mm sweep circle) | Visual | — |
| F6 | ⚠ **Pitch-schedule check by hand at eccentric 0/90/180/270°** (+45.7 / −27.1 ±0.5°); set the eccentric to its pre-set (12.4 mm static for 2490 rpm) | Digital angle gauge | Correct by re-setting the crank angle, never by bending rods |
| F7 | Static then two-plane dynamic balance to G6.3 (≈ 0.025 g per spider at R 110); run-up in 100 rpm steps to the 2 400 rpm rating (limit 2 420) | Balance rig (accelerometers + eRPM/IR) | ⚠ **Balance plus the eccentricity drift with rpm** (`FEA_report_v19_netload.md` §4). Trim the slot on the rig |

## 3. How DFMA changed the design

| Category | Change | From → to | Effect |
|---|---|---|---|
| **Simplification / part-count reduction** | Stand-type rotor with lower axial support replaced by a rotor **cantilevered from the drive end** | v15 242 solids, 2.19 kg → v16–v18 **51 solids**, 461 g | Removes the lower support that the rod sweep made impossible to tie to the frame (v14/v15) |
| Simplification | One stationary eccentric pin drives all 4 rods; the turntable rotates it for vectoring | — | A single actuator gives 360° vectoring; no rotating eccentric ring and no ring bearing |
| Simplification | Identical parts ×4 (blade, spar, crank, rod, bushings ×8); crank pins differ only in length | — | One mould, one CNC program per part, interchangeable spares |
| Simplification | Both spiders from one CNC program; both side plates from one sandwich panel | — | Shared datum: pivot geometry comes from the machine, not from assembly |
| Simplification | Belt drive (2MGT 88T/16T, 12 mm) instead of spur gears | — | Tolerant of centre-distance error (slotted motor), quieter, no gear lubrication |
| Simplification | Printed PA-CF turntable and shaft pulley | — | Complex shapes with no tooling; design iteration in hours |
| Standard parts | Catalogue bearings (61804, 61800, MR84, 684), ISO 8734 dowel, iglidur bushings, M2–M3 hardware only | — | No custom bearings or special fasteners |
| **Tolerances driven by function** | Pivot circle R 110 ±0.05, rod length ±0.05 (pitch ±0.5°), bearing-seat coaxiality 0.01 | — | Tight tolerances only where they control pitch, balance or bearing life; everything else ±0.1–0.2 |
| Tolerance → jig | Rotor-cage jig, rod-length jig, crank-angle gauge, standoff jig | — | Shifts precision from operator skill to fixtures |
| **Risk reduction** | Eccentric pin **Ø4 hardened dowel**, 7 mm engagement in Al (v21.1 PIN4; Ø5 in v19–v21) | 107 MPa at 60 N, FOS 3.59 | Fatigue margin (R10) kept at the lighter pin |
| Risk reduction | Spider sandwich core 4 → 6 mm | 4P margin 3 % → 30 % | Resonance avoided for +1.1 g |
| Risk reduction | Plain rod eyes → **MR84ZZ / 684ZZ** bearings | p·v 2–5× limit → L10 ≥ 2 100 h | Wear failure avoided |
| Risk reduction | Dry → **greased** iglidur pivots, bushings 4 → 8 mm long | p·v 0.54 → 0.27 (dry 0.34 limit); greased SF 1.4 at 2290 rpm | Pivot wear |
| Risk reduction | Main bearings 20 → **50 mm apart** (cartridge 55 mm) | L10 149 → 1 306 h (steady) | Net rod-resultant load (FEA v19) |
| Risk reduction | Eccentric slot 12–16 → **10–16 mm** with a 12.4 mm static pre-set (v21.1), rated 2 490 rpm (governor ± 25) | Fold speed < rated → ≈ 2 980 rpm at +25 % compliance (v21.1) | Eccentricity runaway under the rod resultant |
| Risk reduction | Threaded crank pins with e-clips instead of plain dowels; potted inserts in sandwich; standoffs bolted, not bonded | — | No walking pins (PAPER_0401), no core crush, frame can be taken apart |
| Risk reduction | Hall index + multi-turn servo instead of a ±60° PWM servo | ±13° → 360° at the turntable | Vectoring actually achievable; homing at power-up |
| Mass (design for weight) | Round 1: lighter blade skin, Ti screws, 7075 pinion, smaller upper hub, shorter wiring, smaller ESC capacitor, cartridge dropped through the plate. Round 2: turntable windows, thin-skin/thick-core lower plate, trimmed motor leads, 2 mm rods, hollow spigot, Ti M2 hardware, thinner-wall standoffs, thinner-wall spars | Mass cuts paid for the FEA-driven structure (v20 468.4 g); v21.1 adds 42 g for a stiffer 20 mm shaft, 61804 bearings at 70 mm span, motor standoffs and a 12 mm belt for 2490 rpm, and takes 18 g back with M2, M4, PIN4, ROD15, thinner struts and a hubless 16T pulley (net +25 g, including the 1 g eccentric stop) | **v21.1 502.6 g: T/W 2.97 at 14.68 N, 2.680 at the 13.21 N low edge**; every cut keeps its part at FOS ≥ 2 |
| Rejected after DFMA check | Bridge support over the eccentric pin | 24/24 sweep steps collide | Kept a cantilever pin (topologically unavoidable) |

## 4. BOM summary (for the report)

| Group | Main items | Mass (g), CAD v21.1 | Prototype cost (₹) | Per module, 5-off (₹) |
|---|---|---|---|---|
| Rotor structure | 4 blades, 4 spars (8 × 6.4), 2 spiders + boss doublers, 2 hubs, shaft (20 × 17.5), 8 bushings | 167.8 | 15,640 | 7,856 |
| Pitch linkage | 4 cranks (10 × 4.5), 4 Ø4 crank pins, 4 rods (1.5 mm), 8 rod-eye bearings (684ZZ + MR84ZZ) | 36.1 | 6,508 | 3,328 |
| Frame | 2 side plates, motor pad with dense-core root, 3 standoffs (6 × 5), 3 struts (4.5 × 2.5) + collar + feet, cartridge (L 77), 4 motor standoffs, spigot | 112.7 | 14,742 | 6,952 |
| Bearings (shaft, turntable) | 2 × SKF 61804-2RS1, 61800-2RS1 | 41.0 | 3,671 | 2,871 |
| Drive | V2812 KV925, BLITZ E55 ESC, Gates 12 mm 130T belt, 88T PA-CF / 16T hubless 7075 pulleys | 100.9 | 10,500 | 9,346 |
| Vectoring | Pololu #5200 (380:1; mass 11.0 g estimate, family basis, weigh on receipt [HYP]) + DRV8838, turntable + Al insert, Ø4 pin, 7075 pinion, output shaft, hall index | 29.1 | 6,016 | 5,256 |
| Wiring, fasteners, adhesive | Ti/A2 screws, inserts, wiring | 17.5 | 2,100 | 1,550 |
| Import duty and freight | customs + IGST + courier on imported catalogue parts (Pololu, BLITZ E55, MR84ZZ, iglidur, pinion) | — | 5,754 | 4,057 |
| Consumables | resin, adhesives, retainers, bagging, putty, grease | — | 12,308 | 2,522 |
| Tooling (NRE) | blade mould, jigs, balance rig, hot-wire cutter | — | 8,000 | 3,800 |
| **Total** | | **505.1 (CAD v21.1; T/W 2.97 at 14.68 N central, 2.680 at the 13.21 N low edge, 2490 rpm)** | **85,239** | **47,538** (₹2.38 lakh for 5) |

Mass from `cad/cyclorotor_v21_1_mass_breakdown.csv` (79 solids + purchased items; CSV 10:50 with the eccentric stop); costs from `BOM_v21_1.csv`. Details in `mass_ledger_v21_1.md`. Labour (≈ 45 h for the first module) is not in the cash totals.
