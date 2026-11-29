;;; ===========================================================================
;;; CYCLOCOPTER_V21_1.LSP  -  quad-cyclocopter built from four verified v21.1
;;; cyclorotor modules (CycloDrone-M2 Rev v21.1, Techfest 2026). AutoCAD Mech 2027.
;;; ===========================================================================
;;; Derived from cyclocopter_showcase.lsp (4 x v18, kept unchanged for history).
;;; The competition deliverable is the single module (cyclorotor_v21_1.lsp).
;;; This file builds the drone geometry, checks it and exports the data that the
;;; flight simulation (tools/flight/) and the cloud render package need.
;;;
;;; Body frame: X forward, Y left (port), Z up, origin at the rotor-axis height
;;; between the four modules. Units mm / g / deg. Rotor axes are parallel to Y.
;;; Module geometry is NOT redrawn: (c211:build 0.0) is run once and its 77
;;; solids (83 from rev 6) are copied into block definitions that separate what moves:
;;;   CCX_MOD_FRAME   plates, pad, standoffs, struts, cartridge, bearings, motor
;;;                   stack, servo (static)
;;;   CCX_TURNTABLE   gear turntable + Al insert + eccentric pin + M3 stop (rotates with vectoring)
;;;   CCX_CAGE        spiders, hubs, shaft, 88T pulley, bushings, doublers (rotate with theta)
;;;   CCX_BLADE_1..4  blade + spar + spar root plug + crank + crank pin (orbits and pitches)
;;;   CCX_ROD         one rod + its 684ZZ and MR84ZZ eye bearings (4 instances per module)
;;; A pose only transforms block references.
;;;
;;; v21.1 airframe change: the drive-end struts land on the outboard standoff
;;; tops, where the v18 outboard ladder beam was bolted. The outboard beam now
;;; sits on Al spacer posts on the 210/330 deg strut feet (CCX_POST_H), clear
;;; of the struts (checked by ccx:check).
;;;
;;; COMMANDS: CCX_BUILD  CCX_POSE  CCX_EXPLODE  (CCX_CHECK, CCX_STEP, CCX_EXPORT
;;;           in tools/showcase/v21_1/ccx_checks.lsp)
;;; Files: this file (core), tools/showcase/v21_1/ccx_airframe.lsp (airframe,
;;;        build, pose), tools/showcase/v21_1/ccx_checks.lsp (mass, checks,
;;;        STEP, mass-property / mesh / pose exports)
;;; ===========================================================================
(vl-load-com)
(setq *ccx-root* "C:/Users/athar/OneDrive/Desktop/Techfest/")
(if (not c211:build) (load (strcat *ccx-root* "cad/v21_1/cyclorotor_v21_1.lsp")))

;;; ------------------------------ CONFIGURATION ------------------------------
(setq CCX_XF 190.0            ; module centres at x = +-XF (front / aft)
      CCX_YC 320.0            ; module centres (rotor mid-span) at y = +-YC (left / right)
      CCX_ZMID (+ C211_BLADE_GAP (/ C211_SPAN 2.0))   ; module z of the rotor mid-span (129)
      CCX_ZBEAM -90.0         ; ladder-frame plane = z of the module plate pads at 210/330 deg
      CCX_PAD_R C211_STANDOFF_R                      ; 180: plate pad radius (bolt circle)
      CCX_POST_H 6.0  CCX_POST_R 4.0                ; v21.1: Al spacer post on each outboard strut foot (210/330 deg)
      CCX_BEAM 16.0  CCX_BEAM_T 1.0                 ; square CFRP tube, longitudinal ladder beams
      CCX_XB_RO 7.0  CCX_XB_RI 6.0                  ; round CFRP cross beams dia 14 x 1
      CCX_FT_RO 8.0  CCX_FT_RI 7.0                  ; fuselage cross tubes dia 16 x 1
      CCX_POD '(260.0 140.0 90.0)  CCX_POD_WALL 1.0 ; fuselage pod L W H, 2-ply CFRP shell
      CCX_POD_Z -37.0         ; pod centre height: pod bottom rests on the fuselage cross tubes (top at -82)
      CCX_GROUND -200.0       ; ground plane (body z) when landed; skid bottom
      CCX_SKID_Y 300.0        ; skid track half-width
      CCX_SKID_RO 6.0  CCX_SKID_RI 5.0  CCX_LEG_RO 5.0  CCX_LEG_RI 4.0
      CCX_BATT '(155.0 48.0 40.0)                   ; 6S 4000 mAh class LiPo envelope
      ;; deg: thrust direction = eccentric angle + offset. +0.5 = 2D URANS B0 two-revolution average
      ;; (kinematics_vectoring_report.md 4.2; bracket -5..+22 deg, a test-stand calibration item)
      CCX_THRUST_OFFSET 0.5
      ;; v21.1 design point (docs/research/design_point.json, final): central thrust at the rated speed,
      ;; T ~ rpm^2 and P ~ rpm^3 from the production CFD band [CFD/CALC]
      CCX_T_RATED 14.68  CCX_RPM_RATED 2490.0  CCX_P_RATED 347.6)

;; purchased / electronics masses carried by envelopes (g). UNVERIFIED catalogue classes.
(setq CCX_ITEM_G '(("BATTERY" . 560.0) ("FC" . 32.0) ("PDB" . 20.0) ("RX" . 10.0) ("GPS" . 32.0)
                   ("ESC" . 0.0)))   ; the BLITZ E55 (5.7 g) is already inside the v21.1 module purchased mass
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
;; v21.1 material key -> showcase material (every key of C211_MATERIALS; ccx:matmap-check lists gaps)
(setq CCX_MATMAP '(("BLADE" . "CCX_Blade_foam_carbon") ("CFRP" . "CCX_CFRP_twill") ("SANDWICH" . "CCX_CFRP_sandwich")
                   ("SANDWICH_SP" . "CCX_CFRP_sandwich") ("SANDWICH_LO" . "CCX_CFRP_sandwich") ("SANDWICH_PAD" . "CCX_CFRP_sandwich")
                   ("SANDWICH_PADROOT" . "CCX_CFRP_sandwich") ("AL" . "CCX_Al6061_brushed") ("AL7075" . "CCX_Al7075_brushed")
                   ("STEEL" . "CCX_Steel") ("BRASS" . "CCX_Steel") ("STAINLESS" . "CCX_Steel") ("PACF" . "CCX_PA-CF_matte") ("POLY" . "CCX_Polymer_bushing")
                   ("MOTOR" . "CCX_Motor_anodised") ("SERVO" . "CCX_Servo")
                   ("BRG61804" . "CCX_Steel") ("BRG6800" . "CCX_Steel") ("BRG_MR84" . "CCX_Steel") ("BRG_684" . "CCX_Steel")))
(defun ccx:matmap-check () (vl-remove-if '(lambda (k) (assoc k CCX_MATMAP)) C211_MATERIALS))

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
(defun ccx:doc () (if (not *c211-doc*) (c211:init)) *c211-doc*)
(defun ccx:ms () (vla-get-ModelSpace (ccx:doc)))   ; always the real model space (block builders rebind *c211-ms*)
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
  ;; an angular velocity is a pseudovector: a mirrored placement (det R = -1) flips it, so the
  ;; mirrored aft modules turn opposite to their front partners (v18 showcase omitted det R here)
  (mapcar '(lambda (row) (* (ccx:mod-sign key) (- (caddr row)))) (ccx:mod-R key)))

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
(defun ccx:rpm-for-thrust (tn) (* CCX_RPM_RATED (sqrt (/ tn CCX_T_RATED))))   ; T ~ rpm^2 anchored at 14.68 N / 2490 rpm
(defun ccx:shaft-power (rpm) (* CCX_P_RATED (expt (/ rpm CCX_RPM_RATED) 3)))     ; P ~ rpm^3 anchored at 347.6 W / 2490 rpm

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

;;; ------------------------------ BLOCKS FROM THE V21.1 MODULE ---------------
(defun ccx:layer (nm col) (if (not (tblsearch "LAYER" nm)) (vla-put-Color (vla-Add (vla-get-Layers (ccx:doc)) nm) col)) nm)
(defun ccx:solids->block (name recs m4 matkey / bdef arr i copied)
  ;; copy the solids of RECS (c17 records) into a new block definition, apply the
  ;; canonicalising transform m4 inside the block, attach materials by v21.1 key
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
(defun ccx:recs (pat) (vl-remove-if-not '(lambda (r) (wcmatch (cadr r) pat)) *c211-objs*))
(defun ccx:v3 (v) (vlax-safearray->list (vlax-variant-value v)))
(defun ccx:solid-props (o)
  ;; -> (volume_mm3 centroid (Ixx Iyy Izz) (Pxy Pyz Pzx)) about the origin of the owner's frame, unit density (mm^5)
  (list (vla-get-Volume o) (ccx:v3 (vla-get-Centroid o)) (ccx:v3 (vla-get-MomentOfInertia o)) (ccx:v3 (vla-get-ProductOfInertia o))))
(setq CCX_BLOCK_PATS
  (list (cons "CCX_MOD_FRAME" (strcat "UpperSidePlate,LowerSidePlate,MotorPad,MotorPadRoot,StrutCollar,StrutFoot_*,Strut_*,BearingCartridge,"
                                      "MainBearing_*,MotorStandoff_*,Motor_*,MotorPulley_*,TurntableSpigot,TurntableBearing_*,"
                                      "VectorServo_*,ServoPinion*,ServoOutputShaft,Standoff_*"))
        (cons "CCX_TURNTABLE" "VectorTurntable_Gear*,TurntableInsert_*,EccentricPin,EccStop_*")   ; rev 5: M3 stop turns with the insert
        (cons "CCX_CAGE" "LowerSpider,UpperSpider,LowerHub,UpperHub,MainShaft,ShaftPulley_*,PivotBushing_*,BossDoubler_*")
        (cons "CCX_BLADE" "Blade_#,Spar_#,SparRootPlug_#,Crank_#,CrankPin_#")   ; rev 6: root plug pitches with the spar
        (cons "CCX_ROD" "Rod_#,RodBrg684_#,RodBrgMR84_#")))
(defun ccx:block-of-part (nm / out)
  ;; block family of a v21.1 part name (nil = matched by no pattern)
  (foreach bp CCX_BLOCK_PATS (if (and (not out) (wcmatch nm (cdr bp))) (setq out (car bp)))) out)
(defun ccx:make-module-blocks (/ st p al q e a0 j zc n miss)
  ;; run the verified build at rotor 0 / eccentric 0, then split it into blocks
  (setq C211_ECC_ANG 0.0)
  (setq n (c211:build 0.0) *ccx-module-solids* n)
  ;; rev 4 = 77 solids, rev 5 (eccentric stop) = 79, rev 6 (spar root plugs) = 83; every solid must land in a block
  (if (< n 77) (progn (princ (strcat "\nv21.1 build gave " (itoa n) " solids, expected 77 or more")) (exit)))
  ;; every one of the 77 solids must belong to a block family, so a renamed part cannot go missing
  (setq miss (vl-remove-if '(lambda (r) (ccx:block-of-part (cadr r))) *c211-objs*))
  (if miss (progn (princ (strcat "\nparts in no block: " (vl-prin1-to-string (mapcar 'cadr miss)))) (exit)))
  (ccx:layer "CCX_MODULE" 251)
  ;; record module parts for the mass table (volume from the originals) and, for the flight
  ;; simulation, every solid's mass properties in the MODULE frame:
  ;; *ccx-modprops* = ((name key density_kg_m3 moving volume centroid moments products) ...)
  (setq *ccx-parts* nil *ccx-modprops* nil)
  (foreach r *c211-objs*
    (setq *ccx-parts* (cons (list (cadr r) (caddr r) (vla-get-Volume (car r)) "module") *ccx-parts*))
    (setq *ccx-modprops* (cons (append (list (cadr r) (caddr r) (cdr (assoc (caddr r) C211_RHO)) (cadddr r)) (ccx:solid-props (car r)))
                               *ccx-modprops*)))
  (ccx:solids->block "CCX_MOD_FRAME" (ccx:recs (cdr (assoc "CCX_MOD_FRAME" CCX_BLOCK_PATS))) nil nil)
  (ccx:solids->block "CCX_TURNTABLE" (ccx:recs (cdr (assoc "CCX_TURNTABLE" CCX_BLOCK_PATS))) nil nil)
  (ccx:solids->block "CCX_CAGE" (ccx:recs (cdr (assoc "CCX_CAGE" CCX_BLOCK_PATS))) nil nil)
  (setq e (c211:E) j 0)
  (repeat C211_N
    (setq st (c211:blade-state 0.0 j) p (cadr st) al (caddr st) q (nth 4 st))
    ;; canonical blade j: pivot at the origin, chord (= crank) along +X
    (ccx:solids->block (strcat "CCX_BLADE_" (itoa (1+ j)))
      (ccx:recs (strcat "Blade_" (itoa (1+ j)) ",Spar_" (itoa (1+ j)) ",SparRootPlug_" (itoa (1+ j)) ",Crank_" (itoa (1+ j)) ",CrankPin_" (itoa (1+ j))))
      (ccx:mmul (ccx:mrotz (- al)) (ccx:mtrans (- (car p)) (- (cadr p)) 0.0)) nil)
    (if (= j 0)
      (progn (setq a0 (angle q e))
        ;; canonical rod: crank-pin eye at the origin, rod along +X, at the j = 0 rod level;
        ;; its two eye bearings travel with it (684ZZ at the crank pin, MR84ZZ at the eccentric pin)
        (ccx:solids->block "CCX_ROD" (ccx:recs "Rod_1,RodBrg684_1,RodBrgMR84_1") (ccx:mmul (ccx:mrotz (- a0)) (ccx:mtrans (- (car q)) (- (cadr q)) 0.0)) nil)))
    (setq j (1+ j)))
  ;; the originals are no longer needed (everything lives in blocks now)
  (c211:clear '(lambda (r) T))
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
  ;; blade pitch comes from the validated v21.1 four-bar solver (c211:blade-state), never from a fit
  (setq C211_ECC_ANG ecc e (c211:E) j 0
        out (list (cons "FRAME" (ccx:ident)) (cons "TT" (ccx:mrotz (ccx:rad ecc))) (cons "CAGE" (ccx:mrotz theta))))
  (repeat C211_N
    (setq st (c211:blade-state theta j) p (cadr st) al (caddr st) q (nth 4 st))
    (setq out (cons (cons (strcat "BLADE_" (itoa (1+ j))) (ccx:mmul (ccx:mtrans (car p) (cadr p) 0.0) (ccx:mrotz al))) out))
    (setq out (cons (cons (strcat "ROD_" (itoa (1+ j)))
                          (ccx:mmul (ccx:mtrans (car q) (cadr q) (- (* j C211_ROD_PITCH))) (ccx:mrotz (angle q e)))) out))
    (setq j (1+ j)))
  (setq C211_ECC_ANG 0.0)
  out)
(defun ccx:part-block (part) (cond ((= part "FRAME") "CCX_MOD_FRAME") ((= part "TT") "CCX_TURNTABLE") ((= part "CAGE") "CCX_CAGE")
                                   ((wcmatch part "BLADE_#") (strcat "CCX_" part)) ((wcmatch part "ROD_#") "CCX_ROD")))

(load (strcat *ccx-root* "tools/showcase/v21_1/ccx_airframe.lsp"))
(if (findfile (strcat *ccx-root* "tools/showcase/v21_1/ccx_checks.lsp")) (load (strcat *ccx-root* "tools/showcase/v21_1/ccx_checks.lsp")))
(princ "\ncyclocopter_v21_1.lsp loaded: CCX_BUILD, CCX_POSE, CCX_EXPLODE (+ CCX_CHECK, CCX_STEP, CCX_EXPORT)")
(princ)
