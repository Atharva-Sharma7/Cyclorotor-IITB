# Manufacturing and Assembly Plan: CycloDrone-M2, CAD v21.3 (Stage 2 Deliverable 9)

Date: 2026-11-29, revision 4. Covers the final Stage 2 design, CAD v21.3 (`cad/v21_3/`, `cad/v21_3/design_point_v21_3.json`).

**Design point and main parts:**
- 112 solids; CAD module **530.8 g** (geometric 495.1 g + 35.7 g of purchased items), rotating 232.4 g; expected build **540.9 g**; governed **2495 ± 10 rpm** (watchdog 2515 rpm); thrust 14.84 N central (band 13.83-15.88 N) at 2485 rpm; T/W 2.797 / 2.607.
- Shaft: CFRP 20 × 17.5 on two SKF 61804-2RS1 bearings at 70 mm span, located axially by two 6061 rings between the upper spider and the pulley.
- Drive: T-Motor V2812 KV925 on 4 Al M3 standoffs, iFlight BLITZ E55 ESC, Gates 2MGT 12 mm 130T belt on an 88T PA-CF / hubless 16T 7075 pulley pair (5.5 : 1).
- Vectoring: Pololu #5200 380:1 gearmotor with encoder and DRV8838, in a bonded PA-CF cradle through the lower-plate tab, driving a 68T m 0.8 turntable gear through a 15T 7075 pinion (4.53 : 1).
- Pitch linkage: equal 27.5 mm Ø4 crank pins with bonded 6061 retainers; 2.0 mm QI CFRP rods with 684ZZ (crank end) and MR84ZZ (eccentric end) eye bearings; clamped Ø4 eccentric pin (collar, M3 tail, captive DIN 562 nut) in the 6061 turntable insert; adjustable M3 × 12 eccentric stop.
- Blades: NACA 0015, c 70, span 250, on 8 × 6.4 CFRP spars in igus XFM-0810-08 iglidur X flange bearings, with bonded 6061 spar stops; crank bonded and cross-pinned (Ø1.5 ISO 8734) to the spar.
- Frame: sandwich side plates, three CFRP standoffs, strut-stiffened upper cartridge; vehicle interface 6 × M3 at r 180 mm.

**Cross-references:**
- Part ids match the CAD solid names and the rows of `BOM_v21_3.csv` (cost, supplier) and `cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv` (mass).
- Drawings: `cad/drawings/CycloDrone-M2_RevV21.3/`, sheets 01-09.
- Tolerances follow ISO 286-1; balance grades follow ISO 21940-11.

## 1. Make/buy split and part count

| Class | Parts | Pieces | Mass (g) | Who |
|---|---|---|---|---|
| Composite, made in house | blade, 2 spiders, 2 side plates, motor pad, pad root, boss doubler | 14 | 122.8 | team, vacuum bag in the college lab; CNC routing outsourced |
| CFRP tube/strip, bought and cut | spar, shaft, standoff, rod, strut, spar root plug | 19 | 109.2 | team (cut, bond); rods CNC-routed |
| Machined metal | crank, 2 hubs, cartridge, cartridge lower lug, spigot, turntable insert, strut collar, strut foot, hubless 16T pulley, bearing spacer, 2 axial rings, spar stops, pin retainers, standoff plugs, eccentric pin, crank pins | 42 | 97.8 | outsourced CNC (Karkhana.io or a local VMC/lathe shop); pins and rings on the college lathe |
| PA-CF FDM | turntable 68T, shaft pulley 88T, gearmotor cradle | 3 | 18.0 | in-house Bambu printer or print service |
| Bought, used as supplied | motor, gearmotor, 61804 × 2, 6800, 684ZZ × 4, MR84ZZ × 4, XFM-0810-08 × 8, motor standoffs × 4, 15T pinion, cross-pins × 4, stop screw, jam nut, DIN 562 nut | 34 | 147.3 | catalogue |
| Purchased, not modelled | ESC, wiring, belt, fasteners and adhesive, hall index, panel film adhesive | 5 items | 35.7 | catalogue |
| **Total** | | **112 solids + purchased** | **530.8** | |

Few unique made parts, on purpose:
- both spiders come from one CNC program;
- all four blades, spars, cranks, crank pins, rods, retainers and spar stops are identical;
- the three standoffs, struts, strut feet and standoff plugs are identical.

## 2. Manufacturing process per part

### 2.1 Blades (Blade_1..4): foam core + 2-ply CFRP skin over the 8 × 6.4 spar
1. **Core:** hot-wire cut (tool T4) NACA 0015, c = 70 mm, from XPS (prototype) or Rohacell 31 IG-F (flight).
   - Aluminium templates offset inward by the skin thickness.
   - Cut 270 mm long; trim to 250 after cure.
   - Drill the spar channel Ø8.1 at 25 % c through a guide tube in a printed cradle.
2. **Spar:** cut the roll-wrapped 8 × 6.4 tube to length per drawing sheet 02 (the spar runs from 3 mm below the crank face to above the upper spider), ends square within 0.1 mm. Scuff with 120 grit and degrease with IPA.
   - **Spar root plug:** cut 4 × 20 mm from the pultruded 6.45 × 4.01 tube, sand the OD to **Ø6.35 h9** (bond gap 0.025-0.04 mm per side), abrade and wipe with IPA.
   - Butter plug and bore with **3M DP490** (or Loctite EA 9466), applicator E3, and push it in with the plug-depth rod F10 until its face is flush with the blade-root plane (z 4 → 24, inside the blade). Cure 24 h before layup.
3. **Layup (wet, in the closed mould T1):** release with wax + PVA; 2 plies of 1K/spread-tow fabric per mould half (outer 0/90, inner ±45); close the mould on the core with the spar through both locating bushes (spar axis on the mould datum at 25 % c); vacuum-bag at −0.8 bar, cure 24 h, post-cure 60 °C × 4 h.
4. **Trim** the flash; seal the span ends with micro-balloon epoxy.
5. **Mass and CG (I-3):** weigh to 0.01 g and match all four within ±0.02 g; set the chordwise CG at 25 % c ±0.3 mm with tungsten putty in an LE pocket (knife-edge fixture T3); record mass and ballast.

Process tolerances: profile ±0.2 mm; spar position relative to the profile ±0.1 mm; twist < 0.2° over the span.

### 2.2 Sandwich panels: spiders (0.5/6/0.5), upper plate (0.3/14/0.3, motor pad included), lower plate (0.3/12/0.3)
1. **Flat panels on a glass plate:** bought CFRP skins (0.5 mm spiders, 0.3 mm plates) on a Rohacell 51-class core with epoxy film adhesive; vacuum-bag at −0.6 bar; post-cure 60 °C × 4 h. One spider panel gives both spiders; each side plate has its own panel. The dense-core pad-root insert goes into the upper-plate core before layup.
2. **CNC route** (outsourced, 3 mm compression cutter): both spiders **in one program**, so the eight pivot bores share one coordinate system (pivot circle R 110 ±0.05 mm, angle ±0.05°). The lower plate includes the 20 mm gearmotor tab with its 15.2 × 13.2 window.
3. **Ream and drill:**
   - spiders: bushing bores **Ø10.1** for the XFM-0810-08; hub bore Ø20.1 (bond gap);
   - upper plate: Ø35.1 cartridge bore; Ø2.7 flange and clamp-bolt holes at r 22.5; Ø3.2 motor-standoff holes; 18 mm motor-pad bore;
   - lower plate: Ø10.1 spigot hole; Ø3.5 holes for the two M2 cradle inserts;
   - both plates: Ø6.1 standoff holes.
4. **Edge sealing:** thin epoxy on all cut edges and bore walls.
5. **Inserts:** over-drill the core at each screw point, fill with epoxy + flox, pot the inserts flush.
6. **Boss doublers:** bond the four Ø25 × 0.5 CFRP doublers on the lower-spider bosses.

### 2.3 CFRP tubes and strips
| Part | Stock | Operations | Key tolerance |
|---|---|---|---|
| Spar_1..4 | 8 × 6.4 roll-wrapped, 1 m | cut to sheet 02, square ends, scuff; Ø1.5 cross hole drilled at assembly (SA3) | length ±0.2; OD sorted for the bushing fit |
| MainShaft | 20 × 17.5 roll-wrapped, 1 m | cut 364; check the OD at both journals; lap to 20 −0.005/−0.025 if needed | run-out ≤ 0.03 mm TIR over the 70 mm bearing span |
| Standoff_90/210/330 | 6 × 5 pultruded | cut to sheet 01; bond the tapped 6061 plug flush in the bottom end (jig F6) | matched within 0.05 mm |
| Strut_90/210/330 | 4.5 × 2.5 CFRP tube | cut to length; bond onto the Ø2.46 × 6 spigots of collar and foot in the frame jig | lengths matched within 0.1 mm |
| Rod_1..4 | **2.0 mm** QI CFRP plate | CNC-route the strips with bonded eye bosses (4 mm crank end, 3 mm eccentric end); ream the eyes Ø9 H7 (684ZZ) and Ø8 H7 (MR84ZZ); bond the bearings with Loctite 638 in jig F7 | centre distance 115.08 ±0.05 |

### 2.4 Machined metal parts (outsourced CNC unless noted)
| Part | Material | Process | Critical features |
|---|---|---|---|
| Crank_1..4 | 7075-T6, 5 mm plate | VMC-mill 4-up to 12 × 4.5; deburr; edge radius 0.3 | spar bore 8.05 +0.02/0; crank-pin hole Ø4 H7; centre distance 25.00 ±0.02; Ø1.5 H7 cross hole drilled at assembly through crank and spar |
| UpperHub, LowerHub | 6061-T6 bar | lathe; OD 27 | bore 20.1 ±0.02; face square to the bore within 0.02 |
| BearingCartridge | 6061-T6 bar | lathe: L 77, OD 35 lands / relief OD 34; both 61804 seats in one set-up, centres 70; 1 mm internal lip under the upper seat; 3-lug flange at r 26.5 | Ø32 H7; seat coaxiality ≤ 0.01 over 70 mm |
| CartridgeLowerLug | 6061-T6 | lathe + mill: ring bore 35.1, wall 1.5, lug to r 26.5, 2.5 thick; Ø2.7 bolt hole | slides on the lower land; bonded + M2.5 clamp bolt |
| StrutCollar, StrutFoot ×3 | 6061-T6 | lathe + mill; three 8 mm lip tabs on the collar; Ø2.46 × 6 strut spigots; M3 tapped 5 deep in each foot top | spigots coaxial to the strut line ±0.2° |
| BearingSpacer | 6061-T6 | stepped tube: bore 20.1, body OD 21.2, abutments OD 22, L 63 | length matched to the bearing spacing within 0.02 |
| AxialRing_Lower / _Upper | 6061-T6 | rings 20.1 / 21.6 × 2 and × 3 | faces parallel within 0.02 |
| TurntableSpigot | 6061-T6 bar | lathe; bore Ø7; M3 tapped base | Ø10 k6 for the 6800 inner ring |
| TurntableInsert_6061 | 6061-T6 | lathe + mill; knurled OD pressed into the PA-CF disc; internal radius **R0.5** at the boss base and web-to-disc junctions (sheet 06) | Ø19 M7 bearing seat; slot 4 F7 from e 10 to 16; 5.7 × 2 nut channel under the web; stop lug R16-23 with M3 tapped 2.4 deep |
| EccentricPin | hardened steel | turned: Ø4 body, Ø7 × 1.5 collar with spanner flats, M3 tail | Ø4 m6 for the MR84 stack |
| CrankPin_1..4 | Ø4 hardened dowel (≥ 50 HRC) | college lathe: all four cut to 27.5 mm | Ø4 m6/p6 in the crank (Loctite 648) |
| SparStop, PinRetainer, StandoffPlug | 6061-T6 | lathe: spar stops 8.04 / 10 × 1.2 (8); retainers 4.04 / 5.6 × 1 (8); plugs Ø4.96 × 5, M3 tapped through (3) | bonded with Loctite 638 |
| MotorPulley_2MGT_16T_hubless | 7075-T6 | lathe + hob; bore Ø5 + M5 thread | seats on the bell hub face |

### 2.5 PA-CF printed parts (Bambu PAHT-CF)
- **General:** dry the filament 8 h at 80 °C; 0.4 mm hardened nozzle (0.2 mm for gear and belt teeth); 100 % infill, discs flat on the bed; anneal 80 °C × 2 h, then re-measure the bores.
- **VectorTurntable_Gear:** m 0.8, 68T (pitch r 27.2), centre distance 33.2 to the 15T pinion; central pocket printed 0.15 mm undersize and the Al insert pressed in with Loctite 638; Ø3.1 pocket at r ≈ 20 mm for the hall-index magnet.
- **ShaftPulley_2MGT_88T:** 88T 2MGT (PD 56.02), 14 mm face with flanges, hub wall 2 mm; bore 20.05; bonded to the shaft, sits on `AxialRing_Upper` and carries the rotor weight.
- **GearmotorCradle:** sleeve 15 × 13 with 0.05 clearance on the gearbox, 1.5 mm flange 32 × 16 under the plate, two M2 slots 2.2 × 3.0 for backlash setting.
- **Motor standoffs** (bought): 4 Al M3 male-female standoffs, faced and matched within 0.05 mm, on the V2812 Ø19 pattern; they put the 16T pulley in the belt plane.

## 3. Tolerances and fits

| Interface | Nominal | Fit / limits | Assembly method | Why |
|---|---|---|---|---|
| Upper 61804-2RS1 outer ring (locating) | Ø32 | H7 / bearing; between the cartridge lip and the strut-collar tabs | Loctite 641 | locates the rotor axially |
| Lower 61804-2RS1 outer ring (floating) | Ø32 | slip fit (e.g. G6 / 32 h5) | grease | allows thermal growth |
| 61804 inner rings on MainShaft (CFRP) | Ø20 | shaft 20 −0.005/−0.025 | Loctite 638 | rotating load on the inner ring |
| Inner-ring stack | z 265-347 | AxialRing_Lower, inner ring, BearingSpacer, inner ring, AxialRing_Upper, trapped between the upper spider and the 88T pulley | bonded spider and pulley | axial location without clamp collars |
| 6800 inner ring on TurntableSpigot | Ø10 | k6 | press + Loctite 638 | rod loads rotate relative to both rings |
| 6800 outer ring in the turntable insert | Ø19 | M7 | press + Loctite 641; wave-washer preload; grease | rotating load on the outer ring |
| XFM-0810-08 in spider | Ø10 | bore 10.1 | bonded, flange on the spider face | flange and stop rings carry the end load |
| Spar in XFM-0810-08 (running) | Ø8 | spar 8 h9 after sorting | **greased** at assembly and every session | p·v inside the greased iglidur X rating at 8 mm length |
| Spar stops on spar | Ø8.04 / Ø10 × 1.2 | 0.1 mm gap to the bushing faces; 0.2 mm total end play | Loctite 638, blade held at mid-play in jig F5 | keeps the rod tilt below 0.06° |
| Crank on spar | Ø8.05 | bond gap 0.025 + Ø1.5 ISO 8734 m6 cross-pin, radial through ring and both spar walls at crank mid-thickness | structural epoxy cured in gauge F8, then drill Ø1.5 H7 and press the pin | the pin is the second load path behind the bond (FE, 12 mm crank: static FOS 2.54, fatigue 3.29, against 1.5) |
| Crank pin in crank | Ø4 | H7 / m6 (p6 allowed), 0.5 × 45° chamfer at the bore exit on the pin face | Loctite 648 | positive retention |
| 684ZZ on crank pin | Ø4 | pin h6 / bore, transition; two bonded 6061 retainers with 0.1 mm play | Loctite 641 + 638 on the retainers | no groove in the loaded span |
| 684ZZ / MR84ZZ outer rings in rod eyes | Ø9 / Ø8 | H7 reamed in the CFRP bosses | Loctite 638 | load fixed relative to the rod |
| Eccentric pin in the insert | Ø4 | slot 4 F7; collar on the boss, DIN 562 M3 nut captive in the channel | tighten to about 0.6 N·m (preload about 1.2 kN); threadlock | the clamp carries the pin moment as a couple |
| MR84ZZ inner rings on the eccentric pin | Ø4 | pin m6, light interference | Loctite 641; 0.2 mm spacer washers between the inner rings | load rotates relative to the pin |
| Hubs on MainShaft, hubs to spiders | Ø20.1 / faces | bond gap 0.05 | structural epoxy in the cage jig | torque path |
| Cartridge in upper plate | Ø35 / 35.1 | drops in from the top; CartridgeLowerLug slid up the lower land | Loctite 638 on the lug + M2.5 clamp bolt; 3 × M2.5 flange bolts | fit checked in CAD |
| Strut joints | Ø2.46 spigot × 6 | bond gap in the Ø2.5 bore | structural epoxy in jig F9 | bond shear factor 1.5 at 252 N |
| Pivot circle | R 110 | ±0.05; spiders coaxial within 0.05 | one CNC program + cage jig | pitch error and unbalance |
| Spar parallel to the rotor axis | 250 span | 0.05 | cage jig F5 | pitch uniformity |
| Rod length | 115.08 c-c | ±0.05 | jig F7 | 0.2 mm ≈ 0.5° of pitch |
| Gear mesh 68T / 15T | centre 33.2 | +0.05/+0.10 (backlash 0.05-0.1) | cradle M2 slots | allows for printed-gear swell |
| Gates 2MGT 12 mm 130T belt | C 74.5 (slot ±2) | tension per the Gates manual | slotted motor mount | both pulleys in the 347-361 mm plane |
| 16T pulley on the V2812 | Ø5 / M5 | seated on the bell hub face | face bonded + Loctite 638 on the thread; witness mark | about 5 N·m against 0.43 N·m |
| Hall index gap | magnet to sensor | 1.5-2.5 mm | printed bracket on the lower plate | reliable trigger |

## 4. Fixtures and tooling
| Id | Fixture | Used in | Made from |
|---|---|---|---|
| T1 | 2-part blade mould with spar locating bushes at 25 % c | 2.1 | PA-CF/PETG print, epoxy-surfaced, or sealed CNC MDF |
| F4 | Spider stack reaming plate (4 pivot bores + centre) | 2.2 | printed, steel drill bushes |
| F5 | Rotor cage jig: end plates holding the spiders at their CAD spacing, Ø20 centre mandrel, four Ø8 dummy spars on R 110; mid-play spacers for the spar stops | SA2, SA3 | Al or printed plates on 3 steel rods |
| F10 | Spar-root-plug depth rod | 2.1 | printed collar on a 6 mm silver-steel rod |
| F6 | Standoff bonding jig with end stops at the drawing length | 2.3 | printed + Al angle |
| F7 | Rod jig: two Ø4 ground pins at 115.08 c-c | 2.3 | Al plate, reamed |
| F8 | Crank-angle gauge and Ø1.5 drill guide square to the crank arm | SA3 | printed with a steel drill bush |
| F9 | Frame jig: cartridge collar and standoff tops held while the struts cure | SA4 | printed + Al pins |
| T3 | Blade knife-edge CG fixture; rotor balance rig | 2.1, 6 | printed + electronics |
| T4 | Hot-wire cutter + NACA templates | 2.1 | NiCr wire, bench PSU, Al templates |
| T5 | Dial indicator 0.01 mm + magnetic stand | 3, I-4, I-6, SA5 | bought |
| E3 | 3M EPX Plus II applicator | 2.1, SA2, SA3 | bought |
| T6 | Digital stroboscope 50-20,000 FPM | I-8 | bought |

## 5. Assembly sequence

Each sub-assembly (SA) is built and inspected on its own. Final assembly goes top-down: the rotor hangs from the upper bearing pair, as in flight.

**SA1 Blades (×4 + 1 spare):** §2.1. Gate: I-3 passed.

**SA2 Rotor cage** (in jig F5):
1. Bond 4 XFM-0810-08 bushings into each spider (Ø10.1 bores), flange outboard.
2. Bond UpperHub and LowerHub to the MainShaft at their CAD heights. The lower hub face is at z = 0.
3. Place both spiders in F5 on the dummy spars and bond the hubs to the spiders (24 h). Remove the dummy spars.
4. Slide each blade and spar (SA1) through the upper bushings and into the lower bushings. Check the blade gaps at both ends and free rotation of each spar (< 5 N·mm by hand). Grease each spar and turn every blade through ±45° by hand.
5. With each blade held at mid-play by the F5 spacers, bond `SparStop_Lo` under the lower bushing flange and `SparStop_Up` on the upper bushing end (Loctite 638, 0.1 mm gap each side).

**SA3 Pitch linkage:**
1. Coat each crank pin with Loctite 648 and press it into the Ø4 H7 crank hole from the chamfered face. Cure 24 h.
2. Bond each crank onto its spar end, the spar running 3 mm below the crank face, with gauge F8 setting the crank-to-chord angle. After cure, drill Ø1.5 H7 through crank ring and both spar walls with the F8 drill guide, square to the crank arm at crank mid-thickness, and press in the ISO 8734 Ø1.5 × 12 dowel, flush with the 12 mm ring.
3. Bond the bearings into the rod eyes in jig F7 (684ZZ crank end, MR84ZZ eccentric end).
4. Fit each rod's 684ZZ onto its crank pin with Loctite 641, rod 1 on top and each next rod 5 mm lower. Bond the two 6061 retainers each side of the inner ring with 0.1 mm play (Loctite 638).

**SA4 Upper plate group** (in frame jig F9):
1. Drop the BearingCartridge into the upper plate from the top until the flange seats. Slide `CartridgeLowerLug` up the lower land from below, bond it (Loctite 638), and fit the M2.5 clamp bolt and the three M2.5 flange bolts with nuts below.
2. Fit the upper 61804 from the top onto the cartridge lip (Loctite 641). Fit the StrutCollar with its lip tabs over the outer ring.
3. Bond the three struts onto the collar and strut-foot spigots.
4. Bolt the motor with the 4 standoffs to the motor pad (M3 from under the pad, Loctite 243). Thread the hubless 16T pulley onto the M5 stub with Loctite 638 on thread and face until it seats on the bell hub face; mark a witness line.

**SA5 Lower plate group:**
1. Bond the TurntableSpigot into the lower plate. Press the 6800 onto the spigot with the wave washer and grease.
2. Press the Al insert into the turntable gear (magnet already bonded). Put the DIN 562 nut in the channel, pass the eccentric pin through the slot, set it at **e 11.3 mm** with the dial indicator (T5) and tighten the pin to about 0.6 N·m. Bring the M3 × 12 cup-point stop screw up to the pin and lock it with the jam nut (threadlock). Press the gear onto the bearing.
3. Bond the PA-CF cradle into the gearmotor window, slide in the #5200 with its pinion, set the backlash with the M2 slots and tighten. Wire the DRV8838 and the encoder.
4. Mount the hall sensor at a 1.5-2.5 mm gap.
5. Bench check: home on the hall index, command ±180° at the turntable in closed loop; confirm 4.53 actuator turns per turntable turn.

**SA6 Standoffs:** bond the tapped plugs into the bottom ends in jig F6; check the lengths (I-5).

**Final assembly:**
1. Turn SA2 shaft-up. Fit the stepped BearingSpacer and the lower 61804 from below into SA4, then slide the shaft with spider, hub and `AxialRing_Lower` up into the stack (Loctite 638 on the journals).
2. Fit `AxialRing_Upper`, then bond the 88T pulley at its CAD height, aligned with the 16T.
3. Hang the rotor and upper plate in a stand. Bring SA5 up from below and drop the 4 rod eyes over the eccentric pin in order (rod 4 bottom … rod 1 top), with the spacer washers.
4. Bolt the 3 standoffs between the plates and bond the strut feet to the standoff tops. Check plate parallelism (I-6).
5. Fit the Gates belt and tension it with the motor slot (C 74.5).
6. **Wiring:** motor → BLITZ E55 (capacitor at the power pads) → XT60; ESC current limit set for the high-power edge. DRV8838, encoder and hall leads along a standoff to the off-module controller (Pi Pico 2). No wire crosses the blade sweep circle (r ≤ 152 mm at 45° pitch).
7. **Pitch check (I-7):** with the eccentric set to e 14.0 on the dial indicator, turn the rotor by hand in 15° steps with a digital angle gauge on blade 1: **+45.70° / −27.13°** ±0.5°. Repeat with the turntable at 90/180/270°. Correct with the crank angle (F8), never by bending rods. Then return the eccentric to the 11.3 mm static pre-set.
8. Modal tap test (I-7c), balance (§6), then the spin programme (I-8).

**Labour per module, first build:** blades 16 h; panels 6 h; tubes, rods, standoffs, struts 5 h; prints 2 h; sub-assembly and final assembly 12 h; balancing and checks 6 h; **≈ 47 h**. Later modules ≈ 26 h once the jigs exist.

## 6. Balancing
Target **ISO 21940-11 G6.3 minimum, G2.5 desired**, checked at **2505 rpm** (top of the governed band, Ω = 262.3 rad/s). Rotating mass **232.4 g**.

| Grade | e_per (µm) | U_per total (g·mm) | Per plane (spider) | Equivalent at R = 110 mm per plane |
|---|---|---|---|---|
| G6.3 | 24.0 | 5.58 | 2.79 | **0.025 g** |
| G2.5 | 9.5 | 2.22 | 1.11 | **0.010 g** |

- **Design balance (CAD, `cad/v21_3/checks/balance_v21_3.py`):** static 1P unbalance **0** (4-fold symmetric, equal crank pins). The rod stack leaves a couple of 14.96 g·mm per spider plane, corrected by **0.14 g per plane at r 110**, booked in the expected build.
- **Steps:**
  1. Component level: blades matched within ±0.02 g with the CG on the pivot (I-3); cranks, rods, crank pins and retainers matched as sets within ±0.02 g.
  2. Static: rotor cage on knife-edges; putty at the spider rims until it stays put at any angle.
  3. Dynamic, two planes, in the module: run up at 600, 1000, 1500, 2000 and 2495 rpm; accelerometers on both side plates, once-per-rev from ESC telemetry plus an IR mark; influence-coefficient method with a 0.1 g trial mass; corrections in tungsten putty under epoxy at the spider bosses.
  4. Acceptance: 1P vibration at both plates below the G6.3 equivalent, 1P force below 0.5 N.

## 7. Inspection and commissioning
| Id | When | What | Accept |
|---|---|---|---|
| I-1 | incoming | tube OD/ID; bearing part numbers (61804-2RS1, 6800, MR84ZZ, 684ZZ, XFM-0810-08); dowel and cross-pin hardness; V2812 shaft and thread; encoder counts; belt width and tooth count | per §3; spars sorted into the h9 band |
| I-2 | incoming and after making | weigh every part and log it against `cyclorotor_v21_3_mass_breakdown.csv` | CAD 530.8 g, expected build 540.9 g; T/W stays above 2.5 at the 13.83 N low edge up to **564 g** (23.2 g of headroom) |
| I-3 | after each blade | mass, chordwise CG, twist, tap test | ±0.02 g; CG at 25 % c ±0.3 mm; twist < 0.2° |
| I-4 | after CNC | pivot circle and bore spacing; H7 bores; cartridge seat coaxiality | R 110 ±0.05; go/no-go; ≤ 0.01 |
| I-5 | after bonding | standoff and strut lengths; rod c-c 115.08 ±0.05; bond fillets; cross-pins flush | per §3 |
| I-6 | after final assembly | shaft run-out ≤ 0.1 mm TIR; spar end play 0.2 mm; plates parallel within 0.2 mm; blade gaps; pulleys aligned | as stated |
| I-7 | after final assembly | pitch schedule by hand at e 14.0, turntable at 0/90/180/270° | +45.70 / −27.13 ±0.5° |
| I-7b | before first spin | motor bench duty test: 5 min at the central point (≈ 31 A), 10 s at 41.4 A; case temperature | case ≤ 80 °C |
| I-7c | before first spin | modal tap test of the assembled rotor; static pull test of the eccentric compliance | modes and compliance recorded; eccentric pre-set trimmed from the measured compliance |
| I-8 | first spin | containment shroud, remote throttle; ramp to 1000 rpm, tap check, run-up to 2495 rpm with order tracking, governor at ±10 rpm; trim the eccentric to e_eff 14.0-14.4 mm at 2495 rpm | no contact, no bond cracks, 1P within §6 |
| I-9 | every session | bonds, pivot play, re-grease the pivots, rod-eye bearings, pin retainers, cross-pin witness, belt, fasteners, pulley witness mark; log hours and motor temperature | as stated |

## 8. DFMA features in the v21.3 design
- Al turntable insert with a real bearing seat, clamped eccentric pin and adjustable stop; R0.5 internal radii at the boss base.
- Two-part bearing cartridge that drops into the plate, with a bolted and bonded lower lug.
- Axial location of the rotor by rings trapped between the spider and the pulley; locating upper and floating lower bearing.
- Catalogue iglidur X flange bearings (igus XFM-0810-08), greased, with bonded spar stops.
- Equal crank pins with bonded retainers; crank bonded and cross-pinned to the spar.
- Gearmotor in a bonded PA-CF cradle through the plate, backlash set by slots.
- Strut joints on bonded spigots; vehicle interface 6 × M3 at the standoff ends.
- 112 solids with zero static overlaps and zero collisions over a full revolution at 8 turntable angles.

## 9. Build plan (weeks from the go-ahead)
| Week | Activities | Lead-time risk |
|---|---|---|
| 1 | Place the long-lead orders (§9.1); send the CNC RFQ (cranks, hubs, cartridge, lower lug, collar, feet, spigot, insert, rings, pins, 16T pulley, panel routing); print the turntable, 88T pulley, cradle and jigs; make the blade mould | see §9.1 |
| 2-3 | Lay up the panels and blades; route the panels; machined parts arrive; SA1-SA6 | CNC turnaround 5-7 days |
| 4 | Motor bench test (I-7b); final assembly; I-6/I-7; tap test and compliance (I-7c); balancing | long-lead parts must arrive by the start of week 4 |
| 5 | Spin programme (I-8), thrust measurements, spare blade set | — |

### 9.1 Purchase lead-time list (order in this sequence)
| Priority | Item | Source | Lead time | Fallback |
|---|---|---|---|---|
| 1 | Gates 2MGT 12 mm 130T belt (+1 spare) | Gates distributor India or import | 2-4 weeks | 9 mm 130T 2GT belt for bench runs |
| 1 | Pololu #5200 380:1 + encoder cable | Pololu direct | 1-2 weeks + customs | Indian Pololu resellers |
| 1 | SKF 61804-2RS1 × 2 (+2) | Moglix (SKF India) | 1-2 weeks | imported 61804-2RS1 for bench runs |
| 1 | iFlight BLITZ E55 (+1) | iFlight store / resellers | 1-2 weeks + customs | Hobbywing XRotor Micro 40A for bench runs |
| 1 | T-Motor V2812 KV925 (+1) | Electropi / robu.in | 3-5 days in stock | iFlight XING2 3110 KV900 |
| 1 | Spar root plug tube (DragonPlate), 3M DP490, Loctite 648 | DragonPlate, RS Components, Henkel India | 1-2 weeks + customs | Loctite EA 9466 for DP490 |
| 2 | igus XFM-0810-08 × 8 (+8) | igus.eu (ready to ship in 24 h) | about 1 week with freight | — |
| 2 | MR84ZZ × 4 (+4), 684ZZ × 4 (+4), 6800 | bearing dealer / Moglix | 3-7 days | EZO MR84ZZ import |
| 2 | Rohacell 51 IG-F sheets, dense pad-root core | Evonik India distributor | 2-3 weeks | PVC foam 45-60 kg/m³ |
| 2 | Roll-wrapped spars 8 × 6.4 | TNT Ecomp / Indian Robo Store | 2-3 weeks | — |
| 3 | CFRP tubes 20 × 17.5, 6 × 5, 4.5 × 2.5; plates 0.3, 0.5, 2.0 mm | TNT Ecomp / Carbonmatrix | 3-7 days | — |
| 3 | CNC parts and panel routing | Karkhana.io / local VMC | 5-7 days from drawing | college lathe for turned parts |
| 3 | 15T 7075 pinion, Al standoffs, hall sensor + magnets, dowels, ISO 8734 Ø1.5 × 12 cross-pins, DIN 562 M3 nut, fasteners, grease, adhesives | rcmumbai / robu.in / Moglix | 2-5 days | — |

## 10. Cost summary (from `BOM_v21_3.csv`, INR)
| Block | Prototype (first module) | Small batch, per module (5 modules) |
|---|---|---|
| **Total cash (priced lines)** | **90,347** | **52,646** |
| Notional labour at Rs 300/h (not in the cash total) | 14,100 | 7,800 |

- Catalogue parts carry listed prices with the URL in each BOM row (motor, bearings, ESC, gearmotor, driver, rod-eye bearings, igus XFM-0810-08, hall sensor, stop screw and nut, spar-root-plug tube, DP490, Loctite 648).
- Twelve small new v21.3 lines (machined rings, stops, retainers, plugs, lower lug, cradle, pin nut, cross-pins, fasteners, film adhesive) are listed as "to quote" and are not in the total; they are small turned or bought items.
- Made parts, wiring, fasteners and consumables are estimates pending RFQs. Build equipment (dial indicator, stroboscope, adhesive applicator) and the off-module controller are outside the module total.
