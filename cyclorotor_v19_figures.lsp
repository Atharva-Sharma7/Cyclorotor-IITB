;;; ===========================================================================
;;; CYCLOROTOR_V19_FIGURES.LSP - report figures from the v19 model (viewport PNGOUT only)
;;; Needs cyclorotor_v19.lsp loaded. Builds in the ACTIVE drawing (use a scratch
;;; drawing: it does not touch cad/cyclorotor_v19.* exports). No RENDER, no keystrokes.
;;;   (c19f:assembly dir)   -> v19_asm_01..07.png (manufacturing_assembly_plan.md section 5)
;;;   (c19f:section dir)    -> v19_section_drive.png (half-section through the shaft axis)
;;;   (c19f:arch dir)       -> v19_architecture_base.png + anchor pixels for the callouts
;;; ===========================================================================
(vl-load-com)

;; assembly steps: (file-suffix  new-part pattern) in build order; cumulative
(setq C19F_STEPS
  '(("01" "Blade_*,Spar_*")
    ("02" "UpperSpider,LowerSpider,UpperHub,LowerHub,MainShaft,PivotBushing_*,ShaftPulley*")
    ("03" "Crank_*,CrankPin_*,Rod_*,RodBrg*")
    ("04" "UpperSidePlate,BearingCartridge,MainBearing_*,Motor_*,MotorRiser,MotorPulley*")
    ("05" "LowerSidePlate,TurntableSpigot,TurntableBearing_*,VectorTurntable*,TurntableInsert*,EccentricPin,VectorServo*,ServoPinion*,ServoOutputShaft")
    ("06" "Standoff_*")
    ("07" "")))

(defun c19f:png (dir name) (c19:pngout (strcat dir name)))

(defun c19f:assembly (dir / done out n)
  ;; step k: earlier parts light grey, new parts orange, later parts hidden; step 07 = final
  ;; assembly in the model colours. Same iso view for every step.
  (c19:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c19:cmd-clean)
  (setq done "")
  (foreach s C19F_STEPS
    (foreach r *c19-objs*
      (setq n (cadr r))
      (cond ((= (cadr s) "") (vla-put-Visible (car r) :vlax-true))
            ((wcmatch n (cadr s)) (vla-put-Visible (car r) :vlax-true) (c19:rgb (car r) 255 140 0))
            ((and (/= done "") (wcmatch n done)) (vla-put-Visible (car r) :vlax-true) (c19:rgb (car r) 175 178 185))
            (T (vla-put-Visible (car r) :vlax-false))))
    (if (= (cadr s) "") (c19:build 0.0))
    (c19:view '(1.0 -1.0 0.6))
    (setq out (cons (c19f:png dir (strcat "v19_asm_" (car s) ".png")) out))
    (if (/= (cadr s) "") (setq done (if (= done "") (cadr s) (strcat done "," (cadr s))))))
  (c19:build 0.0)
  (reverse out))

(defun c19f:section (dir / a p1 p2 p3 cp keep r zc)
  ;; copies of the drive-end parts sliced by the vertical plane through the axis and the
  ;; motor (30 deg); originals hidden; view normal to the cut, looking at the cut faces
  (c19:build 0.0)
  (setq a (c19:rad C19_MOTOR_ANG)
        p1 (vlax-3d-point '(0.0 0.0 0.0)) p2 (vlax-3d-point (list (cos a) (sin a) 0.0)) p3 (vlax-3d-point '(0.0 0.0 1.0)))
  (setq keep nil)
  (foreach r *c19-objs*
    (if (wcmatch (cadr r) "MainShaft,UpperHub,UpperSpider,UpperSidePlate,BearingCartridge,MainBearing_*,ShaftPulley*,Motor_*,MotorRiser,MotorPulley*")
      (progn (setq cp (vla-Copy (car r)))
             (vl-catch-all-apply 'vla-SliceSolid (list cp p1 p2 p3 :vlax-false))
             (vla-put-Layer cp "0")
             (setq keep (cons cp keep))))
    (vla-put-Visible (car r) :vlax-false))
  (command "_.VSCURRENT" "_Realistic") (c19:cmd-clean)
  (c19:view (list (sin a) (- (cos a)) 0.0))
  (setq zc (+ (c19:zcart) (/ C19_CART_L 2.0)))
  (vla-ZoomCenter (vlax-get-acad-object) (vlax-3d-point (list (* 40.0 (cos a)) (* 40.0 (sin a)) (+ zc 2.0))) 150.0)
  (setq r (c19f:png dir "v19_section_drive.png"))
  (foreach cp keep (vla-Delete cp))
  (c19:build 0.0)
  r)

(defun c19f:pix (p / d c s w h)
  ;; WCS point -> PNG pixel (x right, y down) for the current parallel view
  (setq d (trans p 0 2) c (trans (getvar "VIEWCTR") 1 2) s (/ (cadr (getvar "SCREENSIZE")) (getvar "VIEWSIZE"))
        w (car (getvar "SCREENSIZE")) h (cadr (getvar "SCREENSIZE")))
  (list (+ (/ w 2.0) (* s (- (car d) (car c)))) (- (/ h 2.0) (* s (- (cadr d) (cadr c))))))

(defun c19f:arch (dir / st0 st3 q3 e zlo f out ttz zp m)
  ;; base iso screenshot + anchor pixels (written to v19_architecture_anchors.csv)
  (c19:build 0.0)
  (command "_.VSCURRENT" "_Realistic") (c19:cmd-clean)
  (c19:view '(1.0 -1.0 0.6))
  (setq out (c19f:png dir "v19_architecture_base.png"))
  (setq st3 (c19:blade-state 0.0 3) q3 (nth 4 st3) e (c19:E) ttz (c19:ttz) zp (c19:zv "plate_hi")
        zlo (- ttz C19_BRG_W C19_PLATE_T) m (c19:pol C19_MOTOR_DIST (c19:rad C19_MOTOR_ANG)))
  (setq f (open (strcat dir "v19_architecture_anchors.csv") "w"))
  (write-line (strcat "label,px,py,size_w,size_h") f)
  (foreach a (list
               (list "Blades: 4 x NACA 0015, c 70, span 250, foam + CFRP" (list (car (cadr st3)) (- (cadr (cadr st3)) 0.0) 150.0))
               (list "Upper / lower spiders: CFRP sandwich, pivot circle 220" (list 55.0 -55.0 (+ (c19:zv "spd_hi") C19_SPD_T)))
               (list "Four-bar: 7075 cranks + CFRP rods (693ZZ / MR85ZZ eyes)" (list (car q3) (cadr q3) (c19:zv "crank")))
               (list "Eccentric turntable: PA-CF m0.8 68T + 6061 insert, slot e 10-16" (list 0.0 (- C19_TT_PR) (+ ttz C19_TT_T)))
               (list "Vectoring servo XL330-M288 + 15T pinion" (list (+ C19_TT_PR C19_PINION_R) -10.0 (- zlo 17.0)))
               (list "Side plates: CFRP sandwich, 3 arms" (list (* 120.0 (cos (c19:rad 330.0))) (* 120.0 (sin (c19:rad 330.0))) (+ zp C19_PLATE_T)))
               (list "Lower side plate" (list (* 120.0 (cos (c19:rad 330.0))) (* 120.0 (sin (c19:rad 330.0))) (+ zlo C19_PLATE_T)))
               (list "Motor T-Motor V2812 KV925 + 16T pulley" (list (car m) (cadr m) (+ zp C19_PLATE_T 25.0)))
               (list "Belt drive 2MGT 9 mm, 72T/16T = 4.5:1 (belt not modelled)" (list 0.0 (- C19_PUL_R) (+ (c19:zbelt) 5.5)))
               (list "Main bearings 2 x 6802 at 50 mm in 6061 cartridge" (list 0.0 (- C19_CART_RO) (+ (c19:zcart) 30.0)))
               (list "Mounting interface: standoff bosses on plate arms (M3)" (list (* C19_STANDOFF_R (cos (c19:rad 330.0))) (* C19_STANDOFF_R (sin (c19:rad 330.0))) (+ zp C19_PLATE_T)))
               (list "CFRP standoffs 6 x 4 (3 off)" (list (* C19_STANDOFF_R (cos (c19:rad 330.0))) (* C19_STANDOFF_R (sin (c19:rad 330.0))) 150.0)))
    (setq p (c19f:pix (cadr a)))
    (write-line (strcat "\"" (car a) "\"," (rtos (car p) 2 1) "," (rtos (cadr p) 2 1) ","
                        (rtos (car (getvar "SCREENSIZE")) 2 0) "," (rtos (cadr (getvar "SCREENSIZE")) 2 0)) f))
  (close f)
  out)
(princ "\ncyclorotor_v19_figures.lsp loaded")
(princ)
