;;; ccx_anim.lsp - storyboard, frame rendering (PNGOUT per frame) and the live
;;; CCX_DEMO for the showcase quad-cyclocopter. Loaded by cyclocopter_showcase.lsp.
;;; KINEMATIC VISUALISATION: body motion is prescribed to follow the control
;;; logic (vectoring for forward flight with a level body, differential vectoring
;;; for yaw, differential speed for roll); it is not a dynamics simulation.
;;; Blade pitch in every frame comes from the v18 four-bar solver through
;;; ccx:module-part-poses. Rotor speed on screen = real rpm / CCX_SLOW.

(setq CCX_SLOW 60.0            ; on-screen slow-down factor for the rotors
      CCX_T_END 33.0           ; storyboard end (s); the title card (0-3 s) is added by make_animation.py
      CCX_T_START 3.0
      CCX_PERSPECTIVE T        ; DVIEW perspective camera (35 mm lens); nil = parallel ActiveX camera
      CCX_LENS 35.0
      CCX_V_CRUISE 320.0       ; mm/s on screen
      CCX_BETA 12.0            ; forward thrust tilt (deg) in cruise
      CCX_DBETA 7.0            ; differential tilt left/right for the yaw turn (deg)
      CCX_YAWRATE -35.0        ; deg/s during the turn (negative = nose right, which is what +DBETA on the left gives)
      CCX_Z_CRUISE 650.0       ; hover height above the landed position (mm)
      CCX_ROLL 8.0)            ; roll angle of the differential-speed demo (deg)

;;; ------------------------------ helpers ------------------------------------
(defun ccx:clamp01 (u) (max 0.0 (min 1.0 u)))
(defun ccx:smooth (u) (setq u (ccx:clamp01 u)) (* u u (- 3.0 (* 2.0 u))))               ; smoothstep: zero slope at both ends
(defun ccx:ramp (tt t0 t1) (ccx:smooth (/ (- tt t0) (- t1 t0))))                            ; 0 before t0, 1 after t1
(defun ccx:bump (tt t0 t1) (if (< tt (/ (+ t0 t1) 2.0)) (ccx:ramp tt t0 (/ (+ t0 t1) 2.0)) (- 1.0 (ccx:ramp tt (/ (+ t0 t1) 2.0) t1))))
(defun ccx:lerp (a b u) (+ a (* (- b a) u)))

;;; ------------------------------ storyboard (t in seconds) -------------------
(defun ccx:phase (tt)
  (cond ((< tt 7.0) "spin-up") ((< tt 10.0) "vertical take-off") ((< tt 16.0) "forward flight: eccentrics vectored, body level")
        ((< tt 20.0) "coordinated turn: differential vectoring") ((< tt 22.0) "roll demo: differential rotor speed")
        ((< tt 27.0) "hover") ((< tt 31.2) "descent and landing") (T "spin-down")))
(defun ccx:story (tt th / b bl br dl thr z v yr roll lat)
  ;; -> (betas(4 FL FR AL AR) thrusts(4) z v yawrate roll lateral)
  (setq b (* CCX_BETA (- (ccx:ramp tt 10.0 11.5) (ccx:ramp tt 19.5 21.2)))
        dl (* CCX_DBETA (- (ccx:ramp tt 16.0 16.8) (ccx:ramp tt 19.2 20.0)))
        bl (+ b dl) br (- b dl)
        z (* CCX_Z_CRUISE (- (ccx:ramp tt 7.0 10.0) (ccx:ramp tt 27.0 31.2)))
        v (* CCX_V_CRUISE (- (ccx:ramp tt 10.0 12.0) (ccx:ramp tt 19.5 21.0)))
        yr (* CCX_YAWRATE (- (ccx:ramp tt 16.0 16.8) (ccx:ramp tt 19.2 20.0)))
        roll (* CCX_ROLL (ccx:bump tt 20.4 21.9))
        lat (* -120.0 (ccx:ramp tt 20.6 21.8)))
  (setq thr (cond ((< tt 7.0) (* 1.2 th (ccx:ramp tt 3.0 7.0)))
                  ((< tt 10.0) (* th (- 1.2 (* 0.2 (ccx:ramp tt 8.5 10.0)))))
                  ((< tt 27.0) (* th (+ 1.0 (* 0.0 tt))))
                  ((< tt 31.2) (* th (- 1.0 (* 0.08 (ccx:bump tt 27.0 31.0)))))
                  (T (* th (- 1.0 (ccx:ramp tt 31.2 32.6))))))
  (list (list bl br bl br)
        (list (/ (* thr (+ 1.0 (* 0.12 (ccx:bump tt 20.4 21.9)))) (max 0.6 (cos (ccx:rad bl))))
              (/ (* thr (- 1.0 (* 0.12 (ccx:bump tt 20.4 21.9)))) (max 0.6 (cos (ccx:rad br))))
              (/ (* thr (+ 1.0 (* 0.12 (ccx:bump tt 20.4 21.9)))) (max 0.6 (cos (ccx:rad bl))))
              (/ (* thr (- 1.0 (* 0.12 (ccx:bump tt 20.4 21.9)))) (max 0.6 (cos (ccx:rad br)))))
        z v yr roll lat))

;;; camera keyframes: (t target az elev width); target = drone | mech; az/elev deg (direction target -> camera)
(setq CCX_CAMKEYS
  '((3.0 drone -40.0 24.0 1900.0) (6.5 mech -60.0 18.0 430.0) (8.0 mech -75.0 16.0 480.0) (9.8 drone -50.0 16.0 1750.0)
    (12.5 drone -35.0 12.0 1750.0) (16.0 drone -95.0 10.0 2000.0) (20.0 drone -140.0 14.0 1900.0) (22.0 drone -150.0 22.0 1700.0)
    (27.0 drone 210.0 22.0 1700.0) (29.0 drone 225.0 18.0 1800.0) (33.0 drone 225.0 12.0 1600.0)))
(defun ccx:cam-at (tt / k0 k1 u tg0 tg1 az el w)
  (setq k0 (car CCX_CAMKEYS))
  (foreach k CCX_CAMKEYS (if (and (<= (car k) tt) (not k1)) (setq k0 k)) (if (and (> (car k) tt) (not k1)) (setq k1 k)))
  (if (not k1) (setq k1 k0))
  (setq u (if (= (car k1) (car k0)) 1.0 (ccx:smooth (/ (- tt (car k0)) (- (car k1) (car k0)))))
        tg0 (if (= (cadr k0) 'mech) (ccx:fl-mech) (ccx:drone-centre)) tg1 (if (= (cadr k1) 'mech) (ccx:fl-mech) (ccx:drone-centre))
        az (ccx:rad (ccx:lerp (caddr k0) (caddr k1) u)) el (ccx:rad (ccx:lerp (cadddr k0) (cadddr k1) u)) w (ccx:lerp (nth 4 k0) (nth 4 k1) u))
  (list (mapcar '(lambda (a b) (ccx:lerp a b u)) tg0 tg1) (list (* (cos el) (cos az)) (* (cos el) (sin az)) (sin el)) w))
(defun ccx:dview (target dir width / dist cam lens)
  ;; perspective camera through DVIEW (points + distance), always followed by a CMDACTIVE clean-up.
  ;; The lens length stays at the drawing's LENSLENGTH (50 mm here; the DVIEW Zoom option did not
  ;; take a value from (command)), so the camera distance is derived from the actual lens:
  ;; horizontal view width at the target = 2 * dist * (18 / lens).
  (setq lens (getvar "LENSLENGTH") dist (/ width (* 2.0 (/ 18.0 lens))) cam (mapcar '(lambda (tg d) (+ tg (* d dist))) target dir))
  (command "_.DVIEW" "" "_PO" (trans target 0 1) (trans cam 0 1) "_D" dist "")
  (c18:cmd-clean))
(defun ccx:cam (spec) (if CCX_PERSPECTIVE (ccx:dview (car spec) (cadr spec) (caddr spec)) (ccx:camera (car spec) (cadr spec) (caddr spec))))

;;; ------------------------------ frame stepping -----------------------------
(setq *ccx-anim* nil)   ; (x y psi thetas) integrated state
(defun ccx:anim-reset () (setq *ccx-anim* (list 0.0 0.0 0.0 (list 0.0 0.0 0.0 0.0))))
(defun ccx:hover-thrust (/ m) (setq m (cdr (ccx:mass))) (cdr (assoc "thrust_per_module_N" (cdr (assoc "hover" m)))))
(defun ccx:frame (tt dt th / s betas thr z v yr roll lat x y psi ths eccs rpms body i)
  ;; advance the integrated state by dt and pose the drone at time t. -> info list for the frame log
  (setq s (ccx:story tt th) betas (car s) thr (cadr s) z (caddr s) v (cadddr s) yr (nth 4 s) roll (nth 5 s) lat (nth 6 s))
  (setq x (car *ccx-anim*) y (cadr *ccx-anim*) psi (caddr *ccx-anim*) ths (cadddr *ccx-anim*))
  (setq psi (+ psi (* yr dt)) x (+ x (* v dt (cos (ccx:rad psi)))) y (+ y (* v dt (sin (ccx:rad psi)))))
  (setq rpms (mapcar 'ccx:rpm-for-thrust thr)
        ths (mapcar '(lambda (a r) (+ a (* dt (/ r CCX_SLOW) (/ (* 2.0 pi) 60.0)))) ths rpms))
  (setq *ccx-anim* (list x y psi ths))
  (setq eccs (mapcar '(lambda (m b) (ccx:ecc-for-thrust (car m) b)) CCX_MODS betas))
  (setq body (ccx:body (list x (+ y (* lat (cos (ccx:rad psi)))) (+ (- CCX_GROUND) z)) psi 0.0 roll))
  (ccx:pose body ths eccs (if (> tt 6.0) thr nil) 0.0)
  (list tt (ccx:phase tt) rpms betas x y z psi roll))
(defun ccx:render-frames (dir fps t0 t1 / th dt tt n f info log t00 cam)
  ;; PNGOUT every frame to dir/frame_NNNN.png and append a CSV log; returns ("ok" n seconds)
  (setq th (ccx:hover-thrust) dt (/ 1.0 fps) tt t0 n 0 t00 (getvar "DATE"))
  (ccx:anim-reset)
  (ccx:display-setup)
  (setq log (open (strcat dir "frames.csv") "w"))
  (write-line "frame,t_s,phase,rpm_FL,rpm_FR,rpm_AL,rpm_AR,beta_L_deg,beta_R_deg,x_mm,y_mm,z_mm,yaw_deg,roll_deg,slow_factor,fps" log)
  (while (< tt (+ t1 1e-6))
    (setq info (ccx:frame tt dt th) cam (ccx:cam-at tt))
    (ccx:cam cam)
    (setq f (strcat dir "frame_" (substr (rtos (+ 10000 n) 2 0) 2) ".png"))
    (c18:pngout f)
    (write-line (strcat (itoa n) "," (rtos tt 2 3) "," (cadr info) ","
                        (apply 'strcat (mapcar '(lambda (r) (strcat (rtos r 2 0) ",")) (caddr info)))
                        (rtos (car (cadddr info)) 2 2) "," (rtos (cadr (cadddr info)) 2 2) ","
                        (rtos (nth 4 info) 2 1) "," (rtos (nth 5 info) 2 1) "," (rtos (nth 6 info) 2 1) ","
                        (rtos (nth 7 info) 2 2) "," (rtos (nth 8 info) 2 2) "," (rtos CCX_SLOW 2 0) "," (rtos fps 2 0)) log)
    (setq n (1+ n) tt (+ t0 (* n dt))))
  (close log)
  (list "ok" (cons "frames" n) (cons "seconds" (* 86400.0 (- (getvar "DATE") t00))) (cons "hover_thrust_N" th)))

;;; ------------------------------ live demo ----------------------------------
(defun ccx:demo (/ th t0 tt ms0 res)
  ;; plays the storyboard in the viewport in (approximately) real time; Esc cancels
  (setq th (ccx:hover-thrust)) (ccx:anim-reset)
  (princ (strcat "\nCCX_DEMO: kinematic visualisation, rotors slowed x" (rtos CCX_SLOW 2 0) ". Press Esc to stop."))
  (setq ms0 (getvar "MILLISECS") tt CCX_T_START)
  (setq res (vl-catch-all-apply
    '(lambda (/ tl now dt)
       (setq tl tt)
       (while (< tt CCX_T_END)
         (setq now (+ CCX_T_START (/ (- (getvar "MILLISECS") ms0) 1000.0)) dt (max 0.005 (min 0.2 (- now tl))) tt (+ tl dt) tl tt)
         (ccx:frame tt dt th)
         (ccx:camera (car (ccx:cam-at tt)) (cadr (ccx:cam-at tt)) (caddr (ccx:cam-at tt)))
         (vla-Update (ccx:ref "FL" "FRAME"))))
    nil))
  (if (vl-catch-all-error-p res) (princ "\nCCX_DEMO stopped."))
  (ccx:pose (ccx:landed-body) '(0.0 0.0 0.0 0.0) (ccx:hover-eccs) nil 0.0)
  (ccx:camera (ccx:drone-centre) '(1.0 -0.9 0.7) 1500.0)
  (princ))
(defun c:CCX_DEMO () (ccx:demo))
