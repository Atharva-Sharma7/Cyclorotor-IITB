"""Generate cyclorotor_v15.lsp from cyclorotor.lsp (v14 port) by explicit, named patches.

The v14 file is never modified. Every patch must match exactly once, otherwise the
script stops. Run:  python tools/cad/make_v15_lsp.py
Design basis: docs/research/design_recommendation.md (baseline A2, 2026-11-07).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "archive/cad_history/cyclorotor.lsp"
DST = ROOT / "archive/cad_history/cyclorotor_v15.lsp"

PATCHES = [
    # ---- header ----
    (";;; CYCLOROTOR.LSP  -  AutoCAD port of cyclorotor_industry_v14_audited.py",
     ";;; CYCLOROTOR_V15.LSP - v15 baseline A2 (docs/research/design_recommendation.md)\n"
     ";;; Generated from cyclorotor.lsp (v14 port) by tools/cad/make_v15_lsp.py.\n"
     ";;; v15 changes: R110/b250/c70 NACA0015; four-bar a25/e14/L115.08 (+45.7/-27.1 deg);\n"
     ";;; servo-rotated eccentric turntable (thrust vectoring, CYCLOVECTOR); material map\n"
     ";;; (composite blades, CFRP spiders, Al frame); pitch audit limit 50 deg."),
    # ---- rotor / blade ----
    ("""(setq CY_N_BLADES      4
      CY_R             100.0
      CY_SPAN          220.0
      CY_CHORD         62.0
      CY_NACA_M        0.025
      CY_NACA_P        0.40
      CY_NACA_T        0.12""",
     """(setq CY_N_BLADES      4
      CY_R             110.0           ; v15 (was 100)
      CY_SPAN          250.0           ; v15 (was 220)
      CY_CHORD         70.0            ; v15 (was 62), c/R = 0.64
      CY_NACA_M        0.0             ; v15 NACA 0015 symmetric (was 2.5 % camber)
      CY_NACA_P        0.0
      CY_NACA_T        0.15"""),
    # ---- linkage ----
    ("""(setq CY_D_CRANK          44.0   ; crank ARM RADIUS (mm)
      CY_ECC              5.95
      CY_ECC_ANGLE_DEG    66.5
      CY_THETA_DEG        0.0
      CY_TANGENT_SENSE    -1.0
      CY_AUTO_ROD_LENGTH  T
      CY_MANUAL_ROD_LENGTH 109.09)""",
     """(setq CY_D_CRANK          25.0   ; v15 crank ARM RADIUS (mm) (was 44)
      CY_ECC              14.0   ; v15 eccentricity (was 5.95); slotted 12-16 mm
      CY_ECC_ANGLE_DEG    0.0    ; v15 = THRUST-VECTOR INPUT (servo turntable angle)
      CY_THETA_DEG        0.0
      CY_TANGENT_SENSE    -1.0
      CY_AUTO_ROD_LENGTH  nil    ; v15: asymmetric swing by rod length
      CY_MANUAL_ROD_LENGTH 115.08) ; -> +45.7 / -27.1 deg (tools: exact LISP-solver replica)"""),
    # ---- crank / rods: lighter 7075 links (mech research: crank >= 10 x 4) ----
    ("""(setq CY_CRANK_W 12.0  CY_CRANK_T 6.0  CY_CRANK_Z_GAP 24.0
      CY_ROD_W 9.0  CY_ROD_T 3.5  CY_ROD_LAYER_GAP 4.0)""",
     """(setq CY_CRANK_W 10.0  CY_CRANK_T 4.0  CY_CRANK_Z_GAP 24.0   ; v15 (was 12 x 6)
      CY_ROD_W 7.0  CY_ROD_T 3.0  CY_ROD_LAYER_GAP 4.0)          ; v15 (was 9 x 3.5)"""),
    # ---- audit / reference sinusoid ----
    ("CY_PITCH_AMPLITUDE_DEG 8.5", "CY_PITCH_AMPLITUDE_DEG 40.0"),
    ("CY_MAX_PITCH_DEG 12.0)", "CY_MAX_PITCH_DEG 50.0)   ; v15 audit limit"),
    # ---- materials ----
    ("(setq CY_DENSITY_AL 2700.0 CY_DENSITY_BRONZE 8800.0 CY_DENSITY_STEEL 7850.0)",
     """(setq CY_DENSITY_AL 2700.0 CY_DENSITY_BRONZE 8800.0 CY_DENSITY_STEEL 7850.0)
;; v15 material map. Blade value = EFFECTIVE density of foam core + 2-ply CFRP skin
;; + spar over the solid NACA0015 volume (target 25 g / blade at c70 b250; see
;; docs/research/mechanical_design_research.md). Values are PRELIMINARY.
(setq CY_DENSITY_BLADE_EFF 200.0  CY_DENSITY_CFRP 1550.0  CY_DENSITY_AL7075 2810.0
      CY_DENSITY_PA_CF 1200.0)"""),
    ("""  (cond ((or (wcmatch n "*blade*") (wcmatch n "*spider*") (wcmatch n "*plate*")) CY_DENSITY_AL)
        ((or (wcmatch n "*bushing*") (wcmatch n "*bronze*")) CY_DENSITY_BRONZE)
        (T CY_DENSITY_STEEL)))""",
     """  ;; v15 material map (order matters)
  (cond ((wcmatch n "*bearing*,*ball*,*race*,*bolt*,*screw*,*nut*,*pin*,*key*,*shaft*,*washer*,*collar*") CY_DENSITY_STEEL)
        ((wcmatch n "blade_*,blade*") CY_DENSITY_BLADE_EFF)
        ((wcmatch n "*spider*,*plate*,*tie*") CY_DENSITY_CFRP)
        ((wcmatch n "*crank*,*rod*,*eye*") CY_DENSITY_AL7075)
        ((wcmatch n "*servo*") 1000.0)            ; servo body envelope ~ 1 g/cm3 (UNVERIFIED)
        ((wcmatch n "*turntable*,*gear*,*vector*") CY_DENSITY_PA_CF)
        ((or (wcmatch n "*bushing*") (wcmatch n "*bronze*")) CY_DENSITY_BRONZE)
        (T CY_DENSITY_AL)))                       ; frame, housings, hubs: Al 6061"""),
    # ---- vectoring turntable (after eccentric bottom washer) ----
    ("""           "EccentricBottomWasher" "FIXED" "FIXED" 0 CY_C_HARD)
""",
     """           "EccentricBottomWasher" "FIXED" "FIXED" 0 CY_C_HARD)

  ;; ---------------- v15: thrust-vectoring turntable ----------------
  ;; The eccentric base sits on a turntable that rotates about the rotor axis.
  ;; A servo pinion drives the turntable gear rim; rotating it by d rotates the
  ;; eccentric point E, the whole pitch schedule and hence the thrust vector by d
  ;; (kinematic identity, unit-tested in tools/tests/test_kinematics.py).
  (princ "\\nBuilding v15 vectoring turntable...")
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
"""),
    # ---- local variables for the new code in cyc:build ----
    ("(defun cyc:build (/ theta0 e zlo",
     "(defun cyc:build (/ tt-r tt-z vb-z theta0 e zlo"),
    # ---- new command ----
    ("(defun c:CYCLOANGLE (/ a)",
     """(defun c:CYCLOVECTOR (/ a)
  ;; v15: set the thrust-vector (eccentric turntable) angle and rebuild.
  (if (setq a (getreal (strcat "\\nEccentric turntable angle (deg) <" (rtos CY_ECC_ANGLE_DEG 2 1) ">: ")))
    (progn (setq CY_ECC_ANGLE_DEG a) (c:CYCLOROTOR)
           (princ (strcat "\\nPitch schedule and thrust vector rotated to eccentric angle "
                          (rtos a 2 1) " deg (thrust direction = angle + rpm-dependent offset;"
                          " see docs/research/design_recommendation.md)."))))
  (princ))

(defun c:CYCLOANGLE (/ a)"""),
    ('(princ "\\n  CYCLOMASS        mass report")',
     '(princ "\\n  CYCLOMASS        mass report")\n  (princ "\\n  CYCLOVECTOR      v15: set thrust-vector turntable angle and rebuild")'),
]

NEW_PARAMS = """
;;; ---------- v15 thrust-vectoring turntable (PRELIMINARY) ----------
(setq CY_VEC_TT_T 4.0  CY_VEC_TT_MARGIN 4.0  CY_VEC_TT_BORE_R 3.0  CY_VEC_GEAR_H 2.5
      CY_VEC_BRG_OR 9.5  CY_VEC_BRG_IR 5.0  CY_VEC_BRG_W 5.0      ; 6800-class 10x19x5
      CY_VEC_BASE_T 3.0  CY_VEC_PINION_R 6.0
      CY_VEC_SERVO_L 29.0  CY_VEC_SERVO_W 13.0  CY_VEC_SERVO_H 30.0)
"""


# ---- Step 2: lightweighting (2026-11-07) after first AutoCAD build gave 2193 g ----
PATCHES += [
    ("(setq CY_PLATE_T 6.0  CY_BLADE_GAP 4.0",
     "(setq CY_PLATE_T 2.0  CY_BLADE_GAP 4.0   ; v15 CFRP spider plate 2 mm (was 6)\n      "),
    ("(setq CY_HUB_R 18.0  CY_SPIDER_ARM_W 16.0  CY_SPIDER_RIM_W 12.0",
     "(setq CY_HUB_R 16.0  CY_SPIDER_ARM_W 10.0  CY_SPIDER_RIM_W 7.0   ; v15 (was 18/16/12)\n      "),
    ("(setq CY_SHAFT_R 6.0  CY_SHAFT_BOTTOM -44.0",
     "(setq CY_SHAFT_R 5.0  CY_SHAFT_BORE_R 3.5  CY_SHAFT_BOTTOM -44.0   ; v15 10x7 Al-7075 tube (was 12 solid steel)\n      "),
    ("(setq CY_BEARING_OUTER_R 14.0  CY_BEARING_INNER_R 6.0  CY_BEARING_WIDTH 8.0\n      CY_BEARING_BALL_R 2.0",
     "(setq CY_BEARING_OUTER_R 9.5  CY_BEARING_INNER_R 5.0  CY_BEARING_WIDTH 5.0   ; v15 6800 10x19x5 (was 6001)\n      CY_BEARING_BALL_R 1.5"),
    ("(setq CY_SHAFT_SHOULDER_H 3.0  CY_SHAFT_COLLAR_R 10.0",
     "(setq CY_SHAFT_SHOULDER_H 3.0  CY_SHAFT_COLLAR_R 8.0"),
    ("(setq CY_MAIN_BEARING_HOUSING_R 17.0  CY_FRAME_COLUMN_R 6.0  CY_FRAME_MARGIN 70.0\n      CY_FRAME_MEMBER_W 50.0  CY_FRAME_MEMBER_T 10.0)",
     "(setq CY_MAIN_BEARING_HOUSING_R 12.5  CY_FRAME_COLUMN_R 4.0  CY_FRAME_MARGIN 70.0   ; v15\n      CY_FRAME_MEMBER_W 30.0  CY_FRAME_MEMBER_T 4.0)   ; v15 (was 50 x 10)"),
    ("      CY_ECC_BASE_W 36.0  CY_ECC_BASE_D 36.0  CY_ECC_BASE_T 8.0)",
     "      CY_ECC_BASE_W 28.0  CY_ECC_BASE_D 28.0  CY_ECC_BASE_T 5.0)   ; v15 (was 36x36x8)"),
    ("(setq CY_COUPLING_HUB_R 15.0  CY_COUPLING_HUB_L 18.0  CY_COUPLING_FLANGE_R 21.0\n      CY_COUPLING_FLANGE_T 5.0  CY_COUPLING_BOLT_R 2.0  CY_COUPLING_BOLT_PC 18.0",
     "(setq CY_COUPLING_HUB_R 10.0  CY_COUPLING_HUB_L 12.0  CY_COUPLING_FLANGE_R 16.0   ; v15 (pulley-hub size)\n      CY_COUPLING_FLANGE_T 3.0  CY_COUPLING_BOLT_R 1.5  CY_COUPLING_BOLT_PC 13.0"),
    ("      CY_MOTOR_MOUNT_W 90.0  CY_MOTOR_MOUNT_D 65.0  CY_MOTOR_MOUNT_T 8.0)",
     "      CY_MOTOR_MOUNT_W 60.0  CY_MOTOR_MOUNT_D 60.0  CY_MOTOR_MOUNT_T 4.0)   ; v15 (was 90x65x8)"),
    ("CY_MAIN_HOUSING_BOLT_PC 23.0", "CY_MAIN_HOUSING_BOLT_PC 17.5"),
    ("CY_SHAFT_RETAINER_COLLAR_R 7.5", "CY_SHAFT_RETAINER_COLLAR_R 7.0"),
    ("CY_ECC_BASE_BOLT_INSET 7.0", "CY_ECC_BASE_BOLT_INSET 5.0"),
    ("CY_COUPLING_BOLT_HOLE_R 1.5", "CY_COUPLING_BOLT_HOLE_R 1.1"),
    # hollow CFRP pitch spar (8 x 6) and hollow main shaft
    ("""  (cyc:uni s (cyc:box CY_BLADE_KEYWAY_OFFSET (- (/ CY_PITCH_KEY_W 2.0)) (+ bz CY_ROOT_BOSS_Z0)
                      CY_PITCH_KEY_DEPTH CY_PITCH_KEY_W CY_ROOT_BOSS_H)))""",
     """  (cyc:uni s (cyc:box CY_BLADE_KEYWAY_OFFSET (- (/ CY_PITCH_KEY_W 2.0)) (+ bz CY_ROOT_BOSS_Z0)
                      CY_PITCH_KEY_DEPTH CY_PITCH_KEY_W CY_ROOT_BOSS_H))
  ;; v15: hollow CFRP pitch spar 8 x 6 mm (doubles as the blade spar)
  (cyc:sub s (cyc:cyl 0.0 0.0 (- z0 1.0) CY_PIVOT_SHAFT_BORE_R (+ h 2.0))))"""),
    ("CY_ROOT_BOSS_R 10.0  CY_PIVOT_SHAFT_R 4.0",
     "CY_ROOT_BOSS_R 10.0  CY_PIVOT_SHAFT_R 4.0  CY_PIVOT_SHAFT_BORE_R 3.0"),
    ("""  (cyc:add s "MainShaft" "DRIVE" "ROTOR" 0 CY_C_SHAFT)""",
     """  (cyc:sub s (cyc:cyl 0.0 0.0 (- sbz 1.0) CY_SHAFT_BORE_R (+ (- stz sbz) 2.0)))   ; v15 tube
  (cyc:add s "MainShaft" "DRIVE" "ROTOR" 0 CY_C_SHAFT)"""),
    # material map: spar + main shaft materials before the generic steel rule
    ("""  (cond ((wcmatch n "*bearing*,*ball*,*race*,*bolt*,*screw*,*nut*,*pin*,*key*,*shaft*,*washer*,*collar*") CY_DENSITY_STEEL)""",
     """  (cond ((wcmatch n "pitchshaft*") CY_DENSITY_CFRP)        ; hollow CFRP spar
        ((wcmatch n "mainshaft,motorshaftstub") CY_DENSITY_AL7075)
        ((wcmatch n "*crossmember*") CY_DENSITY_CFRP)
        ((wcmatch n "*housing*,*spigot*") CY_DENSITY_AL)   ; Al before *bearing* rule
        ((wcmatch n "*bearing*,*ball*,*race*,*bolt*,*screw*,*nut*,*pin*,*key*,*shaft*,*washer*,*collar*") CY_DENSITY_STEEL)"""),
    ("CY_ROOT_BOSS_R 10.0  CY_PIVOT_SHAFT_R 4.0  CY_PIVOT_SHAFT_BORE_R 3.0",
     "CY_ROOT_BOSS_R 7.0  CY_PIVOT_SHAFT_R 4.0  CY_PIVOT_SHAFT_BORE_R 3.0"),
    ("CY_BUSHING_R 6.5  CY_BUSHING_H 7.0  CY_WASHER_R 8.5  CY_WASHER_T 2.0",
     "CY_BUSHING_R 5.5  CY_BUSHING_H 4.0  CY_WASHER_R 6.5  CY_WASHER_T 1.0"),   # v15 (was 6.5/7/8.5/2)
]


def main():
    s = SRC.read_text(encoding="utf-8")
    for old, new in PATCHES:
        n = s.count(old)
        if n != 1:
            raise SystemExit(f"patch target found {n} times: {old[:70]!r}")
        s = s.replace(old, new)
    anchor = ";; Lower pitch bearing drop"
    assert s.count(anchor) == 1
    s = s.replace(anchor, NEW_PARAMS.strip() + "\n" + anchor)
    DST.write_text(s, encoding="utf-8")
    print("wrote", DST, len(s.splitlines()), "lines")


if __name__ == "__main__":
    main()
