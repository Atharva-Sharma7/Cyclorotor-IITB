;;; ===========================================================================
;;; CYCLOROTOR_V17.LSP  -  CycloProp flight-module layout, carbon-fibre structure
;;; v17 = correction pass on v16 (2026-11-07): see docs/research/cad_v17_report.md.
;;; Geometry is v16 except: eccentric pin dia 4 -> 5 (risk R10) and the GT2 pulley
;;; radii now derive from tooth counts. v16 bug fixed: C17_CART_RO / C17_CART_L were
;;; only defined inside a comment, so (c17:build) failed in a fresh session.
;;; ===========================================================================
;;; Standalone AutoLISP/ActiveX model (AutoCAD 2010+, tested on AutoCAD
;;; Mechanical 2027). Units: mm. Rotor axis = world Z (span direction).
;;; Design basis: docs/research/design_recommendation.md (baseline A2) and the
;;; v15 lessons in docs/research/cad_v15_report.md.
;;;
;;; ARCHITECTURE (v17, unchanged from v16)
;;;  * Rotor cantilevered from the DRIVE end (top): two 6802 bearings (15x24x5) in an Al
;;;    cartridge on the upper CFRP side plate; a 15x13 CFRP tube shaft runs down the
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
;;;   CY17           build at rotor angle 0
;;;   CY17ANGLE      rebuild moving parts at a rotor angle
;;;   CY17VECTOR     set eccentric (thrust-vector) angle and rebuild
;;;   CY17MASS       print mass report
;;;   CY17CSV        write cad/cyclorotor_v17_mass_breakdown.csv
;;; Data functions (for scripts / MCP): (c17:mass) (c17:check step) (c17:pitch-range)
;;;   (c17:bbox) (c17:build theta)
;;; v17 additions: (c17:param-check) nil-parameter audit, (c17:belt), (c17:eye-check f),
;;;   (c17:epin), (c17:ecc-ranges), (c17:bridge-trial step), (c17:write-mass-csv path),
;;;   (c17:view dir), (c17:pngout path), (c17:stepout path), (c17:satout path)
;;; ===========================================================================
(vl-load-com)

;;; ------------------------------ PARAMETERS --------------------------------
(setq C17_N 4  C17_R 110.0  C17_C 70.0  C17_SPAN 250.0  C17_T 0.15  C17_PIV 0.25
      C17_NPTS 40
      ;; four-bar (validated: tools/cyclo/kinematics.py, Parsons 2005 within 0.4 deg)
      C17_CRANK 25.0  C17_ECC 14.0  C17_ECC_ANG 0.0  C17_ROD 115.08  C17_SENSE -1.0
      ;; spar / pivots
      C17_SPAR_RO 4.0  C17_SPAR_RI 3.0  C17_BUSH_RO 5.5  C17_BUSH_FL 7.0  C17_BUSH_H 8.0   ; 8 mm: bushing p*v 0.27 MPa m/s
      ;; spiders (rotating, CFRP)
      C17_SPD_T 5.0  C17_SPD_HUB 17.0  C17_SPD_ARM 6.0  C17_SPD_RIM 4.0  C17_SPD_BOSS 7.0  ; FEA: sandwich 0.5/4/0.5 (Campbell: 1P/4P margins); ~50 N CF/boss
      C17_BLADE_GAP 4.0
      ;; shaft (CFRP tube) + hubs (Al)
      C17_SHAFT_RO 7.5  C17_SHAFT_RI 6.5  C17_HUB_RO 13.5  C17_HUB_H 6.0   ; FEA 2026-11-07: 15x13 moves 1st cage mode 26 -> 51 Hz
      ;; drive end
      C17_SIDE_GAP 10.0  C17_PLATE_T 6.0   ; FEA: CFRP sandwich 0.5/5/0.5 (Rohacell core)
      C17_CART_RO 14.5  C17_CART_L 25.0   ; Al cartridge for the 6802 pair (OD 29), 25 long. v17: moved out of the comment above
      C17_BRG_RO 12.0  C17_BRG_RI 7.5  C17_BRG_W 5.0   ; main bearings 6802 15x24x5
      C17_TTB_RO 9.5  C17_TTB_RI 5.0   ; turntable bearing 6800 10x19x5
      C17_PUL_TEETH 60  C17_MPUL_TEETH 16  C17_BELT_PITCH 2.0   ; GT2 60T/16T = 3.75:1 as v16; motor NOT selected (risk R2)
      C17_PUL_R (/ (* C17_PUL_TEETH C17_BELT_PITCH) (* 2.0 pi))      ; 19.099 (v16 hard-coded 19.1)
      C17_MPUL_R (/ (* C17_MPUL_TEETH C17_BELT_PITCH) (* 2.0 pi))    ; 5.093 (v16 hard-coded 5.1)
      C17_PUL_H 7.0  C17_MOTOR_R 23.0  C17_MOTOR_H 25.0
      C17_MOTOR_DIST 75.0  C17_MOTOR_ANG 30.0
      ;; mechanism end
      C17_CRANK_GAP 8.0  C17_CRANK_W 10.0  C17_CRANK_T 4.0
      C17_ROD_W 6.0  C17_ROD_T 3.0  C17_ROD_PITCH 5.0  C17_EYE_R 4.5
      C17_PIN_R 1.5  C17_EPIN_R 2.5   ; eccentric pin dia 5 (v16: 4). R10: 172 -> 88 MPa fully reversed [CALC]. Hardened dowel
      C17_TT_T 4.0  C17_TT_R 24.0  C17_GEAR_H 3.0  C17_TT_GAP 6.0
      C17_PINION_R 6.0  C17_SERVO (list 29.0 13.0 30.0)
      ;; frame
      C17_STANDOFF_R 180.0  C17_STANDOFF_RO 3.0  C17_STANDOFF_RI 2.0
      C17_ARM_W 20.0  C17_PLATE_HUB_R 24.0  C17_STANDOFF_ANGS '(90.0 210.0 330.0))

;; Densities kg/m^3. BLADE_EFF = foam core (Rohacell-31 class) + 2-ply CFRP skin,
;; expressed over the solid NACA volume minus the spar (target about 18 g/blade).
;; MOTOR/SERVO densities are set at build time so the envelopes carry the real
;; catalogue mass (68 g MN4006-class, 21.9 g HS-5085MG-class; UNVERIFIED).
(setq C17_RHO '(("BLADE" . 145.0) ("CFRP" . 1550.0) ("AL" . 2700.0) ("AL7075" . 2810.0)
                ("STEEL" . 7850.0) ("PACF" . 1200.0) ("SANDWICH" . 300.0) ("SANDWICH_SP" . 350.0) ("POLY" . 1400.0)
                ("MOTOR" . 0.0) ("SERVO" . 0.0))
      C17_MOTOR_G 68.0  C17_SERVO_G 21.9
      C17_PURCHASED '(("ESC" 10.0) ("Wiring" 10.0) ("Fasteners_adhesive" 15.0) ("GT2_belt" 2.0)))

;;; ------------------------------ STATE ------------------------------------
(setq *c17-objs* nil *c17-theta* 0.0)

;;; ------------------------------ MATH -------------------------------------
(defun c17:rad (d) (* d (/ pi 180.0)))
(defun c17:deg (a) (* a (/ 180.0 pi)))
(defun c17:wrap (a / t2) (setq t2 (* 2.0 pi)) (while (> a pi) (setq a (- a t2))) (while (<= a (- pi)) (setq a (+ a t2))) a)
(defun c17:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun c17:pol (r a) (list (* r (cos a)) (* r (sin a))))
(defun c17:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun c17:E () (c17:pol C17_ECC (c17:rad C17_ECC_ANG)))

(defun c17:solve (p e ll d tg / wx wy wl r b dl a1 a2)
  ;; |P + d u(alpha) - E| = L, branch nearest tangent guess (same as v14/v15 solver)
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e)) wl (sqrt (+ (* wx wx) (* wy wy))))
  (setq r (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d wl)))
  (if (> (abs r) 1.0) nil
    (progn (setq b (atan wy wx) dl (c17:acos r) a1 (- b dl) a2 (+ b dl))
           (if (<= (abs (c17:wrap (- a1 tg))) (abs (c17:wrap (- a2 tg)))) a1 a2))))

(defun c17:blade-state (theta j / az p tg al)
  ;; -> (az P alpha pitch Q)
  (setq az (+ theta (/ (* 2.0 pi j) C17_N)) p (c17:pol C17_R az)
        tg (+ az (* C17_SENSE (/ pi 2.0))) al (c17:solve p (c17:E) C17_ROD C17_CRANK tg))
  (if (null al) (progn (princ "\nLinkage cannot close.") (exit)))
  (list az p al (c17:wrap (- al tg)) (c17:v+ p (c17:pol C17_CRANK al))))

;;; ------------------------------ PRIMITIVES -------------------------------
(defun c17:init ()
  (setq *c17-doc* (vla-get-ActiveDocument (vlax-get-acad-object))
        *c17-ms* (vla-get-ModelSpace *c17-doc*))
  (if (not (tblsearch "LAYER" "C17_MODEL")) (vla-Add (vla-get-Layers *c17-doc*) "C17_MODEL"))
  ;; geometry is defined in WCS: an orthographic -VIEW with UCSORTHO=1 changes the UCS
  (command "_.UCS" "_W"))
(defun c17:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))
(defun c17:cyl (x y z0 r h) (vla-AddCylinder *c17-ms* (c17:p3 x y (+ z0 (/ h 2.0))) r h))
(defun c17:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *c17-ms* (c17:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))
(defun c17:sub (a b) (vla-Boolean a 2 b) a)
(defun c17:uni (a b) (vla-Boolean a 0 b) a)
(defun c17:ring (x y z0 ro ri h) (c17:sub (c17:cyl x y z0 ro h) (c17:cyl x y (- z0 1.0) ri (+ h 2.0))))
(defun c17:xform (o tx ty ang / c s)
  (setq c (cos ang) s (sin ang))
  (vla-TransformBy o (vlax-tmatrix (list (list c (- s) 0.0 (float tx)) (list s c 0.0 (float ty))
                                         (list 0.0 0.0 1.0 0.0) (list 0.0 0.0 0.0 1.0)))) o)
(defun c17:prism (pts z0 h / arr i pl oa reg sol)
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts (vlax-safearray-put-element arr i (float (car p)))
                 (vlax-safearray-put-element arr (1+ i) (float (cadr p))) (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *c17-ms* arr))
  (vla-put-Normal pl (vlax-3d-point '(0.0 0.0 1.0)))
  (vla-put-Closed pl :vlax-true) (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *c17-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *c17-ms* reg (float h) 0.0))
  (vla-Delete pl) (vla-Delete reg) sol)
(defun c17:link (p1 p2 w z0 tk / ll ang s)
  ;; flat link with rounded ends, p1 -> p2 (2D points)
  (setq ll (distance p1 p2) ang (angle p1 p2))
  (setq s (c17:box 0.0 (- (/ w 2.0)) z0 ll w tk))
  (c17:uni s (c17:cyl 0.0 0.0 z0 (/ w 2.0) tk)) (c17:uni s (c17:cyl ll 0.0 z0 (/ w 2.0) tk))
  (c17:xform s (car p1) (cadr p1) ang))
(defun c17:rgb (o r g b / tc)
  (vl-catch-all-apply (function (lambda () (setq tc (vla-get-TrueColor o)) (vla-SetRGB tc r g b) (vla-put-TrueColor o tc)))))

(setq C17_COL '(("BLADE" 60 60 64) ("CFRP" 35 35 38) ("SANDWICH" 50 50 56) ("SANDWICH_SP" 50 50 56) ("AL" 190 192 198) ("AL7075" 160 170 190)
                ("STEEL" 120 124 135) ("PACF" 200 120 40) ("POLY" 230 230 210) ("MOTOR" 180 40 40) ("SERVO" 40 70 160)))
(defun c17:add (o name mat moving / c)
  (setq c (cdr (assoc mat C17_COL)))
  (if c (c17:rgb o (car c) (cadr c) (caddr c)))
  (vla-put-Layer o "C17_MODEL")
  (setq *c17-objs* (cons (list o name mat moving) *c17-objs*)) o)

(defun c17:erase-layer (/ ss)
  ;; erase every solid on C17_MODEL (also removes orphans left by reloading this file)
  (if (setq ss (ssget "_X" '((8 . "C17_MODEL")))) (command "_.ERASE" ss "")))

;;; ------------------------------ GEOMETRY ---------------------------------
(defun c17:naca (/ i b x yt up lo c tk n)
  (setq c C17_C tk C17_T n C17_NPTS i 0)
  (repeat (1+ n)
    (setq b (/ (* pi i) n) x (* 0.5 (- 1.0 (cos b)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt x)) (* -0.1260 x) (* -0.3516 x x) (* 0.2843 x x x) (* -0.1036 x x x x))))
    (setq up (cons (list (* c x) (* c yt)) up) lo (cons (list (* c x) (- (* c yt))) lo) i (1+ i)))
  ;; up/lo are consed (TE..LE): upper LE->TE, then lower TE->LE without shared ends
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun c17:z ()
  ;; z layout (mm). Lower spider top face = 0.
  (list (cons "spd_lo" (- C17_SPD_T)) (cons "blade0" C17_BLADE_GAP)
        (cons "blade1" (+ C17_BLADE_GAP C17_SPAN))
        (cons "spd_hi" (+ C17_SPAN (* 2 C17_BLADE_GAP)))
        (cons "plate_hi" (+ C17_SPAN (* 2 C17_BLADE_GAP) C17_SPD_T C17_SIDE_GAP))
        (cons "crank" (- (+ C17_SPD_T C17_CRANK_GAP C17_CRANK_T)))
        (cons "rod0" (- (+ C17_SPD_T C17_CRANK_GAP C17_CRANK_T 4.0 C17_ROD_T)))))
(defun c17:zv (k) (cdr (assoc k (c17:z))))

(defun c17:blade-solid (st / pts al p sol)
  ;; profile in local frame: x along chord (LE at 0), translated so pivot at origin,
  ;; LE pointing along +u(alpha) (direction of motion for CW rotation).
  (setq al (caddr st) p (cadr st)
        pts (mapcar '(lambda (q) (list (- (* C17_PIV C17_C) (car q)) (- (cadr q)))) (c17:naca)))
  (setq sol (c17:prism pts (c17:zv "blade0") C17_SPAN))
  (c17:sub sol (c17:cyl 0.0 0.0 (- (c17:zv "blade0") 1.0) C17_SPAR_RO (+ C17_SPAN 2.0)))
  (c17:xform sol (car p) (cadr p) al))

(defun c17:spider (z0 theta / s i p pv)
  (setq s (c17:cyl 0.0 0.0 z0 C17_SPD_HUB C17_SPD_T) i 0)
  (repeat C17_N
    (setq pv (cons (c17:pol C17_R (+ theta (/ (* 2.0 pi i) C17_N))) pv) i (1+ i)))
  (foreach p pv
    (c17:uni s (c17:link '(0.0 0.0) p C17_SPD_ARM z0 C17_SPD_T))
    (c17:uni s (c17:cyl (car p) (cadr p) z0 C17_SPD_BOSS C17_SPD_T)))
  (setq i 0)
  (repeat C17_N
    (c17:uni s (c17:link (nth i pv) (nth (rem (1+ i) C17_N) pv) C17_SPD_RIM z0 C17_SPD_T)) (setq i (1+ i)))
  (c17:sub s (c17:cyl 0.0 0.0 (- z0 1.0) (+ C17_SHAFT_RO 0.05) (+ C17_SPD_T 2.0)))
  (foreach p pv (c17:sub s (c17:cyl (car p) (cadr p) (- z0 1.0) (+ C17_BUSH_RO 0.05) (+ C17_SPD_T 2.0))))
  s)

(defun c17:build-moving (theta / j st p q zc zr e rodz z0 zl zh)
  (setq e (c17:E) zl (c17:zv "spd_lo") zh (c17:zv "spd_hi") zc (c17:zv "crank"))
  ;; spiders + hubs + shaft (rotate rigidly; rebuilt per angle for simplicity)
  (c17:add (c17:spider zl theta) "LowerSpider" "SANDWICH_SP" T)
  (c17:add (c17:spider zh theta) "UpperSpider" "SANDWICH_SP" T)
  (c17:add (c17:ring 0.0 0.0 0.0 C17_HUB_RO (+ C17_SHAFT_RO 0.05) C17_HUB_H) "LowerHub" "AL" T)
  (c17:add (c17:ring 0.0 0.0 (- zh C17_HUB_H) C17_HUB_RO (+ C17_SHAFT_RO 0.05) C17_HUB_H) "UpperHub" "AL" T)
  (setq j 0)
  (repeat C17_N
    (setq st (c17:blade-state theta j) p (cadr st) q (nth 4 st)
          rodz (- (c17:zv "rod0") (* j C17_ROD_PITCH)))
    (c17:add (c17:blade-solid st) (strcat "Blade_" (itoa (1+ j))) "BLADE" T)
    ;; spar: from crank plane to above upper spider
    (c17:add (c17:ring (car p) (cadr p) zc C17_SPAR_RO C17_SPAR_RI (- (+ zh C17_SPD_T 3.0) zc))
             (strcat "Spar_" (itoa (1+ j))) "CFRP" T)
    ;; flange bushings in both spiders
    (foreach zb (list (- zl 1.0) (- zh 1.0))
      (c17:add (c17:sub (c17:uni (c17:cyl (car p) (cadr p) zb C17_BUSH_RO C17_BUSH_H)
                                 (c17:cyl (car p) (cadr p) (- zb 1.0) C17_BUSH_FL 1.0))
                        (c17:cyl (car p) (cadr p) (- zb 3.0) (+ C17_SPAR_RO 0.05) (+ C17_BUSH_H 5.0)))
               (strcat "PivotBushing_" (itoa (1+ j))) "POLY" T))
    ;; crank (7075) clamped on spar, tip carries a pin down to this blade's rod layer
    (c17:add (c17:sub (c17:link p q C17_CRANK_W zc C17_CRANK_T)
                      (c17:cyl (car p) (cadr p) (- zc 1.0) (+ C17_SPAR_RO 0.05) (+ C17_CRANK_T 2.0)))
             (strcat "Crank_" (itoa (1+ j))) "AL7075" T)
    (c17:add (c17:cyl (car q) (cadr q) (- rodz 1.0) C17_PIN_R (- (+ zc C17_CRANK_T) (- rodz 1.0)))
             (strcat "CrankPin_" (itoa (1+ j))) "STEEL" T)
    ;; rod (CFRP strip with eyes) from crank pin to eccentric pin
    (setq z0 rodz)
    (c17:add (c17:sub (c17:sub (c17:uni (c17:link q e C17_ROD_W z0 C17_ROD_T)
                                        (c17:cyl (car e) (cadr e) z0 C17_EYE_R C17_ROD_T))
                               (c17:cyl (car q) (cadr q) (- z0 1.0) (+ C17_PIN_R 0.1) (+ C17_ROD_T 2.0)))
                      (c17:cyl (car e) (cadr e) (- z0 1.0) (+ C17_EPIN_R 0.1) (+ C17_ROD_T 2.0)))
             (strcat "Rod_" (itoa (1+ j))) "CFRP" T)
    (setq j (1+ j)))
  ;; shaft: CFRP tube from lower hub to above the pulley
  (c17:add (c17:ring 0.0 0.0 0.0 C17_SHAFT_RO C17_SHAFT_RI
                     (- (+ (c17:zv "plate_hi") C17_PLATE_T C17_CART_L 3.0 C17_PUL_H 3.0) 0.0))
           "MainShaft" "CFRP" T)
  (c17:add (c17:pulley (+ (c17:zv "plate_hi") C17_PLATE_T C17_CART_L 3.0)) (strcat "ShaftPulley_GT2_" (itoa C17_PUL_TEETH) "T") "PACF" T))

(defun c17:pulley (z0 / s i a)
  ;; printed PA-CF GT2 pulley: toothed rim (as plain ring) + hub + 4 spokes
  (setq s (c17:ring 0.0 0.0 z0 C17_PUL_R (- C17_PUL_R 3.0) C17_PUL_H) i 0)
  (c17:uni s (c17:ring 0.0 0.0 z0 (+ C17_SHAFT_RO 3.0) (+ C17_SHAFT_RO 0.05) C17_PUL_H))
  (repeat 4
    (setq a (* i (/ pi 2.0)))
    (c17:uni s (c17:link (c17:pol (+ C17_SHAFT_RO 2.0) a) (c17:pol (- C17_PUL_R 2.0) a) 4.0
                         (+ z0 (/ (- C17_PUL_H 2.0) 2.0)) 2.0))
    (setq i (1+ i)))
  s)

(defun c17:side-plate (z0 extra / s ang p)
  (setq s (c17:cyl 0.0 0.0 z0 C17_PLATE_HUB_R C17_PLATE_T))
  (foreach a (append C17_STANDOFF_ANGS extra)
    (setq p (c17:pol (if (member a extra) C17_MOTOR_DIST C17_STANDOFF_R) (c17:rad a)))
    (c17:uni s (c17:link '(0.0 0.0) p C17_ARM_W z0 C17_PLATE_T))
    (c17:uni s (c17:cyl (car p) (cadr p) z0 (if (member a extra) (+ C17_MOTOR_R 2.0) 7.0) C17_PLATE_T)))
  s)

(defun c17:build-fixed (/ e zp zlo tz sz ttz pz vb sx mz cz s v)
  (setq e (c17:E) zp (c17:zv "plate_hi")
        ttz (- (c17:zv "rod0") (* (1- C17_N) C17_ROD_PITCH) C17_TT_GAP C17_TT_T)   ; turntable bottom
        zlo (- ttz C17_BRG_W C17_PLATE_T))                                           ; lower plate bottom
  ;; upper side plate (with motor pad), bearing cartridge, two 6802 bearings (15x24x5)
  (setq s (c17:side-plate zp (list C17_MOTOR_ANG)))
  (c17:sub s (c17:cyl 0.0 0.0 (- zp 1.0) (+ C17_SHAFT_RO 1.0) (+ C17_PLATE_T 2.0)))
  (c17:add s "UpperSidePlate" "SANDWICH" nil)
  (setq cz (+ zp C17_PLATE_T))
  (c17:add (c17:ring 0.0 0.0 cz C17_CART_RO C17_BRG_RO C17_CART_L) "BearingCartridge" "AL" nil)
  (foreach bz (list cz (- (+ cz C17_CART_L) C17_BRG_W))
    (c17:add (c17:ring 0.0 0.0 bz C17_BRG_RO (+ C17_BRG_RI 0.0) C17_BRG_W) "MainBearing_6802" "STEEL" nil))
  ;; motor + pulley
  (setq mz (c17:pol C17_MOTOR_DIST (c17:rad C17_MOTOR_ANG)))
  (c17:add (c17:cyl (car mz) (cadr mz) cz C17_MOTOR_R C17_MOTOR_H) "Motor_MN4006_class" "MOTOR" nil)
  (c17:add (c17:cyl (car mz) (cadr mz) (+ cz C17_CART_L 3.0) C17_MPUL_R C17_PUL_H) (strcat "MotorPulley_GT2_" (itoa C17_MPUL_TEETH) "T") "AL" nil)
  ;; lower side plate, turntable spigot, turntable bearing, gear turntable with eccentric pin
  (setq s (c17:side-plate zlo nil))
  (c17:add s "LowerSidePlate" "SANDWICH" nil)
  (c17:add (c17:cyl 0.0 0.0 zlo C17_TTB_RI (+ C17_PLATE_T C17_BRG_W C17_TT_T)) "TurntableSpigot" "AL" nil)
  (c17:add (c17:ring 0.0 0.0 (+ zlo C17_PLATE_T) C17_TTB_RO C17_TTB_RI C17_BRG_W) "TurntableBearing_6800" "STEEL" nil)
  (setq s (c17:cyl 0.0 0.0 ttz (+ C17_TT_R C17_GEAR_H) C17_TT_T))
  (c17:sub s (c17:cyl 0.0 0.0 (- ttz 1.0) (+ C17_TTB_RI 0.3) (+ C17_TT_T 2.0)))
  (c17:add s "VectorTurntable_Gear" "PACF" nil)
  (c17:add (c17:cyl (car e) (cadr e) ttz C17_EPIN_R (- (+ (c17:zv "rod0") C17_ROD_T 2.0) ttz))
           "EccentricPin" "STEEL" nil)
  ;; servo below the lower plate, pinion meshing with the turntable rim
  (setq sx (+ C17_TT_R C17_GEAR_H C17_PINION_R) v C17_SERVO)
  (c17:add (c17:box (- sx (/ (car v) 2.0)) (- (/ (cadr v) 2.0)) (- zlo (caddr v)) (car v) (cadr v) (caddr v))
           "VectorServo_HS5085MG_class" "SERVO" nil)
  (c17:add (c17:cyl sx 0.0 ttz C17_PINION_R C17_TT_T) "ServoPinion" "PACF" nil)
  (c17:add (c17:cyl sx 0.0 zlo 1.5 (- ttz zlo)) "ServoOutputShaft" "STEEL" nil)
  ;; standoffs
  (foreach a C17_STANDOFF_ANGS
    (setq v (c17:pol C17_STANDOFF_R (c17:rad a)))
    (c17:add (c17:ring (car v) (cadr v) zlo C17_STANDOFF_RO C17_STANDOFF_RI (- (+ zp C17_PLATE_T) zlo))
             (strcat "Standoff_" (itoa (fix a))) "CFRP" nil)))

(defun c17:clear (pred / keep)
  (foreach r *c17-objs*
    (if (apply pred (list r))
      (vl-catch-all-apply 'vla-Delete (list (car r)))
      (setq keep (cons r keep))))
  (setq *c17-objs* (reverse keep)))

(defun c17:set-material-densities (/ mv sv)
  (foreach r *c17-objs*
    (cond ((= (caddr r) "MOTOR") (setq mv (+ (if mv mv 0.0) (vla-get-Volume (car r)))))
          ((= (caddr r) "SERVO") (setq sv (+ (if sv sv 0.0) (vla-get-Volume (car r)))))))
  (setq C17_RHO (subst (cons "MOTOR" (/ (* C17_MOTOR_G 1e6) mv)) (assoc "MOTOR" C17_RHO) C17_RHO)
        C17_RHO (subst (cons "SERVO" (/ (* C17_SERVO_G 1e6) sv)) (assoc "SERVO" C17_RHO) C17_RHO)))

(defun c17:build (theta)
  (c17:init)
  (setq *c17-objs* nil)
  (c17:erase-layer)
  (c17:build-fixed)
  (c17:build-moving theta)
  (c17:set-material-densities)
  (setq *c17-theta* theta)
  (length *c17-objs*))

(defun c17:rebuild-moving (theta)
  (c17:clear '(lambda (r) (cadddr r)))
  (c17:build-moving theta)
  (setq *c17-theta* theta))

;;; ------------------------------ CHECKS -----------------------------------
(defun c17:bb (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun c17:bbo (a b / ba bb)
  (setq ba (c17:bb a) bb (c17:bb b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun c17:hit (a b / h res)
  (if (not (c17:bbo a b)) nil
    (progn (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'h)))
           (if (vl-catch-all-error-p res) T
             (progn (if (= (type h) 'VARIANT) (setq h (vlax-variant-value h)))
                    (or (equal h :vlax-true) (equal h -1) (eq h T)))))))

(defun c17:allowed (n1 n2)
  ;; intended contacts / fits (modelled with clearance, but listed for safety)
  (or (and (wcmatch n1 "Rod_*") (wcmatch n2 "EccentricPin")) (and (wcmatch n2 "Rod_*") (wcmatch n1 "EccentricPin"))
      (and (= n1 "MainShaft") (wcmatch n2 "MainBearing_*,BearingCartridge"))))   ; press fit on the 15 mm CFRP shaft (6802 bore)

(defun c17:check (stp / ang hits mv fx i j a b th0)
  ;; sweep rotor angle; all moving x fixed pairs + moving x moving pairs of different blades
  (setq th0 *c17-theta* ang 0.0)
  (while (< ang 360.0)
    (c17:rebuild-moving (c17:rad ang))
    (setq mv nil fx nil)
    (foreach r *c17-objs* (if (cadddr r) (setq mv (cons r mv)) (setq fx (cons r fx))))
    (foreach a mv
      (foreach b fx
        (if (and (not (c17:allowed (cadr a) (cadr b))) (c17:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))))
    (setq i 0)
    (while (< i (length mv))
      (setq j (1+ i))
      (while (< j (length mv))
        (setq a (nth i mv) b (nth j mv))
        (if (and (not (= (substr (cadr a) (strlen (cadr a))) (substr (cadr b) (strlen (cadr b)))))
                 (wcmatch (cadr a) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*")
                 (wcmatch (cadr b) "Blade_*,Rod_*,Crank_*,CrankPin_*,Spar_*")
                 (c17:hit (car a) (car b)))
          (setq hits (cons (list ang (cadr a) (cadr b)) hits)))
        (setq j (1+ j)))
      (setq i (1+ i)))
    (setq ang (+ ang stp)))
  (c17:rebuild-moving th0)
  (reverse hits))

(defun c17:pitch-range (/ k mn mx p)
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360 (setq p (c17:deg (cadddr (c17:blade-state (c17:rad k) 0))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun c17:mass (/ tbl m key hit tot rot pur)
  (setq tot 0.0 rot 0.0)
  (foreach r *c17-objs*
    (setq m (* (vla-get-Volume (car r)) (cdr (assoc (caddr r) C17_RHO)) 1e-6)
          key (if (wcmatch (cadr r) "*_#") (substr (cadr r) 1 (- (strlen (cadr r)) 2)) (cadr r))
          tot (+ tot m))
    (if (cadddr r) (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (caddr r)) hit tbl))
      (setq tbl (cons (list key m 1 (caddr r)) tbl))))
  (setq pur (apply '+ (mapcar 'cadr C17_PURCHASED)))
  (append (mapcar '(lambda (x) (list (car x) (atof (rtos (cadr x) 2 2)) (caddr x) (cadddr x)))
                  (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
          (list (list "GEOMETRIC_g" (atof (rtos tot 2 1))) (list "PURCHASED_g" pur)
                (list "MODULE_TOTAL_g" (atof (rtos (+ tot pur) 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun c17:bbox (/ mn mx b)
  (foreach r *c17-objs* (setq b (c17:bb (car r)) mn (if mn (mapcar 'min mn (car b)) (car b)) mx (if mx (mapcar 'max mx (cadr b)) (cadr b))))
  (list mn mx (mapcar '- mx mn)))


;;; ------------------------------ V17 ADDITIONS ------------------------------
(setq *c17-source* "C:/Users/athar/OneDrive/Desktop/Techfest/archive/cad_history/cyclorotor_v17.lsp")
(defun c17:source-symbols (path pat / f ln i c instr tok out n)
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
(defun c17:param-check (/ src)
  ;; -> list of C17_* symbols that the source reads but that are nil now; nil = all set
  (setq src (if (findfile *c17-source*) *c17-source* (findfile "cyclorotor_v17.lsp")))
  (vl-remove-if '(lambda (s) (boundp (read s))) (c17:source-symbols src "C17_*")))

(defun c17:ttz ()
  ;; turntable bottom z, same expression as c17:build-fixed
  (- (c17:zv "rod0") (* (1- C17_N) C17_ROD_PITCH) C17_TT_GAP C17_TT_T))

(defun c17:belt (/ ratio cd lb)
  ;; GT2 drive data derived from the tooth counts. Reports only; no motor/ratio choice (R2).
  (setq ratio (/ (float C17_PUL_TEETH) C17_MPUL_TEETH) cd C17_MOTOR_DIST
        lb (+ (* 2.0 cd) (* pi (+ C17_PUL_R C17_MPUL_R)) (/ (expt (- C17_PUL_R C17_MPUL_R) 2) cd)))
  (list (list "ratio" ratio) (list "pitch_r_shaft_mm" C17_PUL_R) (list "pitch_r_motor_mm" C17_MPUL_R)
        (list "centre_distance_mm" cd) (list "belt_pitch_length_mm" lb) (list "belt_teeth_approx" (/ lb C17_BELT_PITCH))
        (list "motor_rpm_for_rotor_rpm" (mapcar '(lambda (n) (list n (* n ratio))) '(1880.0 2135.0 2150.0 2290.0)))))

(defun c17:eye-check (f / d tk)
  ;; Rod eye at the eccentric pin for rod force F (N): bore = pin dia + 0.2 [CALC]
  (setq d (* 2.0 (+ C17_EPIN_R 0.1)) tk C17_ROD_T)
  (list (list "rod_force_N" f) (list "bore_mm" d) (list "eye_od_mm" (* 2.0 C17_EYE_R))
        (list "wall_mm" (- C17_EYE_R (/ d 2.0))) (list "e_over_d" (/ C17_EYE_R d))
        (list "bearing_MPa" (/ f (* d tk)))
        (list "net_tension_MPa" (/ f (* (- (* 2.0 C17_EYE_R) d) tk)))
        (list "shear_out_MPa" (/ f (* 2.0 (- C17_EYE_R (/ d 2.0)) tk)))))

(defun c17:epin (/ ttz ztop zrodlo zrodhi arm d)
  ;; Eccentric pin geometry from the CAD z-layout and its bending stress for the
  ;; 60 N rotating resultant [CALC; FEA_report_v16.md section 8 used an 18 mm arm]
  (setq ttz (c17:ttz) ztop (+ (c17:zv "rod0") C17_ROD_T 2.0)
        zrodlo (- (c17:zv "rod0") (* (1- C17_N) C17_ROD_PITCH)) zrodhi (+ (c17:zv "rod0") C17_ROD_T)
        arm (- (/ (+ zrodlo zrodhi) 2.0) (+ ttz C17_TT_T)) d (* 2.0 C17_EPIN_R))
  (list (list "dia_mm" d) (list "length_mm" (- ztop ttz)) (list "embedment_in_turntable_mm" C17_TT_T)
        (list "cantilever_to_pin_top_mm" (- ztop (+ ttz C17_TT_T)))
        (list "arm_to_rod_stack_centroid_mm" arm)
        (list "sigma_MPa_60N_x_18mm" (/ (* 32.0 60.0 18.0) (* pi (expt d 3))))
        (list "sigma_MPa_60N_x_cad_arm" (/ (* 32.0 60.0 arm) (* pi (expt d 3))))))

(defun c17:ecc-ranges (/ e0 out r)
  ;; Pitch range with the rods fixed at C17_ROD for e = 12..16 (item 5). Restores e.
  (setq e0 C17_ECC)
  (foreach e '(12.0 13.0 14.0 15.0 16.0)
    (setq C17_ECC e r (vl-catch-all-apply 'c17:pitch-range nil))
    (setq out (cons (cons e (if (vl-catch-all-error-p r) "no closure" r)) out)))
  (setq C17_ECC e0)
  (reverse out))

(defun c17:bridge-trial (stp / ttz ztop e px post arm hits)
  ;; R10 alternative: support the pin top with a bridge. Trial parts: a post on the
  ;; turntable rim and an arm over the pin top, built as FIXED parts, swept with
  ;; c17:check, then deleted. Returns the collision list (expected: every rod).
  (setq ttz (c17:ttz) ztop (+ (c17:zv "rod0") C17_ROD_T 2.0) e (c17:E)
        px (c17:pol (- C17_TT_R 3.0) (c17:rad C17_ECC_ANG)))
  (setq post (c17:cyl (car px) (cadr px) (+ ttz C17_TT_T) 2.0 (- (+ ztop 1.5) (+ ttz C17_TT_T))))
  (c17:add post "Bridge_Post" "AL" nil)
  (setq arm (c17:link px e 5.0 (- ztop 1.5) 3.0))
  (c17:add arm "Bridge_Arm" "AL" nil)
  (setq hits (c17:check stp))
  (c17:clear '(lambda (r) (wcmatch (cadr r) "Bridge_*")))
  hits)

(defun c17:write-mass-csv (path / f tbl dz)
  ;; same layout as cad/cyclorotor_v16_mass_breakdown.csv
  (setq dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; rtos keeps trailing zeros
  (setq tbl (c17:mass) f (open path "w"))
  (write-line "part,mass_g,count,material" f)
  (foreach r tbl
    (if (= (length r) 4)
      (write-line (strcat (car r) "," (rtos (cadr r) 2 2) "," (itoa (caddr r)) "," (cadddr r)) f)))
  (write-line "" f)
  (foreach r tbl (if (= (length r) 2) (write-line (strcat (car r) "," (rtos (cadr r) 2 1)) f)))
  (foreach p C17_PURCHASED (write-line (strcat "purchased:" (car p) "," (rtos (cadr p) 2 0) ",1,-") f))
  (close f) path)

;; --- interactive AutoCAD commands, always through (command ...) + CMDACTIVE check ---
(defun c17:cmd-clean (/ n)
  ;; cancel anything a (command ...) sequence left open; returns final CMDACTIVE
  (setq n 0)
  (while (and (> (logand (getvar "CMDACTIVE") 1) 0) (< n 5)) (command) (setq n (1+ n)))
  (getvar "CMDACTIVE"))

(defun c17:view (dir / vp)
  ;; set the model view direction through ActiveX (no -VIEW, so the UCS is untouched)
  (c17:init)
  (setq vp (vla-get-ActiveViewport *c17-doc*))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point '(0.0 0.0 0.0)))
  (vla-put-ActiveViewport *c17-doc* vp)
  (vla-ZoomExtents (vlax-get-acad-object))
  dir)

(defun c17:pngout (path / fd r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (command "_.PNGOUT" path "")
  (setq r (c17:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c17:satout (path / fd ss r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA")) (setvar "FILEDIA" 0)
  (setq ss (ssget "_X" '((8 . "C17_MODEL"))))
  (command "_.ACISOUT" ss "" path)
  (setq r (c17:cmd-clean))
  (setvar "FILEDIA" fd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c17:stepout (path / fd cd r)
  ;; AutoCAD Mechanical 2027 with FILEDIA 0: STEPOUT asks only "STEP Filename:" and
  ;; exports the whole drawing (found 2026-11-08; feeding a selection first cancels
  ;; the translation). Keep the drawing to the model only before calling this.
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") cd (getvar "CMDDIA")) (setvar "FILEDIA" 0) (setvar "CMDDIA" 0)
  (command "_.STEPOUT" path)
  (setq r (c17:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "CMDDIA" cd)
  (list path (if (findfile path) (vl-file-size path) 0) r))

;;; ------------------------------ COMMANDS ---------------------------------
(defun c:CY17 () (princ (strcat "\nCY17 built " (itoa (c17:build 0.0)) " solids.")) (princ))
(defun c:CY17ANGLE (/ a) (if (setq a (getreal "\nRotor angle (deg): ")) (c17:rebuild-moving (c17:rad a))) (princ))
(defun c:CY17VECTOR (/ a)
  (if (setq a (getreal (strcat "\nEccentric (thrust-vector) angle <" (rtos C17_ECC_ANG 2 1) ">: ")))
    (progn (setq C17_ECC_ANG a) (c17:build *c17-theta*)))
  (princ))
(defun c:CY17MASS () (foreach x (c17:mass) (princ "\n") (princ x)) (princ))
(defun c:CY17CSV () (princ (c17:write-mass-csv "C:/Users/athar/OneDrive/Desktop/Techfest/cad/cyclorotor_v17_mass_breakdown.csv")) (princ))
(princ "\ncyclorotor_v17.lsp loaded: CY17, CY17ANGLE, CY17VECTOR, CY17MASS, CY17CSV")
(princ)
