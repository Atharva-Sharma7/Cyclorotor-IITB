;;; ccx_airframe.lsp (v21.1) - airframe parts, block inserts, pose / explode, commands.
;;; Loaded by cyclocopter_v21_1.lsp. Body frame: X fwd, Y left, Z up (mm).
;;; Airframe = central CFRP pod + two side "ladder" frames (inboard and outboard
;;; longitudinal square tubes on the two lower plate pads (210 / 330 deg) of each
;;; module's BOTH side plates) joined by round cross beams, two fuselage cross tubes,
;;; skid landing gear. Densities: CFRP 1550, Al 2700, rubber 1100 kg/m3;
;;; electronics envelopes carry catalogue-class masses (CCX_ITEM_G, UNVERIFIED).
;;; v21.1: the outboard beam no longer touches the upper plate. The drive-end struts
;;; land on the standoff tops, so the beam sits on an Al spacer post (CCX_POST)
;;; standing on each 210 / 330 deg strut foot; the washer plate stays under the
;;; upper plate pad. The inboard washer sits on the 12.6 mm lower plate (C211_PLATE_T_LO).

;;; ------------------------------ derived positions ---------------------------
;; the inboard (lower) plate bottom in module z: c211:zlo = ttz - TTB_W - PLATE_T_LO  (see c211:build-fixed)
(defun ccx:zlo () (c211:zlo))                                                   ; module z of the lower plate bottom (-67.6)
(defun ccx:zhi () (+ (c211:zv "plate_hi") C211_PLATE_T))                        ; module z of the upper plate top (289.6)
(defun ccx:zpost () (+ (ccx:zhi) C211_FOOT_H))                                  ; module z of the strut-foot top = post bottom (295.6)
(defun ccx:ybeam-in () (- (+ CCX_YC (- (ccx:zlo) CCX_ZMID)) 1.0 (/ CCX_BEAM 2.0)))   ; 114.4: beam centre just inboard of the inboard plate
(defun ccx:ypost () (+ CCX_YC (- (ccx:zpost) CCX_ZMID)))                             ; 486.6: post bottom (on the strut foot)
(defun ccx:ybeam-out () (+ (ccx:ypost) CCX_POST_H (/ CCX_BEAM 2.0)))                 ; 500.6: outboard beam centre, on the posts
(defun ccx:xpad () (* CCX_PAD_R (cos (ccx:rad 30.0))))                               ; 155.885: pad x offset from the module centre
(defun ccx:xend () (+ CCX_XF (ccx:xpad) 25.0))                                        ; 370.9: beam half-length

;;; ------------------------------ generic helpers ------------------------------
(defun ccx:cyl-between (p1 p2 r / l s)
  ;; cylinder of radius r from p1 to p2 (owner = *c211-ms*, so it works inside block defs)
  (setq l (distance p1 p2) s (c211:cyl 0.0 0.0 0.0 r l))
  (vla-TransformBy s (ccx:tm (ccx:mmul (ccx:mtrans (car p1) (cadr p1) (caddr p1)) (ccx:align-z (mapcar '- p2 p1)))))
  s)
(defun ccx:align-z (d / l dz ax an c s x y z cc)
  (setq l (distance '(0.0 0.0 0.0) d) d (mapcar '(lambda (v) (/ v l)) d) dz (caddr d))
  (cond ((> dz 0.999999) (ccx:ident))
        ((< dz -0.999999) (ccx:mrotx pi))
        (T (setq ax (list (- (cadr d)) (car d) 0.0) l (distance '(0.0 0.0 0.0) ax)
                 ax (mapcar '(lambda (v) (/ v l)) ax) an (atan l dz)
                 c (cos an) s (sin an) cc (- 1.0 c) x (car ax) y (cadr ax) z (caddr ax))
           (list (list (+ c (* x x cc)) (- (* x y cc) (* z s)) (+ (* x z cc) (* y s)) 0.0)
                 (list (+ (* y x cc) (* z s)) (+ c (* y y cc)) (- (* y z cc) (* x s)) 0.0)
                 (list (- (* z x cc) (* y s)) (+ (* z y cc) (* x s)) (+ c (* z z cc)) 0.0)
                 '(0.0 0.0 0.0 1.0)))))
(defun ccx:mkblock (name mat layer builder / bdef ms0 vol)
  ;; build solids INSIDE a new block definition using the c17 primitives (owner rebound)
  (setq bdef (vla-Add (vla-get-Blocks (ccx:doc)) (vlax-3d-point '(0.0 0.0 0.0)) name) ms0 (ccx:ms) *c211-ms* bdef vol 0.0)
  (foreach s (apply builder nil)
    (ccx:set-mat s mat) (vla-put-Layer s layer) (setq vol (+ vol (vla-get-Volume s))))
  (setq *c211-ms* ms0)
  (setq *ccx-blockvol* (cons (cons name vol) *ccx-blockvol*))
  name)
(defun ccx:blockvol (name) (cdr (assoc name *ccx-blockvol*)))
(defun ccx:register (name matkey vol group) (setq *ccx-parts* (cons (list name matkey vol group) *ccx-parts*)))

;;; ------------------------------ airframe block definitions -----------------
(defun ccx:airframe-blocks (/ pl pw ph tw)   ; AutoLISP symbols are case-insensitive: never reuse a name as W and w
  (setq pl (car CCX_POD) pw (cadr CCX_POD) ph (caddr CCX_POD) tw CCX_POD_WALL)
  (ccx:layer "CCX_AIRFRAME" 8) (ccx:layer "CCX_FUSELAGE" 9) (ccx:layer "CCX_BATTERY" 250) (ccx:layer "CCX_ELECTRONICS" 3)
  (ccx:layer "CCX_GEAR" 8) (ccx:layer "CCX_CABLES" 250) (ccx:layer "CCX_ARROWS" 30) (ccx:layer "CCX_GROUND" 253)
  ;; longitudinal square tube along X, centred
  (ccx:mkblock "CCX_BEAM_LONG" "CCX_CFRP_twill" "CCX_AIRFRAME"
    '(lambda (/ s) (setq s (c211:box (- (ccx:xend)) (- (/ CCX_BEAM 2.0)) (- (/ CCX_BEAM 2.0)) (* 2.0 (ccx:xend)) CCX_BEAM CCX_BEAM))
       (list (ccx:sub s (c211:box (- -1.0 (ccx:xend)) (- (- (/ CCX_BEAM 2.0) CCX_BEAM_T)) (- (- (/ CCX_BEAM 2.0) CCX_BEAM_T))
                                 (+ (* 2.0 (ccx:xend)) 2.0) (- CCX_BEAM (* 2 CCX_BEAM_T)) (- CCX_BEAM (* 2 CCX_BEAM_T)))))))
  ;; round cross beam along +Y from 0 to the ladder width (between the beam faces)
  (ccx:mkblock "CCX_BEAM_CROSS" "CCX_CFRP_twill" "CCX_AIRFRAME"
    '(lambda () (list (ccx:cyl-between (list 0.0 0.0 0.0) (list 0.0 (- (ccx:ybeam-out) (ccx:ybeam-in) CCX_BEAM) 0.0) CCX_XB_RO))))
  (ccx:hollow "CCX_BEAM_CROSS" CCX_XB_RI '(0.0 -1.0 0.0) (list 0.0 (+ (- (ccx:ybeam-out) (ccx:ybeam-in) CCX_BEAM) 1.0) 0.0))
  ;; fuselage cross tube along Y between the two inboard beams
  (ccx:mkblock "CCX_TUBE_FUSE" "CCX_CFRP_twill" "CCX_AIRFRAME"
    '(lambda () (list (ccx:cyl-between (list 0.0 (- (- (ccx:ybeam-in) (/ CCX_BEAM 2.0))) 0.0) (list 0.0 (- (ccx:ybeam-in) (/ CCX_BEAM 2.0)) 0.0) CCX_FT_RO))))
  (ccx:hollow "CCX_TUBE_FUSE" CCX_FT_RI (list 0.0 (- -1.0 (- (ccx:ybeam-in) (/ CCX_BEAM 2.0))) 0.0) (list 0.0 (+ 1.0 (- (ccx:ybeam-in) (/ CCX_BEAM 2.0))) 0.0))
  ;; pod shell (2-ply CFRP, 1 mm equivalent), closed box
  (ccx:mkblock "CCX_POD" "CCX_CFRP_twill" "CCX_FUSELAGE"
    '(lambda (/ s) (setq s (c211:box (- (/ pl 2.0)) (- (/ pw 2.0)) (- (/ ph 2.0)) pl pw ph))
       (list (ccx:sub s (c211:box (- tw (/ pl 2.0)) (- tw (/ pw 2.0)) (- tw (/ ph 2.0)) (- pl (* 2 tw)) (- pw (* 2 tw)) (- ph (* 2 tw)))))))
  (ccx:mkblock "CCX_BATTERY" "CCX_LiPo" "CCX_BATTERY"
    '(lambda () (list (c211:box (- (/ (car CCX_BATT) 2.0)) (- (/ (cadr CCX_BATT) 2.0)) (- (/ (caddr CCX_BATT) 2.0)) (car CCX_BATT) (cadr CCX_BATT) (caddr CCX_BATT)))))
  (ccx:mkblock "CCX_FC" "CCX_PCB" "CCX_ELECTRONICS" '(lambda () (list (c211:box -18.0 -18.0 -5.0 36.0 36.0 10.0))))
  (ccx:mkblock "CCX_PDB" "CCX_PCB" "CCX_ELECTRONICS" '(lambda () (list (c211:box -20.0 -20.0 -4.0 40.0 40.0 8.0))))
  (ccx:mkblock "CCX_RX" "CCX_PCB" "CCX_ELECTRONICS" '(lambda () (list (c211:box -12.5 -7.5 -3.0 25.0 15.0 6.0))))
  (ccx:mkblock "CCX_ESC" "CCX_PCB" "CCX_ELECTRONICS" '(lambda () (list (c211:box -17.5 -6.5 -3.0 35.0 13.0 6.0))))   ; iFlight BLITZ E55 ~35 x 13
  (ccx:mkblock "CCX_GPS" "CCX_PCB" "CCX_ELECTRONICS"
    '(lambda () (list (c211:cyl 0.0 0.0 0.0 4.0 80.0) (c211:cyl 0.0 0.0 80.0 30.0 12.0))))
  (ccx:mkblock "CCX_SKID" "CCX_CFRP_twill" "CCX_GEAR"
    '(lambda () (list (ccx:cyl-between '(-420.0 0.0 0.0) '(420.0 0.0 0.0) CCX_SKID_RO))))
  (ccx:hollow "CCX_SKID" CCX_SKID_RI '(-421.0 0.0 0.0) '(421.0 0.0 0.0))
  (ccx:mkblock "CCX_LEG" "CCX_CFRP_twill" "CCX_GEAR"
    '(lambda () (list (c211:cyl 0.0 0.0 0.0 CCX_LEG_RO (ccx:leg-len)))))
  (ccx:hollow "CCX_LEG" CCX_LEG_RI '(0.0 0.0 -1.0) (list 0.0 0.0 (+ (ccx:leg-len) 1.0)))
  (ccx:mkblock "CCX_FOOT" "CCX_Rubber" "CCX_GEAR" '(lambda () (list (ccx:cyl-between '(0.0 0.0 0.0) '(15.0 0.0 0.0) CCX_SKID_RO))))
  ;; washer plate at each plate pad: the standoff (dia 6) passes through its hole
  (ccx:mkblock "CCX_BRACKET" "CCX_Al6061_brushed" "CCX_AIRFRAME"
    '(lambda (/ s) (setq s (c211:box -12.0 -1.5 -12.0 24.0 3.0 24.0))
       (list (ccx:sub s (ccx:cyl-between '(0.0 -2.0 0.0) '(0.0 2.0 0.0) 3.6)))))
  ;; v21.1 spacer post (Al, along +Y from its base): strut-foot top -> outboard beam underside, M3 through-bolt
  (ccx:mkblock "CCX_POST" "CCX_Al6061_brushed" "CCX_AIRFRAME"
    '(lambda () (list (ccx:cyl-between '(0.0 0.0 0.0) (list 0.0 CCX_POST_H 0.0) CCX_POST_R))))
  ;; cables for the FL corner (ESC -> inboard beam top -> parallel to the lower standoff, 18 mm inboard of
  ;; the pad so it clears the plate arms -> outboard of the plate -> motor; FC -> servo)
  (ccx:mkblock "CCX_CABLES" "CCX_Cable" "CCX_CABLES"
    '(lambda (/ xs yi yo zc e1 e2 e3 e4 sv)
       (setq xs (- CCX_XF (ccx:xpad) 18.0) yi (+ (ccx:ybeam-in) (/ CCX_BEAM 2.0)) yo (+ CCX_YC (- (ccx:zhi) CCX_ZMID) 6.0) zc (+ CCX_ZBEAM 12.0)
             e1 (list CCX_XF (ccx:ybeam-in) (+ CCX_ZBEAM (/ CCX_BEAM 2.0) 10.0)) e2 (list xs (ccx:ybeam-in) zc) e3 (list xs yo zc)
             e4 (list (- CCX_XF (* C211_MOTOR_DIST (cos (ccx:rad C211_MOTOR_ANG))) 25.0) yo (- (* C211_MOTOR_DIST (sin (ccx:rad C211_MOTOR_ANG))) 8.0))
             sv (list (- CCX_XF 33.0) (+ CCX_YC (- (ccx:zlo) CCX_ZMID) -30.0 -2.0) -8.0))
       (list (ccx:cyl-between e1 e2 2.0) (ccx:cyl-between e2 e3 2.0) (ccx:cyl-between e3 e4 2.0)
             (ccx:cyl-between (list (/ (car CCX_POD) 2.0) 0.0 (- CCX_POD_Z 20.0)) sv 1.5))))
  (ccx:mkblock "CCX_GROUND" "CCX_Concrete" "CCX_GROUND" '(lambda () (list (c211:box -1400.0 -1000.0 -11.0 2800.0 2000.0 10.0))))
  T)
(defun ccx:leg-len () (- (+ CCX_ZBEAM (- CCX_XB_RO)) (+ CCX_GROUND (* 2.0 CCX_SKID_RO)) 1.0))   ; cross-beam bottom to skid top
(defun ccx:hollow (name ri p1 p2 / bdef ms0 s core mat lay)
  ;; subtract a bore (radius ri, from p1 to p2, slightly longer than the tube) from the first solid of a block.
  ;; A boolean resets the solid's material to ByLayer, so it is re-applied afterwards.
  (setq bdef (vla-Item (vla-get-Blocks (ccx:doc)) name) ms0 (ccx:ms) *c211-ms* bdef)
  (vlax-for o bdef (if (and (not s) (= (vla-get-ObjectName o) "AcDb3dSolid")) (setq s o)))
  (setq mat (vla-get-Material s) lay (vla-get-Layer s) core (ccx:cyl-between p1 p2 ri))
  (ccx:sub s core)
  (ccx:set-mat s mat) (vla-put-Layer s lay)
  (setq *c211-ms* ms0)
  (setq *ccx-blockvol* (subst (cons name (vla-get-Volume s)) (assoc name *ccx-blockvol*) *ccx-blockvol*))
  name)

;;; ------------------------------ instances ----------------------------------
;; *ccx-cur* = (handle . inverse-of-applied-4x4) per reference. Reset only by ccx:build,
;; never at load time: reloading this file after a build must not forget the applied poses.
(defun ccx:cur-inv (ref) (cdr (assoc (vla-get-Handle ref) *ccx-cur*)))
(defun ccx:setcur (ref minv / h) (setq h (vla-get-Handle ref))
  (if (assoc h *ccx-cur*) (setq *ccx-cur* (subst (cons h minv) (assoc h *ccx-cur*) *ccx-cur*)) (setq *ccx-cur* (cons (cons h minv) *ccx-cur*))))
(defun ccx:apply-gen (ref m minv / c) ; move a reference to the ABSOLUTE matrix m (minv = its inverse)
  (setq c (ccx:cur-inv ref))
  (vla-TransformBy ref (ccx:tm (if c (ccx:mmul m c) m)))
  (ccx:setcur ref minv))
(defun ccx:apply (ref m) (ccx:apply-gen ref m (ccx:minv m)))   ; rigid (rotation/reflection + translation) only
(defun ccx:insert (key part block layer home dv matkey / ref)
  ;; home = placement 4x4 in the body frame (module placement for module parts); dv = explode direction (body, mm at factor 1)
  (setq ref (vla-InsertBlock (ccx:ms) (vlax-3d-point '(0.0 0.0 0.0)) block 1.0 1.0 1.0 0.0))
  (vla-put-Layer ref layer)
  (setq *ccx-refs* (cons (list ref key part home dv) *ccx-refs*))
  (if matkey (ccx:register (strcat key ":" part) matkey (ccx:blockvol block) "airframe"))
  ref)
(defun ccx:ref (key part) ; -> the block reference OBJECT of a part
  (car (car (vl-remove-if-not '(lambda (r) (and (= (cadr r) key) (= (caddr r) part))) *ccx-refs*))))
(defun ccx:sym (key) ; body-frame symmetry transform that maps the FL-corner airframe parts to module key's corner
  (cond ((= key "FL") (ccx:ident)) ((= key "FR") (ccx:mscale 1.0 -1.0 1.0)) ((= key "AL") (ccx:mscale -1.0 1.0 1.0)) (T (ccx:mscale -1.0 -1.0 1.0))))

(defun ccx:insert-all (/ k i xe yi yo zb)
  (setq xe (ccx:xend) yi (ccx:ybeam-in) yo (ccx:ybeam-out) zb CCX_ZBEAM)
  ;; modules
  (foreach m CCX_MODS
    (setq k (car m))
    (ccx:layer (strcat "CCX_MOD_" k) 251)
    (foreach pp (ccx:module-part-poses 0.0 0.0)
      (ccx:insert k (car pp) (ccx:part-block (car pp)) (strcat "CCX_MOD_" k) (ccx:mod-M k) nil nil))
    (ccx:insert k "ARROW" "CCX_ARROW" "CCX_ARROWS" (ccx:ident) nil nil)
    ;; per-corner airframe parts via the symmetry of the layout
    (ccx:insert k "ESC" "CCX_ESC" "CCX_ELECTRONICS" (ccx:mmul (ccx:sym k) (ccx:mtrans CCX_XF yi (+ zb (/ CCX_BEAM 2.0) 4.0))) (ccx:mvec (ccx:sym k) '(0.0 0.0 120.0)) "PCB")
    (ccx:insert k "CABLES" "CCX_CABLES" "CCX_CABLES" (ccx:sym k) (ccx:mvec (ccx:sym k) '(0.0 0.0 60.0)) "CABLE")
    (setq i 0)
    (foreach bx (list (- CCX_XF (ccx:xpad)) (+ CCX_XF (ccx:xpad)))
      (foreach by (list (+ CCX_YC (- (ccx:zlo) CCX_ZMID) C211_PLATE_T_LO 1.5) (- (+ CCX_YC (- (ccx:zhi) CCX_ZMID)) C211_PLATE_T 1.5))
        (ccx:insert k (strcat "BRACKET_" (itoa i)) "CCX_BRACKET" "CCX_AIRFRAME" (ccx:mmul (ccx:sym k) (ccx:mtrans bx by zb))
                    (ccx:mvec (ccx:sym k) (list 0.0 (if (< by CCX_YC) -60.0 60.0) 0.0)) "AL")
        (setq i (1+ i)))
      (ccx:insert k (strcat "POST_" (itoa (if (< bx CCX_XF) 0 1))) "CCX_POST" "CCX_AIRFRAME" (ccx:mmul (ccx:sym k) (ccx:mtrans bx (ccx:ypost) zb))
                  (ccx:mvec (ccx:sym k) '(0.0 120.0 0.0)) "AL")))
  ;; ladders: 2 long beams + 3 cross beams per side
  (foreach side (list (list "L" 1.0) (list "R" -1.0))
    (ccx:insert "AF" (strcat "BEAM_IN_" (car side)) "CCX_BEAM_LONG" "CCX_AIRFRAME" (ccx:mtrans 0.0 (* (cadr side) yi) zb) (list 0.0 (* (cadr side) 120.0) 0.0) "CFRP")
    (ccx:insert "AF" (strcat "BEAM_OUT_" (car side)) "CCX_BEAM_LONG" "CCX_AIRFRAME" (ccx:mtrans 0.0 (* (cadr side) yo) zb) (list 0.0 (* (cadr side) 240.0) 0.0) "CFRP")
    (foreach cx (list (- xe) 0.0 xe)
      (ccx:insert "AF" (strcat "XBEAM_" (car side) (rtos cx 2 0)) "CCX_BEAM_CROSS" "CCX_AIRFRAME"
                  (ccx:mmul (ccx:mtrans cx (* (cadr side) (+ yi (/ CCX_BEAM 2.0))) zb) (if (< (cadr side) 0.0) (ccx:mrotz pi) (ccx:ident)))
                  (list 0.0 (* (cadr side) 180.0) -80.0) "CFRP")
      ;; landing-gear leg under each cross beam at the skid track
      (ccx:insert "AF" (strcat "LEG_" (car side) (rtos cx 2 0)) "CCX_LEG" "CCX_GEAR"
                  (ccx:mtrans cx (* (cadr side) CCX_SKID_Y) (- CCX_GROUND (* -2.0 CCX_SKID_RO) 0.5)) (list 0.0 (* (cadr side) 60.0) -150.0) "CFRP"))
    (ccx:insert "AF" (strcat "SKID_" (car side)) "CCX_SKID" "CCX_GEAR" (ccx:mtrans 0.0 (* (cadr side) CCX_SKID_Y) (+ CCX_GROUND CCX_SKID_RO)) (list 0.0 (* (cadr side) 60.0) -250.0) "CFRP")
    (ccx:insert "AF" (strcat "FOOT_F_" (car side)) "CCX_FOOT" "CCX_GEAR" (ccx:mtrans 420.0 (* (cadr side) CCX_SKID_Y) (+ CCX_GROUND CCX_SKID_RO)) (list 80.0 (* (cadr side) 60.0) -250.0) "RUBBER")
    (ccx:insert "AF" (strcat "FOOT_A_" (car side)) "CCX_FOOT" "CCX_GEAR" (ccx:mmul (ccx:mtrans -420.0 (* (cadr side) CCX_SKID_Y) (+ CCX_GROUND CCX_SKID_RO)) (ccx:mrotz pi)) (list -80.0 (* (cadr side) 60.0) -250.0) "RUBBER"))
  ;; fuselage
  (foreach fx '(-120.0 120.0)
    (ccx:insert "AF" (strcat "TUBE_FUSE_" (rtos fx 2 0)) "CCX_TUBE_FUSE" "CCX_AIRFRAME" (ccx:mtrans fx 0.0 zb) '(0.0 0.0 -60.0) "CFRP"))
  (ccx:insert "AF" "POD" "CCX_POD" "CCX_FUSELAGE" (ccx:mtrans 0.0 0.0 CCX_POD_Z) '(0.0 0.0 260.0) "CFRP")
  (ccx:insert "AF" "BATTERY" "CCX_BATTERY" "CCX_BATTERY" (ccx:mtrans 0.0 0.0 (+ CCX_POD_Z (- (/ (caddr CCX_POD) 2.0)) CCX_POD_WALL 1.0 (/ (caddr CCX_BATT) 2.0))) '(0.0 0.0 420.0) "LIPO")
  (ccx:insert "AF" "FC" "CCX_FC" "CCX_ELECTRONICS" (ccx:mtrans 0.0 0.0 (+ CCX_POD_Z (- (/ (caddr CCX_POD) 2.0)) CCX_POD_WALL 1.0 (caddr CCX_BATT) 6.0)) '(0.0 0.0 560.0) "PCB")
  (ccx:insert "AF" "PDB" "CCX_PDB" "CCX_ELECTRONICS" (ccx:mtrans 100.0 0.0 (+ CCX_POD_Z (- (/ (caddr CCX_POD) 2.0)) CCX_POD_WALL 5.0)) '(60.0 0.0 480.0) "PCB")
  (ccx:insert "AF" "RX" "CCX_RX" "CCX_ELECTRONICS" (ccx:mtrans -100.0 0.0 (+ CCX_POD_Z (- (/ (caddr CCX_POD) 2.0)) CCX_POD_WALL 4.0)) '(-60.0 0.0 480.0) "PCB")
  (ccx:insert "AF" "GPS" "CCX_GPS" "CCX_ELECTRONICS" (ccx:mtrans -60.0 0.0 (+ CCX_POD_Z (/ (caddr CCX_POD) 2.0))) '(0.0 0.0 360.0) "PCB")
  (ccx:insert "WORLD" "GROUND" "CCX_GROUND" "CCX_GROUND" (ccx:ident) nil nil)
  (length *ccx-refs*))

;;; ------------------------------ pose ---------------------------------------
;; state: (body4x4 thetas(4, rad) eccs(4, deg) thrusts(4, N or nil) explode-factor)
(defun ccx:body (p yaw pitch roll) ; body pose: position (world mm), angles deg
  (ccx:mmul* (list (ccx:mtrans (car p) (cadr p) (caddr p)) (ccx:mrotz (ccx:rad yaw)) (ccx:mroty (ccx:rad (- pitch))) (ccx:mrotx (ccx:rad roll)))))
(defun ccx:pose (body thetas eccs thrusts xf / i k pp m d L tv ex)
  (setq *ccx-state* (list body thetas eccs thrusts xf) i 0 ex (if xf xf 0.0))
  (foreach mdef CCX_MODS
    (setq k (car mdef))
    (foreach pp (ccx:module-part-poses (nth i thetas) (nth i eccs))
      (setq m (ccx:mmul* (list body (ccx:explode-shift k (car pp) ex) (ccx:mod-M k) (cdr pp))))
      (ccx:apply (ccx:ref k (car pp)) m))
    ;; thrust arrow: direction from the eccentric angle through ccx:thrust-dir, length from the thrust
    (setq tv (if thrusts (nth i thrusts) 0.0) d (ccx:thrust-dir k (nth i eccs)) L (if (> tv 0.05) (+ 40.0 (* 12.0 tv)) 0.001))
    (setq m (ccx:mmul* (list body (ccx:mtrans (car (ccx:mod-C k)) (cadr (ccx:mod-C k)) (caddr (ccx:mod-C k))) (ccx:align-z d))))
    ;; block references may only be scaled uniformly through TransformBy: unit arrow x L (thickness scales too)
    (ccx:apply-gen (ccx:ref k "ARROW") (ccx:mmul m (ccx:mscale L L L)) (ccx:mmul (ccx:mscale (/ 1.0 L) (/ 1.0 L) (/ 1.0 L)) (ccx:minv m)))
    (setq i (1+ i)))
  ;; airframe (key "AF") and the per-corner parts (ESC, cables, brackets: module key + explode vector) follow the body
  (foreach r *ccx-refs*
    (if (and (/= (cadr r) "WORLD") (or (= (cadr r) "AF") (nth 4 r)))
      (ccx:apply (car r) (ccx:mmul* (list body (if (and (nth 4 r) (> ex 0.0)) (ccx:mtrans (* ex (car (nth 4 r))) (* ex (cadr (nth 4 r))) (* ex (caddr (nth 4 r)))) (ccx:ident)) (nth 3 r))))))
  T)
(defun ccx:explode-shift (k part ex / v)
  ;; exploded view: module FL opens along its axis and radially; the other modules move outboard
  (if (<= ex 0.0) (ccx:ident)
    (progn
      (setq v (cond ((/= k "FL") (list 0.0 (if (> (cadr (ccx:mod-C k)) 0.0) 250.0 -250.0) 0.0))
                    ((= part "FRAME") '(0.0 0.0 0.0))
                    ((= part "CAGE") '(0.0 200.0 0.0))
                    ((= part "TT") '(0.0 -260.0 0.0))
                    ((wcmatch part "ROD_#") (list 0.0 -380.0 (* -40.0 (atoi (substr part 5)))))
                    ((wcmatch part "BLADE_#") (list (* 220.0 (cos (* (1- (atoi (substr part 7))) (/ pi 2.0)))) 420.0 (* 220.0 (sin (* (1- (atoi (substr part 7))) (/ pi 2.0))))))
                    (T '(0.0 0.0 0.0))))
      (ccx:mtrans (* ex (car v)) (* ex (cadr v)) (* ex (caddr v))))))
(defun ccx:landed-body () (ccx:body (list 0.0 0.0 (- CCX_GROUND)) 0.0 0.0 0.0))
(defun ccx:hover-eccs () (mapcar '(lambda (m) (ccx:ecc-for-thrust (car m) 0.0)) CCX_MODS))

;;; ------------------------------ build --------------------------------------
(defun ccx:build (/ t0 st)
  ;; every stage is wrapped so that a failure shows up as a nil / error entry in the result
  ;; (AutoLISP reports no error object once a (command ...) has run in the same evaluation)
  (setq t0 (getvar "DATE"))
  (c211:init)
  (setq *ccx-refs* nil *ccx-cur* nil *ccx-parts* nil *ccx-blockvol* nil *ccx-state* nil)
  (ccx:erase-all)
  (setq st (list (cons "materials" (ccx:stage 'ccx:materials nil))))
  (setq st (append st (list (cons "module-blocks" (ccx:stage 'ccx:make-module-blocks nil)))))
  (setq st (append st (list (cons "airframe-blocks" (ccx:stage 'ccx:airframe-blocks nil)))))
  (setq st (append st (list (cons "inserts" (ccx:stage 'ccx:insert-all nil)))))
  (setq st (append st (list (cons "pose" (ccx:stage 'ccx:pose (list (ccx:landed-body) '(0.0 0.0 0.0 0.0) (ccx:hover-eccs) nil 0.0))))))
  (vla-ZoomExtents (vlax-get-acad-object))
  (append (list "built" (cons "refs" (length *ccx-refs*)) (cons "seconds" (* 86400.0 (- (getvar "DATE") t0)))) st))
(defun ccx:stage (fn args / r)
  (setq r (vl-catch-all-apply fn args))
  (cond ((vl-catch-all-error-p r) (strcat "ERROR: " (vl-catch-all-error-message r))) ((null r) "FAILED (nil)") (T r)))
(defun ccx:erase-all (/ ss)
  ;; erase every CCX / C17 entity in model space through ActiveX (no (command), so later errors stay visible), then purge
  (vlax-for o (ccx:ms) (if (wcmatch (vla-get-Layer o) "CCX_*,C211_MODEL") (vl-catch-all-apply 'vla-Delete (list o))))
  (repeat 3 (vl-catch-all-apply '(lambda () (vla-PurgeAll (ccx:doc))))))

;;; ------------------------------ commands -----------------------------------
(defun c:CCX_BUILD () (princ (vl-prin1-to-string (ccx:build))) (princ))
(defun c:CCX_POSE (/ b th ec)
  (if (and (setq th (getreal "\nRotor angle (deg) <0>: ")) (setq ec (getreal "\nThrust tilt forward (deg) <0>: ")))
    (ccx:pose (if *ccx-state* (car *ccx-state*) (ccx:landed-body)) (list (ccx:rad th) (ccx:rad th) (ccx:rad th) (ccx:rad th))
              (mapcar '(lambda (m) (ccx:ecc-for-thrust (car m) ec)) CCX_MODS) '(8.0 8.0 8.0 8.0) 0.0))
  (princ))
(defun c:CCX_EXPLODE (/ f)
  (setq f (getreal "\nExplode factor (0 = assembled, 1 = exploded) <1>: "))
  (if (not f) (setq f 1.0))
  (ccx:pose (ccx:landed-body) '(0.0 0.0 0.0 0.0) (ccx:hover-eccs) nil f)
  (princ))
