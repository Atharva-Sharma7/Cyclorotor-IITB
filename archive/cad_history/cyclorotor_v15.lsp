;;; ===========================================================================
;;; CYCLOROTOR_V15.LSP - v15 baseline A2 (docs/research/design_recommendation.md)
;;; Generated from cyclorotor.lsp (v14 port) by tools/cad/make_v15_lsp.py.
;;; v15 changes: R110/b250/c70 NACA0015; four-bar a25/e14/L115.08 (+45.7/-27.1 deg);
;;; servo-rotated eccentric turntable (thrust vectoring, CYCLOVECTOR); material map
;;; (composite blades, CFRP spiders, Al frame); pitch audit limit 50 deg.
;;; ===========================================================================
;;; Parametric 4-blade cyclorotor with a fixed-eccentric crank/control-rod
;;; pitch mechanism, built as AutoCAD 3D solids (ActiveX), with the same
;;; kinematic solver as the FreeCAD macro.
;;;
;;; Load:   APPLOAD -> cyclorotor.lsp   (or drag the file into the drawing)
;;; Run:    CYCLOROTOR
;;;
;;; Commands
;;;   CYCLOROTOR      build (or rebuild) the full assembly
;;;   CYCLOANGLE      set rotor angle                     (set_rotor_angle)
;;;   CYCLOANIM       animate N revolutions               (start_animation)
;;;   CYCLOPITCHPANEL manual blade-pitch dialog, +/-90 deg (show_manual_pitch_panel)
;;;   CYCLOPAIR13 / CYCLOPAIR24 / CYCLOALLPITCH            (set_opposite_pair_13 ...)
;;;   CYCLOEXPLODE    toggle exploded view                (set_exploded_view)
;;;   CYCLOCHECK      interference sweep over rotor angle (check_clearances)
;;;   CYCLOPITCH      pitch-law table + CSV               (audit_pitch_law)
;;;   CYCLOAUDIT      parameter / interface audit         (v5_validate_parameters,
;;;                                                        v6_static_attachment_design_audit)
;;;   CYCLOMASS       mass report                         (mass_report)
;;;   CYCLOBOM        bill of materials CSV               (generate_bom)
;;;   CYCLOHELP       list commands
;;;
;;; Units are millimetres. Edit the USER PARAMETERS section and re-run
;;; CYCLOROTOR. The parameter names match the Python file, prefixed CY_.
;;;
;;; Not ported (they drive external tools/solvers, not CAD): OpenFOAM/CFD case
;;; generation, FEM/CalculiX setup, TechDraw pages, the V5/V6 engineering
;;; release packages, aerodynamic/structural screening analyses.
;;; ===========================================================================

(vl-load-com)

;;; ===========================================================================
;;; USER PARAMETERS  (same values as the Python macro)
;;; ===========================================================================

;; ---------- rotor / blade ----------
(setq CY_N_BLADES      4
      CY_R             110.0           ; v15 (was 100)
      CY_SPAN          250.0           ; v15 (was 220)
      CY_CHORD         70.0            ; v15 (was 62), c/R = 0.64
      CY_NACA_M        0.0             ; v15 NACA 0015 symmetric (was 2.5 % camber)
      CY_NACA_P        0.0
      CY_NACA_T        0.15
      CY_NACA_POINTS   48
      CY_PIVOT_FRAC    0.25
      CY_BLADE_PROFILE "NACA"          ; "NACA" or "FLAT"
      CY_FLAT_BLADE_T  3.5)

;; ---------- pitch linkage ----------
(setq CY_D_CRANK          25.0   ; v15 crank ARM RADIUS (mm) (was 44)
      CY_ECC              14.0   ; v15 eccentricity (was 5.95); slotted 12-16 mm
      CY_ECC_ANGLE_DEG    0.0    ; v15 = THRUST-VECTOR INPUT (servo turntable angle)
      CY_THETA_DEG        0.0
      CY_TANGENT_SENSE    -1.0
      CY_AUTO_ROD_LENGTH  nil    ; v15: asymmetric swing by rod length
      CY_MANUAL_ROD_LENGTH 115.08) ; -> +45.7 / -27.1 deg (tools: exact LISP-solver replica)

;; ---------- plates / rotor spacing ----------
(setq CY_PLATE_T 2.0  CY_BLADE_GAP 4.0   ; v15 CFRP spider plate 2 mm (was 6)
        CY_PIVOT_CLEARANCE 0.15
      CY_ROOT_BOSS_R 7.0  CY_PIVOT_SHAFT_R 4.0  CY_PIVOT_SHAFT_BORE_R 3.0
      CY_BUSHING_R 5.5  CY_BUSHING_H 4.0  CY_WASHER_R 6.5  CY_WASHER_T 1.0)

;; ---------- spiders ----------
(setq CY_HUB_R 16.0  CY_SPIDER_ARM_W 10.0  CY_SPIDER_RIM_W 7.0   ; v15 (was 18/16/12)
      
      CY_SPIDER_BOLT_R 2.1  CY_SPIDER_BOLT_PC 13.0  CY_SPIDER_BOLT_N 6)

;; ---------- crank / rods ----------
(setq CY_CRANK_W 10.0  CY_CRANK_T 4.0  CY_CRANK_Z_GAP 24.0   ; v15 (was 12 x 6)
      CY_ROD_W 7.0  CY_ROD_T 3.0  CY_ROD_LAYER_GAP 4.0)          ; v15 (was 9 x 3.5)

;; ---------- main shaft / drive ----------
(setq CY_SHAFT_R 5.0  CY_SHAFT_BORE_R 3.5  CY_SHAFT_BOTTOM -44.0   ; v15 10x7 Al-7075 tube (was 12 solid steel)
        CY_SHAFT_TOP_EXT 72.0
      CY_DRIVE_HUB_R 18.0  CY_DRIVE_FLANGE_T 5.0
      CY_DRIVE_BOLT_R 2.3  CY_DRIVE_BOLT_PC 13.0  CY_DRIVE_BOLT_N 6)

;; ---------- bearings ----------
(setq CY_BEARING_OUTER_R 9.5  CY_BEARING_INNER_R 5.0  CY_BEARING_WIDTH 5.0   ; v15 6800 10x19x5 (was 6001)
      CY_BEARING_BALL_R 1.5  CY_BEARING_BALL_COUNT 10
      CY_PITCH_BEARING_OUTER_R 8.0  CY_PITCH_BEARING_INNER_R 4.0
      CY_PITCH_BEARING_WIDTH 5.0  CY_PITCH_BEARING_BALL_R 1.0
      CY_PITCH_BEARING_BALL_COUNT 8)

;; ---------- shaft shoulders / collars ----------
(setq CY_SHAFT_SHOULDER_H 3.0  CY_SHAFT_COLLAR_R 8.0  CY_SHAFT_COLLAR_T 3.0)

;; ---------- rod-end hardware ----------
(setq CY_ROD_EYE_R 6.0  CY_ROD_EYE_BORE_R 2.45  CY_ROD_EYE_T 5.0
      CY_ROD_EYE_WASHER_R 5.0  CY_ROD_EYE_WASHER_T 1.2  CY_ROD_PIN_R 2.2)

;; ---------- main bearing / frame ----------
(setq CY_MAIN_BEARING_HOUSING_R 12.5  CY_FRAME_COLUMN_R 4.0  CY_FRAME_MARGIN 70.0   ; v15
      CY_FRAME_MEMBER_W 30.0  CY_FRAME_MEMBER_T 4.0)   ; v15 (was 50 x 10)

;; ---------- eccentric support ----------
(setq CY_ECC_PIN_R 1.8  CY_ECC_BEARING_OUTER_R 6.0  CY_ECC_BEARING_INNER_R 2.0
      CY_ECC_BEARING_WIDTH 4.0  CY_ECC_POST_R 6.5
      CY_ECC_BASE_W 28.0  CY_ECC_BASE_D 28.0  CY_ECC_BASE_T 5.0)   ; v15 (was 36x36x8)

;; ---------- drive coupling / motor ----------
(setq CY_COUPLING_HUB_R 10.0  CY_COUPLING_HUB_L 12.0  CY_COUPLING_FLANGE_R 16.0   ; v15 (pulley-hub size)
      CY_COUPLING_FLANGE_T 3.0  CY_COUPLING_BOLT_R 1.5  CY_COUPLING_BOLT_PC 13.0
      CY_COUPLING_BOLT_N 6
      CY_MOTOR_MOUNT_W 60.0  CY_MOTOR_MOUNT_D 60.0  CY_MOTOR_MOUNT_T 4.0)   ; v15 (was 90x65x8)

;; ---------- options ----------
(setq CY_ADD_OUTER_TIES T  CY_ADD_PIVOT_BEARINGS T  CY_ADD_FRAME T
      CY_ADD_UPPER_BEARING_CROSSMEMBER nil   ; removed in V11/V14
      CY_SHOW_REFERENCE_AXES nil  CY_SHOW_LINKAGE_GUIDES nil
      CY_DRIVE_SIDE "TOP")                   ; "TOP" or "BOTTOM"

;; ---------- kinematics / animation ----------
;; "MECHANICAL_4BAR" | "SINUSOIDAL_RESEARCH" | "GEOMETRIC_ECCENTRIC"
(setq CY_KINEMATICS_MODE "MECHANICAL_4BAR"
      CY_PITCH_AMPLITUDE_DEG 40.0  CY_PITCH_PHASE_DEG 0.0  CY_PITCH_SIGN 1.0
      CY_ANIMATION_STEP_DEG 2.0  CY_ANIMATION_INTERVAL_MS 50
      CY_ANIMATION_REVERSE nil
      CY_AUDIT_ANGLE_STEP_DEG 30.0
      CY_MAX_PITCH_DEG 50.0)   ; v15 audit limit

;;; ---------- V14 detail / hardware parameters ----------
(setq CY_ROOT_BOSS_H 12.0  CY_ROOT_BOSS_Z0 -3.0
      CY_BLADE_KEYWAY_OFFSET 3.5  CY_BLADE_KEYWAY_DEPTH 2.2  CY_BLADE_KEYWAY_W 3.2
      CY_BLADE_KEYWAY_Z0 -4.0  CY_BLADE_KEYWAY_L 14.0
      CY_PITCH_KEY_DEPTH 2.0  CY_PITCH_KEY_W 3.0  CY_PITCH_SHAFT_END_EXT 3.0
      CY_CRANK_BORE_CLEARANCE 0.55  CY_CRANK_PIN_HOLE_CLEARANCE 0.30
      CY_ROD_WASHER_BORE_CLEARANCE 0.25  CY_SEAT_RADIAL_CLEARANCE 0.10
      CY_WASHER_BORE_CLEARANCE 0.60  CY_COLLAR_BORE_CLEARANCE 0.40
      CY_ECC_WASHER_BORE_CLEARANCE 0.35  CY_SHAFT_COLLAR_BORE_CLEARANCE 0.05
      CY_PITCH_BEARING_AXIAL_GAP 0.5
      CY_PITCH_SEAT_WALL 1.0  CY_PITCH_SEAT_LIP_OVERLAP 0.3  CY_PITCH_SEAT_LIP_T 1.0
      CY_CRANK_SHAFT_COLLAR_H 3.0  CY_CRANK_SHAFT_COLLAR_EXTRA_R 1.5
      CY_ROD_EYE_COLLAR_T 1.2  CY_ROD_EYE_COLLAR_GAP 0.8
      CY_ROD_PIN_BELOW_EYE 1.0  CY_ROD_PIN_ABOVE_CRANK 2.0
      CY_SHAFT_KEY_DEPTH 2.5  CY_SHAFT_KEY_W 4.0
      CY_SHAFT_KEYWAY_DEPTH 2.7  CY_SHAFT_KEYWAY_W 4.2  CY_SHAFT_KEY_INSET 0.5
      CY_MAIN_SHAFT_BELOW_BEARING 4.0  CY_MOTOR_SHAFT_EXT 5.0
      CY_SHAFT_RETAINER_COLLAR_R 7.0
      CY_SET_SCREW_R 0.7  CY_SET_SCREW_HOLE_R 0.8  CY_SET_SCREW_HEAD_R 1.2  CY_SET_SCREW_HEAD_H 1.2
      CY_COUPLING_BOLT_HOLE_R 1.1  CY_COUPLING_NUT_R 2.5  CY_COUPLING_NUT_H 2.0
      CY_COUPLING_BOLT_HEAD_H 2.0  CY_COUPLING_BOLT_STANDOFF 2.0
      CY_SPIDER_BOLT_SHANK_FACTOR 0.85  CY_SPIDER_BOLT_HEAD_FACTOR 1.45  CY_SPIDER_BOLT_HEAD_H 2.4
      CY_ECC_BEARING_BALL_R 1.0  CY_ECC_BEARING_BALL_COUNT 8
      CY_ECC_PIN_BELOW_RODS 2.0  CY_ECC_PIN_TOP_EXT 4.0  CY_ECC_POST_H 32.0
      CY_ECC_POST_FLANGE_R 10.0  CY_ECC_POST_FLANGE_T 3.0  CY_ECC_POST_BOLT_OFFSET 7.0
      CY_ECC_POST_BOLT_HOLE_R 1.6  CY_ECC_POST_BOLT_R 1.5  CY_ECC_POST_BOLT_HEAD_R 2.5
      CY_ECC_BASE_BOLT_INSET 5.0  CY_ECC_BASE_BOLT_HOLE_R 2.2
      CY_ECC_BOTTOM_WASHER_R 6.0  CY_ECC_BOTTOM_WASHER_T 1.2
      CY_MAIN_HOUSING_WALL 4.0  CY_MAIN_HOUSING_LIP_T 1.0  CY_MAIN_HOUSING_LIP_OVERLAP 0.5
      CY_MAIN_HOUSING_EAR_W 8.0  CY_MAIN_HOUSING_EAR_EXT 7.0  CY_MAIN_HOUSING_BOLT_PC 17.5
      CY_MAIN_HOUSING_BOLT_HOLE_R 1.6  CY_MAIN_HOUSING_BOLT_R 1.5  CY_MAIN_HOUSING_BOLT_HEAD_R 3.0
      CY_FRAME_OPENING_CLEARANCE 0.2
      CY_PEDESTAL_HALF_MIN 28.0  CY_PEDESTAL_HALF_MAX 38.0  CY_PEDESTAL_PIVOT_MARGIN 50.0
      CY_FRAME_COLUMN_END_CLEARANCE 5.0
      CY_MOTOR_BOLT_INSET 12.0  CY_MOTOR_BOLT_HOLE_R 3.0  CY_MOTOR_BOLT_R 1.8
      CY_MOTOR_BOLT_HEAD_R 3.4  CY_MOTOR_BOLT_L 5.0  CY_MOTOR_PLATE_OPENING_CLEARANCE 2.0
      CY_ROD_STACK_GAP_BELOW_CRANK 4.0  CY_LOWER_MAIN_BEARING_GAP 2.0
      CY_UPPER_MAIN_BEARING_GAP 8.0  CY_COUPLING_GAP_ABOVE_BEARING 8.0
      CY_MOTOR_PLATE_GAP_ABOVE_COUPLING 18.0  CY_BOTTOM_COUPLING_OFFSET 2.0
      CY_BOTTOM_MOTOR_PLATE_GAP 5.0
      CY_ROD_SEARCH_WINDOW_MM 12.0  CY_ROD_SEARCH_STEP_MM 0.05
      CY_LINKAGE_TOGGLE_WARN_RATIO 0.97  CY_LINKAGE_SWEEP_SAMPLES 720
      CY_MANUAL_PITCH_LIMIT_DEG 90)
;;; ---------- v15 thrust-vectoring turntable (PRELIMINARY) ----------
(setq CY_VEC_TT_T 4.0  CY_VEC_TT_MARGIN 4.0  CY_VEC_TT_BORE_R 3.0  CY_VEC_GEAR_H 2.5
      CY_VEC_BRG_OR 9.5  CY_VEC_BRG_IR 5.0  CY_VEC_BRG_W 5.0      ; 6800-class 10x19x5
      CY_VEC_BASE_T 3.0  CY_VEC_PINION_R 6.0
      CY_VEC_SERVO_L 29.0  CY_VEC_SERVO_W 13.0  CY_VEC_SERVO_H 30.0)
;; Lower pitch bearing drop (kept from V13: main-bearing width + gap).
(setq CY_PITCH_BEARING_LOWER_DROP (+ CY_BEARING_WIDTH CY_PITCH_BEARING_AXIAL_GAP))

;; Exploded-view Z offsets per group.
(setq CY_EXPLODE_OFFSETS
  '(("BLADES" . 55.0) ("UPPERSPIDER" . 28.0) ("LOWERSPIDER" . -28.0)
    ("PITCH" . -42.0) ("RODS" . -70.0) ("DRIVE" . 70.0)))

;; Colours (RGB 0-255), same as the FreeCAD C_* tuples.
(setq CY_C_PLATE  '(82 89 110)   CY_C_BLADE '(158 171 209) CY_C_SHAFT '(179 181 189)
      CY_C_STEEL  '(107 112 128) CY_C_HARD  '(204 207 212) CY_C_BRONZE '(199 122 36)
      CY_C_FRAME  '(71 77 89)    CY_C_GUIDE '(242 51 26))

;; Densities (kg/m^3) for CYCLOMASS, same rules as _density_for_object().
(setq CY_DENSITY_AL 2700.0 CY_DENSITY_BRONZE 8800.0 CY_DENSITY_STEEL 7850.0)
;; v15 material map. Blade value = EFFECTIVE density of foam core + 2-ply CFRP skin
;; + spar over the solid NACA0015 volume (target 25 g / blade at c70 b250; see
;; docs/research/mechanical_design_research.md). Values are PRELIMINARY.
(setq CY_DENSITY_BLADE_EFF 200.0  CY_DENSITY_CFRP 1550.0  CY_DENSITY_AL7075 2810.0
      CY_DENSITY_PA_CF 1200.0)

;;; ===========================================================================
;;; GLOBAL STATE
;;; ===========================================================================
(setq *cyc-objs*     nil   ; records: (obj name group kind index pose)
      *cyc-E*        nil   ; fixed eccentric point (x y)
      *cyc-rodlen*   nil
      *cyc-layout*   nil
      *cyc-theta*    0.0
      *cyc-state*    nil
      *cyc-manual*   nil   ; manual pitch offsets (deg) per blade
      *cyc-exploded* nil)

(setq CYC_UNION 0 CYC_SUBTRACT 2)

;;; ===========================================================================
;;; MATH HELPERS
;;; ===========================================================================
(defun cyc:floor (x / f) (setq f (fix x)) (if (and (< x 0) (/= x f)) (1- f) f))
(defun cyc:mod (a m) (- a (* m (cyc:floor (/ a m)))))
(defun cyc:wrap (a) (- (cyc:mod (+ a pi) (* 2.0 pi)) pi))
(defun cyc:acos (x) (atan (sqrt (max 0.0 (- 1.0 (* x x)))) x))
(defun cyc:rad (d) (* d (/ pi 180.0)))
(defun cyc:deg (a) (* a (/ 180.0 pi)))
(defun cyc:polar (rr a) (list (* rr (cos a)) (* rr (sin a))))
(defun cyc:v+ (p q) (list (+ (car p) (car q)) (+ (cadr p) (cadr q))))
(defun cyc:d2 (p q) (distance (list (car p) (cadr p)) (list (car q) (cadr q))))
(defun cyc:ang2 (y x) (if (and (equal x 0.0 1e-15) (equal y 0.0 1e-15)) 0.0 (atan y x)))
(defun cyc:fmt (x) (rtos x 2 3))
(defun cyc:upper (s) (strcase (vl-princ-to-string s)))

(defun cyc:setnth (lst i v / k out)
  (setq k 0)
  (foreach e lst (setq out (cons (if (= k i) v e) out) k (1+ k)))
  (reverse out))

(defun cyc:zeros (n / out) (repeat n (setq out (cons 0.0 out))) out)

(defun cyc:cross4 (d) (list (list d 0.0) (list (- d) 0.0) (list 0.0 d) (list 0.0 (- d))))

;;; ===========================================================================
;;; ASSEMBLY Z LAYOUT  (assembly_layout() in the Python file)
;;; ===========================================================================
(defun cyc:layout (/ zlo bz0 zb1 zhi zc rp brz rbz rtz lbz ubz cz mpz epb)
  (setq zlo 0.0
        bz0 (+ zlo CY_PLATE_T CY_BLADE_GAP)
        zb1 (+ bz0 CY_SPAN)
        zhi (+ zb1 CY_BLADE_GAP)
        zc  (- zlo CY_CRANK_Z_GAP CY_CRANK_T)
        rp  (+ CY_ROD_T CY_ROD_LAYER_GAP)
        brz (- zc CY_ROD_T CY_ROD_STACK_GAP_BELOW_CRANK)
        rbz (- brz (* (1- CY_N_BLADES) rp))
        rtz (+ brz CY_ROD_T)
        lbz (- zlo CY_BEARING_WIDTH CY_PLATE_T CY_LOWER_MAIN_BEARING_GAP)
        ubz (+ zhi CY_PLATE_T CY_UPPER_MAIN_BEARING_GAP))
  (if (= (cyc:upper CY_DRIVE_SIDE) "TOP")
    (setq cz  (+ ubz CY_BEARING_WIDTH CY_COUPLING_GAP_ABOVE_BEARING)
          mpz (+ cz CY_COUPLING_HUB_L CY_MOTOR_PLATE_GAP_ABOVE_COUPLING))
    (setq cz  (+ CY_SHAFT_BOTTOM CY_BOTTOM_COUPLING_OFFSET)
          mpz (- cz CY_MOTOR_MOUNT_T CY_BOTTOM_MOTOR_PLATE_GAP)))
  (setq epb (- rbz CY_ECC_BEARING_WIDTH CY_ECC_PIN_BELOW_RODS))
  (list (cons "z_plate_lo" zlo) (cons "blade_z0" bz0) (cons "z_blade1" zb1)
        (cons "z_plate_hi" zhi) (cons "z_control" zc) (cons "rod_pitch" rp)
        (cons "base_rod_z" brz) (cons "rod_bottom_z" rbz) (cons "rod_top_z" rtz)
        (cons "lower_bearing_z" lbz) (cons "upper_bearing_z" ubz)
        (cons "coupling_z" cz) (cons "motor_plate_z" mpz)
        (cons "lower_pitch_bearing_z" (- zlo CY_PITCH_BEARING_LOWER_DROP))
        (cons "upper_pitch_bearing_z" (+ zhi CY_PLATE_T CY_PITCH_BEARING_AXIAL_GAP))
        (cons "ecc_pin_bottom" epb) (cons "ecc_post_bottom" (- epb CY_ECC_POST_H))))

(defun cyc:L (key) (cdr (assoc key *cyc-layout*)))

;;; ===========================================================================
;;; LINKAGE SOLVER  (solve_alpha, rod_length_for_zero_pitch, sweep, modes)
;;; ===========================================================================
(defun cyc:solve-alpha (p e ll d tg / wx wy wl kk ratio base dl a1 a2)
  ;; Solve |P + d*u(alpha) - E| = L ; branch nearest the tangent guess.
  (setq wx (- (car p) (car e)) wy (- (cadr p) (cadr e))
        wl (sqrt (+ (* wx wx) (* wy wy))))
  (if (> wl 1e-9)
    (progn
      (setq kk (/ (- (* ll ll) (* d d) (* wl wl)) (* 2.0 d))
            ratio (/ kk wl))
      (if (<= (abs ratio) (+ 1.0 1e-9))
        (progn
          (setq ratio (max -1.0 (min 1.0 ratio))
                base (atan wy wx)
                dl (cyc:acos ratio)
                a1 (- base dl)
                a2 (+ base dl))
          (if (<= (abs (cyc:wrap (- a1 tg))) (abs (cyc:wrap (- a2 tg)))) a1 a2))))))

(defun cyc:mech-curve (e ll d n / k th p tg a out ok)
  ;; Pitch curve (rad) of one blade for a rigid rod, or nil if it cannot close.
  (setq k 0 ok T)
  (while (and ok (< k n))
    (setq th (/ (* 2.0 pi k) n)
          p  (cyc:polar CY_R th)
          tg (+ th (* CY_TANGENT_SENSE (/ pi 2.0)))
          a  (cyc:solve-alpha p e ll d tg))
    (if a (setq out (cons (cyc:wrap (- a tg)) out)) (setq ok nil))
    (setq k (1+ k)))
  (if ok out))

(defun cyc:curve-mid (c) (abs (* 0.5 (+ (apply 'max c) (apply 'min c)))))

(defun cyc:rod-length (theta0 e d / p tg fallback centre best ll c mid lo hi m1 m2 f1 f2 lb)
  ;; Rod length giving a SYMMETRIC pitch swing (max = -min).
  (setq p (cyc:polar CY_R theta0)
        tg (+ theta0 (* CY_TANGENT_SENSE (/ pi 2.0)))
        fallback (cyc:d2 (cyc:v+ p (cyc:polar d tg)) e)
        centre (sqrt (+ (* CY_R CY_R) (* d d)))
        ll (- centre CY_ROD_SEARCH_WINDOW_MM))
  (while (<= ll (+ centre CY_ROD_SEARCH_WINDOW_MM))
    (if (setq c (cyc:mech-curve e ll d 48))
      (progn
        (setq mid (cyc:curve-mid c))
        (if (or (null best) (< mid (car best))) (setq best (list mid ll)))))
    (setq ll (+ ll CY_ROD_SEARCH_STEP_MM)))
  (if (null best)
    fallback
    (progn
      (setq lo (- (cadr best) CY_ROD_SEARCH_STEP_MM) hi (+ (cadr best) CY_ROD_SEARCH_STEP_MM))
      (repeat 40
        (setq m1 (+ lo (/ (- hi lo) 3.0)) m2 (- hi (/ (- hi lo) 3.0)))
        (setq f1 (if (setq c (cyc:mech-curve e m1 d 72)) (cyc:curve-mid c) 1e9)
              f2 (if (setq c (cyc:mech-curve e m2 d 72)) (cyc:curve-mid c) 1e9))
        (if (< f1 f2) (setq hi m2) (setq lo m1)))
      (setq lb (* 0.5 (+ lo hi)))
      (if (cyc:mech-curve e lb d 72) lb (cadr best)))))

(defun cyc:sweep-check (e ll samples / worst wth valid k th i a p wx wy wl ratio)
  ;; Full-revolution rod-closure check; returns (worst-ratio angle valid).
  (setq worst 0.0 wth 0.0 valid T k 0)
  (while (<= k samples)
    (setq th (/ (* 2.0 pi k) samples) i 0)
    (repeat CY_N_BLADES
      (setq a (+ th (/ (* 2.0 pi i) CY_N_BLADES))
            p (cyc:polar CY_R a)
            wx (- (car p) (car e)) wy (- (cadr p) (cadr e))
            wl (sqrt (+ (* wx wx) (* wy wy))))
      (if (<= wl 1e-9)
        (setq valid nil)
        (progn
          (setq ratio (/ (- (* ll ll) (* CY_D_CRANK CY_D_CRANK) (* wl wl)) (* 2.0 CY_D_CRANK wl)))
          (if (> (abs ratio) worst) (setq worst (abs ratio) wth (cyc:deg th)))
          (if (>= (abs ratio) 1.0) (setq valid nil))))
      (setq i (1+ i)))
    (setq k (1+ k)))
  (list worst wth valid))

(defun cyc:ideal-pitch (az e / p vx vy na alpha tg)
  (setq p (cyc:polar CY_R az) vx (- (car e) (car p)) vy (- (cadr e) (cadr p)))
  (if (<= (sqrt (+ (* vx vx) (* vy vy))) 1e-12)
    (list 0.0 (+ az (* CY_TANGENT_SENSE (/ pi 2.0))))
    (progn
      (setq na (atan vy vx)
            alpha (- na (* CY_TANGENT_SENSE (/ pi 2.0)))
            tg (+ az (* CY_TANGENT_SENSE (/ pi 2.0))))
      (list (cyc:wrap (- alpha tg)) alpha))))

(defun cyc:kin-state (theta e ll / i az p tg mode pitch alpha ip q out)
  ;; Per blade: (az P alpha pitch Q rod-angle rod-length)
  (setq i 0 mode (cyc:upper CY_KINEMATICS_MODE))
  (repeat CY_N_BLADES
    (setq az (+ theta (/ (* 2.0 pi i) CY_N_BLADES))
          p  (cyc:polar CY_R az)
          tg (+ az (* CY_TANGENT_SENSE (/ pi 2.0))))
    (cond
      ((= mode "SINUSOIDAL_RESEARCH")
       (setq pitch (* CY_PITCH_SIGN (cyc:rad CY_PITCH_AMPLITUDE_DEG)
                      (sin (+ az (cyc:rad CY_PITCH_PHASE_DEG))))
             alpha (+ tg pitch)))
      ((member mode '("IDEAL_CYCLOIDAL" "GEOMETRIC_ECCENTRIC"))
       (setq ip (cyc:ideal-pitch az e) pitch (car ip) alpha (cadr ip)))
      ((= mode "MECHANICAL_4BAR")
       (setq alpha (cyc:solve-alpha p e ll CY_D_CRANK tg))
       (if (null alpha)
         (progn
           (princ (strcat "\nLinkage cannot close at rotor angle "
                          (cyc:fmt (cyc:deg theta))
                          " deg. Reduce ECC, change crank radius or rod length."))
           (exit)))
       (setq pitch (cyc:wrap (- alpha tg))))
      (T (princ (strcat "\nUnknown CY_KINEMATICS_MODE: " mode)) (exit)))
    (setq q (cyc:v+ p (cyc:polar CY_D_CRANK alpha)))
    (setq out (cons (list az p alpha pitch q
                          (cyc:ang2 (- (cadr e) (cadr q)) (- (car e) (car q)))
                          (cyc:d2 q e))
                    out))
    (setq i (1+ i)))
  (reverse out))

;;; ===========================================================================
;;; ACTIVEX SOLID PRIMITIVES
;;; ===========================================================================
(defun cyc:init ()
  (setq *cyc-acad* (vlax-get-acad-object)
        *cyc-doc*  (vla-get-ActiveDocument *cyc-acad*)
        *cyc-ms*   (vla-get-ModelSpace *cyc-doc*))
  (regapp "CYCLOROTOR"))

(defun cyc:p3 (x y z) (vlax-3d-point (list (float x) (float y) (float z))))

(defun cyc:cyl (x y z0 rr h)
  ;; Vertical cylinder, base at z0 (AddCylinder takes the centroid).
  (vla-AddCylinder *cyc-ms* (cyc:p3 x y (+ z0 (/ h 2.0))) rr h))

(defun cyc:box (x0 y0 z0 dx dy dz)
  (vla-AddBox *cyc-ms* (cyc:p3 (+ x0 (/ dx 2.0)) (+ y0 (/ dy 2.0)) (+ z0 (/ dz 2.0))) dx dy dz))

(defun cyc:sph (x y z rr) (vla-AddSphere *cyc-ms* (cyc:p3 x y z) rr))

(defun cyc:sub (a b) (vla-Boolean a CYC_SUBTRACT b) a)
(defun cyc:uni (a b) (vla-Boolean a CYC_UNION b) a)
(defun cyc:sub-all (a lst) (foreach b lst (cyc:sub a b)) a)
(defun cyc:uni-all (a lst) (foreach b lst (cyc:uni a b)) a)

(defun cyc:mat (c s tx ty tz)
  (vlax-tmatrix (list (list c (- s) 0.0 tx) (list s c 0.0 ty)
                      (list 0.0 0.0 1.0 tz) (list 0.0 0.0 0.0 1.0))))

(defun cyc:xform (obj tx ty ang)
  ;; Rotate about world Z through origin, then translate.
  (vla-TransformBy obj (cyc:mat (cos ang) (sin ang) (float tx) (float ty) 0.0))
  obj)

(defun cyc:movez (obj dz) (vla-TransformBy obj (cyc:mat 1.0 0.0 0.0 0.0 (float dz))) obj)

(defun cyc:ring (x y z0 ro ri h)
  (cyc:sub (cyc:cyl x y z0 ro h) (cyc:cyl x y (- z0 1.0) ri (+ h 2.0))))

(defun cyc:prism (pts z0 h / arr i pl oa reg sol)
  ;; Extrude a closed 2D point list (x y) from z0 by h.
  (setq arr (vlax-make-safearray vlax-vbDouble (cons 0 (1- (* 2 (length pts))))) i 0)
  (foreach p pts
    (vlax-safearray-put-element arr i (float (car p)))
    (vlax-safearray-put-element arr (1+ i) (float (cadr p)))
    (setq i (+ i 2)))
  (setq pl (vla-AddLightWeightPolyline *cyc-ms* arr))
  (vla-put-Closed pl :vlax-true)
  (vla-put-Elevation pl (float z0))
  (setq oa (vlax-make-safearray vlax-vbObject '(0 . 0)))
  (vlax-safearray-put-element oa 0 pl)
  (setq reg (car (vlax-safearray->list (vlax-variant-value (vla-AddRegion *cyc-ms* oa)))))
  (setq sol (vla-AddExtrudedSolid *cyc-ms* reg (float h) 0.0))
  (vla-Delete pl)
  (vla-Delete reg)
  sol)

(defun cyc:hex (cx cy rr z0 h / pts i a)
  (setq i 0)
  (repeat 6
    (setq a (cyc:rad (+ 30.0 (* 60.0 i)))
          pts (cons (list (+ cx (* rr (cos a))) (+ cy (* rr (sin a)))) pts)
          i (1+ i)))
  (cyc:prism (reverse pts) z0 h))

(defun cyc:bolt (cx cy z0 shank-r shank-h head-r head-h)
  (cyc:uni (cyc:cyl cx cy z0 shank-r shank-h) (cyc:hex cx cy head-r (+ z0 shank-h) head-h)))

(defun cyc:link (p1 p2 w z0 tk h1 h2 / ll ang s)
  ;; Flat rounded-ended link between p1 and p2 with optional end bores.
  (setq ll (cyc:d2 p1 p2))
  (if (<= ll 1e-9) (progn (princ "\nLink endpoints are coincident.") (exit)))
  (setq ang (cyc:ang2 (- (cadr p2) (cadr p1)) (- (car p2) (car p1))))
  (setq s (cyc:uni-all (cyc:box 0.0 (- (/ w 2.0)) z0 ll w tk)
                       (list (cyc:cyl 0.0 0.0 z0 (/ w 2.0) tk) (cyc:cyl ll 0.0 z0 (/ w 2.0) tk))))
  (if h1 (cyc:sub s (cyc:cyl 0.0 0.0 (- z0 1.0) h1 (+ tk 2.0))))
  (if h2 (cyc:sub s (cyc:cyl ll 0.0 (- z0 1.0) h2 (+ tk 2.0))))
  (cyc:xform s (car p1) (cadr p1) ang))

(defun cyc:bearing (cx cy z0 ro ri w br bn / rt outer inner balls pr i a)
  ;; Returns (outer-race inner-race (balls...)).
  (setq rt (min 2.0 (/ (- ro ri) 4.0)))
  (if (or (<= rt 0.0) (<= ro ri)) (progn (princ "\nBearing radii are not ordered.") (exit)))
  (setq outer (cyc:ring cx cy z0 ro (- ro rt) w)
        inner (cyc:ring cx cy z0 (+ ri rt) ri w)
        pr (/ (+ ri ro) 2.0) i 0)
  (repeat bn
    (setq a (/ (* 2.0 pi i) bn)
          balls (cons (cyc:sph (+ cx (* pr (cos a))) (+ cy (* pr (sin a))) (+ z0 (/ w 2.0)) br) balls)
          i (1+ i)))
  (list outer inner (reverse balls)))

(defun cyc:xcyl (x0 x1 y z rr / s)
  ;; Cylinder along +X from x0 to x1 at (y, z).
  (setq s (cyc:cyl 0.0 0.0 0.0 rr (- x1 x0)))
  (vla-TransformBy s (vlax-tmatrix (list (list 0.0 0.0 1.0 (float x0)) (list 0.0 1.0 0.0 (float y))
                                          (list -1.0 0.0 0.0 (float z)) (list 0.0 0.0 0.0 1.0))))
  s)

;;; ===========================================================================
;;; OBJECT REGISTRY / STYLE
;;; ===========================================================================
(setq CYC_LAYERS
  '(("BLADES" "CYC-BLADES" 151) ("LOWERSPIDER" "CYC-SPIDERS" 253) ("UPPERSPIDER" "CYC-SPIDERS" 253)
    ("PITCH" "CYC-PITCH-CRANKS" 8) ("ROTORHW" "CYC-ROTOR-HARDWARE" 30)
    ("DRIVE" "CYC-DRIVE" 254) ("RODS" "CYC-CONTROL-RODS" 250)
    ("FIXED" "CYC-FIXED-HARDWARE" 40) ("FRAME" "CYC-FRAME" 251) ("GUIDES" "CYC-GUIDES" 1)))

(defun cyc:layer-for (grp / rec lay lname)
  (setq rec (assoc grp CYC_LAYERS) lname (cadr rec))
  (if (not (tblsearch "LAYER" lname))
    (progn
      (setq lay (vla-Add (vla-get-Layers *cyc-doc*) lname))
      (vla-put-Color lay (caddr rec))))
  lname)

(defun cyc:rgb (obj rgb / tc)
  (vl-catch-all-apply
    (function (lambda ()
      (setq tc (vla-get-TrueColor obj))
      (vla-SetRGB tc (car rgb) (cadr rgb) (caddr rgb))
      (vla-put-TrueColor obj tc)))))

(defun cyc:style (obj name grp rgb / typ val)
  (vla-put-Layer obj (cyc:layer-for grp))
  (cyc:rgb obj rgb)
  ;; Tag with XData so CYCLOROTOR can find and replace its own objects.
  (setq typ (vlax-make-safearray vlax-vbInteger '(0 . 2))
        val (vlax-make-safearray vlax-vbVariant '(0 . 2)))
  (vlax-safearray-fill typ '(1001 1000 1000))
  (vlax-safearray-fill val (list (vlax-make-variant "CYCLOROTOR")
                                 (vlax-make-variant name) (vlax-make-variant grp)))
  (vl-catch-all-apply 'vla-SetXData (list obj typ val))
  obj)

(defun cyc:add (obj name grp kind idx rgb)
  ;; kind: "ROTOR" | "BLADE" | "PIVOT" | "RODM" | "RODV" | "EYE" | "PIN" | "FIXED"
  (cyc:style obj name grp rgb)
  (setq *cyc-objs* (cons (list obj name grp kind idx (list 0.0 0.0 0.0)) *cyc-objs*))
  obj)

(defun cyc:add-list (objs name grp kind idx rgb)
  (foreach o objs (cyc:add o name grp kind idx rgb)))

(defun cyc:find (name / hit)
  (foreach rec *cyc-objs* (if (= (cadr rec) name) (setq hit (car rec))))
  hit)

(defun cyc:find-prefix (pre / out)
  (foreach rec *cyc-objs*
    (if (wcmatch (cadr rec) (strcat pre "*")) (setq out (cons (car rec) out))))
  (reverse out))

(defun cyc:clear (/ ss i)
  (foreach rec *cyc-objs* (vl-catch-all-apply 'vla-Delete (list (car rec))))
  (setq *cyc-objs* nil)
  (if (setq ss (ssget "_X" '((-3 ("CYCLOROTOR")))))
    (progn (setq i 0) (repeat (sslength ss) (entdel (ssname ss i)) (setq i (1+ i))))))

(defun cyc:idx-name (base i) (strcat base "_" (if (< i 9) "0" "") (itoa (1+ i))))

;;; ===========================================================================
;;; COMPONENT GEOMETRY
;;; ===========================================================================
(defun cyc:naca-points (m p tk c n / i beta x yt yc dy th up lo)
  (setq i 0)
  (repeat (1+ n)
    (setq beta (/ (* pi i) n)
          x (* 0.5 (- 1.0 (cos beta)))
          yt (* 5.0 tk (+ (* 0.2969 (sqrt (max x 0.0))) (* -0.1260 x) (* -0.3516 x x)
                          (* 0.2843 x x x) (* -0.1036 x x x x))))
    (if (and (> m 0.0) (> p 0.0))
      (progn
        (if (< x p)
          (setq yc (* (/ m (* p p)) (- (* 2.0 p x) (* x x)))
                dy (* (/ (* 2.0 m) (* p p)) (- p x)))
          (setq yc (* (/ m (* (- 1.0 p) (- 1.0 p))) (+ (- 1.0 (* 2.0 p)) (* 2.0 p x) (- (* x x))))
                dy (* (/ (* 2.0 m) (* (- 1.0 p) (- 1.0 p))) (- p x))))
        (setq th (atan dy)))
      (setq yc 0.0 th 0.0))
    (setq up (cons (list (* c (- x (* yt (sin th)))) (* c (+ yc (* yt (cos th))))) up)
          lo (cons (list (* c (+ x (* yt (sin th)))) (* c (- yc (* yt (cos th))))) lo)
          i (1+ i)))
  ;; up/lo were consed, so each runs TE..LE. Closed loop: upper LE->TE, then
  ;; lower TE->LE without its two shared end points.
  (append (reverse up) (reverse (cdr (reverse (cdr lo))))))

(defun cyc:keyway (zbase len z0)
  (cyc:box CY_BLADE_KEYWAY_OFFSET (- (/ CY_BLADE_KEYWAY_W 2.0)) (+ zbase z0)
           CY_BLADE_KEYWAY_DEPTH CY_BLADE_KEYWAY_W len))

(defun cyc:make-blade (bz / sx pts blade bore-r boss)
  ;; Pitch axis at local x=y=0; blade spans bz .. bz+SPAN.
  (setq sx (* CY_PIVOT_FRAC CY_CHORD))
  (if (= (cyc:upper CY_BLADE_PROFILE) "FLAT")
    (setq blade (cyc:box (- sx) (- (/ CY_FLAT_BLADE_T 2.0)) bz CY_CHORD CY_FLAT_BLADE_T CY_SPAN))
    (progn
      (setq pts (mapcar '(lambda (q) (list (- (car q) sx) (cadr q)))
                        (cyc:naca-points CY_NACA_M CY_NACA_P CY_NACA_T CY_CHORD CY_NACA_POINTS)))
      (setq blade (cyc:prism pts bz CY_SPAN))))
  ;; Pitch-shaft bore, keyway and fused root boss (_finish_blade_root).
  (setq bore-r (+ CY_PIVOT_SHAFT_R CY_PIVOT_CLEARANCE))
  (cyc:sub blade (cyc:cyl 0.0 0.0 (- bz 1.0) bore-r (+ CY_SPAN 2.0)))
  (cyc:sub blade (cyc:keyway bz CY_BLADE_KEYWAY_L CY_BLADE_KEYWAY_Z0))
  (setq boss (cyc:cyl 0.0 0.0 (+ bz CY_ROOT_BOSS_Z0) CY_ROOT_BOSS_R CY_ROOT_BOSS_H))
  (cyc:sub boss (cyc:cyl 0.0 0.0 (+ bz CY_ROOT_BOSS_Z0 -1.0) bore-r (+ CY_ROOT_BOSS_H 2.0)))
  (cyc:sub boss (cyc:keyway bz CY_BLADE_KEYWAY_L CY_BLADE_KEYWAY_Z0))
  (cyc:uni blade boss))

(defun cyc:make-crank (zc / s)
  (setq s (cyc:link '(0.0 0.0) (list CY_D_CRANK 0.0) CY_CRANK_W zc CY_CRANK_T
                    (+ CY_PIVOT_SHAFT_R CY_CRANK_BORE_CLEARANCE)
                    (+ CY_ROD_PIN_R CY_CRANK_PIN_HOLE_CLEARANCE)))
  (cyc:sub s (cyc:keyway zc (+ CY_CRANK_T 2.0) -1.0)))

(defun cyc:make-pitch-shaft (z0 h zc bz / s)
  (setq s (cyc:cyl 0.0 0.0 z0 CY_PIVOT_SHAFT_R h))
  (cyc:uni s (cyc:box CY_BLADE_KEYWAY_OFFSET (- (/ CY_PITCH_KEY_W 2.0)) zc
                      CY_PITCH_KEY_DEPTH CY_PITCH_KEY_W CY_CRANK_T))
  (cyc:uni s (cyc:box CY_BLADE_KEYWAY_OFFSET (- (/ CY_PITCH_KEY_W 2.0)) (+ bz CY_ROOT_BOSS_Z0)
                      CY_PITCH_KEY_DEPTH CY_PITCH_KEY_W CY_ROOT_BOSS_H))
  ;; v15: hollow CFRP pitch spar 8 x 6 mm (doubles as the blade spar)
  (cyc:sub s (cyc:cyl 0.0 0.0 (- z0 1.0) CY_PIVOT_SHAFT_BORE_R (+ h 2.0))))

(defun cyc:make-rod (ll z0)
  (cyc:link '(0.0 0.0) (list ll 0.0) CY_ROD_W z0 CY_ROD_T CY_ROD_EYE_BORE_R CY_ROD_EYE_BORE_R))

(defun cyc:make-rod-eye (z0 / eye)
  (setq eye (cyc:ring 0.0 0.0 z0 CY_ROD_EYE_R CY_ROD_EYE_BORE_R CY_ROD_EYE_T))
  (cyc:uni-all eye
    (list (cyc:ring 0.0 0.0 (- z0 CY_ROD_EYE_WASHER_T) CY_ROD_EYE_WASHER_R
                    (+ CY_ROD_PIN_R CY_ROD_WASHER_BORE_CLEARANCE) CY_ROD_EYE_WASHER_T)
          (cyc:ring 0.0 0.0 (+ z0 CY_ROD_EYE_T) CY_ROD_EYE_WASHER_R
                    (+ CY_ROD_PIN_R CY_ROD_WASHER_BORE_CLEARANCE) CY_ROD_EYE_WASHER_T))))

(defun cyc:pivots0 (/ i out)
  (setq i 0)
  (repeat CY_N_BLADES
    (setq out (cons (cyc:polar CY_R (/ (* 2.0 pi i) CY_N_BLADES)) out) i (1+ i)))
  (reverse out))

(defun cyc:make-spider (z0 / pv s i a pbz seat-z seat-h lip-z)
  (setq pv (cyc:pivots0)
        s (cyc:cyl 0.0 0.0 z0 CY_HUB_R CY_PLATE_T))
  (foreach p pv (cyc:uni s (cyc:link '(0.0 0.0) p CY_SPIDER_ARM_W z0 CY_PLATE_T nil nil)))
  (if CY_ADD_OUTER_TIES
    (progn
      (setq i 0)
      (repeat CY_N_BLADES
        (cyc:uni s (cyc:link (nth i pv) (nth (rem (1+ i) CY_N_BLADES) pv)
                             CY_SPIDER_RIM_W z0 CY_PLATE_T nil nil))
        (setq i (1+ i)))))
  (cyc:sub s (cyc:cyl 0.0 0.0 (- z0 1.0) (+ CY_SHAFT_R CY_PIVOT_CLEARANCE) (+ CY_PLATE_T 2.0)))
  (foreach p pv
    (cyc:sub s (cyc:cyl (car p) (cadr p) (- z0 1.0) (+ CY_BUSHING_R CY_SEAT_RADIAL_CLEARANCE)
                        (+ CY_PLATE_T 2.0))))
  (setq i 0)
  (repeat CY_SPIDER_BOLT_N
    (setq a (/ (* 2.0 pi i) CY_SPIDER_BOLT_N))
    (cyc:sub s (cyc:cyl (* CY_SPIDER_BOLT_PC (cos a)) (* CY_SPIDER_BOLT_PC (sin a)) (- z0 1.0)
                        CY_SPIDER_BOLT_R (+ CY_PLATE_T 2.0)))
    (setq i (1+ i)))
  ;; Integral pitch-bearing seat bosses + retaining lips.
  (if (< (abs z0) 1e-6)
    (setq pbz (- z0 CY_PITCH_BEARING_LOWER_DROP)
          seat-z pbz
          seat-h (+ CY_PITCH_BEARING_LOWER_DROP CY_PITCH_BEARING_AXIAL_GAP)
          lip-z (+ pbz CY_PITCH_BEARING_WIDTH))
    (setq seat-z (- (+ z0 CY_PLATE_T) CY_PITCH_BEARING_AXIAL_GAP)
          seat-h (+ CY_PITCH_BEARING_WIDTH (* 2.0 CY_PITCH_BEARING_AXIAL_GAP))
          lip-z seat-z))
  (foreach p pv
    (cyc:uni s (cyc:ring (car p) (cadr p) seat-z (+ CY_PITCH_BEARING_OUTER_R CY_PITCH_SEAT_WALL)
                         (+ CY_PITCH_BEARING_OUTER_R CY_SEAT_RADIAL_CLEARANCE) seat-h))
    (cyc:uni s (cyc:ring (car p) (cadr p) lip-z (+ CY_PITCH_BEARING_OUTER_R CY_PITCH_SEAT_WALL)
                         (- CY_PITCH_BEARING_OUTER_R CY_PITCH_SEAT_LIP_OVERLAP) CY_PITCH_SEAT_LIP_T)))
  s)

(defun cyc:make-drive-hub (/ hz s i a)
  (setq hz (- CY_DRIVE_FLANGE_T)
        s (cyc:cyl 0.0 0.0 hz CY_DRIVE_HUB_R CY_DRIVE_FLANGE_T))
  (cyc:sub s (cyc:cyl 0.0 0.0 (- hz 1.0) (+ CY_SHAFT_R CY_SEAT_RADIAL_CLEARANCE) (+ CY_DRIVE_FLANGE_T 2.0)))
  (cyc:sub s (cyc:box (- CY_SHAFT_R CY_SHAFT_KEY_INSET) (- (/ CY_SHAFT_KEYWAY_W 2.0)) (- hz 1.0)
                      CY_SHAFT_KEYWAY_DEPTH CY_SHAFT_KEYWAY_W (+ CY_DRIVE_FLANGE_T 2.0)))
  (setq i 0)
  (repeat CY_DRIVE_BOLT_N
    (setq a (/ (* 2.0 pi i) CY_DRIVE_BOLT_N))
    (cyc:sub s (cyc:cyl (* CY_DRIVE_BOLT_PC (cos a)) (* CY_DRIVE_BOLT_PC (sin a))
                        (- (- CY_PLATE_T) 1.0) CY_DRIVE_BOLT_R (+ CY_PLATE_T 2.0)))
    (setq i (1+ i)))
  s)

(defun cyc:make-coupling (cz / hh fh fl lower upper i a cx cy)
  ;; Two keyed halves with a split flange; returns (lower upper).
  (setq hh (/ CY_COUPLING_HUB_L 2.0) fh (/ CY_COUPLING_FLANGE_T 2.0) fl (- hh fh))
  (setq lower (cyc:uni (cyc:cyl 0.0 0.0 cz CY_COUPLING_HUB_R hh)
                       (cyc:cyl 0.0 0.0 (+ cz fl) CY_COUPLING_FLANGE_R fh))
        upper (cyc:uni (cyc:cyl 0.0 0.0 (+ cz hh) CY_COUPLING_HUB_R hh)
                       (cyc:cyl 0.0 0.0 (+ cz hh) CY_COUPLING_FLANGE_R fh)))
  (foreach pr (list (list lower 0.0) (list upper hh))
    (cyc:sub (car pr) (cyc:cyl 0.0 0.0 (+ cz (cadr pr) -1.0) (+ CY_SHAFT_R CY_SEAT_RADIAL_CLEARANCE) (+ hh 2.0)))
    (cyc:sub (car pr) (cyc:box (- CY_SHAFT_R CY_SHAFT_KEY_INSET) (- (/ CY_SHAFT_KEYWAY_W 2.0))
                               (+ cz (cadr pr) -1.0) CY_SHAFT_KEYWAY_DEPTH CY_SHAFT_KEYWAY_W (+ hh 2.0))))
  (setq i 0)
  (repeat CY_COUPLING_BOLT_N
    (setq a (/ (* 2.0 pi i) CY_COUPLING_BOLT_N)
          cx (* CY_COUPLING_BOLT_PC (cos a)) cy (* CY_COUPLING_BOLT_PC (sin a)))
    (cyc:sub lower (cyc:cyl cx cy (+ cz fl -0.5) CY_COUPLING_BOLT_HOLE_R (+ fh 1.0)))
    (cyc:sub upper (cyc:cyl cx cy (+ cz hh -0.5) CY_COUPLING_BOLT_HOLE_R (+ fh 1.0)))
    (setq i (1+ i)))
  (list lower upper))

(defun cyc:make-collar (z0 h ro ri / s)
  ;; Close-fit shaft collar with a radial set-screw bore.
  (setq s (cyc:ring 0.0 0.0 z0 ro ri h))
  (cyc:sub s (cyc:xcyl (- ri 1.1) (+ ro 0.1) 0.0 (+ z0 (/ h 2.0)) CY_SET_SCREW_HOLE_R)))

(defun cyc:make-set-screw (zm sr ro)
  (cyc:uni (cyc:xcyl sr ro 0.0 zm CY_SET_SCREW_R)
           (cyc:xcyl ro (+ ro CY_SET_SCREW_HEAD_H) 0.0 zm CY_SET_SCREW_HEAD_R)))

(defun cyc:make-housing (bz / ro z0 h s tz th ti to tw)
  (setq ro (+ CY_MAIN_BEARING_HOUSING_R CY_MAIN_HOUSING_WALL)
        z0 (- bz (* 2.0 CY_MAIN_HOUSING_LIP_T))
        h  (+ CY_BEARING_WIDTH (* 3.0 CY_MAIN_HOUSING_LIP_T))
        s  (cyc:ring 0.0 0.0 z0 ro (+ CY_BEARING_OUTER_R CY_SEAT_RADIAL_CLEARANCE) h))
  (cyc:uni s (cyc:ring 0.0 0.0 (- bz CY_MAIN_HOUSING_LIP_T) ro
                       (- CY_BEARING_OUTER_R CY_MAIN_HOUSING_LIP_OVERLAP) CY_MAIN_HOUSING_LIP_T))
  (cyc:uni s (cyc:ring 0.0 0.0 (+ bz CY_BEARING_WIDTH) ro
                       (- CY_BEARING_OUTER_R CY_MAIN_HOUSING_LIP_OVERLAP) CY_MAIN_HOUSING_LIP_T))
  (setq tz (+ bz (/ CY_FRAME_MEMBER_T 2.0))
        th (- (+ z0 h) tz)
        ti (- ro 1.0)
        to (+ ro CY_MAIN_HOUSING_EAR_EXT)
        tw CY_MAIN_HOUSING_EAR_W)
  (if (<= th 0.0) (progn (princ "\nMain bearing housing tab height is non-positive.") (exit)))
  (cyc:uni-all s
    (list (cyc:box ti (- (/ tw 2.0)) tz (- to ti) tw th)
          (cyc:box (- to) (- (/ tw 2.0)) tz (- to ti) tw th)
          (cyc:box (- (/ tw 2.0)) ti tz tw (- to ti) th)
          (cyc:box (- (/ tw 2.0)) (- to) tz tw (- to ti) th)))
  (foreach p (cyc:cross4 CY_MAIN_HOUSING_BOLT_PC)
    (cyc:sub s (cyc:cyl (car p) (cadr p) (- tz 1.0) CY_MAIN_HOUSING_BOLT_HOLE_R (+ th 2.0))))
  s)

(defun cyc:pedestal-half ()
  (min CY_PEDESTAL_HALF_MAX (max CY_PEDESTAL_HALF_MIN (- CY_R CY_PEDESTAL_PIVOT_MARGIN))))

(defun cyc:motor-bolt-points (/ j a out)
  (setq j 0)
  (repeat 4
    (setq a (cyc:rad (+ 45.0 (* 90.0 j)))
          out (cons (list (* (- (/ CY_MOTOR_MOUNT_W 2.0) CY_MOTOR_BOLT_INSET) (cos a))
                          (* (- (/ CY_MOTOR_MOUNT_D 2.0) CY_MOTOR_BOLT_INSET) (sin a))) out)
          j (1+ j)))
  (reverse out))

;;; ===========================================================================
;;; BUILD  (build() in the Python file)
;;; ===========================================================================
(defun cyc:build (/ tt-r tt-z vb-z theta0 e zlo bz0 zb1 zhi zc brz rbz rtz lbz ubz cz mpz
                    worst ph s i p0 bl pz0 ph-h brg z-i
                    cmz sbz stz mkz msz0 msz1 mtkz cbz a c b nut ecc-pb pin-top
                    post-b base-z base specs hz xspan cross-len opening lst x sd sp d p sx sy)
  (cyc:init)
  (cyc:validate T)
  (setq *cyc-layout* (cyc:layout)
        theta0 (cyc:rad CY_THETA_DEG)
        e (list (* CY_ECC (cos (cyc:rad CY_ECC_ANGLE_DEG))) (* CY_ECC (sin (cyc:rad CY_ECC_ANGLE_DEG))))
        *cyc-E* e
        zlo (cyc:L "z_plate_lo") bz0 (cyc:L "blade_z0") zb1 (cyc:L "z_blade1")
        zhi (cyc:L "z_plate_hi") zc (cyc:L "z_control")
        brz (cyc:L "base_rod_z") rbz (cyc:L "rod_bottom_z") rtz (cyc:L "rod_top_z")
        lbz (cyc:L "lower_bearing_z") ubz (cyc:L "upper_bearing_z")
        cz (cyc:L "coupling_z") mpz (cyc:L "motor_plate_z"))
  (princ "\nSolving rod length...")
  (setq *cyc-rodlen* (if CY_AUTO_ROD_LENGTH (cyc:rod-length theta0 e CY_D_CRANK) CY_MANUAL_ROD_LENGTH))
  (if (<= *cyc-rodlen* 0.0) (progn (princ "\nRod length must be positive.") (exit)))

  (princ "\n================================================")
  (princ "\nCYCLO-ROTOR  (AutoCAD port of V14 audited candidate)")
  (princ (strcat "\nBlades           : " (itoa CY_N_BLADES)))
  (princ (strcat "\nPitch radius     : " (cyc:fmt CY_R)))
  (princ (strcat "\nBlade span/chord : " (cyc:fmt CY_SPAN) " / " (cyc:fmt CY_CHORD) "  " CY_BLADE_PROFILE))
  (princ (strcat "\nCrank arm radius : " (cyc:fmt CY_D_CRANK) " mm"))
  (princ (strcat "\nEccentricity     : " (cyc:fmt CY_ECC) " mm @ " (cyc:fmt CY_ECC_ANGLE_DEG) " deg"))
  (princ (strcat "\nRod length       : " (rtos *cyc-rodlen* 2 4)))
  (princ (strcat "\nBlade Z          : " (cyc:fmt bz0) " -> " (cyc:fmt zb1)))
  (princ (strcat "\nSpider Z         : " (cyc:fmt zlo) " -> " (cyc:fmt zhi)))
  (princ (strcat "\nCrank Z          : " (cyc:fmt zc) " -> " (cyc:fmt (+ zc CY_CRANK_T))))
  (princ (strcat "\nRod Z layers     : " (cyc:fmt rbz) " -> " (cyc:fmt rtz)))
  (princ "\n================================================")

  (if (= (cyc:upper CY_KINEMATICS_MODE) "MECHANICAL_4BAR")
    (progn
      (setq worst (cyc:sweep-check e *cyc-rodlen* CY_LINKAGE_SWEEP_SAMPLES))
      (princ (strcat "\nLinkage max closure ratio: " (rtos (car worst) 2 5)
                     " at rotor angle " (cyc:fmt (cadr worst)) " deg"))
      (if (not (caddr worst))
        (progn (alert "Full 360-degree linkage sweep failed.\nThe ECC / crank / rod dimensions do not give a complete revolution.")
               (exit)))
      (if (> (car worst) CY_LINKAGE_TOGGLE_WARN_RATIO)
        (princ "\nWARNING: linkage approaches a toggle/singular condition.")))
    (princ (strcat "\nKinematic mode '" CY_KINEMATICS_MODE "': rods are visual links of varying length.")))

  (vla-StartUndoMark *cyc-doc*)
  (cyc:clear)
  (setq *cyc-manual* (cyc:zeros CY_N_BLADES) *cyc-exploded* nil)
  (setvar "INSUNITS" 4)

  ;; ---------------- spiders ----------------
  (princ "\nBuilding spiders...")
  (cyc:add (cyc:make-spider zlo) "LowerSpider" "LOWERSPIDER" "ROTOR" 0 CY_C_PLATE)
  (cyc:add (cyc:make-spider zhi) "UpperSpider" "UPPERSPIDER" "ROTOR" 0 CY_C_PLATE)

  ;; ---------------- drive shaft / hub / coupling ----------------
  (princ "\nBuilding drive...")
  (setq cmz (+ cz (/ CY_COUPLING_HUB_L 2.0)))
  (if (= (cyc:upper CY_DRIVE_SIDE) "TOP")
    (setq sbz (- lbz CY_MAIN_SHAFT_BELOW_BEARING) stz cmz mkz cz
          msz0 cmz msz1 (+ mpz CY_MOTOR_MOUNT_T CY_MOTOR_SHAFT_EXT) mtkz cmz)
    (setq sbz cmz stz (+ zhi CY_PLATE_T CY_SHAFT_TOP_EXT) mkz cmz
          msz0 (- mpz CY_MOTOR_SHAFT_EXT) msz1 cmz mtkz cz))
  (if (<= (- stz sbz) 0.0) (progn (princ "\nDrive-side shaft segment has non-positive length.") (exit)))
  (setq s (cyc:cyl 0.0 0.0 sbz CY_SHAFT_R (- stz sbz)))
  (cyc:uni s (cyc:box (- CY_SHAFT_R CY_SHAFT_KEY_INSET) (- (/ CY_SHAFT_KEY_W 2.0)) (- CY_DRIVE_FLANGE_T)
                      CY_SHAFT_KEY_DEPTH CY_SHAFT_KEY_W CY_DRIVE_FLANGE_T))
  (cyc:uni s (cyc:box (- CY_SHAFT_R CY_SHAFT_KEY_INSET) (- (/ CY_SHAFT_KEY_W 2.0)) mkz
                      CY_SHAFT_KEY_DEPTH CY_SHAFT_KEY_W (/ CY_COUPLING_HUB_L 2.0)))
  (cyc:sub s (cyc:cyl 0.0 0.0 (- sbz 1.0) CY_SHAFT_BORE_R (+ (- stz sbz) 2.0)))   ; v15 tube
  (cyc:add s "MainShaft" "DRIVE" "ROTOR" 0 CY_C_SHAFT)
  (setq s (cyc:cyl 0.0 0.0 msz0 CY_SHAFT_R (- msz1 msz0)))
  (cyc:uni s (cyc:box (- CY_SHAFT_R CY_SHAFT_KEY_INSET) (- (/ CY_SHAFT_KEY_W 2.0)) mtkz
                      CY_SHAFT_KEY_DEPTH CY_SHAFT_KEY_W (/ CY_COUPLING_HUB_L 2.0)))
  (cyc:add s "MotorShaftStub" "DRIVE" "ROTOR" 0 CY_C_SHAFT)
  (cyc:add (cyc:make-drive-hub) "DriveHub" "DRIVE" "ROTOR" 0 CY_C_STEEL)

  (setq hz (+ zhi CY_PLATE_T))
  (cyc:add (cyc:make-collar hz CY_SHAFT_COLLAR_T CY_SHAFT_COLLAR_R (+ CY_SHAFT_R CY_SEAT_RADIAL_CLEARANCE))
           "UpperShaftCollar" "DRIVE" "ROTOR" 0 CY_C_STEEL)
  (cyc:add (cyc:make-set-screw (+ hz (/ CY_SHAFT_COLLAR_T 2.0)) CY_SHAFT_R CY_SHAFT_COLLAR_R)
           "UpperShaftCollar_SetScrew" "DRIVE" "ROTOR" 0 CY_C_HARD)

  (setq lst (cyc:make-coupling cz))
  (cyc:add (car lst) "FlexibleCoupling_Lower" "DRIVE" "ROTOR" 0 CY_C_STEEL)
  (cyc:add (cadr lst) "FlexibleCoupling_Upper" "DRIVE" "ROTOR" 0 CY_C_STEEL)
  (setq cbz (+ cz (- (/ CY_COUPLING_HUB_L 2.0) (/ CY_COUPLING_FLANGE_T 2.0) CY_COUPLING_BOLT_STANDOFF)) i 0)
  (repeat CY_COUPLING_BOLT_N
    (setq a (/ (* 2.0 pi i) CY_COUPLING_BOLT_N)
          c (list (* CY_COUPLING_BOLT_PC (cos a)) (* CY_COUPLING_BOLT_PC (sin a))))
    (cyc:add (cyc:bolt (car c) (cadr c) cbz (* CY_COUPLING_BOLT_R 0.65)
                       (+ CY_COUPLING_FLANGE_T CY_COUPLING_BOLT_STANDOFF)
                       (* CY_COUPLING_BOLT_R 1.4) CY_COUPLING_BOLT_HEAD_H)
             (cyc:idx-name "CouplingBolt" i) "DRIVE" "ROTOR" 0 CY_C_HARD)
    (setq nut (cyc:hex (car c) (cadr c) CY_COUPLING_NUT_R cbz CY_COUPLING_NUT_H))
    (cyc:sub nut (cyc:cyl (car c) (cadr c) (- cbz 1.0) (* CY_COUPLING_BOLT_R 0.75) (+ CY_COUPLING_NUT_H 2.0)))
    (cyc:add nut (cyc:idx-name "CouplingNut" i) "DRIVE" "ROTOR" 0 CY_C_HARD)
    (setq i (1+ i)))

  ;; ---------------- spider bolts (lower plate) ----------------
  (setq i 0)
  (repeat CY_SPIDER_BOLT_N
    (setq a (/ (* 2.0 pi i) CY_SPIDER_BOLT_N))
    (cyc:add (cyc:bolt (* CY_SPIDER_BOLT_PC (cos a)) (* CY_SPIDER_BOLT_PC (sin a))
                       (- zlo CY_DRIVE_FLANGE_T) (* CY_SPIDER_BOLT_R CY_SPIDER_BOLT_SHANK_FACTOR)
                       (+ CY_DRIVE_FLANGE_T CY_PLATE_T)
                       (* CY_SPIDER_BOLT_R CY_SPIDER_BOLT_HEAD_FACTOR) CY_SPIDER_BOLT_HEAD_H)
             (strcat "SpiderBolt_1_" (itoa (1+ i))) "ROTORHW" "ROTOR" 0 CY_C_HARD)
    (setq i (1+ i)))

  ;; ---------------- blades, cranks, pitch shafts, bearings ----------------
  (princ "\nBuilding blades and pitch hardware...")
  (setq i 0)
  (repeat CY_N_BLADES
    (setq p0 (cyc:polar CY_R (/ (* 2.0 pi i) CY_N_BLADES)))
    (cyc:add (cyc:make-blade bz0) (cyc:idx-name "Blade" i) "BLADES" "BLADE" i CY_C_BLADE)
    (cyc:add (cyc:make-crank zc) (cyc:idx-name "CrankArm" i) "PITCH" "PIVOT" i CY_C_STEEL)
    (setq pz0 (- zc CY_PITCH_SHAFT_END_EXT)
          ph-h (- (+ zhi CY_PLATE_T CY_PITCH_BEARING_WIDTH CY_PITCH_SHAFT_END_EXT) pz0))
    (cyc:add (cyc:make-pitch-shaft pz0 ph-h zc bz0) (cyc:idx-name "PitchShaft" i) "ROTORHW" "PIVOT" i CY_C_SHAFT)
    (cyc:add (cyc:ring (car p0) (cadr p0) (+ zc CY_CRANK_T) (+ CY_ROOT_BOSS_R CY_CRANK_SHAFT_COLLAR_EXTRA_R)
                       (+ CY_PIVOT_SHAFT_R CY_COLLAR_BORE_CLEARANCE) CY_CRANK_SHAFT_COLLAR_H)
             (cyc:idx-name "CrankShaftCollar" i) "ROTORHW" "ROTOR" 0 CY_C_STEEL)
    (foreach sd (list (list "Lower" zlo) (list "Upper" (- (+ zhi CY_PLATE_T) CY_BUSHING_H)))
      (cyc:add (cyc:ring (car p0) (cadr p0) (cadr sd) CY_BUSHING_R
                         (+ CY_PIVOT_SHAFT_R CY_PIVOT_CLEARANCE) CY_BUSHING_H)
               (strcat (cyc:idx-name "Bushing" i) "_" (car sd)) "ROTORHW" "ROTOR" 0 CY_C_BRONZE))
    (if CY_ADD_PIVOT_BEARINGS
      (foreach sd (list (list "Lower" (cyc:L "lower_pitch_bearing_z"))
                        (list "Upper" (cyc:L "upper_pitch_bearing_z")))
        ;; outer race + balls ride with the rotor; inner race follows the pitch shaft
        (setq brg (cyc:bearing (car p0) (cadr p0) (cadr sd) CY_PITCH_BEARING_OUTER_R CY_PITCH_BEARING_INNER_R
                               CY_PITCH_BEARING_WIDTH CY_PITCH_BEARING_BALL_R CY_PITCH_BEARING_BALL_COUNT))
        (cyc:add (car brg) (strcat (cyc:idx-name "PitchBearing" i) "_" (car sd)) "ROTORHW" "ROTOR" 0 CY_C_BRONZE)
        (cyc:add-list (caddr brg) (strcat (cyc:idx-name "PitchBearing" i) "_" (car sd) "_Ball")
                      "ROTORHW" "ROTOR" 0 CY_C_BRONZE)
        ;; inner race is re-created at the pitch axis origin so it can rotate with the shaft
        (vla-Delete (cadr brg))
        (cyc:add (cyc:ring 0.0 0.0 (cadr sd)
                           (+ CY_PITCH_BEARING_INNER_R (min 2.0 (/ (- CY_PITCH_BEARING_OUTER_R CY_PITCH_BEARING_INNER_R) 4.0)))
                           CY_PITCH_BEARING_INNER_R CY_PITCH_BEARING_WIDTH)
                 (strcat (cyc:idx-name "PitchBearing" i) "_" (car sd) "_InnerRace") "ROTORHW" "PIVOT" i CY_C_BRONZE)))
    (cyc:add (cyc:ring (car p0) (cadr p0) (- (cyc:L "lower_pitch_bearing_z") CY_WASHER_T) CY_WASHER_R
                       (+ CY_PIVOT_SHAFT_R CY_WASHER_BORE_CLEARANCE) CY_WASHER_T)
             (cyc:idx-name "LowerWasher" i) "ROTORHW" "ROTOR" 0 CY_C_HARD)
    (cyc:add (cyc:ring (car p0) (cadr p0) (+ (cyc:L "upper_pitch_bearing_z") CY_PITCH_BEARING_WIDTH) CY_WASHER_R
                       (+ CY_PIVOT_SHAFT_R CY_WASHER_BORE_CLEARANCE) CY_WASHER_T)
             (cyc:idx-name "UpperWasher" i) "ROTORHW" "ROTOR" 0 CY_C_HARD)
    (setq i (1+ i)))

  ;; ---------------- control rods, rod eyes, crank pins ----------------
  (princ "\nBuilding control rods...")
  (setq i 0)
  (repeat CY_N_BLADES
    (setq z-i (- brz (* i (cyc:L "rod_pitch"))))
    (if (= (cyc:upper CY_KINEMATICS_MODE) "MECHANICAL_4BAR")
      (cyc:add (cyc:make-rod *cyc-rodlen* z-i) (cyc:idx-name "ControlRod" i) "RODS" "RODM" i CY_C_FRAME)
      (cyc:add (cyc:make-rod *cyc-rodlen* z-i) (cyc:idx-name "ControlRod" i) "RODS" "RODV" i CY_C_FRAME))
    (cyc:add (cyc:make-rod-eye z-i) (cyc:idx-name "RodEye" i) "RODS" "EYE" i CY_C_STEEL)
    (setq pin-top (+ zc CY_CRANK_T CY_ROD_PIN_ABOVE_CRANK))
    (cyc:add (cyc:cyl 0.0 0.0 (- z-i CY_ROD_PIN_BELOW_EYE) CY_ROD_PIN_R
                      (- pin-top (- z-i CY_ROD_PIN_BELOW_EYE)))
             (cyc:idx-name "CrankJointPin" i) "RODS" "PIN" i CY_C_HARD)
    (cyc:add (cyc:ring (car e) (cadr e) (+ z-i CY_ROD_T CY_ROD_EYE_COLLAR_GAP) CY_ROD_EYE_R
                       CY_ROD_EYE_BORE_R CY_ROD_EYE_COLLAR_T)
             (cyc:idx-name "FixedRodEndCollar" i) "FIXED" "FIXED" i CY_C_HARD)
    (setq i (1+ i)))

  ;; ---------------- fixed eccentric support ----------------
  (princ "\nBuilding eccentric support...")
  (setq ecc-pb (cyc:L "ecc_pin_bottom") post-b (cyc:L "ecc_post_bottom"))
  (cyc:add (cyc:cyl (car e) (cadr e) ecc-pb CY_ECC_PIN_R (- (+ rtz CY_ROD_T CY_ECC_PIN_TOP_EXT) ecc-pb))
           "FixedEccentricPin" "FIXED" "FIXED" 0 CY_C_BRONZE)
  (setq brg (cyc:bearing (car e) (cadr e) ecc-pb CY_ECC_BEARING_OUTER_R CY_ECC_BEARING_INNER_R
                         CY_ECC_BEARING_WIDTH CY_ECC_BEARING_BALL_R CY_ECC_BEARING_BALL_COUNT))
  (cyc:add (car brg) "EccentricBearing" "FIXED" "FIXED" 0 CY_C_BRONZE)
  (cyc:add (cadr brg) "EccentricBearing_InnerRace" "FIXED" "FIXED" 0 CY_C_BRONZE)
  (cyc:add-list (caddr brg) "EccentricBearing_Ball" "FIXED" "FIXED" 0 CY_C_BRONZE)
  (setq s (cyc:uni (cyc:cyl (car e) (cadr e) post-b CY_ECC_POST_R (- ecc-pb post-b))
                   (cyc:cyl (car e) (cadr e) post-b CY_ECC_POST_FLANGE_R CY_ECC_POST_FLANGE_T)))
  (foreach d (cyc:cross4 CY_ECC_POST_BOLT_OFFSET)
    (cyc:sub s (cyc:cyl (+ (car e) (car d)) (+ (cadr e) (cadr d)) (- post-b 1.0)
                        CY_ECC_POST_BOLT_HOLE_R (+ CY_ECC_POST_FLANGE_T 2.0))))
  (cyc:add s "EccentricSupportPost" "FRAME" "FIXED" 0 CY_C_FRAME)
  (setq base-z (- post-b CY_ECC_BASE_T)
        base (cyc:box (- (car e) (/ CY_ECC_BASE_W 2.0)) (- (cadr e) (/ CY_ECC_BASE_D 2.0)) base-z
                      CY_ECC_BASE_W CY_ECC_BASE_D CY_ECC_BASE_T))
  (foreach d (cyc:cross4 CY_ECC_POST_BOLT_OFFSET)
    (cyc:sub base (cyc:cyl (+ (car e) (car d)) (+ (cadr e) (cadr d)) (- base-z 1.0)
                           CY_ECC_POST_BOLT_HOLE_R (+ CY_ECC_BASE_T 2.0))))
  (foreach sx '(-1.0 1.0)
    (foreach sy '(-1.0 1.0)
      (cyc:sub base (cyc:cyl (+ (car e) (* sx (- (/ CY_ECC_BASE_W 2.0) CY_ECC_BASE_BOLT_INSET)))
                             (+ (cadr e) (* sy (- (/ CY_ECC_BASE_D 2.0) CY_ECC_BASE_BOLT_INSET)))
                             (- base-z 1.0) CY_ECC_BASE_BOLT_HOLE_R (+ CY_ECC_BASE_T 2.0)))))
  (cyc:add base "EccentricSupportBase" "FRAME" "FIXED" 0 CY_C_FRAME)
  (setq i 0)
  (foreach d (cyc:cross4 CY_ECC_POST_BOLT_OFFSET)
    (cyc:add (cyc:bolt (+ (car e) (car d)) (+ (cadr e) (cadr d)) base-z CY_ECC_POST_BOLT_R
                       (+ CY_ECC_BASE_T CY_ECC_POST_FLANGE_T) CY_ECC_POST_BOLT_HEAD_R 2.0)
             (cyc:idx-name "EccentricPostBaseBolt" i) "FIXED" "FIXED" 0 CY_C_HARD)
    (setq i (1+ i)))
  (cyc:add (cyc:ring (car e) (cadr e) (- ecc-pb CY_ECC_BOTTOM_WASHER_T) CY_ECC_BOTTOM_WASHER_R
                     (+ CY_ECC_PIN_R CY_ECC_WASHER_BORE_CLEARANCE) CY_ECC_BOTTOM_WASHER_T)
           "EccentricBottomWasher" "FIXED" "FIXED" 0 CY_C_HARD)

  ;; ---------------- v15: thrust-vectoring turntable ----------------
  ;; The eccentric base sits on a turntable that rotates about the rotor axis.
  ;; A servo pinion drives the turntable gear rim; rotating it by d rotates the
  ;; eccentric point E, the whole pitch schedule and hence the thrust vector by d
  ;; (kinematic identity, unit-tested in tools/tests/test_kinematics.py).
  (princ "\nBuilding v15 vectoring turntable...")
  (setq tt-r (+ CY_ECC (/ CY_ECC_BASE_W 2.0) CY_VEC_TT_MARGIN)
        tt-z (- base-z CY_VEC_TT_T))
  (setq s (cyc:cyl 0.0 0.0 tt-z tt-r CY_VEC_TT_T))
  (cyc:sub s (cyc:cyl 0.0 0.0 (- tt-z 1.0) CY_VEC_TT_BORE_R (+ CY_VEC_TT_T 2.0)))
  (cyc:add s "VectorTurntable" "FRAME" "FIXED" 0 CY_C_BRONZE)
  (cyc:add (cyc:ring 0.0 0.0 tt-z (+ tt-r CY_VEC_GEAR_H) tt-r CY_VEC_TT_T)
           "VectorTurntableGearRim" "FRAME" "FIXED" 0 CY_C_BRONZE)
  (setq brg (cyc:bearing 0.0 0.0 (- tt-z CY_VEC_BRG_W) CY_VEC_BRG_OR CY_VEC_BRG_IR CY_VEC_BRG_W 1.0 10))
  (cyc:add (car brg) "VectorTurntableBearing" "FRAME" "FIXED" 0 CY_C_HARD)
  (cyc:add (cadr brg) "VectorTurntableBearing_InnerRace" "FRAME" "FIXED" 0 CY_C_HARD)
  (cyc:add-list (caddr brg) "VectorTurntableBearing_Ball" "FRAME" "FIXED" 0 CY_C_HARD)
  (setq vb-z (- tt-z CY_VEC_BRG_W CY_VEC_BASE_T))
  (setq s (cyc:box (- (+ tt-r CY_VEC_GEAR_H 4.0)) (- (+ tt-r 3.0)) vb-z
                   (+ (* 2.0 (+ tt-r CY_VEC_GEAR_H)) 4.0 (* 2.0 CY_VEC_PINION_R) 18.0) (* 2.0 (+ tt-r 3.0)) CY_VEC_BASE_T))
  (cyc:add s "VectorBasePlate" "FRAME" "FIXED" 0 CY_C_FRAME)
  (cyc:add (cyc:cyl 0.0 0.0 vb-z CY_VEC_BRG_IR (+ CY_VEC_BASE_T CY_VEC_BRG_W))
           "VectorBearingSpigot" "FRAME" "FIXED" 0 CY_C_FRAME)
  ;; servo envelope (Hitec HS-5085MG class, ~29 x 13 x 30 mm, UNVERIFIED) + pinion
  (setq sx (+ tt-r CY_VEC_GEAR_H CY_VEC_PINION_R))
  (cyc:add (cyc:box (- sx (/ CY_VEC_SERVO_L 2.0)) (- (/ CY_VEC_SERVO_W 2.0)) (- vb-z CY_VEC_SERVO_H)
                    CY_VEC_SERVO_L CY_VEC_SERVO_W CY_VEC_SERVO_H)
           "VectorServo" "FRAME" "FIXED" 0 CY_C_STEEL)
  (cyc:add (cyc:cyl sx 0.0 vb-z 2.0 (+ CY_VEC_BASE_T CY_VEC_BRG_W 1.0))
           "VectorServoOutputShaft" "FRAME" "FIXED" 0 CY_C_HARD)
  (cyc:add (cyc:cyl sx 0.0 tt-z CY_VEC_PINION_R CY_VEC_TT_T)
           "VectorServoPinionGear" "FRAME" "FIXED" 0 CY_C_HARD)

  ;; ---------------- main shaft bearings, collars, housings ----------------
  (princ "\nBuilding main bearings and frame...")
  (foreach sd (list (list "Lower" lbz) (list "Upper" ubz))
    (setq brg (cyc:bearing 0.0 0.0 (cadr sd) CY_BEARING_OUTER_R CY_BEARING_INNER_R CY_BEARING_WIDTH
                           CY_BEARING_BALL_R CY_BEARING_BALL_COUNT))
    (cyc:add (car brg) (strcat "MainBearing_" (car sd)) "FIXED" "FIXED" 0 CY_C_BRONZE)
    (cyc:add-list (caddr brg) (strcat "MainBearing_" (car sd) "_Ball") "FIXED" "FIXED" 0 CY_C_BRONZE)
    (cyc:add (cadr brg) (strcat "MainBearing_" (car sd) "_InnerRace") "DRIVE" "ROTOR" 0 CY_C_BRONZE)
    (cyc:add (cyc:make-housing (cadr sd)) (strcat "MainBearingHousing_" (car sd)) "FIXED" "FIXED" 0 CY_C_FRAME)
    (setq i 0)
    (foreach p (cyc:cross4 CY_MAIN_HOUSING_BOLT_PC)
      (cyc:add (cyc:bolt (car p) (cadr p) (- (+ (cadr sd) (/ CY_FRAME_MEMBER_T 2.0)) CY_FRAME_MEMBER_T)
                         CY_MAIN_HOUSING_BOLT_R (+ CY_FRAME_MEMBER_T 4.0) CY_MAIN_HOUSING_BOLT_HEAD_R 2.0)
               (strcat "MainBearingHousingBolt_" (car sd) "_" (itoa (1+ i))) "FIXED" "FIXED" 0 CY_C_HARD)
      (setq i (1+ i))))
  (setq specs (list (list "MainShaftBearingShoulder_Lower" (- lbz CY_SHAFT_SHOULDER_H) CY_SHAFT_SHOULDER_H)
                    (list "MainShaftBearingRetainer_Lower" (+ lbz CY_BEARING_WIDTH) (- CY_DRIVE_FLANGE_T 2.0))
                    (list "MainShaftBearingShoulder_Upper" (- ubz CY_SHAFT_SHOULDER_H) CY_SHAFT_SHOULDER_H)
                    (list "MainShaftBearingRetainer_Upper" (+ ubz CY_BEARING_WIDTH) CY_SHAFT_COLLAR_T)))
  (foreach sp specs
    (cyc:add (cyc:make-collar (cadr sp) (caddr sp) CY_SHAFT_RETAINER_COLLAR_R
                              (+ CY_SHAFT_R CY_SHAFT_COLLAR_BORE_CLEARANCE))
             (car sp) "DRIVE" "ROTOR" 0 CY_C_STEEL)
    (cyc:add (cyc:make-set-screw (+ (cadr sp) (/ (caddr sp) 2.0)) CY_SHAFT_R CY_SHAFT_RETAINER_COLLAR_R)
             (strcat (car sp) "_SetScrew") "DRIVE" "ROTOR" 0 CY_C_HARD))

  ;; ---------------- stationary frame ----------------
  (if CY_ADD_FRAME
    (progn
      (setq xspan (+ CY_R CY_FRAME_MARGIN)
            cross-len (* 2.0 (+ xspan CY_FRAME_COLUMN_R CY_FRAME_COLUMN_END_CLEARANCE))
            ph (cyc:pedestal-half)
            opening (+ CY_MAIN_BEARING_HOUSING_R CY_MAIN_HOUSING_WALL CY_FRAME_OPENING_CLEARANCE))
      (setq s (cyc:box (- ph) (- ph) (- lbz (/ CY_FRAME_MEMBER_T 2.0)) (* 2.0 ph) (* 2.0 ph) CY_FRAME_MEMBER_T))
      (cyc:sub s (cyc:cyl 0.0 0.0 (- lbz (/ CY_FRAME_MEMBER_T 2.0) 1.0) opening (+ CY_FRAME_MEMBER_T 2.0)))
      (foreach p (cyc:cross4 CY_MAIN_HOUSING_BOLT_PC)
        (cyc:sub s (cyc:cyl (car p) (cadr p) (- lbz (/ CY_FRAME_MEMBER_T 2.0) 1.0)
                            CY_MAIN_HOUSING_BOLT_HOLE_R (+ CY_FRAME_MEMBER_T 2.0))))
      (cyc:add s "LowerBearingCrossMember" "FRAME" "FIXED" 0 CY_C_FRAME)
      (if CY_ADD_UPPER_BEARING_CROSSMEMBER
        (progn
          (setq s (cyc:box (- (/ cross-len 2.0)) (- (/ CY_FRAME_MEMBER_W 2.0)) (- ubz (/ CY_FRAME_MEMBER_T 2.0))
                           cross-len CY_FRAME_MEMBER_W CY_FRAME_MEMBER_T))
          (cyc:sub s (cyc:cyl 0.0 0.0 (- ubz (/ CY_FRAME_MEMBER_T 2.0) 1.0) opening (+ CY_FRAME_MEMBER_T 2.0)))
          (foreach p (cyc:cross4 CY_MAIN_HOUSING_BOLT_PC)
            (cyc:sub s (cyc:cyl (car p) (cadr p) (- ubz (/ CY_FRAME_MEMBER_T 2.0) 1.0)
                                CY_MAIN_HOUSING_BOLT_HOLE_R (+ CY_FRAME_MEMBER_T 2.0))))
          (cyc:add s "UpperBearingCrossMember" "FRAME" "FIXED" 0 CY_C_FRAME)))
      ;; motor plate
      (setq s (cyc:box (- (/ CY_MOTOR_MOUNT_W 2.0)) (- (/ CY_MOTOR_MOUNT_D 2.0)) mpz
                       CY_MOTOR_MOUNT_W CY_MOTOR_MOUNT_D CY_MOTOR_MOUNT_T))
      (cyc:sub s (cyc:cyl 0.0 0.0 (- mpz 1.0) (+ CY_COUPLING_HUB_R CY_MOTOR_PLATE_OPENING_CLEARANCE)
                          (+ CY_MOTOR_MOUNT_T 2.0)))
      (foreach p (cyc:motor-bolt-points)
        (cyc:sub s (cyc:cyl (car p) (cadr p) (- mpz 1.0) CY_MOTOR_BOLT_HOLE_R (+ CY_MOTOR_MOUNT_T 2.0))))
      (cyc:add s "MotorMountPlate" "FRAME" "FIXED" 0 CY_C_FRAME)
      ;; columns between upper crossmember level and motor plate
      (setq a (+ ubz (/ CY_FRAME_MEMBER_T 2.0)))
      (if (> mpz a)
        (setq b a c (- mpz a))
        (setq b (+ mpz CY_MOTOR_MOUNT_T) c (- ubz b)))
      (if (<= c 1e-6) (progn (princ "\nStationary frame column height is non-positive.") (exit)))
      (setq i 0)
      (foreach x (list (- xspan) xspan)
        (cyc:add (cyc:cyl x 0.0 b CY_FRAME_COLUMN_R c) (strcat "MainFrameColumn_" (itoa (setq i (1+ i))))
                 "FRAME" "FIXED" 0 CY_C_FRAME))
      (setq i 0)
      (foreach p (cyc:motor-bolt-points)
        (cyc:add (cyc:bolt (car p) (cadr p) mpz CY_MOTOR_BOLT_R CY_MOTOR_BOLT_L CY_MOTOR_BOLT_HEAD_R 2.0)
                 (strcat "MotorMountBolt_" (itoa (setq i (1+ i)))) "FIXED" "FIXED" 0 CY_C_HARD))))

  ;; ---------------- construction guides ----------------
  (if CY_SHOW_REFERENCE_AXES
    (progn
      (cyc:add (vla-AddCircle *cyc-ms* (cyc:p3 0 0 (- brz 7.0)) CY_R) "RotorPitchCircle" "GUIDES" "FIXED" 0 CY_C_GUIDE)
      (if (> CY_ECC 0.0)
        (cyc:add (vla-AddLine *cyc-ms* (cyc:p3 0 0 (- brz 7.0)) (cyc:p3 (car e) (cadr e) (- brz 7.0)))
                 "CenterToEccentricGuide" "GUIDES" "FIXED" 0 CY_C_GUIDE))))
  (if CY_SHOW_LINKAGE_GUIDES
    (progn
      (setq i 0)
      (foreach b (cyc:kin-state theta0 e *cyc-rodlen*)
        (setq z-i (- brz (* i (cyc:L "rod_pitch")) 6.0))
        (cyc:add (vla-AddLine *cyc-ms* (cyc:p3 (car (nth 4 b)) (cadr (nth 4 b)) z-i) (cyc:p3 (car e) (cadr e) z-i))
                 (cyc:idx-name "LinkageGuide" i) "GUIDES" "FIXED" 0 CY_C_GUIDE)
        (setq i (1+ i)))))

  (setq *cyc-objs* (reverse *cyc-objs*))
  ;; ---------------- initial kinematic placement ----------------
  (cyc:update CY_THETA_DEG)
  (vla-EndUndoMark *cyc-doc*)
  (vl-catch-all-apply 'vla-ZoomExtents (list *cyc-acad*))
  (vl-cmdf "_.-VIEW" "_SWISO")
  (vl-cmdf "_.VSCURRENT" "_Shaded")
  (vl-catch-all-apply 'vla-ZoomExtents (list *cyc-acad*))
  (if (not CY_ADD_UPPER_BEARING_CROSSMEMBER)
    (princ "\nNOTE: upper bearing crossmember disabled; upper housing is unsupported (as in V13/V14)."))
  (princ (strcat "\nBUILD COMPLETE  -  " (itoa (length *cyc-objs*)) " objects."))
  (cyc:help)
  T)

;;; ===========================================================================
;;; KINEMATIC UPDATE  (CyclorotorKinematics.update)
;;; ===========================================================================
(defun cyc:repose (obj old new / d c s tx ty)
  ;; Apply T(new) * inverse(T(old)) for planar poses (x y angle).
  (setq d (- (caddr new) (caddr old)) c (cos d) s (sin d)
        tx (- (car new) (- (* c (car old)) (* s (cadr old))))
        ty (- (cadr new) (+ (* s (car old)) (* c (cadr old)))))
  (vla-TransformBy obj (cyc:mat c s tx ty 0.0)))

(defun cyc:explode-dz (grp)
  (if *cyc-exploded* (cond ((cdr (assoc grp CY_EXPLODE_OFFSETS))) (0.0)) 0.0))

(defun cyc:update-rec (rec th st / obj kind idx old new b q)
  (setq obj (nth 0 rec) kind (nth 3 rec) idx (nth 4 rec) old (nth 5 rec))
  (if (and (/= kind "FIXED") (/= kind "ROTOR")) (setq b (nth idx st) q (nth 4 b)))
  (cond
    ((= kind "ROTOR") (setq new (list 0.0 0.0 th)))
    ((= kind "BLADE") (setq new (list (car (nth 1 b)) (cadr (nth 1 b))
                                      (+ (nth 2 b) (cyc:rad (nth idx *cyc-manual*))))))
    ((= kind "PIVOT") (setq new (list (car (nth 1 b)) (cadr (nth 1 b)) (nth 2 b))))
    ((= kind "RODM")  (setq new (list (car q) (cadr q) (nth 5 b))))
    ((member kind '("EYE" "PIN")) (setq new (list (car q) (cadr q) 0.0)))
    ((= kind "RODV")
     ;; Visual-link modes: rebuild the rod between Q and E (length varies).
     (vla-Delete obj)
     (setq obj (cyc:link q *cyc-E* CY_ROD_W
                         (+ (- (cyc:L "base_rod_z") (* idx (cyc:L "rod_pitch"))) (cyc:explode-dz "RODS"))
                         CY_ROD_T CY_ROD_EYE_BORE_R CY_ROD_EYE_BORE_R))
     (cyc:style obj (nth 1 rec) (nth 2 rec) CY_C_FRAME)
     (setq new (list 0.0 0.0 0.0) old new))
    (T (setq new old)))
  (if (not (equal new old 1e-12)) (cyc:repose obj old new))
  (list obj (nth 1 rec) (nth 2 rec) kind idx new))

(defun cyc:update (theta-deg / th st)
  (setq th (cyc:rad theta-deg)
        st (cyc:kin-state th *cyc-E* *cyc-rodlen*)
        *cyc-state* st
        *cyc-theta* theta-deg)
  (setq *cyc-objs* (mapcar '(lambda (rec) (cyc:update-rec rec th st)) *cyc-objs*))
  st)

(defun cyc:print-pitch (st / txt)
  (setq txt (strcat "\nRotor = " (rtos *cyc-theta* 2 3) " deg | Pitch = ["))
  (foreach b st (setq txt (strcat txt " " (rtos (cyc:deg (nth 3 b)) 2 2))))
  (princ (strcat txt " ]")))

(defun cyc:need-model ()
  (if (or (null *cyc-objs*) (vl-catch-all-error-p (vl-catch-all-apply 'vla-get-Handle (list (car (car *cyc-objs*))))))
    (progn (princ "\nBuild the model first with CYCLOROTOR.") (exit))))

;;; ===========================================================================
;;; MANUAL PITCH  (V11 panel + set_opposite_pair_13/24, set_all_blades)
;;; ===========================================================================
(defun cyc:clamp-pitch (a / lim)
  (setq lim (float CY_MANUAL_PITCH_LIMIT_DEG))
  (max (- lim) (min lim (float a))))

(defun cyc:apply-manual (/ th)
  ;; Pitch offset about each blade's local span axis, on top of the mechanism.
  (setq th (cyc:rad *cyc-theta*))
  (setq *cyc-objs* (mapcar '(lambda (rec) (if (= (nth 3 rec) "BLADE") (cyc:update-rec rec th *cyc-state*) rec))
                           *cyc-objs*))
  (princ "\nManual blade pitch (deg):")
  (setq th 0)
  (foreach a *cyc-manual* (princ (strcat " B" (itoa (setq th (1+ th))) "=" (rtos a 2 1)))))

(defun cyc:set-manual (idxs a)
  (cyc:need-model)
  (setq a (cyc:clamp-pitch a))
  (foreach i idxs (if (< i CY_N_BLADES) (setq *cyc-manual* (cyc:setnth *cyc-manual* i a))))
  (cyc:apply-manual))

(defun c:CYCLOPAIR13 (/ a) (if (setq a (getreal "\nPitch for blades 1 + 3 (deg): ")) (cyc:set-manual '(0 2) a)) (princ))
(defun c:CYCLOPAIR24 (/ a) (if (setq a (getreal "\nPitch for blades 2 + 4 (deg): ")) (cyc:set-manual '(1 3) a)) (princ))
(defun c:CYCLOALLPITCH (/ a i l)
  (if (setq a (getreal "\nPitch for all blades (deg): "))
    (progn (setq i 0) (repeat CY_N_BLADES (setq l (cons i l) i (1+ i))) (cyc:set-manual l a)))
  (princ))

(defun cyc:write-dcl (/ fn f i lim)
  (setq fn (vl-filename-mktemp "cycpitch" nil ".dcl") f (open fn "w") lim (fix CY_MANUAL_PITCH_LIMIT_DEG))
  (write-line "cyc_pitch : dialog { label = \"Cyclorotor - Manual Blade Pitch\";" f)
  (write-line (strcat "  : text { label = \"Manual pitch offsets - each slider is limited to -"
                      (itoa lim) "..+" (itoa lim) " deg\"; }") f)
  (setq i 0)
  (repeat CY_N_BLADES
    (write-line (strcat "  : row { : text { label = \"Blade " (itoa (1+ i)) "\"; width = 8; }"
                        " : slider { key = \"s" (itoa i) "\"; min_value = " (itoa (- lim))
                        "; max_value = " (itoa lim) "; small_increment = 1; big_increment = 5; width = 50; }"
                        " : text { key = \"t" (itoa i) "\"; width = 8; value = \"+0\"; } }") f)
    (setq i (1+ i)))
  (write-line "  : row {" f)
  (if (>= CY_N_BLADES 4)
    (progn
      (write-line "    : button { key = \"b13\"; label = \"Apply to blades 1 + 3\"; }" f)
      (write-line "    : button { key = \"b24\"; label = \"Apply to blades 2 + 4\"; }" f)))
  (write-line "    : button { key = \"ball\"; label = \"Apply one angle to all\"; }" f)
  (write-line "    : button { key = \"bzero\"; label = \"Reset all to 0\"; }" f)
  (write-line "  }" f)
  (write-line "  : paragraph { : text_part { label = \"Pitch is a local-Z rotation offset added to the mechanism pitch.\"; }" f)
  (write-line "                : text_part { label = \"Offsets stay applied through CYCLOANGLE / CYCLOANIM until reset.\"; } }" f)
  (write-line "  ok_cancel; }" f)
  (close f)
  fn)

(defun cyc:dcl-set (i v)
  ;; Slider callback / programmatic set.
  (setq v (cyc:clamp-pitch v))
  (set_tile (strcat "s" (itoa i)) (itoa (fix v)))
  (set_tile (strcat "t" (itoa i)) (strcat (if (>= v 0) "+" "") (itoa (fix v))))
  (setq *cyc-manual* (cyc:setnth *cyc-manual* i v)))

(defun cyc:dcl-copy (src idxs / v)
  (setq v (atof (get_tile (strcat "s" (itoa src)))))
  (foreach i idxs (cyc:dcl-set i v)))

(defun c:CYCLOPITCHPANEL (/ fn id saved res i all)
  (cyc:need-model)
  (setq saved *cyc-manual* fn (cyc:write-dcl) id (load_dialog fn))
  (if (not (new_dialog "cyc_pitch" id)) (progn (princ "\nCould not open the pitch dialog.") (exit)))
  (setq i 0)
  (repeat CY_N_BLADES
    (cyc:dcl-set i (nth i *cyc-manual*))
    (action_tile (strcat "s" (itoa i)) (strcat "(cyc:dcl-set " (itoa i) " (atof $value))"))
    (setq all (cons i all) i (1+ i)))
  (setq all (reverse all))
  (action_tile "b13" "(cyc:dcl-copy 0 '(0 2))")
  (action_tile "b24" "(cyc:dcl-copy 1 '(1 3))")
  (action_tile "ball" (strcat "(cyc:dcl-copy 0 '" (vl-prin1-to-string all) ")"))
  (action_tile "bzero" (strcat "(foreach i '" (vl-prin1-to-string all) " (cyc:dcl-set i 0.0))"))
  (action_tile "accept" "(done_dialog 1)")
  (action_tile "cancel" "(done_dialog 0)")
  (setq res (start_dialog))
  (unload_dialog id)
  (vl-file-delete fn)
  (if (= res 1) (cyc:apply-manual) (setq *cyc-manual* saved))
  (princ))

;;; ===========================================================================
;;; USER COMMANDS
;;; ===========================================================================
(defun c:CYCLOROTOR (/ olderr)
  (setq olderr *error*)
  (defun *error* (msg)
    (if *cyc-doc* (vl-catch-all-apply 'vla-EndUndoMark (list *cyc-doc*)))
    (if (not (member msg '("Function cancelled" "quit / exit abort" "console break")))
      (princ (strcat "\nCYCLOROTOR error: " msg)))
    (setq *error* olderr)
    (princ))
  (setvar "CMDECHO" 0)
  (cyc:build)
  (setq *error* olderr)
  (princ))

(defun c:CYCLOVECTOR (/ a)
  ;; v15: set the thrust-vector (eccentric turntable) angle and rebuild.
  (if (setq a (getreal (strcat "\nEccentric turntable angle (deg) <" (rtos CY_ECC_ANGLE_DEG 2 1) ">: ")))
    (progn (setq CY_ECC_ANGLE_DEG a) (c:CYCLOROTOR)
           (princ (strcat "\nPitch schedule and thrust vector rotated to eccentric angle "
                          (rtos a 2 1) " deg (thrust direction = angle + rpm-dependent offset;"
                          " see docs/research/design_recommendation.md)."))))
  (princ))

(defun c:CYCLOANGLE (/ a)
  (cyc:need-model)
  (if (setq a (getreal (strcat "\nRotor angle (deg) <" (rtos *cyc-theta* 2 2) ">: ")))
    (cyc:print-pitch (cyc:update a)))
  (princ))

(defun c:CYCLOANIM (/ revs stp n dir)
  (cyc:need-model)
  (setq revs (getreal "\nRevolutions <1>: ") revs (if revs revs 1.0)
        stp (getreal (strcat "\nStep (deg) <" (rtos CY_ANIMATION_STEP_DEG 2 1) ">: "))
        stp (if stp stp CY_ANIMATION_STEP_DEG)
        dir (if CY_ANIMATION_REVERSE -1.0 1.0)
        n (fix (+ 0.5 (/ (* 360.0 revs) stp))))
  (princ "\nCyclorotor animation STARTED (press Esc to stop).")
  (repeat n
    (cyc:update (cyc:mod (+ *cyc-theta* (* dir stp)) 360.0))
    (vla-Update *cyc-acad*)
    (vl-cmdf "_.DELAY" CY_ANIMATION_INTERVAL_MS))
  (cyc:print-pitch *cyc-state*)
  (princ "\nCyclorotor animation STOPPED.")
  (princ))

(defun c:CYCLOEXPLODE (/ dz)
  ;; set_exploded_view: toggles group Z offsets (rotor angle is kept).
  (cyc:need-model)
  (setq *cyc-exploded* (not *cyc-exploded*))
  (foreach rec *cyc-objs*
    (if (setq dz (cdr (assoc (nth 2 rec) CY_EXPLODE_OFFSETS)))
      (cyc:movez (car rec) (if *cyc-exploded* dz (- dz)))))
  (princ (if *cyc-exploded* "\nExploded view ON." "\nExploded view RESTORED."))
  (princ))

;;; ---------- pitch-law report ----------
(defun c:CYCLOPITCH (/ stp fn f th st mn mx row k)
  (cyc:need-model)
  (setq stp (getreal "\nAngle step (deg) <10>: ") stp (if stp stp 10.0)
        fn (strcat (getvar "DWGPREFIX") "cyclorotor_pitch_law.csv")
        f (open fn "w") th 0.0)
  (setq row "rotor_deg") (setq k 0)
  (repeat CY_N_BLADES (setq row (strcat row ",pitch_b" (itoa (setq k (1+ k))) "_deg")))
  (setq k 0)
  (repeat CY_N_BLADES (setq row (strcat row ",rod_len_b" (itoa (setq k (1+ k))))))
  (write-line row f)
  (princ (strcat "\nMode " CY_KINEMATICS_MODE ", rod length " (rtos *cyc-rodlen* 2 4)))
  (while (< th 360.0)
    (setq st (cyc:kin-state (cyc:rad th) *cyc-E* *cyc-rodlen*) row (rtos th 2 2))
    (foreach b st
      (setq row (strcat row "," (rtos (cyc:deg (nth 3 b)) 2 4)))
      (if (or (null mn) (< (nth 3 b) mn)) (setq mn (nth 3 b)))
      (if (or (null mx) (> (nth 3 b) mx)) (setq mx (nth 3 b))))
    (foreach b st (setq row (strcat row "," (rtos (nth 6 b) 2 4))))
    (write-line row f)
    (princ (strcat "\n" row))
    (setq th (+ th stp)))
  (close f)
  (princ (strcat "\nPitch swing: " (rtos (cyc:deg mn) 2 3) " .. " (rtos (cyc:deg mx) 2 3)
                 " deg (target +/-" (rtos CY_PITCH_AMPLITUDE_DEG 2 2) ")"))
  (princ (strcat "\nWritten: " fn))
  (princ))

;;; ---------- parameter / interface audit ----------
(defun cyc:check (name ok val tgt)
  (princ (strcat "\n  [" (if ok "PASS" "FAIL") "] " name "  value=" (vl-princ-to-string val)
                 "  target=" (vl-princ-to-string tgt)))
  ok)

(defun cyc:validate (raise / ok)
  ;; v5_validate_parameters()
  (setq ok T)
  (princ "\nParameter validation:")
  (foreach c (list
               (list "blade_count" (= CY_N_BLADES 4) CY_N_BLADES 4)
               (list "positive_rotor_radius" (> CY_R 0) CY_R "> 0")
               (list "positive_chord" (> CY_CHORD 0) CY_CHORD "> 0")
               (list "positive_span" (> CY_SPAN 0) CY_SPAN "> 0")
               (list "pitch_amplitude_limit" (<= (abs CY_PITCH_AMPLITUDE_DEG) CY_MAX_PITCH_DEG) CY_PITCH_AMPLITUDE_DEG CY_MAX_PITCH_DEG)
               (list "eccentricity_positive" (> CY_ECC 0) CY_ECC "> 0")
               (list "crank_positive" (> CY_D_CRANK 0) CY_D_CRANK "> 0")
               (list "rod_width_positive" (> CY_ROD_W 0) CY_ROD_W "> 0")
               (list "rod_thickness_positive" (> CY_ROD_T 0) CY_ROD_T "> 0"))
    (if (not (apply 'cyc:check c)) (setq ok nil)))
  (if (and raise (not ok)) (progn (alert "Parameter validation failed - see command line.") (exit)))
  ok)

(defun c:CYCLOAUDIT (/ lay stack pitch sw)
  (cyc:validate nil)
  (setq lay (cyc:layout)
        stack (+ CY_ROD_EYE_T (* 2.0 CY_ROD_EYE_WASHER_T))
        pitch (cdr (assoc "rod_pitch" lay)))
  (princ "\nZ-stack / interface audit:")
  (cyc:check "blade_upper_clearance" (>= (cdr (assoc "z_plate_hi" lay)) (+ (cdr (assoc "z_blade1" lay)) CY_BLADE_GAP))
             (- (cdr (assoc "z_plate_hi" lay)) (cdr (assoc "z_blade1" lay))) CY_BLADE_GAP)
  (cyc:check "rod_below_crank" (< (+ (cdr (assoc "base_rod_z" lay)) CY_ROD_T) (cdr (assoc "z_control" lay)))
             (cdr (assoc "base_rod_z" lay)) "< crank")
  (cyc:check "stacked_rod_eye_hardware_clearance" (<= (- stack pitch) 0.05) (- pitch stack) ">= -0.05")
  (cyc:check "drive_hub_to_spider_bolt_circle" (<= (abs (- CY_DRIVE_BOLT_PC CY_SPIDER_BOLT_PC)) 0.05)
             CY_DRIVE_BOLT_PC CY_SPIDER_BOLT_PC)
  (cyc:check "main_bearing_graphic_OD_matches_6001" (equal (* 2.0 CY_BEARING_OUTER_R) 28.0 0.05)
             (* 2.0 CY_BEARING_OUTER_R) 28.0)
  (cyc:check "pitch_bearing_graphic_OD_matches_688" (equal (* 2.0 CY_PITCH_BEARING_OUTER_R) 16.0 0.05)
             (* 2.0 CY_PITCH_BEARING_OUTER_R) 16.0)
  (cyc:check "upper_bearing_housing_support" CY_ADD_UPPER_BEARING_CROSSMEMBER
             (if CY_ADD_UPPER_BEARING_CROSSMEMBER "crossmember" "none") "load path to frame")
  (if *cyc-rodlen*
    (progn
      (setq sw (cyc:sweep-check *cyc-E* *cyc-rodlen* CY_LINKAGE_SWEEP_SAMPLES))
      (cyc:check "full_revolution_linkage" (caddr sw) (rtos (car sw) 2 4) "< 1.0")
      (cyc:check "linkage_toggle_margin" (<= (car sw) CY_LINKAGE_TOGGLE_WARN_RATIO) (rtos (car sw) 2 4)
                 CY_LINKAGE_TOGGLE_WARN_RATIO)))
  (princ))

;;; ---------- clearance / interference sweep ----------
(defun cyc:bbox (o / mn mx)
  (vla-GetBoundingBox o 'mn 'mx)
  (list (vlax-safearray->list mn) (vlax-safearray->list mx)))

(defun cyc:bbox-overlap (a b / ba bb)
  (setq ba (cyc:bbox a) bb (cyc:bbox b))
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))

(defun cyc:interferes (a b / hit res)
  (if (not (cyc:bbox-overlap a b))
    nil
    (progn
      (setq res (vl-catch-all-apply 'vla-CheckInterference (list a b :vlax-false 'hit)))
      (if (vl-catch-all-error-p res)
        T   ; API unavailable: report the bounding-box overlap
        (progn
          (if (= (type hit) 'VARIANT) (setq hit (vlax-variant-value hit)))
          (or (equal hit :vlax-true) (equal hit -1) (eq hit T)))))))

(defun c:CYCLOCHECK (/ stp th0 ang blades cranks rods frame ls us shaft pairs hits n i j)
  (cyc:need-model)
  (setq stp (getreal (strcat "\nAngle step (deg) <" (rtos CY_AUDIT_ANGLE_STEP_DEG 2 0) ">: "))
        stp (if stp stp CY_AUDIT_ANGLE_STEP_DEG)
        th0 *cyc-theta* ang 0.0 hits 0 n 0)
  (while (< ang 360.0)
    (cyc:update ang)
    (setq blades (cyc:find-prefix "Blade_") cranks (cyc:find-prefix "CrankArm_")
          rods (cyc:find-prefix "ControlRod_") ls (cyc:find "LowerSpider") us (cyc:find "UpperSpider")
          shaft (cyc:find "MainShaft")
          frame (vl-remove nil (append (list (cyc:find "LowerBearingCrossMember") (cyc:find "MotorMountPlate")
                                             (cyc:find "EccentricSupportPost") (cyc:find "EccentricSupportBase"))
                                       (cyc:find-prefix "MainFrameColumn_")))
          pairs nil)
    (foreach b blades (setq pairs (cons (list b ls) (cons (list b us) pairs))))
    (setq i 0)
    (while (< i (length blades))
      (setq j (1+ i))
      (while (< j (length blades)) (setq pairs (cons (list (nth i blades) (nth j blades)) pairs) j (1+ j)))
      (setq i (1+ i)))
    (foreach c cranks (setq pairs (cons (list c ls) pairs)))
    (foreach r rods (setq pairs (cons (list r ls) (cons (list r us) (cons (list r shaft) pairs)))))
    (foreach m (append blades cranks rods) (foreach f frame (setq pairs (cons (list m f) pairs))))
    (foreach pr pairs
      (setq n (1+ n))
      (if (and (car pr) (cadr pr) (cyc:interferes (car pr) (cadr pr)))
        (progn
          (setq hits (1+ hits))
          (princ (strcat "\n  COLLISION @ " (rtos ang 2 1) " deg: "
                         (cyc:name-of (car pr)) " <-> " (cyc:name-of (cadr pr)))))))
    (setq ang (+ ang stp)))
  (cyc:update th0)
  (princ (strcat "\nClearance audit: " (itoa n) " pair checks, " (itoa hits) " collisions."))
  (princ))

(defun cyc:name-of (o / nm)
  (foreach rec *cyc-objs* (if (equal (car rec) o) (setq nm (cadr rec))))
  (if nm nm "?"))

;;; ---------- mass / BOM ----------
(defun cyc:density (name / n)
  ;; _density_for_object()
  (setq n (strcase name T))
  ;; v15 material map (order matters)
  (cond ((wcmatch n "pitchshaft*") CY_DENSITY_CFRP)        ; hollow CFRP spar
        ((wcmatch n "mainshaft,motorshaftstub") CY_DENSITY_AL7075)
        ((wcmatch n "*crossmember*") CY_DENSITY_CFRP)
        ((wcmatch n "*housing*,*spigot*") CY_DENSITY_AL)   ; Al before *bearing* rule
        ((wcmatch n "*bearing*,*ball*,*race*,*bolt*,*screw*,*nut*,*pin*,*key*,*shaft*,*washer*,*collar*") CY_DENSITY_STEEL)
        ((wcmatch n "blade_*,blade*") CY_DENSITY_BLADE_EFF)
        ((wcmatch n "*spider*,*plate*,*tie*") CY_DENSITY_CFRP)
        ((wcmatch n "*crank*,*rod*,*eye*") CY_DENSITY_AL7075)
        ((wcmatch n "*servo*") 1000.0)            ; servo body envelope ~ 1 g/cm3 (UNVERIFIED)
        ((wcmatch n "*turntable*,*gear*,*vector*") CY_DENSITY_PA_CF)
        ((or (wcmatch n "*bushing*") (wcmatch n "*bronze*")) CY_DENSITY_BRONZE)
        (T CY_DENSITY_AL)))                       ; frame, housings, hubs: Al 6061

(defun cyc:volume (o / v)
  (setq v (vl-catch-all-apply 'vla-get-Volume (list o)))
  (if (vl-catch-all-error-p v) 0.0 v))

(defun c:CYCLOMASS (/ tot rot m v)
  (cyc:need-model)
  (setq tot 0.0 rot 0.0)
  (princ "\nPart                                   Volume(mm3)     Mass(g)")
  (foreach rec *cyc-objs*
    (setq v (cyc:volume (car rec)) m (* v (cyc:density (cadr rec)) 1e-9))
    (setq tot (+ tot m))
    (if (/= (nth 3 rec) "FIXED") (setq rot (+ rot m)))
    (if (> v 0.0)
      (princ (strcat "\n" (substr (strcat (cadr rec) "                                        ") 1 38)
                     (rtos v 2 1) "     " (rtos (* m 1000.0) 2 2)))))
  (princ (strcat "\nRotating mass : " (rtos rot 2 4) " kg"))
  (princ (strcat "\nTotal mass    : " (rtos tot 2 4) " kg"))
  (princ))

(defun c:CYCLOBOM (/ tbl key hit fn f)
  (cyc:need-model)
  (foreach rec *cyc-objs*
    (setq key (cadr rec))   ; balls etc. share one name, so they group here
    (if (setq hit (assoc key tbl))
      (setq tbl (subst (list key (cadr hit) (1+ (caddr hit)) (+ (cadddr hit) (cyc:volume (car rec)))) hit tbl))
      (setq tbl (cons (list key (nth 2 rec) 1 (cyc:volume (car rec))) tbl))))
  (setq fn (strcat (getvar "DWGPREFIX") "cyclorotor_bom.csv") f (open fn "w"))
  (write-line "item,group,qty,total_volume_mm3,density_kg_m3,total_mass_g" f)
  (foreach r (reverse tbl)
    (write-line (strcat (car r) "," (cadr r) "," (itoa (caddr r)) "," (rtos (cadddr r) 2 2) ","
                        (rtos (cyc:density (car r)) 2 0) ","
                        (rtos (* (cadddr r) (cyc:density (car r)) 1e-6) 2 3)) f))
  (close f)
  (princ (strcat "\nBOM: " (itoa (length tbl)) " line items written to " fn))
  (princ))

;;; ---------- help ----------
(defun cyc:help ()
  (princ "\n\nCYCLOROTOR COMMANDS")
  (princ "\n  CYCLOROTOR       build / rebuild assembly")
  (princ "\n  CYCLOANGLE       set rotor angle")
  (princ "\n  CYCLOANIM        animate (Esc to stop)")
  (princ "\n  CYCLOPITCHPANEL  manual blade-pitch sliders (+/-90 deg)")
  (princ "\n  CYCLOPAIR13 / CYCLOPAIR24 / CYCLOALLPITCH")
  (princ "\n  CYCLOEXPLODE     toggle exploded view")
  (princ "\n  CYCLOCHECK       interference sweep")
  (princ "\n  CYCLOPITCH       pitch-law table + CSV")
  (princ "\n  CYCLOAUDIT       parameter / interface audit")
  (princ "\n  CYCLOMASS        mass report")
  (princ "\n  CYCLOVECTOR      v15: set thrust-vector turntable angle and rebuild")
  (princ "\n  CYCLOBOM         bill of materials CSV")
  (princ))

(defun c:CYCLOHELP () (cyc:help) (princ))

(princ "\ncyclorotor.lsp loaded. Type CYCLOROTOR to build, CYCLOHELP for commands.")
(princ)
