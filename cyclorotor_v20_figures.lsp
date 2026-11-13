;;; ===========================================================================
;;; CYCLOROTOR_V20_FIGURES.LSP - report figures from the v20 model (-PLOT to PNG, white sheet)
;;; Needs cyclorotor_v20.lsp loaded. Builds in the ACTIVE drawing (use a scratch
;;; drawing: it does not touch cad/cyclorotor_v20.* exports). No RENDER, no keystrokes.
;;;   (c20f:views dir)      -> v20_iso/top/front/pitch_mechanism/vectoring_*/exploded.png
;;;   (c20f:assembly dir)   -> v20_asm_01..07.png (manufacturing_assembly_plan.md section 5)
;;;   (c20f:section dir)    -> v20_section_drive.png (half-section through the shaft axis)
;;;   (c20f:arch dir)       -> v20_architecture_base.png + anchor pixels for the callouts
;;; ===========================================================================
(vl-load-com)

;; assembly steps: (file-suffix  new-part pattern) in build order; cumulative
(setq C20F_STEPS
  '(("01" "Blade_*,Spar_*")
    ("02" "UpperSpider,LowerSpider,UpperHub,LowerHub,MainShaft,PivotBushing_*,BossDoubler_*,ShaftPulley*")
    ("03" "Crank_*,CrankPin_*,Rod_*,RodBrg*")
    ("04" "UpperSidePlate,MotorPad*,BearingCartridge,StrutCollar,MainBearing_*,Motor_*,MotorRiser,MotorPulley*")
    ("05" "LowerSidePlate,TurntableSpigot,TurntableBearing_*,VectorTurntable*,TurntableInsert*,EccentricPin,VectorServo*,ServoPinion*,ServoOutputShaft")
    ("06" "Standoff_*,StrutFoot_*,Strut_*")
    ("07" "")))

;; v20 figures are PLOTTED (PublishToWeb PNG.pc3, 1600 x 1280 px, white sheet, shade "As
;; displayed") instead of PNGOUT: higher resolution and a white background without touching
;; the AutoCAD display preferences. MODE 'FIT plots a window around the visible solids,
;; 'DISPLAY plots the current view (zoomed close-ups and the section copies).
(setq C20F_PNG_DEVICE "PublishToWeb PNG.pc3" C20F_PNG_SIZE "Sun Hi-Res (1600.00 x 1280.00 Pixels)")

(defun c20f:fitwin (/ mn mx b p d pad)
  ;; display-coordinate extents of all visible C20 solids -> two UCS points for -PLOT _W
  (foreach r *c20-objs*
    (if (= (vla-get-Visible (car r)) :vlax-true)
      (progn (setq b (c20:bb (car r)))
             (foreach x (list (car (car b)) (car (cadr b)))
               (foreach y (list (cadr (car b)) (cadr (cadr b)))
                 (foreach z (list (caddr (car b)) (caddr (cadr b)))
                   (setq d (trans (list x y z) 0 2)
                         mn (if mn (list (min (car mn) (car d)) (min (cadr mn) (cadr d))) (list (car d) (cadr d)))
                         mx (if mx (list (max (car mx) (car d)) (max (cadr mx) (cadr d))) (list (car d) (cadr d))))))))))
  (setq pad (* 0.03 (max (- (car mx) (car mn)) (- (cadr mx) (cadr mn)))))
  ;; plotted window in display coordinates, used by c20f:pix for callout anchors
  (setq *c20f-win* (list (- (car mn) pad) (- (cadr mn) pad) (+ (car mx) pad) (+ (cadr mx) pad)))
  (list (trans (list (- (car mn) pad) (- (cadr mn) pad) 0.0) 2 1)
        (trans (list (+ (car mx) pad) (+ (cadr mx) pad) 0.0) 2 1)))

(defun c20f:shot (path mode / w fd bg r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") bg (getvar "BACKGROUNDPLOT"))
  (setvar "FILEDIA" 0) (setvar "BACKGROUNDPLOT" 0)
  (if (= mode 'FIT)
    (progn (setq w (c20f:fitwin))
           (command "_.-PLOT" "_Y" "Model" C20F_PNG_DEVICE C20F_PNG_SIZE "_L" "_N" "_W" (car w) (cadr w)
                    "_F" "_C" "_Y" "acad.ctb" "_N" "_A" path "_N" "_Y"))
    (progn
     (setq w (trans (getvar "VIEWCTR") 1 2)
           *c20f-win* (list (- (car w) (* 0.5 (getvar "VIEWSIZE") (/ (car (getvar "SCREENSIZE")) (cadr (getvar "SCREENSIZE")))))
                            (- (cadr w) (* 0.5 (getvar "VIEWSIZE")))
                            (+ (car w) (* 0.5 (getvar "VIEWSIZE") (/ (car (getvar "SCREENSIZE")) (cadr (getvar "SCREENSIZE")))))
                            (+ (cadr w) (* 0.5 (getvar "VIEWSIZE")))))
    (command "_.-PLOT" "_Y" "Model" C20F_PNG_DEVICE C20F_PNG_SIZE "_L" "_N" "_D"
             "_F" "_C" "_Y" "acad.ctb" "_N" "_A" path "_N" "_Y")))
  (setq r (c20:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "BACKGROUNDPLOT" bg)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c20f:png (dir name) (c20f:shot (strcat dir name) 'FIT))

(defun c20f:views (dir / o mv n)
  ;; iso / top / front / exploded / pitch-mechanism close-up / vectoring at 0, 90, 180, 270
  (c20:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c20:cmd-clean)
  (foreach v (list (list "iso" '(1.0 -1.0 0.8)) (list "top" '(0.0 0.0 1.0)) (list "front" '(0.0 -1.0 0.0)))
    (c20:view (cadr v))
    (setq o (cons (c20f:png dir (strcat "v20_" (car v) ".png")) o)))
  (c20:view '(1.0 -1.2 -0.7))
  (vla-ZoomCenter (vlax-get-acad-object) (vlax-3d-point '(0.0 0.0 -35.0)) 170.0)
  (setq o (cons (c20f:shot (strcat dir "v20_pitch_mechanism.png") 'DISPLAY) o))
  (foreach a '(0.0 90.0 180.0 270.0)
    (setq C20_ECC_ANG a)
    (c20:build 0.0)
    (foreach r *c20-objs*
      (if (not (wcmatch (cadr r) "Rod*,Crank*,EccentricPin,VectorTurntable*,TurntableInsert*,ServoPinion*,Spar_*,TurntableSpigot"))
        (vla-put-Visible (car r) :vlax-false)))
    (c20:view '(0.0 -0.25 1.0))
    (setq o (cons (c20f:png dir (strcat "v20_vectoring_" (itoa (fix a)) ".png")) o)))
  (setq C20_ECC_ANG 0.0)
  (c20:build 0.0)
  (defun mv (ob dz) (vla-Move ob (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point (list 0.0 0.0 dz))))
  (foreach r *c20-objs*
    (setq n (cadr r))
    (cond ((wcmatch n "ShaftPulley*,MotorPulley*") (mv (car r) 200.0))
          ((wcmatch n "MainBearing*,Motor_*,StrutCollar") (mv (car r) 150.0))
          ((wcmatch n "BearingCartridge,MotorRiser") (mv (car r) 110.0))
          ((wcmatch n "UpperSidePlate,MotorPad*,StrutFoot_*") (mv (car r) 70.0))
          ((wcmatch n "UpperSpider,UpperHub") (mv (car r) 35.0))
          ((wcmatch n "LowerSpider,LowerHub,BossDoubler_*") (mv (car r) -20.0))
          ((wcmatch n "Crank_*,CrankPin_*") (mv (car r) -45.0))
          ((wcmatch n "Rod_*,RodBrg*") (mv (car r) -75.0))
          ((wcmatch n "EccentricPin") (mv (car r) -100.0))
          ((wcmatch n "VectorTurntable*,TurntableInsert*,ServoPinion*") (mv (car r) -125.0))
          ((wcmatch n "TurntableBearing*,TurntableSpigot") (mv (car r) -150.0))
          ((wcmatch n "LowerSidePlate,ServoOutputShaft") (mv (car r) -180.0))
          ((wcmatch n "VectorServo*") (mv (car r) -220.0))
          ((wcmatch n "Standoff_*,Strut_*") (vla-put-Visible (car r) :vlax-false))))
  (c20:view '(1.0 -1.0 0.5))
  (setq o (cons (c20f:png dir "v20_exploded.png") o))
  (c20:build 0.0)
  (reverse o))

(defun c20f:assembly (dir / done out n)
  ;; step k: earlier parts light grey, new parts orange, later parts hidden; step 07 = final
  ;; assembly in the model colours. Same iso view for every step.
  (c20:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c20:cmd-clean)
  (setq done "")
  (foreach s C20F_STEPS
    (foreach r *c20-objs*
      (setq n (cadr r))
      (cond ((= (cadr s) "") (vla-put-Visible (car r) :vlax-true))
            ((wcmatch n (cadr s)) (vla-put-Visible (car r) :vlax-true) (c20:rgb (car r) 255 140 0))
            ((and (/= done "") (wcmatch n done)) (vla-put-Visible (car r) :vlax-true) (c20:rgb (car r) 175 178 185))
            (T (vla-put-Visible (car r) :vlax-false))))
    (if (= (cadr s) "") (c20:build 0.0))
    (c20:view '(1.0 -1.0 0.6))
    (setq out (cons (c20f:png dir (strcat "v20_asm_" (car s) ".png")) out))
    (if (/= (cadr s) "") (setq done (if (= done "") (cadr s) (strcat done "," (cadr s))))))
  (c20:build 0.0)
  (reverse out))

(defun c20f:section (dir / a p1 p2 p3 cp keep r zc)
  ;; copies of the drive-end parts sliced by the vertical plane through the axis and the
  ;; motor (30 deg); originals hidden; view normal to the cut, looking at the cut faces
  (c20:build 0.0)
  (setq a (c20:rad C20_MOTOR_ANG)
        p1 (vlax-3d-point '(0.0 0.0 0.0)) p2 (vlax-3d-point (list (cos a) (sin a) 0.0)) p3 (vlax-3d-point '(0.0 0.0 1.0)))
  (setq keep nil)
  (foreach r *c20-objs*
    (if (wcmatch (cadr r) "MainShaft,UpperHub,UpperSpider,UpperSidePlate,MotorPad*,BearingCartridge,StrutCollar,MainBearing_*,ShaftPulley*,Motor_*,MotorRiser,MotorPulley*")
      (progn (setq cp (vla-Copy (car r)))
             (vl-catch-all-apply 'vla-SliceSolid (list cp p1 p2 p3 :vlax-false))
             (vla-put-Layer cp "0")
             (setq keep (cons cp keep))))
    (vla-put-Visible (car r) :vlax-false))
  (command "_.VSCURRENT" "_Realistic") (c20:cmd-clean)
  (c20:view (list (sin a) (- (cos a)) 0.0))
  (setq zc (+ (c20:zcart) (/ C20_CART_L 2.0)))
  (vla-ZoomCenter (vlax-get-acad-object) (vlax-3d-point (list (* 40.0 (cos a)) (* 40.0 (sin a)) (+ zc 2.0))) 150.0)
  (setq r (c20f:shot (strcat dir "v20_section_drive.png") 'DISPLAY))
  (foreach cp keep (vla-Delete cp))
  (c20:build 0.0)
  r)

(setq *c20f-win* nil C20F_PNG_W 1600.0 C20F_PNG_H 1280.0)
(defun c20f:pix (p / d c s w h x0 y0 x1 y1)
  ;; WCS point -> PNG pixel (x right, y down). After c20f:shot: the plotted window fitted and
  ;; centred on the 1600 x 1280 sheet; otherwise the PNGOUT viewport mapping
  (if *c20f-win*
    (progn (setq d (trans p 0 2) x0 (nth 0 *c20f-win*) y0 (nth 1 *c20f-win*) x1 (nth 2 *c20f-win*) y1 (nth 3 *c20f-win*)
                 s (min (/ C20F_PNG_W (- x1 x0)) (/ C20F_PNG_H (- y1 y0))))
           (list (+ (/ C20F_PNG_W 2.0) (* s (- (car d) (/ (+ x0 x1) 2.0))))
                 (- (/ C20F_PNG_H 2.0) (* s (- (cadr d) (/ (+ y0 y1) 2.0))))))
  (progn
  (setq d (trans p 0 2) c (trans (getvar "VIEWCTR") 1 2) s (/ (cadr (getvar "SCREENSIZE")) (getvar "VIEWSIZE"))
        w (car (getvar "SCREENSIZE")) h (cadr (getvar "SCREENSIZE")))
  (list (+ (/ w 2.0) (* s (- (car d) (car c)))) (- (/ h 2.0) (* s (- (cadr d) (cadr c))))))))

(defun c20f:arch (dir / st0 st3 q3 e zlo f out ttz zp m)
  ;; base iso screenshot + anchor pixels (written to v20_architecture_anchors.csv)
  (c20:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c20:cmd-clean)
  (c20:view '(1.0 -1.0 0.6))
  (setq out (c20f:png dir "v20_architecture_base.png"))
  (setq st3 (c20:blade-state 0.0 3) q3 (nth 4 st3) e (c20:E) ttz (c20:ttz) zp (c20:zv "plate_hi")
        zlo (c20:zlo) m (c20:pol C20_MOTOR_DIST (c20:rad C20_MOTOR_ANG)))
  (setq f (open (strcat dir "v20_architecture_anchors.csv") "w"))
  (write-line (strcat "label,px,py,size_w,size_h") f)
  (foreach a (list
               (list "Blades: 4 x NACA 0015, c 70, span 250, foam + CFRP" (list (car (cadr st3)) (- (cadr (cadr st3)) 0.0) 150.0))
               (list "Upper / lower spiders: CFRP sandwich, pivot circle 220" (list 55.0 -55.0 (+ (c20:zv "spd_hi") C20_SPD_T)))
               (list "Four-bar: 7075 cranks, dia 4 pins, 2 mm CFRP rods (684ZZ / MR85ZZ)" (list (car q3) (cadr q3) (c20:zv "crank")))
               (list "Eccentric turntable: PA-CF m0.8 68T + 6061 insert, slot e 10-16" (list 0.0 (- C20_TT_PR) (+ ttz C20_TT_T)))
               (list "Vectoring servo XL330-M288 + 15T pinion" (list (+ C20_TT_PR C20_PINION_R) -10.0 (- zlo 17.0)))
               (list "Side plates: CFRP sandwich, 3 arms" (list (* 120.0 (cos (c20:rad 330.0))) (* 120.0 (sin (c20:rad 330.0))) (+ zp C20_PLATE_T)))
               (list "Lower side plate" (list (* 120.0 (cos (c20:rad 330.0))) (* 120.0 (sin (c20:rad 330.0))) (+ zlo C20_PLATE_T)))
               (list "Motor V2812 KV925 on 11 mm pad + 16T pulley" (list (car m) (cadr m) (+ zp C20_MOTOR_SEAT 20.0)))
               (list "Belt drive 2MGT 9 mm, 72T/16T = 4.5:1 (belt not modelled)" (list 0.0 (- C20_PUL_R) (+ (c20:zbelt) 5.5)))
               (list "Main bearings 2 x 6802 at 50 mm in 6061 cartridge" (list 0.0 (- C20_CART_RO) (+ (c20:zcart) 30.0)))
               (list "Mounting interface: standoff bosses on plate arms (M3)" (list (* C20_STANDOFF_R (cos (c20:rad 330.0))) (* C20_STANDOFF_R (sin (c20:rad 330.0))) (+ zp C20_PLATE_T)))
               (list "Plate struts: 3 x CFRP 5x3, collar -> standoff tops" (list (* 100.0 (cos (c20:rad 330.0))) (* 100.0 (sin (c20:rad 330.0))) 302.0))
               (list "CFRP standoffs 6 x 4 (3 off)" (list (* C20_STANDOFF_R (cos (c20:rad 330.0))) (* C20_STANDOFF_R (sin (c20:rad 330.0))) 150.0)))
    (setq p (c20f:pix (cadr a)))
    (write-line (strcat "\"" (car a) "\"," (rtos (car p) 2 1) "," (rtos (cadr p) 2 1) ","
                        (rtos C20F_PNG_W 2 0) "," (rtos C20F_PNG_H 2 0)) f))
  (close f)
  out)
(princ "\ncyclorotor_v20_figures.lsp loaded")
(princ)
