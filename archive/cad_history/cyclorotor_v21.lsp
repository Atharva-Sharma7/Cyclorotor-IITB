;;; ===========================================================================
;;; CYCLOROTOR_V21.LSP  -  CycloDrone-M2 cyclorotor module, carbon-fibre structure
;;; v21 (2026-11-13) = v20 final (M1 + pad-root fix) + margin-study design point S
;;; (docs/research/design_margin_study.md sections 3-6; rated 2400 rpm, rpm limit 2420):
;;;  * shaft CFRP 15 x 13 -> 15 x 11.5 (shaft FOS 2.33, fold +25 % 2669 rpm)
;;;  * crank 7075 10 x 4 -> 10 x 4.5 (Goodman 1.64)
;;;  * cut M3: spar 8 x 6 -> 8 x 6.4 custom roll-wrapped; crank-spar joint BONDED AND PINNED
;;;  * ESC >= 55 A continuous (part and mass from handover/drivetrain-select.md; C21_ESC_*)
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
;;;    get an 8 mm spigot bonded into the standoff bore (c21:foot-bond: 252 N strut load).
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
;;;   CY21           build at rotor angle 0
;;;   CY21ANGLE      rebuild moving parts at a rotor angle
;;;   CY21VECTOR     set eccentric (thrust-vector) angle and rebuild
;;;   CY21MASS       print mass report
;;;   CY21CSV        write cad/cyclorotor_v21_mass_breakdown.csv
;;; Data functions (for scripts / MCP): (c21:mass) (c21:check step) (c21:pitch-range)
;;;   (c21:bbox) (c21:build theta) (c21:param-check) (c21:table-check) (c21:belt)
;;;   (c21:eye-check f) (c21:epin) (c21:ecc-ranges) (c21:bridge-trial step)
;;;   (c21:write-mass-csv path) (c21:view dir) (c21:pngout path) (c21:stepout path)
;;;   (c21:satout path); v19: (c21:drive-stack) (c21:brg) (c21:set-span mm)
;;; ===========================================================================
(vl-load-com)

;;; ------------------------------ PARAMETERS --------------------------------
(setq C21_N 4  C21_R 110.0  C21_C 70.0  C21_SPAN 250.0  C21_T 0.15  C21_PIV 0.25
      C21_NPTS 40
      ;; four-bar (validated: tools/cyclo/kinematics.py, Parsons 2005 within 0.4 deg)
      C21_CRANK 25.0  C21_ECC 14.0  C21_ECC_ANG 0.0  C21_ROD 115.08  C21_SENSE -1.0
      ;; v19: C21_ECC is the LOADED eccentricity (pitch schedule). FEA_report_v21_netload.md
      ;; section 4.4: static pre-set about 10.7 mm, slot in the turntable insert 10..16 mm
      C21_ECC_SLOT '(10.0 16.0)
      ;; v21: static (unloaded) slot setting for e_eff 14 at the rated 2400 rpm (margin study S)
      C21_ECC_STATIC 12.0
      ;; spar / pivots. BUSH_H 8 mm: bushing p*v 0.27 MPa m/s (greased iglidur J, BOM note)
      ;; v21 cut M3: spar 8 x 6.4 (RI 3.2), spar FOS 2.24 at 2400 rpm; crank joint bonded + pinned
      C21_SPAR_RO 4.0  C21_SPAR_RI 3.2  C21_BUSH_RO 5.5  C21_BUSH_FL 7.0  C21_BUSH_H 8.0
      ;; spiders (rotating, CFRP). FEA 2026-11-12: sandwich 0.5/6/0.5 -> 4P margin >= 13 %
      C21_SPD_T 7.0  C21_SPD_HUB 17.0  C21_SPD_ARM 6.0  C21_SPD_RIM 4.0  C21_SPD_BOSS 7.0
      C21_BLADE_GAP 4.0
      ;; shaft (CFRP tube 15x13) + hubs (Al)
      ;; v21: shaft 15 x 11.5 (RI 5.75), bending stiffness +50 %; bearing seats unchanged (OD 15)
      C21_SHAFT_RO 7.5  C21_SHAFT_RI 5.75  C21_HUB_RO 13.5  C21_HUB_H 6.0
      ;; v19 mass cut L4: upper hub OD 27 -> 23 (bond 0.67 MPa vs 5); lower hub stays 27
      ;; because it is in the lateral compliance path of the rod resultant
      C21_HUB_RO_UP 11.5
      ;; drive end. Plate: CFRP sandwich 0.5/5/0.5 (Rohacell core)
      C21_SIDE_GAP 10.0  C21_PLATE_T 6.0
      ;; v20: lower side plate stiffened for the 162.5 Hz mode (FEA_template_tables.md item 5).
      ;; Planned 0.5/8/0.5 (9 mm) superseded by cut L10: 0.3/12/0.3 = 12.6 mm, D +26 %, -4.8 g.
      ;; Grows downward so the turntable stack keeps its z
      C21_PLATE_T_LO 12.6
      ;; main bearings 6802 15x24x5
      C21_BRG_RO 12.0  C21_BRG_RI 7.5  C21_BRG_W 5.0
      ;; v19: 6802 CENTRE SPACING (single parameter). drivetrain-select: >= 40 mm.
      ;; FEA_report_v21_netload.md section 6: 50 mm (L10 1306 h at 35 N, 623 h at 50 N peak)
      C21_BRG_SPAN 50.0
      ;; cartridge: wall 2 mm (RO 14.0), length = span + one bearing width (derived in c21:derive)
      C21_CART_RO 14.0
      ;; OD relief between the two bearing lands (wall 1.5); land = bearing width + 1 mm
      C21_CART_RO_MID 13.5  C21_CART_LAND 6.0
      ;; v19: the cartridge passes through the upper plate and hangs up to DROP_MAX below it
      ;; (side gap 10, keeps 2 mm to the upper spider). The drop actually used is derived so
      ;; that the V2812 sits directly on the plate (no riser); see c21:derive.
      C21_CART_DROP_MAX 8.0
      ;; v20 UPPER-PLATE STIFFENING (one-edit swap): STRUT_N struts (0 = none) at the standoff
      ;; angles, CFRP tube RO/RI, from a cartridge-top Al collar (height, radial wall, lug end r,
      ;; lug width) to an Al foot (radius, height) on each standoff top
      C21_STRUT_N 3  C21_STRUT_RO 2.5  C21_STRUT_RI 1.5
      C21_COLLAR_H 5.0  C21_COLLAR_T 2.0  C21_COLLAR_LUG_R 22.0  C21_COLLAR_LUG_W 6.0
      C21_FOOT_R 5.0  C21_FOOT_H 6.0
      ;; v20 M1: foot spigot bonded into the standoff bore (bond gap 0.05 on radius), length
      C21_FOOT_SPIGOT_L 8.0
      ;; bond check inputs: strut-foot load (drivetrain-select frame FEA, v20) and the design
      ;; lap-shear allowable of the structural epoxy on pultruded CFRP: 3M DP460 / Araldite 2015
      ;; give about 31 / 20 MPa on etched Al (datasheets); 8 MPa is used for CFRP + hot/wet + ageing
      C21_STRUT_LOAD 252.0  C21_BOND_TAU 8.0
      ;; motor pad: PAD_W wide from PAD_R0 (along the motor arm) to the motor, skins PAD_SKIN,
      ;; core PAD_CORE (Rohacell 52 kg/m3). PAD_CORE 0 = no pad (v19 arm + boss)
      ;; PAD-ROOT FIX: PAD_R0 = bore radius of the pad round the cartridge (14.5 FEA nominal;
      ;; modelled line-on-line with the cartridge OD + 0.05 bond), so the pad wraps the motor-side
      ;; half of the cartridge; root insert from the bore to s = PAD_ROOT_S along the motor arm,
      ;; core PAD_ROOT_CORE_RHO (Rohacell 200 WF class: >= 200 kg/m3, shear >= 3 MPa, G ~150 MPa)
      C21_PAD_W 46.0  C21_PAD_CORE 10.0  C21_PAD_SKIN 0.5  C21_PAD_R0 14.5
      C21_PAD_ROOT_S 42.0  C21_PAD_ROOT_CORE_RHO 205.0
      ;; motor-angle lug pair width; the rounded lug end reaches r = CFL_R + 4 = 23 (full-round option radius)
      C21_PAD_LUG_W 10.0
      ;; cartridge 3-lug flange (DFM item 2): lugs at the plate-arm angles, M2.5 holes
      C21_CFL_T 2.5  C21_CFL_R 19.0  C21_CFL_W 8.0  C21_CFL_HOLE_R 1.35
      ;; turntable bearing 6800 10x19x5
      C21_TTB_RO 9.5  C21_TTB_RI 5.0
      ;; belt: Gates 2MGT (GT3) 2 mm pitch, 9 mm wide, 72T shaft / 16T motor = 4.5:1
      C21_PUL_TEETH 72  C21_MPUL_TEETH 16  C21_BELT_PITCH 2.0
      ;; pulley tooth width 11 (9 mm belt + flanges)
      C21_PUL_H 11.0
      ;; motor: T-Motor Velox V2812 KV925. Envelope R 17.5 x H 32 incl. bell [HYP, check drawing]
      C21_MOTOR_R 17.5  C21_MOTOR_H 32.0  C21_MSHAFT_R 2.5
      ;; 75.9 = 244 mm / 122T belt (slotted mount +-2 mm)
      C21_MOTOR_DIST 75.9  C21_MOTOR_ANG 30.0
      ;; 16T Al pulley, real hubbed geometry [S/HYP]: tip R 4.84, flanges R 6.5 x 1, hub R 6.5 x 6
      C21_MPUL_TIP_R 4.84  C21_MPUL_FL_R 6.5  C21_MPUL_FL_T 1.0  C21_MPUL_HUB_R 6.5  C21_MPUL_HUB_H 6.0
      ;; gap between motor top face and the pulley hub
      C21_MPUL_GAP 1.0
      ;; PA-CF riser under the motor (height derived), ring R 14 / R 10
      C21_RISER_RO 14.0  C21_RISER_RI 10.0
      ;; mechanism end
      ;; v21: crank arm 10 x 4.5 (Goodman 1.48 -> 1.64 at 2400 rpm); z-stack moves 0.5 mm
      C21_CRANK_GAP 8.0  C21_CRANK_W 10.0  C21_CRANK_T 4.5
      ;; v20 cut L12: rods 2 mm QI CFRP (Euler FOS 8.3); bonded eye bosses 4.0 (crank) / 2.5 (MR85)
      C21_ROD_W 6.0  C21_ROD_T 2.0  C21_ROD_PITCH 5.0  C21_ROD_BOSS_E 2.5
      ;; v19: eye R 6 for 8 mm OD rod-eye bearings; crank-end boss 4 mm thick for the 693ZZ
      C21_EYE_R 6.0  C21_ROD_BOSS 4.0
      ;; v20: crank-end eye R 6.5 (wall 2 around the 9 mm OD 684ZZ)
      C21_EYE_RC 6.5
      ;; rod-eye bearings (ri ro w): MR85ZZ 5x8x2.5 at the eccentric; v20 684ZZ 4x9x4 at the crank
      C21_RBE '(2.5 4.0 2.5)  C21_RBC '(2.0 4.5 4.0)
      ;; crank pin dia 3; eccentric pin dia 5 (R10: 88 MPa fully reversed), hardened dowel
      ;; v20: crank pin dia 4 hardened dowel >= 50 HRC (FEA: dia 3 at 273 MPa, tip 0.26 mm)
      C21_PIN_R 2.0  C21_EPIN_R 2.5
      ;; v20: lower-spider boss doubler, 2 plies CFRP (0.5 mm) dia 25 on the inboard face
      C21_DBL_R 12.5  C21_DBL_T 0.5
      C21_TT_T 4.0  C21_TT_R 24.0  C21_TT_GAP 6.0
      ;; v20 cut L9: 3 web windows R 12.5..23 in the PA-CF turntable, spokes 6 wide; the
      ;; insert web/pin-boss sector (eccentric direction +-SKIP deg) stays solid. SKIP 32 > the
      ;; +-15 proposed, because the insert web/boss is 9 wide (21 deg half-angle at R 12.5)
      C21_TT_POCKETS 3  C21_TT_POCKET_RI 12.5  C21_TT_POCKET_RO 23.0  C21_TT_SPOKE_W 6.0  C21_TT_POCKET_SKIP 32.0
      ;; v20 cut L14: spigot bored hollow dia 5
      C21_SPIGOT_RI 2.5
      ;; gear m 0.8: 68T turntable rim (PA-CF) / 15T brass pinion = 4.53:1 (pitch radii derived)
      C21_GEAR_M 0.8  C21_TT_TEETH 68  C21_PINION_TEETH 15
      ;; v19 mass cut L3: pinion 7075-T6 hard-anodised instead of brass (Lewis SF 3.4)
      C21_PINION_MAT "AL7075"
      ;; turntable Al insert (DFM item 1, R10): hub R 11.5 around the 6800, pin boss R 4.5
      ;; standing BOSS_H above the turntable (pin embedment TT_T + BOSS_H in 6061), web 9 wide
      C21_INS_RO 11.0  C21_INS_BOSS_R 4.5  C21_INS_BOSS_H 3.0  C21_INS_WEB 9.0
      ;; Dynamixel XL330-M288-T envelope x y z = 26 x 20 x 34 [M nominal 20 x 34 x 26, check]
      C21_SERVO (list 26.0 20.0 34.0)
      ;; frame
      ;; v20 cut M1: standoffs 6 x 5 pultruded (was 6 x 4); stiffness role taken by the struts
      C21_STANDOFF_R 180.0  C21_STANDOFF_RO 3.0  C21_STANDOFF_RI 2.5
      C21_ARM_W 20.0  C21_PLATE_HUB_R 24.0  C21_STANDOFF_ANGS '(90.0 210.0 330.0))

(defun c21:derive ()
  ;; derived parameters; re-run after changing any input (c21:build does this)
  (setq C21_CART_L (+ C21_BRG_SPAN C21_BRG_W)
        C21_PUL_R (/ (* C21_PUL_TEETH C21_BELT_PITCH) (* 2.0 pi))
        C21_MPUL_R (/ (* C21_MPUL_TEETH C21_BELT_PITCH) (* 2.0 pi))
        C21_TT_PR (/ (* C21_GEAR_M C21_TT_TEETH) 2.0)
        C21_PINION_R (/ (* C21_GEAR_M C21_PINION_TEETH) 2.0)
        C21_GEAR_H (- C21_TT_PR C21_TT_R)
        C21_PAD_T (if (> C21_PAD_CORE 0.0) (+ C21_PAD_CORE (* 2.0 C21_PAD_SKIN)) 0.0)
        C21_MOTOR_SEAT (max C21_PLATE_T C21_PAD_T))
  ;; pad sandwich density: (2 skins x 1550 + core x 52) / t
  (if (and C21_RHO (> C21_PAD_T 0.0))
    (setq C21_RHO (subst (cons "SANDWICH_PAD" (/ (+ (* 2.0 C21_PAD_SKIN 1550.0) (* C21_PAD_CORE 52.0)) C21_PAD_T))
                         (assoc "SANDWICH_PAD" C21_RHO) C21_RHO)
          C21_RHO (subst (cons "SANDWICH_PADROOT" (/ (+ (* 2.0 C21_PAD_SKIN 1550.0) (* C21_PAD_CORE C21_PAD_ROOT_CORE_RHO)) C21_PAD_T))
                         (assoc "SANDWICH_PADROOT" C21_RHO) C21_RHO)))
  ;; cartridge drop: belt plane 3 mm above the cartridge top must equal motor seat + motor
  ;; + gap + pulley hub, so drop = L + 3 - SEAT - MOTOR_H - GAP - HUB_H, clamped 0..max
  (setq C21_CART_DROP (max 0.0 (min C21_CART_DROP_MAX
                        (- (+ C21_CART_L 3.0) C21_MOTOR_SEAT C21_MOTOR_H C21_MPUL_GAP C21_MPUL_HUB_H)))))
(setq C21_RHO nil)
(c21:derive)

;; Densities kg/m^3. BLADE_EFF = foam core (Rohacell-31 class) + 2-ply CFRP skin,
;; expressed over the solid NACA volume minus the spar.
;; v19 mass cut L1 (handover/bom-manufacturing.md rev 3): skins 2 x 93 gsm -> 145 -> 129
;; (14.5 g/blade). FEA owner must re-run cage_model/Campbell for the lighter blade.
;; Materials with density 0.0 are bought parts: c21:set-material-densities sets their
;; density at build time so the solids carry the catalogue masses C21_MOTOR_G etc. below.
;; SANDWICH_SP 264: 0.5/6/0.5 spiders, (2*0.5*1550 + 6*52)/7 = 266 -> 264
(setq C21_RHO '(("BLADE" . 129.0) ("CFRP" . 1550.0) ("AL" . 2700.0) ("AL7075" . 2810.0)
                ("STEEL" . 7850.0) ("BRASS" . 8500.0) ("PACF" . 1200.0)
                ("SANDWICH" . 300.0) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)
                ("MOTOR" . 0.0) ("SERVO" . 0.0) ("BRG6802" . 0.0) ("BRG6800" . 0.0)
                ("BRG_MR85" . 0.0) ("BRG_684" . 0.0)
                ;; v20 lower plate 0.3/12/0.3 (L10): (2*0.3*1550 + 12*52)/12.6 = 123
                ("SANDWICH_LO" . 123.0)
                ;; v20 motor pad: set from C21_PAD_* by c21:derive (0.5/10/0.5 -> 188)
                ("SANDWICH_PAD" . 0.0)
                ;; pad-root insert sandwich 0.5/10 (Rohacell 200 WF class)/0.5, set by c21:derive (327)
                ("SANDWICH_PADROOT" . 0.0)))
(c21:derive)
;; catalogue masses (g) per part: V2812 78.6 [M], XL330 18.0 [M], 6802-2RS 7.4 [M],
;; 6800 5.0, MR85ZZ 0.34 [M], 684ZZ 1.0 [HYP, catalogue 4x9x4 ZZ 0.9-1.1 g]
;; v20 cut L11: V2812 leads trimmed 250 -> 60 mm, 78.6 -> 76.0 g
(setq C21_MOTOR_G 76.0  C21_SERVO_G 18.0  C21_BRG6802_G 7.4  C21_BRG6800_G 5.0
      C21_MR85_G 0.34  C21_684_G 1.0)
;; purchased lumps not modelled as solids (rod-eye bearings ARE modelled, so they are not here)
;; v19 mass cuts: L7 ESC capacitor 2 -> 1 g (5.8 + 1.0), L6 wiring 10 -> 8, L2 Ti screws 15 -> 12
;; v21 ESC: >= 55 A continuous required at 2400 rpm (24.1 A = 54 % of the 45 A Tekko32).
;; drivetrain-select (component_selection.md section 3a): iFlight BLITZ E55 Single, 55 A cont /
;; 60 A 10 s, 2-6S, BLHeli_32, 4.7 g (maker) + 1.0 g capacitor = 5.7 g; footprint ~35 x 13.
;; Fallback if rated current > 27.5 A: BLITZ E80 Single (9.5-14.5 g, weigh on receipt)
(setq C21_ESC_NAME "ESC_BLITZ_E55" C21_ESC_G 5.7)
;; v20 cuts: L13 wiring 8 -> 6 (one 28 AWG harness), L15 Ti M2 hardware 12 -> 11.5
(setq C21_PURCHASED (list (list C21_ESC_NAME C21_ESC_G) '("Wiring" 6.0) '("Fasteners_adhesive" 11.5)
                      '("GT3_belt_9mm_122T" 3.0) '("Hall_index" 1.0)))

;;; ------------------------------ STATE ------------------------------------
(setq *c21-objs* nil *c21-theta* 0.0)

;;; ------------------------------ MATH -------------------------------------
(defun c21:rad (d) (* d (/ pi 180.0)))
(defun c21:deg (a) (* a (/ 180.0 pi)))
(defun c21:wrap (a / t2) (setq t2 (* 2.0 pi)) (while (> a pi) (setq a (- a t2))) (while (<= a (- pi)) (setq a (+ a t2))) a)
(defun c21:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun c21:pol (r a) (list (* r (cos a)) (* r (sin a))))
(defun c21:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun c21:E () (c21:pol C21_ECC (c21:rad C21_ECC_ANG)))

(defun c21:solve (p e ll d tg / wx wy wl r b dl a1 a2)
  ;; |P + d u(alpha) - E| = L, branch nearest tangent guess (same as v14/v15 solver)
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e)) wl (sqrt (+ (* wx wx) (* wy wy))))
  (setq r (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d wl)))
  (if (> (abs r) 1.0) nil
    (progn (setq b (atan wy wx) dl (c21:acos r) a1 (- b dl) a2 (+ b dl))
           (if (<= (abs (c21:wrap (- a1 tg))) (abs (c21:wrap (- a2 tg)))) a1 a2))))

(defun c21:blade-state (theta j / az p tg al)
  ;; -> (az P alpha pitch Q)
  (setq az (+ theta (/ (* 2.0 pi j) C21_N)) p (c21:pol C21_R az)
        tg (+ az (* C21_SENSE (/ pi 2.0))) al (c21:solve p (c21:E) C21_ROD C21_CRANK tg))
  (if (null al) (progn (princ "\nLinkage cannot close.") (exit)))
  (list az p al (c21:wrap (- al tg)) (c21:v+ p (c21:pol C21_CRANK al))))

;;; ------------------------------ PRIMITIVES -------------------------------
(defun c21:init ()
  (setq *c21-doc* (vla-get-ActiveDocument (vlax-get-acad-object))
        *c21-ms* (vla-get-ModelSpace *c21-doc*))
  (if (not (tblsearch "LAYER" "C21_MODEL")) (vla-Add (vla-get-Layers *c21-doc*) "C21_MODEL"))
  ;; geometry is defined in WCS: an orthographic -VIEW with UCSORTHO=1 changes the UCS
  (command "_.UCS" "_W"))
(defun c21:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))
(defun c21:cyl (x y z0 r h) (vla-AddCylinder *c21-ms* (c21:p3 x y (+ z0 (/ h 2.0))) r h))
(defun c21:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *c21-ms* (c21:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))
(defun c21:sub (a b) (vla-Boolean a 2 b) a)
(defun c21:uni (a b) (vla-Boolean a 0 b) a)
(defun c21:ring (x y z0 ro ri h) (c21:sub (c21:cyl x y z0 ro h) (c21:cyl x y (- z0 1.0) ri (+ h 2.0))))
(defun c21:xform (o tx ty ang / c s)
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float tx)) (list s c 0.0 (float ty))
                                         (list 0.0 0.0 1.0 0.0) (list 0.0 0.0 0.0 1.0)))) o)
(defun c21:prism (pts z0 h / arr i pl oa reg sol)
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts (vlax-safearray-put-element arr i (float (car p)))
                 (vlax-safearray-put-element arr (1+ i) (float (cadr p))) (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *c21-ms* arr))
  (vla-put-Normal pl (vlax-3d-point '(0.0 0.0 1.0)))
  (vla-put-Closed pl :vlax-true) (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *c21-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *c21-ms* reg (float h) 0.0))
  (vla-Delete pl) (vla-Delete reg) sol)
(defun c21:link (p1 p2 w z0 tk / ll ang s)
  ;; flat link with rounded ends, p1 -> p2 (2D points)
  (setq ll (distance p1 p2) ang (angle p1 p2))
  (setq s (c21:box 0.0 (- (/ w 2.0)) z0 ll w tk))
  (c21:uni s (c21:cyl 0.0 0.0 z0 (/ w 2.0) tk)) (c21:uni s (c21:cyl ll 0.0 z0 (/ w 2.0) tk))
  (c21:xform s (car p1) (cadr p1) ang))
(defun c21:rgb (o r g b / tc)
  (vl-catch-all-apply (function (lambda () (setq tc (vla-get-TrueColor o)) (vla-SetRGB tc r g b) (vla-put-TrueColor o tc)))))

(setq C21_COL '(("BLADE" 60 60 64) ("CFRP" 35 35 38) ("SANDWICH" 50 50 56) ("SANDWICH_SP" 50 50 56) ("AL" 190 192 198) ("AL7075" 160 170 190)
                ("STEEL" 120 124 135) ("BRASS" 200 170 60) ("PACF" 200 120 40) ("POLY" 230 230 210)
                ("MOTOR" 180 40 40) ("SERVO" 40 70 160) ("BRG6802" 150 150 160) ("BRG6800" 150 150 160)
                ("BRG_MR85" 150 150 160) ("BRG_684" 150 150 160)
                ("SANDWICH_LO" 50 50 56) ("SANDWICH_PAD" 50 50 56) ("SANDWICH_PADROOT" 70 70 78)))
(defun c21:add (o name mat moving / c)
  (setq c (cdr (assoc mat C21_COL)))
  (if c (c21:rgb o (car c) (cadr c) (caddr c)))
  (vla-put-Layer o "C21_MODEL")
  (setq *c21-objs* (cons (list o name mat moving) *c21-objs*)) o)

(defun c21:erase-layer (/ ss)
  ;; erase every solid on C21_MODEL (also removes orphans left by reloading this file)
  (if (setq ss (ssget "_X" '((8 . "C21_MODEL")))) (command "_.ERASE" ss "")))

;;; ------------------------------ GEOMETRY ---------------------------------
(defun c21:naca (/ i b x yt up lo c tk n)
  (setq c C21_C tk C21_T n C21_NPTS i 0)
  (repeat (1+ n)
    (setq b (/ (* pi i) n) x (* 0.5 (- 1.0 (cos b)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt x)) (* -0.1260 x) (* -0.3516 x x) (* 0.2843 x x x) (* -0.1036 x x x x))))
    (setq up (cons (list (* c x) (* c yt)) up) lo (cons (list (* c x) (- (* c yt))) lo) i (1+ i)))
  ;; up/lo are consed (TE..LE): upper LE->TE, then lower TE->LE without shared ends
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun c21:z ()
  ;; z layout (mm). Lower spider top face = 0.
  (list (cons "spd_lo" (- C21_SPD_T)) (cons "blade0" C21_BLADE_GAP)
        (cons "blade1" (+ C21_BLADE_GAP C21_SPAN))
        (cons "spd_hi" (+ C21_SPAN (* 2 C21_BLADE_GAP)))
        (cons "plate_hi" (+ C21_SPAN (* 2 C21_BLADE_GAP) C21_SPD_T C21_SIDE_GAP))
        (cons "crank" (- (+ C21_SPD_T C21_CRANK_GAP C21_CRANK_T)))
        (cons "rod0" (- (+ C21_SPD_T C21_CRANK_GAP C21_CRANK_T 4.0 C21_ROD_T)))))
(defun c21:zv (k) (cdr (assoc k (c21:z))))

(defun c21:blade-solid (st / pts al p sol)
  ;; profile in local frame: x along chord (LE at 0), translated so pivot at origin,
  ;; LE pointing along +u(alpha) (direction of motion for CW rotation).
  (setq al (caddr st) p (cadr st)
        pts (mapcar '(lambda (q) (list (- (* C21_PIV C21_C) (car q)) (- (cadr q)))) (c21:naca)))
  (setq sol (c21:prism pts (c21:zv "blade0") C21_SPAN))
  (c21:sub sol (c21:cyl 0.0 0.0 (- (c21:zv "blade0") 1.0) C21_SPAR_RO (+ C21_SPAN 2.0)))
  (c21:xform sol (car p) (cadr p) al))

(defun c21:spider (z0 theta / s i p pv)
  (setq s (c21:cyl 0.0 0.0 z0 C21_SPD_HUB C21_SPD_T) i 0)
  (repeat C21_N
    (setq pv (cons (c21:pol C21_R (+ theta (/ (* 2.0 pi i) C21_N))) pv) i (1+ i)))
  (foreach p pv
    (c21:uni s (c21:link '(0.0 0.0) p C21_SPD_ARM z0 C21_SPD_T))
    (c21:uni s (c21:cyl (car p) (cadr p) z0 C21_SPD_BOSS C21_SPD_T)))
  (setq i 0)
  (repeat C21_N
    (c21:uni s (c21:link (nth i pv) (nth (rem (1+ i) C21_N) pv) C21_SPD_RIM z0 C21_SPD_T)) (setq i (1+ i)))
  (c21:sub s (c21:cyl 0.0 0.0 (- z0 1.0) (+ C21_SHAFT_RO 0.05) (+ C21_SPD_T 2.0)))
  (foreach p pv (c21:sub s (c21:cyl (car p) (cadr p) (- z0 1.0) (+ C21_BUSH_RO 0.05) (+ C21_SPD_T 2.0))))
  s)

(defun c21:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s)
  (setq e (c21:E) zl (c21:zv "spd_lo") zh (c21:zv "spd_hi") zc (c21:zv "crank"))
  ;; spiders + hubs + shaft (rotate rigidly; rebuilt per angle for simplicity)
  (c21:add (c21:spider zl theta) "LowerSpider" "SANDWICH_SP" T)
  (c21:add (c21:spider zh theta) "UpperSpider" "SANDWICH_SP" T)
  (c21:add (c21:ring 0.0 0.0 0.0 C21_HUB_RO (+ C21_SHAFT_RO 0.05) C21_HUB_H) "LowerHub" "AL" T)
  (c21:add (c21:ring 0.0 0.0 (- zh C21_HUB_H) C21_HUB_RO_UP (+ C21_SHAFT_RO 0.05) C21_HUB_H) "UpperHub" "AL" T)
  (setq j 0)
  (repeat C21_N
    (setq st (c21:blade-state theta j) p (cadr st) q (nth 4 st)
          rodz (- (c21:zv "rod0") (* j C21_ROD_PITCH)))
    (c21:add (c21:blade-solid st) (strcat "Blade_" (itoa (1+ j))) "BLADE" T)
    ;; spar: from crank plane to above upper spider
    (c21:add (c21:ring (car p) (cadr p) zc C21_SPAR_RO C21_SPAR_RI (- (+ zh C21_SPD_T 3.0) zc))
             (strcat "Spar_" (itoa (1+ j))) "CFRP" T)
    ;; flange bushings in both spiders
    (foreach zb (list (- zl 1.0) (- zh 1.0))
      (c21:add (c21:sub (c21:uni (c21:cyl (car p) (cadr p) zb C21_BUSH_RO C21_BUSH_H)
                                 (c21:cyl (car p) (cadr p) (- zb 1.0) C21_BUSH_FL 1.0))
                        (c21:cyl (car p) (cadr p) (- zb 3.0) (+ C21_SPAR_RO 0.05) (+ C21_BUSH_H 5.0)))
               (strcat "PivotBushing_" (itoa (1+ j))) "POLY" T))
    ;; crank (7075) clamped on spar, tip carries a pin down to this blade's rod layer
    (c21:add (c21:sub (c21:link p q C21_CRANK_W zc C21_CRANK_T)
                      (c21:cyl (car p) (cadr p) (- zc 1.0) (+ C21_SPAR_RO 0.05) (+ C21_CRANK_T 2.0)))
             (strcat "Crank_" (itoa (1+ j))) "AL7075" T)
    (c21:add (c21:cyl (car q) (cadr q) (- rodz 1.0) C21_PIN_R (- (+ zc C21_CRANK_T) (- rodz 1.0)))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
    ;; rod (CFRP strip) from crank pin to eccentric pin. v19: eye R6 at both ends, a
    ;; ROD_BOSS-thick boss at the crank end (extends below the strip), 8 mm bearing bores
    (setq z0 rodz zb (- z0 (- C21_ROD_BOSS C21_ROD_T)))
    (setq s (c21:link q e C21_ROD_W z0 C21_ROD_T))
    (c21:uni s (c21:cyl (car e) (cadr e) (- z0 (- C21_ROD_BOSS_E C21_ROD_T)) C21_EYE_R C21_ROD_BOSS_E))
    (c21:uni s (c21:cyl (car q) (cadr q) zb C21_EYE_RC C21_ROD_BOSS))
    (c21:sub s (c21:cyl (car q) (cadr q) (- zb 1.0) (cadr C21_RBC) (+ C21_ROD_BOSS 2.0)))
    (c21:sub s (c21:cyl (car e) (cadr e) (- z0 2.0) (cadr C21_RBE) (+ C21_ROD_BOSS_E 3.0)))
    (c21:add s (strcat "Rod_" (itoa (1+ j))) "CFRP" T)
    ;; rod-eye bearings: 684ZZ in the crank boss, MR85ZZ centred in the eccentric eye
    (c21:add (c21:ring (car q) (cadr q) zb (cadr C21_RBC) (car C21_RBC) (caddr C21_RBC))
             (strcat "RodBrg684_" (itoa (1+ j))) "BRG_684" T)
    ;; v20 boss doubler on the inboard (blade-side) face of the lower spider
    (c21:add (c21:ring (car p) (cadr p) (+ zl C21_SPD_T) C21_DBL_R (+ C21_BUSH_RO 0.05) C21_DBL_T)
             (strcat "BossDoubler_" (itoa (1+ j))) "CFRP" T)
    (c21:add (c21:ring (car e) (cadr e) (- z0 (- C21_ROD_BOSS_E C21_ROD_T)) (cadr C21_RBE) (car C21_RBE) (caddr C21_RBE))
             (strcat "RodBrgMR85_" (itoa (1+ j))) "BRG_MR85" T)
    (setq j (1+ j)))
  ;; shaft: CFRP tube from lower hub to above the pulley
  (c21:add (c21:ring 0.0 0.0 0.0 C21_SHAFT_RO C21_SHAFT_RI
                     (+ (c21:zbelt) C21_PUL_H 3.0))
           "MainShaft" "CFRP" T)
  (c21:add (c21:pulley (c21:zbelt)) (strcat "ShaftPulley_2MGT_" (itoa C21_PUL_TEETH) "T") "PACF" T))

(defun c21:zbelt ()
  ;; bottom of the belt plane = 3 mm above the cartridge top
  (+ (c21:zcart) C21_CART_L 3.0))

(defun c21:zcart ()
  ;; cartridge bottom (= lower 6802 bottom face)
  (- (c21:zv "plate_hi") C21_CART_DROP))

(defun c21:drive-stack (/ cz zb mtop rh)
  ;; motor-side stack: riser + motor + gap + pulley hub, so the 16T teeth line up with the
  ;; 72T rim. Returns z values and the shaft stick-out the V2812 must have [HYP, check drawing]
  (setq cz (+ (c21:zv "plate_hi") C21_MOTOR_SEAT) zb (c21:zbelt)
        mtop (- zb C21_MPUL_HUB_H C21_MPUL_GAP) rh (- mtop C21_MOTOR_H cz))
  (list (list "motor_seat" cz) (list "riser_h" rh) (list "motor_top" mtop)
        (list "belt_plane" (list zb (+ zb C21_PUL_H)))
        (list "shaft_stickout_needed" (- (+ zb C21_PUL_H) mtop))))

(defun c21:motor-pulley (x y zb / s)
  ;; 16T Al pulley, hub below the teeth: hub, tooth body, two flanges, 5 mm bore
  (setq s (c21:cyl x y (- zb C21_MPUL_HUB_H) C21_MPUL_HUB_R C21_MPUL_HUB_H))
  (c21:uni s (c21:cyl x y zb C21_MPUL_TIP_R C21_PUL_H))
  (c21:uni s (c21:cyl x y zb C21_MPUL_FL_R C21_MPUL_FL_T))
  (c21:uni s (c21:cyl x y (- (+ zb C21_PUL_H) C21_MPUL_FL_T) C21_MPUL_FL_R C21_MPUL_FL_T))
  (c21:sub s (c21:cyl x y (- zb C21_MPUL_HUB_H 1.0) C21_MSHAFT_R (+ C21_MPUL_HUB_H C21_PUL_H 2.0))))

(defun c21:pulley (z0 / s i a)
  ;; printed PA-CF GT2 pulley: toothed rim (as plain ring) + hub + 4 spokes
  (setq s (c21:ring 0.0 0.0 z0 C21_PUL_R (- C21_PUL_R 3.0) C21_PUL_H) i 0)
  (c21:uni s (c21:ring 0.0 0.0 z0 (+ C21_SHAFT_RO 3.0) (+ C21_SHAFT_RO 0.05) C21_PUL_H))
  (repeat 4
    (setq a (* i (/ pi 2.0)))
    (c21:uni s (c21:link (c21:pol (+ C21_SHAFT_RO 2.0) a) (c21:pol (- C21_PUL_R 2.0) a) 4.0
                         (+ z0 (/ (- C21_PUL_H 2.0) 2.0)) 2.0))
    (setq i (1+ i)))
  s)

(defun c21:side-plate (z0 extra tk / s ang p)
  (setq s (c21:cyl 0.0 0.0 z0 C21_PLATE_HUB_R tk))
  (foreach a (append C21_STANDOFF_ANGS extra)
    (setq p (c21:pol (if (member a extra) C21_MOTOR_DIST C21_STANDOFF_R) (c21:rad a)))
    (c21:uni s (c21:link '(0.0 0.0) p C21_ARM_W z0 tk))
    (c21:uni s (c21:cyl (car p) (cadr p) z0 (if (member a extra) (+ C21_MOTOR_R 2.0) 7.0) tk)))
  s)

(defun c21:cartridge (cb fz / s a p zp)
  ;; Al cartridge from CB (wall 2 mm at the bearing lands, 1.5 between, length span + W)
  ;; with a 3-lug flange whose underside is at FZ (top face of the upper plate)
  (setq s (c21:cyl 0.0 0.0 cb C21_CART_RO C21_CART_LAND))
  (c21:uni s (c21:cyl 0.0 0.0 (- (+ cb C21_CART_L) C21_CART_LAND) C21_CART_RO C21_CART_LAND))
  (c21:uni s (c21:cyl 0.0 0.0 cb C21_CART_RO_MID C21_CART_L))
  (c21:uni s (c21:cyl 0.0 0.0 fz C21_CART_RO C21_CFL_T))
  (foreach a C21_STANDOFF_ANGS
    (setq p (c21:pol C21_CFL_R (c21:rad a)))
    (c21:uni s (c21:link '(0.0 0.0) p C21_CFL_W fz C21_CFL_T)))
  ;; PAD-ROOT FIX: lug pair at the motor angle, on the pad top skin and under the plate
  ;; (pad bottom skin), so the pad root moment goes into the cartridge
  (if (> C21_PAD_T 0.0)
    (progn (setq zp (- fz C21_PLATE_T) p (c21:pol (- (+ C21_CFL_R 4.0) (/ C21_PAD_LUG_W 2.0)) (c21:rad C21_MOTOR_ANG)))
           (c21:uni s (c21:link '(0.0 0.0) p C21_PAD_LUG_W (+ zp C21_PAD_T) C21_CFL_T))
           (c21:uni s (c21:link '(0.0 0.0) p C21_PAD_LUG_W (- zp C21_CFL_T) C21_CFL_T))))
  (c21:sub s (c21:cyl 0.0 0.0 (- cb 1.0) C21_BRG_RO (+ C21_CART_L 2.0)))
  (foreach a C21_STANDOFF_ANGS
    (setq p (c21:pol C21_CFL_R (c21:rad a)))
    (c21:sub s (c21:cyl (car p) (cadr p) (- fz 1.0) C21_CFL_HOLE_R (+ C21_CFL_T 2.0))))
  s)

(defun c21:tt-windows (s ttz / a0 d k a1 a2 pts i n ri ro)
  ;; L9: C21_TT_POCKETS windows (annular sectors) through the PA-CF web. Spoke 0 is the
  ;; solid sector at the eccentric direction (+-SKIP); the others are TT_SPOKE_W wide at RI
  (setq ri C21_TT_POCKET_RI ro C21_TT_POCKET_RO a0 C21_ECC_ANG n 8
        d (c21:deg (atan (/ C21_TT_SPOKE_W 2.0) (sqrt (- (* ri ri) (* 0.25 C21_TT_SPOKE_W C21_TT_SPOKE_W))))) k 0)
  (repeat C21_TT_POCKETS
    (setq a1 (+ a0 (* k (/ 360.0 C21_TT_POCKETS)) (if (= k 0) C21_TT_POCKET_SKIP d))
          a2 (- (+ a0 (* (1+ k) (/ 360.0 C21_TT_POCKETS))) (if (= k (1- C21_TT_POCKETS)) C21_TT_POCKET_SKIP d))
          pts nil i 0)
    (repeat (1+ n) (setq pts (append pts (list (c21:pol ri (c21:rad (+ a1 (* i (/ (- a2 a1) n))))))) i (1+ i)))
    (setq i n)
    (repeat (1+ n) (setq pts (append pts (list (c21:pol ro (c21:rad (+ a1 (* i (/ (- a2 a1) n))))))) i (1- i)))
    (c21:sub s (c21:prism pts (- ttz 1.0) (+ C21_TT_T 2.0)))
    (setq k (1+ k)))
  s)

(defun c21:tt-insert (ttz e / s a e1 e2)
  ;; 6061 insert: skirt around the 6800 outer ring (0.5 mm above the plate), disc in the
  ;; turntable plane with spigot clearance, web + slotted boss carrying the eccentric pin
  ;; (shouldered dowel clamped by an M5 thin nut under the web; nut not modelled)
  (setq s (c21:cyl 0.0 0.0 (- ttz (- C21_BRG_W 0.5)) C21_INS_RO (+ (- C21_BRG_W 0.5) C21_TT_T)))
  ;; slotted pin seat along the eccentric direction, C21_ECC_SLOT (r min, r max)
  (setq a (c21:rad C21_ECC_ANG) e1 (c21:pol (car C21_ECC_SLOT) a) e2 (c21:pol (cadr C21_ECC_SLOT) a))
  (c21:uni s (c21:link '(0.0 0.0) e2 C21_INS_WEB ttz C21_TT_T))
  (c21:uni s (c21:link e1 e2 (* 2.0 C21_INS_BOSS_R) ttz (+ C21_TT_T C21_INS_BOSS_H)))
  (c21:sub s (c21:cyl 0.0 0.0 (- ttz C21_BRG_W) C21_TTB_RO C21_BRG_W))
  (c21:sub s (c21:cyl 0.0 0.0 (- ttz C21_BRG_W) (+ C21_TTB_RI 0.3) (+ C21_BRG_W C21_TT_T 1.0)))
  (c21:sub s (c21:link e1 e2 (* 2.0 C21_EPIN_R) (- ttz 1.0) (+ C21_TT_T C21_INS_BOSS_H 2.0)))
  s)

(defun c21:arm-rect (x0 x1 w zp h / a c sn)
  ;; prism along the motor arm: axial x0..x1, half-width w, from zp, height h
  (setq a (c21:rad C21_MOTOR_ANG) c (cos a) sn (sin a))
  (c21:prism (mapcar '(lambda (u) (list (- (* (car u) c) (* (cadr u) sn)) (+ (* (car u) sn) (* (cadr u) c))))
                     (list (list x0 (- w)) (list x1 (- w)) (list x1 w) (list x0 w)))
             zp h))

(defun c21:motor-pad (zp / a c sn x0 x1 w pts)
  ;; rectangle PAD_W wide along the motor arm from the rotor axis to the motor centre, plus a
  ;; disc of dia PAD_W under the motor; full sandwich thickness PAD_T from the plate bottom.
  ;; The bore (PAD_R0) and the flange-lug recesses are cut with a copy of the cartridge.
  (setq a (c21:rad C21_MOTOR_ANG) c (cos a) sn (sin a) x0 0.0 x1 C21_MOTOR_DIST w (/ C21_PAD_W 2.0))
  (setq pts (mapcar '(lambda (u) (list (- (* (car u) c) (* (cadr u) sn)) (+ (* (car u) sn) (* (cadr u) c))))
                    (list (list x0 (- w)) (list x1 (- w)) (list x1 w) (list x0 w))))
  (c21:sub (c21:uni (c21:prism pts zp C21_PAD_T)
                    (c21:cyl (* x1 c) (* x1 sn) zp w C21_PAD_T))
           (c21:cyl 0.0 0.0 (- zp 1.0) (min C21_PAD_R0 (+ C21_CART_RO 0.05)) (+ C21_PAD_T 2.0))))

(defun c21:foot-bond (/ d ab ap cap)
  ;; strut-foot bond: spigot (dia = standoff bore - 0.1) bonded over SPIGOT_L inside the CFRP
  ;; standoff, plus the foot base annulus on the plate top. FOS uses the spigot bond ONLY.
  (setq d (* 2.0 (- C21_STANDOFF_RI 0.05))
        ab (* pi d C21_FOOT_SPIGOT_L)
        ap (* pi (- (* C21_FOOT_R C21_FOOT_R) (* C21_STANDOFF_RO C21_STANDOFF_RO)))
        cap (* ab C21_BOND_TAU))
  (list (list "spigot_dia_mm" d) (list "spigot_len_mm" C21_FOOT_SPIGOT_L) (list "bond_area_mm2" ab)
        (list "base_annulus_mm2_not_counted" ap) (list "tau_allow_MPa" C21_BOND_TAU)
        (list "capacity_N" cap) (list "load_N" C21_STRUT_LOAD) (list "FOS" (/ cap C21_STRUT_LOAD))
        (list "standoff_wall_mm" (- C21_STANDOFF_RO C21_STANDOFF_RI))
        (list "wall_shear_MPa" (/ C21_STRUT_LOAD (* pi (* 2.0 C21_STANDOFF_RO) C21_FOOT_SPIGOT_L)))))

(defun c21:strut-angs (/ i out)
  ;; the standoff angles when STRUT_N = 3, else STRUT_N evenly from 90 deg
  (if (= C21_STRUT_N (length C21_STANDOFF_ANGS)) C21_STANDOFF_ANGS
    (progn (setq i 0)
           (repeat C21_STRUT_N (setq out (cons (+ 90.0 (* i (/ 360.0 C21_STRUT_N))) out) i (1+ i)))
           (reverse out))))

(defun c21:struts (zp / zt ztop zs p0 p1 d ll tilt o)
  ;; cartridge-top collar with STRUT_N lugs, CFRP struts to Al feet on the standoff tops
  (if (> C21_STRUT_N 0)
    (progn
      (setq ztop (+ (c21:zcart) C21_CART_L) zt (- ztop C21_COLLAR_H) zs (+ zp C21_PLATE_T))
      (setq o (c21:ring 0.0 0.0 zt (+ C21_CART_RO C21_COLLAR_T) (+ C21_CART_RO 0.05) C21_COLLAR_H))
      (foreach a (c21:strut-angs)
        (c21:uni o (c21:link (c21:pol (+ C21_CART_RO 0.5) (c21:rad a)) (c21:pol C21_COLLAR_LUG_R (c21:rad a))
                             C21_COLLAR_LUG_W zt C21_COLLAR_H)))
      (c21:sub o (c21:cyl 0.0 0.0 (- zt 1.0) (+ C21_CART_RO 0.05) (+ C21_COLLAR_H 2.0)))
      (c21:add o "StrutCollar" "AL" nil)
      (foreach a (c21:strut-angs)
        (setq p1 (c21:pol C21_STANDOFF_R (c21:rad a)))
        (c21:add (c21:uni (c21:cyl (car p1) (cadr p1) zs C21_FOOT_R C21_FOOT_H)
                          (c21:cyl (car p1) (cadr p1) (- zs C21_FOOT_SPIGOT_L) (- C21_STANDOFF_RI 0.05) C21_FOOT_SPIGOT_L))
                 (strcat "StrutFoot_" (itoa (fix a))) "AL" nil)
        ;; strut axis: lug (r = LUG_R - 3, collar mid-height) -> foot (r = STANDOFF_R - 4, foot mid-height)
        (setq p0 (append (c21:pol (- C21_COLLAR_LUG_R 3.0) (c21:rad a)) (list (+ zt (/ C21_COLLAR_H 2.0))))
              p1 (append (c21:pol (- C21_STANDOFF_R 4.0) (c21:rad a)) (list (+ zs (/ C21_FOOT_H 2.0))))
              d (mapcar '- p1 p0) ll (distance p0 p1)
              tilt (atan (sqrt (+ (* (car d) (car d)) (* (cadr d) (cadr d)))) (caddr d)))
        (setq o (c21:ring 0.0 0.0 0.0 C21_STRUT_RO C21_STRUT_RI ll))
        (vla-Rotate3D o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point '(0.0 1.0 0.0)) tilt)
        (vla-Rotate o (vlax-3d-point '(0.0 0.0 0.0)) (atan (cadr d) (car d)))
        (vla-Move o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point p0))
        (c21:add o (strcat "Strut_" (itoa (fix a))) "CFRP" nil)))))

(defun c21:build-fixed (/ e zp zlo ttz sx mz cz ms s v ds rh ins zb a pad root cart)
  (setq e (c21:E) zp (c21:zv "plate_hi")
        ttz (c21:ttz)
        ;; lower plate bottom
        zlo (c21:zlo))
  ;; upper side plate (with motor pad), flanged cartridge, two 6802 at C21_BRG_SPAN centres
  (setq s (c21:side-plate zp (list C21_MOTOR_ANG) C21_PLATE_T))
  ;; through-hole: cartridge OD when the cartridge passes through, else shaft clearance
  (c21:sub s (c21:cyl 0.0 0.0 (- zp 1.0) (if (> C21_CART_DROP 0.0) (+ C21_CART_RO 0.05) (+ C21_SHAFT_RO 1.0)) (+ C21_PLATE_T 2.0)))
  (setq cz (+ zp C21_PLATE_T) ms (+ zp C21_MOTOR_SEAT) cart (c21:cartridge (c21:zcart) cz))
  (if (> C21_PAD_T 0.0)
    (progn (c21:sub s (vla-Copy (setq pad (c21:motor-pad zp))))
           ;; pad bore + lug recesses = cartridge shape; plate also clears the lower motor lug
           (c21:sub pad (vla-Copy cart))
           (c21:sub s (vla-Copy cart))
           ;; dense-core root insert: the pad part from the bore to s = PAD_ROOT_S
           (setq root (vla-Copy pad))
           (vla-Boolean root 1 (c21:arm-rect -30.0 C21_PAD_ROOT_S 40.0 (- zp 1.0) (+ C21_PAD_T 2.0)))
           (c21:sub pad (c21:arm-rect -30.0 C21_PAD_ROOT_S 40.0 (- zp 1.0) (+ C21_PAD_T 2.0)))))
  (c21:add s "UpperSidePlate" "SANDWICH" nil)
  (if pad (c21:add pad "MotorPad" "SANDWICH_PAD" nil))
  (if root (c21:add root "MotorPadRoot" "SANDWICH_PADROOT" nil))
  (c21:struts zp)
  (c21:add cart "BearingCartridge" "AL" nil)
  (foreach bz (list (c21:zcart) (- (+ (c21:zcart) C21_CART_L) C21_BRG_W))
    (c21:add (c21:ring 0.0 0.0 bz C21_BRG_RO C21_BRG_RI C21_BRG_W) "MainBearing_6802" "BRG6802" nil))
  ;; motor stack: PA-CF riser, V2812 envelope with its shaft stub, hubbed 16T pulley
  (setq mz (c21:pol C21_MOTOR_DIST (c21:rad C21_MOTOR_ANG)) ds (c21:drive-stack)
        rh (cadr (assoc "riser_h" ds)) zb (c21:zbelt))
  (if (< rh 0.0) (progn (princ "\nMotor stack does not fit under the belt plane.") (exit)))
  (if (> rh 0.0)
    (c21:add (c21:ring (car mz) (cadr mz) ms C21_RISER_RO C21_RISER_RI rh) "MotorRiser" "PACF" nil))
  (setq s (c21:cyl (car mz) (cadr mz) (+ ms rh) C21_MOTOR_R C21_MOTOR_H))
  (c21:uni s (c21:cyl (car mz) (cadr mz) (+ ms rh C21_MOTOR_H -0.5) C21_MSHAFT_R
                      (+ (cadr (assoc "shaft_stickout_needed" ds)) 0.5)))
  (c21:add s "Motor_V2812_KV925" "MOTOR" nil)
  (c21:add (c21:motor-pulley (car mz) (cadr mz) zb) (strcat "MotorPulley_2MGT_" (itoa C21_MPUL_TEETH) "T") "AL" nil)
  ;; lower side plate, turntable spigot, turntable bearing, gear turntable + Al insert + pin
  (setq s (c21:side-plate zlo nil C21_PLATE_T_LO))
  (c21:add s "LowerSidePlate" "SANDWICH_LO" nil)
  (c21:add (c21:ring 0.0 0.0 zlo C21_TTB_RI C21_SPIGOT_RI (+ C21_PLATE_T_LO C21_BRG_W C21_TT_T)) "TurntableSpigot" "AL" nil)
  (c21:add (c21:ring 0.0 0.0 (+ zlo C21_PLATE_T_LO) C21_TTB_RO C21_TTB_RI C21_BRG_W) "TurntableBearing_6800" "BRG6800" nil)
  (setq ins (c21:tt-insert ttz e))
  (setq s (c21:cyl 0.0 0.0 ttz C21_TT_PR C21_TT_T))
  ;; pocket for the insert (printed 0.15 undersize in practice; modelled line-on-line)
  (c21:sub s (vla-Copy ins))
  ;; the insert's own bore and pin slot are voids in the copy: cut them too, otherwise
  ;; PA-CF islands remain inside the insert (found in the v19 STEP: 3 lumps)
  (c21:sub s (c21:cyl 0.0 0.0 (- ttz 1.0) (+ C21_TTB_RI 0.3) (+ C21_TT_T 2.0)))
  (setq a (c21:rad C21_ECC_ANG))
  (c21:sub s (c21:link (c21:pol (car C21_ECC_SLOT) a) (c21:pol (cadr C21_ECC_SLOT) a) (* 2.0 C21_EPIN_R)
                       (- ttz 1.0) (+ C21_TT_T 2.0)))
  (c21:tt-windows s ttz)
  (c21:add s (strcat "VectorTurntable_Gear_m08_" (itoa C21_TT_TEETH) "T") "PACF" nil)
  (c21:add ins "TurntableInsert_6061" "AL" nil)
  (c21:add (c21:cyl (car e) (cadr e) ttz C21_EPIN_R (- (+ (c21:zv "rod0") C21_ROD_T 2.0) ttz))
           "EccentricPin" "STEEL" nil)
  ;; XL330 below the lower plate, 15T brass pinion meshing on the pitch circles
  (setq sx (+ C21_TT_PR C21_PINION_R) v C21_SERVO)
  (c21:add (c21:box (- sx (/ (car v) 2.0)) (- (/ (cadr v) 2.0)) (- zlo (caddr v)) (car v) (cadr v) (caddr v))
           "VectorServo_XL330_M288" "SERVO" nil)
  (c21:add (c21:cyl sx 0.0 ttz C21_PINION_R C21_TT_T) (strcat "ServoPinion_m08_" (itoa C21_PINION_TEETH) "T") C21_PINION_MAT nil)
  (c21:add (c21:cyl sx 0.0 zlo 1.5 (- ttz zlo)) "ServoOutputShaft" "STEEL" nil)
  ;; standoffs
  (foreach a C21_STANDOFF_ANGS
    (setq v (c21:pol C21_STANDOFF_R (c21:rad a)))
    (c21:add (c21:ring (car v) (cadr v) zlo C21_STANDOFF_RO C21_STANDOFF_RI (- (+ zp C21_PLATE_T) zlo))
             (strcat "Standoff_" (itoa (fix a))) "CFRP" nil)))

(defun c21:clear (pred / keep)
  (foreach r *c21-objs*
    (if (apply pred (list r))
      (vl-catch-all-apply 'vla-Delete (list (car r)))
      (setq keep (cons r keep))))
  (setq *c21-objs* (reverse keep)))

(defun c21:set-material-densities (/ tgt vol m)
  ;; bought parts: density = catalogue mass / modelled volume (per material, all parts)
  (setq tgt (list (cons "MOTOR" C21_MOTOR_G) (cons "SERVO" C21_SERVO_G)
                  (cons "BRG6802" (* 2.0 C21_BRG6802_G)) (cons "BRG6800" C21_BRG6800_G)
                  (cons "BRG_MR85" (* C21_N C21_MR85_G)) (cons "BRG_684" (* C21_N C21_684_G))))
  (foreach g tgt
    (setq vol 0.0 m (car g))
    (foreach r *c21-objs* (if (= (caddr r) m) (setq vol (+ vol (vla-get-Volume (car r))))))
    (if (> vol 0.0)
      (setq C21_RHO (subst (cons m (/ (* (cdr g) 1e6) vol)) (assoc m C21_RHO) C21_RHO)))))

(defun c21:build (theta)
  (c21:derive)
  (c21:init)
  (setq *c21-objs* nil)
  (c21:erase-layer)
  (c21:build-fixed)
  (c21:build-moving theta)
  (c21:set-material-densities)
  (setq *c21-theta* theta)
  (length *c21-objs*))

(defun c21:rebuild-moving (theta)
  (c21:clear '(lambda (r) (cadddr r)))
  (c21:build-moving theta)
  (setq *c21-theta* theta))

;;; ------------------------------ CHECKS -----------------------------------
(defun c21:bb (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun c21:bbo (a b / ba bb)
  (setq ba (c21:bb a) bb (c21:bb b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun c21:hit (a b / h res)
  (if (not (c21:bbo a b)) nil
    (progn (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'h)))
           (if (vl-catch-all-error-p res) T
             (progn (if (= (type h) 'VARIANT) (setq h (vlax-variant-value h)))
                    (or (equal h :vlax-true) (equal h -1) (eq h T)))))))

(defun c21:allowed (n1 n2)
  ;; intended contacts / fits (modelled with clearance, but listed for safety)
  ;; MR85ZZ inner ring on the eccentric pin; MainShaft press fit in the 6802 bore
  (or (and (wcmatch n1 "Rod_*,RodBrgMR85_*") (wcmatch n2 "EccentricPin"))
      (and (wcmatch n2 "Rod_*,RodBrgMR85_*") (wcmatch n1 "EccentricPin"))
      (and (= n1 "MainShaft") (wcmatch n2 "MainBearing_*,BearingCartridge"))))

(defun c21:check (stp / ang hits mv fx i j a b th0)
  ;; sweep rotor angle; all moving x fixed pairs + moving x moving pairs of different blades
  (setq th0 *c21-theta* ang 0.0)
  (while (< ang 360.0)
    (c21:rebuild-moving (c21:rad ang))
    (setq mv nil fx nil)
    (foreach r *c21-objs* (if (cadddr r) (setq mv (cons r mv)) (setq fx (cons r fx))))
    (foreach a mv
      (foreach b fx
        (if (and (not (c21:allowed (cadr a) (cadr b))) (c21:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))))
    (setq i 0)
    (while (< i (length mv))
      (setq j (1+ i))
      (while (< j (length mv))
        (setq a (nth i mv) b (nth j mv))
        (if (and (not (= (substr (cadr a) (strlen (cadr a))) (substr (cadr b) (strlen (cadr b)))))
                 (wcmatch (cadr a) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*,RodBrg*,BossDoubler_*")
                 (wcmatch (cadr b) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*,RodBrg*,BossDoubler_*")
                 (c21:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))
        (setq j (1+ j)))
      (setq i (1+ i)))
    (setq ang (+ ang stp)))
  (c21:rebuild-moving th0)
  (reverse hits))

(defun c21:pitch-range (/ k mn mx p)
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360 (setq p (c21:deg (cadddr (c21:blade-state (c21:rad k) 0))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun c21:mass (/ tbl m key hit tot rot pur)
  (setq tot 0.0 rot 0.0)
  (foreach r *c21-objs*
    (setq m (* (vla-get-Volume (car r)) (cdr (assoc (caddr r) C21_RHO)) 1e-6)
          key (if (wcmatch (cadr r) "*_#") (substr (cadr r) 1 (- (strlen (cadr r)) 2)) (cadr r))
          tot (+ tot m))
    (if (cadddr r) (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (caddr r)) hit tbl))
      (setq tbl (cons (list key m 1 (caddr r)) tbl))))
  (setq pur (apply '+ (mapcar 'cadr C21_PURCHASED)))
  (append (mapcar '(lambda (x) (list (car x) (atof (rtos (cadr x) 2 2)) (caddr x) (cadddr x)))
                  (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
          (list (list "GEOMETRIC_g" (atof (rtos tot 2 1))) (list "PURCHASED_g" pur)
                (list "MODULE_TOTAL_g" (atof (rtos (+ tot pur) 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun c21:bbox (/ mn mx b)
  (foreach r *c21-objs* (setq b (c21:bb (car r)) mn (if mn (mapcar 'min mn (car b)) (car b)) mx (if mx (mapcar 'max mx (cadr b)) (cadr b))))
  (list mn mx (mapcar '- mx mn)))


;;; ------------------------------ V17 ADDITIONS ------------------------------
(setq *c21-source* "C:/Users/athar/OneDrive/Desktop/Techfest/archive/cad_history/cyclorotor_v21.lsp")
(defun c21:source-symbols (path pat / f ln i c instr tok out n)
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
(setq C21_MATERIALS '("BLADE" "CFRP" "AL" "AL7075" "STEEL" "BRASS" "PACF" "SANDWICH" "SANDWICH_SP" "POLY"
                      "MOTOR" "SERVO" "BRG6802" "BRG6800" "BRG_MR85" "BRG_684" "SANDWICH_LO" "SANDWICH_PAD" "SANDWICH_PADROOT"))
(defun c21:table-check ()
  ;; -> materials used by the build that have no numeric density in C21_RHO or no colour in C21_COL
  ;; (v18 lesson: a comment inserted mid-line swallowed ("POLY" . 1400.0); the symbol audit cannot see that)
  (vl-remove-if '(lambda (m) (and (numberp (cdr (assoc m C21_RHO))) (assoc m C21_COL))) C21_MATERIALS))
(defun c21:param-check (/ src)
  ;; -> list of C21_* symbols that the source reads but that are nil now; nil = all set
  (setq src (if (findfile *c21-source*) *c21-source* (findfile "cyclorotor_v21.lsp")))
  (vl-remove-if '(lambda (s) (boundp (read s))) (c21:source-symbols src "C21_*")))

(defun c21:zlo ()
  ;; lower side plate bottom face (plate top stays at turntable bottom - 6800 width)
  (- (c21:ttz) C21_BRG_W C21_PLATE_T_LO))

(defun c21:ttz ()
  ;; turntable bottom z, same expression as c21:build-fixed
  (- (c21:zv "rod0") (* (1- C21_N) C21_ROD_PITCH) C21_TT_GAP C21_TT_T))

(defun c21:belt (/ ratio cd lb)
  ;; GT2 drive data derived from the tooth counts. Reports only; no motor/ratio choice (R2).
  (setq ratio (/ (float C21_PUL_TEETH) C21_MPUL_TEETH) cd C21_MOTOR_DIST
        lb (+ (* 2.0 cd) (* pi (+ C21_PUL_R C21_MPUL_R)) (/ (expt (- C21_PUL_R C21_MPUL_R) 2) cd)))
  (list (list "ratio" ratio) (list "pitch_r_shaft_mm" C21_PUL_R) (list "pitch_r_motor_mm" C21_MPUL_R)
        (list "centre_distance_mm" cd) (list "belt_pitch_length_mm" lb) (list "belt_teeth_approx" (/ lb C21_BELT_PITCH))
        (list "motor_rpm_for_rotor_rpm" (mapcar '(lambda (n) (list n (* n ratio))) '(1880.0 2135.0 2150.0 2290.0)))))

(defun c21:eye-check (f / d tk)
  ;; CFRP rod eye at the eccentric pin for rod force F (N); v19: bore = MR85ZZ OD [CALC]
  (setq d (* 2.0 (cadr C21_RBE)) tk C21_ROD_BOSS_E)
  (list (list "rod_force_N" f) (list "bore_mm" d) (list "eye_od_mm" (* 2.0 C21_EYE_R))
        (list "wall_mm" (- C21_EYE_R (/ d 2.0))) (list "e_over_d" (/ C21_EYE_R d))
        (list "bearing_MPa" (/ f (* d tk)))
        (list "net_tension_MPa" (/ f (* (- (* 2.0 C21_EYE_R) d) tk)))
        (list "shear_out_MPa" (/ f (* 2.0 (- C21_EYE_R (/ d 2.0)) tk)))))

(defun c21:epin (/ ttz ztop zrodlo zrodhi arm d)
  ;; Eccentric pin geometry from the CAD z-layout and its bending stress for the
  ;; 60 N rotating resultant [CALC; FEA_report_v16.md section 8 used an 18 mm arm]
  (setq ttz (c21:ttz) ztop (+ (c21:zv "rod0") C21_ROD_T 2.0)
        zrodlo (- (c21:zv "rod0") (* (1- C21_N) C21_ROD_PITCH)) zrodhi (+ (c21:zv "rod0") C21_ROD_T)
        arm (- (/ (+ zrodlo zrodhi) 2.0) (+ ttz C21_TT_T C21_INS_BOSS_H)) d (* 2.0 C21_EPIN_R))
  ;; v19: pin held by the 6061 insert (disc + boss), not by PA-CF
  (list (list "dia_mm" d) (list "length_mm" (- ztop ttz)) (list "embedment_in_Al_insert_mm" (+ C21_TT_T C21_INS_BOSS_H))
        (list "cantilever_to_pin_top_mm" (- ztop (+ ttz C21_TT_T C21_INS_BOSS_H)))
        (list "arm_to_rod_stack_centroid_mm" arm)
        (list "sigma_MPa_60N_x_18mm" (/ (* 32.0 60.0 18.0) (* pi (expt d 3))))
        (list "sigma_MPa_60N_x_cad_arm" (/ (* 32.0 60.0 arm) (* pi (expt d 3))))))

(defun c21:brg (/ cz)
  ;; main-bearing layout: centre z of each 6802, spacing, cartridge length, belt plane
  (c21:derive)
  (setq cz (c21:zcart))
  (list (list "span_mm" C21_BRG_SPAN) (list "cart_L_mm" C21_CART_L) (list "cart_drop_below_plate_mm" C21_CART_DROP)
        (list "brg_centres_z" (list (+ cz (/ C21_BRG_W 2.0)) (- (+ cz C21_CART_L) (/ C21_BRG_W 2.0))))
        (list "belt_plane_mid_z" (+ (c21:zbelt) (/ C21_PUL_H 2.0)))
        (list "eccentric_pin_mid_z" (/ (+ (c21:ttz) (+ (c21:zv "rod0") C21_ROD_T 2.0)) 2.0))))

(defun c21:set-span (mm)
  ;; change the 6802 centre spacing and rebuild at the current rotor angle
  (setq C21_BRG_SPAN (float mm))
  (c21:build *c21-theta*))

(defun c21:ecc-ranges (/ e0 out r)
  ;; Pitch range with the rods fixed at C21_ROD for e = 12..16 (item 5). Restores e.
  (setq e0 C21_ECC)
  (foreach e '(10.0 10.7 11.0 12.0 13.0 14.0 15.0 16.0)
    (setq C21_ECC e r (vl-catch-all-apply 'c21:pitch-range nil))
    (setq out (cons (cons e (if (vl-catch-all-error-p r) "no closure" r)) out)))
  (setq C21_ECC e0)
  (reverse out))

(defun c21:bridge-trial (stp / ttz ztop e px post arm hits)
  ;; R10 alternative: support the pin top with a bridge. Trial parts: a post on the
  ;; turntable rim and an arm over the pin top, built as FIXED parts, swept with
  ;; c21:check, then deleted. Returns the collision list (expected: every rod).
  (setq ttz (c21:ttz) ztop (+ (c21:zv "rod0") C21_ROD_T 2.0) e (c21:E)
        px (c21:pol (- C21_TT_R 3.0) (c21:rad C21_ECC_ANG)))
  (setq post (c21:cyl (car px) (cadr px) (+ ttz C21_TT_T) 2.0 (- (+ ztop 1.5) (+ ttz C21_TT_T))))
  (c21:add post "Bridge_Post" "AL" nil)
  (setq arm (c21:link px e 5.0 (- ztop 1.5) 3.0))
  (c21:add arm "Bridge_Arm" "AL" nil)
  (setq hits (c21:check stp))
  (c21:clear '(lambda (r) (wcmatch (cadr r) "Bridge_*")))
  hits)

(defun c21:write-mass-csv (path / f tbl dz)
  ;; same layout as cad/cyclorotor_v16_mass_breakdown.csv
  (setq dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; rtos keeps trailing zeros
  (setq tbl (c21:mass) f (open path "w"))
  (write-line "part,mass_g,count,material" f)
  (foreach r tbl
    (if (= (length r) 4)
      (write-line (strcat (car r) "," (rtos (cadr r) 2 2) "," (itoa (caddr r)) "," (cadddr r)) f)))
  (write-line "" f)
  (foreach r tbl (if (= (length r) 2) (write-line (strcat (car r) "," (rtos (cadr r) 2 1)) f)))
  (foreach p C21_PURCHASED (write-line (strcat "purchased:" (car p) "," (rtos (cadr p) 2 1) ",1,-") f))
  (close f) path)

;; --- interactive AutoCAD commands, always through (command ...) + CMDACTIVE check ---
(defun c21:cmd-clean (/ n)
  ;; cancel anything a (command ...) sequence left open; returns final CMDACTIVE
  (setq n 0)
  (while (and (> (logand (getvar "CMDACTIVE") 1) 0) (< n 5)) (command) (setq n (1+ n)))
  (getvar "CMDACTIVE"))

(defun c21:view (dir / vp)
  ;; set the model view direction through ActiveX (no -VIEW, so the UCS is untouched)
  (c21:init)
  (setq vp (vla-get-ActiveViewport *c21-doc*))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point '(0.0 0.0 0.0)))
  (vla-put-ActiveViewport *c21-doc* vp)
  (vla-ZoomExtents (vlax-get-acad-object))
  dir)

(defun c21:pngout (path / fd r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (command "_.PNGOUT" path "")
  (setq r (c21:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c21:satout (path / fd ss r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (setq ss (ssget "_X" '((8 . "C21_MODEL"))))
  (command "_.ACISOUT" ss "" path)
  (setq r (c21:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c21:stepout (path / fd cd r)
  ;; AutoCAD Mechanical 2027 with FILEDIA 0: STEPOUT asks only "STEP Filename:" and
  ;; exports the whole drawing (found 2026-11-08; feeding a selection first cancels
  ;; the translation). Keep the drawing to the model only before calling this.
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") cd (getvar "CMDDIA")) (setvar "FILEDIA" 0) (setvar "CMDDIA" 0)
  (command "_.STEPOUT" path)
  (setq r (c21:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "CMDDIA" cd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

;;; ------------------------------ COMMANDS ---------------------------------
(defun c:CY21 () (princ (strcat "\nCY21 built " (itoa (c21:build 0.0)) " solids.")) (princ))
(defun c:CY21ANGLE (/ a) (if (setq a (getreal "\nRotor angle (deg): ")) (c21:rebuild-moving (c21:rad a))) (princ))
(defun c:CY21VECTOR (/ a)
  (if (setq a (getreal (strcat "\nEccentric (thrust-vector) angle <" (rtos C21_ECC_ANG 2 1) ">: ")))
    (progn (setq C21_ECC_ANG a) (c21:build *c21-theta*)))
  (princ))
(defun c:CY21MASS () (foreach x (c21:mass) (princ "\n") (princ x)) (princ))
(defun c:CY21CSV () (princ (c21:write-mass-csv "C:/Users/athar/OneDrive/Desktop/Techfest/cad/cyclorotor_v21_mass_breakdown.csv")) (princ))
(princ "\ncyclorotor_v21.lsp loaded: CY21, CY21ANGLE, CY21VECTOR, CY21MASS, CY21CSV")
(princ)
