;;; ===========================================================================
;;; CYCLOROTOR_V16.LSP  -  CycloProp flight-module layout, carbon-fibre structure
;;; ===========================================================================
;;; Standalone AutoLISP/ActiveX model (AutoCAD 2010+, tested on AutoCAD
;;; Mechanical 2027). Units: mm. Rotor axis = world Z (span direction).
;;; Design basis: docs/research/design_recommendation.md (baseline A2) and the
;;; v15 lessons in docs/research/cad_v15_report.md.
;;;
;;; ARCHITECTURE (v16)
;;;  * Rotor cantilevered from the DRIVE end (top): two 6800 bearings in an Al
;;;    cartridge on the upper CFRP side plate; a CFRP tube shaft runs down the
;;;    rotor centre to the lower spider hub and STOPS above the pitch linkage.
;;;    (v14/v15 needed a lower support on the axis, but the rods sweep the axis
;;;    region and the spars sweep r = R, so that support could never be tied to
;;;    the frame. That is why the v14 frame columns were unconnected.)
;;;  * Mechanism end (bottom): 4 cranks (7075) on the CFRP spars, 4 CFRP rods to
;;;    one eccentric pin carried by a PA-CF gear turntable that rotates about the
;;;    rotor axis on the lower side plate -> servo-driven THRUST VECTORING.
;;;  * Frame: two 3-arm CFRP side plates joined by 3 CFRP tube standoffs outside
;;;    the blade sweep circle. Motor on the upper plate, GT2 belt to the shaft
;;;    pulley (about 3.75:1).
;;;  * Blades: NACA 0015, foam core + CFRP skin over an 8 x 6 CFRP tube spar
;;;    at 25 % chord; polymer flange bushings at both spiders.
;;;
;;; COMMANDS
;;;   CY16           build at rotor angle 0
;;;   CY16ANGLE      rebuild moving parts at a rotor angle
;;;   CY16VECTOR     set eccentric (thrust-vector) angle and rebuild
;;;   CY16MASS       print mass report
;;; Data functions (for scripts / MCP): (c16:mass) (c16:check step) (c16:pitch-range)
;;;   (c16:bbox) (c16:build theta)
;;; ===========================================================================
(vl-load-com)

;;; ------------------------------ PARAMETERS --------------------------------
(setq C16_N 4  C16_R 110.0  C16_C 70.0  C16_SPAN 250.0  C16_T 0.15  C16_PIV 0.25
      C16_NPTS 40
      ;; four-bar (validated: tools/cyclo/kinematics.py, Parsons 2005 within 0.4 deg)
      C16_CRANK 25.0  C16_ECC 14.0  C16_ECC_ANG 0.0  C16_ROD 115.08  C16_SENSE -1.0
      ;; spar / pivots
      C16_SPAR_RO 4.0  C16_SPAR_RI 3.0  C16_BUSH_RO 5.5  C16_BUSH_FL 7.0  C16_BUSH_H 8.0   ; 8 mm: bushing p*v 0.27 MPa m/s
      ;; spiders (rotating, CFRP)
      C16_SPD_T 7.0  C16_SPD_HUB 17.0  C16_SPD_ARM 6.0  C16_SPD_RIM 4.0  C16_SPD_BOSS 7.0  ; FEA 2026-11-12: sandwich 0.5/6/0.5 -> 4P margin >=13 % over 1700-2400 rpm (axial blade-translation mode)
      C16_BLADE_GAP 4.0
      ;; shaft (CFRP tube) + hubs (Al)
      C16_SHAFT_RO 7.5  C16_SHAFT_RI 6.5  C16_HUB_RO 13.5  C16_HUB_H 6.0   ; FEA 2026-11-07: 15x13 moves 1st cage mode 26 -> 51 Hz
      ;; drive end
      C16_SIDE_GAP 10.0  C16_PLATE_T 6.0  C16_CART_RO 14.5  C16_CART_L 25.0   ; plates: CFRP sandwich 0.5/5/0.5 (Rohacell core)
      C16_BRG_RO 12.0  C16_BRG_RI 7.5  C16_BRG_W 5.0   ; main bearings 6802 15x24x5
      C16_TTB_RO 9.5  C16_TTB_RI 5.0   ; turntable bearing 6800 10x19x5
      C16_PUL_R 19.1  C16_PUL_H 7.0  C16_MPUL_R 5.1  C16_MOTOR_R 23.0  C16_MOTOR_H 25.0
      C16_MOTOR_DIST 75.0  C16_MOTOR_ANG 30.0
      ;; mechanism end
      C16_CRANK_GAP 8.0  C16_CRANK_W 10.0  C16_CRANK_T 4.0
      C16_ROD_W 6.0  C16_ROD_T 3.0  C16_ROD_PITCH 5.0  C16_EYE_R 4.5
      C16_PIN_R 1.5  C16_EPIN_R 2.0
      C16_TT_T 4.0  C16_TT_R 24.0  C16_GEAR_H 3.0  C16_TT_GAP 6.0
      C16_PINION_R 6.0  C16_SERVO (list 29.0 13.0 30.0)
      ;; frame
      C16_STANDOFF_R 180.0  C16_STANDOFF_RO 3.0  C16_STANDOFF_RI 2.0
      C16_ARM_W 20.0  C16_PLATE_HUB_R 24.0  C16_STANDOFF_ANGS '(90.0 210.0 330.0))

;; Densities kg/m^3. BLADE_EFF = foam core (Rohacell-31 class) + 2-ply CFRP skin,
;; expressed over the solid NACA volume minus the spar (target about 18 g/blade).
;; MOTOR/SERVO densities are set at build time so the envelopes carry the real
;; catalogue mass (68 g MN4006-class, 21.9 g HS-5085MG-class; UNVERIFIED).
(setq C16_RHO '(("BLADE" . 145.0) ("CFRP" . 1550.0) ("AL" . 2700.0) ("AL7075" . 2810.0)
                ("STEEL" . 7850.0) ("PACF" . 1200.0) ("SANDWICH" . 300.0) ("SANDWICH_SP" . 264.0) ("POLY" . 1400.0)
                ("MOTOR" . 0.0) ("SERVO" . 0.0))
      C16_MOTOR_G 68.0  C16_SERVO_G 21.9
      C16_PURCHASED '(("ESC" 10.0) ("Wiring" 10.0) ("Fasteners_adhesive" 15.0) ("GT2_belt" 2.0)))

;;; ------------------------------ STATE ------------------------------------
(setq *c16-objs* nil *c16-theta* 0.0)

;;; ------------------------------ MATH -------------------------------------
(defun c16:rad (d) (* d (/ pi 180.0)))
(defun c16:deg (a) (* a (/ 180.0 pi)))
(defun c16:wrap (a / t2) (setq t2 (* 2.0 pi)) (while (> a pi) (setq a (- a t2))) (while (<= a (- pi)) (setq a (+ a t2))) a)
(defun c16:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun c16:pol (r a) (list (* r (cos a)) (* r (sin a))))
(defun c16:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun c16:E () (c16:pol C16_ECC (c16:rad C16_ECC_ANG)))

(defun c16:solve (p e ll d tg / wx wy wl r b dl a1 a2)
  ;; |P + d u(alpha) - E| = L, branch nearest tangent guess (same as v14/v15 solver)
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e)) wl (sqrt (+ (* wx wx) (* wy wy))))
  (setq r (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d wl)))
  (if (> (abs r) 1.0) nil
    (progn (setq b (atan wy wx) dl (c16:acos r) a1 (- b dl) a2 (+ b dl))
           (if (<= (abs (c16:wrap (- a1 tg))) (abs (c16:wrap (- a2 tg)))) a1 a2))))

(defun c16:blade-state (theta j / az p tg al)
  ;; -> (az P alpha pitch Q)
  (setq az (+ theta (/ (* 2.0 pi j) C16_N)) p (c16:pol C16_R az)
        tg (+ az (* C16_SENSE (/ pi 2.0))) al (c16:solve p (c16:E) C16_ROD C16_CRANK tg))
  (if (null al) (progn (princ "\nLinkage cannot close.") (exit)))
  (list az p al (c16:wrap (- al tg)) (c16:v+ p (c16:pol C16_CRANK al))))

;;; ------------------------------ PRIMITIVES -------------------------------
(defun c16:init ()
  (setq *c16-doc* (vla-get-ActiveDocument (vlax-get-acad-object))
        *c16-ms* (vla-get-ModelSpace *c16-doc*))
  (if (not (tblsearch "LAYER" "C16_MODEL")) (vla-Add (vla-get-Layers *c16-doc*) "C16_MODEL"))
  ;; geometry is defined in WCS: an orthographic -VIEW with UCSORTHO=1 changes the UCS
  (command "_.UCS" "_W"))
(defun c16:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))
(defun c16:cyl (x y z0 r h) (vla-AddCylinder *c16-ms* (c16:p3 x y (+ z0 (/ h 2.0))) r h))
(defun c16:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *c16-ms* (c16:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))
(defun c16:sub (a b) (vla-Boolean a 2 b) a)
(defun c16:uni (a b) (vla-Boolean a 0 b) a)
(defun c16:ring (x y z0 ro ri h) (c16:sub (c16:cyl x y z0 ro h) (c16:cyl x y (- z0 1.0) ri (+ h 2.0))))
(defun c16:xform (o tx ty ang / c s)
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float tx)) (list s c 0.0 (float ty))
                                         (list 0.0 0.0 1.0 0.0) (list 0.0 0.0 0.0 1.0)))) o)
(defun c16:prism (pts z0 h / arr i pl oa reg sol)
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts (vlax-safearray-put-element arr i (float (car p)))
                 (vlax-safearray-put-element arr (1+ i) (float (cadr p))) (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *c16-ms* arr))
  (vla-put-Normal pl (vlax-3d-point '(0.0 0.0 1.0)))
  (vla-put-Closed pl :vlax-true) (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *c16-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *c16-ms* reg (float h) 0.0))
  (vla-Delete pl) (vla-Delete reg) sol)
(defun c16:link (p1 p2 w z0 tk / ll ang s)
  ;; flat link with rounded ends, p1 -> p2 (2D points)
  (setq ll (distance p1 p2) ang (angle p1 p2))
  (setq s (c16:box 0.0 (- (/ w 2.0)) z0 ll w tk))
  (c16:uni s (c16:cyl 0.0 0.0 z0 (/ w 2.0) tk)) (c16:uni s (c16:cyl ll 0.0 z0 (/ w 2.0) tk))
  (c16:xform s (car p1) (cadr p1) ang))
(defun c16:rgb (o r g b / tc)
  (vl-catch-all-apply (function (lambda () (setq tc (vla-get-TrueColor o)) (vla-SetRGB tc r g b) (vla-put-TrueColor o tc)))))

(setq C16_COL '(("BLADE" 60 60 64) ("CFRP" 35 35 38) ("SANDWICH" 50 50 56) ("SANDWICH_SP" 50 50 56) ("AL" 190 192 198) ("AL7075" 160 170 190)
                ("STEEL" 120 124 135) ("PACF" 200 120 40) ("POLY" 230 230 210) ("MOTOR" 180 40 40) ("SERVO" 40 70 160)))
(defun c16:add (o name mat moving / c)
  (setq c (cdr (assoc mat C16_COL)))
  (if c (c16:rgb o (car c) (cadr c) (caddr c)))
  (vla-put-Layer o "C16_MODEL")
  (setq *c16-objs* (cons (list o name mat moving) *c16-objs*)) o)

(defun c16:erase-layer (/ ss)
  ;; erase every solid on C16_MODEL (also removes orphans left by reloading this file)
  (if (setq ss (ssget "_X" '((8 . "C16_MODEL")))) (command "_.ERASE" ss "")))

;;; ------------------------------ GEOMETRY ---------------------------------
(defun c16:naca (/ i b x yt up lo c tk n)
  (setq c C16_C tk C16_T n C16_NPTS i 0)
  (repeat (1+ n)
    (setq b (/ (* pi i) n) x (* 0.5 (- 1.0 (cos b)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt x)) (* -0.1260 x) (* -0.3516 x x) (* 0.2843 x x x) (* -0.1036 x x x x))))
    (setq up (cons (list (* c x) (* c yt)) up) lo (cons (list (* c x) (- (* c yt))) lo) i (1+ i)))
  ;; up/lo are consed (TE..LE): upper LE->TE, then lower TE->LE without shared ends
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun c16:z ()
  ;; z layout (mm). Lower spider top face = 0.
  (list (cons "spd_lo" (- C16_SPD_T)) (cons "blade0" C16_BLADE_GAP)
        (cons "blade1" (+ C16_BLADE_GAP C16_SPAN))
        (cons "spd_hi" (+ C16_SPAN (* 2 C16_BLADE_GAP)))
        (cons "plate_hi" (+ C16_SPAN (* 2 C16_BLADE_GAP) C16_SPD_T C16_SIDE_GAP))
        (cons "crank" (- (+ C16_SPD_T C16_CRANK_GAP C16_CRANK_T)))
        (cons "rod0" (- (+ C16_SPD_T C16_CRANK_GAP C16_CRANK_T 4.0 C16_ROD_T)))))
(defun c16:zv (k) (cdr (assoc k (c16:z))))

(defun c16:blade-solid (st / pts al p sol)
  ;; profile in local frame: x along chord (LE at 0), translated so pivot at origin,
  ;; LE pointing along +u(alpha) (direction of motion for CW rotation).
  (setq al (caddr st) p (cadr st)
        pts (mapcar '(lambda (q) (list (- (* C16_PIV C16_C) (car q)) (- (cadr q)))) (c16:naca)))
  (setq sol (c16:prism pts (c16:zv "blade0") C16_SPAN))
  (c16:sub sol (c16:cyl 0.0 0.0 (- (c16:zv "blade0") 1.0) C16_SPAR_RO (+ C16_SPAN 2.0)))
  (c16:xform sol (car p) (cadr p) al))

(defun c16:spider (z0 theta / s i p pv)
  (setq s (c16:cyl 0.0 0.0 z0 C16_SPD_HUB C16_SPD_T) i 0)
  (repeat C16_N
    (setq pv (cons (c16:pol C16_R (+ theta (/ (* 2.0 pi i) C16_N))) pv) i (1+ i)))
  (foreach p pv
    (c16:uni s (c16:link '(0.0 0.0) p C16_SPD_ARM z0 C16_SPD_T))
    (c16:uni s (c16:cyl (car p) (cadr p) z0 C16_SPD_BOSS C16_SPD_T)))
  (setq i 0)
  (repeat C16_N
    (c16:uni s (c16:link (nth i pv) (nth (rem (1+ i) C16_N) pv) C16_SPD_RIM z0 C16_SPD_T)) (setq i (1+ i)))
  (c16:sub s (c16:cyl 0.0 0.0 (- z0 1.0) (+ C16_SHAFT_RO 0.05) (+ C16_SPD_T 2.0)))
  (foreach p pv (c16:sub s (c16:cyl (car p) (cadr p) (- z0 1.0) (+ C16_BUSH_RO 0.05) (+ C16_SPD_T 2.0))))
  s)

(defun c16:build-moving (theta / j st p q zc zr e rodz z0 zl zh)
  (setq e (c16:E) zl (c16:zv "spd_lo") zh (c16:zv "spd_hi") zc (c16:zv "crank"))
  ;; spiders + hubs + shaft (rotate rigidly; rebuilt per angle for simplicity)
  (c16:add (c16:spider zl theta) "LowerSpider" "SANDWICH_SP" T)
  (c16:add (c16:spider zh theta) "UpperSpider" "SANDWICH_SP" T)
  (c16:add (c16:ring 0.0 0.0 0.0 C16_HUB_RO (+ C16_SHAFT_RO 0.05) C16_HUB_H) "LowerHub" "AL" T)
  (c16:add (c16:ring 0.0 0.0 (- zh C16_HUB_H) C16_HUB_RO (+ C16_SHAFT_RO 0.05) C16_HUB_H) "UpperHub" "AL" T)
  (setq j 0)
  (repeat C16_N
    (setq st (c16:blade-state theta j) p (cadr st) q (nth 4 st)
          rodz (- (c16:zv "rod0") (* j C16_ROD_PITCH)))
    (c16:add (c16:blade-solid st) (strcat "Blade_" (itoa (1+ j))) "BLADE" T)
    ;; spar: from crank plane to above upper spider
    (c16:add (c16:ring (car p) (cadr p) zc C16_SPAR_RO C16_SPAR_RI (- (+ zh C16_SPD_T 3.0) zc))
             (strcat "Spar_" (itoa (1+ j))) "CFRP" T)
    ;; flange bushings in both spiders
    (foreach zb (list (- zl 1.0) (- zh 1.0))
      (c16:add (c16:sub (c16:uni (c16:cyl (car p) (cadr p) zb C16_BUSH_RO C16_BUSH_H)
                                 (c16:cyl (car p) (cadr p) (- zb 1.0) C16_BUSH_FL 1.0))
                        (c16:cyl (car p) (cadr p) (- zb 3.0) (+ C16_SPAR_RO 0.05) (+ C16_BUSH_H 5.0)))
               (strcat "PivotBushing_" (itoa (1+ j))) "POLY" T))
    ;; crank (7075) clamped on spar, tip carries a pin down to this blade's rod layer
    (c16:add (c16:sub (c16:link p q C16_CRANK_W zc C16_CRANK_T)
                      (c16:cyl (car p) (cadr p) (- zc 1.0) (+ C16_SPAR_RO 0.05) (+ C16_CRANK_T 2.0)))
             (strcat "Crank_" (itoa (1+ j))) "AL7075" T)
    (c16:add (c16:cyl (car q) (cadr q) (- rodz 1.0) C16_PIN_R (- (+ zc C16_CRANK_T) (- rodz 1.0)))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
    ;; rod (CFRP strip with eyes) from crank pin to eccentric pin
    (setq z0 rodz)
    (c16:add (c16:sub (c16:sub (c16:uni (c16:link q e C16_ROD_W z0 C16_ROD_T)
                                        (c16:cyl (car e) (cadr e) z0 C16_EYE_R C16_ROD_T))
                               (c16:cyl (car q) (cadr q) (- z0 1.0) (+ C16_PIN_R 0.1) (+ C16_ROD_T 2.0)))
                      (c16:cyl (car e) (cadr e) (- z0 1.0) (+ C16_EPIN_R 0.1) (+ C16_ROD_T 2.0)))
             (strcat "Rod_" (itoa (1+ j))) "CFRP" T)
    (setq j (1+ j)))
  ;; shaft: CFRP tube from lower hub to above the pulley
  (c16:add (c16:ring 0.0 0.0 0.0 C16_SHAFT_RO C16_SHAFT_RI
                     (- (+ (c16:zv "plate_hi") C16_PLATE_T C16_CART_L 3.0 C16_PUL_H 3.0) 0.0))
           "MainShaft" "CFRP" T)
  (c16:add (c16:pulley (+ (c16:zv "plate_hi") C16_PLATE_T C16_CART_L 3.0)) "ShaftPulley_GT2_60T" "PACF" T))

(defun c16:pulley (z0 / s i a)
  ;; printed PA-CF GT2 pulley: toothed rim (as plain ring) + hub + 4 spokes
  (setq s (c16:ring 0.0 0.0 z0 C16_PUL_R (- C16_PUL_R 3.0) C16_PUL_H) i 0)
  (c16:uni s (c16:ring 0.0 0.0 z0 (+ C16_SHAFT_RO 3.0) (+ C16_SHAFT_RO 0.05) C16_PUL_H))
  (repeat 4
    (setq a (* i (/ pi 2.0)))
    (c16:uni s (c16:link (c16:pol (+ C16_SHAFT_RO 2.0) a) (c16:pol (- C16_PUL_R 2.0) a) 4.0
                         (+ z0 (/ (- C16_PUL_H 2.0) 2.0)) 2.0))
    (setq i (1+ i)))
  s)

(defun c16:side-plate (z0 extra / s ang p)
  (setq s (c16:cyl 0.0 0.0 z0 C16_PLATE_HUB_R C16_PLATE_T))
  (foreach a (append C16_STANDOFF_ANGS extra)
    (setq p (c16:pol (if (member a extra) C16_MOTOR_DIST C16_STANDOFF_R) (c16:rad a)))
    (c16:uni s (c16:link '(0.0 0.0) p C16_ARM_W z0 C16_PLATE_T))
    (c16:uni s (c16:cyl (car p) (cadr p) z0 (if (member a extra) (+ C16_MOTOR_R 2.0) 7.0) C16_PLATE_T)))
  s)

(defun c16:build-fixed (/ e zp zlo tz sz ttz pz vb sx mz cz s v)
  (setq e (c16:E) zp (c16:zv "plate_hi")
        ttz (- (c16:zv "rod0") (* (1- C16_N) C16_ROD_PITCH) C16_TT_GAP C16_TT_T)   ; turntable bottom
        zlo (- ttz C16_BRG_W C16_PLATE_T))                                           ; lower plate bottom
  ;; upper side plate (with motor pad), bearing cartridge, two 6800 bearings
  (setq s (c16:side-plate zp (list C16_MOTOR_ANG)))
  (c16:sub s (c16:cyl 0.0 0.0 (- zp 1.0) (+ C16_SHAFT_RO 1.0) (+ C16_PLATE_T 2.0)))
  (c16:add s "UpperSidePlate" "SANDWICH" nil)
  (setq cz (+ zp C16_PLATE_T))
  (c16:add (c16:ring 0.0 0.0 cz C16_CART_RO C16_BRG_RO C16_CART_L) "BearingCartridge" "AL" nil)
  (foreach bz (list cz (- (+ cz C16_CART_L) C16_BRG_W))
    (c16:add (c16:ring 0.0 0.0 bz C16_BRG_RO (+ C16_BRG_RI 0.0) C16_BRG_W) "MainBearing_6802" "STEEL" nil))
  ;; motor + pulley
  (setq mz (c16:pol C16_MOTOR_DIST (c16:rad C16_MOTOR_ANG)))
  (c16:add (c16:cyl (car mz) (cadr mz) cz C16_MOTOR_R C16_MOTOR_H) "Motor_MN4006_class" "MOTOR" nil)
  (c16:add (c16:cyl (car mz) (cadr mz) (+ cz C16_CART_L 3.0) C16_MPUL_R C16_PUL_H) "MotorPulley_GT2_16T" "AL" nil)
  ;; lower side plate, turntable spigot, turntable bearing, gear turntable with eccentric pin
  (setq s (c16:side-plate zlo nil))
  (c16:add s "LowerSidePlate" "SANDWICH" nil)
  (c16:add (c16:cyl 0.0 0.0 zlo C16_TTB_RI (+ C16_PLATE_T C16_BRG_W C16_TT_T)) "TurntableSpigot" "AL" nil)
  (c16:add (c16:ring 0.0 0.0 (+ zlo C16_PLATE_T) C16_TTB_RO C16_TTB_RI C16_BRG_W) "TurntableBearing_6800" "STEEL" nil)
  (setq s (c16:cyl 0.0 0.0 ttz (+ C16_TT_R C16_GEAR_H) C16_TT_T))
  (c16:sub s (c16:cyl 0.0 0.0 (- ttz 1.0) (+ C16_TTB_RI 0.3) (+ C16_TT_T 2.0)))
  (c16:add s "VectorTurntable_Gear" "PACF" nil)
  (c16:add (c16:cyl (car e) (cadr e) ttz C16_EPIN_R (- (+ (c16:zv "rod0") C16_ROD_T 2.0) ttz))
           "EccentricPin" "STEEL" nil)
  ;; servo below the lower plate, pinion meshing with the turntable rim
  (setq sx (+ C16_TT_R C16_GEAR_H C16_PINION_R) v C16_SERVO)
  (c16:add (c16:box (- sx (/ (car v) 2.0)) (- (/ (cadr v) 2.0)) (- zlo (caddr v)) (car v) (cadr v) (caddr v))
           "VectorServo_HS5085MG_class" "SERVO" nil)
  (c16:add (c16:cyl sx 0.0 ttz C16_PINION_R C16_TT_T) "ServoPinion" "PACF" nil)
  (c16:add (c16:cyl sx 0.0 zlo 1.5 (- ttz zlo)) "ServoOutputShaft" "STEEL" nil)
  ;; standoffs
  (foreach a C16_STANDOFF_ANGS
    (setq v (c16:pol C16_STANDOFF_R (c16:rad a)))
    (c16:add (c16:ring (car v) (cadr v) zlo C16_STANDOFF_RO C16_STANDOFF_RI (- (+ zp C16_PLATE_T) zlo))
             (strcat "Standoff_" (itoa (fix a))) "CFRP" nil)))

(defun c16:clear (pred / keep)
  (foreach r *c16-objs*
    (if (apply pred (list r))
      (vl-catch-all-apply 'vla-Delete (list (car r)))
      (setq keep (cons r keep))))
  (setq *c16-objs* (reverse keep)))

(defun c16:set-material-densities (/ mv sv)
  (foreach r *c16-objs*
    (cond ((= (caddr r) "MOTOR") (setq mv (+ (if mv mv 0.0) (vla-get-Volume (car r)))))
          ((= (caddr r) "SERVO") (setq sv (+ (if sv sv 0.0) (vla-get-Volume (car r)))))))
  (setq C16_RHO (subst (cons "MOTOR" (/ (* C16_MOTOR_G 1e6) mv)) (assoc "MOTOR" C16_RHO) C16_RHO)
        C16_RHO (subst (cons "SERVO" (/ (* C16_SERVO_G 1e6) sv)) (assoc "SERVO" C16_RHO) C16_RHO)))

(defun c16:build (theta)
  (c16:init)
  (setq *c16-objs* nil)
  (c16:erase-layer)
  (c16:build-fixed)
  (c16:build-moving theta)
  (c16:set-material-densities)
  (setq *c16-theta* theta)
  (length *c16-objs*))

(defun c16:rebuild-moving (theta)
  (c16:clear '(lambda (r) (cadddr r)))
  (c16:build-moving theta)
  (setq *c16-theta* theta))

;;; ------------------------------ CHECKS -----------------------------------
(defun c16:bb (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun c16:bbo (a b / ba bb)
  (setq ba (c16:bb a) bb (c16:bb b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun c16:hit (a b / h res)
  (if (not (c16:bbo a b)) nil
    (progn (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'h)))
           (if (vl-catch-all-error-p res) T
             (progn (if (= (type h) 'VARIANT) (setq h (vlax-variant-value h)))
                    (or (equal h :vlax-true) (equal h -1) (eq h T)))))))

(defun c16:allowed (n1 n2)
  ;; intended contacts / fits (modelled with clearance, but listed for safety)
  (or (and (wcmatch n1 "Rod_*") (wcmatch n2 "EccentricPin")) (and (wcmatch n2 "Rod_*") (wcmatch n1 "EccentricPin"))
      (and (= n1 "MainShaft") (wcmatch n2 "MainBearing_*,BearingCartridge"))))   ; press fit on 10 mm shaft

(defun c16:check (stp / ang hits mv fx i j a b th0)
  ;; sweep rotor angle; all moving x fixed pairs + moving x moving pairs of different blades
  (setq th0 *c16-theta* ang 0.0)
  (while (< ang 360.0)
    (c16:rebuild-moving (c16:rad ang))
    (setq mv nil fx nil)
    (foreach r *c16-objs* (if (cadddr r) (setq mv (cons r mv)) (setq fx (cons r fx))))
    (foreach a mv
      (foreach b fx
        (if (and (not (c16:allowed (cadr a) (cadr b))) (c16:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))))
    (setq i 0)
    (while (< i (length mv))
      (setq j (1+ i))
      (while (< j (length mv))
        (setq a (nth i mv) b (nth j mv))
        (if (and (not (= (substr (cadr a) (strlen (cadr a))) (substr (cadr b) (strlen (cadr b)))))
                 (wcmatch (cadr a) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*")
                 (wcmatch (cadr b) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*")
                 (c16:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))
        (setq j (1+ j)))
      (setq i (1+ i)))
    (setq ang (+ ang stp)))
  (c16:rebuild-moving th0)
  (reverse hits))

(defun c16:pitch-range (/ k mn mx p)
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360 (setq p (c16:deg (cadddr (c16:blade-state (c16:rad k) 0))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun c16:mass (/ tbl m key hit tot rot pur)
  (setq tot 0.0 rot 0.0)
  (foreach r *c16-objs*
    (setq m (* (vla-get-Volume (car r)) (cdr (assoc (caddr r) C16_RHO)) 1e-6)
          key (if (wcmatch (cadr r) "*_#") (substr (cadr r) 1 (- (strlen (cadr r)) 2)) (cadr r))
          tot (+ tot m))
    (if (cadddr r) (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (caddr r)) hit tbl))
      (setq tbl (cons (list key m 1 (caddr r)) tbl))))
  (setq pur (apply '+ (mapcar 'cadr C16_PURCHASED)))
  (append (mapcar '(lambda (x) (list (car x) (atof (rtos (cadr x) 2 2)) (caddr x) (cadddr x)))
                  (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
          (list (list "GEOMETRIC_g" (atof (rtos tot 2 1))) (list "PURCHASED_g" pur)
                (list "MODULE_TOTAL_g" (atof (rtos (+ tot pur) 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun c16:bbox (/ mn mx b)
  (foreach r *c16-objs* (setq b (c16:bb (car r)) mn (if mn (mapcar 'min mn (car b)) (car b)) mx (if mx (mapcar 'max mx (cadr b)) (cadr b))))
  (list mn mx (mapcar '- mx mn)))

;;; ------------------------------ COMMANDS ---------------------------------
(defun c:CY16 () (princ (strcat "\nCY16 built " (itoa (c16:build 0.0)) " solids.")) (princ))
(defun c:CY16ANGLE (/ a) (if (setq a (getreal "\nRotor angle (deg): ")) (c16:rebuild-moving (c16:rad a))) (princ))
(defun c:CY16VECTOR (/ a)
  (if (setq a (getreal (strcat "\nEccentric (thrust-vector) angle <" (rtos C16_ECC_ANG 2 1) ">: ")))
    (progn (setq C16_ECC_ANG a) (c16:build *c16-theta*)))
  (princ))
(defun c:CY16MASS () (foreach x (c16:mass) (princ "\n") (princ x)) (princ))
(princ "\ncyclorotor_v16.lsp loaded: CY16, CY16ANGLE, CY16VECTOR, CY16MASS")
(princ)
