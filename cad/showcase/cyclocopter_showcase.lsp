;;; ===========================================================================
;;; CYCLOCOPTER_SHOWCASE.LSP  -  presentation quad-cyclocopter built from four
;;; verified v18 cyclorotor modules (CycloProp, Techfest 2026). AutoCAD Mech 2027.
;;; ===========================================================================
;;; KINEMATIC VISUALISATION AND PACKAGING STUDY, NOT A FLIGHT SIMULATION.
;;; The competition deliverable is the single module (cyclorotor_v18.lsp).
;;;
;;; Body frame: X forward, Y left (port), Z up, origin at the rotor-axis height
;;; between the four modules. Units mm / g / deg. Rotor axes are parallel to Y.
;;; Module geometry is NOT redrawn: (c18:build 0.0) is run once and its 51
;;; solids are copied into block definitions that separate what moves:
;;;   CCX_MOD_FRAME   plates, standoffs, cartridge, bearings, motor, servo (static)
;;;   CCX_TURNTABLE   gear turntable + eccentric pin (rotates with vectoring)
;;;   CCX_CAGE        spiders, hubs, shaft, pulley, bushings (rotates with theta)
;;;   CCX_BLADE_1..4  blade + spar + crank + crank pin (orbits and pitches)
;;;   CCX_ROD         one rod (4 instances per module at the 4 rod levels)
;;; Every frame of the animation only transforms block references.
;;;
;;; COMMANDS: CCX_BUILD  CCX_POSE  CCX_EXPLODE  CCX_DEMO  (CCX_CHECK, CCX_LAYOUT,
;;;           CCX_STILLS, CCX_STEP in tools/showcase/ccx_checks.lsp)
;;; Files: this file (core), tools/showcase/ccx_airframe.lsp (airframe, build,
;;;        pose), tools/showcase/ccx_checks.lsp, tools/showcase/ccx_anim.lsp
;;; ===========================================================================
(vl-load-com)
(setq *ccx-root* "C:/Users/athar/OneDrive/Desktop/Techfest/")
(if (not c18:build) (load (strcat *ccx-root* "archive/cad_history/cyclorotor_v18.lsp")))

;;; ------------------------------ CONFIGURATION ------------------------------
(setq CCX_XF 190.0            ; module centres at x = +-XF (front / aft)
      CCX_YC 320.0            ; module centres (rotor mid-span) at y = +-YC (left / right)
      CCX_ZMID (+ C18_BLADE_GAP (/ C18_SPAN 2.0))   ; module z of the rotor mid-span (129)
      CCX_ZBEAM -90.0         ; ladder-frame plane = z of the module plate pads at 210/330 deg
      CCX_PAD_R C18_STANDOFF_R                      ; 180: plate pad radius (bolt circle)
      CCX_BEAM 16.0  CCX_BEAM_T 1.0                 ; square CFRP tube, longitudinal ladder beams
      CCX_XB_RO 7.0  CCX_XB_RI 6.0                  ; round CFRP cross beams dia 14 x 1
      CCX_FT_RO 8.0  CCX_FT_RI 7.0                  ; fuselage cross tubes dia 16 x 1
      CCX_POD '(260.0 140.0 90.0)  CCX_POD_WALL 1.0 ; fuselage pod L W H, 2-ply CFRP shell
      CCX_POD_Z -37.0         ; pod centre height: pod bottom rests on the fuselage cross tubes (top at -82)
      CCX_GROUND -200.0       ; ground plane (body z) when landed; skid bottom
      CCX_SKID_Y 300.0        ; skid track half-width
      CCX_SKID_RO 6.0  CCX_SKID_RI 5.0  CCX_LEG_RO 5.0  CCX_LEG_RI 4.0
      CCX_BATT '(155.0 48.0 40.0)                   ; 6S 4000 mAh class LiPo envelope
      CCX_THRUST_OFFSET -0.7  ; deg: thrust direction = eccentric angle + offset (CFD B0, e 14, see ccx:ecc-for-thrust)
      CCX_T12_RPM 2290.0      ; rotor rpm for 12 N per module (CFD-scaled, e = 14) [CFD/CALC]
      CCX_T_MAX 12.0)         ; rated module thrust used for margins (N)

;; purchased / electronics masses carried by envelopes (g). UNVERIFIED catalogue classes.
(setq CCX_ITEM_G '(("BATTERY" . 560.0) ("FC" . 32.0) ("PDB" . 20.0) ("RX" . 10.0) ("GPS" . 32.0)
                   ("ESC" . 0.0)))   ; ESC mass (10 g each) is already inside the v18 module purchased mass
(setq CCX_ADDERS '(("Wiring_connectors_not_modelled" . 40.0) ("Frame_joints_fasteners" . 60.0)))   ; [HYP]
(setq CCX_RHO_AF '(("CFRP" . 1550.0) ("AL" . 2700.0) ("RUBBER" . 1100.0) ("CABLE" . 2400.0)))   ; kg/m3; CABLE = 12 AWG silicone wire 30 g/m

;; showcase materials: name, (R G B), gloss 0..1, description. Created as named drawing
;; materials (ccx:material) and attached per solid; see the report for why not the
;; Autodesk library (not scriptable without the Materials Browser).
(setq CCX_MATS
  '(("CCX_CFRP_twill"        (38 38 42)    0.55 "CFRP, woven twill, clear coat")
    ("CCX_CFRP_sandwich"     (46 46 52)    0.35 "CFRP skins 0.5 mm on Rohacell core")
    ("CCX_Blade_foam_carbon" (58 58 64)    0.50 "Rohacell core, 2-ply CFRP skin")
    ("CCX_Al6061_brushed"    (196 198 204) 0.45 "Al 6061-T6, brushed")
    ("CCX_Al7075_brushed"    (170 178 196) 0.45 "Al 7075-T6, brushed")
    ("CCX_Steel"             (128 132 142) 0.70 "steel bearings, pins, bolts")
    ("CCX_PA-CF_matte"       (40 36 34)    0.10 "PA-CF printed, matte")
    ("CCX_Polymer_bushing"   (226 226 206) 0.20 "iglidur-class polymer")
    ("CCX_Motor_anodised"    (150 30 30)   0.60 "BLDC outrunner, anodised")
    ("CCX_Servo"             (40 60 140)   0.30 "servo case")
    ("CCX_LiPo"              (30 30 34)    0.25 "LiPo pack, heat-shrink")
    ("CCX_PCB"               (20 90 60)    0.40 "electronics, PCB")
    ("CCX_Cable"             (20 20 20)    0.15 "silicone cable")
    ("CCX_Rubber"            (24 24 24)    0.05 "rubber feet")
    ("CCX_Arrow"             (255 140 0)   0.30 "thrust arrow (visualisation only)")
    ("CCX_Concrete"          (120 118 112) 0.05 "concrete apron (scene only)")))
;; v18 material key -> showcase material
(setq CCX_MATMAP '(("BLADE" . "CCX_Blade_foam_carbon") ("CFRP" . "CCX_CFRP_twill") ("SANDWICH" . "CCX_CFRP_sandwich")
                   ("SANDWICH_SP" . "CCX_CFRP_sandwich") ("AL" . "CCX_Al6061_brushed") ("AL7075" . "CCX_Al7075_brushed")
                   ("STEEL" . "CCX_Steel") ("PACF" . "CCX_PA-CF_matte") ("POLY" . "CCX_Polymer_bushing")
                   ("MOTOR" . "CCX_Motor_anodised") ("SERVO" . "CCX_Servo")))

;;; ------------------------------ STATE --------------------------------------
;;; *ccx-refs*  (ref key part home dv)  home = placement 4x4, dv = explode direction
;;; *ccx-parts* (name material volume_mm3 group) for the mass table (module + airframe)
;;; *ccx-cur*   (handle . inverse of the applied 4x4)   *ccx-state* last pose arguments
;;; These are reset by ccx:build only, so that reloading the files keeps a built drone usable.

;;; ------------------------------ MATRICES (4x4 as 4 rows) ------------------
(defun ccx:rad (d) (* d (/ pi 180.0)))
(defun ccx:deg (a) (* a (/ 180.0 pi)))
(defun ccx:ident () (list '(1.0 0.0 0.0 0.0) '(0.0 1.0 0.0 0.0) '(0.0 0.0 1.0 0.0) '(0.0 0.0 0.0 1.0)))
(defun ccx:col (m j) (mapcar '(lambda (r) (nth j r)) m))
(defun ccx:mmul (a b) (mapcar '(lambda (row) (mapcar '(lambda (j) (apply '+ (mapcar '* row (ccx:col b j)))) '(0 1 2 3))) a))
(defun ccx:mmul* (ms) (if (cdr ms) (ccx:mmul (car ms) (ccx:mmul* (cdr ms))) (car ms)))
(defun ccx:mtrans (x y z) (list (list 1.0 0.0 0.0 (float x)) (list 0.0 1.0 0.0 (float y)) (list 0.0 0.0 1.0 (float z)) '(0.0 0.0 0.0 1.0)))
(defun ccx:mrotz (a / c s) (setq c (cos a) s (sin a)) (list (list c (- s) 0.0 0.0) (list s c 0.0 0.0) '(0.0 0.0 1.0 0.0) '(0.0 0.0 0.0 1.0)))
(defun ccx:mrotx (a / c s) (setq c (cos a) s (sin a)) (list '(1.0 0.0 0.0 0.0) (list 0.0 c (- s) 0.0) (list 0.0 s c 0.0) '(0.0 0.0 0.0 1.0)))
(defun ccx:mroty (a / c s) (setq c (cos a) s (sin a)) (list (list c 0.0 s 0.0) '(0.0 1.0 0.0 0.0) (list (- s) 0.0 c 0.0) '(0.0 0.0 0.0 1.0)))
(defun ccx:mscale (x y z) (list (list (float x) 0.0 0.0 0.0) (list 0.0 (float y) 0.0 0.0) (list 0.0 0.0 (float z) 0.0) '(0.0 0.0 0.0 1.0)))
(defun ccx:mfrom (r3 o) ; 4x4 from a 3x3 (rows) and an origin
  (list (append (car r3) (list (float (car o)))) (append (cadr r3) (list (float (cadr o))))
        (append (caddr r3) (list (float (caddr o)))) '(0.0 0.0 0.0 1.0)))
(defun ccx:r3 (m) (mapcar '(lambda (r) (list (car r) (cadr r) (caddr r))) (list (car m) (cadr m) (caddr m))))
(defun ccx:r3t (r3) (list (mapcar 'car r3) (mapcar 'cadr r3) (mapcar 'caddr r3)))
(defun ccx:mvec (m v) (mapcar '(lambda (row) (apply '+ (mapcar '* (list (car row) (cadr row) (caddr row)) v))) (ccx:r3 m)))
(defun ccx:mpt (m p) (mapcar '(lambda (row) (apply '+ (mapcar '* row (append p '(1.0))))) (list (car m) (cadr m) (caddr m))))
(defun ccx:minv (m / rt tv) ; inverse of rotation/reflection + translation (R orthogonal)
  (setq rt (ccx:r3t (ccx:r3 m)) tv (list (cadddr (car m)) (cadddr (cadr m)) (cadddr (caddr m))))
  (ccx:mfrom rt (mapcar '(lambda (row) (- (apply '+ (mapcar '* row tv)))) rt)))
(defun ccx:det3 (r / a b c) (setq a (car r) b (cadr r) c (caddr r))
  (+ (* (car a) (- (* (cadr b) (caddr c)) (* (caddr b) (cadr c)))) (- (* (cadr a) (- (* (car b) (caddr c)) (* (caddr b) (car c)))))
     (* (caddr a) (- (* (car b) (cadr c)) (* (cadr b) (car c))))))
(defun ccx:tm (m) (vlax-tmatrix m))
(defun ccx:doc () (if (not *c18-doc*) (c18:init)) *c18-doc*)
(defun ccx:ms () (vla-get-ModelSpace (ccx:doc)))   ; always the real model space (block builders rebind *c18-ms*)
(defun ccx:sub (a b) ; boolean subtract; inside block definitions vla-Boolean leaves the tool solid behind, so delete it
  (vla-Boolean a 2 b) (vl-catch-all-apply 'vla-Delete (list b)) a)

;;; ------------------------------ MODULE PLACEMENT ---------------------------
;; R0 maps module axes to body axes for the front-left module: x_mod -> -X (aft),
;; y_mod -> +Z (up), z_mod (rotor axis, drive end) -> +Y (outboard on the left side).
;; FR is FL yawed 180 deg (identical module, drive end outboard, opposite spin).
;; AL / AR are MIRROR IMAGES of FL / FR through the lateral plane (x -> -x): the
;; four-bar is direction dependent, so the counter-rotating aft modules are
;; mirrored part sets (plates, servo mount), not re-timed copies. det R = -1 for
;; them. Diagonal pairs then spin alike: FL & AR about -Y, FR & AL about +Y.
(setq CCX_R0 '((-1.0 0.0 0.0) (0.0 0.0 1.0) (0.0 1.0 0.0)))
(defun ccx:r3mul (a b) (mapcar '(lambda (row) (mapcar '(lambda (j) (apply '+ (mapcar '* row (mapcar '(lambda (r) (nth j r)) b)))) '(0 1 2))) a))
(setq CCX_MODS
  (list (list "FL" (list CCX_XF CCX_YC 0.0) CCX_R0)
        (list "FR" (list CCX_XF (- CCX_YC) 0.0) (ccx:r3mul '((-1.0 0.0 0.0) (0.0 -1.0 0.0) (0.0 0.0 1.0)) CCX_R0))
        (list "AL" (list (- CCX_XF) CCX_YC 0.0) (ccx:r3mul '((-1.0 0.0 0.0) (0.0 1.0 0.0) (0.0 0.0 1.0)) CCX_R0))
        (list "AR" (list (- CCX_XF) (- CCX_YC) 0.0) (ccx:r3mul '((1.0 0.0 0.0) (0.0 -1.0 0.0) (0.0 0.0 1.0)) CCX_R0))))
(defun ccx:mod (key) (assoc key CCX_MODS))
(defun ccx:mod-R (key) (caddr (ccx:mod key)))
(defun ccx:mod-C (key) (cadr (ccx:mod key)))
(defun ccx:mod-sign (key) (if (< (ccx:det3 (ccx:mod-R key)) 0.0) -1.0 1.0))   ; -1 = mirrored
(defun ccx:mod-M (key / r c o) ; module frame -> body frame, rotor mid-span at C
  (setq r (ccx:mod-R key) c (ccx:mod-C key)
        o (mapcar '- c (mapcar '(lambda (row) (* (caddr row) CCX_ZMID)) r)))
  (ccx:mfrom r o))
(defun ccx:spin-axis (key) ; body-frame unit vector of the rotor angular velocity (CW about +z_mod -> -z_mod)
  (mapcar '(lambda (row) (- (caddr row))) (ccx:mod-R key)))

;;; thrust-direction mapping (ONE function, sign convention stated):
;;;  * in the module frame the CFD (B0, e = 14, 1880 rpm) puts the thrust at
;;;    atan2(Fx,Fy) = 90.7 deg from +y_mod, i.e. 0.7 deg CLOCKWISE of the eccentric
;;;    direction: thrust angle (CCW from +x_mod) = eccentric angle + CCX_THRUST_OFFSET.
;;;    The earlier reading "90 deg ahead of the eccentric" was the atan2(Fx,Fy)
;;;    convention, not the physics; the thrust points along the eccentric offset.
;;;  * a mirrored module is the same mechanism in its own (mirrored) frame, so the
;;;    same relation holds there; the reflection in R handles the direction change.
;;;  * beta = thrust tilt from body +Z toward +X (deg, positive = forward).
(defun ccx:ecc-for-thrust (key beta / d m tau)
  (setq d (list (sin (ccx:rad beta)) 0.0 (cos (ccx:rad beta)))
        m (mapcar '(lambda (row) (apply '+ (mapcar '* row d))) (ccx:r3t (ccx:mod-R key)))   ; R^T d
        tau (ccx:deg (atan (cadr m) (car m))))
  (- tau CCX_THRUST_OFFSET))
(defun ccx:thrust-dir (key ecc / tau v) ; body unit vector of the thrust for an eccentric angle
  (setq tau (ccx:rad (+ ecc CCX_THRUST_OFFSET)) v (list (cos tau) (sin tau) 0.0))
  (mapcar '(lambda (row) (apply '+ (mapcar '* row v))) (ccx:mod-R key)))
(defun ccx:rpm-for-thrust (tn) (* CCX_T12_RPM (sqrt (/ tn 12.0))))   ; T ~ rpm^2 anchored at 12 N / 2290 rpm

;;; ------------------------------ MATERIALS ----------------------------------
(defun ccx:rgb32 (c) (+ -1040187392 (* (car c) 65536) (* (cadr c) 256) (caddr c)))   ; 0xC2RRGGBB as signed 32-bit
(defun ccx:material (name rgb gloss desc / dict e col)
  ;; named drawing material with diffuse/ambient/specular override colours
  (setq dict (cdr (assoc -1 (dictsearch (namedobjdict) "ACAD_MATERIAL"))) col (ccx:rgb32 rgb))
  (if (not (dictsearch dict name))
    (progn
      (setq e (entmakex (list '(0 . "MATERIAL") '(100 . "AcDbMaterial") (cons 1 name) (cons 2 desc)
                              '(70 . 1) '(40 . 1.0) (cons 90 col) '(71 . 1) '(41 . 1.0) (cons 91 col) '(42 . 1.0)
                              '(76 . 1) (cons 45 (float gloss)) (cons 92 (ccx:rgb32 '(255 255 255))) '(44 . 1.0))))
      (if e (dictadd dict name e))))
  name)
(defun ccx:materials () (foreach m CCX_MATS (ccx:material (car m) (cadr m) (caddr m) (cadddr m))) (length CCX_MATS))
(defun ccx:set-mat (o name) (vl-catch-all-apply 'vla-put-Material (list o name)) o)
(defun ccx:mat-of-key (k) (cdr (assoc k CCX_MATMAP)))
(defun ccx:materials-check (/ out blk)
  ;; -> list of (block/"MODEL" handle material) for every 3D solid without a CCX material; nil = all good
  (vlax-for b (vla-get-Blocks (ccx:doc))
    (if (and (= (vla-get-IsLayout b) :vlax-false) (= (vla-get-IsXRef b) :vlax-false) (wcmatch (vla-get-Name b) "CCX_*"))
      (vlax-for o b (if (and (= (vla-get-ObjectName o) "AcDb3dSolid") (not (wcmatch (vla-get-Material o) "CCX_*")))
                      (setq out (cons (list (vla-get-Name b) (vla-get-Handle o) (vla-get-Material o)) out))))))
  (vlax-for o (ccx:ms) (if (and (= (vla-get-ObjectName o) "AcDb3dSolid") (not (wcmatch (vla-get-Material o) "CCX_*")))
                         (setq out (cons (list "MODEL" (vla-get-Handle o) (vla-get-Material o)) out))))
  out)

;;; ------------------------------ BLOCKS FROM THE V17 MODULE -----------------
(defun ccx:layer (nm col) (if (not (tblsearch "LAYER" nm)) (vla-put-Color (vla-Add (vla-get-Layers (ccx:doc)) nm) col)) nm)
(defun ccx:solids->block (name recs m4 matkey / bdef arr i copied)
  ;; copy the solids of RECS (c17 records) into a new block definition, apply the
  ;; canonicalising transform m4 inside the block, attach materials by v18 key
  ;; CopyObjects does not return the copies in input order, so layer and material are
  ;; set on the ORIGINALS first (the copies inherit them); the transform is common to the group.
  (setq bdef (vla-Add (vla-get-Blocks (ccx:doc)) (vlax-3d-point '(0.0 0.0 0.0)) name)
        arr (vlax-make-safearray vlax-vbObject (cons 0 (1- (length recs)))) i 0)
  (foreach r recs
    (vla-put-Layer (car r) "CCX_MODULE") (ccx:set-mat (car r) (ccx:mat-of-key (caddr r)))
    (vlax-safearray-put-element arr i (car r)) (setq i (1+ i)))
  (setq copied (vlax-safearray->list (vlax-variant-value (vla-CopyObjects (ccx:doc) arr bdef))))
  (foreach o copied (if m4 (vla-TransformBy o (ccx:tm m4))))
  bdef)
(defun ccx:recs (pat) (vl-remove-if-not '(lambda (r) (wcmatch (cadr r) pat)) *c18-objs*))
(defun ccx:make-module-blocks (/ st p al q e a0 j zc)
  ;; run the verified build at rotor 0 / eccentric 0, then split it into blocks
  (setq C18_ECC_ANG 0.0)
  (c18:build 0.0)
  (if (/= (length *c18-objs*) 51) (progn (princ "\nv18 build did not give 51 solids") (exit)))
  (ccx:layer "CCX_MODULE" 251)
  ;; record module parts for the mass table (volume from the originals)
  (setq *ccx-parts* nil)
  (foreach r *c18-objs* (setq *ccx-parts* (cons (list (cadr r) (caddr r) (vla-get-Volume (car r)) "module") *ccx-parts*)))
  (ccx:solids->block "CCX_MOD_FRAME"
    (ccx:recs "UpperSidePlate,LowerSidePlate,BearingCartridge,MainBearing_*,Motor_*,MotorPulley_*,TurntableSpigot,TurntableBearing_*,VectorServo_*,ServoPinion,ServoOutputShaft,Standoff_*") nil nil)
  (ccx:solids->block "CCX_TURNTABLE" (ccx:recs "VectorTurntable_Gear,EccentricPin") nil nil)
  (ccx:solids->block "CCX_CAGE" (ccx:recs "LowerSpider,UpperSpider,LowerHub,UpperHub,MainShaft,ShaftPulley_*,PivotBushing_*") nil nil)
  (setq e (c18:E) j 0)
  (repeat C18_N
    (setq st (c18:blade-state 0.0 j) p (cadr st) al (caddr st) q (nth 4 st))
    ;; canonical blade j: pivot at the origin, chord (= crank) along +X
    (ccx:solids->block (strcat "CCX_BLADE_" (itoa (1+ j)))
      (ccx:recs (strcat "Blade_" (itoa (1+ j)) ",Spar_" (itoa (1+ j)) ",Crank_" (itoa (1+ j)) ",CrankPin_" (itoa (1+ j))))
      (ccx:mmul (ccx:mrotz (- al)) (ccx:mtrans (- (car p)) (- (cadr p)) 0.0)) nil)
    (if (= j 0)
      (progn (setq a0 (angle q e))
        ;; canonical rod: crank-pin eye at the origin, rod along +X, at the j = 0 rod level
        (ccx:solids->block "CCX_ROD" (ccx:recs "Rod_1") (ccx:mmul (ccx:mrotz (- a0)) (ccx:mtrans (- (car q)) (- (cadr q)) 0.0)) nil)))
    (setq j (1+ j)))
  ;; the originals are no longer needed (everything lives in blocks now)
  (c18:clear '(lambda (r) T))
  (ccx:arrow-block)
  T)
(defun ccx:arrow-block (/ bdef shaft cone)
  ;; unit thrust arrow along +Z (length 1): shaft + cone, scaled per frame
  (ccx:layer "CCX_ARROWS" 30)
  (if (not (tblsearch "BLOCK" "CCX_ARROW"))
    (progn
      (setq bdef (vla-Add (vla-get-Blocks (ccx:doc)) (vlax-3d-point '(0.0 0.0 0.0)) "CCX_ARROW"))
      (setq shaft (vla-AddCylinder bdef (vlax-3d-point '(0.0 0.0 0.35)) 0.03 0.7)
            cone (vla-AddCone bdef (vlax-3d-point '(0.0 0.0 0.85)) 0.08 0.3))
      (foreach o (list shaft cone) (ccx:set-mat o "CCX_Arrow") (vla-put-Layer o "CCX_ARROWS")
        (vl-catch-all-apply 'vla-put-EntityTransparency (list o "60")))))
  "CCX_ARROW")

;;; ------------------------------ KINEMATIC POSES IN THE MODULE FRAME --------
(defun ccx:module-part-poses (theta ecc / out e j st p al q)
  ;; -> ((part . 4x4) ...) for one module at rotor angle theta (rad) and eccentric angle ecc (deg)
  ;; blade pitch comes from the validated v18 four-bar solver (c18:blade-state), never from a fit
  (setq C18_ECC_ANG ecc e (c18:E) j 0
        out (list (cons "FRAME" (ccx:ident)) (cons "TT" (ccx:mrotz (ccx:rad ecc))) (cons "CAGE" (ccx:mrotz theta))))
  (repeat C18_N
    (setq st (c18:blade-state theta j) p (cadr st) al (caddr st) q (nth 4 st))
    (setq out (cons (cons (strcat "BLADE_" (itoa (1+ j))) (ccx:mmul (ccx:mtrans (car p) (cadr p) 0.0) (ccx:mrotz al))) out))
    (setq out (cons (cons (strcat "ROD_" (itoa (1+ j)))
                          (ccx:mmul (ccx:mtrans (car q) (cadr q) (- (* j C18_ROD_PITCH))) (ccx:mrotz (angle q e)))) out))
    (setq j (1+ j)))
  (setq C18_ECC_ANG 0.0)
  out)
(defun ccx:part-block (part) (cond ((= part "FRAME") "CCX_MOD_FRAME") ((= part "TT") "CCX_TURNTABLE") ((= part "CAGE") "CCX_CAGE")
                                   ((wcmatch part "BLADE_#") (strcat "CCX_" part)) ((wcmatch part "ROD_#") "CCX_ROD")))

(load (strcat *ccx-root* "tools/showcase/ccx_airframe.lsp"))
(if (findfile (strcat *ccx-root* "tools/showcase/ccx_checks.lsp")) (load (strcat *ccx-root* "tools/showcase/ccx_checks.lsp")))
(if (findfile (strcat *ccx-root* "tools/showcase/ccx_anim.lsp")) (load (strcat *ccx-root* "tools/showcase/ccx_anim.lsp")))
(princ "\ncyclocopter_showcase.lsp loaded: CCX_BUILD, CCX_POSE, CCX_EXPLODE, CCX_DEMO (+ CCX_CHECK, CCX_LAYOUT, CCX_STILLS, CCX_STEP)")
(princ)
