;;; ===========================================================================
;;; CYCLOROTOR_V20_FIGURES.LSP - report figures from the v20 model (-PLOT to PNG, white sheet)
;;; Needs cyclorotor_v21_1.lsp loaded. Builds in the ACTIVE drawing (use a scratch
;;; drawing: it does not touch cad/cyclorotor_v21_1.* exports). No RENDER, no keystrokes.
;;;   (c211f:views dir)      -> v21_iso/top/front/pitch_mechanism/vectoring_*/exploded.png
;;;   (c211f:assembly dir)   -> v21_asm_01..07.png (manufacturing_assembly_plan.md section 5)
;;;   (c211f:section dir)    -> v21_section_drive.png (half-section through the shaft axis)
;;;   (c211f:arch dir)       -> v21_architecture_base.png + anchor pixels for the callouts
;;; ===========================================================================
(vl-load-com)

;; assembly steps: (file-suffix  new-part pattern) in build order; cumulative
(setq C211F_STEPS
  '(("01" "Blade_*,Spar_*")
    ("02" "UpperSpider,LowerSpider,UpperHub,LowerHub,MainShaft,PivotBushing_*,BossDoubler_*,ShaftPulley*")
    ("03" "Crank_*,CrankPin_*,Rod_*,RodBrg*")
    ("04" "UpperSidePlate,MotorPad*,BearingCartridge,StrutCollar,MainBearing_*,Motor_*,MotorStandoff_*,MotorPulley*")
    ("05" "LowerSidePlate,TurntableSpigot,TurntableBearing_*,VectorTurntable*,TurntableInsert*,EccentricPin,EccStop_*,VectorServo*,ServoPinion*,ServoOutputShaft")
    ("06" "Standoff_*,StrutFoot_*,Strut_*")
    ("07" "")))

;; v20 figures are PLOTTED (PublishToWeb PNG.pc3, 1600 x 1280 px, white sheet, shade "As
;; displayed") instead of PNGOUT: higher resolution and a white background without touching
;; the AutoCAD display preferences. MODE 'FIT plots a window around the visible solids,
;; 'DISPLAY plots the current view (zoomed close-ups and the section copies).
(setq C211F_PNG_DEVICE "PublishToWeb PNG.pc3" C211F_PNG_SIZE "Sun Hi-Res (1600.00 x 1280.00 Pixels)")

(defun c211f:fitwin (/ mn mx b p d pad)
  ;; display-coordinate extents of all visible C20 solids -> two UCS points for -PLOT _W
  (foreach r *c211-objs*
    (if (= (vla-get-Visible (car r)) :vlax-true)
      (progn (setq b (c211:bb (car r)))
             (foreach x (list (car (car b)) (car (cadr b)))
               (foreach y (list (cadr (car b)) (cadr (cadr b)))
                 (foreach z (list (caddr (car b)) (caddr (cadr b)))
                   (setq d (trans (list x y z) 0 2)
                         mn (if mn (list (min (car mn) (car d)) (min (cadr mn) (cadr d))) (list (car d) (cadr d)))
                         mx (if mx (list (max (car mx) (car d)) (max (cadr mx) (cadr d))) (list (car d) (cadr d))))))))))
  (setq pad (* 0.03 (max (- (car mx) (car mn)) (- (cadr mx) (cadr mn)))))
  ;; plotted window in display coordinates, used by c211f:pix for callout anchors
  (setq *c211f-win* (list (- (car mn) pad) (- (cadr mn) pad) (+ (car mx) pad) (+ (cadr mx) pad)))
  (list (trans (list (- (car mn) pad) (- (cadr mn) pad) 0.0) 2 1)
        (trans (list (+ (car mx) pad) (+ (cadr mx) pad) 0.0) 2 1)))

(defun c211f:shot (path mode / w fd bg r)
  (if (findfile path) (vl-file-delete path))
  (setq fd (getvar "FILEDIA") bg (getvar "BACKGROUNDPLOT"))
  (setvar "FILEDIA" 0) (setvar "BACKGROUNDPLOT" 0)
  (if (= mode 'FIT)
    (progn (setq w (c211f:fitwin))
           (command "_.-PLOT" "_Y" "Model" C211F_PNG_DEVICE C211F_PNG_SIZE "_L" "_N" "_W" (car w) (cadr w)
                    "_F" "_C" "_Y" "acad.ctb" "_N" "_A" path "_N" "_Y"))
    (progn
     (setq w (trans (getvar "VIEWCTR") 1 2)
           *c211f-win* (list (- (car w) (* 0.5 (getvar "VIEWSIZE") (/ (car (getvar "SCREENSIZE")) (cadr (getvar "SCREENSIZE")))))
                            (- (cadr w) (* 0.5 (getvar "VIEWSIZE")))
                            (+ (car w) (* 0.5 (getvar "VIEWSIZE") (/ (car (getvar "SCREENSIZE")) (cadr (getvar "SCREENSIZE")))))
                            (+ (cadr w) (* 0.5 (getvar "VIEWSIZE")))))
    (command "_.-PLOT" "_Y" "Model" C211F_PNG_DEVICE C211F_PNG_SIZE "_L" "_N" "_D"
             "_F" "_C" "_Y" "acad.ctb" "_N" "_A" path "_N" "_Y")))
  (setq r (c211:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "BACKGROUNDPLOT" bg)
  (list path (if (findfile path) (vl-file-size path) 0) r))

(defun c211f:png (dir name) (c211f:shot (strcat dir name) 'FIT))

(defun c211f:views (dir / o mv n)
  ;; iso / top / front / exploded / pitch-mechanism close-up / vectoring at 0, 90, 180, 270
  (c211:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c211:cmd-clean)
  (foreach v (list (list "iso" '(1.0 -1.0 0.8)) (list "top" '(0.0 0.0 1.0)) (list "front" '(0.0 -1.0 0.0)))
    (c211:view (cadr v))
    (setq o (cons (c211f:png dir (strcat "v21_1_" (car v) ".png")) o)))
  (c211:view '(1.0 -1.2 -0.7))
  (vla-ZoomCenter (vlax-get-acad-object) (vlax-3d-point '(0.0 0.0 -35.0)) 170.0)
  (setq o (cons (c211f:shot (strcat dir "v21_1_pitch_mechanism.png") 'DISPLAY) o))
  (foreach a '(0.0 90.0 180.0 270.0)
    (setq C211_ECC_ANG a)
    (c211:build 0.0)
    (foreach r *c211-objs*
      (if (not (wcmatch (cadr r) "Rod*,Crank*,EccentricPin,EccStop_*,VectorTurntable*,TurntableInsert*,ServoPinion*,Spar_*,TurntableSpigot"))
        (vla-put-Visible (car r) :vlax-false)))
    (c211:view '(0.0 -0.25 1.0))
    (setq o (cons (c211f:png dir (strcat "v21_1_vectoring_" (itoa (fix a)) ".png")) o)))
  (setq C211_ECC_ANG 0.0)
  (c211:build 0.0)
  (defun mv (ob dz) (vla-Move ob (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point (list 0.0 0.0 dz))))
  (foreach r *c211-objs*
    (setq n (cadr r))
    (cond ((wcmatch n "ShaftPulley*,MotorPulley*") (mv (car r) 200.0))
          ((wcmatch n "MainBearing*,Motor_*,StrutCollar") (mv (car r) 150.0))
          ((wcmatch n "BearingCartridge,MotorStandoff_*") (mv (car r) 110.0))
          ((wcmatch n "UpperSidePlate,MotorPad*,StrutFoot_*") (mv (car r) 70.0))
          ((wcmatch n "UpperSpider,UpperHub") (mv (car r) 35.0))
          ((wcmatch n "LowerSpider,LowerHub,BossDoubler_*") (mv (car r) -20.0))
          ((wcmatch n "Crank_*,CrankPin_*") (mv (car r) -45.0))
          ((wcmatch n "Rod_*,RodBrg*") (mv (car r) -75.0))
          ((wcmatch n "EccentricPin") (mv (car r) -100.0))
          ((wcmatch n "VectorTurntable*,TurntableInsert*,EccStop_*,ServoPinion*") (mv (car r) -125.0))
          ((wcmatch n "TurntableBearing*,TurntableSpigot") (mv (car r) -150.0))
          ((wcmatch n "LowerSidePlate,ServoOutputShaft") (mv (car r) -180.0))
          ((wcmatch n "VectorServo*") (mv (car r) -220.0))
          ((wcmatch n "Standoff_*,Strut_*") (vla-put-Visible (car r) :vlax-false))))
  (c211:view '(1.0 -1.0 0.5))
  (setq o (cons (c211f:png dir "v21_1_exploded.png") o))
  (c211:build 0.0)
  (reverse o))

(defun c211f:assembly (dir / done out n)
  ;; step k: earlier parts light grey, new parts orange, later parts hidden; step 07 = final
  ;; assembly in the model colours. Same iso view for every step.
  (c211:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c211:cmd-clean)
  (setq done "")
  (foreach s C211F_STEPS
    (foreach r *c211-objs*
      (setq n (cadr r))
      (cond ((= (cadr s) "") (vla-put-Visible (car r) :vlax-true))
            ((wcmatch n (cadr s)) (vla-put-Visible (car r) :vlax-true) (c211:rgb (car r) 255 140 0))
            ((and (/= done "") (wcmatch n done)) (vla-put-Visible (car r) :vlax-true) (c211:rgb (car r) 175 178 185))
            (T (vla-put-Visible (car r) :vlax-false))))
    (if (= (cadr s) "") (c211:build 0.0))
    (c211:view '(1.0 -1.0 0.6))
    (setq out (cons (c211f:png dir (strcat "v21_1_asm_" (car s) ".png")) out))
    (if (/= (cadr s) "") (setq done (if (= done "") (cadr s) (strcat done "," (cadr s))))))
  (c211:build 0.0)
  (reverse out))

(defun c211f:section (dir / a p1 p2 p3 cp keep r zc)
  ;; copies of the drive-end parts sliced by the vertical plane through the axis and the
  ;; motor (30 deg); originals hidden; view normal to the cut, looking at the cut faces
  (c211:build 0.0)
  (setq a (c211:rad C211_MOTOR_ANG)
        p1 (vlax-3d-point '(0.0 0.0 0.0)) p2 (vlax-3d-point (list (cos a) (sin a) 0.0)) p3 (vlax-3d-point '(0.0 0.0 1.0)))
  (setq keep nil)
  (foreach r *c211-objs*
    (if (wcmatch (cadr r) "MainShaft,UpperHub,UpperSpider,UpperSidePlate,MotorPad*,BearingCartridge,StrutCollar,MainBearing_*,ShaftPulley*,Motor_*,MotorStandoff_*,MotorPulley*")
      (progn (setq cp (vla-Copy (car r)))
             (vl-catch-all-apply 'vla-SliceSolid (list cp p1 p2 p3 :vlax-false))
             (vla-put-Layer cp "0")
             (setq keep (cons cp keep))))
    (vla-put-Visible (car r) :vlax-false))
  (command "_.VSCURRENT" "_Realistic") (c211:cmd-clean)
  (c211:view (list (sin a) (- (cos a)) 0.0))
  (setq zc (+ (c211:zcart) (/ C211_CART_L 2.0)))
  (vla-ZoomCenter (vlax-get-acad-object) (vlax-3d-point (list (* 40.0 (cos a)) (* 40.0 (sin a)) (+ zc 2.0))) 150.0)
  (setq r (c211f:shot (strcat dir "v21_1_section_drive.png") 'DISPLAY))
  (foreach cp keep (vla-Delete cp))
  (c211:build 0.0)
  r)

(setq *c211f-win* nil C211F_PNG_W 1600.0 C211F_PNG_H 1280.0)
(defun c211f:pix (p / d c s w h x0 y0 x1 y1)
  ;; WCS point -> PNG pixel (x right, y down). After c211f:shot: the plotted window fitted and
  ;; centred on the 1600 x 1280 sheet; otherwise the PNGOUT viewport mapping
  (if *c211f-win*
    (progn (setq d (trans p 0 2) x0 (nth 0 *c211f-win*) y0 (nth 1 *c211f-win*) x1 (nth 2 *c211f-win*) y1 (nth 3 *c211f-win*)
                 s (min (/ C211F_PNG_W (- x1 x0)) (/ C211F_PNG_H (- y1 y0))))
           (list (+ (/ C211F_PNG_W 2.0) (* s (- (car d) (/ (+ x0 x1) 2.0))))
                 (- (/ C211F_PNG_H 2.0) (* s (- (cadr d) (/ (+ y0 y1) 2.0))))))
  (progn
  (setq d (trans p 0 2) c (trans (getvar "VIEWCTR") 1 2) s (/ (cadr (getvar "SCREENSIZE")) (getvar "VIEWSIZE"))
        w (car (getvar "SCREENSIZE")) h (cadr (getvar "SCREENSIZE")))
  (list (+ (/ w 2.0) (* s (- (car d) (car c)))) (- (/ h 2.0) (* s (- (cadr d) (cadr c))))))))

(defun c211f:arch (dir / st0 st3 q3 e zlo f out ttz zp m)
  ;; base iso screenshot + anchor pixels (written to v21_architecture_anchors.csv)
  (c211:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c211:cmd-clean)
  (c211:view '(1.0 -1.0 0.6))
  (setq out (c211f:png dir "v21_1_architecture_base.png"))
  (setq st3 (c211:blade-state 0.0 3) q3 (nth 4 st3) e (c211:E) ttz (c211:ttz) zp (c211:zv "plate_hi")
        zlo (c211:zlo) m (c211:pol C211_MOTOR_DIST (c211:rad C211_MOTOR_ANG)))
  (setq f (open (strcat dir "v21_1_architecture_anchors.csv") "w"))
  (write-line (strcat "label,px,py,size_w,size_h") f)
  (foreach a (list
               (list "Blades: 4 x NACA 0015, c 70, span 250, foam + CFRP" (list (car (cadr st3)) (- (cadr (cadr st3)) 0.0) 150.0))
               (list "Upper / lower spiders: CFRP sandwich, pivot circle 220" (list 55.0 -55.0 (+ (c211:zv "spd_hi") C211_SPD_T)))
               (list "Four-bar: 7075 cranks 10x4.5, 1.5 mm CFRP rods (684ZZ / MR84ZZ)" (list (car q3) (cadr q3) (c211:zv "crank")))
               (list "Eccentric turntable: PA-CF m0.8 68T + 6061 insert, slot e 10-16, M3 set-screw stop" (list 0.0 (- C211_TT_PR) (+ ttz C211_TT_T)))
               (list "Vectoring: Pololu 380:1 gearmotor + encoder, 15T pinion" (list (+ C211_TT_PR C211_PINION_R) -5.0 (- zlo 17.0)))
               (list "Side plates: CFRP sandwich, 3 arms" (list (* 120.0 (cos (c211:rad 330.0))) (* 120.0 (sin (c211:rad 330.0))) (+ zp C211_PLATE_T)))
               (list "Lower side plate" (list (* 120.0 (cos (c211:rad 330.0))) (* 120.0 (sin (c211:rad 330.0))) (+ zlo C211_PLATE_T)))
               (list "Motor V2812 KV925 on 4 Al standoffs, hubless 16T pulley" (list (car m) (cadr m) (+ zp C211_MOTOR_SEAT 20.0)))
               (list "Belt drive Gates 2MGT 12 mm 130T, 88T/16T = 5.5:1 (belt not modelled)" (list 0.0 (- C211_PUL_R) (+ (c211:zbelt) 5.5)))
               (list "Main bearings 2 x 61804 at 70 mm on a 20 x 17.5 shaft" (list 0.0 (- C211_CART_RO) (+ (c211:zcart) 30.0)))
               (list "Mounting interface: standoff bosses on plate arms (M3)" (list (* C211_STANDOFF_R (cos (c211:rad 330.0))) (* C211_STANDOFF_R (sin (c211:rad 330.0))) (+ zp C211_PLATE_T)))
               (list "Plate struts: 3 x CFRP 4.5x2.5, collar -> standoff tops" (list (* 100.0 (cos (c211:rad 330.0))) (* 100.0 (sin (c211:rad 330.0))) 307.5))
               (list "CFRP standoffs 6 x 4 (3 off)" (list (* C211_STANDOFF_R (cos (c211:rad 330.0))) (* C211_STANDOFF_R (sin (c211:rad 330.0))) 150.0)))
    (setq p (c211f:pix (cadr a)))
    (write-line (strcat "\"" (car a) "\"," (rtos (car p) 2 1) "," (rtos (cadr p) 2 1) ","
                        (rtos C211F_PNG_W 2 0) "," (rtos C211F_PNG_H 2 0)) f))
  (close f)
  out)
(princ "\ncyclorotor_v21_1_figures.lsp loaded")
(princ)
