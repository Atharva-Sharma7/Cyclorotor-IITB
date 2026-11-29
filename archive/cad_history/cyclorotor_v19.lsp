;;; ===========================================================================
;;; CYCLOROTOR_V19.LSP  -  CycloProp flight-module layout, carbon-fibre structure
;;; v19 (2026-11-12) = v18 + the selected drivetrain/actuators (component_selection.md,
;;; handover/drivetrain-select.md) + the DFM items of manufacturing_assembly_plan.md §8.
;;; See docs/research/cad_v19_report.md. v18 (spider 4P fix) and older files unchanged.
;;;  * T-Motor V2812 KV925 envelope (78.6 g) on a PA-CF riser, real hubbed 16T pulley
;;;  * 2MGT (GT3) 9 mm belt 72T/16T = 4.5:1, pulleys 11 mm wide, centre distance 75.9
;;;  * 6802 pair: centre spacing is ONE parameter (C19_BRG_SPAN), cartridge L = span + W,
;;;    wall 2 mm, 3-lug flange for M2.5 screws; bearings carry catalogue mass
;;;  * Dynamixel XL330-M288-T envelope (18 g), m 0.8 68T turntable / 15T brass pinion
;;;  * 6061 insert in the PA-CF turntable (6800 seat + eccentric-pin bore, risk R10)
;;;  * rod eyes R6 with MR85ZZ (eccentric end) and 693ZZ in a 4 mm boss (crank end)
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
;;;   CY19           build at rotor angle 0
;;;   CY19ANGLE      rebuild moving parts at a rotor angle
;;;   CY19VECTOR     set eccentric (thrust-vector) angle and rebuild
;;;   CY19MASS       print mass report
;;;   CY19CSV        write cad/cyclorotor_v19_mass_breakdown.csv
;;; Data functions (for scripts / MCP): (c19:mass) (c19:check step) (c19:pitch-range)
;;;   (c19:bbox) (c19:build theta) (c19:param-check) (c19:table-check) (c19:belt)
;;;   (c19:eye-check f) (c19:epin) (c19:ecc-ranges) (c19:bridge-trial step)
;;;   (c19:write-mass-csv path) (c19:view dir) (c19:pngout path) (c19:stepout path)
;;;   (c19:satout path); v19: (c19:drive-stack) (c19:brg) (c19:set-span mm)
;;; ===========================================================================
(vl-load-com)

;;; ------------------------------ PARAMETERS --------------------------------
(setq C19_N 4  C19_R 110.0  C19_C 70.0  C19_SPAN 250.0  C19_T 0.15  C19_PIV 0.25
      C19_NPTS 40
      ;; four-bar (validated: tools/cyclo/kinematics.py, Parsons 2005 within 0.4 deg)
      C19_CRANK 25.0  C19_ECC 14.0  C19_ECC_ANG 0.0  C19_ROD 115.08  C19_SENSE -1.0
      ;; v19: C19_ECC is the LOADED eccentricity (pitch schedule). FEA_report_v19_netload.md
      ;; section 4.4: static pre-set about 10.7 mm, slot in the turntable insert 10..16 mm
      C19_ECC_SLOT '(10.0 16.0)
      ;; spar / pivots. BUSH_H 8 mm: bushing p*v 0.27 MPa m/s (greased iglidur J, BOM note)
      C19_SPAR_RO 4.0  C19_SPAR_RI 3.0  C19_BUSH_RO 5.5  C19_BUSH_FL 7.0  C19_BUSH_H 8.0
      ;; spiders (rotating, CFRP). FEA 2026-11-12: sandwich 0.5/6/0.5 -> 4P margin >= 13 %
      C19_SPD_T 7.0  C19_SPD_HUB 17.0  C19_SPD_ARM 6.0  C19_SPD_RIM 4.0  C19_SPD_BOSS 7.0
      C19_BLADE_GAP 4.0
      ;; shaft (CFRP tube 15x13) + hubs (Al)
      C19_SHAFT_RO 7.5  C19_SHAFT_RI 6.5  C19_HUB_RO 13.5  C19_HUB_H 6.0
      ;; v19 mass cut L4: upper hub OD 27 -> 23 (bond 0.67 MPa vs 5); lower hub stays 27
      ;; because it is in the lateral compliance path of the rod resultant
      C19_HUB_RO_UP 11.5
      ;; drive end. Plate: CFRP sandwich 0.5/5/0.5 (Rohacell core)
      C19_SIDE_GAP 10.0  C19_PLATE_T 6.0
      ;; main bearings 6802 15x24x5
      C19_BRG_RO 12.0  C19_BRG_RI 7.5  C19_BRG_W 5.0
      ;; v19: 6802 CENTRE SPACING (single parameter). drivetrain-select: >= 40 mm.
      ;; FEA_report_v19_netload.md section 6: 50 mm (L10 1306 h at 35 N, 623 h at 50 N peak)
      C19_BRG_SPAN 50.0
      ;; cartridge: wall 2 mm (RO 14.0), length = span + one bearing width (derived in c19:derive)
      C19_CART_RO 14.0
      ;; OD relief between the two bearing lands (wall 1.5); land = bearing width + 1 mm
      C19_CART_RO_MID 13.5  C19_CART_LAND 6.0
      ;; v19: the cartridge passes through the upper plate and hangs up to DROP_MAX below it
      ;; (side gap 10, keeps 2 mm to the upper spider). The drop actually used is derived so
      ;; that the V2812 sits directly on the plate (no riser); see c19:derive.
      C19_CART_DROP_MAX 8.0
      ;; cartridge 3-lug flange (DFM item 2): lugs at the plate-arm angles, M2.5 holes
      C19_CFL_T 2.5  C19_CFL_R 19.0  C19_CFL_W 8.0  C19_CFL_HOLE_R 1.35
      ;; turntable bearing 6800 10x19x5
      C19_TTB_RO 9.5  C19_TTB_RI 5.0
      ;; belt: Gates 2MGT (GT3) 2 mm pitch, 9 mm wide, 72T shaft / 16T motor = 4.5:1
      C19_PUL_TEETH 72  C19_MPUL_TEETH 16  C19_BELT_PITCH 2.0
      ;; pulley tooth width 11 (9 mm belt + flanges)
      C19_PUL_H 11.0
      ;; motor: T-Motor Velox V2812 KV925. Envelope R 17.5 x H 32 incl. bell [HYP, check drawing]
      C19_MOTOR_R 17.5  C19_MOTOR_H 32.0  C19_MSHAFT_R 2.5
      ;; 75.9 = 244 mm / 122T belt (slotted mount +-2 mm)
      C19_MOTOR_DIST 75.9  C19_MOTOR_ANG 30.0
      ;; 16T Al pulley, real hubbed geometry [S/HYP]: tip R 4.84, flanges R 6.5 x 1, hub R 6.5 x 6
      C19_MPUL_TIP_R 4.84  C19_MPUL_FL_R 6.5  C19_MPUL_FL_T 1.0  C19_MPUL_HUB_R 6.5  C19_MPUL_HUB_H 6.0
      ;; gap between motor top face and the pulley hub
      C19_MPUL_GAP 1.0
      ;; PA-CF riser under the motor (height derived), ring R 14 / R 10
      C19_RISER_RO 14.0  C19_RISER_RI 10.0
      ;; mechanism end
      C19_CRANK_GAP 8.0  C19_CRANK_W 10.0  C19_CRANK_T 4.0
      C19_ROD_W 6.0  C19_ROD_T 3.0  C19_ROD_PITCH 5.0
      ;; v19: eye R 6 for 8 mm OD rod-eye bearings; crank-end boss 4 mm thick for the 693ZZ
      C19_EYE_R 6.0  C19_ROD_BOSS 4.0
      ;; rod-eye bearings (ri ro w): MR85ZZ 5x8x2.5 at the eccentric, 693ZZ 3x8x4 at the crank
      C19_RBE '(2.5 4.0 2.5)  C19_RBC '(1.5 4.0 4.0)
      ;; crank pin dia 3; eccentric pin dia 5 (R10: 88 MPa fully reversed), hardened dowel
      C19_PIN_R 1.5  C19_EPIN_R 2.5
      C19_TT_T 4.0  C19_TT_R 24.0  C19_TT_GAP 6.0
      ;; gear m 0.8: 68T turntable rim (PA-CF) / 15T brass pinion = 4.53:1 (pitch radii derived)
      C19_GEAR_M 0.8  C19_TT_TEETH 68  C19_PINION_TEETH 15
      ;; v19 mass cut L3: pinion 7075-T6 hard-anodised instead of brass (Lewis SF 3.4)
      C19_PINION_MAT "AL7075"
      ;; turntable Al insert (DFM item 1, R10): hub R 11.5 around the 6800, pin boss R 4.5
      ;; standing BOSS_H above the turntable (pin embedment TT_T + BOSS_H in 6061), web 9 wide
      C19_INS_RO 11.0  C19_INS_BOSS_R 4.5  C19_INS_BOSS_H 3.0  C19_INS_WEB 9.0
      ;; Dynamixel XL330-M288-T envelope x y z = 26 x 20 x 34 [M nominal 20 x 34 x 26, check]
      C19_SERVO (list 26.0 20.0 34.0)
      ;; frame
      C19_STANDOFF_R 180.0  C19_STANDOFF_RO 3.0  C19_STANDOFF_RI 2.0
      C19_ARM_W 20.0  C19_PLATE_HUB_R 24.0  C19_STANDOFF_ANGS '(90.0 210.0 330.0))

(defun c19:derive ()
  ;; derived parameters; re-run after changing any input (c19:build does this)
  (setq C19_CART_L (+ C19_BRG_SPAN C19_BRG_W)
        C19_PUL_R (/ (* C19_PUL_TEETH C19_BELT_PITCH) (* 2.0 pi))
        C19_MPUL_R (/ (* C19_MPUL_TEETH C19_BELT_PITCH) (* 2.0 pi))
        C19_TT_PR (/ (* C19_GEAR_M C19_TT_TEETH) 2.0)
        C19_PINION_R (/ (* C19_GEAR_M C19_PINION_TEETH) 2.0)
        C19_GEAR_H (- C19_TT_PR C19_TT_R))
  ;; cartridge drop: belt plane 3 mm above the cartridge top must equal plate top + motor
  ;; + gap + pulley hub, so drop = L + 3 - PLATE_T - MOTOR_H - GAP - HUB_H, clamped 0..max
  (setq C19_CART_DROP (max 0.0 (min C19_CART_DROP_MAX
                        (- (+ C19_CART_L 3.0) C19_PLATE_T C19_MOTOR_H C19_MPUL_GAP C19_MPUL_HUB_H)))))
(c19:derive)

;; Densities kg/m^3. BLADE_EFF = foam core (Rohacell-31 class) + 2-ply CFRP skin,
;; expressed over the solid NACA volume minus the spar.
;; v19 mass cut L1 (handover/bom-manufacturing.md rev 3): skins 2 x 93 gsm -> 145 -> 129
;; (14.5 g/blade). FEA owner must re-run cage_model/Campbell for the lighter blade.
;; Materials with density 0.0 are bought parts: c19:set-material-densities sets their
;; density at build time so the solids carry the catalogue masses C19_MOTOR_G etc. below.
;; SANDWICH_SP 264: 0.5/6/0.5 spiders, (2*0.5*1550 + 6*52)/7 = 266 -> 264
(setq C19_RHO '(("BLADE" . 129.0) ("CFRP" . 1550.0) ("AL" . 2700.0) ("AL7075" . 2810.0)
                ("STEEL" . 7850.0) ("BRASS" . 8500.0) ("PACF" . 1200.0)
                ("SANDWICH" . 300.0) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)
                ("MOTOR" . 0.0) ("SERVO" . 0.0) ("BRG6802" . 0.0) ("BRG6800" . 0.0)
                ("BRG_MR85" . 0.0) ("BRG_693" . 0.0)))
;; catalogue masses (g) per part: V2812 78.6 [M], XL330 18.0 [M], 6802-2RS 7.4 [M],
;; 6800 5.0, MR85ZZ 0.34 [M], 693ZZ 0.83 [M]
(setq C19_MOTOR_G 78.6  C19_SERVO_G 18.0  C19_BRG6802_G 7.4  C19_BRG6800_G 5.0
      C19_MR85_G 0.34  C19_693_G 0.83)
;; purchased lumps not modelled as solids (rod-eye bearings ARE modelled, so they are not here)
;; v19 mass cuts: L7 ESC capacitor 2 -> 1 g (5.8 + 1.0), L6 wiring 10 -> 8, L2 Ti screws 15 -> 12
(setq C19_PURCHASED '(("ESC_Tekko32" 6.8) ("Wiring" 8.0) ("Fasteners_adhesive" 12.0)
                      ("GT3_belt_9mm_122T" 3.0) ("Hall_index" 1.0)))

;;; ------------------------------ STATE ------------------------------------
(setq *c19-objs* nil *c19-theta* 0.0)

;;; ------------------------------ MATH -------------------------------------
(defun c19:rad (d) (* d (/ pi 180.0)))
(defun c19:deg (a) (* a (/ 180.0 pi)))
(defun c19:wrap (a / t2) (setq t2 (* 2.0 pi)) (while (> a pi) (setq a (- a t2))) (while (<= a (- pi)) (setq a (+ a t2))) a)
(defun c19:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun c19:pol (r a) (list (* r (cos a)) (* r (sin a))))
(defun c19:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun c19:E () (c19:pol C19_ECC (c19:rad C19_ECC_ANG)))

(defun c19:solve (p e ll d tg / wx wy wl r b dl a1 a2)
  ;; |P + d u(alpha) - E| = L, branch nearest tangent guess (same as v14/v15 solver)
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e)) wl (sqrt (+ (* wx wx) (* wy wy))))
  (setq r (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d wl)))
  (if (> (abs r) 1.0) nil
    (progn (setq b (atan wy wx) dl (c19:acos r) a1 (- b dl) a2 (+ b dl))
           (if (<= (abs (c19:wrap (- a1 tg))) (abs (c19:wrap (- a2 tg)))) a1 a2))))

(defun c19:blade-state (theta j / az p tg al)
  ;; -> (az P alpha pitch Q)
  (setq az (+ theta (/ (* 2.0 pi j) C19_N)) p (c19:pol C19_R az)
        tg (+ az (* C19_SENSE (/ pi 2.0))) al (c19:solve p (c19:E) C19_ROD C19_CRANK tg))
  (if (null al) (progn (princ "\nLinkage cannot close.") (exit)))
  (list az p al (c19:wrap (- al tg)) (c19:v+ p (c19:pol C19_CRANK al))))

;;; ------------------------------ PRIMITIVES -------------------------------
(defun c19:init ()
  (setq *c19-doc* (vla-get-ActiveDocument (vlax-get-acad-object))
        *c19-ms* (vla-get-ModelSpace *c19-doc*))
  (if (not (tblsearch "LAYER" "C19_MODEL")) (vla-Add (vla-get-Layers *c19-doc*) "C19_MODEL"))
  ;; geometry is defined in WCS: an orthographic -VIEW with UCSORTHO=1 changes the UCS
  (command "_.UCS" "_W"))
(defun c19:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))
(defun c19:cyl (x y z0 r h) (vla-AddCylinder *c19-ms* (c19:p3 x y (+ z0 (/ h 2.0))) r h))
(defun c19:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *c19-ms* (c19:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))
(defun c19:sub (a b) (vla-Boolean a 2 b) a)
(defun c19:uni (a b) (vla-Boolean a 0 b) a)
(defun c19:ring (x y z0 ro ri h) (c19:sub (c19:cyl x y z0 ro h) (c19:cyl x y (- z0 1.0) ri (+ h 2.0))))
(defun c19:xform (o tx ty ang / c s)
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float tx)) (list s c 0.0 (float ty))
                                         (list 0.0 0.0 1.0 0.0) (list 0.0 0.0 0.0 1.0)))) o)
(defun c19:prism (pts z0 h / arr i pl oa reg sol)
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts (vlax-safearray-put-element arr i (float (car p)))
                 (vlax-safearray-put-element arr (1+ i) (float (cadr p))) (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *c19-ms* arr))
  (vla-put-Normal pl (vlax-3d-point '(0.0 0.0 1.0)))
  (vla-put-Closed pl :vlax-true) (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *c19-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *c19-ms* reg (float h) 0.0))
  (vla-Delete pl) (vla-Delete reg) sol)
(defun c19:link (p1 p2 w z0 tk / ll ang s)
  ;; flat link with rounded ends, p1 -> p2 (2D points)
  (setq ll (distance p1 p2) ang (angle p1 p2))
  (setq s (c19:box 0.0 (- (/ w 2.0)) z0 ll w tk))
  (c19:uni s (c19:cyl 0.0 0.0 z0 (/ w 2.0) tk)) (c19:uni s (c19:cyl ll 0.0 z0 (/ w 2.0) tk))
  (c19:xform s (car p1) (cadr p1) ang))
(defun c19:rgb (o r g b / tc)
  (vl-catch-all-apply (function (lambda () (setq tc (vla-get-TrueColor o)) (vla-SetRGB tc r g b) (vla-put-TrueColor o tc)))))

(setq C19_COL '(("BLADE" 60 60 64) ("CFRP" 35 35 38) ("SANDWICH" 50 50 56) ("SANDWICH_SP" 50 50 56) ("AL" 190 192 198) ("AL7075" 160 170 190)
                ("STEEL" 120 124 135) ("BRASS" 200 170 60) ("PACF" 200 120 40) ("POLY" 230 230 210)
                ("MOTOR" 180 40 40) ("SERVO" 40 70 160) ("BRG6802" 150 150 160) ("BRG6800" 150 150 160)
                ("BRG_MR85" 150 150 160) ("BRG_693" 150 150 160)))
(defun c19:add (o name mat moving / c)
  (setq c (cdr (assoc mat C19_COL)))
  (if c (c19:rgb o (car c) (cadr c) (caddr c)))
  (vla-put-Layer o "C19_MODEL")
  (setq *c19-objs* (cons (list o name mat moving) *c19-objs*)) o)

(defun c19:erase-layer (/ ss)
  ;; erase every solid on C19_MODEL (also removes orphans left by reloading this file)
  (if (setq ss (ssget "_X" '((8 . "C19_MODEL")))) (command "_.ERASE" ss "")))

;;; ------------------------------ GEOMETRY ---------------------------------
(defun c19:naca (/ i b x yt up lo c tk n)
  (setq c C19_C tk C19_T n C19_NPTS i 0)
  (repeat (1+ n)
    (setq b (/ (* pi i) n) x (* 0.5 (- 1.0 (cos b)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt x)) (* -0.1260 x) (* -0.3516 x x) (* 0.2843 x x x) (* -0.1036 x x x x))))
    (setq up (cons (list (* c x) (* c yt)) up) lo (cons (list (* c x) (- (* c yt))) lo) i (1+ i)))
  ;; up/lo are consed (TE..LE): upper LE->TE, then lower TE->LE without shared ends
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun c19:z ()
  ;; z layout (mm). Lower spider top face = 0.
  (list (cons "spd_lo" (- C19_SPD_T)) (cons "blade0" C19_BLADE_GAP)
        (cons "blade1" (+ C19_BLADE_GAP C19_SPAN))
        (cons "spd_hi" (+ C19_SPAN (* 2 C19_BLADE_GAP)))
        (cons "plate_hi" (+ C19_SPAN (* 2 C19_BLADE_GAP) C19_SPD_T C19_SIDE_GAP))
        (cons "crank" (- (+ C19_SPD_T C19_CRANK_GAP C19_CRANK_T)))
        (cons "rod0" (- (+ C19_SPD_T C19_CRANK_GAP C19_CRANK_T 4.0 C19_ROD_T)))))
(defun c19:zv (k) (cdr (assoc k (c19:z))))

(defun c19:blade-solid (st / pts al p sol)
  ;; profile in local frame: x along chord (LE at 0), translated so pivot at origin,
  ;; LE pointing along +u(alpha) (direction of motion for CW rotation).
  (setq al (caddr st) p (cadr st)
        pts (mapcar '(lambda (q) (list (- (* C19_PIV C19_C) (car q)) (- (cadr q)))) (c19:naca)))
  (setq sol (c19:prism pts (c19:zv "blade0") C19_SPAN))
  (c19:sub sol (c19:cyl 0.0 0.0 (- (c19:zv "blade0") 1.0) C19_SPAR_RO (+ C19_SPAN 2.0)))
  (c19:xform sol (car p) (cadr p) al))

(defun c19:spider (z0 theta / s i p pv)
  (setq s (c19:cyl 0.0 0.0 z0 C19_SPD_HUB C19_SPD_T) i 0)
  (repeat C19_N
    (setq pv (cons (c19:pol C19_R (+ theta (/ (* 2.0 pi i) C19_N))) pv) i (1+ i)))
  (foreach p pv
    (c19:uni s (c19:link '(0.0 0.0) p C19_SPD_ARM z0 C19_SPD_T))
    (c19:uni s (c19:cyl (car p) (cadr p) z0 C19_SPD_BOSS C19_SPD_T)))
  (setq i 0)
  (repeat C19_N
    (c19:uni s (c19:link (nth i pv) (nth (rem (1+ i) C19_N) pv) C19_SPD_RIM z0 C19_SPD_T)) (setq i (1+ i)))
  (c19:sub s (c19:cyl 0.0 0.0 (- z0 1.0) (+ C19_SHAFT_RO 0.05) (+ C19_SPD_T 2.0)))
  (foreach p pv (c19:sub s (c19:cyl (car p) (cadr p) (- z0 1.0) (+ C19_BUSH_RO 0.05) (+ C19_SPD_T 2.0))))
  s)

(defun c19:build-moving (theta / j st p q zc zr e rodz z0 zl zh zb s)
  (setq e (c19:E) zl (c19:zv "spd_lo") zh (c19:zv "spd_hi") zc (c19:zv "crank"))
  ;; spiders + hubs + shaft (rotate rigidly; rebuilt per angle for simplicity)
  (c19:add (c19:spider zl theta) "LowerSpider" "SANDWICH_SP" T)
  (c19:add (c19:spider zh theta) "UpperSpider" "SANDWICH_SP" T)
  (c19:add (c19:ring 0.0 0.0 0.0 C19_HUB_RO (+ C19_SHAFT_RO 0.05) C19_HUB_H) "LowerHub" "AL" T)
  (c19:add (c19:ring 0.0 0.0 (- zh C19_HUB_H) C19_HUB_RO_UP (+ C19_SHAFT_RO 0.05) C19_HUB_H) "UpperHub" "AL" T)
  (setq j 0)
  (repeat C19_N
    (setq st (c19:blade-state theta j) p (cadr st) q (nth 4 st)
          rodz (- (c19:zv "rod0") (* j C19_ROD_PITCH)))
    (c19:add (c19:blade-solid st) (strcat "Blade_" (itoa (1+ j))) "BLADE" T)
    ;; spar: from crank plane to above upper spider
    (c19:add (c19:ring (car p) (cadr p) zc C19_SPAR_RO C19_SPAR_RI (- (+ zh C19_SPD_T 3.0) zc))
             (strcat "Spar_" (itoa (1+ j))) "CFRP" T)
    ;; flange bushings in both spiders
    (foreach zb (list (- zl 1.0) (- zh 1.0))
      (c19:add (c19:sub (c19:uni (c19:cyl (car p) (cadr p) zb C19_BUSH_RO C19_BUSH_H)
                                 (c19:cyl (car p) (cadr p) (- zb 1.0) C19_BUSH_FL 1.0))
                        (c19:cyl (car p) (cadr p) (- zb 3.0) (+ C19_SPAR_RO 0.05) (+ C19_BUSH_H 5.0)))
               (strcat "PivotBushing_" (itoa (1+ j))) "POLY" T))
    ;; crank (7075) clamped on spar, tip carries a pin down to this blade's rod layer
    (c19:add (c19:sub (c19:link p q C19_CRANK_W zc C19_CRANK_T)
                      (c19:cyl (car p) (cadr p) (- zc 1.0) (+ C19_SPAR_RO 0.05) (+ C19_CRANK_T 2.0)))
             (strcat "Crank_" (itoa (1+ j))) "AL7075" T)
    (c19:add (c19:cyl (car q) (cadr q) (- rodz 1.0) C19_PIN_R (- (+ zc C19_CRANK_T) (- rodz 1.0)))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
    ;; rod (CFRP strip) from crank pin to eccentric pin. v19: eye R6 at both ends, a
    ;; ROD_BOSS-thick boss at the crank end (extends below the strip), 8 mm bearing bores
    (setq z0 rodz zb (- z0 (- C19_ROD_BOSS C19_ROD_T)))
    (setq s (c19:link q e C19_ROD_W z0 C19_ROD_T))
    (c19:uni s (c19:cyl (car e) (cadr e) z0 C19_EYE_R C19_ROD_T))
    (c19:uni s (c19:cyl (car q) (cadr q) zb C19_EYE_R C19_ROD_BOSS))
    (c19:sub s (c19:cyl (car q) (cadr q) (- zb 1.0) (cadr C19_RBC) (+ C19_ROD_BOSS 2.0)))
    (c19:sub s (c19:cyl (car e) (cadr e) (- z0 1.0) (cadr C19_RBE) (+ C19_ROD_T 2.0)))
    (c19:add s (strcat "Rod_" (itoa (1+ j))) "CFRP" T)
    ;; rod-eye bearings: 693ZZ in the crank boss, MR85ZZ centred in the eccentric eye
    (c19:add (c19:ring (car q) (cadr q) zb (cadr C19_RBC) (car C19_RBC) (caddr C19_RBC))
             (strcat "RodBrg693_" (itoa (1+ j))) "BRG_693" T)
    (c19:add (c19:ring (car e) (cadr e) (+ z0 (/ (- C19_ROD_T (caddr C19_RBE)) 2.0)) (cadr C19_RBE) (car C19_RBE) (caddr C19_RBE))
             (strcat "RodBrgMR85_" (itoa (1+ j))) "BRG_MR85" T)
    (setq j (1+ j)))
  ;; shaft: CFRP tube from lower hub to above the pulley
  (c19:add (c19:ring 0.0 0.0 0.0 C19_SHAFT_RO C19_SHAFT_RI
                     (+ (c19:zbelt) C19_PUL_H 3.0))
           "MainShaft" "CFRP" T)
  (c19:add (c19:pulley (c19:zbelt)) (strcat "ShaftPulley_2MGT_" (itoa C19_PUL_TEETH) "T") "PACF" T))

(defun c19:zbelt ()
  ;; bottom of the belt plane = 3 mm above the cartridge top
  (+ (c19:zcart) C19_CART_L 3.0))

(defun c19:zcart ()
  ;; cartridge bottom (= lower 6802 bottom face)
  (- (c19:zv "plate_hi") C19_CART_DROP))

(defun c19:drive-stack (/ cz zb mtop rh)
  ;; motor-side stack: riser + motor + gap + pulley hub, so the 16T teeth line up with the
  ;; 72T rim. Returns z values and the shaft stick-out the V2812 must have [HYP, check drawing]
  (setq cz (+ (c19:zv "plate_hi") C19_PLATE_T) zb (c19:zbelt)
        mtop (- zb C19_MPUL_HUB_H C19_MPUL_GAP) rh (- mtop C19_MOTOR_H cz))
  (list (list "plate_top" cz) (list "riser_h" rh) (list "motor_top" mtop)
        (list "belt_plane" (list zb (+ zb C19_PUL_H)))
        (list "shaft_stickout_needed" (- (+ zb C19_PUL_H) mtop))))

(defun c19:motor-pulley (x y zb / s)
  ;; 16T Al pulley, hub below the teeth: hub, tooth body, two flanges, 5 mm bore
  (setq s (c19:cyl x y (- zb C19_MPUL_HUB_H) C19_MPUL_HUB_R C19_MPUL_HUB_H))
  (c19:uni s (c19:cyl x y zb C19_MPUL_TIP_R C19_PUL_H))
  (c19:uni s (c19:cyl x y zb C19_MPUL_FL_R C19_MPUL_FL_T))
  (c19:uni s (c19:cyl x y (- (+ zb C19_PUL_H) C19_MPUL_FL_T) C19_MPUL_FL_R C19_MPUL_FL_T))
  (c19:sub s (c19:cyl x y (- zb C19_MPUL_HUB_H 1.0) C19_MSHAFT_R (+ C19_MPUL_HUB_H C19_PUL_H 2.0))))

(defun c19:pulley (z0 / s i a)
  ;; printed PA-CF GT2 pulley: toothed rim (as plain ring) + hub + 4 spokes
  (setq s (c19:ring 0.0 0.0 z0 C19_PUL_R (- C19_PUL_R 3.0) C19_PUL_H) i 0)
  (c19:uni s (c19:ring 0.0 0.0 z0 (+ C19_SHAFT_RO 3.0) (+ C19_SHAFT_RO 0.05) C19_PUL_H))
  (repeat 4
    (setq a (* i (/ pi 2.0)))
    (c19:uni s (c19:link (c19:pol (+ C19_SHAFT_RO 2.0) a) (c19:pol (- C19_PUL_R 2.0) a) 4.0
                         (+ z0 (/ (- C19_PUL_H 2.0) 2.0)) 2.0))
    (setq i (1+ i)))
  s)

(defun c19:side-plate (z0 extra / s ang p)
  (setq s (c19:cyl 0.0 0.0 z0 C19_PLATE_HUB_R C19_PLATE_T))
  (foreach a (append C19_STANDOFF_ANGS extra)
    (setq p (c19:pol (if (member a extra) C19_MOTOR_DIST C19_STANDOFF_R) (c19:rad a)))
    (c19:uni s (c19:link '(0.0 0.0) p C19_ARM_W z0 C19_PLATE_T))
    (c19:uni s (c19:cyl (car p) (cadr p) z0 (if (member a extra) (+ C19_MOTOR_R 2.0) 7.0) C19_PLATE_T)))
  s)

(defun c19:cartridge (cb fz / s a p)
  ;; Al cartridge from CB (wall 2 mm at the bearing lands, 1.5 between, length span + W)
  ;; with a 3-lug flange whose underside is at FZ (top face of the upper plate)
  (setq s (c19:cyl 0.0 0.0 cb C19_CART_RO C19_CART_LAND))
  (c19:uni s (c19:cyl 0.0 0.0 (- (+ cb C19_CART_L) C19_CART_LAND) C19_CART_RO C19_CART_LAND))
  (c19:uni s (c19:cyl 0.0 0.0 cb C19_CART_RO_MID C19_CART_L))
  (c19:uni s (c19:cyl 0.0 0.0 fz C19_CART_RO C19_CFL_T))
  (foreach a C19_STANDOFF_ANGS
    (setq p (c19:pol C19_CFL_R (c19:rad a)))
    (c19:uni s (c19:link '(0.0 0.0) p C19_CFL_W fz C19_CFL_T)))
  (c19:sub s (c19:cyl 0.0 0.0 (- cb 1.0) C19_BRG_RO (+ C19_CART_L 2.0)))
  (foreach a C19_STANDOFF_ANGS
    (setq p (c19:pol C19_CFL_R (c19:rad a)))
    (c19:sub s (c19:cyl (car p) (cadr p) (- fz 1.0) C19_CFL_HOLE_R (+ C19_CFL_T 2.0))))
  s)

(defun c19:tt-insert (ttz e / s a e1 e2)
  ;; 6061 insert: skirt around the 6800 outer ring (0.5 mm above the plate), disc in the
  ;; turntable plane with spigot clearance, web + slotted boss carrying the eccentric pin
  ;; (shouldered dowel clamped by an M5 thin nut under the web; nut not modelled)
  (setq s (c19:cyl 0.0 0.0 (- ttz (- C19_BRG_W 0.5)) C19_INS_RO (+ (- C19_BRG_W 0.5) C19_TT_T)))
  ;; slotted pin seat along the eccentric direction, C19_ECC_SLOT (r min, r max)
  (setq a (c19:rad C19_ECC_ANG) e1 (c19:pol (car C19_ECC_SLOT) a) e2 (c19:pol (cadr C19_ECC_SLOT) a))
  (c19:uni s (c19:link '(0.0 0.0) e2 C19_INS_WEB ttz C19_TT_T))
  (c19:uni s (c19:link e1 e2 (* 2.0 C19_INS_BOSS_R) ttz (+ C19_TT_T C19_INS_BOSS_H)))
  (c19:sub s (c19:cyl 0.0 0.0 (- ttz C19_BRG_W) C19_TTB_RO C19_BRG_W))
  (c19:sub s (c19:cyl 0.0 0.0 (- ttz C19_BRG_W) (+ C19_TTB_RI 0.3) (+ C19_BRG_W C19_TT_T 1.0)))
  (c19:sub s (c19:link e1 e2 (* 2.0 C19_EPIN_R) (- ttz 1.0) (+ C19_TT_T C19_INS_BOSS_H 2.0)))
  s)

(defun c19:build-fixed (/ e zp zlo ttz sx mz cz s v ds rh ins zb a)
  (setq e (c19:E) zp (c19:zv "plate_hi")
        ttz (c19:ttz)
        ;; lower plate bottom
        zlo (- ttz C19_BRG_W C19_PLATE_T))
  ;; upper side plate (with motor pad), flanged cartridge, two 6802 at C19_BRG_SPAN centres
  (setq s (c19:side-plate zp (list C19_MOTOR_ANG)))
  ;; through-hole: cartridge OD when the cartridge passes through, else shaft clearance
  (c19:sub s (c19:cyl 0.0 0.0 (- zp 1.0) (if (> C19_CART_DROP 0.0) (+ C19_CART_RO 0.05) (+ C19_SHAFT_RO 1.0)) (+ C19_PLATE_T 2.0)))
  (c19:add s "UpperSidePlate" "SANDWICH" nil)
  (setq cz (+ zp C19_PLATE_T))
  (c19:add (c19:cartridge (c19:zcart) cz) "BearingCartridge" "AL" nil)
  (foreach bz (list (c19:zcart) (- (+ (c19:zcart) C19_CART_L) C19_BRG_W))
    (c19:add (c19:ring 0.0 0.0 bz C19_BRG_RO C19_BRG_RI C19_BRG_W) "MainBearing_6802" "BRG6802" nil))
  ;; motor stack: PA-CF riser, V2812 envelope with its shaft stub, hubbed 16T pulley
  (setq mz (c19:pol C19_MOTOR_DIST (c19:rad C19_MOTOR_ANG)) ds (c19:drive-stack)
        rh (cadr (assoc "riser_h" ds)) zb (c19:zbelt))
  (if (< rh 0.0) (progn (princ "\nMotor stack does not fit under the belt plane.") (exit)))
  (if (> rh 0.0)
    (c19:add (c19:ring (car mz) (cadr mz) cz C19_RISER_RO C19_RISER_RI rh) "MotorRiser" "PACF" nil))
  (setq s (c19:cyl (car mz) (cadr mz) (+ cz rh) C19_MOTOR_R C19_MOTOR_H))
  (c19:uni s (c19:cyl (car mz) (cadr mz) (+ cz rh C19_MOTOR_H -0.5) C19_MSHAFT_R
                      (+ (cadr (assoc "shaft_stickout_needed" ds)) 0.5)))
  (c19:add s "Motor_V2812_KV925" "MOTOR" nil)
  (c19:add (c19:motor-pulley (car mz) (cadr mz) zb) (strcat "MotorPulley_2MGT_" (itoa C19_MPUL_TEETH) "T") "AL" nil)
  ;; lower side plate, turntable spigot, turntable bearing, gear turntable + Al insert + pin
  (setq s (c19:side-plate zlo nil))
  (c19:add s "LowerSidePlate" "SANDWICH" nil)
  (c19:add (c19:cyl 0.0 0.0 zlo C19_TTB_RI (+ C19_PLATE_T C19_BRG_W C19_TT_T)) "TurntableSpigot" "AL" nil)
  (c19:add (c19:ring 0.0 0.0 (+ zlo C19_PLATE_T) C19_TTB_RO C19_TTB_RI C19_BRG_W) "TurntableBearing_6800" "BRG6800" nil)
  (setq ins (c19:tt-insert ttz e))
  (setq s (c19:cyl 0.0 0.0 ttz C19_TT_PR C19_TT_T))
  ;; pocket for the insert (printed 0.15 undersize in practice; modelled line-on-line)
  (c19:sub s (vla-Copy ins))
  ;; the insert's own bore and pin slot are voids in the copy: cut them too, otherwise
  ;; PA-CF islands remain inside the insert (found in the v19 STEP: 3 lumps)
  (c19:sub s (c19:cyl 0.0 0.0 (- ttz 1.0) (+ C19_TTB_RI 0.3) (+ C19_TT_T 2.0)))
  (setq a (c19:rad C19_ECC_ANG))
  (c19:sub s (c19:link (c19:pol (car C19_ECC_SLOT) a) (c19:pol (cadr C19_ECC_SLOT) a) (* 2.0 C19_EPIN_R)
                       (- ttz 1.0) (+ C19_TT_T 2.0)))
  (c19:add s (strcat "VectorTurntable_Gear_m08_" (itoa C19_TT_TEETH) "T") "PACF" nil)
  (c19:add ins "TurntableInsert_6061" "AL" nil)
  (c19:add (c19:cyl (car e) (cadr e) ttz C19_EPIN_R (- (+ (c19:zv "rod0") C19_ROD_T 2.0) ttz))
           "EccentricPin" "STEEL" nil)
  ;; XL330 below the lower plate, 15T brass pinion meshing on the pitch circles
  (setq sx (+ C19_TT_PR C19_PINION_R) v C19_SERVO)
  (c19:add (c19:box (- sx (/ (car v) 2.0)) (- (/ (cadr v) 2.0)) (- zlo (caddr v)) (car v) (cadr v) (caddr v))
           "VectorServo_XL330_M288" "SERVO" nil)
  (c19:add (c19:cyl sx 0.0 ttz C19_PINION_R C19_TT_T) (strcat "ServoPinion_m08_" (itoa C19_PINION_TEETH) "T") C19_PINION_MAT nil)
  (c19:add (c19:cyl sx 0.0 zlo 1.5 (- ttz zlo)) "ServoOutputShaft" "STEEL" nil)
  ;; standoffs
  (foreach a C19_STANDOFF_ANGS
    (setq v (c19:pol C19_STANDOFF_R (c19:rad a)))
    (c19:add (c19:ring (car v) (cadr v) zlo C19_STANDOFF_RO C19_STANDOFF_RI (- (+ zp C19_PLATE_T) zlo))
             (strcat "Standoff_" (itoa (fix a))) "CFRP" nil)))

(defun c19:clear (pred / keep)
  (foreach r *c19-objs*
    (if (apply pred (list r))
      (vl-catch-all-apply 'vla-Delete (list (car r)))
      (setq keep (cons r keep))))
  (setq *c19-objs* (reverse keep)))

(defun c19:set-material-densities (/ tgt vol m)
  ;; bought parts: density = catalogue mass / modelled volume (per material, all parts)
  (setq tgt (list (cons "MOTOR" C19_MOTOR_G) (cons "SERVO" C19_SERVO_G)
                  (cons "BRG6802" (* 2.0 C19_BRG6802_G)) (cons "BRG6800" C19_BRG6800_G)
                  (cons "BRG_MR85" (* C19_N C19_MR85_G)) (cons "BRG_693" (* C19_N C19_693_G))))
  (foreach g tgt
    (setq vol 0.0 m (car g))
    (foreach r *c19-objs* (if (= (caddr r) m) (setq vol (+ vol (vla-get-Volume (car r))))))
    (if (> vol 0.0)
      (setq C19_RHO (subst (cons m (/ (* (cdr g) 1e6) vol)) (assoc m C19_RHO) C19_RHO)))))

(defun c19:build (theta)
  (c19:derive)
  (c19:init)
  (setq *c19-objs* nil)
  (c19:erase-layer)
  (c19:build-fixed)
  (c19:build-moving theta)
  (c19:set-material-densities)
  (setq *c19-theta* theta)
  (length *c19-objs*))

(defun c19:rebuild-moving (theta)
  (c19:clear '(lambda (r) (cadddr r)))
  (c19:build-moving theta)
  (setq *c19-theta* theta))

;;; ------------------------------ CHECKS -----------------------------------
(defun c19:bb (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun c19:bbo (a b / ba bb)
  (setq ba (c19:bb a) bb (c19:bb b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun c19:hit (a b / h res)
  (if (not (c19:bbo a b)) nil
    (progn (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'h)))
           (if (vl-catch-all-error-p res) T
             (progn (if (= (type h) 'VARIANT) (setq h (vlax-variant-value h)))
                    (or (equal h :vlax-true) (equal h -1) (eq h T)))))))

(defun c19:allowed (n1 n2)
  ;; intended contacts / fits (modelled with clearance, but listed for safety)
  ;; MR85ZZ inner ring on the eccentric pin; MainShaft press fit in the 6802 bore
  (or (and (wcmatch n1 "Rod_*,RodBrgMR85_*") (wcmatch n2 "EccentricPin"))
      (and (wcmatch n2 "Rod_*,RodBrgMR85_*") (wcmatch n1 "EccentricPin"))
      (and (= n1 "MainShaft") (wcmatch n2 "MainBearing_*,BearingCartridge"))))

(defun c19:check (stp / ang hits mv fx i j a b th0)
  ;; sweep rotor angle; all moving x fixed pairs + moving x moving pairs of different blades
  (setq th0 *c19-theta* ang 0.0)
  (while (< ang 360.0)
    (c19:rebuild-moving (c19:rad ang))
    (setq mv nil fx nil)
    (foreach r *c19-objs* (if (cadddr r) (setq mv (cons r mv)) (setq fx (cons r fx))))
    (foreach a mv
      (foreach b fx
        (if (and (not (c19:allowed (cadr a) (cadr b))) (c19:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))))
    (setq i 0)
    (while (< i (length mv))
      (setq j (1+ i))
      (while (< j (length mv))
        (setq a (nth i mv) b (nth j mv))
        (if (and (not (= (substr (cadr a) (strlen (cadr a))) (substr (cadr b) (strlen (cadr b)))))
                 (wcmatch (cadr a) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*,RodBrg*")
                 (wcmatch (cadr b) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*,RodBrg*")
                 (c19:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))
        (setq j (1+ j)))
      (setq i (1+ i)))
    (setq ang (+ ang stp)))
  (c19:rebuild-moving th0)
  (reverse hits))

(defun c19:pitch-range (/ k mn mx p)
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360 (setq p (c19:deg (cadddr (c19:blade-state (c19:rad k) 0))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun c19:mass (/ tbl m key hit tot rot pur)
  (setq tot 0.0 rot 0.0)
  (foreach r *c19-objs*
    (setq m (* (vla-get-Volume (car r)) (cdr (assoc (caddr r) C19_RHO)) 1e-6)
          key (if (wcmatch (cadr r) "*_#") (substr (cadr r) 1 (- (strlen (cadr r)) 2)) (cadr r))
          tot (+ tot m))
    (if (cadddr r) (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (caddr r)) hit tbl))
      (setq tbl (cons (list key m 1 (caddr r)) tbl))))
  (setq pur (apply '+ (mapcar 'cadr C19_PURCHASED)))
  (append (mapcar '(lambda (x) (list (car x) (atof (rtos (cadr x) 2 2)) (caddr x) (cadddr x)))
                  (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
          (list (list "GEOMETRIC_g" (atof (rtos tot 2 1))) (list "PURCHASED_g" pur)
                (list "MODULE_TOTAL_g" (atof (rtos (+ tot pur) 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun c19:bbox (/ mn mx b)
  (foreach r *c19-objs* (setq b (c19:bb (car r)) mn (if mn (mapcar 'min mn (car b)) (car b)) mx (if mx (mapcar 'max mx (cadr b)) (cadr b))))
  (list mn mx (mapcar '- mx mn)))


;;; ------------------------------ V17 ADDITIONS ------------------------------
(setq *c19-source* "C:/Users/athar/OneDrive/Desktop/Techfest/archive/cad_history/cyclorotor_v19.lsp")
(defun c19:source-symbols (path pat / f ln i c instr tok out n)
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
(setq C19_MATERIALS '("BLADE" "CFRP" "AL" "AL7075" "STEEL" "BRASS" "PACF" "SANDWICH" "SANDWICH_SP" "POLY"
                      "MOTOR" "SERVO" "BRG6802" "BRG6800" "BRG_MR85" "BRG_693"))
(defun c19:table-check ()
  ;; -> materials used by the build that have no numeric density in C19_RHO or no colour in C19_COL
  ;; (v18 lesson: a comment inserted mid-line swallowed ("POLY" . 1400.0); the symbol audit cannot see that)
  (vl-remove-if '(lambda (m) (and (numberp (cdr (assoc m C19_RHO))) (assoc m C19_COL))) C19_MATERIALS))
(defun c19:param-check (/ src)
  ;; -> list of C19_* symbols that the source reads but that are nil now; nil = all set
  (setq src (if (findfile *c19-source*) *c19-source* (findfile "cyclorotor_v19.lsp")))
  (vl-remove-if '(lambda (s) (boundp (read s))) (c19:source-symbols src "C19_*")))

(defun c19:ttz ()
  ;; turntable bottom z, same expression as c19:build-fixed
  (- (c19:zv "rod0") (* (1- C19_N) C19_ROD_PITCH) C19_TT_GAP C19_TT_T))

(defun c19:belt (/ ratio cd lb)
  ;; GT2 drive data derived from the tooth counts. Reports only; no motor/ratio choice (R2).
  (setq ratio (/ (float C19_PUL_TEETH) C19_MPUL_TEETH) cd C19_MOTOR_DIST
        lb (+ (* 2.0 cd) (* pi (+ C19_PUL_R C19_MPUL_R)) (/ (expt (- C19_PUL_R C19_MPUL_R) 2) cd)))
  (list (list "ratio" ratio) (list "pitch_r_shaft_mm" C19_PUL_R) (list "pitch_r_motor_mm" C19_MPUL_R)
        (list "centre_distance_mm" cd) (list "belt_pitch_length_mm" lb) (list "belt_teeth_approx" (/ lb C19_BELT_PITCH))
        (list "motor_rpm_for_rotor_rpm" (mapcar '(lambda (n) (list n (* n ratio))) '(1880.0 2135.0 2150.0 2290.0)))))

(defun c19:eye-check (f / d tk)
  ;; CFRP rod eye at the eccentric pin for rod force F (N); v19: bore = MR85ZZ OD [CALC]
  (setq d (* 2.0 (cadr C19_RBE)) tk C19_ROD_T)
  (list (list "rod_force_N" f) (list "bore_mm" d) (list "eye_od_mm" (* 2.0 C19_EYE_R))
        (list "wall_mm" (- C19_EYE_R (/ d 2.0))) (list "e_over_d" (/ C19_EYE_R d))
        (list "bearing_MPa" (/ f (* d tk)))
        (list "net_tension_MPa" (/ f (* (- (* 2.0 C19_EYE_R) d) tk)))
        (list "shear_out_MPa" (/ f (* 2.0 (- C19_EYE_R (/ d 2.0)) tk)))))

(defun c19:epin (/ ttz ztop zrodlo zrodhi arm d)
  ;; Eccentric pin geometry from the CAD z-layout and its bending stress for the
  ;; 60 N rotating resultant [CALC; FEA_report_v16.md section 8 used an 18 mm arm]
  (setq ttz (c19:ttz) ztop (+ (c19:zv "rod0") C19_ROD_T 2.0)
        zrodlo (- (c19:zv "rod0") (* (1- C19_N) C19_ROD_PITCH)) zrodhi (+ (c19:zv "rod0") C19_ROD_T)
        arm (- (/ (+ zrodlo zrodhi) 2.0) (+ ttz C19_TT_T C19_INS_BOSS_H)) d (* 2.0 C19_EPIN_R))
  ;; v19: pin held by the 6061 insert (disc + boss), not by PA-CF
  (list (list "dia_mm" d) (list "length_mm" (- ztop ttz)) (list "embedment_in_Al_insert_mm" (+ C19_TT_T C19_INS_BOSS_H))
        (list "cantilever_to_pin_top_mm" (- ztop (+ ttz C19_TT_T C19_INS_BOSS_H)))
        (list "arm_to_rod_stack_centroid_mm" arm)
        (list "sigma_MPa_60N_x_18mm" (/ (* 32.0 60.0 18.0) (* pi (expt d 3))))
        (list "sigma_MPa_60N_x_cad_arm" (/ (* 32.0 60.0 arm) (* pi (expt d 3))))))

(defun c19:brg (/ cz)
  ;; main-bearing layout: centre z of each 6802, spacing, cartridge length, belt plane
  (c19:derive)
  (setq cz (c19:zcart))
  (list (list "span_mm" C19_BRG_SPAN) (list "cart_L_mm" C19_CART_L) (list "cart_drop_below_plate_mm" C19_CART_DROP)
        (list "brg_centres_z" (list (+ cz (/ C19_BRG_W 2.0)) (- (+ cz C19_CART_L) (/ C19_BRG_W 2.0))))
        (list "belt_plane_mid_z" (+ (c19:zbelt) (/ C19_PUL_H 2.0)))
        (list "eccentric_pin_mid_z" (/ (+ (c19:ttz) (+ (c19:zv "rod0") C19_ROD_T 2.0)) 2.0))))

(defun c19:set-span (mm)
  ;; change the 6802 centre spacing and rebuild at the current rotor angle
  (setq C19_BRG_SPAN (float mm))
  (c19:build *c19-theta*))

(defun c19:ecc-ranges (/ e0 out r)
  ;; Pitch range with the rods fixed at C19_ROD for e = 12..16 (item 5). Restores e.
  (setq e0 C19_ECC)
  (foreach e '(10.0 10.7 11.0 12.0 13.0 14.0 15.0 16.0)
    (setq C19_ECC e r (vl-catch-all-apply 'c19:pitch-range nil))
    (setq out (cons (cons e (if (vl-catch-all-error-p r) "no closure" r)) out)))
  (setq C19_ECC e0)
  (reverse out))

(defun c19:bridge-trial (stp / ttz ztop e px post arm hits)
  ;; R10 alternative: support the pin top with a bridge. Trial parts: a post on the
  ;; turntable rim and an arm over the pin top, built as FIXED parts, swept with
  ;; c19:check, then deleted. Returns the collision list (expected: every rod).
  (setq ttz (c19:ttz) ztop (+ (c19:zv "rod0") C19_ROD_T 2.0) e (c19:E)
        px (c19:pol (- C19_TT_R 3.0) (c19:rad C19_ECC_ANG)))
  (setq post (c19:cyl (car px) (cadr px) (+ ttz C19_TT_T) 2.0 (- (+ ztop 1.5) (+ ttz C19_TT_T))))
  (c19:add post "Bridge_Post" "AL" nil)
  (setq arm (c19:link px e 5.0 (- ztop 1.5) 3.0))
  (c19:add arm "Bridge_Arm" "AL" nil)
  (setq hits (c19:check stp))
  (c19:clear '(lambda (r) (wcmatch (cadr r) "Bridge_*")))
  hits)

(defun c19:write-mass-csv (path / f tbl dz)
  ;; same layout as cad/cyclorotor_v16_mass_breakdown.csv
  (setq dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; rtos keeps trailing zeros
  (setq tbl (c19:mass) f (open path "w"))
  (write-line "part,mass_g,count,material" f)
  (foreach r tbl
    (if (= (length r) 4)
      (write-line (strcat (car r) "," (rtos (cadr r) 2 2) "," (itoa (caddr r)) "," (cadddr r)) f)))
  (write-line "" f)
  (foreach r tbl (if (= (length r) 2) (write-line (strcat (car r) "," (rtos (cadr r) 2 1)) f)))
  (foreach p C19_PURCHASED (write-line (strcat "purchased:" (car p) "," (rtos (cadr p) 2 1) ",1,-") f))
  (close f) path)

;; --- interactive AutoCAD commands, always through (command ...) + CMDACTIVE check ---
(defun c19:cmd-clean (/ n)
  ;; cancel anything a (command ...) sequence left open; returns final CMDACTIVE
  (setq n 0)
  (while (and (> (logand (getvar "CMDACTIVE") 1) 0) (< n 5)) (command) (setq n (1+ n)))
  (getvar "CMDACTIVE"))

(defun c19:view (dir / vp)
  ;; set the model view direction through ActiveX (no -VIEW, so the UCS is untouched)
  (c19:init)
  (setq vp (vla-get-ActiveViewport *c19-doc*))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point '(0.0 0.0 0.0)))
  (vla-put-ActiveViewport *c19-doc* vp)
  (vla-ZoomExtents (vlax-get-acad-object))
  dir)

(defun c19:pngout (path / fd r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (command "_.PNGOUT" path "")
  (setq r (c19:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c19:satout (path / fd ss r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (setq ss (ssget "_X" '((8 . "C19_MODEL"))))
  (command "_.ACISOUT" ss "" path)
  (setq r (c19:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c19:stepout (path / fd cd r)
  ;; AutoCAD Mechanical 2027 with FILEDIA 0: STEPOUT asks only "STEP Filename:" and
  ;; exports the whole drawing (found 2026-11-08; feeding a selection first cancels
  ;; the translation). Keep the drawing to the model only before calling this.
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") cd (getvar "CMDDIA")) (setvar "FILEDIA" 0) (setvar "CMDDIA" 0)
  (command "_.STEPOUT" path)
  (setq r (c19:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "CMDDIA" cd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

;;; ------------------------------ COMMANDS ---------------------------------
(defun c:CY19 () (princ (strcat "\nCY19 built " (itoa (c19:build 0.0)) " solids.")) (princ))
(defun c:CY19ANGLE (/ a) (if (setq a (getreal "\nRotor angle (deg): ")) (c19:rebuild-moving (c19:rad a))) (princ))
(defun c:CY19VECTOR (/ a)
  (if (setq a (getreal (strcat "\nEccentric (thrust-vector) angle <" (rtos C19_ECC_ANG 2 1) ">: ")))
    (progn (setq C19_ECC_ANG a) (c19:build *c19-theta*)))
  (princ))
(defun c:CY19MASS () (foreach x (c19:mass) (princ "\n") (princ x)) (princ))
(defun c:CY19CSV () (princ (c19:write-mass-csv "C:/Users/athar/OneDrive/Desktop/Techfest/cad/cyclorotor_v19_mass_breakdown.csv")) (princ))
(princ "\ncyclorotor_v19.lsp loaded: CY19, CY19ANGLE, CY19VECTOR, CY19MASS, CY19CSV")
(princ)
