;;; v15_checks.lsp - data-returning audit helpers for cyclorotor_v15.lsp
;;; Load after cyclorotor_v15.lsp. Functions return lists (usable over COM / MCP).

(defun cyc15:base-name (nm / i c out stop)
  ;; strip trailing _NN index and _Ball / _InnerRace style suffix digits
  (setq out nm)
  (if (wcmatch nm "*_##") (setq out (substr nm 1 (- (strlen nm) 3))))
  out)

(defun cyc15:mass (/ tbl m v key hit tot rot)
  ;; -> (("Group" grams count) ... ("TOTAL" g) ("ROTATING" g))
  (setq tot 0.0 rot 0.0)
  (foreach rec *cyc-objs*
    (setq v (cyc:volume (car rec)) m (* v (cyc:density (cadr rec)) 1e-6)
          key (cyc15:base-name (cadr rec)) tot (+ tot m))
    (if (/= (nth 3 rec) "FIXED") (setq rot (+ rot m)))
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit))) hit tbl))
      (setq tbl (cons (list key m 1) tbl))))
  (setq tbl (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b)))))
  (append (mapcar '(lambda (r) (list (car r) (atof (rtos (cadr r) 2 2)) (caddr r))) tbl)
          (list (list "TOTAL_g" (atof (rtos tot 2 1))) (list "ROTATING_g" (atof (rtos rot 2 1))))))

(defun cyc15:bbox (/ mn mx a b)
  (foreach rec *cyc-objs*
    (if (not (vl-catch-all-error-p (vl-catch-all-apply 'vla-GetBoundingBox (list (car rec) 'a 'b))))
      (progn
        (setq a (vlax-safearray->list a) b (vlax-safearray->list b))
        (setq mn (if mn (mapcar 'min mn a) a) mx (if mx (mapcar 'max mx b) b)))))
  (list mn mx (mapcar '- mx mn)))

(defun cyc15:pitch-range (/ th st mn mx k)
  ;; blade-1 pitch over a revolution from the model's own kinematic solver
  (setq k 0 mn 1e9 mx -1e9)
  (repeat 360
    (setq th (cyc:rad k) st (cyc:kin-state th *cyc-E* *cyc-rodlen*)
          p (cyc:deg (nth 3 (car st))) mn (min mn p) mx (max mx p) k (1+ k)))
  (list (atof (rtos mx 2 2)) (atof (rtos mn 2 2))))

(defun cyc15:check (stp / th0 ang moving fixed pairs hits b i j blades)
  ;; Sweep rotor angle; test moving parts vs each other and vs all FIXED/FRAME solids.
  (setq th0 *cyc-theta* ang 0.0 hits nil)
  (while (< ang 360.0)
    (cyc:update ang)
    (setq blades (cyc:find-prefix "Blade_")
          moving (append blades (cyc:find-prefix "CrankArm_") (cyc:find-prefix "ControlRod_"))
          fixed (vl-remove nil (append
                  (list (cyc:find "LowerSpider") (cyc:find "UpperSpider")
                        (cyc:find "LowerBearingCrossMember") (cyc:find "MotorMountPlate")
                        (cyc:find "EccentricSupportPost") (cyc:find "EccentricSupportBase")
                        (cyc:find "VectorTurntable") (cyc:find "VectorTurntableGearRim")
                        (cyc:find "VectorBasePlate") (cyc:find "VectorServo")
                        (cyc:find "VectorServoPinionGear"))
                  (cyc:find-prefix "MainFrameColumn_")))
          pairs nil i 0)
    (foreach m moving (foreach f fixed (setq pairs (cons (list m f) pairs))))
    (while (< i (length blades))
      (setq j (1+ i))
      (while (< j (length blades)) (setq pairs (cons (list (nth i blades) (nth j blades)) pairs) j (1+ j)))
      (setq i (1+ i)))
    (foreach pr pairs
      (if (and (car pr) (cadr pr) (cyc:interferes (car pr) (cadr pr)))
        (setq hits (cons (list ang (cyc:name-of (car pr)) (cyc:name-of (cadr pr))) hits))))
    (setq ang (+ ang stp)))
  (cyc:update th0)
  (reverse hits))

(defun cyc15:names (/ out) (foreach rec *cyc-objs* (setq out (cons (cadr rec) out))) (reverse out))

;;; Purchased / non-modelled items (grams). Source: docs/research/mechanical_design_research.md
;;; nominal budget; masses partly UNVERIFIED (component_catalog.csv).
(setq CY15_PURCHASED '(("Motor_MN4006_class" 68.0) ("ESC" 10.0) ("Belt_and_pulleys" 14.0)
                       ("Wiring" 10.0) ("Servo_HS5085MG_class(real mass)" 21.9)))

(defun cyc15:mass-total (/ geo servo-env pur)
  ;; geometric mass (servo envelope removed) + purchased items
  (setq geo (cadr (assoc "TOTAL_g" (cyc15:mass)))
        servo-env (cadr (assoc "VectorServo" (cyc15:mass)))
        pur (apply '+ (mapcar 'cadr CY15_PURCHASED)))
  (list (list "geometric_g" geo) (list "servo_envelope_removed_g" servo-env)
        (list "purchased_g" pur) (list "MODULE_TOTAL_g" (- (+ geo pur) (if servo-env servo-env 0.0)))))
