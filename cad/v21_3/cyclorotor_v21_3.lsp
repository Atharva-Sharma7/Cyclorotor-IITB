;;; cyclorotor_v21_3.lsp = v21.2 + audit fixes of 2026-11-25 (HANDOFF_CAD.md): rods 2.0 mm, equal crank
;;;  pins 27.5 mm through the full bearing width (bonded retainer collars), pivot bushings iglidur X.
;;;  TT_GAP 5.5 keeps the turntable stack at its v21.2 height. Derived by script 2026-11-26
;;;  (cad/v21_3/checks/build_v21_3.py), then checklist items 1-19 (27-29 Nov). Built and checked in AutoCAD
;;;  Mechanical 2027: 112 solids, 0 overlaps, 0 collisions over the full revolution; 530.8 g CAD, 540.9 g
;;;  expected build. Final speed 2495 +/-10 rpm, static eccentric pre-set 11.0-11.6 mm (nominal 11.3).
;;; cyclorotor_v21_2.lsp = v21.1 + mass cuts of 2026-11-22 (cad/v21_2/CHANGES.md). NOT yet run in AutoCAD.
;;;  * stepped Al inner-ring spacer (body 21.2, 2 mm abutments 22, bore 20.1) instead of a plain 22 tube
;;;  * panel adhesive 100 g/m2 epoxy film instead of 150 g/m2 laminating epoxy, now booked
;;;  * 24 Nov spec fixes (no geometry change): governor 2495 +/-10 rpm (top 2505 as before), trim gate
;;;    e_eff 14.0-14.4 mm measured at 2495 rpm (pre-set 12.4 nominal unchanged), per-blade CG ballast
;;;    withdrawn (unbalanced blade, whole-rotor balance only). Older rpm notes below are v21.1 history.
;;; ===========================================================================
;;; CYCLOROTOR_V21_1.LSP  -  CycloDrone-M2 cyclorotor module, Rev v21.1 (history; superseded by v21.3 above)
;;; v21.1 (2026-11-13) = v21 + design_margin_study.md section 9.4 REV 4 (design_point.json final 07:36):
;;;  * shaft CFRP 20 x 17.5 on SKF 61804-2RS1 (20 x 32 x 7, 18 g), span 70, cartridge RO 17.5 / RO_MID 17.0 / L 77;
;;;    lower bearing stays ~z 270, cartridge + pulleys up 20 mm, motor riser 18.4 mm (derived)
;;;  * hubs bore 10.05, upper hub RO 13.5; spider + pulley bore 20; pad bore 18.0; collar/lugs on OD 35
;;;  * drive C: 88T shaft pulley (PD 56.02, 14 face) / 16T (14 face), 5.5:1, Gates 2MGT 12 mm 130T, centres 74.5
;;;  * rated 2490 rpm (governor ceiling, +-25 rpm), e_eff 14, static pre-set 12.4 mm
;;;  * levers: M2 upper plate 0.3/14/0.3 incl. pad (14.6 mm, z +8.6); M4 Pololu #5200 380:1 gearmotor +
;;;    encoder + DRV8838 replaces the XL330; eccentric pin dia 4 (insert bore 4; eye bearing MR84ZZ 4x8x3);
;;;    rods 1.5 mm (eye bosses kept); frame struts 4.5 x 2.5
;;;  * motor side (drivetrain-select, T-Motor 2812 drawing): V2812 body dia 32.9 x 24.55 (38.55 overall
;;;    minus the 14 mm shaft), shaft 14 out of the bell (5 plain dia 5 + 9 M5); HUBLESS threaded 16T 2MGT
;;;    pulley (14.1 long: 0.8 flange + 12.5 teeth + 0.8 flange) seated on the bell; riser = 4 Al M3
;;;    standoffs dia 5.5/3.2 on the motor's dia 19 square pattern (FOS 4.9 at 130 N, lean 0.06 mm)
;;;  * rev 5 (13 Nov, external review; design_margin_study.md 9.7): ADJUSTABLE ECCENTRIC STOP, an
;;;    M3 x 10 cup-point A2 set screw on the slot axis in a 6061 lug at the outer end of the insert
;;;    slot, locked by an M3 thin jam nut (A2) in a window of the lug; sets the static pre-set over
;;;    12.0-12.9 (nominal 12.4) for the build trim (e_eff 13.9-14.5 at 2490 rpm). Parts
;;;    EccStop_SetScrew_M3x10 / EccStop_JamNut_M3; (c211:stop-geom), (c211:stop-check)
;;;    v21.3 items 8-9 (27 Nov): pre-set 11.0-11.6 (nominal 11.3) trimmed on the rig; set screw M3 x 12 so the
;;;    stop follows the pin with full nut engagement from the slot end e 10.0 up to 15.95
;;;  * rev 6 (13 Nov, FEA_template_tables.md "Final-geometry checks at 2490 rpm"): SPAR ROOT CF PLUG,
;;;    pultruded CFRP tube dia 6.35 h9 / 4.0 x 20 (modelled line-on-line at 6.4), DP490 / EA 9466,
;;;    bonded inside each 8 x 6.4 spar flush with the BLADE-ROOT face (z blade0 .. +20, inside the blade,
;;;    where the FEA root peak sits; drivetrain-select 13 Nov)
;;;    (spar root FOS 2.02 at the crank-end root without the plug; 2.28 with it, mid-span then governs);
;;;    parts SparRootPlug_1..4. Crank pin bore: 0.5 x 45
;;;    exit chamfer (pin side) + H7/p6 press fit with Loctite 648 as a drawing note (sheet 05), 0 g
;;; v21 history below:
;;; v21 (2026-11-13) = v20 final (M1 + pad-root fix) + margin-study design point S
;;; (docs/research/design_margin_study.md sections 3-6; rated 2400 rpm, rpm limit 2420):
;;;  * shaft CFRP 15 x 13 -> 15 x 11.5 (shaft FOS 2.33, fold +25 % 2669 rpm)
;;;  * crank 7075 10 x 4 -> 10 x 4.5 (Goodman 1.64)
;;;  * cut M3: spar 8 x 6 -> 8 x 6.4 custom roll-wrapped; crank-spar joint BONDED AND PINNED
;;;  * ESC >= 55 A continuous (part and mass from handover/drivetrain-select.md; C211_ESC_*)
;;;  * static eccentric pre-set 12.0 mm (2400 rpm; e_eff 14 at rated); rods 115.08 unchanged
;;; See docs/research/cad_v21_report.md. v20 (cyclorotor_v20*.lsp, cad/cyclorotor_v20.*) unchanged.
;;; v20 history below:
;;;  * lower side plate core 5 -> 8 mm (plate 9 mm, lower-plate mode 162.5 Hz too close to 4P)
;;;  * 2-ply CFRP doubler (dia 25 x 0.5) on the 4 lower-spider bosses (peak 207 MPa)
;;;  * crank pin dia 3 -> 4 hardened (273 MPa, 0.6 deg pitch error); crank-end rod bearing
;;;    693ZZ -> 684ZZ (4x9x4), crank-end eye R 6.5
;;;  * mass round 2 (handover/bom-manufacturing.md): L9 turntable web windows, L10 lower plate
;;;    0.3/12/0.3 (supersedes 0.5/8/0.5), L11 motor leads trimmed, L12 rods 2 mm with eye
;;;    bosses, L13 wiring, L14 hollow spigot, L15 Ti M2 hardware
;;;  * upper-plate stiffening (FEA_template_tables.md, frame "struts + pad", 0.005 mm/N,
;;;    pre-set 11.3 mm): 3 CFRP 5x3 struts from a cartridge-top Al collar to Al feet on the
;;;    standoff tops, motor pad 46 wide 0.5/10/0.5 (11 mm) -> motor seat +5 mm, riser removed
;;;  * cut M1 (FEA-cleared by drivetrain-select): standoffs 6x4 -> 6x5 pultruded; strut feet
;;;    get an 8 mm spigot bonded into the standoff bore (c211:foot-bond: 252 N strut load).
;;;    The module is BOLTED AT BOTH PLATES (M3 through each standoff end plug, 6 places).
;;;  * PAD-ROOT FIX (drivetrain-select layered FEA: the pad butting the plate hub at r 26
;;;    tilted 20 deg at 130 N belt pull): pad bonded round the cartridge OD over its full
;;;    11 mm (PAD_R0 14.5), 4th cartridge lug pair at the motor angle bonded to the pad top
;;;    and bottom skins, dense-core root insert (Rohacell 200 WF class) to s = PAD_ROOT_S
;;; v19 summary: V2812 + 2MGT 72T/16T, 6802 pair at 50 mm in a flanged cartridge hung 8 mm
;;;  below the plate, XL330 + m0.8 68T/15T, 6061 turntable insert with e slot 10..16,
;;;  MR85ZZ eccentric-end rod bearings, mass cuts L1-L4, L6-L8.
;;; ===========================================================================
;;; Standalone AutoLISP/ActiveX model (AutoCAD 2010+, tested on AutoCAD
;;; Mechanical 2027). Units: mm. Rotor axis = world Z (span direction).
;;; RULE (v17/v18 lessons): in the parameter blocks every comment is on its own line.
;;;
;;; ARCHITECTURE (unchanged from v16/v18)
;;;  * Rotor cantilevered from the DRIVE end (top): two 6802 bearings (15x24x5) in an Al
;;;    cartridge on the upper CFRP side plate; a 15x13 CFRP tube shaft runs down the
;;;    rotor centre to the lower spider hub and STOPS above the pitch linkage.
;;;  * Mechanism end (bottom): 4 cranks (7075) on the CFRP spars, 4 CFRP rods to
;;;    one eccentric pin carried by a gear turntable (PA-CF rim + Al insert) that
;;;    rotates about the rotor axis on the lower side plate -> servo THRUST VECTORING.
;;;  * Frame: two 3-arm CFRP side plates joined by 3 CFRP tube standoffs outside
;;;    the blade sweep circle. Motor on the upper plate, belt to the shaft pulley.
;;;  * Blades: NACA 0015, foam core + CFRP skin over an 8 x 6 CFRP tube spar
;;;    at 25 % chord; polymer flange bushings at both spiders.
;;;
;;; COMMANDS
;;;   CY211           build at rotor angle 0
;;;   CY211ANGLE      rebuild moving parts at a rotor angle
;;;   CY211VECTOR     set eccentric (thrust-vector) angle and rebuild
;;;   CY211MASS       print mass report
;;;   CY211CSV        write cad/cyclorotor_v21_1_mass_breakdown.csv
;;; Data functions (for scripts): (c211:mass) (c211:check step) (c211:pitch-range)
;;;   (c211:bbox) (c211:build theta) (c211:param-check) (c211:table-check) (c211:belt)
;;;   (c211:eye-check f) (c211:epin) (c211:ecc-ranges) (c211:bridge-trial step)
;;;   (c211:write-mass-csv path) (c211:view dir) (c211:pngout path) (c211:stepout path)
;;;   (c211:satout path); v19: (c211:drive-stack) (c211:brg) (c211:set-span mm)
;;; ===========================================================================
(vl-load-com)

;;; ------------------------------ PARAMETERS --------------------------------
(setq C211_N 4  C211_R 110.0  C211_C 70.0  C211_SPAN 250.0  C211_T 0.15  C211_PIV 0.25
      C211_NPTS 40
      ;; four-bar (validated: tools/cyclo/kinematics.py, Parsons 2005 within 0.4 deg)
      C211_CRANK 25.0  C211_ECC 14.0  C211_ECC_ANG 0.0  C211_ROD 115.08  C211_SENSE -1.0
      ;; v19: C211_ECC is the LOADED eccentricity (pitch schedule). FEA_report_v21_netload.md
      ;; section 4.4: static pre-set about 10.7 mm, slot in the turntable insert 10..16 mm
      C211_ECC_SLOT '(10.0 16.0)
      ;; v21: static (unloaded) slot setting for e_eff 14 at the rated 2400 rpm (margin study S)
      ;; v21.1 rev 4: 12.4 mm (12.41 calculated at 2490 rpm, c_total 0.043 mm/N incl. struts; 9.4)
      ;; v21.3 item 8 (27 Nov): the 26 Nov load re-run (tools/fea/rerun_2026_11_26/limit_speed) needs about
      ;; 11.0-11.6 mm for e_eff 14.0-14.4 at 2495 rpm, and down to about 10.3 at +25 % compliance. Nominal 11.3,
      ;; TRIMMED ON THE RIG (drawing 06 note). Documentation value: the CAD pin sits at the loaded C211_ECC
      C211_ECC_STATIC 11.3
      ;; v21.3 audit C11: pivot bushings iglidur X (was J), same size ID 8 / OD 11 / flange 14 x 1 / L 8.
      ;; Lower-bushing p*v up to 1.17 MPa m/s at 2505 rpm; X 1.32 dry / about 2.6 greased (fixes_2026_11_25.py)
      ;; v21 cut M3: spar 8 x 6.4 (RI 3.2), spar FOS 2.24 at 2400 rpm; crank joint bonded + pinned
      ;; v21.3 item 11 (27 Nov): real part igus XFM-0810-08 (iglidur X flange bearing, in stock at igus.eu):
      ;; bore 8, OD 10, length 8, flange dia 15 x 1 (igus FM-0810 series; RS GFM-0810-08: bore 8 / OD 10 / L 8).
      ;; Was OD 11 / flange 14 (no such part). Keep L 8 and grease it (L 7 fails p.v, CHANGES.md item 4)
      C211_SPAR_RO 4.0  C211_SPAR_RI 3.2  C211_BUSH_RO 5.0  C211_BUSH_FL 7.5  C211_BUSH_H 8.0
      ;; v21.3 item 10: 684ZZ retainers on the crank pins: two bonded 6061 collars per pin (Loctite 638), one each
      ;; side of the inner ring, on the inner ring only (outer radius, length, axial play each side)
      C211_PIN_RET (list 2.8 1.0 0.1)
      ;; v21.3 item 5: spar axial stops, 6061 rings bonded on each spar: one under the lower bushing flange,
      ;; one above the upper bushing end (both iglidur thrust faces). Outer radius, length, axial gap each
      C211_SPAR_STOP (list 5.0 1.2 0.1)
      ;; v21.3 item 17 (28 Nov): crank-spar cross-pin, hardened steel dowel ISO 8734 dia 1.5 (m6),
      ;; drilled and pinned after the bond cures (manufacturing_assembly_plan.md). Radial through the crank
      ;; ring and both spar walls, square to the crank arm, at crank mid-thickness. Length = crank width,
      ;; so the ends are flush with the crank ring and stay inside the crank's swept envelope.
      ;; The FE bond check without it gives 0.56 / 0.50 (openfoam-fea-v21_3, RESULTS_v21_3.md section 3).
      ;; v21.3 item 19 (29 Nov): ring 12 mm wide (C211_CRANK_W), so the pin is 1.5 x 12 and the crank wall
      ;; beside the pin hole is 1.95 mm: pin-loaded-hole fatigue 3.29 / 3.42 against 1.5 (bearing-load FE).
      C211_XPIN_R 0.75  C211_XPIN_L 12.0
      ;; v21.3 item 17b (28 Nov): spar runs 3 mm past the crank face, so the cross-pin hole has more
      ;; spar wall beyond it (shear-out at the spar end: hand check 1.1-1.6 against 1.5, eefc740).
      ;; Clearance below the crank checked over the full revolution before adding it.
      C211_SPAR_EXT 3.0
      ;; rev 6 spar root plug (FEA final-geometry section): pultruded CF dia 6.4 / 4, 20 long, bonded in
      ;; the spar bore from the blade-root face (z blade0) up 20 mm (modelled line-on-line at the spar ID)
      C211_PLUG_ON T  C211_PLUG_L 20.0  C211_PLUG_RI 2.0
      ;; spiders (rotating, CFRP). FEA 2026-11-12: sandwich 0.5/6/0.5 -> 4P margin >= 13 %
      C211_SPD_T 7.0  C211_SPD_HUB 17.0  C211_SPD_ARM 6.0  C211_SPD_RIM 4.0  C211_SPD_BOSS 7.0
      C211_BLADE_GAP 4.0
      ;; shaft (CFRP tube 15x13) + hubs (Al)
      ;; v21: shaft 15 x 11.5 (RI 5.75), bending stiffness +50 %; bearing seats unchanged (OD 15)
      ;; v21.1 rev 4: shaft CFRP 20 x 17.5 (RO 10.0 / RI 8.75); hub and spider bores follow (10.05)
      C211_SHAFT_RO 10.0  C211_SHAFT_RI 8.75  C211_HUB_RO 13.5  C211_HUB_H 6.0
      ;; v19 mass cut L4: upper hub OD 27 -> 23 (bond 0.67 MPa vs 5); lower hub stays 27
      ;; because it is in the lateral compliance path of the rod resultant
      ;; v21.1: upper hub RO back to 13.5 (3.5 mm wall round the 20 mm shaft)
      C211_HUB_RO_UP 13.5
      ;; drive end. Plate: CFRP sandwich 0.5/5/0.5 (Rohacell core)
      ;; v21.1 lever M2: upper plate 0.3/14/0.3 = 14.6 mm incl. the motor pad (z-stack +8.6)
      C211_SIDE_GAP 10.0  C211_PLATE_T 14.6
      ;; v20: lower side plate stiffened for the 162.5 Hz mode (FEA_template_tables.md item 5).
      ;; Planned 0.5/8/0.5 (9 mm) superseded by cut L10: 0.3/12/0.3 = 12.6 mm, D +26 %, -4.8 g.
      ;; Grows downward so the turntable stack keeps its z
      C211_PLATE_T_LO 12.6
      ;; main bearings 6802 15x24x5
      ;; v21.1: SKF 61804-2RS1 20 x 32 x 7
      C211_BRG_RO 16.0  C211_BRG_RI 10.0  C211_BRG_W 7.0
      ;; v19: 6802 CENTRE SPACING (single parameter). drivetrain-select: >= 40 mm.
      ;; FEA_report_v21_netload.md section 6: 50 mm (L10 1306 h at 35 N, 623 h at 50 N peak)
      ;; v21.1 rev 4: span 70 (61804, 20 x 17.5 shaft; whirl window, design_margin_study.md 9.4)
      C211_BRG_SPAN 70.0
      ;; v21.2: stepped inner-ring spacer, length = span - bearing width
      C211_SPC_RI 10.05  C211_SPC_RO 10.6  C211_SPC_AB_RO 11.0  C211_SPC_AB_H 2.0
      ;; v21.3 item 4 (audit H20) rotor axial location. Inner rings: thin 6061 rings (bore SPC_RI, OD AXL_RO)
      ;; spider top -> lower inner ring and upper inner ring -> pulley hub, so the inner-ring stack is held between
      ;; the spider (carries the rotor) and the pulley (carries the torque). Outer rings: the upper 61804 locates:
      ;; integral cartridge lip under it and a strut-collar lip over it (inner radius AXL_LIP_RI, thickness
      ;; AXL_LIP_T, on the outer ring only); the lower 61804 floats axially (thermal growth)
      C211_AXL_RO 10.8  C211_AXL_LIP_RI 14.5  C211_AXL_LIP_T 1.0  C211_AXL_TAB_W 8.0
      ;; cartridge: wall 2 mm (RO 14.0), length = span + one bearing width (derived in c211:derive)
      ;; v21.1 rev 4: cartridge RO 17.5 (wall 1.5 at the lands), relief RO 17.0, lands 8, length = span + W = 77
      C211_CART_RO 17.5
      ;; OD relief between the two bearing lands (wall 1.5); land = bearing width + 1 mm
      C211_CART_RO_MID 17.0  C211_CART_LAND 8.0
      ;; v19: the cartridge passes through the upper plate and hangs up to DROP_MAX below it
      ;; (side gap 10, keeps 2 mm to the upper spider). The drop actually used is derived so
      ;; that the V2812 sits directly on the plate (no riser); see c211:derive.
      C211_CART_DROP_MAX 8.0
      ;; v20 UPPER-PLATE STIFFENING (one-edit swap): STRUT_N struts (0 = none) at the standoff
      ;; angles, CFRP tube RO/RI, from a cartridge-top Al collar (height, radial wall, lug end r,
      ;; lug width) to an Al foot (radius, height) on each standoff top
      ;; v21.1: struts 4.5 x 2.5 (Euler 2.25); collar lugs follow the cartridge OD 35 (+3.5)
      C211_STRUT_N 3  C211_STRUT_RO 2.25  C211_STRUT_RI 1.25
      C211_COLLAR_H 5.0  C211_COLLAR_T 2.0  C211_COLLAR_LUG_R 25.5  C211_COLLAR_LUG_W 6.0
      C211_FOOT_R 5.0  C211_FOOT_H 6.0
      ;; v21.3 item 6: vehicle interface = 6 M3 points at the standoff ends: a tapped blind hole (depth FOOT_TAP_D)
      ;; in each strut-foot top and a tapped Al plug (length STANDOFF_PLUG_L) flush in each standoff bottom end.
      ;; Plate holes: standoffs (tube bonded through), turntable spigot, cartridge M2.5 bolts, motor-riser M3 bolts,
      ;; M2 potted inserts for the gearmotor cradle (hole radius M2_INSERT_R); holes potted at build (no solid)
      ;; v21.3 item 16: strut tube ends stop IN0 / IN1 along the axis from the lug / foot reference points
      ;; (clear of both parts); Al spigots STRUT_SPG_L long into the tube bore, bonded
      C211_STRUT_IN0 7.0  C211_STRUT_IN1 2.6  C211_STRUT_SPG_L 6.0
      C211_M3_TAP_R 1.25  C211_FOOT_TAP_D 5.0  C211_STANDOFF_PLUG_L 5.0  C211_M2_INSERT_R 1.75  C211_HOLE_GAP 0.05
      ;; v20 M1: foot spigot bonded into the standoff bore (bond gap 0.05 on radius), length
      C211_FOOT_SPIGOT_L 8.0
      ;; bond check inputs: strut-foot load (drivetrain-select frame FEA, v20) and the design
      ;; lap-shear allowable of the structural epoxy on pultruded CFRP: 3M DP460 / Araldite 2015
      ;; give about 31 / 20 MPa on etched Al (datasheets); 8 MPa is used for CFRP + hot/wet + ageing
      C211_STRUT_LOAD 252.0  C211_BOND_TAU 8.0
      ;; motor pad: PAD_W wide from PAD_R0 (along the motor arm) to the motor, skins PAD_SKIN,
      ;; core PAD_CORE (Rohacell 52 kg/m3). PAD_CORE 0 = no pad (v19 arm + boss)
      ;; PAD-ROOT FIX: PAD_R0 = bore radius of the pad round the cartridge (14.5 FEA nominal;
      ;; modelled line-on-line with the cartridge OD + 0.05 bond), so the pad wraps the motor-side
      ;; half of the cartridge; root insert from the bore to s = PAD_ROOT_S along the motor arm,
      ;; core PAD_ROOT_CORE_RHO (Rohacell 200 WF class: >= 200 kg/m3, shear >= 3 MPa, G ~150 MPa)
      ;; v21.1 M2: pad = plate sandwich 0.3/14/0.3 (same 14.6 mm); bore 18.0 round the cartridge OD 35;
      ;; pad-root dense core and 30 deg lug pair kept (v20.1 fix)
      C211_PAD_W 46.0  C211_PAD_CORE 14.0  C211_PAD_SKIN 0.3  C211_PAD_R0 18.0
      C211_PAD_ROOT_S 42.0  C211_PAD_ROOT_CORE_RHO 205.0
      ;; motor-angle lug pair width; the rounded lug end reaches r = CFL_R + 4 = 23 (full-round option radius)
      C211_PAD_LUG_W 10.0
      ;; v21.3 item 2: separate lower pad lug: ring wall round the cartridge land, radial bond gap
      C211_CLUG_RING 1.5  C211_CLUG_GAP 0.05
      ;; cartridge 3-lug flange (DFM item 2): lugs at the plate-arm angles, M2.5 holes
      ;; v21.1: flange lugs follow the cartridge OD 35 (lug end r 26.5)
      C211_CFL_T 2.5  C211_CFL_R 22.5  C211_CFL_W 8.0  C211_CFL_HOLE_R 1.35
      ;; turntable bearing 6800 10x19x5
      C211_TTB_RO 9.5  C211_TTB_RI 5.0
      ;; v21.1: turntable 6800 width as its own parameter (was shared with the main bearings, BRG_W)
      C211_TTB_W 5.0
      ;; belt: Gates 2MGT (GT3) 2 mm pitch, 9 mm wide, 72T shaft / 16T motor = 4.5:1
      ;; v21.1 drive C: 88T / 16T = 5.5 : 1, belt 2MGT 9 mm 130T (260 mm)
      C211_PUL_TEETH 88  C211_MPUL_TEETH 16  C211_BELT_PITCH 2.0
      ;; v21.1 rev 4: pulley face 14 (12 mm Gates 2MGT belt + flanges), both pulleys
      C211_PUL_H 14.0
      ;; mass cut 27 Nov: 88T pulley hub wall 3 -> 2 mm (PA-CF torsion about 1.6 MPa at 2.24 N·m; bond area unchanged)
      C211_PUL_HUB_T 2.0
      ;; motor: T-Motor Velox V2812 KV925, official 2812 drawing: bell dia 32.9, body 24.55 high
      ;; (overall 38.55 incl. the 14 mm shaft), shaft dia 5 out of the bell 14 (5 plain + 9 M5)
      ;; v21.3 item 7 (27 Nov): kept. RMRC lists the V2812 925KV with a 5 mm PROPELLER shaft and a 4 mm motor-bell
      ;; shaft: the "4 mm" in some listings is the internal shaft, the pulley sits on the 5 mm / M5 stub. The
      ;; envelope was checked up to dia 44 x 38.6 (HobbyRC lists dia 41 x 33.4): no interference. Measure on receipt.
      C211_MOTOR_R 16.45  C211_MOTOR_H 24.55  C211_MSHAFT_R 2.5  C211_MSHAFT_L 14.0
      ;; 75.9 = 244 mm / 122T belt (slotted mount +-2 mm)
      ;; v21.1: 74.5 for the 130T belt (slotted motor mount)
      C211_MOTOR_DIST 74.5  C211_MOTOR_ANG 30.0
      ;; v21.1: HUBLESS threaded 16T 2MGT Al pulley seated on the bell hub face (component_selection 3c):
      ;; tip dia 9.7, flanges dia 14 x 0.8, length 14.1, bore dia 5 (5 mm) + M5 (9 mm); belt centred on
      ;; the 88T face, so the pulley is centred on the shaft-pulley face (HUB_H / GAP 0 = hubless)
      C211_MPUL_TIP_R 4.85  C211_MPUL_FL_R 7.0  C211_MPUL_FL_T 0.8  C211_MPUL_HUB_R 6.5  C211_MPUL_HUB_H 0.0
      C211_MPUL_H 14.1
      C211_MPUL_GAP 0.0
      ;; v21.1 riser: 4 Al M3 male-female standoffs dia 5.5 / 3.2 on the motor's dia 19 square pattern
      ;; (6061-T6 or 7075), male end <= 3.5 mm into the motor base, M3 through-bolt + washer in the pad
      C211_RISER_POST_RO 2.75  C211_RISER_POST_RI 1.6  C211_RISER_BC_R 9.5  C211_RISER_POST_ANG0 0.0
      ;; mechanism end
      ;; v21: crank arm 10 x 4.5 (Goodman 1.48 -> 1.64 at 2400 rpm); z-stack moves 0.5 mm
      ;; v21.3 item 19: crank 12 x 4.5 (cross-pin wall 0.95 -> 1.95 mm); full-revolution sweep clear up to 14
      C211_CRANK_GAP 8.0  C211_CRANK_W 12.0  C211_CRANK_T 4.5
      ;; v20 cut L12: rods 2 mm QI CFRP (Euler FOS 8.3); bonded eye bosses 4.0 (crank) / 2.5 (MR85)
      ;; v21.1 lever ROD15: rods 1.5 mm (Euler 3.07), eye bosses kept; eccentric boss 3.0 for the MR84ZZ
      ;; v21.3 audit C09: rods back to 2.0 mm QI plate (buckling SF 3.13 at 47.6 N, pinned ends); bosses unchanged
      C211_ROD_W 6.0  C211_ROD_T 2.0  C211_ROD_PITCH 5.0  C211_ROD_BOSS_E 3.0
      ;; v19: eye R 6 for 8 mm OD rod-eye bearings; crank-end boss 4 mm thick for the 693ZZ
      C211_EYE_R 6.0  C211_ROD_BOSS 4.0
      ;; v20: crank-end eye R 6.5 (wall 2 around the 9 mm OD 684ZZ)
      C211_EYE_RC 6.5
      ;; rod-eye bearings (ri ro w): MR85ZZ 5x8x2.5 at the eccentric; v20 684ZZ 4x9x4 at the crank
      ;; v21.1: eccentric-end bearing MR84ZZ 4 x 8 x 3 (the dia 4 pin cannot run in the MR85ZZ)
      C211_RBE '(2.0 4.0 3.0)  C211_RBC '(2.0 4.5 4.0)
      ;; crank pin dia 3; eccentric pin dia 5 (R10: 88 MPa fully reversed), hardened dowel
      ;; v20: crank pin dia 4 hardened dowel >= 50 HRC (FEA: dia 3 at 273 MPa, tip 0.26 mm)
      ;; v21.1 lever PIN4: eccentric pin dia 4 hardened dowel, insert slot/bore 4 (FOS 3.59)
      C211_PIN_R 2.0  C211_EPIN_R 2.0
      ;; v20: lower-spider boss doubler, 2 plies CFRP (0.5 mm) dia 25 on the inboard face
      C211_DBL_R 12.5  C211_DBL_T 0.5
      ;; v21.3: TT_GAP 6.0 -> 5.5 so that the turntable stack keeps its v21.2 height with the 2.0 mm rods
      ;; v21.3 item 3: 5.5 -> 7.0 (lower stack 1.5 mm down) for the eccentric-pin collar above the boss:
      ;; boss top + collar 1.5 + 0.5 clear of the lowest eccentric-end MR84 (checked in AutoCAD, 27 Nov)
      C211_TT_T 4.0  C211_TT_R 24.0  C211_TT_GAP 7.0
      ;; v20 cut L9: 3 web windows R 12.5..23 in the PA-CF turntable, spokes 6 wide; the
      ;; insert web/pin-boss sector (eccentric direction +-SKIP deg) stays solid. SKIP 32 > the
      ;; +-15 proposed, because the insert web/boss is 9 wide (21 deg half-angle at R 12.5)
      C211_TT_POCKETS 3  C211_TT_POCKET_RI 12.5  C211_TT_POCKET_RO 23.0  C211_TT_SPOKE_W 6.0  C211_TT_POCKET_SKIP 32.0
      ;; v20 cut L14: spigot bored hollow dia 5
      ;; mass cut 27 Nov: bore dia 5 -> 7 (wall 1.5; bending at the 120 N pin load about 11 MPa)
      C211_SPIGOT_RI 3.5
      ;; gear m 0.8: 68T turntable rim (PA-CF) / 15T brass pinion = 4.53:1 (pitch radii derived)
      C211_GEAR_M 0.8  C211_TT_TEETH 68  C211_PINION_TEETH 15
      ;; v19 mass cut L3: pinion 7075-T6 hard-anodised instead of brass (Lewis SF 3.4)
      C211_PINION_MAT "AL7075"
      ;; turntable Al insert (DFM item 1, R10): hub R 11.5 around the 6800, pin boss R 4.5
      ;; standing BOSS_H above the turntable (pin embedment TT_T + BOSS_H in 6061), web 9 wide
      ;; v21.3 item 3: BOSS_H 3 -> 4, flush with the stop-lug top (TT_T + 4 = STOP_LUG_H), so the pin collar
      ;; can sit over the lug at any slot position
      C211_INS_RO 11.0  C211_INS_BOSS_R 4.5  C211_INS_BOSS_H 4.0  C211_INS_WEB 9.0
      ;; v21.3 item 3 (A07-011) eccentric-pin clamp: turned hardened pin, collar R x T on the boss top, M3 thread
      ;; tail (major R) into a DIN 562 M3 square nut (S x M) captive in a channel (W x H) cut into the underside
      ;; of the insert web, above the turntable plane (clear of the 6800 and the skirt). Turning the pin clamps
      ;; collar and nut onto the 6 mm boss + web; the stop set screw stays the positive +x restraint.
      C211_EPIN_COLLAR (list 3.5 1.5)  C211_EPIN_THREAD_R 1.5  C211_EPIN_NUT (list 5.5 1.8)
      C211_EPIN_CH (list 5.7 2.0)
      ;; rev 5 adjustable eccentric stop (heights above the turntable underside ttz). Lug: slot end r 16 ->
      ;; r 23 (inside the PA-CF window radius), web width, 8 high (rod-eye underside at e = 16 is 8.5).
      ;; M3 axis 5.5 up: screw underside 0.16 above the turntable top (key access over the rim).
      ;; Thread modelled at the pitch diameter 2.675 (ISO 724), bore 2.70. Window for the jam nut
      ;; (ISO 4035 M3: s 5.5, m 1.8) from r 20.4, 2.0 long, 6.6 wide (nut corners 6.35), open at the top.
      C211_STOP_ON T  C211_STOP_LUG_RO 23.0  C211_STOP_LUG_H 8.0  C211_STOP_Z 5.5
      C211_SS_L 12.0  C211_SS_RP 1.3375  C211_SS_HOLE_R 1.35  C211_SS_PITCH 0.5  C211_SS_HEX 1.5  C211_SS_HEX_D 2.0
      C211_SS_GAP 0.05  C211_JN_AF 5.5  C211_JN_T 1.8
      C211_STOP_WIN_R0 20.4  C211_STOP_WIN_W 2.0  C211_STOP_WIN_Y 6.6  C211_STOP_WIN_Z0 2.6
      ;; Dynamixel XL330-M288-T envelope x y z = 26 x 20 x 34 [M nominal 20 x 34 x 26, check]
      ;; v21.1 lever M4: Pololu #5200 380:1 micro gearmotor + encoder (was #5198 298:1). Pololu drawing
      ;; 0J949 "Micro Metal Gearmotors with 12 CPR Encoder, Back Connector" (03 Apr 2024): gearbox L 9 for
      ;; every ratio except 1000:1, OL max 32.5, section 10 x 12 -> same envelope as #5198. Pololu
      ;; publishes no mass; the 11.0 g basis is kept (weigh on receipt). Envelope (10 x 12 x 34), pinion on the
      ;; 3 mm D-shaft, driven by a DRV8838 #2990 carrier; 11.0 + 0.3 g
      C211_SERVO (list 12.0 10.0 34.0)
      ;; v21.3 checklist item 1 (audit A07-013): gearmotor mount. The gearbox passes up through a window
      ;; in a tab of the lower plate, face flush with the plate top, so the 10 mm D-shaft (Pololu 0J949)
      ;; reaches through the pinion (face to pinion top 9 mm). PA-CF cradle = sleeve bonded in the window
      ;; (also the sandwich edge close-out) + flange under the plate with two M2 slots along x (backlash).
      ;; Tab: link from the axis to GM_TAB_X, GM_TAB_W wide. Window x y; sleeve outer x y; body gap per side
      C211_GM_TAB_W 20.0  C211_GM_TAB_X 41.2  C211_GM_WIN (list 15.2 13.2)  C211_GM_SLV (list 15.0 13.0)
      C211_GM_GAP 0.05
      ;; flange x y t under the plate (mass cut 27 Nov: t 2 -> 1.5, tab 26 -> 20 wide); sleeve length below the flange (0, the gearbox is held
      ;; inside the plate window, as Pololu's brackets clamp only the gearbox); M2 slot width, length, x offset
      C211_GM_FL (list 32.0 16.0 1.5)  C211_GM_SLV_BELOW 0.0  C211_GM_SLOT (list 2.2 3.0 11.5)
      ;; output shaft (part of the bought gearmotor: material SERVO, so it sits inside the 11.3 g)
      C211_GM_SHAFT_L 10.0  C211_GM_SHAFT_R 1.5
      ;; pinion hub below the gear (M2 set screw on the D flat), gap above the plate top
      ;; gap 1.5 (was 0.5): Pololu lists a 9 mm shaft that adds 10 mm, so allow for a face boss of about 1 mm
      C211_PIN_HUB_R 3.5  C211_PIN_HUB_GAP 1.5
      ;; frame
      ;; v20 cut M1: standoffs 6 x 5 pultruded (was 6 x 4); stiffness role taken by the struts
      C211_STANDOFF_R 180.0  C211_STANDOFF_RO 3.0  C211_STANDOFF_RI 2.5
      C211_ARM_W 20.0  C211_PLATE_HUB_R 24.0  C211_STANDOFF_ANGS '(90.0 210.0 330.0))

(defun c211:derive ()
  ;; derived parameters; re-run after changing any input (c211:build does this)
  (setq C211_CART_L (+ C211_BRG_SPAN C211_BRG_W)
        C211_PUL_R (/ (* C211_PUL_TEETH C211_BELT_PITCH) (* 2.0 pi))
        C211_MPUL_R (/ (* C211_MPUL_TEETH C211_BELT_PITCH) (* 2.0 pi))
        C211_TT_PR (/ (* C211_GEAR_M C211_TT_TEETH) 2.0)
        C211_PINION_R (/ (* C211_GEAR_M C211_PINION_TEETH) 2.0)
        C211_GEAR_H (- C211_TT_PR C211_TT_R)
        C211_PAD_T (if (> C211_PAD_CORE 0.0) (+ C211_PAD_CORE (* 2.0 C211_PAD_SKIN)) 0.0)
        C211_MOTOR_SEAT (max C211_PLATE_T C211_PAD_T))
  ;; pad sandwich density: (2 skins x 1550 + core x 52) / t
  (if (and C211_RHO (> C211_PAD_T 0.0))
    (setq C211_RHO (subst (cons "SANDWICH_PAD" (/ (+ (* 2.0 C211_PAD_SKIN 1550.0) (* C211_PAD_CORE 52.0)) C211_PAD_T))
                         (assoc "SANDWICH_PAD" C211_RHO) C211_RHO)
          C211_RHO (subst (cons "SANDWICH_PADROOT" (/ (+ (* 2.0 C211_PAD_SKIN 1550.0) (* C211_PAD_CORE C211_PAD_ROOT_CORE_RHO)) C211_PAD_T))
                         (assoc "SANDWICH_PADROOT" C211_RHO) C211_RHO)))
  ;; cartridge drop: belt plane 3 mm above the cartridge top must equal motor seat + motor
  ;; + gap + pulley hub, so drop = L + 3 - SEAT - MOTOR_H - GAP - HUB_H, clamped 0..max
  (setq C211_CART_DROP (max 0.0 (min C211_CART_DROP_MAX
                        (- (+ C211_CART_L 3.0 (/ (- C211_PUL_H C211_MPUL_H) 2.0)) C211_MOTOR_SEAT C211_MOTOR_H C211_MPUL_GAP C211_MPUL_HUB_H)))))
(setq C211_RHO nil)
(c211:derive)

;; Densities kg/m^3. BLADE_EFF = foam core (Rohacell-31 class) + 2-ply CFRP skin,
;; expressed over the solid NACA volume minus the spar.
;; v19 mass cut L1 (handover/bom-manufacturing.md rev 3): skins 2 x 93 gsm -> 145 -> 129
;; (14.5 g/blade). FEA owner must re-run cage_model/Campbell for the lighter blade.
;; Materials with density 0.0 are bought parts: c211:set-material-densities sets their
;; density at build time so the solids carry the catalogue masses C211_MOTOR_G etc. below.
;; SANDWICH_SP 264: 0.5/6/0.5 spiders, (2*0.5*1550 + 6*52)/7 = 266 -> 264
(setq C211_RHO '(("BLADE" . 129.0) ("CFRP" . 1550.0) ("AL" . 2700.0) ("AL7075" . 2810.0)
                ("STEEL" . 7850.0) ("BRASS" . 8500.0) ("PACF" . 1200.0)
                ;; rev 5: A2 / 304 stainless set screw and jam nut (7930 kg/m3, handbook)
                ("STAINLESS" . 7930.0)
                ("SANDWICH" . 113.6) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)
                ;; v21.3: iglidur X 1440 kg/m3 (igus iglidur X data sheet)
                ("IGLIDUR_X" . 1440.0)
                ("MOTOR" . 0.0) ("SERVO" . 0.0) ("BRG61804" . 0.0) ("BRG6800" . 0.0)
                ("BRG_MR84" . 0.0) ("BRG_684" . 0.0)
                ;; v20 lower plate 0.3/12/0.3 (L10): (2*0.3*1550 + 12*52)/12.6 = 123
                ("SANDWICH_LO" . 123.0)
                ;; v20 motor pad: set from C211_PAD_* by c211:derive (0.5/10/0.5 -> 188)
                ("SANDWICH_PAD" . 0.0)
                ;; pad-root insert sandwich 0.5/10 (Rohacell 200 WF class)/0.5, set by c211:derive (327)
                ("SANDWICH_PADROOT" . 0.0)))
(c211:derive)
;; catalogue masses (g) per part: V2812 78.6 [M], XL330 18.0 [M], 6802-2RS 7.4 [M],
;; 6800 5.0, MR85ZZ 0.34 [M], 684ZZ 1.0 [HYP, catalogue 4x9x4 ZZ 0.9-1.1 g]
;; v20 cut L11: V2812 leads trimmed 250 -> 60 mm, 78.6 -> 76.0 g
;; v21.1: SKF 61804-2RS1 18 g [M, SKF 17000]; Pololu #5200 (380:1) + DRV8838 11.3 g [M];
;; MR84ZZ 4x8x3 0.55 g [HYP, catalogue class]; upper plate SANDWICH 0.3/14/0.3: (0.6*1550 + 14*52)/14.6 = 113.6
(setq C211_MOTOR_G 76.0  C211_SERVO_G 11.3  C211_BRG61804_G 18.0  C211_BRG6800_G 5.0
      C211_MR84_G 0.55  C211_684_G 1.0)
;; purchased lumps not modelled as solids (rod-eye bearings ARE modelled, so they are not here)
;; v19 mass cuts: L7 ESC capacitor 2 -> 1 g (5.8 + 1.0), L6 wiring 10 -> 8, L2 Ti screws 15 -> 12
;; v21 ESC: >= 55 A continuous required at 2400 rpm (24.1 A = 54 % of the 45 A Tekko32).
;; drivetrain-select (component_selection.md section 3a): iFlight BLITZ E55 Single, 55 A cont /
;; 60 A 10 s, 2-6S, BLHeli_32, 4.7 g (maker) + 1.0 g capacitor = 5.7 g; footprint ~35 x 13.
;; Fallback if rated current > 27.5 A: BLITZ E80 Single (9.5-14.5 g, weigh on receipt)
;; v21.3 (2495 rpm): 31.0 A in hover = 56 % of the 55 A rating, 44.2 A at the 600 W high-power edge = 80 %;
;; the E55 is kept on that check (docs/project/06_drive_and_control.md)
(setq C211_ESC_NAME "ESC_BLITZ_E55" C211_ESC_G 5.7)
;; v20 cuts: L13 wiring 8 -> 6 (one 28 AWG harness), L15 Ti M2 hardware 12 -> 11.5
(setq C211_PURCHASED (list (list C211_ESC_NAME C211_ESC_G) '("Wiring" 6.0) '("Fasteners_adhesive" 11.5)
                      '("Gates_2MGT_12mm_130T" 4.3) '("Hall_index" 1.0)
                      '("Panel_film_adhesive" 7.19)))

;;; ------------------------------ STATE ------------------------------------
(setq *c211-objs* nil *c211-theta* 0.0)

;;; ------------------------------ MATH -------------------------------------
(defun c211:rad (d) (* d (/ pi 180.0)))
(defun c211:deg (a) (* a (/ 180.0 pi)))
(defun c211:wrap (a / t2) (setq t2 (* 2.0 pi)) (while (> a pi) (setq a (- a t2))) (while (<= a (- pi)) (setq a (+ a t2))) a)
(defun c211:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun c211:pol (r a) (list (* r (cos a)) (* r (sin a))))
(defun c211:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun c211:E () (c211:pol C211_ECC (c211:rad C211_ECC_ANG)))

(defun c211:solve (p e ll d tg / wx wy wl r b dl a1 a2)
  ;; |P + d u(alpha) - E| = L, branch nearest tangent guess (same as v14/v15 solver)
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e)) wl (sqrt (+ (* wx wx) (* wy wy))))
  (setq r (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d wl)))
  (if (> (abs r) 1.0) nil
    (progn (setq b (atan wy wx) dl (c211:acos r) a1 (- b dl) a2 (+ b dl))
           (if (<= (abs (c211:wrap (- a1 tg))) (abs (c211:wrap (- a2 tg)))) a1 a2))))

(defun c211:blade-state (theta j / az p tg al)
  ;; -> (az P alpha pitch Q)
  (setq az (+ theta (/ (* 2.0 pi j) C211_N)) p (c211:pol C211_R az)
        tg (+ az (* C211_SENSE (/ pi 2.0))) al (c211:solve p (c211:E) C211_ROD C211_CRANK tg))
  (if (null al) (progn (princ "\nLinkage cannot close.") (exit)))
  (list az p al (c211:wrap (- al tg)) (c211:v+ p (c211:pol C211_CRANK al))))

;;; ------------------------------ PRIMITIVES -------------------------------
(defun c211:init ()
  (setq *c211-doc* (vla-get-ActiveDocument (vlax-get-acad-object))
        *c211-ms* (vla-get-ModelSpace *c211-doc*))
  (if (not (tblsearch "LAYER" "C211_MODEL")) (vla-Add (vla-get-Layers *c211-doc*) "C211_MODEL"))
  ;; geometry is defined in WCS: an orthographic -VIEW with UCSORTHO=1 changes the UCS
  (command "_.UCS" "_W"))
(defun c211:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))
(defun c211:cyl (x y z0 r h) (vla-AddCylinder *c211-ms* (c211:p3 x y (+ z0 (/ h 2.0))) r h))
(defun c211:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *c211-ms* (c211:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))
(defun c211:sub (a b) (vla-Boolean a 2 b) a)
(defun c211:uni (a b) (vla-Boolean a 0 b) a)
(defun c211:ring (x y z0 ro ri h) (c211:sub (c211:cyl x y z0 ro h) (c211:cyl x y (- z0 1.0) ri (+ h 2.0))))
(defun c211:xform (o tx ty ang / c s)
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float tx)) (list s c 0.0 (float ty))
                                         (list 0.0 0.0 1.0 0.0) (list 0.0 0.0 0.0 1.0)))) o)
(defun c211:prism (pts z0 h / arr i pl oa reg sol)
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts (vlax-safearray-put-element arr i (float (car p)))
                 (vlax-safearray-put-element arr (1+ i) (float (cadr p))) (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *c211-ms* arr))
  (vla-put-Normal pl (vlax-3d-point '(0.0 0.0 1.0)))
  (vla-put-Closed pl :vlax-true) (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *c211-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *c211-ms* reg (float h) 0.0))
  (vla-Delete pl) (vla-Delete reg) sol)
(defun c211:hcyl (x y z r l ang / o c s)
  ;; v21.3 item 17: horizontal cylinder, centre (x y z), length l along the direction ang in the XY plane
  (setq o (c211:cyl 0.0 0.0 (- (/ l 2.0)) r l))
  (vla-Rotate3D o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point '(0.0 1.0 0.0)) (/ pi 2.0))
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float x)) (list s c 0.0 (float y))
                                         (list 0.0 0.0 1.0 (float z)) (list 0.0 0.0 0.0 1.0)))) o)
(defun c211:link (p1 p2 w z0 tk / ll ang s)
  ;; flat link with rounded ends, p1 -> p2 (2D points)
  (setq ll (distance p1 p2) ang (angle p1 p2))
  (setq s (c211:box 0.0 (- (/ w 2.0)) z0 ll w tk))
  (c211:uni s (c211:cyl 0.0 0.0 z0 (/ w 2.0) tk)) (c211:uni s (c211:cyl ll 0.0 z0 (/ w 2.0) tk))
  (c211:xform s (car p1) (cadr p1) ang))
(defun c211:rgb (o r g b / tc)
  (vl-catch-all-apply (function (lambda () (setq tc (vla-get-TrueColor o)) (vla-SetRGB tc r g b) (vla-put-TrueColor o tc)))))

(setq C211_COL '(("BLADE" 60 60 64) ("CFRP" 35 35 38) ("SANDWICH" 50 50 56) ("SANDWICH_SP" 50 50 56) ("AL" 190 192 198) ("AL7075" 160 170 190)
                ("STEEL" 120 124 135) ("STAINLESS" 205 210 220) ("BRASS" 200 170 60) ("PACF" 200 120 40) ("POLY" 230 230 210) ("IGLIDUR_X" 40 40 40)
                ("MOTOR" 180 40 40) ("SERVO" 40 70 160) ("BRG61804" 150 150 160) ("BRG6800" 150 150 160)
                ("BRG_MR84" 150 150 160) ("BRG_684" 150 150 160)
                ("SANDWICH_LO" 50 50 56) ("SANDWICH_PAD" 50 50 56) ("SANDWICH_PADROOT" 70 70 78)))
(defun c211:add (o name mat moving / c)
  (setq c (cdr (assoc mat C211_COL)))
  (if c (c211:rgb o (car c) (cadr c) (caddr c)))
  (vla-put-Layer o "C211_MODEL")
  (setq *c211-objs* (cons (list o name mat moving) *c211-objs*)) o)

(defun c211:erase-layer (/ ss)
  ;; erase every solid on C211_MODEL (also removes orphans left by reloading this file)
  (if (setq ss (ssget "_X" '((8 . "C211_MODEL")))) (command "_.ERASE" ss "")))

;;; ------------------------------ GEOMETRY ---------------------------------
(defun c211:naca (/ i b x yt up lo c tk n)
  (setq c C211_C tk C211_T n C211_NPTS i 0)
  (repeat (1+ n)
    (setq b (/ (* pi i) n) x (* 0.5 (- 1.0 (cos b)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt x)) (* -0.1260 x) (* -0.3516 x x) (* 0.2843 x x x) (* -0.1036 x x x x))))
    (setq up (cons (list (* c x) (* c yt)) up) lo (cons (list (* c x) (- (* c yt))) lo) i (1+ i)))
  ;; up/lo are consed (TE..LE): upper LE->TE, then lower TE->LE without shared ends
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun c211:z ()
  ;; z layout (mm). Lower spider top face = 0.
  (list (cons "spd_lo" (- C211_SPD_T)) (cons "blade0" C211_BLADE_GAP)
        (cons "blade1" (+ C211_BLADE_GAP C211_SPAN))
        (cons "spd_hi" (+ C211_SPAN (* 2 C211_BLADE_GAP)))
        (cons "plate_hi" (+ C211_SPAN (* 2 C211_BLADE_GAP) C211_SPD_T C211_SIDE_GAP))
        (cons "crank" (- (+ C211_SPD_T C211_CRANK_GAP C211_CRANK_T)))
        (cons "rod0" (- (+ C211_SPD_T C211_CRANK_GAP C211_CRANK_T 4.0 C211_ROD_T)))))
(defun c211:zv (k) (cdr (assoc k (c211:z))))

(defun c211:blade-solid (st / pts al p sol)
  ;; profile in local frame: x along chord (LE at 0), translated so pivot at origin,
  ;; LE pointing along +u(alpha) (direction of motion for CW rotation).
  (setq al (caddr st) p (cadr st)
        pts (mapcar '(lambda (q) (list (- (* C211_PIV C211_C) (car q)) (- (cadr q)))) (c211:naca)))
  (setq sol (c211:prism pts (c211:zv "blade0") C211_SPAN))
  (c211:sub sol (c211:cyl 0.0 0.0 (- (c211:zv "blade0") 1.0) C211_SPAR_RO (+ C211_SPAN 2.0)))
  (c211:xform sol (car p) (cadr p) al))

(defun c211:spider (z0 theta / s i p pv)
  (setq s (c211:cyl 0.0 0.0 z0 C211_SPD_HUB C211_SPD_T) i 0)
  (repeat C211_N
    (setq pv (cons (c211:pol C211_R (+ theta (/ (* 2.0 pi i) C211_N))) pv) i (1+ i)))
  (foreach p pv
    (c211:uni s (c211:link '(0.0 0.0) p C211_SPD_ARM z0 C211_SPD_T))
    (c211:uni s (c211:cyl (car p) (cadr p) z0 C211_SPD_BOSS C211_SPD_T)))
  (setq i 0)
  (repeat C211_N
    (c211:uni s (c211:link (nth i pv) (nth (rem (1+ i) C211_N) pv) C211_SPD_RIM z0 C211_SPD_T)) (setq i (1+ i)))
  (c211:sub s (c211:cyl 0.0 0.0 (- z0 1.0) (+ C211_SHAFT_RO 0.05) (+ C211_SPD_T 2.0)))
  (foreach p pv (c211:sub s (c211:cyl (car p) (cadr p) (- z0 1.0) (+ C211_BUSH_RO 0.05) (+ C211_SPD_T 2.0))))
  s)

(defun c211:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s zpin sp xa)
  (setq e (c211:E) zl (c211:zv "spd_lo") zh (c211:zv "spd_hi") zc (c211:zv "crank"))
  ;; spiders + hubs + shaft (rotate rigidly; rebuilt per angle for simplicity)
  (c211:add (c211:spider zl theta) "LowerSpider" "SANDWICH_SP" T)
  (c211:add (c211:spider zh theta) "UpperSpider" "SANDWICH_SP" T)
  (c211:add (c211:ring 0.0 0.0 0.0 C211_HUB_RO (+ C211_SHAFT_RO 0.05) C211_HUB_H) "LowerHub" "AL" T)
  (c211:add (c211:ring 0.0 0.0 (- zh C211_HUB_H) C211_HUB_RO_UP (+ C211_SHAFT_RO 0.05) C211_HUB_H) "UpperHub" "AL" T)
  (setq j 0)
  (repeat C211_N
    (setq st (c211:blade-state theta j) p (cadr st) q (nth 4 st)
          rodz (- (c211:zv "rod0") (* j C211_ROD_PITCH)))
    (c211:add (c211:blade-solid st) (strcat "Blade_" (itoa (1+ j))) "BLADE" T)
    ;; spar: from crank plane to above upper spider
    (setq sp (c211:add (c211:ring (car p) (cadr p) (- zc C211_SPAR_EXT) C211_SPAR_RO C211_SPAR_RI
                                  (+ (- (+ zh C211_SPD_T 3.0) zc) C211_SPAR_EXT))
                       (strcat "Spar_" (itoa (1+ j))) "CFRP" T))
    ;; rev 6: CF root plug inside the spar, from the blade-root face up into the blade
    (if C211_PLUG_ON
      (c211:add (c211:ring (car p) (cadr p) (c211:zv "blade0") C211_SPAR_RI C211_PLUG_RI C211_PLUG_L)
               (strcat "SparRootPlug_" (itoa (1+ j))) "CFRP" T))
    ;; flange bushings in both spiders
    (foreach zb (list (- zl 1.0) (- zh 1.0))
      (c211:add (c211:sub (c211:uni (c211:cyl (car p) (cadr p) zb C211_BUSH_RO C211_BUSH_H)
                                 (c211:cyl (car p) (cadr p) (- zb 1.0) C211_BUSH_FL 1.0))
                        (c211:cyl (car p) (cadr p) (- zb 3.0) (+ C211_SPAR_RO 0.05) (+ C211_BUSH_H 5.0)))
               (strcat "PivotBushing_" (itoa (1+ j))) "IGLIDUR_X" T))
    ;; v21.3 item 5: spar stops (end play 2 x gap)
    (c211:add (c211:ring (car p) (cadr p) (- zl 2.0 (caddr C211_SPAR_STOP) (cadr C211_SPAR_STOP))
                         (car C211_SPAR_STOP) (+ C211_SPAR_RO 0.02) (cadr C211_SPAR_STOP))
              (strcat "SparStop_Lo_" (itoa (1+ j))) "AL" T)
    (c211:add (c211:ring (car p) (cadr p) (+ zh C211_SPD_T (caddr C211_SPAR_STOP))
                         (car C211_SPAR_STOP) (+ C211_SPAR_RO 0.02) (cadr C211_SPAR_STOP))
              (strcat "SparStop_Up_" (itoa (1+ j))) "AL" T)
    ;; crank (7075) clamped on spar, tip carries a pin down to this blade's rod layer
    (setq s (c211:sub (c211:link p q C211_CRANK_W zc C211_CRANK_T)
                      (c211:cyl (car p) (cadr p) (- zc 1.0) (+ C211_SPAR_RO 0.05) (+ C211_CRANK_T 2.0))))
    ;; v21.3 item 12 (A07-006): dia 4 H7 crank-pin hole, modelled line-on-line
    (c211:sub s (c211:cyl (car q) (cadr q) (- zc 1.0) C211_PIN_R (+ C211_CRANK_T 2.0)))
    ;; v21.3 item 17: dia 1.5 cross-pin hole through the crank ring and both spar walls (line-on-line)
    (setq xa (+ (angle p q) (/ pi 2.0)))
    (c211:sub s (c211:hcyl (car p) (cadr p) (+ zc (/ C211_CRANK_T 2.0)) C211_XPIN_R (+ C211_XPIN_L 2.0) xa))
    (c211:sub sp (c211:hcyl (car p) (cadr p) (+ zc (/ C211_CRANK_T 2.0)) C211_XPIN_R (+ C211_XPIN_L 2.0) xa))
    (c211:add s (strcat "Crank_" (itoa (1+ j))) "AL7075" T)
    (c211:add (c211:hcyl (car p) (cadr p) (+ zc (/ C211_CRANK_T 2.0)) C211_XPIN_R C211_XPIN_L xa)
             (strcat "CrossPin_" (itoa (1+ j))) "STEEL" T)
    ;; v21.3 audit C02 / A07-012 / A07-015: all four crank pins the same length, down to the bottom of the
    ;; LOWEST crank-end bearing, so every pin carries its bearing over the full width and the rotor is balanced
    (setq zpin (- (c211:zv "rod0") (* (1- C211_N) C211_ROD_PITCH) (- C211_ROD_BOSS C211_ROD_T)))
    (c211:add (c211:cyl (car q) (cadr q) zpin C211_PIN_R (- (+ zc C211_CRANK_T) zpin))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
    ;; v21.3 item 10: retainer collars either side of this blade's 684ZZ (bearing from zr to zr + width)
    (setq zr (- rodz (- C211_ROD_BOSS C211_ROD_T)))
    (c211:add (c211:ring (car q) (cadr q) (- zr (caddr C211_PIN_RET) (cadr C211_PIN_RET)) (car C211_PIN_RET)
                         (+ C211_PIN_R 0.02) (cadr C211_PIN_RET))
              (strcat "PinRetainer_Lo_" (itoa (1+ j))) "AL" T)
    (c211:add (c211:ring (car q) (cadr q) (+ zr (caddr C211_RBC) (caddr C211_PIN_RET)) (car C211_PIN_RET)
                         (+ C211_PIN_R 0.02) (cadr C211_PIN_RET))
              (strcat "PinRetainer_Up_" (itoa (1+ j))) "AL" T)
    ;; rod (CFRP strip) from crank pin to eccentric pin. v19: eye R6 at both ends, a
    ;; ROD_BOSS-thick boss at the crank end (extends below the strip), 8 mm bearing bores
    (setq z0 rodz zb (- z0 (- C211_ROD_BOSS C211_ROD_T)))
    (setq s (c211:link q e C211_ROD_W z0 C211_ROD_T))
    (c211:uni s (c211:cyl (car e) (cadr e) (- z0 (- C211_ROD_BOSS_E C211_ROD_T)) C211_EYE_R C211_ROD_BOSS_E))
    (c211:uni s (c211:cyl (car q) (cadr q) zb C211_EYE_RC C211_ROD_BOSS))
    (c211:sub s (c211:cyl (car q) (cadr q) (- zb 1.0) (cadr C211_RBC) (+ C211_ROD_BOSS 2.0)))
    (c211:sub s (c211:cyl (car e) (cadr e) (- z0 2.0) (cadr C211_RBE) (+ C211_ROD_BOSS_E 3.0)))
    (c211:add s (strcat "Rod_" (itoa (1+ j))) "CFRP" T)
    ;; rod-eye bearings: 684ZZ in the crank boss, MR85ZZ centred in the eccentric eye
    (c211:add (c211:ring (car q) (cadr q) zb (cadr C211_RBC) (car C211_RBC) (caddr C211_RBC))
             (strcat "RodBrg684_" (itoa (1+ j))) "BRG_684" T)
    ;; v20 boss doubler on the inboard (blade-side) face of the lower spider
    (c211:add (c211:ring (car p) (cadr p) (+ zl C211_SPD_T) C211_DBL_R (+ C211_BUSH_RO 0.05) C211_DBL_T)
             (strcat "BossDoubler_" (itoa (1+ j))) "CFRP" T)
    (c211:add (c211:ring (car e) (cadr e) (- z0 (- C211_ROD_BOSS_E C211_ROD_T)) (cadr C211_RBE) (car C211_RBE) (caddr C211_RBE))
             (strcat "RodBrgMR84_" (itoa (1+ j))) "BRG_MR84" T)
    (setq j (1+ j)))
  ;; shaft: CFRP tube from lower hub to above the pulley
  (c211:add (c211:ring 0.0 0.0 0.0 C211_SHAFT_RO C211_SHAFT_RI
                     (+ (c211:zbelt) C211_PUL_H 3.0))
           "MainShaft" "CFRP" T)
  ;; v21.2: stepped spacer between the inner rings (rotates with the shaft)
  (c211:add (c211:spacer) "BearingSpacer" "AL" T)
  ;; v21.3 item 4: inner-ring location rings (rotate with the shaft)
  (c211:add (c211:ring 0.0 0.0 (+ (c211:zv "spd_hi") C211_SPD_T) C211_AXL_RO C211_SPC_RI
                       (- (c211:zcart) (c211:zv "spd_hi") C211_SPD_T)) "AxialRing_Lower" "AL" T)
  (c211:add (c211:ring 0.0 0.0 (+ (c211:zcart) C211_CART_L) C211_AXL_RO C211_SPC_RI
                       (- (c211:zbelt) (c211:zcart) C211_CART_L)) "AxialRing_Upper" "AL" T)
  (c211:add (c211:pulley (c211:zbelt)) (strcat "ShaftPulley_2MGT_" (itoa C211_PUL_TEETH) "T") "PACF" T))

(defun c211:spacer (/ z0 l s)
  (setq z0 (+ (c211:zcart) C211_BRG_W) l (- C211_BRG_SPAN C211_BRG_W)
        s (c211:cyl 0.0 0.0 z0 C211_SPC_RO l))
  (c211:uni s (c211:cyl 0.0 0.0 z0 C211_SPC_AB_RO C211_SPC_AB_H))
  (c211:uni s (c211:cyl 0.0 0.0 (- (+ z0 l) C211_SPC_AB_H) C211_SPC_AB_RO C211_SPC_AB_H))
  (c211:sub s (c211:cyl 0.0 0.0 (- z0 1.0) C211_SPC_RI (+ l 2.0)))
  s)

(defun c211:zbelt ()
  ;; bottom of the belt plane = 3 mm above the cartridge top
  (+ (c211:zcart) C211_CART_L 3.0))

(defun c211:zcart ()
  ;; cartridge bottom (= lower 6802 bottom face)
  (- (c211:zv "plate_hi") C211_CART_DROP))

(defun c211:mpul-z (/ zb)
  ;; bottom of the 16T pulley: centred on the 88T face (belt centreline)
  (setq zb (c211:zbelt))
  (+ zb (/ (- C211_PUL_H C211_MPUL_H) 2.0)))

(defun c211:drive-stack (/ cz zb mtop rh mp)
  ;; motor-side stack: riser + motor (+ gap + pulley hub, both 0 for the hubless pulley), so the
  ;; 16T face is centred on the 88T face. Returns z values and the shaft engagement in the pulley
  (setq cz (+ (c211:zv "plate_hi") C211_MOTOR_SEAT) zb (c211:zbelt) mp (c211:mpul-z)
        mtop (- mp C211_MPUL_HUB_H C211_MPUL_GAP) rh (- mtop C211_MOTOR_H cz))
  (list (list "motor_seat" cz) (list "riser_h" rh) (list "motor_top" mtop)
        (list "belt_plane" (list zb (+ zb C211_PUL_H)))
        (list "motor_pulley" (list mp (+ mp C211_MPUL_H)))
        (list "belt_centre_above_bell" (- (+ zb (/ C211_PUL_H 2.0)) mtop))
        (list "shaft_available" C211_MSHAFT_L)
        (list "shaft_engagement_in_pulley" (min C211_MSHAFT_L (- (+ mp C211_MPUL_H) mtop)))
        (list "shaft_stickout_needed" (- (+ mp C211_MPUL_H) mtop))))

(defun c211:motor-pulley (x y zb / s)
  ;; HUBLESS 16T Al pulley from ZB: flange, tooth body, flange; bore dia 5 (M5 thread not modelled)
  ;; v21.3 item 7: positive torque path independent of the thread hand: lower flange face bonded to the bell hub
  ;; face and the M5 thread set with Loctite 638 (about 5 N·m capacity against 0.44 N·m at the 600 W high-power edge)
  (setq s (c211:cyl x y zb C211_MPUL_TIP_R C211_MPUL_H))
  (c211:uni s (c211:cyl x y zb C211_MPUL_FL_R C211_MPUL_FL_T))
  (c211:uni s (c211:cyl x y (- (+ zb C211_MPUL_H) C211_MPUL_FL_T) C211_MPUL_FL_R C211_MPUL_FL_T))
  (c211:sub s (c211:cyl x y (- zb 1.0) C211_MSHAFT_R (+ C211_MPUL_H 2.0))))

(defun c211:pulley (z0 / s i a)
  ;; printed PA-CF GT2 pulley: toothed rim (as plain ring) + hub + 4 spokes
  (setq s (c211:ring 0.0 0.0 z0 C211_PUL_R (- C211_PUL_R 3.0) C211_PUL_H) i 0)
  (c211:uni s (c211:ring 0.0 0.0 z0 (+ C211_SHAFT_RO C211_PUL_HUB_T) (+ C211_SHAFT_RO 0.05) C211_PUL_H))
  (repeat 4
    (setq a (* i (/ pi 2.0)))
    (c211:uni s (c211:link (c211:pol (+ C211_SHAFT_RO 2.0) a) (c211:pol (- C211_PUL_R 2.0) a) 4.0
                         (+ z0 (/ (- C211_PUL_H 2.0) 2.0)) 2.0))
    (setq i (1+ i)))
  s)

(defun c211:side-plate (z0 extra tk / s ang p)
  (setq s (c211:cyl 0.0 0.0 z0 C211_PLATE_HUB_R tk))
  (foreach a (append C211_STANDOFF_ANGS extra)
    (setq p (c211:pol (if (member a extra) C211_MOTOR_DIST C211_STANDOFF_R) (c211:rad a)))
    (c211:uni s (c211:link '(0.0 0.0) p C211_ARM_W z0 tk))
    (c211:uni s (c211:cyl (car p) (cadr p) z0 (if (member a extra) (+ C211_MOTOR_R 2.0) 7.0) tk)))
  s)

(defun c211:cartridge (cb fz / s a p zp)
  ;; Al cartridge from CB (wall 2 mm at the bearing lands, 1.5 between, length span + W)
  ;; with a 3-lug flange whose underside is at FZ (top face of the upper plate)
  (setq s (c211:cyl 0.0 0.0 cb C211_CART_RO C211_CART_LAND))
  (c211:uni s (c211:cyl 0.0 0.0 (- (+ cb C211_CART_L) C211_CART_LAND) C211_CART_RO C211_CART_LAND))
  (c211:uni s (c211:cyl 0.0 0.0 cb C211_CART_RO_MID C211_CART_L))
  (c211:uni s (c211:cyl 0.0 0.0 fz C211_CART_RO C211_CFL_T))
  (foreach a C211_STANDOFF_ANGS
    (setq p (c211:pol C211_CFL_R (c211:rad a)))
    (c211:uni s (c211:link '(0.0 0.0) p C211_CFL_W fz C211_CFL_T)))
  ;; PAD-ROOT FIX: lug pair at the motor angle, on the pad top skin and under the plate
  ;; (pad bottom skin), so the pad root moment goes into the cartridge
  (if (> C211_PAD_T 0.0)
    (progn (setq zp (- fz C211_PLATE_T) p (c211:pol (- (+ C211_CFL_R 4.0) (/ C211_PAD_LUG_W 2.0)) (c211:rad C211_MOTOR_ANG)))
           (c211:uni s (c211:link '(0.0 0.0) p C211_PAD_LUG_W (+ zp C211_PAD_T) C211_CFL_T))
           ;; v21.3 item 2: the lower lug is no longer part of the cartridge (c211:cart-lower-lug):
           ;; with lugs above and below the plate the one-piece cartridge could not be fitted
           ;; M2.5 clamp bolt hole through the upper pad lug, on the flange-hole radius
           (setq p (c211:pol C211_CFL_R (c211:rad C211_MOTOR_ANG)))
           (c211:sub s (c211:cyl (car p) (cadr p) (- fz 1.0) C211_CFL_HOLE_R (+ C211_CFL_T 2.0)))))
  (c211:sub s (c211:cyl 0.0 0.0 (- cb 1.0) C211_BRG_RO (+ C211_CART_L 2.0)))
  ;; v21.3 item 4: locating lip under the upper 61804 outer ring
  (c211:uni s (c211:ring 0.0 0.0 (- (+ cb C211_BRG_SPAN) C211_AXL_LIP_T) C211_BRG_RO C211_AXL_LIP_RI C211_AXL_LIP_T))
  (foreach a C211_STANDOFF_ANGS
    (setq p (c211:pol C211_CFL_R (c211:rad a)))
    (c211:sub s (c211:cyl (car p) (cadr p) (- fz 1.0) C211_CFL_HOLE_R (+ C211_CFL_T 2.0))))
  s)

(defun c211:cart-lower-lug (fz / s zl p)
  ;; v21.3 checklist item 2: separate 6061 lower pad lug. A ring (bore = cartridge land + 2 x GAP)
  ;; slides up the cartridge's lower land from below after the cartridge is dropped in from the top,
  ;; is bonded to the land (Loctite 638) and clamped to the upper pad lug through the pad root by one
  ;; M2.5 bolt. Same lug outline and thickness as the old integral lug.
  (setq zl (- fz C211_PLATE_T C211_CFL_T) p (c211:pol (- (+ C211_CFL_R 4.0) (/ C211_PAD_LUG_W 2.0)) (c211:rad C211_MOTOR_ANG)))
  (setq s (c211:cyl 0.0 0.0 zl (+ C211_CART_RO C211_CLUG_RING) C211_CFL_T))
  (c211:uni s (c211:link '(0.0 0.0) p C211_PAD_LUG_W zl C211_CFL_T))
  (c211:sub s (c211:cyl 0.0 0.0 (- zl 1.0) (+ C211_CART_RO C211_CLUG_GAP) (+ C211_CFL_T 2.0)))
  (setq p (c211:pol C211_CFL_R (c211:rad C211_MOTOR_ANG)))
  (c211:sub s (c211:cyl (car p) (cadr p) (- zl 1.0) C211_CFL_HOLE_R (+ C211_CFL_T 2.0)))
  s)

(defun c211:tt-windows (s ttz / a0 d k a1 a2 pts i n ri ro)
  ;; L9: C211_TT_POCKETS windows (annular sectors) through the PA-CF web. Spoke 0 is the
  ;; solid sector at the eccentric direction (+-SKIP); the others are TT_SPOKE_W wide at RI
  (setq ri C211_TT_POCKET_RI ro C211_TT_POCKET_RO a0 C211_ECC_ANG n 8
        d (c211:deg (atan (/ C211_TT_SPOKE_W 2.0) (sqrt (- (* ri ri) (* 0.25 C211_TT_SPOKE_W C211_TT_SPOKE_W))))) k 0)
  (repeat C211_TT_POCKETS
    (setq a1 (+ a0 (* k (/ 360.0 C211_TT_POCKETS)) (if (= k 0) C211_TT_POCKET_SKIP d))
          a2 (- (+ a0 (* (1+ k) (/ 360.0 C211_TT_POCKETS))) (if (= k (1- C211_TT_POCKETS)) C211_TT_POCKET_SKIP d))
          pts nil i 0)
    (repeat (1+ n) (setq pts (append pts (list (c211:pol ri (c211:rad (+ a1 (* i (/ (- a2 a1) n))))))) i (1+ i)))
    (setq i n)
    (repeat (1+ n) (setq pts (append pts (list (c211:pol ro (c211:rad (+ a1 (* i (/ (- a2 a1) n))))))) i (1- i)))
    (c211:sub s (c211:prism pts (- ttz 1.0) (+ C211_TT_T 2.0)))
    (setq k (1+ k)))
  s)

;;; ------------------------- v21.1 rev 5: ADJUSTABLE ECCENTRIC STOP --------------------------
;;; design_margin_study.md 9.7 / kinematics_template_tables.md 6.4: an M3 set screw (0.5 pitch,
;;; cup point, A2) in a 6061 lug at the outer end of the insert slot bears on the eccentric pin
;;; along the slot and is locked by an M3 thin jam nut in a window of the lug (nut tightened
;;; against the inner face of the window). v21.3: it sets the static pre-set 11.0-11.6 mm (nominal 11.3,
;;; trimmed on the rig) and reaches the slot end e 10.0 with the M3 x 12 screw (was 12.0-12.9 / M3 x 10);
;;; 1/8 turn = 0.06 mm. The screw follows the pin (tip 0.05 off the pin); below e = 11.55 it stays
;;; at its innermost position with full nut engagement (e = 10: 0.35 mm off the pin).
;;; Local frame: x radial along the eccentric direction, y lateral, z = WCS z; rotated to ECC_ANG.
(defun c211:xmove (o x0 zc)
  ;; solid built along +z from z = 0 -> along local +x from x0, axis at y 0, z zc
  (vla-Rotate3D o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point '(0.0 1.0 0.0)) (/ pi 2.0))
  (vla-Move o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point (list (float x0) 0.0 (float zc)))) o)
(defun c211:xrod (x0 x1 zc r) (c211:xmove (c211:cyl 0.0 0.0 0.0 r (- x1 x0)) x0 zc))
(defun c211:xhex (x0 x1 zc af / r h)
  ;; hex prism along local +x, across flats AF, flats top/bottom (WCS z), corners lateral
  (setq r (/ af (sqrt 3.0)) h (/ af 2.0))
  (c211:xmove (c211:prism (list (list 0.0 r) (list (- h) (/ r 2.0)) (list (- h) (- (/ r 2.0)))
                                (list 0.0 (- r)) (list h (- (/ r 2.0))) (list h (/ r 2.0)))
                          0.0 (- x1 x0))
              x0 zc))
(defun c211:stop-tip ()
  ;; screw tip radius: 0.05 off the pin, but never so far in that the nut loses full engagement
  (max (+ C211_ECC C211_EPIN_R C211_SS_GAP) (- (+ C211_STOP_WIN_R0 C211_STOP_WIN_W) C211_SS_L)))
(defun c211:stop-lug (ttz / lug r0)
  ;; lug box from the slot end radius to STOP_LUG_RO, full web width, ttz .. ttz + LUG_H (local frame)
  (setq r0 (cadr C211_ECC_SLOT))
  (c211:box r0 (- (/ C211_INS_WEB 2.0)) ttz (- C211_STOP_LUG_RO r0) C211_INS_WEB C211_STOP_LUG_H))
(defun c211:stop-window (z0 h)
  (c211:box C211_STOP_WIN_R0 (- (/ C211_STOP_WIN_Y 2.0)) z0 C211_STOP_WIN_W C211_STOP_WIN_Y h))
(defun c211:stop-parts (ttz / a zc rt s n)
  (setq a (c211:rad C211_ECC_ANG) zc (+ ttz C211_STOP_Z) rt (c211:stop-tip))
  ;; set screw ISO 4029 M3 x 12 A2 (v21.3 item 9; was x 10), modelled at the pitch diameter, hex socket AF 1.5 x 2 deep
  (setq s (c211:xrod rt (+ rt C211_SS_L) zc C211_SS_RP))
  (c211:sub s (c211:xhex (- (+ rt C211_SS_L) C211_SS_HEX_D) (+ rt C211_SS_L 1.0) zc C211_SS_HEX))
  (c211:xform s 0.0 0.0 a)
  (c211:add s "EccStop_SetScrew_M3x12" "STAINLESS" nil)
  ;; jam nut ISO 4035 M3 A2 (s 5.5, m 1.8), seated 0.05 off the inner face of the window
  (setq n (c211:xhex (+ C211_STOP_WIN_R0 C211_SS_GAP) (+ C211_STOP_WIN_R0 C211_SS_GAP C211_JN_T) zc C211_JN_AF))
  (c211:sub n (c211:xrod (- C211_STOP_WIN_R0 1.0) (+ C211_STOP_WIN_R0 C211_JN_T 1.0) zc C211_SS_HOLE_R))
  (c211:xform n 0.0 0.0 a)
  (c211:add n "EccStop_JamNut_M3" "STAINLESS" nil))
(defun c211:stop-geom (/ rt slot-end inner outer)
  ;; thread engagement, walls and adjustment range of the stop [CALC from the parameters]
  (setq rt (c211:stop-tip) slot-end (+ (cadr C211_ECC_SLOT) C211_EPIN_R)
        inner (- C211_STOP_WIN_R0 slot-end)
        outer (max 0.0 (- (min (+ rt C211_SS_L) C211_STOP_LUG_RO) (+ C211_STOP_WIN_R0 C211_STOP_WIN_W))))
  (list (list "e_mm" C211_ECC) (list "tip_r_mm" rt) (list "back_r_mm" (+ rt C211_SS_L))
        (list "inner_thread_mm" inner) (list "inner_threads" (/ inner C211_SS_PITCH))
        (list "outer_thread_mm" outer) (list "nut_m_mm" C211_JN_T)
        (list "wall_above_major_mm" (- C211_STOP_LUG_H C211_STOP_Z 1.5))
        (list "wall_below_major_mm" (- C211_STOP_Z 1.5))
        (list "wall_side_major_mm" (- (/ C211_INS_WEB 2.0) 1.5))
        (list "window_side_wall_mm" (/ (- C211_INS_WEB C211_STOP_WIN_Y) 2.0))
        (list "screw_bottom_above_tt_top_mm" (- C211_STOP_Z C211_SS_RP C211_TT_T))
        (list "nut_top_above_ttz_mm" (+ C211_STOP_Z (/ C211_JN_AF 2.0)))
        (list "lowest_rod_eye_above_ttz_mm" (- (+ C211_TT_T C211_TT_GAP) (- C211_ROD_BOSS_E C211_ROD_T)))
        (list "e_range_full_nut_mm" (list (- (+ C211_STOP_WIN_R0 C211_STOP_WIN_W) C211_SS_L C211_EPIN_R C211_SS_GAP)
                                          (- (cadr C211_ECC_SLOT) 0.0)))
        ;; inner-section strip capacity in 6061-T6 (shear 207 MPa, ASM), half the pitch cylinder
        (list "strip_inner_N" (* pi 2.0 C211_SS_RP inner 0.5 207.0))
        ;; pin force at 2490 rpm (the v21.1 rated speed), design_margin_study.md 9.7; about 37.6 N at 2495 rpm
        (list "pin_force_rated_N" 37.4)))
(defun c211:stop-check (/ out nm)
  ;; static interference of the stop parts with every other solid in the CURRENT build
  (foreach s *c211-objs*
    (if (wcmatch (cadr s) "EccStop_*")
      (foreach r *c211-objs*
        (if (and (not (eq (car r) (car s))) (c211:hit (car s) (car r)))
          (setq out (cons (list (cadr s) (cadr r)) out))))))
  out)

(defun c211:tt-insert (ttz e / s a e1 e2)
  ;; 6061 insert: skirt around the 6800 outer ring (0.5 mm above the plate), disc in the
  ;; turntable plane with spigot clearance, web + slotted boss carrying the eccentric pin
  ;; (shouldered dowel clamped by an M5 thin nut under the web; nut not modelled)
  (setq s (c211:cyl 0.0 0.0 (- ttz (- C211_TTB_W 0.5)) C211_INS_RO (+ (- C211_TTB_W 0.5) C211_TT_T)))
  ;; slotted pin seat along the eccentric direction, C211_ECC_SLOT (r min, r max)
  (setq a (c211:rad C211_ECC_ANG) e1 (c211:pol (car C211_ECC_SLOT) a) e2 (c211:pol (cadr C211_ECC_SLOT) a))
  (c211:uni s (c211:link '(0.0 0.0) e2 C211_INS_WEB ttz C211_TT_T))
  (c211:uni s (c211:link e1 e2 (* 2.0 C211_INS_BOSS_R) ttz (+ C211_TT_T C211_INS_BOSS_H)))
  (c211:sub s (c211:cyl 0.0 0.0 (- ttz C211_TTB_W) C211_TTB_RO C211_TTB_W))
  (c211:sub s (c211:cyl 0.0 0.0 (- ttz C211_TTB_W) (+ C211_TTB_RI 0.3) (+ C211_TTB_W C211_TT_T 1.0)))
  ;; rev 5: stop lug at the outer slot end, tapped M3 bore on the slot axis, jam-nut window
  (if C211_STOP_ON
    (progn
      (c211:uni s (c211:xform (c211:stop-lug ttz) 0.0 0.0 a))
      (c211:sub s (c211:xform (c211:xrod (- (cadr C211_ECC_SLOT) 1.0) (+ C211_STOP_LUG_RO 1.0) (+ ttz C211_STOP_Z) C211_SS_HOLE_R) 0.0 0.0 a))
      (c211:sub s (c211:xform (c211:stop-window (+ ttz C211_STOP_WIN_Z0) (+ C211_STOP_LUG_H 1.0)) 0.0 0.0 a))))
  (c211:sub s (c211:link e1 e2 (* 2.0 C211_EPIN_R) (- ttz 1.0) (+ C211_TT_T C211_INS_BOSS_H 2.0)))
  ;; v21.3 item 3: nut channel under the web, open at the bottom face, square ends past the slot ends
  (c211:sub s (c211:epin-channel ttz a))
  s)

(defun c211:epin-channel (ttz a / w h)
  ;; channel for the captive square nut: x from slot min - S/2 - 0.1 to slot max + S/2 + 0.1, W wide,
  ;; from 1 mm below ttz to ttz + H
  (setq w (car C211_EPIN_CH) h (cadr C211_EPIN_CH))
  (c211:xform (c211:box (- (car C211_ECC_SLOT) (/ (car C211_EPIN_NUT) 2.0) 0.1) (- (/ w 2.0)) (- ttz 1.0)
                        (+ (- (cadr C211_ECC_SLOT) (car C211_ECC_SLOT)) (car C211_EPIN_NUT) 0.2) w (+ h 1.0))
              0.0 0.0 a))

(defun c211:epin-parts (ttz e / s zb zt n hs)
  ;; turned pin: M3 thread tail in the nut, Ø4 body from the channel ceiling to the top, collar on the boss
  (setq zb (+ ttz (- (cadr C211_EPIN_CH) (cadr C211_EPIN_NUT))) zt (+ (c211:zv "rod0") C211_ROD_T 2.0))
  (setq s (c211:cyl (car e) (cadr e) zb C211_EPIN_THREAD_R (- (+ ttz (cadr C211_EPIN_CH)) zb)))
  (c211:uni s (c211:cyl (car e) (cadr e) (+ ttz (cadr C211_EPIN_CH)) C211_EPIN_R (- zt ttz (cadr C211_EPIN_CH))))
  (c211:uni s (c211:cyl (car e) (cadr e) (+ ttz C211_TT_T C211_INS_BOSS_H) (car C211_EPIN_COLLAR) (cadr C211_EPIN_COLLAR)))
  (c211:add s "EccentricPin" "STEEL" nil)
  ;; DIN 562 M3 square nut, sides along the slot, bore = thread major (line-on-line)
  (setq hs (/ (car C211_EPIN_NUT) 2.0))
  (setq n (c211:box (- hs) (- hs) zb (car C211_EPIN_NUT) (car C211_EPIN_NUT) (cadr C211_EPIN_NUT)))
  (c211:sub n (c211:cyl 0.0 0.0 (- zb 1.0) C211_EPIN_THREAD_R (+ (cadr C211_EPIN_NUT) 2.0)))
  (c211:xform n (car e) (cadr e) (c211:rad C211_ECC_ANG))
  (c211:add n "EccPinNut_DIN562_M3" "STEEL" nil))

(defun c211:arm-rect (x0 x1 w zp h / a c sn)
  ;; prism along the motor arm: axial x0..x1, half-width w, from zp, height h
  (setq a (c211:rad C211_MOTOR_ANG) c (cos a) sn (sin a))
  (c211:prism (mapcar '(lambda (u) (list (- (* (car u) c) (* (cadr u) sn)) (+ (* (car u) sn) (* (cadr u) c))))
                     (list (list x0 (- w)) (list x1 (- w)) (list x1 w) (list x0 w)))
             zp h))

(defun c211:motor-pad (zp / a c sn x0 x1 w pts)
  ;; rectangle PAD_W wide along the motor arm from the rotor axis to the motor centre, plus a
  ;; disc of dia PAD_W under the motor; full sandwich thickness PAD_T from the plate bottom.
  ;; The bore (PAD_R0) and the flange-lug recesses are cut with a copy of the cartridge.
  (setq a (c211:rad C211_MOTOR_ANG) c (cos a) sn (sin a) x0 0.0 x1 C211_MOTOR_DIST w (/ C211_PAD_W 2.0))
  (setq pts (mapcar '(lambda (u) (list (- (* (car u) c) (* (cadr u) sn)) (+ (* (car u) sn) (* (cadr u) c))))
                    (list (list x0 (- w)) (list x1 (- w)) (list x1 w) (list x0 w))))
  (c211:sub (c211:uni (c211:prism pts zp C211_PAD_T)
                    (c211:cyl (* x1 c) (* x1 sn) zp w C211_PAD_T))
           (c211:cyl 0.0 0.0 (- zp 1.0) (min C211_PAD_R0 (+ C211_CART_RO 0.05)) (+ C211_PAD_T 2.0))))

(defun c211:foot-bond (/ d ab ap cap)
  ;; strut-foot bond: spigot (dia = standoff bore - 0.1) bonded over SPIGOT_L inside the CFRP
  ;; standoff, plus the foot base annulus on the plate top. FOS uses the spigot bond ONLY.
  (setq d (* 2.0 (- C211_STANDOFF_RI 0.05))
        ab (* pi d C211_FOOT_SPIGOT_L)
        ap (* pi (- (* C211_FOOT_R C211_FOOT_R) (* C211_STANDOFF_RO C211_STANDOFF_RO)))
        cap (* ab C211_BOND_TAU))
  (list (list "spigot_dia_mm" d) (list "spigot_len_mm" C211_FOOT_SPIGOT_L) (list "bond_area_mm2" ab)
        (list "base_annulus_mm2_not_counted" ap) (list "tau_allow_MPa" C211_BOND_TAU)
        (list "capacity_N" cap) (list "load_N" C211_STRUT_LOAD) (list "FOS" (/ cap C211_STRUT_LOAD))
        (list "standoff_wall_mm" (- C211_STANDOFF_RO C211_STANDOFF_RI))
        (list "wall_shear_MPa" (/ C211_STRUT_LOAD (* pi (* 2.0 C211_STANDOFF_RO) C211_FOOT_SPIGOT_L)))))

(defun c211:strut-angs (/ i out)
  ;; the standoff angles when STRUT_N = 3, else STRUT_N evenly from 90 deg
  (if (= C211_STRUT_N (length C211_STANDOFF_ANGS)) C211_STANDOFF_ANGS
    (progn (setq i 0)
           (repeat C211_STRUT_N (setq out (cons (+ 90.0 (* i (/ 360.0 C211_STRUT_N))) out) i (1+ i)))
           (reverse out))))

(defun c211:struts (zp / zt ztop zs p0 p1 d ll tilt o col ft u)
  ;; cartridge-top collar with STRUT_N lugs, CFRP struts to Al feet on the standoff tops
  (if (> C211_STRUT_N 0)
    (progn
      (setq ztop (+ (c211:zcart) C211_CART_L) zt (- ztop C211_COLLAR_H) zs (+ zp C211_PLATE_T))
      (setq o (c211:ring 0.0 0.0 zt (+ C211_CART_RO C211_COLLAR_T) (+ C211_CART_RO 0.05) C211_COLLAR_H))
      (foreach a (c211:strut-angs)
        (c211:uni o (c211:link (c211:pol (+ C211_CART_RO 0.5) (c211:rad a)) (c211:pol C211_COLLAR_LUG_R (c211:rad a))
                             C211_COLLAR_LUG_W zt C211_COLLAR_H)))
      (c211:sub o (c211:cyl 0.0 0.0 (- zt 1.0) (+ C211_CART_RO 0.05) (+ C211_COLLAR_H 2.0)))
      ;; v21.3 item 4: lip over the cartridge top face and the upper 61804 outer ring (retains it upward);
      ;; mass cut 27 Nov: three AXL_TAB_W tabs at the strut angles instead of a full ring
      (foreach a (c211:strut-angs)
        (c211:uni o (c211:xform (c211:box C211_AXL_LIP_RI (- (/ C211_AXL_TAB_W 2.0)) ztop
                                          (- (+ C211_CART_RO C211_COLLAR_T) C211_AXL_LIP_RI) C211_AXL_TAB_W C211_AXL_LIP_T)
                                0.0 0.0 (c211:rad a))))
      (c211:add o "StrutCollar" "AL" nil)
      (setq col o)
      (foreach a (c211:strut-angs)
        (setq p1 (c211:pol C211_STANDOFF_R (c211:rad a)))
        (setq ft (c211:uni (c211:cyl (car p1) (cadr p1) zs C211_FOOT_R C211_FOOT_H)
                          (c211:cyl (car p1) (cadr p1) (- zs C211_FOOT_SPIGOT_L) (- C211_STANDOFF_RI 0.05) C211_FOOT_SPIGOT_L)))
        ;; v21.3 item 6: M3 tapped blind hole in the foot top (vehicle mounting point)
        (c211:sub ft (c211:cyl (car p1) (cadr p1) (- (+ zs C211_FOOT_H) C211_FOOT_TAP_D) C211_M3_TAP_R (+ C211_FOOT_TAP_D 1.0)))
        (c211:add ft (strcat "StrutFoot_" (itoa (fix a))) "AL" nil)
        ;; strut axis: lug (r = LUG_R - 3, collar mid-height) -> foot (r = STANDOFF_R - 4, foot mid-height)
        (setq p0 (append (c211:pol (- C211_COLLAR_LUG_R 3.0) (c211:rad a)) (list (+ zt (/ C211_COLLAR_H 2.0))))
              p1 (append (c211:pol (- C211_STANDOFF_R 4.0) (c211:rad a)) (list (+ zs (/ C211_FOOT_H 2.0))))
              d (mapcar '- p1 p0) ll (distance p0 p1)
              tilt (atan (sqrt (+ (* (car d) (car d)) (* (cadr d) (cadr d)))) (caddr d)))
        ;; v21.3 item 16: the tube stops outside the collar lug (STRUT_IN0 along the axis from p0) and the foot
        ;; (STRUT_IN1 from p1); Al spigots from both parts go STRUT_SPG_L into the tube bore (bonded)
        (setq u (mapcar '(lambda (x) (/ x ll)) d))
        (setq o (c211:strut-cyl (mapcar '+ p0 (mapcar '(lambda (x) (* x C211_STRUT_IN0)) u)) tilt d
                                C211_STRUT_RO (- ll C211_STRUT_IN0 C211_STRUT_IN1)))
        (c211:sub o (c211:strut-cyl (mapcar '+ p0 (mapcar '(lambda (x) (* x (- C211_STRUT_IN0 1.0))) u)) tilt d
                                    C211_STRUT_RI (+ ll 2.0)))
        (c211:add o (strcat "Strut_" (itoa (fix a))) "CFRP" nil)
        (c211:uni col (c211:strut-cyl (mapcar '+ p0 (mapcar '(lambda (x) (* x (- C211_STRUT_IN0 0.6))) u)) tilt d
                                      (- C211_STRUT_RI 0.02) (+ C211_STRUT_SPG_L 0.6)))
        (c211:uni ft (c211:strut-cyl (mapcar '- p1 (mapcar '(lambda (x) (* x (+ C211_STRUT_IN1 C211_STRUT_SPG_L))) u)) tilt d
                                     (- C211_STRUT_RI 0.02) (+ C211_STRUT_SPG_L 0.6)))))))

(defun c211:strut-cyl (base tilt d r l / o)
  ;; solid cylinder of radius r and length l along the strut direction (tilt, plan angle of d), from base
  (setq o (c211:cyl 0.0 0.0 0.0 r l))
  (vla-Rotate3D o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point '(0.0 1.0 0.0)) tilt)
  (vla-Rotate o (vlax-3d-point '(0.0 0.0 0.0)) (atan (cadr d) (car d)))
  (vla-Move o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point base))
  o)

(defun c211:build-fixed (/ e zp zlo ttz sx mz cz ms s v ds rh ins zb a pad root cart k pp)
  (setq e (c211:E) zp (c211:zv "plate_hi")
        ttz (c211:ttz)
        ;; lower plate bottom
        zlo (c211:zlo))
  ;; upper side plate (with motor pad), flanged cartridge, two 6802 at C211_BRG_SPAN centres
  (setq s (c211:side-plate zp (list C211_MOTOR_ANG) C211_PLATE_T))
  ;; through-hole: cartridge OD when the cartridge passes through, else shaft clearance
  (c211:sub s (c211:cyl 0.0 0.0 (- zp 1.0) (if (> C211_CART_DROP 0.0) (+ C211_CART_RO 0.05) (+ C211_SHAFT_RO 1.0)) (+ C211_PLATE_T 2.0)))
  (setq cz (+ zp C211_PLATE_T) ms (+ zp C211_MOTOR_SEAT) cart (c211:cartridge (c211:zcart) cz))
  (if (> C211_PAD_T 0.0)
    (progn (c211:sub s (vla-Copy (setq pad (c211:motor-pad zp))))
           ;; pad bore + lug recesses = cartridge shape; plate also clears the lower motor lug
           (c211:sub pad (vla-Copy cart))
           (c211:sub s (vla-Copy cart))
           ;; dense-core root insert: the pad part from the bore to s = PAD_ROOT_S
           (setq root (vla-Copy pad))
           (vla-Boolean root 1 (c211:arm-rect -30.0 C211_PAD_ROOT_S 40.0 (- zp 1.0) (+ C211_PAD_T 2.0)))
           (c211:sub pad (c211:arm-rect -30.0 C211_PAD_ROOT_S 40.0 (- zp 1.0) (+ C211_PAD_T 2.0)))))
  (c211:add s "UpperSidePlate" "SANDWICH" nil)
  (if pad (c211:add pad "MotorPad" "SANDWICH_PAD" nil))
  (if root (c211:add root "MotorPadRoot" "SANDWICH_PADROOT" nil))
  (c211:struts zp)
  (c211:add cart "BearingCartridge" "AL" nil)
  (if (> C211_PAD_T 0.0) (c211:add (c211:cart-lower-lug cz) "CartridgeLowerLug" "AL" nil))
  (foreach bz (list (c211:zcart) (- (+ (c211:zcart) C211_CART_L) C211_BRG_W))
    (c211:add (c211:ring 0.0 0.0 bz C211_BRG_RO C211_BRG_RI C211_BRG_W) "MainBearing_61804" "BRG61804" nil))
  ;; motor stack: PA-CF riser, V2812 envelope with its shaft stub, hubbed 16T pulley
  (setq mz (c211:pol C211_MOTOR_DIST (c211:rad C211_MOTOR_ANG)) ds (c211:drive-stack)
        rh (cadr (assoc "riser_h" ds)) zb (c211:zbelt))
  (if (< rh 0.0) (progn (princ "\nMotor stack does not fit under the belt plane.") (exit)))
  ;; riser: 4 Al M3 standoffs on the motor's dia 19 square pattern (rotated with the motor arm)
  (if (> rh 0.0)
    (progn (setq k 0)
      (repeat 4
        (setq pp (c211:v+ mz (c211:pol C211_RISER_BC_R (c211:rad (+ C211_MOTOR_ANG C211_RISER_POST_ANG0 (* k 90.0))))))
        (c211:add (c211:ring (car pp) (cadr pp) ms C211_RISER_POST_RO C211_RISER_POST_RI rh)
                  (strcat "MotorStandoff_" (itoa (1+ k))) "AL" nil)
        (setq k (1+ k)))))
  (setq s (c211:cyl (car mz) (cadr mz) (+ ms rh) C211_MOTOR_R C211_MOTOR_H))
  (c211:uni s (c211:cyl (car mz) (cadr mz) (+ ms rh C211_MOTOR_H -0.5) C211_MSHAFT_R (+ C211_MSHAFT_L 0.5)))
  (c211:add s "Motor_V2812_KV925" "MOTOR" nil)
  (c211:add (c211:motor-pulley (car mz) (cadr mz) (c211:mpul-z)) (strcat "MotorPulley_2MGT_" (itoa C211_MPUL_TEETH) "T_hubless") "AL" nil)
  ;; lower side plate, turntable spigot, turntable bearing, gear turntable + Al insert + pin
  (setq s (c211:side-plate zlo nil C211_PLATE_T_LO))
  ;; v21.3 item 1: gearmotor tab and gearbox window
  (setq sx (+ C211_TT_PR C211_PINION_R))
  (c211:uni s (c211:link '(0.0 0.0) (list C211_GM_TAB_X 0.0) C211_GM_TAB_W zlo C211_PLATE_T_LO))
  (c211:sub s (c211:box (- sx (/ (car C211_GM_WIN) 2.0)) (- (/ (cadr C211_GM_WIN) 2.0)) (- zlo 1.0)
                        (car C211_GM_WIN) (cadr C211_GM_WIN) (+ C211_PLATE_T_LO 2.0)))
  (c211:add s "LowerSidePlate" "SANDWICH_LO" nil)
  (c211:add (c211:ring 0.0 0.0 zlo C211_TTB_RI C211_SPIGOT_RI (+ C211_PLATE_T_LO C211_TTB_W C211_TT_T)) "TurntableSpigot" "AL" nil)
  (c211:add (c211:ring 0.0 0.0 (+ zlo C211_PLATE_T_LO) C211_TTB_RO C211_TTB_RI C211_TTB_W) "TurntableBearing_6800" "BRG6800" nil)
  (setq ins (c211:tt-insert ttz e))
  (setq s (c211:cyl 0.0 0.0 ttz C211_TT_PR C211_TT_T))
  ;; pocket for the insert (printed 0.15 undersize in practice; modelled line-on-line)
  (c211:sub s (vla-Copy ins))
  ;; the insert's own bore and pin slot are voids in the copy: cut them too, otherwise
  ;; PA-CF islands remain inside the insert (found in the v19 STEP: 3 lumps)
  (c211:sub s (c211:cyl 0.0 0.0 (- ttz 1.0) (+ C211_TTB_RI 0.3) (+ C211_TT_T 2.0)))
  (setq a (c211:rad C211_ECC_ANG))
  (c211:sub s (c211:link (c211:pol (car C211_ECC_SLOT) a) (c211:pol (cadr C211_ECC_SLOT) a) (* 2.0 C211_EPIN_R)
                       (- ttz 1.0) (+ C211_TT_T 2.0)))
  ;; rev 5: the jam-nut window is a void in the insert copy, cut it from the PA-CF too (no island)
  (if C211_STOP_ON (c211:sub s (c211:xform (c211:stop-window (- ttz 1.0) (+ C211_TT_T 2.0)) 0.0 0.0 a)))
  ;; v21.3 item 3: the nut channel is a void in the insert copy too
  (c211:sub s (c211:epin-channel ttz a))
  (c211:tt-windows s ttz)
  (c211:add s (strcat "VectorTurntable_Gear_m08_" (itoa C211_TT_TEETH) "T") "PACF" nil)
  (c211:add ins "TurntableInsert_6061" "AL" nil)
  ;; v21.3 item 3: clamped eccentric pin (collar + M3 tail) and its captive square nut
  (c211:epin-parts ttz e)
  ;; rev 5: adjustable eccentric stop (set screw + jam nut)
  (if C211_STOP_ON (c211:stop-parts ttz))
  ;; XL330 below the lower plate, 15T brass pinion meshing on the pitch circles
  ;; v21.3 item 1: gearbox face flush with the lower-plate top (zf), body hanging below
  (setq sx (+ C211_TT_PR C211_PINION_R) v C211_SERVO zf (+ zlo C211_PLATE_T_LO))
  (c211:add (c211:box (- sx (/ (car v) 2.0)) (- (/ (cadr v) 2.0)) (- zf (caddr v)) (car v) (cadr v) (caddr v))
           "VectorServo_Pololu5200" "SERVO" nil)
  ;; 15T pinion with a hub down to GAP above the plate, bored for the 3 mm shaft
  (setq s (c211:cyl sx 0.0 ttz C211_PINION_R C211_TT_T))
  (c211:uni s (c211:cyl sx 0.0 (+ zf C211_PIN_HUB_GAP) C211_PIN_HUB_R (- ttz zf C211_PIN_HUB_GAP)))
  (c211:sub s (c211:cyl sx 0.0 (- zf 1.0) C211_GM_SHAFT_R (+ (- ttz zf) C211_TT_T 2.0)))
  (c211:add s (strcat "ServoPinion_m08_" (itoa C211_PINION_TEETH) "T") C211_PINION_MAT nil)
  (c211:add (c211:cyl sx 0.0 zf C211_GM_SHAFT_R C211_GM_SHAFT_L) "ServoOutputShaft" "SERVO" nil)
  ;; PA-CF cradle: sleeve through the window and below the flange, flange under the plate, M2 slots
  (setq s (c211:box (- sx (/ (car C211_GM_SLV) 2.0)) (- (/ (cadr C211_GM_SLV) 2.0))
                    (- zlo (caddr C211_GM_FL) C211_GM_SLV_BELOW)
                    (car C211_GM_SLV) (cadr C211_GM_SLV) (+ C211_PLATE_T_LO (caddr C211_GM_FL) C211_GM_SLV_BELOW)))
  (c211:uni s (c211:box (- sx (/ (car C211_GM_FL) 2.0)) (- (/ (cadr C211_GM_FL) 2.0)) (- zlo (caddr C211_GM_FL))
                        (car C211_GM_FL) (cadr C211_GM_FL) (caddr C211_GM_FL)))
  (c211:sub s (c211:box (- sx (/ (car v) 2.0) C211_GM_GAP) (- (+ (/ (cadr v) 2.0) C211_GM_GAP)) (- zf (caddr v))
                        (+ (car v) (* 2.0 C211_GM_GAP)) (+ (cadr v) (* 2.0 C211_GM_GAP)) (+ (caddr v) 1.0)))
  (foreach dx (list (- (caddr C211_GM_SLOT)) (caddr C211_GM_SLOT))
    (c211:sub s (c211:link (list (- (+ sx dx) (/ (- (cadr C211_GM_SLOT) (car C211_GM_SLOT)) 2.0)) 0.0)
                           (list (+ sx dx (/ (- (cadr C211_GM_SLOT) (car C211_GM_SLOT)) 2.0)) 0.0)
                           (car C211_GM_SLOT) (- zlo (caddr C211_GM_FL) 1.0) (+ (caddr C211_GM_FL) 2.0))))
  (c211:add s "GearmotorCradle" "PACF" nil)
  ;; standoffs
  (foreach a C211_STANDOFF_ANGS
    (setq v (c211:pol C211_STANDOFF_R (c211:rad a)))
    (c211:add (c211:ring (car v) (cadr v) zlo C211_STANDOFF_RO C211_STANDOFF_RI (- (+ zp C211_PLATE_T) zlo))
             (strcat "Standoff_" (itoa (fix a))) "CFRP" nil)
    ;; v21.3 item 6: tapped M3 end plug, flush with the lower plate bottom (vehicle mounting point)
    (c211:add (c211:ring (car v) (cadr v) zlo (- C211_STANDOFF_RI 0.02) C211_M3_TAP_R C211_STANDOFF_PLUG_L)
             (strcat "StandoffPlug_" (itoa (fix a))) "AL" nil))
  ;; v21.3 items 6 and 16: holes in the plates and pad
  (c211:cut-holes zp zlo mz sx))

(defun c211:cut-holes (zp zlo mz sx / up lo k a pp)
  ;; holes as (radius x y); cut through every solid named in the group over the plate thickness
  (foreach a C211_STANDOFF_ANGS
    (setq pp (c211:pol C211_STANDOFF_R (c211:rad a)))
    (setq up (cons (list (+ C211_STANDOFF_RO C211_HOLE_GAP) (car pp) (cadr pp)) up)
          lo (cons (list (+ C211_STANDOFF_RO C211_HOLE_GAP) (car pp) (cadr pp)) lo)))
  (foreach a (append C211_STANDOFF_ANGS (list C211_MOTOR_ANG))
    (setq pp (c211:pol C211_CFL_R (c211:rad a)) up (cons (list C211_CFL_HOLE_R (car pp) (cadr pp)) up)))
  (setq k 0)
  (repeat 4
    (setq pp (c211:v+ mz (c211:pol C211_RISER_BC_R (c211:rad (+ C211_MOTOR_ANG C211_RISER_POST_ANG0 (* k 90.0))))))
    (setq up (cons (list C211_RISER_POST_RI (car pp) (cadr pp)) up) k (1+ k)))
  (setq lo (cons (list (+ C211_TTB_RI C211_HOLE_GAP) 0.0 0.0) lo))
  (foreach dx (list (- (caddr C211_GM_SLOT)) (caddr C211_GM_SLOT))
    (setq lo (cons (list C211_M2_INSERT_R (+ sx dx) 0.0) lo)))
  (foreach r *c211-objs*
    (cond ((member (cadr r) '("UpperSidePlate" "MotorPad" "MotorPadRoot"))
           (foreach h up (c211:sub (car r) (c211:cyl (cadr h) (caddr h) (- zp 1.0) (car h) (+ C211_PLATE_T 2.0)))))
          ((= (cadr r) "LowerSidePlate")
           (foreach h lo (c211:sub (car r) (c211:cyl (cadr h) (caddr h) (- zlo 1.0) (car h) (+ C211_PLATE_T_LO 2.0))))))))

(defun c211:clear (pred / keep)
  (foreach r *c211-objs*
    (if (apply pred (list r))
      (vl-catch-all-apply 'vla-Delete (list (car r)))
      (setq keep (cons r keep))))
  (setq *c211-objs* (reverse keep)))

(defun c211:set-material-densities (/ tgt vol m)
  ;; bought parts: density = catalogue mass / modelled volume (per material, all parts)
  (setq tgt (list (cons "MOTOR" C211_MOTOR_G) (cons "SERVO" C211_SERVO_G)
                  (cons "BRG61804" (* 2.0 C211_BRG61804_G)) (cons "BRG6800" C211_BRG6800_G)
                  (cons "BRG_MR84" (* C211_N C211_MR84_G)) (cons "BRG_684" (* C211_N C211_684_G))))
  (foreach g tgt
    (setq vol 0.0 m (car g))
    (foreach r *c211-objs* (if (= (caddr r) m) (setq vol (+ vol (vla-get-Volume (car r))))))
    (if (> vol 0.0)
      (setq C211_RHO (subst (cons m (/ (* (cdr g) 1e6) vol)) (assoc m C211_RHO) C211_RHO)))))

(defun c211:build (theta)
  (c211:derive)
  (c211:init)
  (setq *c211-objs* nil)
  (c211:erase-layer)
  (c211:build-fixed)
  (c211:build-moving theta)
  (c211:set-material-densities)
  (setq *c211-theta* theta)
  (length *c211-objs*))

(defun c211:rebuild-moving (theta)
  (c211:clear '(lambda (r) (cadddr r)))
  (c211:build-moving theta)
  (setq *c211-theta* theta))

;;; ------------------------------ CHECKS -----------------------------------
(defun c211:bb (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun c211:bbo (a b / ba bb)
  (setq ba (c211:bb a) bb (c211:bb b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun c211:hit (a b / h res)
  (if (not (c211:bbo a b)) nil
    (progn (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'h)))
           (if (vl-catch-all-error-p res) T
             (progn (if (= (type h) 'VARIANT) (setq h (vlax-variant-value h)))
                    (or (equal h :vlax-true) (equal h -1) (eq h T)))))))

(defun c211:allowed (n1 n2)
  ;; intended contacts / fits (modelled with clearance, but listed for safety)
  ;; MR85ZZ inner ring on the eccentric pin; MainShaft press fit in the 6802 bore
  (or (and (wcmatch n1 "Rod_*,RodBrgMR84_*") (wcmatch n2 "EccentricPin"))
      (and (wcmatch n2 "Rod_*,RodBrgMR84_*") (wcmatch n1 "EccentricPin"))
      (and (= n1 "MainShaft") (wcmatch n2 "MainBearing_*,BearingCartridge"))))

(defun c211:check (stp / ang hits mv fx i j a b th0)
  ;; sweep rotor angle; all moving x fixed pairs + moving x moving pairs of different blades
  (setq th0 *c211-theta* ang 0.0)
  (while (< ang 360.0)
    (c211:rebuild-moving (c211:rad ang))
    (setq mv nil fx nil)
    (foreach r *c211-objs* (if (cadddr r) (setq mv (cons r mv)) (setq fx (cons r fx))))
    (foreach a mv
      (foreach b fx
        (if (and (not (c211:allowed (cadr a) (cadr b))) (c211:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))))
    (setq i 0)
    (while (< i (length mv))
      (setq j (1+ i))
      (while (< j (length mv))
        (setq a (nth i mv) b (nth j mv))
        (if (and (not (= (substr (cadr a) (strlen (cadr a))) (substr (cadr b) (strlen (cadr b)))))
                 (wcmatch (cadr a) "Blade_*,Rod_*,Crank_*,CrankPin_*,CrossPin_*,Spar_*,RodBrg*,BossDoubler_*")
                 (wcmatch (cadr b) "Blade_*,Rod_*,Crank_*,CrankPin_*,CrossPin_*,Spar_*,RodBrg*,BossDoubler_*")
                 (c211:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))
        (setq j (1+ j)))
      (setq i (1+ i)))
    (setq ang (+ ang stp)))
  (c211:rebuild-moving th0)
  (reverse hits))

(defun c211:pitch-range (/ k mn mx p)
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360 (setq p (c211:deg (cadddr (c211:blade-state (c211:rad k) 0))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun c211:mass (/ tbl m key hit tot rot pur)
  (setq tot 0.0 rot 0.0)
  (foreach r *c211-objs*
    (setq m (* (vla-get-Volume (car r)) (cdr (assoc (caddr r) C211_RHO)) 1e-6)
          key (if (wcmatch (cadr r) "*_#") (substr (cadr r) 1 (- (strlen (cadr r)) 2)) (cadr r))
          tot (+ tot m))
    (if (cadddr r) (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (caddr r)) hit tbl))
      (setq tbl (cons (list key m 1 (caddr r)) tbl))))
  (setq pur (apply '+ (mapcar 'cadr C211_PURCHASED)))
  (append (mapcar '(lambda (x) (list (car x) (atof (rtos (cadr x) 2 2)) (caddr x) (cadddr x)))
                  (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
          (list (list "GEOMETRIC_g" (atof (rtos tot 2 1))) (list "PURCHASED_g" pur)
                (list "MODULE_TOTAL_g" (atof (rtos (+ tot pur) 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun c211:bbox (/ mn mx b)
  (foreach r *c211-objs* (setq b (c211:bb (car r)) mn (if mn (mapcar 'min mn (car b)) (car b)) mx (if mx (mapcar 'max mx (cadr b)) (cadr b))))
  (list mn mx (mapcar '- mx mn)))


;;; ------------------------------ V17 ADDITIONS ------------------------------
(setq *c211-source* "C:/Users/athar/OneDrive/Desktop/Techfest/cad/v21_3/cyclorotor_v21_3.lsp")
(defun c211:source-symbols (path pat / f ln i c instr tok out n)
  ;; Every token matching PAT that the CODE of the file reads: comments (";" to
  ;; end of line, outside strings) and string literals are skipped, so a
  ;; parameter that is only "set" inside a comment is NOT counted as assigned,
  ;; but every place the code reads it IS found. (atoms-family cannot do this:
  ;; AutoLISP does not distinguish nil from unbound, so nil symbols are not listed.)
  (setq f (open path "r") out nil)
  (while (setq ln (read-line f))
    (setq i 1 n (strlen ln) instr nil tok "")
    (while (<= i n)
      (setq c (substr ln i 1))
      (cond (instr (if (= c "\\") (setq i (1+ i)) (if (= c "\"") (setq instr nil))))
            ((= c ";") (setq i n))
            ((= c "\"") (setq instr T))
            ((wcmatch c "[A-Za-z0-9_*:-]") (setq tok (strcat tok c)))
            (T (if (and (/= tok "") (wcmatch tok pat) (not (member (strcase tok) out)))
                 (setq out (cons (strcase tok) out)))
               (setq tok "")))
      (setq i (1+ i)))
    (if (and (/= tok "") (wcmatch tok pat) (not (member (strcase tok) out))) (setq out (cons (strcase tok) out))))
  (close f)
  (acad_strlsort out))
(setq C211_MATERIALS '("BLADE" "CFRP" "AL" "AL7075" "STEEL" "STAINLESS" "BRASS" "PACF" "SANDWICH" "SANDWICH_SP" "POLY" "IGLIDUR_X"
                      "MOTOR" "SERVO" "BRG61804" "BRG6800" "BRG_MR84" "BRG_684" "SANDWICH_LO" "SANDWICH_PAD" "SANDWICH_PADROOT"))
(defun c211:table-check ()
  ;; -> materials used by the build that have no numeric density in C211_RHO or no colour in C211_COL
  ;; (v18 lesson: a comment inserted mid-line swallowed ("POLY" . 1400.0); the symbol audit cannot see that)
  (vl-remove-if '(lambda (m) (and (numberp (cdr (assoc m C211_RHO))) (assoc m C211_COL))) C211_MATERIALS))
(defun c211:param-check (/ src)
  ;; -> list of C211_* symbols that the source reads but that are nil now; nil = all set
  (setq src (if (findfile *c211-source*) *c211-source* (findfile "cyclorotor_v21_1.lsp")))
  (vl-remove-if '(lambda (s) (boundp (read s))) (c211:source-symbols src "C211_*")))

(defun c211:zlo ()
  ;; lower side plate bottom face (plate top stays at turntable bottom - 6800 width)
  (- (c211:ttz) C211_TTB_W C211_PLATE_T_LO))

(defun c211:ttz ()
  ;; turntable bottom z, same expression as c211:build-fixed
  (- (c211:zv "rod0") (* (1- C211_N) C211_ROD_PITCH) C211_TT_GAP C211_TT_T))

(defun c211:belt (/ ratio cd lb)
  ;; GT2 drive data derived from the tooth counts. Reports only; no motor/ratio choice (R2).
  (setq ratio (/ (float C211_PUL_TEETH) C211_MPUL_TEETH) cd C211_MOTOR_DIST
        lb (+ (* 2.0 cd) (* pi (+ C211_PUL_R C211_MPUL_R)) (/ (expt (- C211_PUL_R C211_MPUL_R) 2) cd)))
  (list (list "ratio" ratio) (list "pitch_r_shaft_mm" C211_PUL_R) (list "pitch_r_motor_mm" C211_MPUL_R)
        (list "centre_distance_mm" cd) (list "belt_pitch_length_mm" lb) (list "belt_teeth_approx" (/ lb C211_BELT_PITCH))
        (list "motor_rpm_for_rotor_rpm" (mapcar '(lambda (n) (list n (* n ratio))) '(1880.0 2135.0 2150.0 2290.0)))))

(defun c211:eye-check (f / d tk)
  ;; CFRP rod eye at the eccentric pin for rod force F (N); v19: bore = MR85ZZ OD [CALC]
  (setq d (* 2.0 (cadr C211_RBE)) tk C211_ROD_BOSS_E)
  (list (list "rod_force_N" f) (list "bore_mm" d) (list "eye_od_mm" (* 2.0 C211_EYE_R))
        (list "wall_mm" (- C211_EYE_R (/ d 2.0))) (list "e_over_d" (/ C211_EYE_R d))
        (list "bearing_MPa" (/ f (* d tk)))
        (list "net_tension_MPa" (/ f (* (- (* 2.0 C211_EYE_R) d) tk)))
        (list "shear_out_MPa" (/ f (* 2.0 (- C211_EYE_R (/ d 2.0)) tk)))))

(defun c211:epin (/ ttz ztop zrodlo zrodhi arm d)
  ;; Eccentric pin geometry from the CAD z-layout and its bending stress for the
  ;; 60 N rotating resultant [CALC; FEA_report_v16.md section 8 used an 18 mm arm]
  (setq ttz (c211:ttz) ztop (+ (c211:zv "rod0") C211_ROD_T 2.0)
        zrodlo (- (c211:zv "rod0") (* (1- C211_N) C211_ROD_PITCH)) zrodhi (+ (c211:zv "rod0") C211_ROD_T)
        arm (- (/ (+ zrodlo zrodhi) 2.0) (+ ttz C211_TT_T C211_INS_BOSS_H)) d (* 2.0 C211_EPIN_R))
  ;; v19: pin held by the 6061 insert (disc + boss), not by PA-CF
  (list (list "dia_mm" d) (list "length_mm" (- ztop ttz)) (list "embedment_in_Al_insert_mm" (+ C211_TT_T C211_INS_BOSS_H))
        (list "cantilever_to_pin_top_mm" (- ztop (+ ttz C211_TT_T C211_INS_BOSS_H)))
        (list "arm_to_rod_stack_centroid_mm" arm)
        (list "sigma_MPa_60N_x_18mm" (/ (* 32.0 60.0 18.0) (* pi (expt d 3))))
        (list "sigma_MPa_60N_x_cad_arm" (/ (* 32.0 60.0 arm) (* pi (expt d 3))))))

(defun c211:brg (/ cz)
  ;; main-bearing layout: centre z of each 6802, spacing, cartridge length, belt plane
  (c211:derive)
  (setq cz (c211:zcart))
  (list (list "span_mm" C211_BRG_SPAN) (list "cart_L_mm" C211_CART_L) (list "cart_drop_below_plate_mm" C211_CART_DROP)
        (list "brg_centres_z" (list (+ cz (/ C211_BRG_W 2.0)) (- (+ cz C211_CART_L) (/ C211_BRG_W 2.0))))
        (list "belt_plane_mid_z" (+ (c211:zbelt) (/ C211_PUL_H 2.0)))
        (list "eccentric_pin_mid_z" (/ (+ (c211:ttz) (+ (c211:zv "rod0") C211_ROD_T 2.0)) 2.0))))

(defun c211:set-span (mm)
  ;; change the 6802 centre spacing and rebuild at the current rotor angle
  (setq C211_BRG_SPAN (float mm))
  (c211:build *c211-theta*))

(defun c211:ecc-ranges (/ e0 out r)
  ;; Pitch range with the rods fixed at C211_ROD for e = 12..16 (item 5). Restores e.
  (setq e0 C211_ECC)
  (foreach e '(10.0 10.7 11.0 12.0 13.0 14.0 15.0 16.0)
    (setq C211_ECC e r (vl-catch-all-apply 'c211:pitch-range nil))
    (setq out (cons (cons e (if (vl-catch-all-error-p r) "no closure" r)) out)))
  (setq C211_ECC e0)
  (reverse out))

(defun c211:bridge-trial (stp / ttz ztop e px post arm hits)
  ;; R10 alternative: support the pin top with a bridge. Trial parts: a post on the
  ;; turntable rim and an arm over the pin top, built as FIXED parts, swept with
  ;; c211:check, then deleted. Returns the collision list (expected: every rod).
  (setq ttz (c211:ttz) ztop (+ (c211:zv "rod0") C211_ROD_T 2.0) e (c211:E)
        px (c211:pol (- C211_TT_R 3.0) (c211:rad C211_ECC_ANG)))
  (setq post (c211:cyl (car px) (cadr px) (+ ttz C211_TT_T) 2.0 (- (+ ztop 1.5) (+ ttz C211_TT_T))))
  (c211:add post "Bridge_Post" "AL" nil)
  (setq arm (c211:link px e 5.0 (- ztop 1.5) 3.0))
  (c211:add arm "Bridge_Arm" "AL" nil)
  (setq hits (c211:check stp))
  (c211:clear '(lambda (r) (wcmatch (cadr r) "Bridge_*")))
  hits)

(defun c211:write-mass-csv (path / f tbl dz)
  ;; same layout as cad/cyclorotor_v16_mass_breakdown.csv
  (setq dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; rtos keeps trailing zeros
  (setq tbl (c211:mass) f (open path "w"))
  (write-line "part,mass_g,count,material" f)
  (foreach r tbl
    (if (= (length r) 4)
      (write-line (strcat (car r) "," (rtos (cadr r) 2 2) "," (itoa (caddr r)) "," (cadddr r)) f)))
  (write-line "" f)
  (foreach r tbl (if (= (length r) 2) (write-line (strcat (car r) "," (rtos (cadr r) 2 1)) f)))
  (foreach p C211_PURCHASED (write-line (strcat "purchased:" (car p) "," (rtos (cadr p) 2 1) ",1,-") f))
  (close f) path)

;; --- interactive AutoCAD commands, always through (command ...) + CMDACTIVE check ---
(defun c211:cmd-clean (/ n)
  ;; cancel anything a (command ...) sequence left open; returns final CMDACTIVE
  (setq n 0)
  (while (and (> (logand (getvar "CMDACTIVE") 1) 0) (< n 5)) (command) (setq n (1+ n)))
  (getvar "CMDACTIVE"))

(defun c211:view (dir / vp)
  ;; set the model view direction through ActiveX (no -VIEW, so the UCS is untouched)
  (c211:init)
  (setq vp (vla-get-ActiveViewport *c211-doc*))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point '(0.0 0.0 0.0)))
  (vla-put-ActiveViewport *c211-doc* vp)
  (vla-ZoomExtents (vlax-get-acad-object))
  dir)

(defun c211:pngout (path / fd r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (command "_.PNGOUT" path "")
  (setq r (c211:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c211:satout (path / fd ss r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (setq ss (ssget "_X" '((8 . "C211_MODEL"))))
  (command "_.ACISOUT" ss "" path)
  (setq r (c211:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c211:stepout (path / fd cd r)
  ;; AutoCAD Mechanical 2027 with FILEDIA 0: STEPOUT asks only "STEP Filename:" and
  ;; exports the whole drawing (found 2026-11-08; feeding a selection first cancels
  ;; the translation). Keep the drawing to the model only before calling this.
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") cd (getvar "CMDDIA")) (setvar "FILEDIA" 0) (setvar "CMDDIA" 0)
  (command "_.STEPOUT" path)
  (setq r (c211:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "CMDDIA" cd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

;;; ------------------------------ COMMANDS ---------------------------------
(defun c:CY211 () (princ (strcat "\nCY211 built " (itoa (c211:build 0.0)) " solids.")) (princ))
(defun c:CY211ANGLE (/ a) (if (setq a (getreal "\nRotor angle (deg): ")) (c211:rebuild-moving (c211:rad a))) (princ))
(defun c:CY211VECTOR (/ a)
  (if (setq a (getreal (strcat "\nEccentric (thrust-vector) angle <" (rtos C211_ECC_ANG 2 1) ">: ")))
    (progn (setq C211_ECC_ANG a) (c211:build *c211-theta*)))
  (princ))
(defun c:CY211MASS () (foreach x (c211:mass) (princ "\n") (princ x)) (princ))
(defun c:CY211CSV () (princ (c211:write-mass-csv "C:/Users/athar/OneDrive/Desktop/Techfest/cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv")) (princ))
(princ "\ncyclorotor_v21_3.lsp loaded: CY211, CY211ANGLE, CY211VECTOR, CY211MASS, CY211CSV")
(princ)
