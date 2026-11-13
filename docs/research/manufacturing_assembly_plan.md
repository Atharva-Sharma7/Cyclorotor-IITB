# Manufacturing and Assembly Plan: CAD v21.1 Module (Stage 2 Deliverable 9)

Date: 2026-11-13, revision 3. This revision covers the final design, CAD v21.1 (`cad_v21_1_report.md`, `design_point.json`), and replaces revision 2, which was written for the v18/v19 module.

**Design point and main parts:**
- 83 solids; 505.1 g (CAD rev 6, CSV 12:14, with the spar root plugs and the adjustable eccentric stop; rev 5 was 502.6 g); rated 2480 ± 25 rpm (`design_point.json`, final);
- shaft: CFRP 20 × 17.5, on two SKF 61804-2RS1 bearings at 70 mm span;
- drive: Gates 2MGT 12 mm 130T belt on an 88T PA-CF / hubless 16T 7075 pulley pair, motor on 4 Al M3 standoffs, T-Motor V2812 KV925 motor, iFlight BLITZ E55 ESC;
- actuator: Pololu #5200 380:1 gearmotor with encoder and DRV8838 driver (380:1 chosen over 298:1 for a 2.1× margin to the max-efficiency point);
- eccentric: Ø4 pin with MR84ZZ bearings at the eccentric end and 684ZZ at the crank end;
- strut-stiffened frame.

**Cross-references:**
- Part ids match the CAD solid names and the rows of `BOM_v21_1.csv` (cost, supplier) and `mass_ledger_v21_1.md` (mass).
- The official drawings are `cad/drawings/CycloDrone-M2_RevV21.1/` sheets 1–9.
- Tolerances follow ISO 286-1 and `mechanical_design_research.md` §8; balance grades follow ISO 21940-11.

All values are design intent. Stage 2 is a report-only submission, so nothing here has been built or measured yet.

## 1. Make/buy split and part count

| Class | Unique parts | Pieces | Mass (g) | Who |
|---|---|---|---|---|
| Composite, made in house | 8 (blade, 2 spiders, 2 side plates, motor pad, pad root, boss doubler) | 14 | 122.6 | team, vacuum bag in the college lab; CNC routing outsourced |
| CFRP tube/strip, bought and cut | 6 (spar, shaft, standoff, rod, strut, spar root plug) | 19 | 107.5 | team (cut, bond); rods CNC-routed |
| Machined metal | 11 (crank, 2 hubs, cartridge, spigot, crank pin, actuator output shaft, turntable insert, strut collar, strut foot, hubless 16T pulley) | 19 | 79.1 | outsourced CNC (Karkhana.io or a local VMC/lathe shop); pins on the college lathe |
| PA-CF FDM | 2 (turntable 68T, shaft pulley 88T) | 2 | 17.5 | in-house Bambu printer or print service |
| Bought, used as supplied | motor, actuator, 3 shaft/turntable bearings, 8 rod-eye bearings, 8 bushings, eccentric dowel, eccentric-stop set screw + jam nut, 4 motor standoffs, 7075 pinion; ESC, wiring, belt, fasteners, hall index | 29 solids + 5 purchased items | 178.4 | catalogue |
| **Total (CAD v21.1 rev 6)** | | **83 solids + 5 purchased** | **505.1** (CAD prints 505.1) | |

The number of unique made parts is kept low on purpose:
- both spiders come from one CNC program;
- all four blades, spars, cranks and rods are identical;
- the crank pins differ only in length;
- the three standoffs, struts and strut feet are identical.

## 2. Manufacturing process per part

### 2.1 Blades (Blade_1..4): foam core + 2-ply CFRP skin over the 8 × 6.4 spar
1. **Core:** hot-wire cut (tool T4) NACA 0015, c = 70 mm, from XPS (prototype) or Rohacell 31 IG-F (flight).
   - Use aluminium templates offset inward by the skin thickness.
   - Cut 270 mm long and trim to 250 after cure.
   - Drill the spar channel Ø8.1 at 25 % c through a guide tube in a printed cradle.
2. **Spar:** cut the custom roll-wrapped 8 × 6.4 tube to 287 mm with a diamond wheel, keeping the ends square within 0.1 mm. Scuff with 120 grit and degrease with IPA.
   - **Spar root plug (CAD rev 6):** cut 4 × 20 mm from the pultruded 6.45 × 4.01 tube, sand the OD to **Ø6.35 h9** (bond gap 0.025–0.04 mm per side in the Ø6.4 bore), abrade and wipe with IPA.
   - Butter the plug and the bore with **3M DP490** (or Loctite EA 9466) from the 2:1 cartridge (applicator E3) and push it in with the **plug-depth rod F10** until its face is **flush with the blade-root plane (z 4 → 24, inside the blade)**, where the FEA root peak sits. Wipe the squeeze-out from the bore, cure 24 h at room temperature before layup.
   - Weigh the spar before and after: plug + bond ≈ 0.65 g each (plug 0.61 g CAD).
3. **Layup (wet, in the closed mould T1):**
   - Release with wax plus PVA.
   - Lay 2 plies of 1K/spread-tow fabric per mould half: outer ply at 0/90, inner ply at ±45 for torsion.
   - Close the mould on the core with the spar through both mould-end locating bushes. This fixes the spar axis to the mould datum at 25 % c.
   - Vacuum-bag at −0.8 bar, cure 24 h at room temperature, then post-cure 60 °C × 4 h.
4. **Trim** the flash with a sanding block, using extraction and a respirator. Seal the span ends with micro-balloon epoxy.
5. **Mass and CG (inspection I-3):**
   - Weigh each blade to 0.01 g and match all four within ±0.02 g.
   - Find the chordwise CG on the knife-edge fixture (T3).
   - Add tungsten putty in an LE pocket until the CG is at 25 % c ±0.3 mm, on the pivot axis.
   - Record each blade's mass and ballast.
   - Weigh the first blade before the set is made: the blade build is the largest as-built risk in the mass ledger (0 to +6 g).

Process tolerances: profile ±0.2 mm (mould); spar position relative to the profile ±0.1 mm (mould bushes); twist < 0.2° over the span.

### 2.2 Sandwich panels: spiders (0.5/6/0.5), upper plate (0.3/14/0.3, motor pad included), lower plate (0.3/12/0.3)
1. **Lay up flat panels on a glass plate:**
   - Skins are bought CFRP plate (0.5 mm for the spiders, 0.3 mm for the side plates), bonded to a Rohacell 51-class core.
   - Use laminating epoxy thickened 5 % with micro-balloons, about 150 g/m² per face.
   - Vacuum-bag at −0.6 bar (more crushes PMI foam at room temperature), then post-cure 60 °C × 4 h.
   - **Panels:** one spider panel (500 × 260 mm) gives both spiders. The upper and lower plates have different core thicknesses (14 and 12 mm), so each has its own panel.
   - **Motor-pad root:** the dense-core root insert (to s = 42) goes into the upper-plate core before layup. The 30° cartridge lug pair is bonded to both skins.
2. **CNC route** (outsourced, 3 mm compression cutter, dust extraction or a wet router):
   - Cut both spiders **in one program**, so the eight pivot bores share one coordinate system: pivot circle R 110 ±0.05 mm, angular position ±0.05°.
   - Rough the bores 0.3 mm undersize.
3. **Ream and drill:**
   - Spiders: bushing bores to Ø11 H7; hub bore Ø20.1 (bond gap).
   - Upper plate: cartridge bore for the OD 35 cartridge, plus the 18 mm motor-pad bore.
   - Both plates: standoff holes Ø3.2 and insert holes.
4. **Edge sealing:** wipe thin epoxy on all cut edges and bore walls, so the open core does not crush or absorb moisture.
5. **Inserts:** over-drill the core under each screw point with an undercut tool, fill with epoxy + flox, and pot the Al inserts and compression sleeves flush.
6. **Boss doublers:** bond the four Ø25 × 0.5 CFRP doublers on the lower-spider bosses. If the FEA sub-model asks for them, the upper spider gets the same doublers (≈ +1 g; `cad_v21_1_report.md` §6).

### 2.3 CFRP tubes and strips
| Part | Stock | Operations | Key tolerance |
|---|---|---|---|
| Spar_1..4 | 8 × 6.4 roll-wrapped (custom), 1 m | cut 287, square ends, scuff | length ±0.2; OD measured and sorted for the bushing fit |
| MainShaft | **20 × 17.5** roll-wrapped, 1 m | cut **364** (lower hub to 3 mm above the 88T pulley); check the OD at both journals; if > 20.000, lap with 400 grit on a lathe to 20 −0.005/−0.025 | run-out ≤ 0.03 mm TIR over the 70 mm bearing span |
| Standoff_90/210/330 | 6 × 5 pultruded, 1 m (2 per tube) | cut to the drawing-sheet-1 length (≈ 357 mm, 8.6 mm longer than v21 for the thicker upper plate); bond Al end plugs in jig F6 | all three matched within 0.05 mm, to keep the plates parallel |
| Strut_90/210/330 | **4.5 × 2.5** CFRP tube | cut to length; bond into the Al collar and feet in the frame jig | lengths matched within 0.1 mm |
| Rod_1..4 | **1.5 mm** QI CFRP plate | CNC-route 6 × 1.5 strips with bonded eye bosses (4 mm crank end, 3 mm eccentric end); ream the eyes to Ø9 H7 (684ZZ, crank end) and Ø8 H7 (MR84ZZ, eccentric end); bond the bearings with Loctite 638 in jig F7 | centre distance 115.08 ±0.05 (jig F7); 0.2 mm error gives ≈ 0.5° of pitch |

### 2.4 Machined metal parts (outsourced CNC unless noted)
| Part | Material | Process | Critical features |
|---|---|---|---|
| Crank_1..4 | 7075-T6, 5 mm plate | VMC-mill 4-up to 10 × 4.5; deburr; edge radius 0.3 (fatigue); ream the spar bore; **bond and cross-pin (Ø1.5) to the spar** | spar bore 8.05 +0.02/0; pin hole Ø4 H7; centre distance 25.00 ±0.02 |
| UpperHub, LowerHub | 6061-T6 bar | lathe; OD 27 | bore **20.1** ±0.02 (bond gap 0.05); face square to the bore within 0.02 |
| BearingCartridge | 6061-T6 bar | lathe: **L 77, OD 35 lands / relief OD 34, lands 8**; **both 61804 seats in one set-up, centres 70**; 3-lug flange at r 26.5 | **Ø32 H7** (+0.025/0); seat coaxiality ≤ 0.01 over 70 mm. This is critical, because the rotor is cantilevered from these seats |
| StrutCollar, StrutFoot ×3 | 6061-T6 | lathe + mill; collar lugs at r 25.5 | strut sockets coaxial to the strut line ±0.2° |
| TurntableSpigot | 6061-T6 bar | lathe; M3 tapped base; hollow | Ø10 k6 (+0.010/+0.001) for the 61800 inner ring |
| TurntableInsert_6061 | 6061-T6 | lathe + mill; knurled OD pressed into the PA-CF disc | Ø19 M7 bearing seat; **eccentric slot 10–16 mm for the Ø4 pin, bore 4 H7**, pre-set at 12.4 mm; M3 tapped hole for the adjustable eccentric stop (set screw + jam nut) |
| CrankPin_1..4 | Ø4 hardened dowel (≥ 50 HRC) | college lathe: cut to the rod-layer lengths (drawing sheet 5); M2.5 thread at the crank end; e-clip groove at the rod end | Ø4 **m6** (press fit in the crank, rev 6) |
| ServoOutputShaft | Ø3 silver steel | lathe; flat for the pinion; coupling to the Pololu 3 mm D-shaft | Ø3 h6; run-out ≤ 0.03 |
| ServoPinion_m0.8_15T_7075 | bought 7075-T6 hard-anodised pinion | re-bore to 3 H7; set screw onto the D-flat | run-out ≤ 0.03 |

### 2.5 PA-CF printed parts (Bambu PAHT-CF)
- **General:** dry the filament for 8 h at 80 °C. Print with a 0.4 mm hardened nozzle (0.2 mm for gear and belt teeth) at 100 % infill, discs flat on the bed so the teeth lie in the strong XY plane. Anneal at 80 °C × 2 h after printing, then re-measure the bores.
- **VectorTurntable_Gear:**
  - Spur rim **module 0.8, 68T** (pitch r 27.2), meshing with the 15T 7075 pinion: 4.53 : 1, centre distance 33.2 mm.
  - Lewis stress 32 MPa against 92 MPa in XY (`component_selection.md` §4).
  - Print the central pocket 0.15 mm undersize and press in the Al insert with Loctite 638.
  - Print a Ø3.1 pocket at r ≈ 20 mm for the hall-index magnet, bond the magnet in and mark its polarity.
- **ShaftPulley_2MGT_88T:**
  - 88T 2MGT profile (PD 56.02), **14 mm face** with flanges for the 12 mm belt; bore 20.05.
  - Bond to the shaft and add a Ø1.5 cross-pin as a backup. The shaft torque is 1.32 N·m (343.4 W at 2480 rpm), which gives 0.15 MPa on the ≈ 880 mm² bond against ≈ 5 MPa allowable [CALC].
  - Confirm the tooth profile with the Gates distributor when the belt is ordered.
- **Motor standoffs** (bought, not printed): 4 Al M3 male-female standoffs Ø5.5 × 32.8 mm, faced to length and matched within 0.05 mm, on the V2812 Ø19 square pattern (two in the motor-arm plane). FOS 4.9 at ±311 N per post (drivetrain-select). They lift the motor so its pulley sits in the belt plane (z 347–361). They replaced the 18.4 mm PA-CF riser in the 08:36 re-export.

## 3. Tolerances and fits

| Interface | Nominal | Fit / limits | Assembly method | Why |
|---|---|---|---|---|
| 61804-2RS1 outer ring in BearingCartridge | Ø32 | H7 (+0.025/0) / bearing 0/−0.011, so slip to light transition | Loctite 641 | the load direction is fixed in the frame, so the outer ring may be loose; the retainer stops creep |
| 61804-2RS1 inner ring on MainShaft (CFRP) | Ø20 | shaft 20 −0.005/−0.025; bearing bore 0/−0.010 | Loctite 638 (gap fill) | the rotating load on the inner ring needs it locked; a CFRP tube cannot be ground to k5, so the retainer replaces interference |
| 61804 pair spacing and preload | centres 70 | Al spacer tube between the inner rings (length to the cartridge shoulder spacing ±0.02); 20 mm wave washer; axial play 0.1–0.2 mm without the washer | 0.1 mm shims | the 70 mm span carries the rod-resultant moment with the cantilevered rotor (`design_margin_study.md` §9.4) |
| 61800-2RS1 inner ring on TurntableSpigot | Ø10 | k6 / bearing bore, light interference | press + Loctite 638 | rod loads rotate at 1P relative to both rings |
| 61800-2RS1 outer ring in turntable insert | Ø19 | M7 (0/−0.021) | press + Loctite 641; 10 mm wave-washer preload; grease | rotating load on the outer ring; preload against false brinelling |
| PivotBushing in spider | Ø11 | housing H7 (+0.018/0); iglidur press-fit interference per igus | press with a stepped mandrel; Loctite 638 on the flange | the press fit closes the bushing ID to its running size |
| Spar in PivotBushing (running) | Ø8 | spar 8 h9 (0/−0.036) after sorting; bushing ID after pressing ≈ E10 | **greased** (lithium/PTFE) at assembly and every session | p·v ≤ 0.63 MPa·m/s at 2480 rpm [CALC: 0.49 at 2290 scaled with rpm³, before the lighter v19–v21 blades] against ≈ 0.68 greased; clearance 0.025–0.10 mm |
| Crank on spar | Ø8.05 | bond gap 0.025 + Ø1.5 cross-pin | structural epoxy cured in gauge F8, then drill and pin | the spar wall is 0.8 mm, so a clamp would crush it; crank Goodman factor 1.52 |
| Crank pin in crank (rev 6) | Ø4 | **H7 (4.000–4.012) / m6** press fit (p6 also allowed), 0.5 × 45° chamfer at the bore exit on the pin face only; M2.5 nut kept as backup | **Loctite 648** on the pin, Loctite 243 on the nut | Goodman 1.63 at the bonded pin-exit edge; positive retention against walking pins |
| 684ZZ outer ring in rod eye (crank end) | Ø9 | eye 9 H7 reamed in the CFRP boss | Loctite 638 / epoxy | the load is fixed relative to the rod |
| 684ZZ inner ring on crank pin | Ø4 | pin h6 / bore 0/−0.008, transition | Loctite 641 (removable); e-clip | oscillating motion at 1P |
| Eccentric pin in turntable insert | **Ø4** | H7 / m6, transition; **7 mm engagement in Al** | light press + Loctite 638 | 107 MPa at 60 N on the CAD arm, FOS 3.59 |
| MR84ZZ outer ring in rod eye (eccentric end) | Ø8 | eye 8 H7 | Loctite 638 / epoxy | the load is fixed relative to the rod |
| MR84ZZ inner rings on eccentric pin | Ø4 | pin m6 (+0.012/+0.004) / bore 0/−0.008, light interference; slide-press the stack | Loctite 641; 0.2 mm spacer washers between the four inner rings (outer rings must not touch); e-clip | the load rotates relative to the pin (1 rev per rotor rev), so the inner ring must be fixed |
| Hubs on MainShaft, hubs to spiders | Ø20.1 / faces | bond gap 0.05 radial | structural epoxy, cured in the cage jig | larger bond area than v21 at the same torque |
| Pivot circle | R 110 | ±0.05 mm; upper and lower spiders coaxial within 0.05 | one CNC program + cage jig | pitch error and unbalance |
| Spar parallel to the rotor axis | 250 span | 0.05 mm | cage jig F5 | pitch uniformity |
| Blade-to-spider axial gap | 4.0 (CAD `C211_BLADE_GAP`) | ≥ 3.5 after assembly | feeler gauge | no rub under spar bending |
| Rod length | 115.08 c-c | ±0.05 | jig F7 at bonding | 0.2 mm ≈ 0.5° of pitch |
| Gear mesh, 68T turntable to 15T pinion (m 0.8) | centre 33.2 | +0.05/+0.10 (backlash 0.05–0.1) | slotted actuator holes | allows for printed-gear swell |
| **Gates 2MGT 12 mm belt, 130T (260.05 mm)** | **C 74.5** (slot ±2 mm) | tension per the Gates manual (span deflection ≈ 2 mm under ≈ 2 N [HYP]) | slotted motor mount on the standoffs | 88T/16T = 5.5 : 1; both pulleys aligned in the 347–361 mm plane |
| V2812 shaft in the hubless 16T pulley | Ø5 | pulley **bore Ø5 + M5 thread, seated on the bell hub face**; the 14 mm shaft engages 14 of the 14.1 mm (T-Motor drawing) | Loctite 243 on the thread; witness mark | full pulley engagement with no hub to slip |
| Hall index gap | magnet to sensor | 1.5–2.5 mm | sensor on a printed bracket on the lower plate | reliable trigger at slow turntable speed |

## 4. Fixtures and tooling
| Id | Fixture | Used in | Made from |
|---|---|---|---|
| T1 | 2-part blade mould with spar locating bushes at 25 % c | 2.1 | PA-CF/PETG print, epoxy-surfaced and sanded, or sealed CNC MDF |
| T2/F4 | Spider stack reaming plate (4 pivot bores + centre) | 2.2 | printed, with steel drill bushes |
| T2/F5 | **Rotor cage jig:** two end plates holding the spiders 258.0 mm apart (inner faces), a **Ø20** centre mandrel, four Ø8 ground dummy spars on R 110 | 5, SA2 | Al or printed plates on 3 steel rods |
| F10 | **Spar-root-plug depth rod** (rev 6): Ø6.0 ground rod with a set collar; sets each plug face flush with the blade-root plane (z 4) from the spar end per drawing sheet 5 | 2.1 step 2 | printed collar on a 6 mm silver-steel rod |
| T2/F6 | Standoff bonding jig: V-block with end stops at the drawing length | 2.3 | printed + Al angle |
| T2/F7 | Rod jig: two Ø4 ground pins at 115.08 c-c | 2.3 | Al plate, reamed |
| T2/F8 | Crank-angle gauge (sets the crank relative to the blade chord while the bond cures) | SA3 | printed |
| T2/F9 | Frame jig: holds the cartridge collar and the three standoff tops while the struts cure | SA4 | printed + Al pins |
| T3 | Blade knife-edge CG fixture; rotor balance rig (accelerometer + IR tacho + microcontroller) | 2.1, 6 | printed + electronics |
| T4 | Hot-wire cutter + NACA templates | 2.1 | NiCr wire, bench PSU, Al templates |
| T5 | Dial indicator 0.01 mm + magnetic stand: shaft run-out, axial play, eccentric pre-set and stop setting | 3, I-4, I-6, SA5 | bought (Rs 1,755); build equipment, not in the module cost |
| E3 | 3M EPX Plus II 50 ml manual applicator for the DP490 / EA 9466 cartridges | 2.1, SA2, SA3 | bought (Rs 11,179); build equipment, not in the module cost |
| T6 | Digital stroboscope 50–20,000 FPM: blade tracking and pitch at speed, rpm check against the 2480 ± 25 governor | I-8 | bought (Rs 9,191); build equipment, not in the module cost |

## 5. Assembly sequence

Each sub-assembly (SA) is built and inspected on its own. Final assembly goes top-down, so the rotor hangs from the upper bearing pair, as it does in flight (cantilevered from the drive end).

**SA1 Blades (×4 + 1 spare):** §2.1. Gate: inspection I-3 passed.

**SA2 Rotor cage** (in jig F5):
1. Press 4 PivotBushings into each spider, flange outboard.
2. Bond UpperHub and LowerHub to the MainShaft at their CAD heights, using spacer tubes on the mandrel. The lower hub face is at z = 0.
3. Place both spiders in F5 on the dummy spars and bond the hubs to the spiders (structural epoxy, 24 h). Remove the dummy spars.
4. Slide each blade and spar (SA1) through the upper bushings, through the blade gap and into the lower bushings. Check the 4 mm blade gaps at both ends and free rotation of each spar (< 5 N·mm by hand).
5. Grease each spar in its bushings and turn every blade through ±45° by hand to spread the grease.

**SA3 Pitch linkage:**
1. Coat each CrankPin with **Loctite 648** and press it into the Ø4 H7 crank bore (m6 press fit, from the chamfered pin face) on an arbor press, then nut it; the pin lengths match the rod layers (blades 1–4). Cure 24 h before the rods are loaded.
2. Bond each crank onto its spar end below the lower spider, with gauge F8 setting the crank-to-chord angle. After cure, drill and fit the Ø1.5 cross-pin.
3. Bond the bearings into the rod eyes in jig F7 (684ZZ at the crank end, MR84ZZ at the eccentric end). The jig holds the 115.08 mm centre distance.
4. Fit the rods, 684ZZ inner ring onto the crank pins with Loctite 641: rod 1 on top, then each rod in 5 mm steps down. Fit the e-clips.

**SA4 Upper plate group** (in frame jig F9):
1. Bond and screw the 77 mm BearingCartridge into the upper plate. Its lug pair goes to the pad root, and the cartridge hangs 8 mm below the plate.
2. Press in two SKF 61804-2RS1 with Loctite 641, with the inner spacer between them.
3. Fit the StrutCollar on the cartridge top. Bond the three 4.5 × 2.5 struts into the collar and the strut feet.
4. Screw the male ends of the 4 Al standoffs into the V2812 base (≤ 3.5 mm engagement, Loctite 243). Bolt the motor and standoffs to the motor pad with M3 through-bolts and washers into the female ends (no self-tapping), in the slotted mount.
5. Thread the hubless MotorPulley_2MGT_16T (7075, M5) onto the motor shaft with Loctite 243 until it seats on the bell hub face; check that it is centred on the 88T face. Trim the motor leads to length.

**SA5 Lower plate group:**
1. Screw and bond the TurntableSpigot to the LowerSidePlate. Press the 61800-2RS1 onto the spigot with the wave washer and grease.
2. Press the Al insert and the Ø4 EccentricPin into the VectorTurntable_Gear (magnet already bonded). Set the pin at the **12.4 mm static pre-set** with the dial indicator (T5), bring the M3 cup-point set screw (adjustable eccentric stop) up to the pin and lock it with the M3 jam nut (Loctite 243 on the nut). Press the gear onto the bearing.
3. Mount the Pololu #5200 (380:1) gearmotor in its clamped cradle, with the output shaft and 15T pinion. Set the gear backlash (§3). Wire the DRV8838 and the encoder.
4. Mount the hall sensor at a 1.5–2.5 mm gap.
5. Bench-check: home on the hall index, then command ±180° at the turntable with the encoder loop closed. Confirm 4.53 actuator turns per turntable turn.

**SA6 Standoffs:** bond the end plugs into the 3 standoffs in jig F6 and check that the lengths match (I-5).

**Final assembly:**
1. Turn SA2 shaft-up. Slide SA4 down over the shaft with Loctite 638 on the journals, then the wave washer and shims to 0.1–0.2 mm axial play.
2. Bond the **ShaftPulley_2MGT_88T** at its CAD height, 3 mm above the cartridge top, aligned with the 16T. Drill and pin it.
3. Hang the rotor and upper plate in a stand. Bring SA5 up from below and drop the 4 rod eyes over the EccentricPin in order (rod 4 bottom … rod 1 top), adding the washers and the e-clip.
4. Bolt the 3 standoffs between the plates (M3 × 8, Loctite 243) and bond the strut feet to the standoff tops. Check plate parallelism (I-6).
5. Fit the **Gates 2MGT 12 mm 130T** belt and tension it with the motor slot (C 74.5).
6. **Wiring:**
   - Motor → BLITZ E55 (on a standoff with ties; capacitor soldered at the power pads) → XT60. The motor phase current is ≈ 26 A at the rated point, so the ESC current limit is set for the 31.65 A high edge.
   - The DRV8838, encoder and hall leads run along a standoff to the off-module controller (Pi Pico 2).
   - No wire may cross the blade sweep circle (r ≤ 152 mm at 45° pitch).
7. **Pitch check (I-7):** turn the rotor by hand in 15° steps with a digital angle gauge on blade 1. Compare with the CAD:
   - +39.87° / −23.37° at the 12.4 mm pre-set;
   - +45.70° / −27.13° at e = 14.

   Tolerance ±0.5°. Repeat with the eccentric at 90/180/270°. Correct by re-setting the crank angle (F8), never by bending rods.
8. Balance (§6), then spin tests.

**Labour estimate per module, first build:**

| Task | Hours |
|---|---|
| Blades | 16 |
| Panels | 6 |
| Tubes, rods, standoffs and struts | 5 |
| Prints (machine time excluded) | 2 |
| Sub-assembly and final assembly | 10 |
| Balancing and checks | 6 |
| **Total** | **≈ 45** |

Later modules take ≈ 25 h once the jigs exist. At a notional Rs 300/h this is about Rs 13,500 for the first module and Rs 7,500 for each later one. Labour is **not** in the cash totals of `BOM_v21_1.csv`.

## 6. Balancing
The target is **ISO 21940-11 G6.3 minimum, G2.5 desired** at the rated **2480 rpm** (Ω = 259.7 rad/s). The rotating mass is **216.4 g** (CAD v21.1, including the 8 rod-eye bearings and the 88T pulley).

| Grade | e_per (µm) | U_per total (g·mm) | Per plane (spider) | Equivalent at R = 110 mm per plane |
|---|---|---|---|---|
| G6.3 | 24.3 | 5.2 | 2.6 | **0.024 g** |
| G2.5 | 9.6 | 2.1 | 1.0 | **0.009 g** |

[CALC] e_per = G × 1000 / Ω.

Steps:
1. **Component level:** match the blades within ±0.02 g with the CG on the pivot (I-3). Weigh the cranks, rods and crank pins and match each set within ±0.02 g. A 1 g mismatch at R 110 alone gives 7.4 N of 1P force at 2480 rpm.
2. **Static:** put the rotor cage (SA2 + SA3, before final assembly) on the shaft ends over two horizontal knife-edges. Add putty at the spider rims until the rotor stays put at any angle.
3. **Dynamic, two planes, in the module:**
   - Run up at 600, 1000, 1500, 2000 and 2480 rpm, passing quickly through any resonance on the Campbell diagram (`window_v21.py`, drivetrain-select).
   - Accelerometers go on both side plates. The once-per-rev signal comes from the ESC eRPM telemetry plus an IR mark on the pulley.
   - Use the influence-coefficient method: put a 0.1 g trial mass at the upper, then the lower, spider rim and solve for the correction masses.
   - Fix the corrections with tungsten putty under epoxy at the spider bosses.
4. **Acceptance:** 1P vibration at both plates below the G6.3 equivalent, and 1P force on the load cell below 0.5 N. Re-check after any blade change.

## 7. Inspection and test plan
| Id | When | What | Accept |
|---|---|---|---|
| I-1 | incoming | tube OD/ID (micrometer at 3 points); bearing part numbers (61804-2RS1, 61800-2RS1, MR84ZZ, 684ZZ); dowel hardness (file test); bushing size; **V2812 shaft diameter and thread, screw pattern**; Pololu encoder counts; belt width and tooth count | per §3; sort the spars into the h9 band by OD |
| I-2 | incoming and after making | **weigh every part** (0.01 g for blades, pins and rods; 0.1 g for the rest) and log it against `mass_ledger_v21_1.md` | update the ledger. CAD 505.1 g; **hard budget 508.4 g (T/W < 2.625 at 13.09 N above it, only 3.3 g over CAD): alarm as soon as the projection passes it**, then take mass back from blade ballast and the fastener and adhesive allowance |
| I-3 | after each blade | mass, chordwise CG, twist (blade on a surface plate, height gauge at both ends), tap test for voids | ±0.02 g set match; CG at 25 % c ±0.3 mm; twist < 0.2° |
| I-4 | after CNC | pivot circle R and bore spacing (pin gauges and calipers on a printed check plate); H7 bores with pin gauges; cartridge seat coaxiality on a mandrel | R 110 ±0.05; go/no-go; ≤ 0.01 |
| I-5 | after bonding | standoff and strut lengths matched; rod c-c 115.08 ±0.05; hub/spider bond fillets complete | per §3 |
| I-6 | after final assembly | shaft run-out at the lower hub ≤ 0.1 mm TIR (dial gauge); axial play 0.1–0.2 mm; plates parallel within 0.2 mm across the standoffs; blade gaps ≥ 3.5 mm; pulleys aligned | as stated |
| I-7 | after final assembly | pitch schedule by hand at eccentric 0/90/180/270° | +39.87 / −23.37 ±0.5° at the 12.4 mm pre-set |
| I-7b | before first spin | **motor bench duty test** (V2812 with no prop airflow): 5 min at the rated point (≈ 26 A phase, 82 % throttle), 60 s at the high edge; measure Ri and case temperature | case ≤ 80 °C [HYP] |
| I-8 | first spin | containment shroud and remote throttle. Ramp over 30 s to 1000 rpm, tap test, then 2480 rpm with the governor at ± 25 rpm. **Proof spin at 2604 rpm (1.05 × rated) for 60 s** before thrust tests. The usual 1.2 × proof is not used, because the fold limit is 2720 rpm (`design_point.json`) | no contact, no bond cracks, 1P within §6 |
| I-9 | every session | visual check of the bonds; pivot play by hand; **re-grease the pivots**; rod-eye bearing roughness by hand; pin e-clips; belt; fasteners. Log the hours and the motor temperature after each run | blade life limit 5 h until fatigue-tested |

## 8. DFM status at v21.1
Applied in the CAD since revision 2:
- Al turntable insert with a real bearing seat;
- 3-lug cartridge flange;
- m 0.8 68T/15T gear pair;
- rod-eye bearings in place of plain eyes;
- catalogue bearing masses;
- strut-stiffened frame;
- crank bonded and cross-pinned;
- Ø4 pin with MR84ZZ.

Still open:
1. **Upper-spider boss doubler** (≈ +1 g), if the FEA sub-model asks for it (`cad_v21_1_report.md` §6).
2. **V2812 shaft:** the T-Motor drawing gives a 14 mm shaft (closed in `cad_v21_1_report.md`). Check the M5 thread on the first motor before the pulley is tapped.
3. **Standard bushing size:** adopt the igus catalogue OD and flange for the 8 mm ID bushing, then re-run the clearance check.
4. **Belt profile:** confirm the 2MGT tooth form and 12 mm width with the Gates distributor before the 88T pulley is printed.

## 9. Schedule to the finale (from 2026-11-13)
| Week | Activities | Lead-time risk |
|---|---|---|
| 13–18 Nov | **Place the long-lead orders first (§9.1)**. Then tubes, plates, foam, bushings, dowels and fasteners. Send the CNC RFQ (cranks, hubs, 77 mm cartridge, collar, feet, spigot, insert, hubless 16T pulley, panel routing). Print the turntable, 88T pulley and jigs; make the blade mould | see §9.1 |
| 19–25 Nov | Lay up the sandwich panels and blades; route the panels; machined parts arrive; SA1–SA6 | CNC shop turnaround 5–7 days |
| 26 Nov–2 Dec | Motor bench test I-7b; final assembly; I-6/I-7; balancing. **Stage 2 report 2 Dec** | belt, 61804 pair, Pololu and ESC must arrive by 26 Nov; otherwise use the fallbacks in §9.1 |
| 3–12 Dec | Spin tests I-8, thrust tests, spare blade set, fix-ups | — |
| 13–15 Dec | Freeze. Pack the spares kit: 2 blades, 4 bushings, 2 rods with bearings, spare MR84ZZ/684ZZ, pins, e-clips, belt, spare ESC, grease, putty | — |
| 16–18 Dec | Finale | — |

### 9.1 Purchase lead-time list (order in this sequence)
Lead times are typical figures [HYP] unless the BOM row cites a stock note. "Need by" is the date the item enters assembly.

| Priority | Item (BOM part id) | Source | Lead time | Need by | Fallback if late |
|---|---|---|---|---|---|
| **1: long lead, order 13–14 Nov** | Belt_Gates_2MGT_12mm_130T (+1 spare) | Gates distributor India (cut to width from a sleeve) or import | 2–4 weeks [HYP] | 26 Nov | off-the-shelf 9 mm 260 mm/130T 2GT belt (bench only, lower rating) |
| **1: long lead** | VectorServo_Pololu5200 (Pololu #5200 380:1 + encoder cable) | Pololu direct, import | 1–2 weeks + customs | 26 Nov (SA5) | DRV8838 is stocked in India (Tenettech); for the motor, ask Indian Pololu resellers (stock varies) |
| **1: long lead** | MainBearing_61804-2RS1 ×2 (+2 spares) | Moglix (SKF India, Pune; availability on request) | 1–2 weeks [HYP] | 22 Nov (SA4) | imported 61804-2RS1 on Moglix (₹779; bench only until quality is confirmed) |
| **1: long lead** | ESC_iFlight_BLITZ_E55 (+1 spare) | iFlight store / resellers, import | 1–2 weeks + customs | 19 Nov (bench) | Hobbywing XRotor Micro 40A (India stock), bench only |
| **1: long lead** | Motor_V2812_KV925 + 1 spare | Electropi (4 in stock at listing) / robu.in | 3–5 days if stock holds; 2–3 weeks if import | 19 Nov (bench test I-7b) | iFlight XING2 3110 KV900 (import, 77 g) |
| 2 | RodEyeBearing_MR84ZZ ×4 (+4 spares), RodEyeBearing_684ZZ ×4 (+4), TurntableBearing_61800-2RS1 | local bearing dealer / Moglix | 3–7 days | 22 Nov (SA3) | EZO MR84ZZ import (cart2india 10-pack) |
| 2 | PivotBushing (iglidur J) ×8 (+8 spares) | igus India | 1–2 weeks | 20 Nov (SA2) | turn from iglidur J bar |
| 2 | Rohacell 51 IG-F core sheets (12 and 14 mm), dense pad-root core | Evonik India distributor | 2–3 weeks | 19 Nov (panels) | PVC foam 45–60 kg/m³ / XPS |
| 2 | Custom roll-wrapped spars 8 × 6.4 | TNT Ecomp / Indian Robo Store | 2–3 weeks | 19 Nov (blades) | stock 8 × 6 (+6.9 g; FOS rises) |
| **1: import** | SparRootPlug stock: DragonPlate pultruded tube .254 × .158 in × 24 in (+1 spare stick) | DragonPlate, import | 1–2 weeks + customs | 18 Nov (plugs bonded before blade layup) | none at the right size in India (6 × 4 is 0.35 mm under the bore); order with the 3M DP490 |
| **1: import** | 3M DP490 50 ml (+1 spare) and EPX applicator E3; Loctite 648 50 ml | RS Components UK (DP490), Henkel India / IndiaMART (648) | 1–2 weeks + customs; 648 2–5 days | 18 Nov | Loctite EA 9466 (Silmid UK) for DP490 |
| 3 | CFRP tubes 20 × 17.5, 6 × 5, 4.5 × 2.5; CFRP plates 0.3, 0.5 and 1.5 mm | TNT Ecomp / Indian Robo Store / Carbonmatrix | 3–7 days | 18 Nov | — |
| 3 | CNC parts (cranks, hubs, 77 mm cartridge, collar, feet, spigot, insert, hubless 16T pulley) and panel routing | Karkhana.io / local VMC | 5–7 days from drawing | 25 Nov | college workshop lathe for the turned parts |
| 3 | 7075 m 0.8 15T pinion, 4 Al M3 male-female standoffs, hall sensor + magnets, dowels, fasteners, grease, adhesives | rcmumbai / robu.in / Moglix / industrybuying | 2–5 days | 22 Nov | — |

## 10. Cost summary (from `BOM_v21_1.csv`, INR, revision 3)
| Block | Prototype (first module) | Small batch, per module (5 modules) |
|---|---|---|
| Parts (CAD solids) | 52,281 | 31,153 |
| Purchased (ESC, wiring, belt, fasteners, hall index) | 6,896 | 6,006 |
| Import duty and freight on imported catalogue parts | 5,754 | 4,057 |
| Consumables (resin, adhesives, retainers, bagging, putty, grease) | 12,308 | 2,522 |
| Tooling / NRE (mould, jigs, balance rig, hot-wire cutter) | 8,000 | 3,800 (NRE / 5) |
| **Total cash** | **85,239** | **47,538** (₹2,37,690 for 5) |
| Notional labour at Rs 300/h (not in the cash total) | 13,500 | 7,500 |

**Cost history:**
- revision 2 (v19 projected): Rs 61,229 / 32,602;
- v21: Rs 69,909 / 37,492;
- v21.1: Rs 85,239 / 47,538. The main increases are the SKF 61804 pair and the Pololu actuator, plus the import duty and freight row added in the listed-price pass on 13 Nov 2026. CAD rev 6 (12:14) added the spar root plugs, the listed DP490 structural adhesive (in place of the generic epoxy estimate) and Loctite 648 for the crank pins.

**Drive and actuation, per prototype module: ≈ Rs 23,967**

| Part | Rs |
|---|---|
| V2812 | 4,604 |
| BLITZ E55 | 3,196 |
| Gates 12 mm belt (quote pending) | 1,500 |
| 88T pulley | 700 |
| 16T hubless pulley | 500 |
| Pololu #5200 (380:1) + DRV8838 | 3,955 |
| m0.8 15T pinion | 743 |
| 61804 × 2 | 3,090 |
| 61800 | 581 |
| MR84ZZ × 4 | 1,484 |
| 684ZZ × 4 | 124 |
| Hall index | 100 |
| Import duty and freight on these parts (40 % of their imported list value) | 3,390 |

The spare motor, spare ESC and spare belt are not in the module total. Neither is the build equipment listed in the BOM (category `build_equipment`): Dial indicator 0.01 mm + flexible magnetic stand (Rs 1,755); Digital stroboscope / tachometer 50–20,000 FPM (Rs 9,191); 3M Scotch-Weld EPX Plus II manual applicator, 50 ml 1:1/2:1 (Rs 11,179); Rs 22,125 one-off for the whole build. Neither is the off-module controller (Pi Pico 2, ≈ Rs 517).

**Price basis (checked 13 Nov 2026):**
- **Catalogue parts carry listed prices**, with the URL in each BOM row: V2812, SKF 61804 and 61800, BLITZ E55, Pololu #5200, DRV8838, MR84ZZ, 684ZZ, iglidur JFM-0810, the hall sensor, the eccentric-stop screw and nut, the spar-root-plug tube (DragonPlate), 3M DP490 and Loctite 648. The m0.8 15T pinion is priced from a listed steel pinion (no 7075 one is listed).
- **Exchange rates:** USD 1 = Rs 94.03 and GBP 1 = Rs 124.46 (x-rates.com, 13 Nov 2026); SGD 1 = Rs 74.62 (BookMyForex, 15 Jul 2026, the latest dated rate found).
- **Import duty and freight** is one row at 40 % of the imported list value [HYP].
- **12 mm 130T 2MGT belt:** no listing exists for it. It is made to order, so it carries a ₹1,500 budget until the Gates/B&B quote arrives.
- **Made parts** (CNC, composite panels, prints, tubes), **wiring, fasteners and consumables** stay [HYP] estimates within `mechanical_design_research.md` §6.2. They need RFQs, and they are the largest uncertain blocks.

No module hardware has been bought yet, so no BOM price is backed by an invoice.
