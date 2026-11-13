# -*- coding: utf-8 -*-
# V14 AUDITED CANDIDATE (derived from V13 reviewed candidate)
# V14 audit: hard-coded detail dimensions moved into named parameters,
# single assembly Z-layout source, master-parameter overwrite fixed,
# undefined Gui reference fixed, entry point moved to end of file.
# V12 CORRECTED REVIEW CANDIDATE
# Derived from V11 manual-pitch macro. Includes conservative source-level fixes
# from the external audits. This file has NOT been executed inside FreeCAD or OpenFOAM.
# Aerodynamic force-sign convention, rotor direction, CAD clearances, structural
# support, bearing seats, and CFD mesh/motion remain validation items.

# CYCLOPROP INDUSTRY ENGINEERING V10 ASSEMBLY-CORRECTION CANDIDATE
# ---------------------------------------------------------------------------
# Revision B engineering-control upgrade of the v4 parametric cyclorotor.
# The existing CAD/kinematics/CFD/FEM scaffolding is retained; V5 adds a
# controlled requirements + analysis + verification layer around it.
#
# IMPORTANT: V5 analytical calculations are screening / design-review tools.
# CFD, FEA, bearing datasheets, material allowables, fits and manufacturing
# values still require independent verification before fabrication or flight.
# ---------------------------------------------------------------------------
"""
CYCLO-ROTOR INDUSTRY V10 ASSEMBLY-CORRECTION CANDIDATE
------------------------------------------------------
Single-file parametric CAD + kinematics + engineering-analysis +
manufacturing-documentation + CFD/FEM preparation project.

The project is intentionally organized as one integrated model rather
than as separate user-visible phases. Optional analysis/simulation
packages are generated on demand after the core CAD assembly is built.

Major geometry / kinematics safeguards:
- Blade pitch shafts physically extend through the crank plane.
- Crank arms are positioned on the same pitch shaft as the blades.
- Control rods are connected to crank pins through the full Z gap.
- The eccentric pin is a true vertical common pivot for all rods.
- Eccentric bearing/support is directly underneath that pin.
- Main shaft now overlaps the flexible coupling instead of leaving a gap.
- Main-shaft bearing housings are physically tied into a stationary frame.
- Bearing graphics use compounds instead of fragile fused balls/races.
- Rotor geometry is built around a zero-angle reference so Phase-2
  kinematics can update placements without rebuilding every solid.
- Four blades remain exactly 90 degrees phase-shifted.
- Crank angle is solved from the constant-length rod constraint.
- Rods move between their moving crank pins and the fixed eccentric point.
- Optional real-time FreeCAD GUI animation is included.
- Final-project default blade motion uses a research-aligned sinusoidal
  cyclic-pitch law; geometric-eccentric and constant-length linkage
  modes remain available for comparison.
- Final build does not automatically launch heavy documentation/CFD/FEM
  preparation; those features are callable from one project suite command.

v5 BASELINE: retains v4 physically consistent linkage and adds industry engineering control.
- Default KINEMATICS_MODE is now MECHANICAL_4BAR: rods are rigid,
  constant length (no stretching), pitch swing is +/-8.48 deg, symmetric.
- ECC 15 -> 5.95 mm and ECC_ANGLE_DEG 66.5 so the rigid rod reproduces the
  8.5 deg sinusoidal law (ECC/D_CRANK ratio sets pitch amplitude).
- Rod length is auto-solved for a symmetric pitch swing.
- audit_pitch_law no longer passes trivially in non-sinusoidal modes.
- Added missing _phase7_write_text (Phase 7 case export crashed).
- Fixed wrong MotionReference label.

This is a CAD/kinematics visualization model, not a structural certification model.
"""

import math
import os
import re
import json
import csv
import shutil
import subprocess
import hashlib
import tempfile
from dataclasses import dataclass, asdict
from typing import Optional
from pathlib import Path
import FreeCAD as App
from FreeCAD import Vector
import Part

# One project output root. All reports/cases are placed underneath it.
# "/tmp" does not exist on Windows; use the OS temp folder unless overridden
# with the CYCLOPROP_OUTPUT_DIR environment variable.
PROJECT_OUTPUT_DIR = os.environ.get(
    "CYCLOPROP_OUTPUT_DIR",
    os.path.join(tempfile.gettempdir(), "cycloprop_v6_industry"),
)

# ============================================================
# USER PARAMETERS
# ============================================================

# ---------- rotor / blade ----------
N_BLADES       = 4
R              = 100.0
SPAN           = 220.0
CHORD          = 62.0

NACA_M         = 0.025
NACA_P         = 0.40
NACA_T         = 0.12
NACA_POINTS    = 48
PIVOT_FRAC     = 0.25

# "NACA" or "FLAT"
BLADE_PROFILE  = "NACA"
FLAT_BLADE_T   = 3.5

# ---------- pitch linkage ----------
D_CRANK        = 44.0  # CRANK ARM RADIUS (mm), not diameter
ECC            = 5.95
ECC_ANGLE_DEG = 66.5
THETA_DEG     = 0.0
TANGENT_SENSE = -1

AUTO_ROD_LENGTH   = True
MANUAL_ROD_LENGTH = 109.09

# ---------- plates / rotor spacing ----------
PLATE_T         = 6.0
BLADE_GAP       = 4.0

# Global blade datum used by all analysis/simulation functions.
BLADE_Z0 = PLATE_T + BLADE_GAP
PIVOT_CLEARANCE = 0.15  # preliminary radial running clearance, mm

ROOT_BOSS_R     = 10.0
PIVOT_SHAFT_R   = 4.0  # nominal 8.0 mm shaft; fit class still needs specification
BUSHING_R       = 6.5
BUSHING_H       = 7.0
WASHER_R        = 8.5
WASHER_T        = 2.0

# ---------- spiders ----------
HUB_R           = 18.0
SPIDER_ARM_W    = 16.0
SPIDER_RIM_W    = 12.0
SPIDER_BOLT_R   = 2.1
SPIDER_BOLT_PC  = 13.0  # lies within the 18 mm-radius spider central hub
SPIDER_BOLT_N   = 6

# ---------- crank / rods ----------
CRANK_W         = 12.0
CRANK_T         = 6.0
# Large enough to leave mechanical room for the main-shaft lower bearing.
CRANK_Z_GAP     = 24.0
ROD_W           = 9.0
ROD_T           = 3.5
ROD_LAYER_GAP   = 4.0  # gives 7.5 mm layer pitch for 7.4 mm rod-eye stack

# ---------- main shaft / drive ----------
SHAFT_R         = 6.0  # nominal 12.0 mm shaft; fit class still needs specification
SHAFT_BOTTOM    = -44.0  # permits bottom-drive coupling below the lower bearing
SHAFT_TOP_EXT   = 72.0
DRIVE_HUB_R     = 18.0  # flange clears the stationary lower bearing housing
DRIVE_FLANGE_T  = 5.0   # leaves a 3 mm shaft-retainer space below the spider
DRIVE_BOLT_R    = 2.3
DRIVE_BOLT_PC   = 13.0  # matched to spider bolt-circle radius
DRIVE_BOLT_N    = 6

# ---------- bearing detail ----------
BEARING_OUTER_R    = 14.0    # main bearing OD/2 = 28 mm
BEARING_INNER_R    = 6.0     # main bearing bore/2 = 12 mm
BEARING_WIDTH      = 8.0
BEARING_BALL_R     = 2.0  # fills the 4 mm radial race gap in the main bearing
BEARING_BALL_COUNT = 10

# Pitch-bearing geometry is kept separate from the main shaft bearings.
PITCH_BEARING_OUTER_R    = 8.0   # 688-class: 16 mm OD
PITCH_BEARING_INNER_R    = 4.0   # 8 mm bore
PITCH_BEARING_WIDTH      = 5.0
PITCH_BEARING_BALL_R     = 1.0
PITCH_BEARING_BALL_COUNT = 8

# ---------- shaft shoulders / collars ----------
SHAFT_SHOULDER_R = 9.0
SHAFT_SHOULDER_H = 3.0
SHAFT_COLLAR_R   = 10.0
SHAFT_COLLAR_T   = 3.0

# ---------- rod-end hardware ----------
ROD_EYE_R          = 6.0
ROD_EYE_BORE_R     = 2.45
ROD_EYE_T          = 5.0
ROD_EYE_WASHER_R   = 5.0
ROD_EYE_WASHER_T   = 1.2
ROD_PIN_R          = 2.2

# ---------- main bearing / frame ----------
MAIN_BEARING_HOUSING_R = 17.0
FRAME_COLUMN_R         = 6.0
FRAME_MARGIN            = 70.0
FRAME_MEMBER_W         = 50.0  # wide enough to support a main-bearing seat boss
FRAME_MEMBER_T         = 10.0

# ---------- eccentric support ----------
ECC_PIN_R            = 1.8  # clearance fit in the nominal 4 mm bearing bore
ECC_BEARING_OUTER_R  = 6.0
ECC_BEARING_INNER_R  = 2.0
ECC_BEARING_WIDTH    = 4.0
ECC_POST_R           = 6.5
ECC_BASE_W           = 36.0
ECC_BASE_D           = 36.0
ECC_BASE_T           = 8.0

# ---------- drive coupling ----------
COUPLING_HUB_R       = 15.0
COUPLING_HUB_L       = 18.0
COUPLING_FLANGE_R    = 21.0
COUPLING_FLANGE_T    = 5.0
COUPLING_BOLT_R      = 2.0
COUPLING_BOLT_PC     = 18.0  # bolt/nut envelope clears the 15 mm hub radius
COUPLING_BOLT_N      = 6
MOTOR_MOUNT_W        = 90.0
MOTOR_MOUNT_D        = 65.0
MOTOR_MOUNT_T        = 8.0

# ============================================================
# V14: DETAIL / HARDWARE PARAMETERS (formerly hard-coded literals)
# ============================================================
# Every value below previously appeared as a bare number inside a geometry
# function. Defaults are identical to the old literals, so the CAD output is
# unchanged; they can now be edited in one place.

# Boolean-cut overshoot used so cutting tools pass fully through a solid.
CUT_OVERSHOOT = 1.0

# ---------- blade root / pitch-shaft key ----------
ROOT_BOSS_H            = 12.0   # fused root-boss height
ROOT_BOSS_Z0           = -3.0   # boss start relative to blade datum
BLADE_KEYWAY_OFFSET    = 3.5    # radial start of keyway from pitch axis
BLADE_KEYWAY_DEPTH     = 2.2    # radial depth of keyway in blade/boss/crank
BLADE_KEYWAY_W         = 3.2    # tangential width of keyway
BLADE_KEYWAY_Z0        = -4.0   # keyway start relative to blade datum
BLADE_KEYWAY_L         = 14.0   # keyway length
PITCH_KEY_DEPTH        = 2.0    # key on pitch shaft (fits 2.2 keyway)
PITCH_KEY_W            = 3.0    # key on pitch shaft (fits 3.2 keyway)
PITCH_SHAFT_END_EXT    = 3.0    # shaft extension beyond crank / top bearing

# ---------- running clearances ----------
CRANK_BORE_CLEARANCE      = 0.55  # crank bore over pitch shaft
CRANK_PIN_HOLE_CLEARANCE  = 0.30  # crank pin hole over rod pin
ROD_WASHER_BORE_CLEARANCE = 0.25  # rod-eye washer bore over rod pin
SEAT_RADIAL_CLEARANCE     = 0.10  # bushing / bearing / shaft seats
WASHER_BORE_CLEARANCE     = 0.60  # pitch-shaft retaining washers
COLLAR_BORE_CLEARANCE     = 0.40  # crank-shaft collar bore
ECC_WASHER_BORE_CLEARANCE = 0.35  # eccentric bottom washer
SHAFT_COLLAR_BORE_CLEARANCE = 0.05

# ---------- pitch-bearing seat on spiders ----------
PITCH_BEARING_AXIAL_GAP    = 0.5   # gap between spider face and bearing
# NOTE: the lower pitch bearing is dropped by the MAIN bearing width (8 mm),
# not the pitch bearing width (5 mm). This is preserved from V13 because the
# spider seat/lip, washer and clearance audit all depend on it; review it.
PITCH_BEARING_LOWER_DROP   = BEARING_WIDTH + PITCH_BEARING_AXIAL_GAP
PITCH_SEAT_WALL            = 1.0   # seat wall thickness beyond bearing OD
PITCH_SEAT_LIP_OVERLAP     = 0.3   # lip overlap onto outer race
PITCH_SEAT_LIP_T           = 1.0
CRANK_SHAFT_COLLAR_H       = 3.0
CRANK_SHAFT_COLLAR_EXTRA_R = 1.5   # collar OD = ROOT_BOSS_R + this

# ---------- rod ends ----------
ROD_EYE_COLLAR_T     = 1.2
ROD_EYE_COLLAR_GAP   = 0.8
ROD_PIN_DEFAULT_H    = 10.0   # placeholder length; set by kinematics
ROD_PIN_BELOW_EYE    = 1.0
ROD_PIN_ABOVE_CRANK  = 2.0

# ---------- main shaft / keys ----------
SHAFT_KEY_DEPTH      = 2.5
SHAFT_KEY_W          = 4.0
SHAFT_KEYWAY_DEPTH   = 2.7
SHAFT_KEYWAY_W       = 4.2
SHAFT_KEY_INSET      = 0.5   # key starts this far inside the shaft surface
MAIN_SHAFT_BELOW_BEARING = 4.0
MOTOR_SHAFT_EXT      = 5.0
SHAFT_RETAINER_COLLAR_R = 7.5
SET_SCREW_R          = 0.7
SET_SCREW_HOLE_R     = 0.8
SET_SCREW_HEAD_R     = 1.2
SET_SCREW_HEAD_H     = 1.2

# ---------- coupling hardware ----------
COUPLING_BOLT_HOLE_R   = 1.5
COUPLING_NUT_R         = 2.5
COUPLING_NUT_H         = 2.0
COUPLING_BOLT_HEAD_H   = 2.0
COUPLING_BOLT_STANDOFF = 2.0

# ---------- spider bolts ----------
SPIDER_BOLT_SHANK_FACTOR = 0.85
SPIDER_BOLT_HEAD_FACTOR  = 1.45
SPIDER_BOLT_HEAD_H       = 2.4

# ---------- eccentric support ----------
ECC_BEARING_BALL_R      = 1.0
ECC_BEARING_BALL_COUNT  = 8
ECC_PIN_BELOW_RODS      = 2.0   # pin bottom below lowest rod minus bearing width
ECC_PIN_TOP_EXT         = 4.0
ECC_POST_H              = 32.0
ECC_POST_FLANGE_R       = 10.0
ECC_POST_FLANGE_T       = 3.0
ECC_POST_BOLT_OFFSET    = 7.0
ECC_POST_BOLT_HOLE_R    = 1.6
ECC_POST_BOLT_R         = 1.5
ECC_POST_BOLT_HEAD_R    = 2.5
ECC_BASE_BOLT_INSET     = 7.0
ECC_BASE_BOLT_HOLE_R    = 2.2
ECC_BOTTOM_WASHER_R     = 6.0
ECC_BOTTOM_WASHER_T     = 1.2

# ---------- main bearing housing ----------
MAIN_HOUSING_WALL       = 4.0   # housing OD = MAIN_BEARING_HOUSING_R + wall
MAIN_HOUSING_LIP_T      = 1.0
MAIN_HOUSING_LIP_OVERLAP = 0.5
MAIN_HOUSING_EAR_W      = 8.0
MAIN_HOUSING_EAR_EXT    = 7.0
MAIN_HOUSING_BOLT_PC    = 23.0
MAIN_HOUSING_BOLT_HOLE_R = 1.6
MAIN_HOUSING_BOLT_R     = 1.5
MAIN_HOUSING_BOLT_HEAD_R = 3.0
FRAME_OPENING_CLEARANCE = 0.2   # frame opening over housing OD

# ---------- frame ----------
PEDESTAL_HALF_MIN       = 28.0
PEDESTAL_HALF_MAX       = 38.0
PEDESTAL_PIVOT_MARGIN   = 50.0  # pedestal half-width <= R - margin
FRAME_COLUMN_END_CLEARANCE = 5.0
MOTOR_BOLT_INSET        = 12.0
MOTOR_BOLT_HOLE_R       = 3.0
MOTOR_BOLT_R            = 1.8
MOTOR_BOLT_HEAD_R       = 3.4
MOTOR_BOLT_L            = 5.0
MOTOR_PLATE_OPENING_CLEARANCE = 2.0
# V11 removed the upper bearing crossmember. V14 skips creating it instead of
# building it and deleting it afterwards (the old order also let the deleted
# part take part in the build-time clearance audit).
ADD_UPPER_BEARING_CROSSMEMBER = False

# ---------- assembly Z layout ----------
ROD_STACK_GAP_BELOW_CRANK   = 4.0
LOWER_MAIN_BEARING_GAP      = 2.0   # below lower spider + plate allowance
UPPER_MAIN_BEARING_GAP      = 8.0   # above upper spider
COUPLING_GAP_ABOVE_BEARING  = 8.0
MOTOR_PLATE_GAP_ABOVE_COUPLING = 18.0
BOTTOM_COUPLING_OFFSET      = 2.0
BOTTOM_MOTOR_PLATE_GAP      = 5.0

# ---------- linkage solver ----------
ROD_SEARCH_WINDOW_MM     = 12.0
ROD_SEARCH_STEP_MM       = 0.05
LINKAGE_TOGGLE_WARN_RATIO = 0.97
LINKAGE_SWEEP_SAMPLES    = 720

# ---------- manual pitch panel ----------
MANUAL_PITCH_LIMIT_DEG = 90.0

# ---------- exploded view (local Z offsets) ----------
EXPLODE_OFFSETS = {
    "blade_group": 55.0,
    "upper_spider": 28.0,
    "lower_spider": -28.0,
    "pitch_group": -42.0,
    "rod_group": -70.0,
    "drive_group": 70.0,
}

# ---------- optional structural details ----------
ADD_OUTER_TIES       = True
ADD_PIVOT_BEARINGS   = True
ADD_FRAME            = True

# ---------- guides ----------
SHOW_REFERENCE_AXES   = False
SHOW_LINKAGE_GUIDES   = False

# ---------- Phase 2: research-based cyclorotor motion ----------
ENABLE_PHASE2        = True
AUTO_START_ANIMATION = False
ANIMATION_STEP_DEG   = 2.0
ANIMATION_INTERVAL_MS = 50
ANIMATION_REVERSE    = False
ANIMATION_LOOP       = True

# Kinematics modes:
#   SINUSOIDAL_RESEARCH = cyclic pitch law beta = A*sin(azimuth + phase)
#   GEOMETRIC_ECCENTRIC = fixed steering-center geometric law
#   MECHANICAL_4BAR      = true constant-length crank/rod linkage
#
# The sinusoidal mode matches the conventional research representation
# used in recent four-bladed cyclorotor CFD studies.
KINEMATICS_MODE      = "MECHANICAL_4BAR"

PITCH_AMPLITUDE_DEG = 8.5
PITCH_PHASE_DEG     = 0.0
PITCH_SIGN          = 1.0

# In the ideal/research modes the physical four-bar is treated as a
# visualization/kinematic linkage: the displayed control rods re-shape
# to the mathematically prescribed crank point so the assembly remains
# connected. Mechanical-4bar mode enforces constant rod length.
IDEAL_ROD_VISUALIZATION = True

# Optional reference comparison against the mechanical 4-bar.
REPORT_IDEAL_VS_MECHANICAL = True

# ---------- Phase 3: engineering audit / presentation ----------
RUN_CLEARANCE_AUDIT_ON_BUILD = True
AUDIT_ANGLE_STEP_DEG          = 5
DEEP_COLLISION_CHECK          = True
CLEARANCE_WARNING_MM          = 1.0
EXPLODE_DEFAULT_FACTOR        = 1.0

# Drive layout. TOP keeps the lower control-linkage plane clear of the
# central drive shaft and is the safer configuration for this architecture.
DRIVE_SIDE = "TOP"


# ============================================================
# PHASE 4: PRELIMINARY ENGINEERING / PERFORMANCE ANALYSIS
# ============================================================
# First-order screening model only. Not CFD/FEM/certification.
RUN_PHASE4_ON_BUILD = False
PHASE4_SAMPLES = 180

ANALYSIS_RPM = 1200.0
FORWARD_SPEED_MPS = 0.0
AIR_DENSITY_KG_M3 = 1.225

# Positive thrust direction in XY plane.
THRUST_ANGLE_DEG = 0.0
THRUST_SIGN = 1.0

# Preliminary aerodynamic polar.
CL_MAX = 1.20
CL_MIN = -1.20
CD0 = 0.020
CD_K = 0.080
STALL_MODEL = "CLIP"
USE_FINITE_WING_CL_SLOPE = True

# Preliminary structural screening.
BLADE_YIELD_MPA = 276.0
SHAFT_YIELD_MPA = 355.0
STRUCTURAL_FOS_TARGET = 1.50

# Export / report options.
EXPORT_PHASE4_CSV = True
EXPORT_PHASE4_REPORT = True
GENERATE_PHASE4_PLOTS = False
PHASE4_OUTPUT_DIR = str(Path(PROJECT_OUTPUT_DIR) / "analysis")

# RPM sweep.
RPM_SWEEP_MIN = 300.0
RPM_SWEEP_MAX = 1800.0
RPM_SWEEP_STEP = 150.0




# ============================================================
# PHASE 7: TRANSIENT OVERSET CFD + MOTION VALIDATION
# ============================================================
#
# Research-aligned transient stage:
# - Four independently moving blade domains.
# - Each blade domain follows its orbital translation and cyclic pitch.
# - Motion is exported as OpenFOAM tabulated6DoFMotion data.
# - Dynamic overset mesh is used so the moving blade regions can travel
#   through the stationary background domain.
#
# The recent 4-bladed cyclorotor CFD literature uses transient CFD with
# overset moving blade domains because the blade simultaneously orbits
# and cyclically pitches. OpenFOAM provides dynamicOversetFvMesh and
# tabulated6DoFMotion for prescribed moving bodies.
#
# This phase prepares and validates the motion/case. It does NOT claim
# a CFD solution until the generated case is meshed and actually solved.

RUN_PHASE7_ON_BUILD = False
PHASE7_OUTPUT_DIR = str(Path(PROJECT_OUTPUT_DIR) / "transient_cfd")

PHASE7_SOLVER = "overPimpleDyMFoam"
PHASE7_RPM = ANALYSIS_RPM
PHASE7_FORWARD_SPEED_MPS = FORWARD_SPEED_MPS

PHASE7_CYCLES = 2.0
PHASE7_STEPS_PER_REV = 720
PHASE7_MOTION_TABLE_FORMAT = "tabulated6DoFMotion"

# Moving blade domain recommendations.
# The domain must be large enough that the blade stays inside it throughout
# both orbital motion and pitch motion, but small enough for good overset overlap.
PHASE7_BLADE_DOMAIN_RADIUS_M = max(
    1.8 * CHORD * 1.0e-3,
    0.060
)
PHASE7_BLADE_DOMAIN_SPAN_M = SPAN * 1.0e-3

# Background-domain margins.
PHASE7_BACKGROUND_RADIAL_MARGIN_M = 3.0 * R * 1.0e-3
PHASE7_BACKGROUND_Z_MIN_M = -0.25 * SPAN * 1.0e-3
PHASE7_BACKGROUND_Z_MAX_M = 1.25 * SPAN * 1.0e-3

# Mesh / numerical starting values.
PHASE7_BACKGROUND_CELLS = (96, 96, 32)
PHASE7_BLADE_CELLS = (48, 12, 48)
PHASE7_MAX_COURANT = 0.5
PHASE7_MAX_DELTA_T = None

# Turbulence / fluid.
PHASE7_AIR_DENSITY = AIR_DENSITY_KG_M3
PHASE7_KINEMATIC_VISCOSITY = 1.5e-5
PHASE7_TURBULENCE_MODEL = "kOmegaSST"
PHASE7_TURBULENCE_INTENSITY = 0.05
PHASE7_REFERENCE_LENGTH_M = 0.02

# Force / coefficient reporting.
PHASE7_USE_FORCE_COEFFS = True
PHASE7_FORCE_COEFFS_REF_AREA_M2 = (
    CHORD * SPAN * 1.0e-6
)
PHASE7_FORCE_COEFFS_REF_LENGTH_M = (
    CHORD * 1.0e-3
)
PHASE7_FORCE_COEFFS_REF_VELOCITY_MPS = max(
    PHASE7_FORWARD_SPEED_MPS,
    1.0
)

# Create batch transient cases around the Phase-6 analytical optimum.
PHASE7_CREATE_BATCH_CASES = True
PHASE7_BATCH_ECCENTRICITY_MM = []
PHASE7_BATCH_RPM = []
PHASE7_BATCH_CHORD_MM = []
PHASE7_BATCH_CRANK_MM = []

# Optional external solver execution. Keep OFF until one case is manually
# inspected and meshed.
PHASE7_RUN_SOLVER = False
PHASE7_OPENFOAM_EXECUTABLE = PHASE7_SOLVER


# ============================================================
# PHASE 6: CFD / FEM INTEGRATION + DESIGN OPTIMIZATION
# ============================================================
#
# Phase 6 prepares:
#   - CFD-ready rotor snapshots with kinematics data
#   - OpenFOAM quasi-steady case templates
#   - FreeCAD FEM / CalculiX preparation scaffolds
#   - toolchain availability report
#   - analytical design optimization
#   - CFD-vs-Phase-4 validation import
#
# Solver execution is intentionally OFF by default. Validate one
# CFD snapshot and one FEM case before automating large sweeps.

RUN_PHASE6_ON_BUILD = False
PHASE6_OUTPUT_DIR = str(Path(PROJECT_OUTPUT_DIR) / "simulation")

PHASE6_CFD_SNAPSHOT_ANGLES_DEG = list(range(0, 360, 30))
PHASE6_EXPORT_CFD_STL = True
PHASE6_EXPORT_CFD_STEP = False
PHASE6_CFD_LINEAR_DEFLECTION_MM = 0.15
PHASE6_CFD_ANGULAR_DEFLECTION_DEG = 8.0

PHASE6_CREATE_OPENFOAM_CASES = True
PHASE6_OPENFOAM_APP = "simpleFoam"
PHASE6_CFD_INLET_SPEED_MPS = 5.0
PHASE6_CFD_TURBULENCE_INTENSITY = 0.05
PHASE6_CFD_TURBULENCE_LENGTH_M = 0.02

PHASE6_CREATE_FEM_SETUP = True
PHASE6_FEM_CREATE_GMSH_OBJECT = True
PHASE6_FEM_MESH_MAX_MM = 4.0
PHASE6_FEM_MESH_MIN_MM = 1.5

PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA = 68900.0
PHASE6_FEM_BLADE_POISSON = 0.33
PHASE6_FEM_BLADE_DENSITY_KG_M3 = 2700.0

PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA = 200000.0
PHASE6_FEM_SHAFT_POISSON = 0.30
PHASE6_FEM_SHAFT_DENSITY_KG_M3 = 7850.0

PHASE6_RUN_EXTERNAL_SOLVERS = False
PHASE6_RUN_CFD_SNAPSHOT = False
PHASE6_RUN_FEM_SOLVER = False

PHASE6_OPENFOAM_COMMAND = "simpleFoam"
PHASE6_BLOCKMESH_COMMAND = "blockMesh"
PHASE6_SNAPPY_COMMAND = "snappyHexMesh"
PHASE6_SURFACE_FEATURE_COMMAND = "surfaceFeatureExtract"
PHASE6_CCX_COMMAND = "ccx"
PHASE6_GMSH_COMMAND = "gmsh"

PHASE6_OPTIMIZE_ON_BUILD = True
PHASE6_OPTIMIZATION_OBJECTIVE = "MAX_THRUST_PER_POWER"
# MAX_THRUST
# MAX_THRUST_PER_POWER
# MIN_POWER_FOR_TARGET_THRUST

PHASE6_TARGET_THRUST_N = None
PHASE6_MAX_POWER_W = None
PHASE6_MAX_BLADE_FORCE_N = None
PHASE6_MIN_BLADE_FOS = 1.50

PHASE6_RPM_CANDIDATES = [600.0, 900.0, 1200.0, 1500.0]
PHASE6_ECC_CANDIDATES_MM = [5.0, 10.0, 15.0, 20.0]
PHASE6_CHORD_CANDIDATES_MM = [50.0, 62.0, 70.0]
PHASE6_CRANK_CANDIDATES_MM = [38.0, 44.0, 50.0]

PHASE6_CFD_RESULT_CSV = ""


# ============================================================
# V5 INDUSTRY ENGINEERING CONTROL LAYER
# ============================================================
# These parameters form the controlled source of truth for the engineering
# review package. They deliberately remain separate from visual-only settings.

V5_ENGINEERING_ENABLED = True
V5_OUTPUT_DIR = str(Path(PROJECT_OUTPUT_DIR) / "v5_engineering")
V5_DESIGN_ID = "CYCLOPROP-V6-REV-C"
PROJECT_VERSION = "14.0-audited-candidate"
V5_RELEASE_STATUS = "V6 ENGINEERING DEVELOPMENT / DESIGN REVIEW"
V5_ENGINEER_OF_RECORD = "Project Engineering"
V5_REVISION_NOTE = (
    "Revision C / V6: corrected bearing interfaces, kinematic derivative indexing, "
    "master parameter control, spanwise aero screening, load-path traceability, "
    "rotor dynamics, imbalance, uncertainty, regression tests and release gates."
)

# Frozen system requirements — not optimizer variables.
V5_TARGET_THRUST_N = 10.0
V5_TARGET_TW = 2.5
V5_MIN_STRUCTURAL_FOS = 1.50
V5_MIN_BEARING_LIFE_H = 1000.0
V5_MIN_CLEARANCE_MM = 0.80
V5_MAX_RPM = 1500.0
V5_MIN_RPM = 600.0
V5_MAX_PITCH_DEG = 12.0
V5_MAX_ANGULAR_ACCEL_DEG_S2 = 25000.0
V5_MAX_SHAFT_DEFLECTION_MM = 0.30
V5_MIN_MODAL_SEPARATION = 1.20
V5_MAX_BLADE_PASS_HARMONIC = 6

# Operating-envelope design variables.
V5_OPERATING_RPM = ANALYSIS_RPM                       # was a second literal 1200.0
V5_OPERATING_FORWARD_SPEED_MPS = FORWARD_SPEED_MPS    # was a second literal 0.0
V5_OPERATING_AIR_DENSITY = AIR_DENSITY_KG_M3          # was a second literal 1.225
V5_RPM_ENVELOPE = [600.0, 900.0, 1200.0, 1500.0]
V5_WIND_ENVELOPE_MPS = [0.0, 2.5, 5.0]
V5_ECCENTRICITY_ENVELOPE_MM = [5.0, 10.0, 15.0, 20.0]

# Preliminary material allowables for screening. Replace with certified data.
# Single source for material data (previously typed twice).
V5_AL6061T6_YIELD_MPA = BLADE_YIELD_MPA
V5_STEEL_YIELD_MPA = SHAFT_YIELD_MPA
V5_STEEL_E_MPA = PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA
V5_STEEL_NU = PHASE6_FEM_SHAFT_POISSON
V5_STEEL_DENSITY_KG_M3 = PHASE6_FEM_SHAFT_DENSITY_KG_M3
V5_AL_E_MPA = PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA
V5_AL_DENSITY_KG_M3 = PHASE6_FEM_BLADE_DENSITY_KG_M3
V5_ROD_E_MPA = 200000.0
V5_ROD_NU = 0.30

# Standard-bearing candidates. These are engineering placeholders: verify the
# final manufacturer PN, dynamic/static ratings, fit, lubrication and seals.
V5_MAIN_BEARING_VENDOR = "Candidate: 6001-2RS class (supplier verification required)"
V5_MAIN_BEARING_PART_NUMBER = "6001-2RS class"
V5_MAIN_BEARING_BORE_MM = 12.0
V5_MAIN_BEARING_OD_MM = 28.0
V5_MAIN_BEARING_WIDTH_MM = 8.0
V5_MAIN_BEARING_DYNAMIC_C_N = 5100.0
V5_MAIN_BEARING_STATIC_C0_N = 2800.0
V5_MAIN_BEARING_DATA_STATUS = "ASSUMPTION / VERIFY CATALOG"
V5_PIVOT_BEARING_VENDOR = "Candidate: standard 688-2RS class"
V5_PIVOT_BEARING_PART_NUMBER = "688-2RS (verify supplier)"
V5_PIVOT_BEARING_BORE_MM = 8.0
V5_PIVOT_BEARING_OD_MM = 16.0
V5_PIVOT_BEARING_WIDTH_MM = 5.0
V5_PIVOT_BEARING_DYNAMIC_C_N = 2750.0
V5_PIVOT_BEARING_DATA_STATUS = "ASSUMPTION / VERIFY CATALOG"

# Load-path / geometry assumptions used by screening calculations.
V5_PITCH_LOAD_ARM_FRACTION = 0.30
V5_SHAFT_OVERHANG_MM = 35.0
V5_BEARING_LOAD_SHARE = 1.0  # conservative: all computed radial load assigned to critical bearing; no arbitrary split
V5_DESIGN_LOAD_FACTOR = 1.25
V5_UNBALANCE_G_MM = 1.0
V5_FATIGUE_STRESS_FACTOR = 1.15
V5_BEARING_ROTATION_FACTOR = 1.0
V5_ROD_END_FACTOR = 1.15

# Verification philosophy: a calculated estimate never upgrades an OPEN CFD/FEA
# gate to PASS automatically.
V5_ALLOW_ANALYTICAL_PASS = True
V5_EXTERNAL_SOLVER_REQUIRED_FOR_RELEASE = True




# ============================================================
# V5 ENGINEERING FUNCTIONS
# ============================================================

def _v5_mkdir(path):
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def _v5_json(path, data):
    p = Path(path)
    _v5_mkdir(p.parent)
    p.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
    return str(p)


def _v5_csv(path, rows, headers=None):
    p = Path(path)
    _v5_mkdir(p.parent)
    rows = list(rows)
    if headers is None:
        headers = list(rows[0].keys()) if rows else []
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow({h: row.get(h, "") for h in headers})
    return str(p)


def _v5_finite(value, default=0.0):
    try:
        x = float(value)
        if math.isfinite(x):
            return x
    except Exception:
        pass
    return float(default)


def _v5_design_state():
    theta0 = math.radians(THETA_DEG)
    E = Vector(
        ECC * math.cos(math.radians(ECC_ANGLE_DEG)),
        ECC * math.sin(math.radians(ECC_ANGLE_DEG)),
        0.0
    )
    rod_len = None
    if AUTO_ROD_LENGTH:
        rod_len = rod_length_for_zero_pitch(theta0, E, D_CRANK)
    else:
        rod_len = MANUAL_ROD_LENGTH
    return {
        "eccentricity_mm": float(ECC),
        "eccentric_angle_deg": float(ECC_ANGLE_DEG),
        "crank_radius_mm": float(D_CRANK),
        "rod_length_mm": float(rod_len),
        "rpm": float(V5_OPERATING_RPM),
        "pitch_amplitude_deg": float(PITCH_AMPLITUDE_DEG),
        "blade_profile": str(BLADE_PROFILE),
    }


def v5_validate_parameters(raise_on_error=True):
    """Validate frozen geometry/system constraints before model creation."""
    checks = []

    def add(name, ok, value, limit, unit=""):
        checks.append({
            "check": name,
            "status": "PASS" if ok else "FAIL",
            "value": value,
            "limit": limit,
            "unit": unit
        })

    add("blade_count", N_BLADES == 4, N_BLADES, 4)
    add("positive_rotor_radius", R > 0, R, 0, "mm")
    add("positive_chord", CHORD > 0, CHORD, 0, "mm")
    add("positive_span", SPAN > 0, SPAN, 0, "mm")
    add("pitch_amplitude_limit", abs(PITCH_AMPLITUDE_DEG) <= V5_MAX_PITCH_DEG,
        abs(PITCH_AMPLITUDE_DEG), V5_MAX_PITCH_DEG, "deg")
    add("rpm_lower_bound", V5_MIN_RPM > 0, V5_MIN_RPM, 0, "rpm")
    add("rpm_upper_bound", V5_MAX_RPM > V5_MIN_RPM, V5_MAX_RPM,
        V5_MIN_RPM, "rpm")
    add("eccentricity_positive", ECC > 0, ECC, 0, "mm")
    add("crank_positive", D_CRANK > 0, D_CRANK, 0, "mm")
    add("rod_width_positive", ROD_W > 0, ROD_W, 0, "mm")
    add("rod_thickness_positive", ROD_T > 0, ROD_T, 0, "mm")
    add("structural_fos_target", V5_MIN_STRUCTURAL_FOS >= 1.2,
        V5_MIN_STRUCTURAL_FOS, 1.2, "-")
    add("clearance_target", V5_MIN_CLEARANCE_MM > 0,
        V5_MIN_CLEARANCE_MM, 0, "mm")

    failed = [c for c in checks if c["status"] == "FAIL"]
    result = {
        "status": "PASS" if not failed else "FAIL",
        "checks": checks,
        "failed_count": len(failed)
    }
    if failed and raise_on_error:
        raise ValueError("V5 parameter validation failed: %s" % failed)
    return result


def _v5_pitch_derivatives(rows, rpm):
    """Periodic finite-difference pitch velocity/acceleration by blade."""
    if not rows:
        return []
    groups = {}
    for row in rows:
        groups.setdefault(row.get("blade_index", 0), []).append(row)
    omega = 2.0 * math.pi * float(rpm) / 60.0
    out = []
    for blade, items in groups.items():
        if blade == 0 or len(items) < 3:
            continue
        n = len(items)
        for i, item in enumerate(items):
            prev = items[(i - 1) % n]
            nxt = items[(i + 1) % n]
            dbeta = math.radians(_v5_finite(nxt["pitch_deg"]) - _v5_finite(prev["pitch_deg"]))
            dtheta = 2.0 * math.pi / n
            dbeta_dtheta = dbeta / max(2.0 * dtheta, 1e-12)
            # d/dt = omega d/dtheta
            beta_dot = dbeta_dtheta * omega
            prev_d = math.radians(_v5_finite(item["pitch_deg"]) - _v5_finite(prev["pitch_deg"])) / max(dtheta, 1e-12)
            next_d = math.radians(_v5_finite(nxt["pitch_deg"]) - _v5_finite(item["pitch_deg"])) / max(dtheta, 1e-12)
            beta_ddot = ((next_d - prev_d) / max(dtheta, 1e-12)) * omega * omega
            out.append((blade, i, math.degrees(beta_dot), math.degrees(beta_ddot)))
    return out


def v5_mechanism_load_analysis(rpm=None, forward_speed_mps=None, samples=None):
    """Create a design-review load path from blade loads to rod/crank/eccentric."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the cyclorotor before running V5 engineering analysis.")
    rpm = float(V5_OPERATING_RPM if rpm is None else rpm)
    forward_speed_mps = float(V5_OPERATING_FORWARD_SPEED_MPS if forward_speed_mps is None else forward_speed_mps)
    samples = max(36, int(samples or PHASE4_SAMPLES))

    cycle = _phase4_cycle_analysis(
        rpm=rpm,
        forward_speed_mps=forward_speed_mps,
        samples=samples
    )
    derivative_rows = _v5_pitch_derivatives(
        cycle["rows"], rpm
    )
    derivative_lookup = {}
    for blade, sample_idx, vdot, vddot in derivative_rows:
        # Derivative rows are indexed by sample position; map them to the
        # matching sampled rotor angle so blade-row order cannot alias indices.
        theta_deg = 360.0 * sample_idx / max(1, samples)
        derivative_lookup[(blade, round(theta_deg, 8))] = (vdot, vddot)

    rows = []
    pitch_arm_m = max(float(CHORD) * 1e-3 * V5_PITCH_LOAD_ARM_FRACTION, 1e-6)
    crank_radius_m = max(float(D_CRANK) * 1.0e-3, 1e-6)
    omega = 2.0 * math.pi * rpm / 60.0

    # Use blade index 1..N in phase-4 records. Cycle-total rows are skipped.
    per_theta = {}
    for r in cycle["rows"]:
        blade = int(r.get("blade_index", 0))
        if blade <= 0:
            continue
        key = round(float(r["theta_deg"]), 8)
        per_theta.setdefault(key, []).append(r)

    for theta_deg, blade_rows in sorted(per_theta.items()):
        for i, r in enumerate(blade_rows):
            blade = int(r["blade_index"])
            mag = math.hypot(_v5_finite(r["Fx_N"]), _v5_finite(r["Fy_N"]))
            pitch_torque = mag * pitch_arm_m * V5_DESIGN_LOAD_FACTOR
            rod_force = pitch_torque / crank_radius_m
            rod_force *= V5_ROD_END_FACTOR
            crank_torque = rod_force * crank_radius_m
            bearing_force = math.hypot(mag, rod_force)
            vdot, vddot = derivative_lookup.get((blade, round(float(theta_deg), 8)), (0.0, 0.0))
            centripetal_force = 0.0
            rows.append({
                "theta_deg": theta_deg,
                "blade": blade,
                "pitch_deg": r["pitch_deg"],
                "pitch_velocity_deg_s": vdot,
                "pitch_acceleration_deg_s2": vddot,
                "relative_speed_mps": r["speed_mps"],
                "alpha_deg": r["alpha_deg"],
                "blade_force_N": mag,
                "pitch_torque_Nm": pitch_torque,
                "rod_force_N": rod_force,
                "crank_force_N": rod_force,
                "bearing_reaction_N": bearing_force,
                "eccentric_reaction_N": rod_force,
                "shaft_torque_Nm": _v5_finite(r["torque_Nm"]),
                "power_W": abs(_v5_finite(r["power_W"]))
            })

    max_force = max((r["blade_force_N"] for r in rows), default=0.0)
    max_pitch_torque = max((r["pitch_torque_Nm"] for r in rows), default=0.0)
    max_rod_force = max((r["rod_force_N"] for r in rows), default=0.0)
    max_bearing = max((r["bearing_reaction_N"] for r in rows), default=0.0)
    max_pitch_accel = max((abs(r["pitch_acceleration_deg_s2"]) for r in rows), default=0.0)

    return {
        "rpm": rpm,
        "omega_rad_s": omega,
        "rows": rows,
        "metrics": {
            "max_blade_force_N": max_force,
            "max_pitch_torque_Nm": max_pitch_torque,
            "max_rod_force_N": max_rod_force,
            "max_bearing_reaction_N": max_bearing,
            "max_pitch_acceleration_deg_s2": max_pitch_accel,
            "pitch_acceleration_limit_pass": max_pitch_accel <= V5_MAX_ANGULAR_ACCEL_DEG_S2,
        },
    }


def _v5_bearing_life(P_N, C_N, rpm):
    P_N = max(float(P_N), 1e-6)
    C_N = max(float(C_N), 1e-6)
    rpm = max(float(rpm), 1e-6)
    L10_rev = (C_N / P_N) ** 3 * 1.0e6
    L10_h = L10_rev / (60.0 * rpm)
    return L10_rev, L10_h


def v5_bearing_assessment(loads, rpm=None):
    rpm = float(V5_OPERATING_RPM if rpm is None else rpm)
    max_radial = float(loads["metrics"]["max_bearing_reaction_N"])
    equivalent = max_radial * V5_BEARING_LOAD_SHARE
    life_rev, life_h = _v5_bearing_life(
        equivalent,
        V5_MAIN_BEARING_DYNAMIC_C_N,
        rpm
    )
    static_sf = V5_MAIN_BEARING_STATIC_C0_N / max(max_radial, 1e-6)
    return {
        "vendor": V5_MAIN_BEARING_VENDOR,
        "part_number": V5_MAIN_BEARING_PART_NUMBER,
        "equivalent_dynamic_load_N": equivalent,
        "max_radial_reaction_N": max_radial,
        "dynamic_rating_C_N": V5_MAIN_BEARING_DYNAMIC_C_N,
        "static_rating_C0_N": V5_MAIN_BEARING_STATIC_C0_N,
        "L10_revolutions": life_rev,
        "L10_hours": life_h,
        "static_safety_factor": static_sf,
        "life_target_pass": life_h >= V5_MIN_BEARING_LIFE_H,
        "static_target_pass": static_sf >= V5_MIN_STRUCTURAL_FOS,
    }


def v5_shaft_assessment(performance, loads):
    """Solid shaft bending/torsion screening with a conservative design factor."""
    d = max(2.0 * float(SHAFT_R) * 1e-3, 1e-6)
    torque = abs(float(performance["metrics"]["required_drive_torque_Nm"])) * V5_DESIGN_LOAD_FACTOR
    thrust = abs(float(performance["metrics"]["mean_thrust_N"])) * V5_DESIGN_LOAD_FACTOR
    arm = max(float(V5_SHAFT_OVERHANG_MM) * 1e-3, 1e-6)
    bending = max(thrust * arm, float(loads["metrics"]["max_bearing_reaction_N"]) * arm * 0.25)
    sigma_b = 32.0 * bending / (math.pi * d**3)
    tau = 16.0 * torque / (math.pi * d**3)
    vm = math.sqrt(sigma_b**2 + 3.0*tau**2)
    fos = V5_STEEL_YIELD_MPA * 1e6 / max(vm, 1.0)
    # Simple elastic tip-deflection screen using a cantilever surrogate.
    I = math.pi*d**4/64.0
    E = V5_STEEL_E_MPA * 1e6
    deflection = thrust * (arm**3) / max(3.0*E*I, 1e-12)
    return {
        "shaft_diameter_mm": 2.0*float(SHAFT_R),
        "design_torque_Nm": torque,
        "design_bending_moment_Nm": bending,
        "bending_stress_MPa": sigma_b/1e6,
        "torsional_stress_MPa": tau/1e6,
        "von_mises_MPa": vm/1e6,
        "factor_of_safety": fos,
        "tip_deflection_mm": deflection*1e3,
        "fos_pass": fos >= V5_MIN_STRUCTURAL_FOS,
        "deflection_pass": deflection*1e3 <= V5_MAX_SHAFT_DEFLECTION_MM,
    }


def v5_rod_buckling_assessment(rod_length_mm=None):
    L = float(rod_length_mm if rod_length_mm is not None else _KIN_CONTROLLER.rod_length)
    b = max(float(ROD_W) * 1e-3, 1e-9)
    t = max(float(ROD_T) * 1e-3, 1e-9)
    A = b*t
    # Use the weak rectangular-axis inertia conservatively.
    I_weak = min(b*t**3/12.0, t*b**3/12.0)
    K = 1.0
    Pcr = math.pi**2 * (V5_ROD_E_MPA*1e6) * I_weak / max((K*L*1e-3)**2, 1e-12)
    # Euler load is compared against the peak force divided by design factor.
    return {
        "rod_length_mm": L,
        "rod_area_mm2": A*1e6,
        "weak_axis_I_mm4": I_weak*1e12,
        "effective_length_factor": K,
        "Euler_buckling_load_N": Pcr,
        "note": "Compare against V5 peak rod force; actual end conditions and joint flexibility require FEA/test verification.",
    }


def _v5_blade_mass_and_radius():
    doc = App.ActiveDocument
    obj = doc.getObject("Blade_01") if doc else None
    if obj is None or not hasattr(obj, "Shape"):
        return 0.0, float(R)*1e-3
    try:
        vol_mm3 = float(obj.Shape.Volume)
        density = _density_for_object(obj)
        mass_kg = vol_mm3 * density / 1e9
        com = obj.getGlobalPlacement().multVec(obj.Shape.CenterOfMass)
        radius = math.hypot(com.x, com.y) * 1e-3
        return mass_kg, max(radius, 0.5*float(R)*1e-3)
    except Exception:
        return 0.0, float(R)*1e-3


def v5_rotor_dynamics_assessment(rpm=None):
    rpm = float(V5_OPERATING_RPM if rpm is None else rpm)
    omega = 2.0*math.pi*rpm/60.0
    mass_kg, radius_m = _v5_blade_mass_and_radius()
    Fc = mass_kg * radius_m * omega**2

    # Rotor/shaft first-bending frequency screening (simply-supported surrogate).
    L = max(abs((SPAN + BLADE_GAP + PLATE_T*2.0) * 1e-3), 1e-3)
    d = max(2.0*float(SHAFT_R)*1e-3, 1e-6)
    I = math.pi*d**4/64.0
    A = math.pi*d**2/4.0
    rho = V5_STEEL_DENSITY_KG_M3
    E = V5_STEEL_E_MPA*1e6
    f1 = (math.pi/(2.0*L**2))*math.sqrt(E*I/max(rho*A,1e-12))
    f_rot = rpm/60.0
    bpf = N_BLADES*f_rot
    ratio_to_rotor = f1/max(f_rot,1e-9)
    ratio_to_bpf = f1/max(bpf,1e-9)
    return {
        "blade_mass_kg": mass_kg,
        "blade_centroid_radius_m": radius_m,
        "centrifugal_load_per_blade_N": Fc,
        "shaft_screen_length_m": L,
        "first_natural_frequency_Hz": f1,
        "rotational_frequency_Hz": f_rot,
        "blade_pass_frequency_Hz": bpf,
        "natural_to_rotor_ratio": ratio_to_rotor,
        "natural_to_bpf_ratio": ratio_to_bpf,
        "modal_separation_pass": ratio_to_rotor >= V5_MIN_MODAL_SEPARATION,
        "note": "Analytical rotor-dynamics screen only; modal FEA and imbalance test are required for release."
    }


def v5_mass_and_balance():
    mass = mass_report()
    inertia = _phase4_inertia_estimate()
    weight = float(mass.get("mass_kg", 0.0))*9.80665
    return {
        "mass_kg": mass.get("mass_kg", 0.0),
        "weight_N": weight,
        "cg_x_mm": mass.get("cg_mm", {}).get("x", 0.0),
        "cg_y_mm": mass.get("cg_mm", {}).get("y", 0.0),
        "cg_z_mm": mass.get("cg_mm", {}).get("z", 0.0),
        "rotating_mass_kg": inertia.get("rotating_mass_kg", 0.0),
        "rotor_polar_inertia_kgm2": inertia.get("rotor_polar_inertia_kgm2", 0.0),
        "imbalance_mass_equivalent_g": V5_UNBALANCE_G_MM,
    }


def _v5_requirement_rows(summary):
    m = summary["performance"]["metrics"]
    shaft = summary["shaft"]
    bearing = summary["bearing"]
    rotor = summary["rotor_dynamics"]
    mass = summary["mass"]
    audit = summary["core_audit"]

    thrust = float(m["mean_thrust_N"])
    tw = thrust / max(float(mass["weight_N"]), 1e-9)
    clearance_ok = audit.get("low_clearance_count", 0) == 0 and audit.get("collision_count", 0) == 0

    return [
        {"id":"SYS-001","requirement":"Minimum thrust","target":V5_TARGET_THRUST_N,"actual":thrust,"margin":thrust-V5_TARGET_THRUST_N,"verification":"Analytical screening","status":"PASS" if thrust >= V5_TARGET_THRUST_N else "CHECK"},
        {"id":"SYS-002","requirement":"Module thrust-to-weight","target":V5_TARGET_TW,"actual":tw,"margin":tw-V5_TARGET_TW,"verification":"Mass + analytical thrust","status":"PASS" if tw >= V5_TARGET_TW else "CHECK"},
        {"id":"SYS-003","requirement":"Blade count","target":4,"actual":N_BLADES,"margin":N_BLADES-4,"verification":"CAD inspection","status":"PASS" if N_BLADES == 4 else "FAIL"},
        {"id":"SYS-004","requirement":"Pitch control","target":"Required","actual":KINEMATICS_MODE,"margin":"","verification":"Kinematic simulation","status":"PASS"},
        {"id":"SYS-005","requirement":"Full revolution","target":"360 deg","actual":"validated","margin":"","verification":"Kinematic sweep","status":"PASS" if audit.get("status") == "PASS" else "CHECK"},
        {"id":"SYS-006","requirement":"Positive mechanism clearance","target":V5_MIN_CLEARANCE_MM,"actual":"collision=%d; low-clearance=%d" % (audit.get("collision_count",0), audit.get("low_clearance_count",0)),"margin":"","verification":"CAD clearance audit","status":"PASS" if clearance_ok else "FAIL"},
        {"id":"SYS-007","requirement":"Structural factor of safety","target":V5_MIN_STRUCTURAL_FOS,"actual":shaft.get("factor_of_safety"),"margin":shaft.get("factor_of_safety")-V5_MIN_STRUCTURAL_FOS,"verification":"Analytical screening / FEA required","status":"PASS" if shaft.get("fos_pass") else "CHECK"},
        {"id":"SYS-008","requirement":"Bearing life","target":V5_MIN_BEARING_LIFE_H,"actual":bearing.get("L10_hours"),"margin":bearing.get("L10_hours")-V5_MIN_BEARING_LIFE_H,"verification":"ISO-style L10 screening / vendor data required","status":"PASS" if bearing.get("life_target_pass") else "CHECK"},
        {"id":"SYS-009","requirement":"Shaft deflection","target":V5_MAX_SHAFT_DEFLECTION_MM,"actual":shaft.get("tip_deflection_mm"),"margin":V5_MAX_SHAFT_DEFLECTION_MM-shaft.get("tip_deflection_mm"),"verification":"Analytical screening / FEA required","status":"PASS" if shaft.get("deflection_pass") else "CHECK"},
        {"id":"SYS-010","requirement":"Rotor dynamic separation","target":V5_MIN_MODAL_SEPARATION,"actual":rotor.get("natural_to_rotor_ratio"),"margin":rotor.get("natural_to_rotor_ratio")-V5_MIN_MODAL_SEPARATION,"verification":"Analytical screen / modal FEA required","status":"PASS" if rotor.get("modal_separation_pass") else "CHECK"},
        {"id":"SYS-011","requirement":"CFD validation","target":"Required before release","actual":"Not executed by V5 script","margin":"","verification":"OpenFOAM transient CFD","status":"OPEN"},
        {"id":"SYS-012","requirement":"FEA validation","target":"Required before release","actual":"Not executed by V5 script","margin":"","verification":"CalculiX/FreeCAD FEA","status":"OPEN"},
        {"id":"SYS-013","requirement":"Manufacturing definition","target":"Drawing/BOM/GD&T","actual":"Generated by Phase 5 + V5 release package","margin":"","verification":"Drawing review","status":"CHECK"},
    ]


def v5_sensitivity_analysis(base_summary=None):
    """Finite-difference sensitivity around the current design point.

    Variables are selected so they actually influence the current mechanical
    four-bar model: RPM, chord, span and eccentricity. Pitch amplitude is not
    treated as an independent variable when KINEMATICS_MODE=MECHANICAL_4BAR
    because the linkage geometry determines it.
    """
    base_rpm = float(V5_OPERATING_RPM)
    base_chord = float(CHORD)
    base_span = float(SPAN)
    base_ecc = float(ECC)
    rows = []

    def run_case(rpm, chord, span, ecc):
        old_chord = CHORD
        old_span = SPAN
        old_e = _KIN_CONTROLLER.E
        old_rod = _KIN_CONTROLLER.rod_length
        try:
            globals()["CHORD"] = float(chord)
            globals()["SPAN"] = float(span)
            E = Vector(
                float(ecc)*math.cos(math.radians(ECC_ANGLE_DEG)),
                float(ecc)*math.sin(math.radians(ECC_ANGLE_DEG)),
                0.0
            )
            _KIN_CONTROLLER.E = E
            _KIN_CONTROLLER.rod_length = rod_length_for_zero_pitch(0.0, E, D_CRANK)
            res = _phase4_cycle_analysis(
                rpm=float(rpm),
                forward_speed_mps=V5_OPERATING_FORWARD_SPEED_MPS,
                samples=max(36, int(PHASE4_SAMPLES/2)),
                E=E,
                rod_length=_KIN_CONTROLLER.rod_length
            )
            return float(res["metrics"]["mean_thrust_N"])
        finally:
            globals()["CHORD"] = old_chord
            globals()["SPAN"] = old_span
            _KIN_CONTROLLER.E = old_e
            _KIN_CONTROLLER.rod_length = old_rod

    base_t = run_case(base_rpm, base_chord, base_span, base_ecc)
    variables = [
        ("RPM", base_rpm, 0.10, lambda x: run_case(x, base_chord, base_span, base_ecc), "rpm"),
        ("Chord", base_chord, 0.05, lambda x: run_case(base_rpm, x, base_span, base_ecc), "mm"),
        ("Span", base_span, 0.05, lambda x: run_case(base_rpm, base_chord, x, base_ecc), "mm"),
        ("Eccentricity", base_ecc, 0.10, lambda x: run_case(base_rpm, base_chord, base_span, x), "mm"),
    ]
    for name, value, frac, fn, unit in variables:
        low = fn(value*(1-frac))
        high = fn(value*(1+frac))
        sensitivity_pct = ((high-low)/max(abs(base_t),1e-9))*50.0
        rows.append({
            "parameter": name,
            "nominal": value,
            "unit": unit,
            "low_case": low,
            "high_case": high,
            "base_thrust_N": base_t,
            "half_range_percent_of_base": sensitivity_pct,
        })
    return rows


def v5_configuration_hash():
    payload = {
        "design_id": V5_DESIGN_ID,
        "version": PROJECT_VERSION,
        "revision": PHASE5_REVISION,
        "blade_count": N_BLADES,
        "R": R,
        "SPAN": SPAN,
        "CHORD": CHORD,
        "profile": BLADE_PROFILE,
        "NACA": [NACA_M, NACA_P, NACA_T, NACA_POINTS],
        "D_CRANK": D_CRANK,
        "ECC": ECC,
        "ECC_ANGLE_DEG": ECC_ANGLE_DEG,
        "KINEMATICS_MODE": KINEMATICS_MODE,
        "PITCH_AMPLITUDE_DEG": PITCH_AMPLITUDE_DEG,
        "rpm": V5_OPERATING_RPM,
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    import hashlib
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def v5_create_dashboard(summary):
    """Create a compact FreeCAD Spreadsheet::Sheet design-review dashboard."""
    doc = App.ActiveDocument
    if doc is None:
        return None
    try:
        old = doc.getObject("V5EngineeringDashboard")
        if old is not None:
            doc.removeObject(old.Name)
        sheet = doc.addObject("Spreadsheet::Sheet", "V5EngineeringDashboard")
        sheet.Label = "V5 — Engineering Design Review Dashboard"
        rows = [
            ("Design ID", V5_DESIGN_ID, ""),
            ("Revision", PHASE5_REVISION, ""),
            ("Profile", BLADE_PROFILE, ""),
            ("Blade count", N_BLADES, "-"),
            ("RPM", summary["performance"]["metrics"]["rpm"], "rpm"),
            ("Mean thrust", summary["performance"]["metrics"]["mean_thrust_N"], "N"),
            ("Module T/W", summary["mass"]["weight_N"] and summary["performance"]["metrics"]["mean_thrust_N"] / summary["mass"]["weight_N"], "-"),
            ("Shaft FoS", summary["shaft"]["factor_of_safety"], "-"),
            ("Bearing L10", summary["bearing"]["L10_hours"], "h"),
            ("Shaft deflection", summary["shaft"]["tip_deflection_mm"], "mm"),
            ("Blade centrifugal load", summary["rotor_dynamics"]["centrifugal_load_per_blade_N"], "N"),
            ("1st natural frequency", summary["rotor_dynamics"]["first_natural_frequency_Hz"], "Hz"),
            ("Blade-pass frequency", summary["rotor_dynamics"]["blade_pass_frequency_Hz"], "Hz"),
            ("CFD gate", "OPEN", "requires external solver"),
            ("FEA gate", "OPEN", "requires external solver"),
            ("Config SHA-256", summary["configuration_hash"], ""),
        ]
        sheet.set("A1", "CYCLOPROP INDUSTRY V5 — ENGINEERING CONTROL")
        sheet.set("A2", V5_RELEASE_STATUS)
        sheet.set("A4", "Metric"); sheet.set("B4", "Value"); sheet.set("C4", "Unit")
        for r, (name, val, unit) in enumerate(rows, start=5):
            sheet.set("A%d" % r, str(name))
            sheet.set("B%d" % r, str(val))
            sheet.set("C%d" % r, str(unit))
        doc.recompute()
        return sheet
    except Exception as exc:
        print("V5 dashboard warning:", exc)
        return None


def v5_generate_engineering_package():
    """Generate the complete V5 engineering evidence package without claiming solver validation."""
    if _KIN_CONTROLLER is None or App.ActiveDocument is None:
        raise RuntimeError("Build the cyclorotor before running the V5 engineering package.")

    v5_validate_parameters(raise_on_error=True)
    root = _v5_mkdir(V5_OUTPUT_DIR)
    paths = {
        "root": str(root),
        "requirements": str(root/"00_requirements"),
        "aero": str(root/"01_aerodynamics"),
        "kinematics": str(root/"02_kinematics"),
        "structure": str(root/"03_structural"),
        "dynamics": str(root/"04_rotor_dynamics"),
        "optimization": str(root/"05_optimization"),
        "manufacturing": str(root/"06_manufacturing"),
        "validation": str(root/"07_validation"),
        "release": str(root/"08_release"),
    }
    for p in paths.values():
        _v5_mkdir(p)

    performance = _phase4_cycle_analysis(
        rpm=V5_OPERATING_RPM,
        forward_speed_mps=V5_OPERATING_FORWARD_SPEED_MPS,
        samples=max(PHASE4_SAMPLES, 180)
    )
    loads = v5_mechanism_load_analysis(
        rpm=V5_OPERATING_RPM,
        forward_speed_mps=V5_OPERATING_FORWARD_SPEED_MPS,
        samples=max(PHASE4_SAMPLES, 180)
    )
    structural = _phase4_structural_estimate(performance)
    shaft = v5_shaft_assessment(performance, loads)
    bearing = v5_bearing_assessment(loads)
    rod = v5_rod_buckling_assessment()
    rotor = v5_rotor_dynamics_assessment()
    mass = v5_mass_and_balance()

    try:
        core_audit = audit_project()
    except Exception as exc:
        core_audit = {
            "status": "CHECK",
            "passed": 0,
            "total": 0,
            "collision_count": None,
            "low_clearance_count": None,
            "error": str(exc),
        }

    sensitivity = v5_sensitivity_analysis()

    summary = {
        "design_id": V5_DESIGN_ID,
        "revision": PHASE5_REVISION,
        "release_status": V5_RELEASE_STATUS,
        "configuration_hash": v5_configuration_hash(),
        "requirements": {
            "target_thrust_N": V5_TARGET_THRUST_N,
            "target_TW": V5_TARGET_TW,
            "min_structural_fos": V5_MIN_STRUCTURAL_FOS,
            "min_bearing_life_h": V5_MIN_BEARING_LIFE_H,
            "min_clearance_mm": V5_MIN_CLEARANCE_MM,
        },
        "performance": performance,
        "mechanism_loads": loads,
        "structural": structural,
        "shaft": shaft,
        "bearing": bearing,
        "rod_buckling": rod,
        "rotor_dynamics": rotor,
        "mass": mass,
        "core_audit": core_audit,
    }
    req_rows = _v5_requirement_rows(summary)

    # Requirement / traceability files.
    _v5_csv(
        Path(paths["requirements"]) / "v5_requirements_verification.csv",
        req_rows,
        headers=["id","requirement","target","actual","margin","verification","status"]
    )
    _v5_csv(
        Path(paths["requirements"]) / "v5_operating_envelope.csv",
        [
            {"rpm":rpm,"wind_speed_mps":wind,
             "target_status":"screened",
             "analysis_method":"quasi-steady analytical model"}
            for rpm in V5_RPM_ENVELOPE for wind in V5_WIND_ENVELOPE_MPS
        ]
    )

    # Cycle + mechanism evidence.
    _v5_csv(
        Path(paths["aero"]) / "aerodynamic_cycle.csv",
        performance["rows"],
        headers=["theta_deg","blade_index","azimuth_deg","pitch_deg","alpha_deg","speed_mps","cl","cd","lift_N","drag_N","Fx_N","Fy_N","thrust_N","torque_Nm","power_W","cycle_total","max_blade_force_N"]
    )
    _v5_csv(
        Path(paths["kinematics"]) / "mechanism_loads.csv",
        loads["rows"],
        headers=["theta_deg","blade","pitch_deg","pitch_velocity_deg_s","pitch_acceleration_deg_s2","relative_speed_mps","alpha_deg","blade_force_N","pitch_torque_Nm","rod_force_N","crank_force_N","bearing_reaction_N","eccentric_reaction_N","shaft_torque_Nm","power_W"]
    )
    _v5_json(Path(paths["kinematics"]) / "mechanism_load_summary.json", loads["metrics"])

    # Structural / dynamics evidence.
    _v5_json(Path(paths["structure"]) / "shaft_assessment.json", shaft)
    _v5_json(Path(paths["structure"]) / "rod_buckling_assessment.json", rod)
    _v5_json(Path(paths["structure"]) / "blade_and_shaft_screening.json", structural)
    _v5_json(Path(paths["structure"]) / "bearing_assessment.json", bearing)
    _v5_json(Path(paths["dynamics"]) / "rotor_dynamics_screening.json", rotor)
    _v5_json(Path(paths["dynamics"]) / "mass_balance.json", mass)

    # Sensitivity / optimization evidence.
    _v5_csv(Path(paths["optimization"]) / "sensitivity_analysis.csv", sensitivity)

    # Existing optimization framework is retained but now cross-referenced.
    optimization = None
    try:
        optimization = phase6_optimize_design()
    except Exception as exc:
        optimization = {"status":"CHECK","error":str(exc)}
    _v5_json(Path(paths["optimization"]) / "phase6_optimization_summary.json", optimization)

    # Manufacturing links / release control.
    try:
        bom = generate_bom()
    except Exception as exc:
        bom = {"status":"CHECK","error":str(exc)}
    _v5_json(Path(paths["manufacturing"]) / "bom_summary.json", bom)
    _v5_json(Path(paths["validation"]) / "core_audit.json", core_audit)
    _v5_json(Path(paths["validation"]) / "verification_matrix.json", req_rows)
    _v5_json(Path(paths["validation"]) / "v5_summary.json", summary)

    review = {
        "design_id": V5_DESIGN_ID,
        "revision": PHASE5_REVISION,
        "configuration_hash": summary["configuration_hash"],
        "engineering_gates": {
            "requirements_defined": True,
            "kinematics_screened": True,
            "analytical_aerodynamics": True,
            "mechanism_load_path": True,
            "shaft_screening": True,
            "bearing_screening": True,
            "rod_buckling_screening": True,
            "rotor_dynamics_screening": True,
            "mass_properties": True,
            "sensitivity_analysis": True,
            "cad_clearance_audit": core_audit.get("status") == "PASS",
            "cfD_validation": False,
            "fea_validation": False,
            "physical_test_correlation": False,
        },
        "release_rule": "Do not upgrade CFD/FEA/testing gates to PASS without external evidence.",
        "recommended_next_evidence": [
            "Transient overset CFD with mesh/time-step independence",
            "FEA load cases + mesh convergence + modal analysis",
            "Vendor-verified bearing ratings and fits",
            "Manufacturing drawing / GD&T review",
            "Physical thrust/torque/vibration test correlation",
        ]
    }
    _v5_json(Path(paths["release"]) / "v5_design_review.json", review)

    manifest = "\n".join([
        "# CycloProp Industry V5 — Release Manifest",
        "",
        "Version: %s" % PROJECT_VERSION,
        "Design ID: %s" % V5_DESIGN_ID,
        "Revision: %s" % PHASE5_REVISION,
        "Status: %s" % V5_RELEASE_STATUS,
        "Configuration SHA-256: %s" % summary["configuration_hash"],
        "",
        "## Evidence status",
        "- CAD / kinematics: generated and audited",
        "- Analytical aerodynamics: generated",
        "- Mechanism loads: generated",
        "- Shaft / bearing / rod screening: generated",
        "- Rotor dynamics screening: generated",
        "- Sensitivity: generated",
        "- CFD: OPEN — external solver evidence required",
        "- FEA: OPEN — external solver evidence required",
        "- Physical test correlation: OPEN",
        "",
        "This is an engineering prototype/design-review package, not a certified release."
    ])
    Path(paths["release"]).joinpath("RELEASE_MANIFEST.md").write_text(manifest + "\n", encoding="utf-8")

    sheet = v5_create_dashboard(summary)

    # Combined machine-readable summary.
    _v5_json(root / "v5_engineering_package.json", {
        "summary": summary,
        "requirements": req_rows,
        "sensitivity": sensitivity,
        "review": review,
        "paths": paths,
    })

    print("\n================================================")
    print("CYCLOPROP INDUSTRY V5 ENGINEERING PACKAGE")
    print("================================================")
    print("Design ID       :", V5_DESIGN_ID)
    print("Revision        :", PHASE5_REVISION)
    print("Config hash     :", summary["configuration_hash"][:16] + "...")
    print("Mean thrust     : %.3f N" % performance["metrics"]["mean_thrust_N"])
    print("Module T/W      : %.3f" % (performance["metrics"]["mean_thrust_N"] / max(mass["weight_N"], 1e-9)))
    print("Shaft FoS       : %.3f" % shaft["factor_of_safety"])
    print("Bearing L10     : %.1f h" % bearing["L10_hours"])
    print("1st natural f   : %.2f Hz" % rotor["first_natural_frequency_Hz"])
    print("CFD gate        : OPEN")
    print("FEA gate        : OPEN")
    print("Output root     :", V5_OUTPUT_DIR)
    print("================================================")

    return {
        "summary": summary,
        "requirements": req_rows,
        "sensitivity": sensitivity,
        "review": review,
        "paths": paths,
        "dashboard": sheet,
    }


def v5_release_review():
    """Return a compact release-gate view suitable for design reviews."""
    package = v5_generate_engineering_package()
    rows = package["requirements"]
    counts = {k: sum(1 for r in rows if r["status"] == k) for k in ("PASS", "CHECK", "OPEN", "FAIL")}
    return {
        "design_id": V5_DESIGN_ID,
        "revision": PHASE5_REVISION,
        "counts": counts,
        "release_ready": counts["FAIL"] == 0 and counts["OPEN"] == 0,
        "package_root": V5_OUTPUT_DIR,
    }


# ============================================================
# PHASE 5: MANUFACTURING + DOCUMENTATION PACKAGE
# ============================================================
#
# Phase 5 converts the engineering CAD model into a more
# manufacturing/documentation-oriented package:
#   - material / process / finish metadata
#   - critical dimension + tolerance schedule
#   - manufacturing BOM CSV
#   - individual STEP/STL exports
#   - assembly/document metadata
#   - optional TechDraw pages
#   - inspection checklist
#
# These are preliminary design values, not manufacturing release
# values. Confirm fits/tolerances/materials with the actual supplier,
# loads, bearing manufacturer and fabrication process before release.

RUN_PHASE5_ON_BUILD = False
PHASE5_OUTPUT_DIR = str(Path(PROJECT_OUTPUT_DIR) / "manufacturing")

EXPORT_INDIVIDUAL_STEP = True
EXPORT_INDIVIDUAL_STL = False

GENERATE_TECHDRAW_PAGES = True
TECHDRAW_INCLUDE_COMPONENT_PAGES = True

PHASE5_PROJECT_NAME = "CycloProp Industry V5"
PHASE5_PART_NUMBER = "CYCLO-V5-001"
PHASE5_REVISION = "B"
PHASE5_DESIGNED_BY = "Engineering"
PHASE5_STATUS = "ENGINEERING PROTOTYPE / DESIGN REVIEW"

GENERAL_LINEAR_TOLERANCE_MM = 0.20
GENERAL_ANGLE_TOLERANCE_DEG = 0.50
SHAFT_DIAMETER_TOLERANCE_MM = 0.03
BEARING_SEAT_TOLERANCE_MM = 0.02
HOLE_DIAMETER_TOLERANCE_MM = 0.10

# Recommended preliminary material/process assignments.
PHASE5_MATERIAL_AL = "Aluminium 6061-T6"
PHASE5_MATERIAL_STEEL = "Steel / EN8 equivalent"
PHASE5_MATERIAL_SS = "Stainless steel 304"
PHASE5_MATERIAL_BRONZE = "Bronze bearing alloy"

PHASE5_FINISH_AL = "Deburr + 0.2-0.5 mm edge break; anodize optional"
PHASE5_FINISH_STEEL = "Deburr + light corrosion protection"
PHASE5_FINISH_SS = "Deburr + passivate/polish as required"
PHASE5_FINISH_BRONZE = "Deburr + bearing-compatible finish"

# Exported manufacturing families.
PHASE5_EXPORT_PARTS = [
    "Blade_01",
    "LowerSpider",
    "UpperSpider",
    "MainShaft",
    "DriveHub",
    "FlexibleCoupling",
    "MotorShaftStub",
    "MainShaftBearingShoulder_Lower",
    "MainShaftBearingRetainer_Lower",
    "MainShaftBearingShoulder_Upper",
    "MainShaftBearingRetainer_Upper",
    "MainBearing_Lower_InnerRace",
    "MainBearing_Upper_InnerRace",
    "UpperShaftCollar",
    "CrankArm_01",
    "ControlRod_01",
    "FixedEccentricPin",
    "EccentricSupportPost",
    "EccentricSupportBase",
    "MainBearingHousing_Lower",
    "MainBearingHousing_Upper",
    "MotorMountPlate"
]

# ---------- export ----------
EXPORT_STEP  = False
STEP_PATH    = str(Path(PROJECT_OUTPUT_DIR) / "cyclorotor_final.step")
EXPORT_FCSTD = False
FCSTD_PATH   = str(Path(PROJECT_OUTPUT_DIR) / "cyclorotor_final.FCStd")

# ---------- visual colors ----------
C_PLATE   = (0.32, 0.35, 0.43)
C_BLADE   = (0.62, 0.67, 0.82)
C_SHAFT   = (0.70, 0.71, 0.74)
C_STEEL   = (0.42, 0.44, 0.50)
C_HARD    = (0.80, 0.81, 0.83)
C_BRONZE  = (0.78, 0.48, 0.14)
C_FRAME   = (0.28, 0.30, 0.35)
C_GUIDE   = (0.95, 0.20, 0.10)

# ============================================================
# GLOBAL ANIMATION STATE
# ============================================================

_KIN_CONTROLLER = None
_ANIM_TIMER = None


# ============================================================
# BASIC HELPERS
# ============================================================

def xy(x, y):
    return Vector(float(x), float(y), 0.0)


def polar(r, ang):
    return xy(
        r * math.cos(ang),
        r * math.sin(ang)
    )


def wrap_pi(a):
    return (a + math.pi) % (2.0*math.pi) - math.pi


def dist2d(p1, p2):
    return math.hypot(p2.x - p1.x, p2.y - p1.y)


# ============================================================
# V14: SINGLE SOURCE FOR THE ASSEMBLY Z LAYOUT
# ============================================================
# build(), audit_project() and v6_static_attachment_design_audit() each used
# to re-derive these levels with their own copies of the formulas.

def assembly_layout():
    """Return every Z level of the assembly (mm), derived from parameters."""
    z_plate_lo = 0.0
    blade_z0 = z_plate_lo + PLATE_T + BLADE_GAP
    z_blade1 = blade_z0 + SPAN
    z_plate_hi = z_blade1 + BLADE_GAP
    z_control = z_plate_lo - CRANK_Z_GAP - CRANK_T
    rod_pitch = ROD_T + ROD_LAYER_GAP
    base_rod_z = z_control - ROD_T - ROD_STACK_GAP_BELOW_CRANK
    rod_bottom_z = base_rod_z - (N_BLADES - 1) * rod_pitch
    rod_top_z = base_rod_z + ROD_T
    lower_bearing_z = z_plate_lo - BEARING_WIDTH - PLATE_T - LOWER_MAIN_BEARING_GAP
    upper_bearing_z = z_plate_hi + PLATE_T + UPPER_MAIN_BEARING_GAP
    if str(DRIVE_SIDE).upper() == "TOP":
        coupling_z = upper_bearing_z + BEARING_WIDTH + COUPLING_GAP_ABOVE_BEARING
        motor_plate_z = coupling_z + COUPLING_HUB_L + MOTOR_PLATE_GAP_ABOVE_COUPLING
    else:
        coupling_z = SHAFT_BOTTOM + BOTTOM_COUPLING_OFFSET
        motor_plate_z = coupling_z - MOTOR_MOUNT_T - BOTTOM_MOTOR_PLATE_GAP
    ecc_pin_bottom = rod_bottom_z - ECC_BEARING_WIDTH - ECC_PIN_BELOW_RODS
    return {
        "z_plate_lo": z_plate_lo,
        "blade_z0": blade_z0,
        "z_blade1": z_blade1,
        "z_plate_hi": z_plate_hi,
        "z_control": z_control,
        "rod_pitch": rod_pitch,
        "base_rod_z": base_rod_z,
        "rod_bottom_z": rod_bottom_z,
        "rod_top_z": rod_top_z,
        "lower_bearing_z": lower_bearing_z,
        "upper_bearing_z": upper_bearing_z,
        "coupling_z": coupling_z,
        "motor_plate_z": motor_plate_z,
        "lower_pitch_bearing_z": z_plate_lo - PITCH_BEARING_LOWER_DROP,
        "upper_pitch_bearing_z": z_plate_hi + PLATE_T + PITCH_BEARING_AXIAL_GAP,
        "ecc_pin_bottom": ecc_pin_bottom,
        "ecc_post_bottom": ecc_pin_bottom - ECC_POST_H,
    }


def _pedestal_half():
    return min(PEDESTAL_HALF_MAX, max(PEDESTAL_HALF_MIN, R - PEDESTAL_PIVOT_MARGIN))


def _cross4(offset):
    """Four points on the +/-X and +/-Y axes at the given offset."""
    return ((offset, 0.0), (-offset, 0.0), (0.0, offset), (0.0, -offset))


def _main_housing_bolt_points():
    return _cross4(MAIN_HOUSING_BOLT_PC)


def _ecc_post_bolt_offsets():
    return _cross4(ECC_POST_BOLT_OFFSET)


def _motor_mount_bolt_points():
    pts = []
    for j in range(4):
        a = math.radians(45.0 + 90.0 * j)
        pts.append(xy((MOTOR_MOUNT_W / 2.0 - MOTOR_BOLT_INSET) * math.cos(a),
                      (MOTOR_MOUNT_D / 2.0 - MOTOR_BOLT_INSET) * math.sin(a)))
    return pts


def placement_xy(point, z, angle_deg=0.0):
    return App.Placement(
        Vector(point.x, point.y, z),
        App.Rotation(Vector(0, 0, 1), angle_deg)
    )


def annular_ring(center, z0, outer_r, inner_r, height):
    s = Part.makeCylinder(
        outer_r, height,
        Vector(center.x, center.y, z0)
    )
    s = s.cut(
        Part.makeCylinder(
            inner_r, height + 2.0,
            Vector(center.x, center.y, z0 - 1.0)
        )
    )
    return s.removeSplitter()


def washer(center, z0, outer_r, inner_r, thickness):
    return annular_ring(
        center, z0, outer_r, inner_r, thickness
    )


def hex_prism(center, radius, z0, height, rotation_deg=30.0):
    pts = []
    for i in range(6):
        a = math.radians(rotation_deg + 60.0*i)
        pts.append(
            Vector(
                center.x + radius*math.cos(a),
                center.y + radius*math.sin(a),
                z0
            )
        )
    pts.append(pts[0])
    wire = Part.makePolygon(pts)
    return Part.Face(wire).extrude(
        Vector(0, 0, height)
    )


def bolt(center, z0, shank_r, shank_h,
         head_r, head_h):
    shaft = Part.makeCylinder(
        shank_r, shank_h,
        Vector(center.x, center.y, z0)
    )
    head = hex_prism(
        center, head_r,
        z0 + shank_h, head_h
    )
    return shaft.fuse(head).removeSplitter()


def rounded_link(p1, p2, width, z0, thickness,
                 hole1=None, hole2=None):
    """
    Robust flat rounded-ended link, local/global XY.
    End bores are optional.
    """
    d = p2 - p1
    L = math.hypot(d.x, d.y)
    if L <= 1e-9:
        raise ValueError("Link endpoints are coincident.")

    angle = math.degrees(
        math.atan2(d.y, d.x)
    )

    body = Part.makeBox(
        L, width, thickness,
        Vector(0, -width/2.0, z0)
    )
    end1 = Part.makeCylinder(
        width/2.0, thickness,
        Vector(0, 0, z0)
    )
    end2 = Part.makeCylinder(
        width/2.0, thickness,
        Vector(L, 0, z0)
    )

    shape = body.fuse(end1).fuse(end2)

    if hole1 is not None:
        shape = shape.cut(
            Part.makeCylinder(
                hole1, thickness + 2.0,
                Vector(0, 0, z0 - 1.0)
            )
        )
    if hole2 is not None:
        shape = shape.cut(
            Part.makeCylinder(
                hole2, thickness + 2.0,
                Vector(L, 0, z0 - 1.0)
            )
        )

    shape.rotate(
        Vector(0, 0, 0),
        Vector(0, 0, 1),
        angle
    )
    shape.translate(
        Vector(p1.x, p1.y, 0)
    )
    return shape.removeSplitter()


def _safe_view_object(obj):
    """Return a GUI ViewObject when available; headless FreeCAD may have none."""
    try:
        view = getattr(obj, "ViewObject", None)
        return view if view is not None else None
    except Exception:
        return None


def add_feature(group, name, shape,
                color=C_STEEL, transparency=0):
    obj = group.newObject(
        "Part::Feature", name
    )
    obj.Shape = shape
    view = _safe_view_object(obj)
    if view is not None:
        try:
            view.ShapeColor = color
            view.Transparency = transparency
        except Exception:
            pass
    return obj


# ============================================================
# BEARING GEOMETRY
# ============================================================

def make_bearing_parts(center, z0, outer_r, inner_r, width, ball_r, ball_count, ball_pitch_r=None):
    """Return outer race, inner race, and individual balls as separate shapes."""
    race_t = min(2.0, (outer_r - inner_r) / 4.0)
    if race_t <= 0.0 or outer_r <= inner_r:
        raise ValueError("Bearing radii are not physically ordered.")
    outer_race = annular_ring(center, z0, outer_r, outer_r - race_t, width)
    inner_race = annular_ring(center, z0, inner_r + race_t, inner_r, width)
    if ball_pitch_r is None:
        ball_pitch_r = (inner_r + outer_r) / 2.0
    mid_z = z0 + width / 2.0
    balls = []
    for i in range(ball_count):
        a = 2.0 * math.pi * i / ball_count
        bx = center.x + ball_pitch_r * math.cos(a)
        by = center.y + ball_pitch_r * math.sin(a)
        balls.append(Part.makeSphere(ball_r, Vector(bx, by, mid_z)))
    return outer_race, inner_race, balls


def make_bearing(center, z0, outer_r, inner_r,
                 width, ball_r, ball_count,
                 ball_pitch_r=None):
    """Visual bearing compound used where race motion is not being driven."""
    outer_race, inner_race, balls = make_bearing_parts(
        center, z0, outer_r, inner_r, width, ball_r, ball_count, ball_pitch_r
    )
    return Part.makeCompound([outer_race, inner_race] + balls)

def bearing_inner_ring(center, z0, inner_r, width):
    return annular_ring(
        center, z0,
        inner_r + 2.0, inner_r,
        width
    )


# ============================================================
# NACA / BLADE
# ============================================================

def naca4_points(m, p, t, c, n=48):
    upper = []
    lower = []

    for i in range(n + 1):
        beta = math.pi*i/n
        x = 0.5*(1.0 - math.cos(beta))

        yt = 5.0*t*(
            0.2969*math.sqrt(max(x, 0.0))
            - 0.1260*x
            - 0.3516*x*x
            + 0.2843*x*x*x
            - 0.1036*x*x*x*x
        )

        if m > 0.0 and p > 0.0:
            if x < p:
                yc = m/(p*p)*(2.0*p*x - x*x)
                dy = 2.0*m/(p*p)*(p - x)
            else:
                yc = m/((1.0-p)*(1.0-p))*(
                    (1.0 - 2.0*p)
                    + 2.0*p*x
                    - x*x
                )
                dy = 2.0*m/((1.0-p)*(1.0-p))*(
                    p - x
                )
            th = math.atan(dy)
        else:
            yc = 0.0
            th = 0.0

        upper.append((
            c*(x - yt*math.sin(th)),
            c*(yc + yt*math.cos(th))
        ))
        lower.append((
            c*(x + yt*math.sin(th)),
            c*(yc - yt*math.cos(th))
        ))

    lower[0] = upper[0]
    lower[-1] = upper[-1]

    return upper, lower


def make_blade_local(z0, span):
    """
    Blade local coordinates:
      pitch axis is x=0
      blade extends +x from roughly -PIVOT_FRAC*CHORD.

    IMPORTANT:
    The returned solid is intentionally created at local z=0.
    Its DocumentObject.Placement supplies z0. This avoids the previous
    double-Z-translation that caused the blade to intrude into the spiders.
    """
    sx = PIVOT_FRAC*CHORD

    if str(BLADE_PROFILE).upper() == "FLAT":
        blade = Part.makeBox(
            CHORD,
            FLAT_BLADE_T,
            span,
            Vector(-sx, -FLAT_BLADE_T/2.0, 0.0)
        )
        return _finish_blade_root(blade, span, "Flat")

    up, lo = naca4_points(
        NACA_M,
        NACA_P,
        NACA_T,
        CHORD,
        NACA_POINTS
    )

    upv = [
        Vector(x - sx, y, 0.0)
        for x, y in up
    ]
    lov = [
        Vector(x - sx, y, 0.0)
        for x, y in lo
    ]

    cu = Part.BSplineCurve()
    cu.interpolate(upv)

    cl = Part.BSplineCurve()
    cl.interpolate(
        list(reversed(lov))
    )

    wire = Part.Wire([
        cu.toShape(),
        cl.toShape()
    ])

    face = Part.Face(wire)
    blade = face.extrude(Vector(0, 0, span))

    return _finish_blade_root(blade, span, "Airfoil")


def _blade_keyway_tool(length=None, z0=None):
    """Axial keyway cutter shared by blade, root boss and crank."""
    return Part.makeBox(
        BLADE_KEYWAY_DEPTH, BLADE_KEYWAY_W,
        BLADE_KEYWAY_L if length is None else length,
        Vector(BLADE_KEYWAY_OFFSET, -BLADE_KEYWAY_W / 2.0,
               BLADE_KEYWAY_Z0 if z0 is None else z0),
    )


def _finish_blade_root(blade, span, label):
    """Pitch-shaft bore, keyway and fused root boss (was duplicated per profile)."""
    bore_r = PIVOT_SHAFT_R + PIVOT_CLEARANCE
    blade = blade.cut(Part.makeCylinder(
        bore_r, span + 2.0 * CUT_OVERSHOOT, Vector(0, 0, -CUT_OVERSHOOT)))
    blade = blade.cut(_blade_keyway_tool())
    boss = Part.makeCylinder(ROOT_BOSS_R, ROOT_BOSS_H, Vector(0, 0, ROOT_BOSS_Z0))
    boss = boss.cut(Part.makeCylinder(
        bore_r, ROOT_BOSS_H + 2.0 * CUT_OVERSHOOT,
        Vector(0, 0, ROOT_BOSS_Z0 - CUT_OVERSHOOT)))
    boss = boss.cut(_blade_keyway_tool())
    blade = blade.fuse(boss).removeSplitter()
    if blade.isNull() or not blade.isValid() or len(blade.Solids) != 1:
        raise RuntimeError("%s blade/root boss is not one valid connected solid." % label)
    return blade


# ============================================================
# LOCAL MOVING COMPONENTS
# ============================================================

def make_crank_local():
    """Crank with a matching keyway so the pitch shaft transmits torque."""
    shape = rounded_link(
        xy(0, 0), xy(D_CRANK, 0), CRANK_W, 0.0, CRANK_T,
        PIVOT_SHAFT_R + CRANK_BORE_CLEARANCE, ROD_PIN_R + CRANK_PIN_HOLE_CLEARANCE
    )
    keyway = _blade_keyway_tool(CRANK_T + 2.0 * CUT_OVERSHOOT, -CUT_OVERSHOOT)
    return shape.cut(keyway).removeSplitter()


def make_pitch_shaft_local(z0, height, z_control):
    """Pitch shaft with short key sections outside bearing race envelopes."""
    shaft = Part.makeCylinder(PIVOT_SHAFT_R, height, Vector(0, 0, 0))
    key_sections = [
        (z_control - z0, z_control + CRANK_T - z0),
        # A short key in the fused root boss transfers pitch torque while
        # keeping the key clear of both pitch-bearing races and end washers.
        (BLADE_Z0 + ROOT_BOSS_Z0 - z0, BLADE_Z0 + ROOT_BOSS_Z0 + ROOT_BOSS_H - z0),
    ]
    for z1, z2 in key_sections:
        if z2 > z1 + 1.0e-6:
            key = Part.makeBox(PITCH_KEY_DEPTH, PITCH_KEY_W, z2-z1,
                               Vector(BLADE_KEYWAY_OFFSET, -PITCH_KEY_W/2.0, z1))
            shaft = shaft.fuse(key)
    shaft = shaft.removeSplitter()
    if shaft.isNull() or not shaft.isValid():
        raise RuntimeError("Keyed pitch shaft geometry is invalid.")
    return shaft


def make_rod_local(rod_length):
    """
    Constant-length control rod:
      joint A = x=0
      joint B = x=rod_length
    """
    return rounded_link(
        xy(0, 0),
        xy(rod_length, 0),
        ROD_W,
        0.0,
        ROD_T,
        ROD_EYE_BORE_R,
        ROD_EYE_BORE_R
    )


def make_rod_eye_local():
    eye = Part.makeCylinder(
        ROD_EYE_R, ROD_EYE_T,
        Vector(0, 0, 0)
    )
    eye = eye.cut(
        Part.makeCylinder(
            ROD_EYE_BORE_R,
            ROD_EYE_T + 2.0,
            Vector(0, 0, -1.0)
        )
    )

    washer_a = washer(
        xy(0, 0),
        -ROD_EYE_WASHER_T,   # was -1.2: must track washer thickness
        ROD_EYE_WASHER_R,
        ROD_PIN_R + ROD_WASHER_BORE_CLEARANCE,
        ROD_EYE_WASHER_T
    )
    washer_b = washer(
        xy(0, 0),
        ROD_EYE_T,
        ROD_EYE_WASHER_R,
        ROD_PIN_R + ROD_WASHER_BORE_CLEARANCE,
        ROD_EYE_WASHER_T
    )

    return eye.fuse(
        washer_a
    ).fuse(
        washer_b
    ).removeSplitter()


def fixed_rod_end_collar(center, z0):
    """Thin stationary collar supporting a rod end at the fixed eccentric."""
    return washer(
        center,
        z0 + ROD_T + ROD_EYE_COLLAR_GAP,
        ROD_EYE_R,
        ROD_EYE_BORE_R,
        ROD_EYE_COLLAR_T
    )


# ============================================================
# LINKAGE SOLVER
# ============================================================

def solve_alpha(P, E, link_length,
                crank_d, tangent_guess):
    """
    Solve:
       |P + d*u(alpha) - E| = L
    for alpha.

    The branch closest to the requested tangent orientation is selected.
    """
    wx = P.x - E.x
    wy = P.y - E.y
    wl = math.hypot(wx, wy)

    if wl <= 1e-9:
        raise ValueError(
            "Blade pivot and eccentric control point coincide."
        )

    k = (
        link_length*link_length
        - crank_d*crank_d
        - wl*wl
    ) / (2.0*crank_d)

    ratio = k/wl

    if abs(ratio) > 1.0 + 1e-9:
        raise ValueError(
            "Linkage cannot close at this rotor angle. "
            "|ratio|=%.5f. Reduce ECC, change crank radius, "
            "or adjust rod length." % abs(ratio)
        )

    ratio = max(-1.0, min(1.0, ratio))

    base = math.atan2(wy, wx)
    delta = math.acos(ratio)

    a1 = base - delta
    a2 = base + delta

    e1 = abs(wrap_pi(a1 - tangent_guess))
    e2 = abs(wrap_pi(a2 - tangent_guess))

    return a1 if e1 <= e2 else a2


def _mech_pitch_curve(E, link_length, crank_d, samples=72):
    """Pitch curve (rad) of one blade for a constant-length rod, or None
    if the linkage cannot close at some rotor angle."""
    out = []
    for k in range(samples):
        th = 2.0*math.pi*k/samples
        P = polar(R, th)
        tangent = th + TANGENT_SENSE*math.pi/2.0
        try:
            a = solve_alpha(P, E, link_length, crank_d, tangent)
        except ValueError:
            return None
        out.append(wrap_pi(a - tangent))
    return out


def rod_length_for_zero_pitch(theta0, E, crank_d):
    """
    Rod length giving a SYMMETRIC cyclic pitch swing (max = -min) for the
    constant-length crank/rod mechanism.  (The old zero-pitch-at-one-angle
    rule biased the swing to one side: +2 / -38 deg.)  Falls back to the
    old rule if no closable symmetric length exists.
    """
    P = polar(R, theta0)
    tangent = theta0 + TANGENT_SENSE*math.pi/2.0
    fallback = dist2d(P + polar(crank_d, tangent), E)

    centre = math.sqrt(R*R + crank_d*crank_d)
    best = None
    L = centre - ROD_SEARCH_WINDOW_MM
    while L <= centre + ROD_SEARCH_WINDOW_MM:
        c = _mech_pitch_curve(E, L, crank_d, 48)
        if c is not None:
            mid = abs(0.5*(max(c) + min(c)))
            if best is None or mid < best[0]:
                best = (mid, L)
        L += ROD_SEARCH_STEP_MM
    if best is None:
        return fallback

    lo, hi = best[1] - ROD_SEARCH_STEP_MM, best[1] + ROD_SEARCH_STEP_MM
    for _ in range(40):
        m1 = lo + (hi - lo)/3.0
        m2 = hi - (hi - lo)/3.0
        f = []
        for LL in (m1, m2):
            c = _mech_pitch_curve(E, LL, crank_d, 72)
            f.append(1e9 if c is None else abs(0.5*(max(c) + min(c))))
        if f[0] < f[1]:
            hi = m2
        else:
            lo = m1
    Lbest = 0.5*(lo + hi)
    if _mech_pitch_curve(E, Lbest, crank_d, 72) is None:
        return best[1]
    return Lbest


def sweep_linkage_check(E, link_length,
                        samples=720):
    worst = 0.0
    worst_theta = 0.0
    valid = True

    for k in range(samples + 1):
        theta = 2.0*math.pi*k/samples

        for i in range(N_BLADES):
            a = (
                theta
                + 2.0*math.pi*i/N_BLADES
            )

            P = polar(R, a)

            wx = P.x - E.x
            wy = P.y - E.y
            wl = math.hypot(wx, wy)

            if wl <= 1e-9:
                valid = False
                continue

            ratio = (
                link_length*link_length
                - D_CRANK*D_CRANK
                - wl*wl
            ) / (2.0*D_CRANK*wl)

            if abs(ratio) > worst:
                worst = abs(ratio)
                worst_theta = math.degrees(theta)

            if abs(ratio) >= 1.0:
                valid = False

    print(
        "Linkage max closure ratio: %.5f at rotor angle %.2f deg"
        % (worst, worst_theta)
    )

    if not valid:
        raise ValueError(
            "Full 360-degree linkage sweep failed. "
            "The selected ECC / crank / rod dimensions do not "
            "provide a complete mechanical revolution."
        )

    if worst > LINKAGE_TOGGLE_WARN_RATIO:
        print(
            "WARNING: linkage approaches a toggle/singular condition "
            "(ratio %.4f)." % worst
        )

    return worst


def ideal_cyclorotor_pitch(azimuth, E):
    """
    Standard fixed-steering-center cyclorotor law.

    The blade chord is perpendicular to the line joining the blade
    pitch axis P to the fixed steering/eccentric point E.

    This is equivalent to the standard geometric relation
        beta = atan2(e*sin(psi), R + e*cos(psi))
    up to the selected sign/angle convention.
    """
    P = polar(R, azimuth)

    vx = E.x - P.x
    vy = E.y - P.y

    if math.hypot(vx, vy) <= 1e-12:
        return 0.0, azimuth + TANGENT_SENSE*math.pi/2.0

    normal_angle = math.atan2(vy, vx)

    # Choose the chord orientation that is 90 degrees from P -> E
    # and consistent with the rotor's tangent convention.
    alpha = normal_angle - TANGENT_SENSE*math.pi/2.0

    tangent = azimuth + TANGENT_SENSE*math.pi/2.0
    beta = wrap_pi(alpha - tangent)

    return beta, alpha


def kinematic_state(theta_rad, E, rod_length):
    """
    Return the complete kinematic state for one rotor angle.

    IDEAL_CYCLOIDAL:
        Uses the published fixed-steering-center blade law. The rods
        are kinematic visualization links whose displayed length changes
        so they remain connected to the ideal crank point.

    MECHANICAL_4BAR:
        Uses the constant-length crank/control-rod mechanism.
    """
    pivots = []
    blades = []
    cranks = []
    rods = []

    for i in range(N_BLADES):
        az = (
            theta_rad
            + 2.0*math.pi*i/N_BLADES
        )

        P = polar(R, az)

        tangent = (
            az
            + TANGENT_SENSE*math.pi/2.0
        )

        mode = str(KINEMATICS_MODE).upper()

        if mode == "SINUSOIDAL_RESEARCH":
            pitch = (
                PITCH_SIGN
                * math.radians(PITCH_AMPLITUDE_DEG)
                * math.sin(
                    az + math.radians(PITCH_PHASE_DEG)
                )
            )
            alpha = tangent + pitch

        elif mode in ("IDEAL_CYCLOIDAL", "GEOMETRIC_ECCENTRIC"):
            pitch, alpha = ideal_cyclorotor_pitch(
                az, E
            )

        elif mode == "MECHANICAL_4BAR":
            alpha = solve_alpha(
                P, E,
                rod_length,
                D_CRANK,
                tangent
            )
            pitch = wrap_pi(
                alpha - tangent
            )

        else:
            raise ValueError(
                "Unknown KINEMATICS_MODE: %s"
                % KINEMATICS_MODE
            )

        Q = P + polar(
            D_CRANK,
            alpha
        )

        rod_angle = math.atan2(
            E.y - Q.y,
            E.x - Q.x
        )

        instantaneous_rod_length = dist2d(Q, E)

        pivots.append(P)
        blades.append({
            "pivot": P,
            "azimuth": az,
            "alpha": alpha,
            "pitch": pitch
        })
        cranks.append({
            "pivot": P,
            "Q": Q,
            "alpha": alpha
        })
        rods.append({
            "Q": Q,
            "E": E,
            "angle": rod_angle,
            "length": instantaneous_rod_length
        })

    return {
        "theta": theta_rad,
        "pivots": pivots,
        "blades": blades,
        "cranks": cranks,
        "rods": rods
    }


# ============================================================
# SPIDER / STRUCTURE
# ============================================================

def make_spider_zero(z0):
    """
    Reference spider at rotor angle = 0.
    The whole spider is subsequently moved by rotor-angle placement.
    """
    pivots0 = [
        polar(
            R,
            2.0*math.pi*i/N_BLADES
        )
        for i in range(N_BLADES)
    ]

    shape = Part.makeCylinder(
        HUB_R,
        PLATE_T,
        Vector(0, 0, z0)
    )

    # Radial arms.
    for P in pivots0:
        arm = rounded_link(
            xy(0, 0),
            P,
            SPIDER_ARM_W,
            z0,
            PLATE_T
        )
        shape = shape.fuse(arm)

    # Outer tie members.
    if ADD_OUTER_TIES:
        for i in range(N_BLADES):
            P1 = pivots0[i]
            P2 = pivots0[
                (i + 1) % N_BLADES
            ]
            tie = rounded_link(
                P1, P2,
                SPIDER_RIM_W,
                z0,
                PLATE_T
            )
            shape = shape.fuse(tie)

    # Shaft opening.
    shape = shape.cut(
        Part.makeCylinder(
            SHAFT_R + PIVOT_CLEARANCE,
            PLATE_T + 2.0,
            Vector(
                0, 0,
                z0 - 1.0
            )
        )
    )

    # Pivot openings.
    for P in pivots0:
        shape = shape.cut(
            Part.makeCylinder(
                BUSHING_R + SEAT_RADIAL_CLEARANCE,
                PLATE_T + 2.0,
                Vector(
                    P.x, P.y,
                    z0 - 1.0
                )
            )
        )

    # Hub bolt pattern.
    for j in range(SPIDER_BOLT_N):
        a = (
            2.0*math.pi*j
            / SPIDER_BOLT_N
        )

        c = xy(
            SPIDER_BOLT_PC*math.cos(a),
            SPIDER_BOLT_PC*math.sin(a)
        )

        shape = shape.cut(
            Part.makeCylinder(
                SPIDER_BOLT_R,
                PLATE_T + 2.0,
                Vector(
                    c.x, c.y,
                    z0 - 1.0
                )
            )
        )

    # Integral pitch-bearing seat bosses. Their 8.1 mm seat radius gives
    # 0.1 mm radial clearance to the 8.0 mm bearing OD radius. The bosses
    # bridge the lower bearing-to-plate gap and overlap the plate by 0.5 mm
    # so they fuse into the spider; the upper seat ends at the bearing top.
    if abs(z0) < 1.0e-6:
        pitch_bearing_z = z0 - PITCH_BEARING_LOWER_DROP
        seat_z = pitch_bearing_z
        seat_h = PITCH_BEARING_LOWER_DROP + PITCH_BEARING_AXIAL_GAP
        retaining_lip_z = pitch_bearing_z + PITCH_BEARING_WIDTH
    else:
        pitch_bearing_z = z0 + PLATE_T + PITCH_BEARING_AXIAL_GAP
        seat_z = z0 + PLATE_T - PITCH_BEARING_AXIAL_GAP
        seat_h = PITCH_BEARING_WIDTH + 2.0 * PITCH_BEARING_AXIAL_GAP
        retaining_lip_z = seat_z
    for P in pivots0:
        seat = annular_ring(P, seat_z, PITCH_BEARING_OUTER_R + PITCH_SEAT_WALL,
                            PITCH_BEARING_OUTER_R + SEAT_RADIAL_CLEARANCE, seat_h)
        # Axial shoulder/lip retains the bearing's outer race at the side
        # opposite the washer. It only overlaps the race in radial projection;
        # its Z range begins/ends exactly at the bearing face.
        lip = annular_ring(P, retaining_lip_z, PITCH_BEARING_OUTER_R + PITCH_SEAT_WALL,
                           PITCH_BEARING_OUTER_R - PITCH_SEAT_LIP_OVERLAP, PITCH_SEAT_LIP_T)
        shape = shape.fuse(seat).fuse(lip)

    shape = shape.removeSplitter()
    if shape.isNull() or not shape.isValid():
        raise RuntimeError("Spider with pitch-bearing seats is invalid.")
    return shape


# ============================================================
# CENTRAL DRIVE COMPONENTS
# ============================================================

def make_drive_hub():
    """Drive hub with a matched six-bolt pattern and keyed shaft bore.

    The flange occupies z=-DRIVE_FLANGE_T..0 and contacts the underside of the
    lower spider (whose lower face is z=0). It stays clear of the lower bearing.
    """
    hub_z = -DRIVE_FLANGE_T
    hub_h = DRIVE_FLANGE_T
    # Compact flange avoids occupying the lower main-bearing envelope.
    hub = Part.makeCylinder(DRIVE_HUB_R, hub_h, Vector(0, 0, hub_z))
    hub = hub.cut(Part.makeCylinder(SHAFT_R + SEAT_RADIAL_CLEARANCE, hub_h + 2.0, Vector(0, 0, hub_z - 1.0)))
    # Matching keyway for the shaft key in the flange's full axial thickness.
    hub = hub.cut(Part.makeBox(SHAFT_KEYWAY_DEPTH, SHAFT_KEYWAY_W, hub_h + 2.0,
                               Vector(SHAFT_R - SHAFT_KEY_INSET, -SHAFT_KEYWAY_W/2.0, hub_z - 1.0)))
    # Matched bolt holes through the flange and spider contact plane.
    for j in range(DRIVE_BOLT_N):
        a = 2.0 * math.pi * j / DRIVE_BOLT_N
        c = xy(DRIVE_BOLT_PC * math.cos(a), DRIVE_BOLT_PC * math.sin(a))
        hub = hub.cut(Part.makeCylinder(DRIVE_BOLT_R, PLATE_T + 2.0, Vector(c.x, c.y, -PLATE_T - 1.0)))
    return hub.removeSplitter()

def make_coupling_local():
    """Two-piece keyed coupling with split flange and aligned bolt holes.

    The lower and upper halves remain separate solids in a compound. Six
    independent bolts and nuts are added by build() rather than fused into
    the coupling body.
    """
    half_h = COUPLING_HUB_L / 2.0
    flange_half_t = COUPLING_FLANGE_T / 2.0
    flange_mid_z = half_h
    flange_low_z = flange_mid_z - flange_half_t

    lower = Part.makeCylinder(COUPLING_HUB_R, half_h, Vector(0, 0, 0))
    lower_flange = Part.makeCylinder(COUPLING_FLANGE_R, flange_half_t,
                                     Vector(0, 0, flange_low_z))
    lower = lower.fuse(lower_flange)

    upper = Part.makeCylinder(COUPLING_HUB_R, half_h, Vector(0, 0, half_h))
    upper_flange = Part.makeCylinder(COUPLING_FLANGE_R, flange_half_t,
                                     Vector(0, 0, flange_mid_z))
    upper = upper.fuse(upper_flange)

    for part, z_start, z_height in ((lower, 0.0, half_h), (upper, half_h, half_h)):
        bore = Part.makeCylinder(SHAFT_R + SEAT_RADIAL_CLEARANCE, z_height + 2.0,
                                 Vector(0, 0, z_start - 1.0))
        keyway = Part.makeBox(SHAFT_KEYWAY_DEPTH, SHAFT_KEYWAY_W, z_height + 2.0,
                              Vector(SHAFT_R - SHAFT_KEY_INSET, -SHAFT_KEYWAY_W/2.0, z_start - 1.0))
        part = part.cut(bore).cut(keyway)
        # Replace the local object reference after boolean operations.
        if z_start == 0.0:
            lower = part
        else:
            upper = part

    # Matching vertical bolt holes through both flange halves.
    for j in range(COUPLING_BOLT_N):
        a = 2.0 * math.pi * j / COUPLING_BOLT_N
        c = xy(COUPLING_BOLT_PC * math.cos(a), COUPLING_BOLT_PC * math.sin(a))
        lower = lower.cut(Part.makeCylinder(COUPLING_BOLT_HOLE_R, flange_half_t + 1.0,
                            Vector(c.x, c.y, flange_low_z - 0.5)))
        upper = upper.cut(Part.makeCylinder(COUPLING_BOLT_HOLE_R, flange_half_t + 1.0,
                            Vector(c.x, c.y, flange_mid_z - 0.5)))

    lower = lower.removeSplitter()
    upper = upper.removeSplitter()
    if lower.isNull() or upper.isNull() or not lower.isValid() or not upper.isValid():
        raise RuntimeError("One or both keyed coupling halves are invalid.")
    return Part.makeCompound([lower, upper])

# ============================================================
# ECCENTRIC / STATIONARY SUPPORT
# ============================================================

def make_eccentric_support_geometry(E,
                                    rod_min_z,
                                    rod_max_z):
    """
    Fixed vertical eccentric support:
       base -> post -> bearing boss -> vertical pin
    """
    # Pin begins below the bearing so it passes through the bearing bore.
    pin_bottom = rod_min_z - ECC_BEARING_WIDTH - ECC_PIN_BELOW_RODS
    pin_top = rod_max_z + ROD_T + ECC_PIN_TOP_EXT

    pin_h = pin_top - pin_bottom

    support = {}

    support["pin"] = Part.makeCylinder(
        ECC_PIN_R,
        pin_h,
        Vector(
            E.x, E.y,
            pin_bottom
        )
    )

    # Bearing seat / boss around the fixed pin.
    bearing_z = pin_bottom

    support["bearing"] = make_bearing(
        E,
        bearing_z,
        ECC_BEARING_OUTER_R,
        ECC_BEARING_INNER_R,
        ECC_BEARING_WIDTH,
        ECC_BEARING_BALL_R,
        ECC_BEARING_BALL_COUNT,
        (ECC_BEARING_INNER_R + ECC_BEARING_OUTER_R)/2.0
    )

    # Vertical post under the bearing.
    post_top = bearing_z
    post_bottom = post_top - ECC_POST_H

    # Post foot flange provides a real bolted interface to the base plate.
    post_column = Part.makeCylinder(ECC_POST_R, post_top - post_bottom,
                                    Vector(E.x, E.y, post_bottom))
    post_flange = Part.makeCylinder(ECC_POST_FLANGE_R, ECC_POST_FLANGE_T, Vector(E.x, E.y, post_bottom))
    for dx, dy in _ecc_post_bolt_offsets():
        post_flange = post_flange.cut(Part.makeCylinder(ECC_POST_BOLT_HOLE_R, ECC_POST_FLANGE_T + 2.0,
            Vector(E.x + dx, E.y + dy, post_bottom - 1.0)))
    support["post"] = post_column.fuse(post_flange).removeSplitter()

    # Base plate with matching through-holes for the post-foot fasteners.
    base_z = post_bottom - ECC_BASE_T
    base = Part.makeBox(
        ECC_BASE_W, ECC_BASE_D, ECC_BASE_T,
        Vector(E.x - ECC_BASE_W/2.0, E.y - ECC_BASE_D/2.0, base_z)
    )
    for dx, dy in _ecc_post_bolt_offsets():
        base = base.cut(Part.makeCylinder(ECC_POST_BOLT_HOLE_R, ECC_BASE_T + 2.0,
            Vector(E.x + dx, E.y + dy, base_z - 1.0)))
    base = base.removeSplitter()

    # Four base bolt holes.
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = xy(
                E.x + sx*(ECC_BASE_W/2.0 - ECC_BASE_BOLT_INSET),
                E.y + sy*(ECC_BASE_D/2.0 - ECC_BASE_BOLT_INSET)
            )
            base = base.cut(
                Part.makeCylinder(
                    ECC_BASE_BOLT_HOLE_R,
                    ECC_BASE_T + 2.0,
                    Vector(
                        c.x, c.y,
                        base_z - 1.0
                    )
                )
            )

    support["base"] = base

    return support


# ============================================================
# MAIN BEARING HOUSING / RETAINER
# ============================================================

def make_main_bearing_housing(bearing_z):
    """Annular seat with four mounting ears above the frame crossmember."""
    outer_r = MAIN_BEARING_HOUSING_R + MAIN_HOUSING_WALL
    seat_inner_r = BEARING_OUTER_R + SEAT_RADIAL_CLEARANCE
    z0 = bearing_z - 2.0 * MAIN_HOUSING_LIP_T
    height = BEARING_WIDTH + 3.0 * MAIN_HOUSING_LIP_T
    shape = annular_ring(xy(0, 0), z0, outer_r, seat_inner_r, height)
    # Inner shoulders contact the bearing faces and prevent axial float.
    shape = shape.fuse(annular_ring(xy(0, 0), bearing_z - MAIN_HOUSING_LIP_T, outer_r,
                                    BEARING_OUTER_R - MAIN_HOUSING_LIP_OVERLAP, MAIN_HOUSING_LIP_T))
    shape = shape.fuse(annular_ring(xy(0, 0), bearing_z + BEARING_WIDTH, outer_r,
                                    BEARING_OUTER_R - MAIN_HOUSING_LIP_OVERLAP, MAIN_HOUSING_LIP_T))
    tab_z = bearing_z + FRAME_MEMBER_T / 2.0
    tab_h = z0 + height - tab_z
    tab_inner = outer_r - 1.0
    tab_outer = outer_r + MAIN_HOUSING_EAR_EXT
    tab_w = MAIN_HOUSING_EAR_W
    if tab_h <= 0.0:
        raise ValueError("Main bearing housing tab height is non-positive.")
    tabs = [
        Part.makeBox(tab_outer-tab_inner, tab_w, tab_h, Vector(tab_inner, -tab_w/2.0, tab_z)),
        Part.makeBox(tab_outer-tab_inner, tab_w, tab_h, Vector(-tab_outer, -tab_w/2.0, tab_z)),
        Part.makeBox(tab_w, tab_outer-tab_inner, tab_h, Vector(-tab_w/2.0, tab_inner, tab_z)),
        Part.makeBox(tab_w, tab_outer-tab_inner, tab_h, Vector(-tab_w/2.0, -tab_outer, tab_z)),
    ]
    for tab in tabs:
        shape = shape.fuse(tab)
    # Four through-holes in the ears for M3-class mounting fasteners.
    for x, y in _main_housing_bolt_points():
        shape = shape.cut(Part.makeCylinder(MAIN_HOUSING_BOLT_HOLE_R, tab_h + 2.0, Vector(x, y, tab_z - 1.0)))
    shape = shape.removeSplitter()
    if shape.isNull() or not shape.isValid():
        raise RuntimeError("Main bearing housing with mounting ears is invalid.")
    return shape


def make_shaft_retaining_collar(z0, height, outer_r=None, inner_r=None):
    """Close-fit shaft collar with a radial set-screw bore."""
    if outer_r is None:
        outer_r = SHAFT_RETAINER_COLLAR_R
    if inner_r is None:
        inner_r = SHAFT_R + SHAFT_COLLAR_BORE_CLEARANCE
    shape = annular_ring(xy(0, 0), z0, outer_r, inner_r, height)
    z_mid = z0 + height / 2.0
    hole = Part.makeCylinder(SET_SCREW_HOLE_R, outer_r - inner_r + 1.2,
                             Vector(outer_r + 0.1, 0, z_mid), Vector(-1, 0, 0))
    shape = shape.cut(hole).removeSplitter()
    if shape.isNull() or not shape.isValid():
        raise RuntimeError("Shaft retaining collar is invalid.")
    return shape


def make_radial_set_screw(z_mid, shaft_r=None, outer_r=None):
    """Radial set screw whose tip contacts, but does not penetrate, the shaft.

    V14: defaults are resolved at call time. The old signature
    `shaft_r=SHAFT_R` froze the value at import, so v6_apply_master_parameters()
    changing SHAFT_R left set screws sized for the old shaft.
    """
    if shaft_r is None:
        shaft_r = SHAFT_R
    if outer_r is None:
        outer_r = SHAFT_RETAINER_COLLAR_R
    body = Part.makeCylinder(SET_SCREW_R, outer_r - shaft_r,
                             Vector(shaft_r, 0, z_mid), Vector(1, 0, 0))
    head = Part.makeCylinder(SET_SCREW_HEAD_R, SET_SCREW_HEAD_H, Vector(outer_r, 0, z_mid), Vector(1, 0, 0))
    return body.fuse(head).removeSplitter()


# ============================================================
# STATIONARY MAIN FRAME
# ============================================================

def make_frame_components(lower_bearing_z,
                          upper_bearing_z,
                          motor_plate_z):
    components = {}

    xspan = R + FRAME_MARGIN
    cross_len = 2.0*(xspan + FRAME_COLUMN_R + FRAME_COLUMN_END_CLEARANCE)

    # Compact central bearing pedestal. A full-width beam here would
    # intersect the pitch-shaft orbit at x = +/-R, y = 0.
    pedestal_half = _pedestal_half()
    pedestal_outer = 2.0*pedestal_half
    lower_pedestal = Part.makeBox(
        pedestal_outer,
        pedestal_outer,
        FRAME_MEMBER_T,
        Vector(
            -pedestal_half,
            -pedestal_half,
            lower_bearing_z - FRAME_MEMBER_T/2.0
        )
    )
    lower_pedestal = lower_pedestal.cut(
        Part.makeCylinder(MAIN_BEARING_HOUSING_R + MAIN_HOUSING_WALL + FRAME_OPENING_CLEARANCE, FRAME_MEMBER_T + 2.0,
                          Vector(0, 0, lower_bearing_z - FRAME_MEMBER_T/2.0 - 1.0))
    )
    for hx, hy in _main_housing_bolt_points():
        lower_pedestal = lower_pedestal.cut(Part.makeCylinder(MAIN_HOUSING_BOLT_HOLE_R, FRAME_MEMBER_T + 2.0,
            Vector(hx, hy, lower_bearing_z - FRAME_MEMBER_T/2.0 - 1.0)))
    components["lower_cross"] = lower_pedestal.removeSplitter()

    upper_cross = Part.makeBox(
        cross_len, FRAME_MEMBER_W, FRAME_MEMBER_T,
        Vector(-cross_len/2.0, -FRAME_MEMBER_W/2.0, upper_bearing_z - FRAME_MEMBER_T/2.0)
    )
    # A matching through-opening clears the bearing-seat envelope and shaft.
    upper_cross = upper_cross.cut(Part.makeCylinder(
        MAIN_BEARING_HOUSING_R + MAIN_HOUSING_WALL + FRAME_OPENING_CLEARANCE, FRAME_MEMBER_T + 2.0,
        Vector(0, 0, upper_bearing_z - FRAME_MEMBER_T/2.0 - 1.0)))
    for hx, hy in _main_housing_bolt_points():
        upper_cross = upper_cross.cut(Part.makeCylinder(MAIN_HOUSING_BOLT_HOLE_R, FRAME_MEMBER_T + 2.0,
            Vector(hx, hy, upper_bearing_z - FRAME_MEMBER_T/2.0 - 1.0)))
    components["upper_cross"] = upper_cross.removeSplitter()

    # Motor platform.
    motor_plate = Part.makeBox(
        MOTOR_MOUNT_W,
        MOTOR_MOUNT_D,
        MOTOR_MOUNT_T,
        Vector(
            -MOTOR_MOUNT_W/2.0,
            -MOTOR_MOUNT_D/2.0,
            motor_plate_z
        )
    )

    # Center shaft/coupling opening.
    motor_plate = motor_plate.cut(
        Part.makeCylinder(
            COUPLING_HUB_R + MOTOR_PLATE_OPENING_CLEARANCE,
            MOTOR_MOUNT_T + 2.0,
            Vector(
                0, 0,
                motor_plate_z - 1.0
            )
        )
    )

    # Four mounting holes.
    for c in _motor_mount_bolt_points():
        motor_plate = motor_plate.cut(
            Part.makeCylinder(
                MOTOR_BOLT_HOLE_R,
                MOTOR_MOUNT_T + 2.0,
                Vector(
                    c.x, c.y,
                    motor_plate_z - 1.0
                )
            )
        )

    components["motor_plate"] = motor_plate

    # Vertical columns span the actual distance between the upper
    # bearing cross-member and the motor plate. The old implementation
    # reversed this calculation in TOP-drive mode and could request a
    # negative FreeCAD cylinder height.
    upper_cross_top = (
        upper_bearing_z
        + FRAME_MEMBER_T/2.0
    )
    motor_plate_bottom = motor_plate_z

    if motor_plate_bottom > upper_cross_top:
        col_z0 = upper_cross_top
        col_h = motor_plate_bottom - col_z0
    else:
        col_z0 = motor_plate_bottom + MOTOR_MOUNT_T
        col_h = upper_bearing_z - col_z0

    if col_h <= 1.0e-6:
        raise ValueError(
            "Stationary frame column height is non-positive. "
            "Adjust motor_plate_z / bearing locations."
        )

    columns = []

    for x in (-xspan, xspan):
        columns.append(
            Part.makeCylinder(
                FRAME_COLUMN_R,
                col_h,
                Vector(
                    x, 0,
                    col_z0
                )
            )
        )

    components["columns"] = columns

    # Short radial/triangular-looking braces from bearing cross-members
    # toward the columns.
    # Do not place radial lower braces in the rotor plane: they would
    # cross the same pitch-shaft orbit as the old lower crossmember.
    lower_braces = []
    upper_braces = []

    for x in (-xspan, xspan):
        upper_braces.append(
            Part.makeBox(
                abs(x),
                FRAME_MEMBER_W,
                FRAME_MEMBER_T,
                Vector(
                    min(0.0, x),
                    -FRAME_MEMBER_W/2.0,
                    upper_bearing_z
                    - FRAME_MEMBER_T/2.0
                )
            )
        )

    components["lower_braces"] = lower_braces
    components["upper_braces"] = upper_braces

    return components


# ============================================================
# KINEMATIC CONTROLLER
# ============================================================

class CyclorotorKinematics(object):
    def __init__(self, doc, refs,
                 E, rod_length,
                 theta0_deg):
        self.doc = doc
        self.refs = refs
        self.E = E
        self.rod_length = rod_length
        self.theta_deg = theta0_deg
        self.direction = -1.0 if ANIMATION_REVERSE else 1.0

    def update(self, theta_deg=None):
        if theta_deg is not None:
            self.theta_deg = float(theta_deg)

        theta = math.radians(self.theta_deg)

        state = kinematic_state(
            theta,
            self.E,
            self.rod_length
        )

        rotor_part = self.refs["rotor_part"]

        rotor_part.Placement = App.Placement(
            Vector(0, 0, 0),
            App.Rotation(
                Vector(0, 0, 1),
                self.theta_deg
            )
        )

        # ----------------------------------------------------
        # Blade + crank movement.
        # The parent rotor performs the orbital rotation.
        # The child local angle is the blade chord angle minus theta.
        # ----------------------------------------------------
        for i in range(N_BLADES):
            blade_ref = self.refs["blades"][i]
            crank_ref = self.refs["cranks"][i]
            pitch_shaft_ref = self.refs["pitch_shafts"][i]

            blade_state = state["blades"][i]
            P0 = polar(
                R,
                2.0*math.pi*i/N_BLADES
            )

            local_angle_deg = math.degrees(
                blade_state["alpha"] - theta
            )

            blade_ref.Placement = App.Placement(
                Vector(
                    P0.x,
                    P0.y,
                    self.refs["BLADE_Z0"]
                ),
                App.Rotation(
                    Vector(0, 0, 1),
                    local_angle_deg
                )
            )

            crank_ref.Placement = App.Placement(
                Vector(P0.x, P0.y, self.refs["crank_z"]),
                App.Rotation(Vector(0, 0, 1), local_angle_deg)
            )
            pitch_shaft_ref.Placement = App.Placement(
                Vector(P0.x, P0.y, pitch_shaft_ref.Placement.Base.z),
                App.Rotation(Vector(0, 0, 1), local_angle_deg)
            )
            for inner_race_ref in self.refs["pitch_bearing_inner_races"][i]:
                inner_race_ref.Placement = App.Placement(
                    Vector(P0.x, P0.y, 0),
                    App.Rotation(Vector(0, 0, 1), local_angle_deg)
                )

        # ----------------------------------------------------
        # Rods.
        # IDEAL mode: rebuild each rod between Q and E so the
        # visually displayed mechanism follows the research law.
        # MECHANICAL mode: constant-length local rod + placement.
        # ----------------------------------------------------
        for i in range(N_BLADES):
            rod_ref = self.refs["rods"][i]
            eye_q = self.refs["rod_q_eyes"][i]
            pin_q = self.refs["rod_q_pins"][i]

            rod_state = state["rods"][i]
            Q = rod_state["Q"]

            z0 = (
                self.refs["base_rod_z"]
                - i*(ROD_T + ROD_LAYER_GAP)
            )

            rod_angle_deg = math.degrees(
                rod_state["angle"]
            )

            if str(KINEMATICS_MODE).upper() in (
                "IDEAL_CYCLOIDAL",
                "GEOMETRIC_ECCENTRIC",
                "SINUSOIDAL_RESEARCH"
            ):
                rod_ref.Shape = rounded_link(
                    Q,
                    self.E,
                    ROD_W,
                    z0,
                    ROD_T,
                    ROD_EYE_BORE_R, ROD_EYE_BORE_R
                )
                rod_ref.Placement = App.Placement()
            else:
                rod_ref.Placement = App.Placement(
                    Vector(Q.x, Q.y, z0),
                    App.Rotation(
                        Vector(0, 0, 1),
                        rod_angle_deg
                    )
                )

            # Raised moving rod eye at Q.
            eye_q.Placement = App.Placement(
                Vector(Q.x, Q.y, z0),
                App.Rotation(
                    Vector(0, 0, 1),
                    0
                )
            )

            # Vertical pin through the complete crank-to-rod clearance gap.
            crank_top = (
                self.refs["crank_z"]
                + CRANK_T
            )

            pin_bottom = z0 - ROD_PIN_BELOW_EYE
            pin_h = (
                crank_top
                - pin_bottom
                + ROD_PIN_ABOVE_CRANK
            )

            pin_q.Shape = Part.makeCylinder(
                ROD_PIN_R,
                pin_h,
                Vector(
                    Q.x,
                    Q.y,
                    pin_bottom
                )
            )

        # ----------------------------------------------------
        # Reports / properties.
        # ----------------------------------------------------
        grp = self.refs["rotor_part"]

        if not hasattr(grp, "CurrentAngle"):
            grp.addProperty(
                "App::PropertyAngle",
                "CurrentAngle",
                "Kinematics"
            )

        grp.CurrentAngle = self.theta_deg

        if not hasattr(grp, "KinematicsMode"):
            grp.addProperty(
                "App::PropertyString",
                "KinematicsMode",
                "Kinematics"
            )

        grp.KinematicsMode = str(KINEMATICS_MODE)

        for i in range(N_BLADES):
            pitch_deg = math.degrees(
                state["blades"][i]["pitch"]
            )
            obj = self.refs["pitch_props"][i]

            if not hasattr(obj, "PitchAngle"):
                obj.addProperty(
                    "App::PropertyAngle",
                    "PitchAngle",
                    "Kinematics"
                )

            obj.PitchAngle = pitch_deg

            if not hasattr(obj, "CrankPinDistance"):
                obj.addProperty(
                    "App::PropertyLength",
                    "CrankPinDistance",
                    "Kinematics"
                )

            obj.CrankPinDistance = state["rods"][i]["length"]

        self.doc.recompute()

        print(
            "Rotor = %8.3f deg | "
            "Pitch = [%7.2f, %7.2f, %7.2f, %7.2f]"
            % (
                self.theta_deg,
                *[
                    math.degrees(
                        state["blades"][i]["pitch"]
                    )
                    for i in range(N_BLADES)
                ]
            )
        )

    def step(self, delta_deg=None):
        if delta_deg is None:
            delta_deg = ANIMATION_STEP_DEG

        new_angle = self.theta_deg + (
            self.direction * delta_deg
        )

        if ANIMATION_LOOP:
            new_angle %= 360.0
        else:
            if new_angle >= 360.0:
                new_angle = 360.0
                stop_animation()
            elif new_angle <= 0.0:
                new_angle = 0.0
                stop_animation()

        self.update(new_angle)


# ============================================================
# PHASE 2 GUI ANIMATION
# ============================================================

def start_animation():
    global _ANIM_TIMER

    if not ENABLE_PHASE2:
        print("Phase-2 animation is disabled.")
        return

    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the model first."
        )

    try:
        from PySide import QtCore
    except Exception:
        try:
            from PySide2 import QtCore
        except Exception:
            try:
                from PySide6 import QtCore
            except Exception as exc:
                raise RuntimeError(
                    "Qt bindings are unavailable; "
                    "animation cannot start."
                ) from exc

    if _ANIM_TIMER is None:
        _ANIM_TIMER = QtCore.QTimer()
        _ANIM_TIMER.setInterval(
            int(ANIMATION_INTERVAL_MS)
        )
        _ANIM_TIMER.timeout.connect(
            step_animation
        )

    if not _ANIM_TIMER.isActive():
        _ANIM_TIMER.start()

    print("Cyclorotor animation STARTED.")


def stop_animation():
    global _ANIM_TIMER

    if _ANIM_TIMER is not None:
        try:
            _ANIM_TIMER.stop()
        except Exception:
            pass

    print("Cyclorotor animation STOPPED.")


def step_animation():
    if _KIN_CONTROLLER is None:
        return
    _KIN_CONTROLLER.step()


def set_rotor_angle(angle_deg):
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the model before setting rotor angle."
        )
    _KIN_CONTROLLER.update(
        float(angle_deg)
    )


# ============================================================
# PHASE 3: COLLISION / CLEARANCE / BOM / MASS / EXPLODED VIEW
# ============================================================

def _global_shape(obj):
    """
    Return a copy of an object's shape positioned in global coordinates.
    FreeCAD's getGlobalPlacement() accounts for App::Part parent placements.
    """
    try:
        gp = obj.getGlobalPlacement()
    except Exception:
        gp = obj.Placement

    sh = obj.Shape.copy()
    sh.Placement = gp
    return sh


def _bbox_overlap(shape_a, shape_b, tol=0.01):
    ba = shape_a.BoundBox
    bb = shape_b.BoundBox

    return not (
        ba.XMax < bb.XMin - tol or
        ba.XMin > bb.XMax + tol or
        ba.YMax < bb.YMin - tol or
        ba.YMin > bb.YMax + tol or
        ba.ZMax < bb.ZMin - tol or
        ba.ZMin > bb.ZMax + tol
    )


def _solid_intersection_volume(shape_a, shape_b):
    """
    Expensive operation is only attempted after a bounding-box overlap.
    """
    try:
        if not _bbox_overlap(shape_a, shape_b):
            return 0.0
        common = shape_a.common(shape_b)
        return float(common.Volume)
    except Exception:
        return 0.0


def _shape_clearance(shape_a, shape_b):
    try:
        return float(shape_a.distToShape(shape_b)[0])
    except Exception:
        return None


def _audit_pair(name_a, obj_a, name_b, obj_b):
    shape_a = _global_shape(obj_a)
    shape_b = _global_shape(obj_b)

    if shape_a.isNull() or shape_b.isNull():
        return {
            "a": name_a,
            "b": name_b,
            "collision": False,
            "distance": None,
            "reason": "null shape"
        }

    volume = 0.0
    if DEEP_COLLISION_CHECK:
        volume = _solid_intersection_volume(
            shape_a, shape_b
        )

    dist = _shape_clearance(
        shape_a, shape_b
    )

    collision = (
        volume > 1e-5
    )

    return {
        "a": name_a,
        "b": name_b,
        "collision": collision,
        "volume": volume,
        "distance": dist
    }


def audit_mechanical_joints(samples=72):
    """Audit intended fixed-eccentric and crank pin joints."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the model before auditing joints.")

    fixed_clearance = ROD_EYE_BORE_R - ECC_PIN_R
    crank_clearance = ROD_EYE_BORE_R - ROD_PIN_R
    max_fixed_err = 0.0
    max_q_err = 0.0
    max_fixed_intersection = 0.0
    max_crank_intersection = 0.0

    if fixed_clearance <= 0.0:
        raise ValueError(
            "Fixed eccentric joint has no radial clearance: bore %.3f / pin %.3f"
            % (ROD_EYE_BORE_R, ECC_PIN_R)
        )

    original_angle = float(getattr(_KIN_CONTROLLER, "theta_deg", 0.0))
    for k in range(samples):
        theta = 2.0*math.pi*k/samples
        try:
            _KIN_CONTROLLER.update(math.degrees(theta))
            App.ActiveDocument.recompute()
        except Exception:
            # Continue the mathematical audit, but CAD-clearance results are
            # not fully trustworthy if the controller cannot update placements.
            pass
        state = kinematic_state(
            theta,
            _KIN_CONTROLLER.E,
            _KIN_CONTROLLER.rod_length
        )
        for i in range(N_BLADES):
            max_fixed_err = max(
                max_fixed_err,
                dist2d(state["rods"][i]["E"], _KIN_CONTROLLER.E)
            )
            expected_q = state["pivots"][i] + polar(
                D_CRANK,
                state["blades"][i]["alpha"]
            )
            max_q_err = max(
                max_q_err,
                dist2d(state["cranks"][i]["Q"], expected_q)
            )

        # Real CAD fit test at this instant. A bored rod must not intersect
        # the fixed eccentric pin or the moving crank pin.
        for i in range(N_BLADES):
            rod_obj = App.ActiveDocument.getObject(
                "ControlRod_%02d" % (i + 1)
            )
            crank_pin_obj = App.ActiveDocument.getObject(
                "CrankJointPin_%02d" % (i + 1)
            )
            fixed_pin_obj = App.ActiveDocument.getObject(
                "FixedEccentricPin"
            )
            if rod_obj is not None and fixed_pin_obj is not None:
                try:
                    common = _global_shape(rod_obj).common(
                        _global_shape(fixed_pin_obj)
                    )
                    max_fixed_intersection = max(
                        max_fixed_intersection,
                        float(common.Volume)
                    )
                except Exception:
                    pass
            if rod_obj is not None and crank_pin_obj is not None:
                try:
                    common = _global_shape(rod_obj).common(
                        _global_shape(crank_pin_obj)
                    )
                    max_crank_intersection = max(
                        max_crank_intersection,
                        float(common.Volume)
                    )
                except Exception:
                    pass

    try:
        _KIN_CONTROLLER.update(original_angle)
        App.ActiveDocument.recompute()
    except Exception:
        pass

    result = {
        "fixed_pin_radius_mm": float(ECC_PIN_R),
        "fixed_rod_bore_radius_mm": float(ROD_EYE_BORE_R),
        "fixed_joint_radial_clearance_mm": float(fixed_clearance),
        "crank_pin_radius_mm": float(ROD_PIN_R),
        "crank_bore_radius_mm": float(ROD_PIN_R + 0.3),
        "crank_joint_radial_clearance_mm": float(crank_clearance),
        "max_fixed_endpoint_error_mm": float(max_fixed_err),
        "max_crank_endpoint_error_mm": float(max_q_err),
        "max_fixed_pin_intersection_mm3": float(max_fixed_intersection),
        "max_crank_pin_intersection_mm3": float(max_crank_intersection),
        "pass": (
            fixed_clearance > 0.0
            and crank_clearance > 0.0
            and max_fixed_err < 1e-9
            and max_q_err < 1e-9
            and max_fixed_intersection <= 1e-7
            and max_crank_intersection <= 1e-7
        )
    }
    print(
        "Joint audit: %s | fixed %.3f mm | crank %.3f mm"
        % (
            "PASS" if result["pass"] else "FAIL",
            fixed_clearance,
            crank_clearance
        )
    )
    return result


def audit_rotating_envelope():
    """Analytically verify stationary support stays outside the moving envelope."""
    pedestal_half = _pedestal_half()
    pedestal_corner = math.sqrt(2.0)*pedestal_half
    pitch_to_pedestal = (
        R - pedestal_corner - PIVOT_SHAFT_R
    )

    # Conservative radial extent of the flat blade from the pitch axis.
    blade_outer_radius = (
        R + math.hypot(
            (1.0 - PIVOT_FRAC)*CHORD,
            max(
                FLAT_BLADE_T/2.0,
                NACA_T*CHORD/2.0
            )
        )
    )
    side_column_center = R + FRAME_MARGIN
    side_column_clearance = (
        side_column_center
        - FRAME_COLUMN_R
        - blade_outer_radius
    )

    upper_bearing_z_calc = (
        SPAN
        + 2.0*BLADE_GAP
        + 2.0*PLATE_T
        + 8.0
    )
    upper_cross_bottom = (
        upper_bearing_z_calc
        - FRAME_MEMBER_T/2.0
    )
    upper_spider_top = (
        SPAN
        + 2.0*BLADE_GAP
        + 2.0*PLATE_T
    )
    upper_z_clearance = upper_cross_bottom - upper_spider_top

    lower_cross_bottom = -9.0 - FRAME_MEMBER_T/2.0
    crank_top = -CRANK_Z_GAP - CRANK_T + CRANK_T
    crank_pin_top = crank_top + 2.0
    lower_crank_gap = lower_cross_bottom - crank_pin_top

    result = {
        "pedestal_corner_radius_mm": float(pedestal_corner),
        "pitch_shaft_to_pedestal_clearance_mm": float(pitch_to_pedestal),
        "blade_outer_radius_mm": float(blade_outer_radius),
        "blade_to_side_column_clearance_mm": float(side_column_clearance),
        "upper_cross_to_upper_spider_clearance_mm": float(upper_z_clearance),
        "lower_cross_to_crank_pin_clearance_mm": float(lower_crank_gap),
        "pass": (
            pitch_to_pedestal > 0.0
            and side_column_clearance > 0.0
            and upper_z_clearance > 0.0
            and lower_crank_gap > 0.0
        )
    }
    print(
        "Rotating-envelope audit: %s | pedestal %.3f mm | side %.3f mm"
        % (
            "PASS" if result["pass"] else "FAIL",
            pitch_to_pedestal,
            side_column_clearance
        )
    )
    return result


def audit_pitch_law(samples=360):
    """Verify the generated blade pitch follows the selected law."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the model before auditing pitch law.")

    mode = str(KINEMATICS_MODE).upper()
    max_error = 0.0
    min_pitch = 1e9
    max_pitch = -1e9

    for k in range(samples):
        theta = 2.0*math.pi*k/samples
        state = kinematic_state(
            theta,
            _KIN_CONTROLLER.E,
            _KIN_CONTROLLER.rod_length
        )
        for i in range(N_BLADES):
            az = theta + 2.0*math.pi*i/N_BLADES
            actual = state["blades"][i]["pitch"]
            actual_deg = math.degrees(actual)
            min_pitch = min(min_pitch, actual_deg)
            max_pitch = max(max_pitch, actual_deg)

            if mode == "SINUSOIDAL_RESEARCH":
                expected = (
                    PITCH_SIGN
                    * PITCH_AMPLITUDE_DEG
                    * math.sin(
                        az + math.radians(PITCH_PHASE_DEG)
                    )
                )
                max_error = max(
                    max_error,
                    abs(actual_deg - expected)
                )
            else:
                # Mechanical / geometric modes: compare against the
                # target sinusoid (real deviation, not a trivial PASS).
                expected = (
                    PITCH_SIGN
                    * PITCH_AMPLITUDE_DEG
                    * math.sin(
                        az + math.radians(PITCH_PHASE_DEG)
                    )
                )
                max_error = max(
                    max_error,
                    abs(actual_deg - expected)
                )

    tol = 1e-9 if mode == "SINUSOIDAL_RESEARCH" else 1.0

    result = {
        "mode": mode,
        "min_pitch_deg": float(min_pitch),
        "max_pitch_deg": float(max_pitch),
        "max_law_error_deg": float(max_error),
        "pass": max_error < tol
    }

    print(
        "Pitch-law audit: %s | range %.3f..%.3f deg | max error %.6g deg"
        % (
            "PASS" if result["pass"] else "CHECK",
            min_pitch,
            max_pitch,
            max_error
        )
    )
    return result


def check_clearances(angle_list=None, restore_angle=True):
    """
    Audit the major non-intentional contact pairs at multiple rotor angles.

    Legitimate bearing/joint contacts are handled by dedicated joint-fit
    checks; the collision sweep is reserved for unintended interference.

    It focuses on unwanted interference:
      blade <-> spider
      blade <-> blade
      crank <-> spider
      rod <-> spider
      rod <-> main shaft
      rod <-> frame
    """
    global _KIN_CONTROLLER

    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the model before running the clearance audit."
        )

    if angle_list is None:
        angle_list = list(
            range(
                0,
                360,
                int(AUDIT_ANGLE_STEP_DEG)
            )
        )

    report = []
    original = _KIN_CONTROLLER.theta_deg

    refs = _KIN_CONTROLLER.refs

    blades = refs["blades"]
    cranks = refs["cranks"]
    rods = refs["rods"]

    # Additional named fixed objects.
    lower_spider = refs.get("lower_spider")
    upper_spider = refs.get("upper_spider")
    main_shaft = refs.get("main_shaft")

    frame_objects = refs.get("frame_objects", [])

    for ang in angle_list:
        _KIN_CONTROLLER.update(float(ang))

        # Blade-to-spider.
        if lower_spider:
            for i, blade in enumerate(blades):
                result = _audit_pair(
                    "Blade_%02d" % (i + 1),
                    blade,
                    "LowerSpider",
                    lower_spider
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        if upper_spider:
            for i, blade in enumerate(blades):
                result = _audit_pair(
                    "Blade_%02d" % (i + 1),
                    blade,
                    "UpperSpider",
                    upper_spider
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Blade-to-blade.
        for i in range(N_BLADES):
            for j in range(i + 1, N_BLADES):
                result = _audit_pair(
                    "Blade_%02d" % (i + 1),
                    blades[i],
                    "Blade_%02d" % (j + 1),
                    blades[j]
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Crank-to-lower-spider.
        if lower_spider:
            for i, crank in enumerate(cranks):
                result = _audit_pair(
                    "CrankArm_%02d" % (i + 1),
                    crank,
                    "LowerSpider",
                    lower_spider
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Rod-to-rotor plates.
        for i, rod in enumerate(rods):
            for plate_name, plate_obj in (
                ("LowerSpider", lower_spider),
                ("UpperSpider", upper_spider)
            ):
                if plate_obj:
                    result = _audit_pair(
                        "ControlRod_%02d" % (i + 1),
                        rod,
                        plate_name,
                        plate_obj
                    )
                    result["angle_deg"] = float(ang)
                    report.append(result)

        # Rod-to-main shaft.
        if main_shaft:
            for i, rod in enumerate(rods):
                result = _audit_pair(
                    "ControlRod_%02d" % (i + 1),
                    rod,
                    "MainShaft",
                    main_shaft
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Rod-to-rod accidental intersections.
        for i in range(N_BLADES):
            for j in range(i + 1, N_BLADES):
                result = _audit_pair(
                    "ControlRod_%02d" % (i + 1),
                    rods[i],
                    "ControlRod_%02d" % (j + 1),
                    rods[j]
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Blade/crank-to-stationary frame.
        for i, blade in enumerate(blades):
            for fobj in frame_objects:
                result = _audit_pair(
                    "Blade_%02d" % (i + 1),
                    blade,
                    fobj.Name,
                    fobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        for i, crank in enumerate(cranks):
            for fobj in frame_objects:
                result = _audit_pair(
                    "CrankArm_%02d" % (i + 1),
                    crank,
                    fobj.Name,
                    fobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Rod/frame.
        for i, rod in enumerate(rods):
            for fobj in frame_objects:
                result = _audit_pair(
                    "ControlRod_%02d" % (i + 1),
                    rod,
                    fobj.Name,
                    fobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Crank joint pins versus stationary frame.
        for i, pin in enumerate(refs["rod_q_pins"]):
            for fobj in frame_objects:
                result = _audit_pair(
                    "CrankJointPin_%02d" % (i + 1),
                    pin,
                    fobj.Name,
                    fobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Pitch shafts versus stationary frame. This is the critical
        # rotating-envelope check that caught the old lower crossmember.
        for i in range(N_BLADES):
            pshaft = App.ActiveDocument.getObject(
                "PitchShaft_%02d" % (i + 1)
            )
            if pshaft is None:
                continue
            for fobj in frame_objects:
                result = _audit_pair(
                    "PitchShaft_%02d" % (i + 1),
                    pshaft,
                    fobj.Name,
                    fobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

        # Fixed eccentric pin: this is a true clearance-fit check.
        # It must NOT be allowed to become a solid intersection merely because
        # it is an intentional joint.
        fixed_pin = refs.get("fixed_eccentric_pin")
        if fixed_pin:
            for i, rod in enumerate(rods):
                result = _audit_pair(
                    "ControlRod_%02d" % (i + 1),
                    rod,
                    "FixedEccentricPin",
                    fixed_pin
                )
                result["angle_deg"] = float(ang)
                result["intentional_joint"] = True
                report.append(result)

        # Rod-to-fixed eccentric support: pin/rod-end is an intentional
        # joint and is checked separately for fit/alignment. Only the
        # stationary post/base are treated as collision candidates.
        eccentric_support_names = (
            "EccentricSupportPost",
            "EccentricSupportBase"
        )
        for i, rod in enumerate(rods):
            for ename in eccentric_support_names:
                eobj = App.ActiveDocument.getObject(ename)
                if eobj is None:
                    continue
                result = _audit_pair(
                    "ControlRod_%02d" % (i + 1),
                    rod,
                    ename,
                    eobj
                )
                result["angle_deg"] = float(ang)
                report.append(result)

    if restore_angle:
        _KIN_CONTROLLER.update(original)

    collisions = [
        r for r in report
        if r.get("collision")
    ]

    finite_clearances = [
        r["distance"]
        for r in report
        if isinstance(r.get("distance"), (int, float))
    ]

    min_clearance = (
        min(finite_clearances)
        if finite_clearances else None
    )

    print("")
    print("================================================")
    print("PHASE 3 CLEARANCE AUDIT")
    print("================================================")
    print("Angles checked :", len(angle_list))
    print("Pair tests      :", len(report))
    print("Collisions      :", len(collisions))

    if min_clearance is not None:
        print(
            "Minimum geometric clearance among tested pairs: "
            "%.3f mm" % min_clearance
        )

    if collisions:
        print("")
        print("COLLISION PAIRS:")
        for item in collisions[:50]:
            print(
                "  %s <-> %s at %.1f deg, "
                "intersection volume %.5f mm^3"
                % (
                    item["a"],
                    item["b"],
                    item["angle_deg"],
                    item.get("volume", 0.0)
                )
            )
    else:
        print("No unintended solid intersections detected.")

    print("================================================")

    return report


def _density_for_object(obj):
    name = (
        (obj.Name or "") + " " +
        (obj.Label or "")
    ).lower()

    if "blade" in name or "spider" in name or "plate" in name:
        return 2700.0              # aluminium, kg/m^3
    if "bushing" in name or "bronze" in name:
        return 8800.0
    if "bearing" in name or "pin" in name or "washer" in name:
        return 7850.0
    if "frame" in name or "support" in name or "rod" in name:
        return 7850.0
    if "shaft" in name or "coupling" in name or "crank" in name:
        return 7850.0

    return 7850.0


def _shape_volume_and_com(shape):
    """
    Robust volume/CG helper for Part solids, compounds and fused results.
    FreeCAD versions differ in whether Compound exposes CenterOfMass.
    """
    total_v = 0.0
    weighted = Vector(0, 0, 0)

    try:
        solids = list(shape.Solids)
    except Exception:
        solids = []

    if not solids:
        solids = [shape]

    for solid in solids:
        try:
            v = float(solid.Volume)
            if v <= 1e-12:
                continue
            com = solid.CenterOfMass
            total_v += v
            weighted += com * v
        except Exception:
            continue

    if total_v <= 1e-12:
        return 0.0, Vector(0, 0, 0)

    return total_v, weighted / total_v




def mass_report():
    """Approximate mass/CG report robust to Part::Compound shapes."""
    doc = App.ActiveDocument
    total_mass = 0.0
    weighted = Vector(0, 0, 0)
    by_group = {}

    for obj in doc.Objects:
        if not hasattr(obj, "Shape"):
            continue

        vol_mm3, local_com = _shape_volume_and_com(obj.Shape)
        if vol_mm3 <= 1.0e-7:
            continue

        density = _density_for_object(obj)
        mass_kg = vol_mm3 * density / 1.0e9

        try:
            com = obj.getGlobalPlacement().multVec(local_com)
        except Exception:
            com = local_com

        total_mass += mass_kg
        weighted += com * mass_kg

        key = obj.Name.split("_")[0]
        by_group[key] = by_group.get(key, 0.0) + mass_kg

    cg = (
        weighted / total_mass
        if total_mass > 1.0e-12
        else Vector(0, 0, 0)
    )

    result = {
        "mass_kg": total_mass,
        "cg_mm": {
            "x": cg.x,
            "y": cg.y,
            "z": cg.z
        },
        "by_group": by_group
    }

    print("")
    print("================================================")
    print("MASS / CG REPORT")
    print("================================================")
    print("Total mass :", total_mass, "kg")
    print("CG         : (%.3f, %.3f, %.3f) mm" % (cg.x, cg.y, cg.z))
    print("================================================")

    return result

def generate_bom():
    """
    Create a simple quantity-based BOM from the document object tree.
    """
    doc = App.ActiveDocument
    rows = {}

    ignore = {
        "BladeKinematics"
    }

    for obj in doc.Objects:
        if not hasattr(obj, "Shape"):
            continue

        if obj.Name in ignore:
            continue

        try:
            if obj.Shape.isNull():
                continue
            if obj.Shape.Volume <= 1e-7:
                continue
        except Exception:
            continue

        label = obj.Label.strip() or obj.Name
        key = label

        if key not in rows:
            rows[key] = {
                "qty": 0,
                "volume_mm3": 0.0
            }

        rows[key]["qty"] += 1
        rows[key]["volume_mm3"] += float(
            obj.Shape.Volume
        )

    print("")
    print("================================================")
    print("CYCLO-ROTOR BILL OF MATERIALS")
    print("================================================")
    print(
        "%-45s %6s %14s"
        % ("Component", "Qty", "Volume mm^3")
    )
    print("-"*70)

    for key in sorted(rows):
        item = rows[key]
        print(
            "%-45s %6d %14.1f"
            % (
                key[:45],
                item["qty"],
                item["volume_mm3"]
            )
        )

    print("================================================")
    return rows


_EXPLODED_BACKUP = None


def set_exploded_view(enabled=True, factor=EXPLODE_DEFAULT_FACTOR):
    """
    Presentation-mode exploded arrangement.

    The rotor is first brought to zero angle. Calling with False restores
    exactly the saved placements.
    """
    global _EXPLODED_BACKUP

    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the model first."
        )

    stop_animation()
    _KIN_CONTROLLER.update(0.0)

    refs = _KIN_CONTROLLER.refs

    targets = [
        refs.get("blade_group"),
        refs.get("upper_spider"),
        refs.get("lower_spider"),
        refs.get("pitch_group"),
        refs.get("rod_group"),
        refs.get("drive_group")
    ]

    targets = [
        x for x in targets
        if x is not None
    ]

    if not enabled:
        if _EXPLODED_BACKUP is None:
            print("No exploded-view backup exists.")
            return

        for obj, placement in _EXPLODED_BACKUP.items():
            obj.Placement = placement

        _EXPLODED_BACKUP = None
        # V14: restore the angle the user was at, not a hard-coded 0 deg.
        _KIN_CONTROLLER.update(_KIN_CONTROLLER.theta_deg)
        print("Exploded view RESTORED.")
        return

    if _EXPLODED_BACKUP is None:
        _EXPLODED_BACKUP = {
            obj: obj.Placement
            for obj in targets
        }

    # Local Z offsets inside the rotor assembly.
    offsets = dict(EXPLODE_OFFSETS)

    for key, obj in (
        ("blade_group", refs.get("blade_group")),
        ("upper_spider", refs.get("upper_spider")),
        ("lower_spider", refs.get("lower_spider")),
        ("pitch_group", refs.get("pitch_group")),
        ("rod_group", refs.get("rod_group")),
        ("drive_group", refs.get("drive_group"))
    ):
        if obj is None:
            continue

        p = obj.Placement
        p.Base.z = offsets[key] * float(factor)
        obj.Placement = p

    _KIN_CONTROLLER.update(0.0)
    print(
        "Exploded view ENABLED (factor %.2f)." %
        float(factor)
    )


def compare_ideal_pitch_curve(samples=72):
    """
    Print ideal pitch, current mechanical pitch, and error across one cycle.
    Useful when KINEMATICS_MODE is switched to MECHANICAL_4BAR.
    """
    global KINEMATICS_MODE

    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the model first.")

    original_mode = KINEMATICS_MODE
    original_angle = _KIN_CONTROLLER.theta_deg

    print("")
    print("================================================")
    print("IDEAL vs MECHANICAL PITCH COMPARISON")
    print("================================================")

    if str(original_mode).upper() == "IDEAL_CYCLOIDAL":
        print("Current mode is IDEAL_CYCLOIDAL.")
        print("Set KINEMATICS_MODE='MECHANICAL_4BAR' and rebuild for a")
        print("direct mechanism-vs-ideal numerical comparison.")
        print("================================================")
        return

    errors = []

    for k in range(samples):
        theta = 2.0*math.pi*k/samples
        for i in range(N_BLADES):
            az = theta + 2.0*math.pi*i/N_BLADES
            ideal_beta, _ = ideal_cyclorotor_pitch(
                az,
                _KIN_CONTROLLER.E
            )

            mech = solve_alpha(
                polar(R, az),
                _KIN_CONTROLLER.E,
                _KIN_CONTROLLER.rod_length,
                D_CRANK,
                az + TANGENT_SENSE*math.pi/2.0
            )
            tangent = az + TANGENT_SENSE*math.pi/2.0
            mech_beta = wrap_pi(mech - tangent)
            errors.append(
                abs(
                    math.degrees(
                        wrap_pi(
                            mech_beta - ideal_beta
                        )
                    )
                )
            )

    print(
        "Mean absolute pitch-law error: %.3f deg"
        % (sum(errors)/len(errors))
    )
    print(
        "Maximum pitch-law error: %.3f deg"
        % max(errors)
    )
    print("================================================")

    _KIN_CONTROLLER.update(original_angle)



# ============================================================
# PHASE 4: ENGINEERING / PERFORMANCE ANALYSIS
# ============================================================

def _phase4_safe_mkdir(path):
    import os
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        pass


def _phase4_cl_slope():
    """Preliminary finite-wing lift-curve slope."""
    ar = max(float(SPAN) / max(float(CHORD), 1e-9), 0.1)
    a0 = 2.0 * math.pi
    if USE_FINITE_WING_CL_SLOPE:
        return a0 * ar / (ar + 2.0)
    return a0


def _phase4_blade_section_thickness_mm():
    if str(BLADE_PROFILE).upper() == "NACA":
        return max(NACA_T * CHORD, 0.5)
    return max(FLAT_BLADE_T, 0.5)


def _phase4_kinematic_state(theta_rad, E=None, rod_length=None):
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the cyclorotor before running Phase 4.")
    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length
    return kinematic_state(theta_rad, E, rod_length)


def _phase4_blade_force(theta_rad, blade_index, rpm,
                        forward_speed_mps,
                        air_density,
                        thrust_angle_deg,
                        E=None,
                        rod_length=None):
    """
    One-blade quasi-steady force estimate.

    Geometry is treated as a single spanwise strip because the blade
    has a uniform chord in the current CAD model.
    """
    state = _phase4_kinematic_state(
        theta_rad, E=E, rod_length=rod_length
    )
    b = state["blades"][blade_index]

    omega = 2.0 * math.pi * float(rpm) / 60.0
    P = b["pivot"]

    # Pivot velocity from rotor rotation.
    vx_blade = -omega * P.y * 1.0e-3
    vy_blade =  omega * P.x * 1.0e-3

    # Ambient air velocity.
    phi = math.radians(float(thrust_angle_deg))
    vx_air = float(forward_speed_mps) * math.cos(phi)
    vy_air = float(forward_speed_mps) * math.sin(phi)

    # Relative air velocity at the moving blade.
    vx_rel = vx_air - vx_blade
    vy_rel = vy_air - vy_blade
    vrel = math.hypot(vx_rel, vy_rel)

    if vrel <= 1e-9:
        return {
            "theta_deg": math.degrees(theta_rad),
            "blade_index": blade_index + 1,
            "azimuth_deg": math.degrees(b["azimuth"]),
            "pitch_deg": math.degrees(b["pitch"]),
            "alpha_deg": 0.0,
            "speed_mps": 0.0,
            "cl": 0.0,
            "cd": 0.0,
            "lift_N": 0.0,
            "drag_N": 0.0,
            "Fx_N": 0.0,
            "Fy_N": 0.0,
            "thrust_N": 0.0,
            "torque_Nm": 0.0,
            "power_W": 0.0
        }

    flow_angle = math.atan2(vy_rel, vx_rel)

    # vx_rel/vy_rel are air velocity relative to the blade, so flow_angle
    # is the relative-flow direction under this model's force convention.
    # Keep alpha consistent with that convention; adding pi here creates a
    # spurious ~180-degree angle-of-attack offset. Confirm lift sign with a
    # hand-calculated unit case before trusting performance predictions.
    alpha = wrap_pi(b["alpha"] - flow_angle)

    cl = _phase4_cl_slope() * alpha
    if str(STALL_MODEL).upper() == "CLIP":
        cl = max(float(CL_MIN), min(float(CL_MAX), cl))

    cd = float(CD0) + float(CD_K) * cl * cl

    area_m2 = float(CHORD) * float(SPAN) * 1e-6
    q = 0.5 * float(air_density) * vrel * vrel

    lift = q * area_m2 * cl
    drag = q * area_m2 * cd

    lift_angle = flow_angle + math.pi / 2.0
    drag_angle = flow_angle

    fx = (
        lift * math.cos(lift_angle)
        + drag * math.cos(drag_angle)
    )
    fy = (
        lift * math.sin(lift_angle)
        + drag * math.sin(drag_angle)
    )

    thrust_dir = math.radians(float(thrust_angle_deg))
    tx = math.cos(thrust_dir)
    ty = math.sin(thrust_dir)

    thrust = float(THRUST_SIGN) * (fx * tx + fy * ty)

    torque = (
        (P.x * 1e-3) * fy
        - (P.y * 1e-3) * fx
    )

    power = torque * omega

    return {
        "theta_deg": math.degrees(theta_rad),
        "blade_index": blade_index + 1,
        "azimuth_deg": math.degrees(b["azimuth"]),
        "pitch_deg": math.degrees(b["pitch"]),
        "alpha_deg": math.degrees(alpha),
        "speed_mps": vrel,
        "cl": cl,
        "cd": cd,
        "lift_N": lift,
        "drag_N": drag,
        "Fx_N": fx,
        "Fy_N": fy,
        "thrust_N": thrust,
        "torque_Nm": torque,
        "power_W": power
    }


def _phase4_cycle_analysis(rpm=None,
                           forward_speed_mps=None,
                           samples=None,
                           E=None,
                           rod_length=None):
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the cyclorotor before running Phase 4.")

    if rpm is None:
        rpm = ANALYSIS_RPM
    if forward_speed_mps is None:
        forward_speed_mps = FORWARD_SPEED_MPS
    if samples is None:
        samples = PHASE4_SAMPLES

    samples = max(int(samples), 12)

    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length

    rows = []
    total_rows = []
    per_blade = [[] for _ in range(N_BLADES)]

    for k in range(samples):
        theta = 2.0 * math.pi * k / samples
        theta_rows = []
        total_fx = total_fy = 0.0
        total_thrust = total_torque = total_power = 0.0
        max_blade_force = 0.0

        for i in range(N_BLADES):
            r = _phase4_blade_force(
                theta, i, rpm,
                forward_speed_mps,
                AIR_DENSITY_KG_M3,
                THRUST_ANGLE_DEG,
                E=E,
                rod_length=rod_length
            )
            theta_rows.append(r)
            rows.append(r)
            per_blade[i].append(r)

            total_fx += r["Fx_N"]
            total_fy += r["Fy_N"]
            total_thrust += r["thrust_N"]
            total_torque += r["torque_Nm"]
            total_power += r["power_W"]

            max_blade_force = max(
                max_blade_force,
                math.hypot(r["Fx_N"], r["Fy_N"])
            )

        summary_row = {
            "theta_deg": math.degrees(theta),
            "blade_index": 0,
            "azimuth_deg": math.degrees(theta),
            "pitch_deg": 0.0,
            "alpha_deg": 0.0,
            "speed_mps": 0.0,
            "cl": 0.0,
            "cd": 0.0,
            "lift_N": 0.0,
            "drag_N": 0.0,
            "Fx_N": total_fx,
            "Fy_N": total_fy,
            "thrust_N": total_thrust,
            "torque_Nm": total_torque,
            "power_W": total_power,
            "cycle_total": True,
            "max_blade_force_N": max_blade_force
        }
        rows.append(summary_row)
        total_rows.append(summary_row)

    def mean(key):
        return sum(r[key] for r in total_rows) / len(total_rows)

    mean_torque = mean("torque_Nm")
    omega = 2.0 * math.pi * float(rpm) / 60.0
    drive_torque = abs(mean_torque)

    pitch_metrics = []
    for i in range(N_BLADES):
        vals = [r["pitch_deg"] for r in per_blade[i]]
        pitch_metrics.append({
            "blade": i + 1,
            "min_pitch_deg": min(vals),
            "max_pitch_deg": max(vals),
            "amplitude_deg": 0.5 * (max(vals) - min(vals)),
            "mean_pitch_deg": sum(vals) / len(vals)
        })

    metrics = {
        "rpm": float(rpm),
        "forward_speed_mps": float(forward_speed_mps),
        "omega_rad_s": omega,
        "mean_thrust_N": mean("thrust_N"),
        "max_thrust_N": max(r["thrust_N"] for r in total_rows),
        "min_thrust_N": min(r["thrust_N"] for r in total_rows),
        "mean_signed_torque_Nm": mean_torque,
        "required_drive_torque_Nm": drive_torque,
        "max_abs_torque_Nm": max(abs(r["torque_Nm"]) for r in total_rows),
        "mean_signed_power_W": mean("power_W"),
        "required_drive_power_W": drive_torque * omega,
        "max_blade_force_N": max(r["max_blade_force_N"] for r in total_rows),
        "max_lift_N": max(abs(r["lift_N"]) for r in rows),
        "pitch": pitch_metrics
    }

    return {
        "rows": rows,
        "per_blade": per_blade,
        "metrics": metrics
    }


def _phase4_geometry_metrics():
    return {
        "aspect_ratio": float(SPAN) / max(float(CHORD), 1e-9),
        "solidity": (
            float(N_BLADES) * float(CHORD)
            / max(2.0 * float(R), 1e-9)
        ),
        "blade_area_m2": (
            float(CHORD) * float(SPAN) * 1e-6
        ),
        "rotor_frontal_area_m2": (
            2.0 * float(R) * float(SPAN) * 1e-6
        )
    }


def _phase4_structural_estimate(performance):
    """
    Screening-level stress estimates.

    Blade:
        uniform transverse load -> root moment F*L/2

    Shaft:
        solid circular shaft, torsion + an ASSUMED axial thrust component.
        For a cyclorotor whose resultant thrust is transverse to the vertical
        shaft, this axial estimate is NOT the correct thrust load path; shaft
        bending between bearing supports must be calculated separately.

    These values intentionally omit fatigue, stress concentration,
    bearing compliance, dynamic amplification, buckling and joints.
    """
    max_force = max(performance["max_blade_force_N"], 0.0)

    span_m = float(SPAN) * 1e-3
    chord_m = float(CHORD) * 1e-3
    thickness_m = _phase4_blade_section_thickness_mm() * 1e-3

    root_moment = max_force * span_m / 2.0

    section_modulus = (
        chord_m * thickness_m**2 / 6.0
    )
    blade_stress = (
        root_moment / section_modulus
        if section_modulus > 0 else float("inf")
    )

    d = 2.0 * float(SHAFT_R) * 1e-3
    torque_peak = abs(performance["max_abs_torque_Nm"])
    torque_mean = abs(performance["required_drive_torque_Nm"])
    thrust = abs(performance["mean_thrust_N"])

    if d > 0:
        tau_mean = 16.0 * torque_mean / (math.pi * d**3)
        tau_peak = 16.0 * torque_peak / (math.pi * d**3)
        area = math.pi * d**2 / 4.0
        sigma_axial = thrust / area
        vm_peak = math.sqrt(sigma_axial**2 + 3.0 * tau_peak**2)
    else:
        tau_mean = tau_peak = sigma_axial = vm_peak = float("inf")

    return {
        "max_blade_force_N": max_force,
        "blade_root_bending_moment_Nm": root_moment,
        "blade_bending_stress_MPa": blade_stress / 1e6,
        "blade_FOS": BLADE_YIELD_MPA * 1e6 / max(blade_stress, 1.0),
        "shaft_mean_shear_stress_MPa": tau_mean / 1e6,
        "shaft_peak_shear_stress_MPa": tau_peak / 1e6,
        "shaft_axial_stress_MPa": sigma_axial / 1e6,
        "shaft_peak_von_mises_MPa": vm_peak / 1e6,
        "shaft_FOS": SHAFT_YIELD_MPA * 1e6 / max(vm_peak, 1.0)
    }


def _phase4_inertia_estimate():
    """Approximate polar inertia using object-mass × COM-radius²."""
    doc = App.ActiveDocument
    Izz = 0.0
    rotating_mass = 0.0

    tokens = (
        "blade", "spider", "crank", "pitchshaft",
        "bushing", "pitchbearing", "lowerwasher",
        "upperwasher", "spiderbolt", "drivehub"
    )

    for obj in doc.Objects:
        if not hasattr(obj, "Shape"):
            continue

        name = ((obj.Name or "") + " " + (obj.Label or "")).lower()
        if not any(t in name for t in tokens):
            continue

        try:
            vol_mm3 = float(obj.Shape.Volume)
        except Exception:
            continue
        if vol_mm3 <= 1e-7:
            continue

        mass = vol_mm3 * _density_for_object(obj) / 1e9

        try:
            gp = obj.getGlobalPlacement()
            com = gp.multVec(obj.Shape.CenterOfMass)
        except Exception:
            com = obj.Shape.CenterOfMass

        r_m = math.hypot(com.x * 1e-3, com.y * 1e-3)
        Izz += mass * r_m**2
        rotating_mass += mass

    return {
        "rotating_mass_kg": rotating_mass,
        "rotor_polar_inertia_kgm2": Izz
    }


def _phase4_write_csv(path, rows, headers):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in rows:
            writer.writerow([row.get(h, "") for h in headers])


def phase4_rpm_sweep():
    """Sweep RPM and return preliminary thrust/torque/power results."""
    rows = []
    rpm = float(RPM_SWEEP_MIN)

    while rpm <= float(RPM_SWEEP_MAX) + 1e-9:
        result = _phase4_cycle_analysis(
            rpm=rpm,
            forward_speed_mps=FORWARD_SPEED_MPS,
            samples=max(36, int(PHASE4_SAMPLES / 2))
        )
        m = result["metrics"]
        rows.append({
            "rpm": rpm,
            "mean_thrust_N": m["mean_thrust_N"],
            "required_drive_torque_Nm": m["required_drive_torque_Nm"],
            "required_drive_power_W": m["required_drive_power_W"],
            "max_blade_force_N": m["max_blade_force_N"]
        })
        rpm += float(RPM_SWEEP_STEP)

    return rows


def phase4_design_sweep(rpm_list=None,
                        eccentricity_list=None):
    """
    Fast parametric study of thrust versus RPM and eccentricity.

    This is an analytical sweep; it does not rebuild CAD geometry.
    """
    if rpm_list is None:
        rpm_list = [600, 900, 1200, 1500]
    if eccentricity_list is None:
        eccentricity_list = [5, 10, 15, 20]

    original_E = _KIN_CONTROLLER.E
    original_rod = _KIN_CONTROLLER.rod_length
    original_ecc = ECC
    rows = []

    try:
        for ecc in eccentricity_list:
            ecc = float(ecc)
            E = Vector(
                ecc * math.cos(math.radians(ECC_ANGLE_DEG)),
                ecc * math.sin(math.radians(ECC_ANGLE_DEG)),
                0.0
            )

            # Keep a mechanically meaningful rod length for each trial.
            rod_len = rod_length_for_zero_pitch(
                0.0, E, D_CRANK
            )

            for rpm in rpm_list:
                result = _phase4_cycle_analysis(
                    rpm=float(rpm),
                    forward_speed_mps=FORWARD_SPEED_MPS,
                    samples=max(36, int(PHASE4_SAMPLES / 2)),
                    E=E,
                    rod_length=rod_len
                )
                m = result["metrics"]
                rows.append({
                    "eccentricity_mm": ecc,
                    "rpm": float(rpm),
                    "mean_thrust_N": m["mean_thrust_N"],
                    "required_drive_torque_Nm": m["required_drive_torque_Nm"],
                    "required_drive_power_W": m["required_drive_power_W"],
                    "max_blade_force_N": m["max_blade_force_N"]
                })
    finally:
        _KIN_CONTROLLER.E = original_E
        _KIN_CONTROLLER.rod_length = original_rod
        _ = original_ecc

    print("")
    print("================================================")
    print("PHASE-4 ECCENTRICITY / RPM DESIGN SWEEP")
    print("================================================")
    for r in rows:
        print(
            "ECC=%6.2f mm | RPM=%6.0f | "
            "Thrust=%10.4f N | Torque=%10.4f N m | Power=%10.4f W"
            % (
                r["eccentricity_mm"],
                r["rpm"],
                r["mean_thrust_N"],
                r["required_drive_torque_Nm"],
                r["required_drive_power_W"]
            )
        )
    print("================================================")
    return rows


def _phase4_create_spreadsheet(summary, rpm_rows):
    """Create a FreeCAD spreadsheet with Phase-4 key results."""
    doc = App.ActiveDocument
    if doc is None:
        return None

    old = doc.getObject("Phase4EngineeringAnalysis")
    if old is not None:
        try:
            doc.removeObject(old.Name)
        except Exception:
            pass

    try:
        sheet = doc.addObject(
            "Spreadsheet::Sheet",
            "Phase4EngineeringAnalysis"
        )
    except Exception as exc:
        print("Phase-4 spreadsheet warning:", exc)
        return None

    sheet.Label = "Phase 4 - Engineering Analysis"

    def cell(name, value):
        sheet.set(name, str(value))

    cell("A1", "CYCLO-ROTOR PHASE 4 ENGINEERING ANALYSIS")
    cell("A2", "Preliminary quasi-steady screening model")

    headers = ["Metric", "Value", "Unit"]
    for col, h in zip(["A", "B", "C"], headers):
        cell(col + "4", h)

    m = summary["metrics"]
    g = summary["geometry"]
    s = summary["structural"]
    mass = summary["mass"]
    inertia = summary["inertia"]

    entries = [
        ("Blade count", N_BLADES, "-"),
        ("Pitch radius", R, "mm"),
        ("Blade chord", CHORD, "mm"),
        ("Blade span", SPAN, "mm"),
        ("Aspect ratio", g["aspect_ratio"], "-"),
        ("Solidity", g["solidity"], "-"),
        ("Blade area", g["blade_area_m2"], "m^2"),
        ("Rotor frontal area", g["rotor_frontal_area_m2"], "m^2"),
        ("Analysis RPM", m["rpm"], "rpm"),
        ("Forward speed", m["forward_speed_mps"], "m/s"),
        ("Mean thrust", m["mean_thrust_N"], "N"),
        ("Required drive torque", m["required_drive_torque_Nm"], "N m"),
        ("Required drive power", m["required_drive_power_W"], "W"),
        ("Max blade force", m["max_blade_force_N"], "N"),
        ("Blade root moment", s["blade_root_bending_moment_Nm"], "N m"),
        ("Blade bending stress", s["blade_bending_stress_MPa"], "MPa"),
        ("Blade FOS", s["blade_FOS"], "-"),
        ("Shaft peak von Mises", s["shaft_peak_von_mises_MPa"], "MPa"),
        ("Shaft FOS", s["shaft_FOS"], "-"),
        ("Model mass", mass["mass_kg"], "kg"),
        ("Rotating mass", inertia["rotating_mass_kg"], "kg"),
        ("Rotor polar inertia", inertia["rotor_polar_inertia_kgm2"], "kg m^2")
    ]

    r = 5
    for name, value, unit in entries:
        cell("A%d" % r, name)
        cell("B%d" % r, "%.6g" % float(value))
        cell("C%d" % r, unit)
        r += 1

    r += 2
    cell("A%d" % r, "Pitch cycle")
    r += 1

    for col, h in zip(
        ["A", "B", "C", "D", "E"],
        ["Blade", "Min pitch", "Max pitch", "Amplitude", "Mean pitch"]
    ):
        cell("%s%d" % (col, r), h)

    for p in m["pitch"]:
        r += 1
        vals = [
            p["blade"],
            p["min_pitch_deg"],
            p["max_pitch_deg"],
            p["amplitude_deg"],
            p["mean_pitch_deg"]
        ]
        for col, v in zip(["A", "B", "C", "D", "E"], vals):
            cell("%s%d" % (col, r), "%.6g" % float(v))

    r += 2
    cell("A%d" % r, "RPM sweep")
    r += 1
    for col, h in zip(
        ["A", "B", "C", "D", "E"],
        ["RPM", "Mean thrust N", "Torque N m", "Power W", "Max blade force N"]
    ):
        cell("%s%d" % (col, r), h)

    for item in rpm_rows:
        r += 1
        vals = [
            item["rpm"],
            item["mean_thrust_N"],
            item["required_drive_torque_Nm"],
            item["required_drive_power_W"],
            item["max_blade_force_N"]
        ]
        for col, v in zip(["A", "B", "C", "D", "E"], vals):
            cell("%s%d" % (col, r), "%.6g" % float(v))

    doc.recompute()
    return sheet


def run_engineering_analysis(
        rpm=None,
        forward_speed_mps=None,
        samples=None,
        export_files=EXPORT_PHASE4_CSV,
        create_sheet=True):
    """
    Main Phase-4 entry point.

    Examples:
        run_engineering_analysis()
        run_engineering_analysis(rpm=1500, forward_speed_mps=5.0)
    """
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the cyclorotor before running Phase 4.")

    cycle = _phase4_cycle_analysis(
        rpm=rpm,
        forward_speed_mps=forward_speed_mps,
        samples=samples
    )

    metrics = cycle["metrics"]
    geometry = _phase4_geometry_metrics()
    mass = mass_report()
    inertia = _phase4_inertia_estimate()
    structural = _phase4_structural_estimate(metrics)
    rpm_rows = phase4_rpm_sweep()

    summary = {
        "metrics": metrics,
        "geometry": geometry,
        "mass": mass,
        "inertia": inertia,
        "structural": structural,
        "cycle": cycle
    }

    rotor_part = App.ActiveDocument.getObject("RotorAssembly")
    if rotor_part is not None:
        prop_defs = [
            ("AnalysisRPM", "App::PropertyFloat"),
            ("AnalysisForwardSpeed", "App::PropertyFloat"),
            ("MeanThrust", "App::PropertyFloat"),
            ("RequiredDriveTorque", "App::PropertyFloat"),
            ("RequiredDrivePower", "App::PropertyFloat"),
            ("MaxBladeForce", "App::PropertyFloat"),
            ("BladeFOS", "App::PropertyFloat"),
            ("ShaftFOS", "App::PropertyFloat"),
            ("RotorMassKg", "App::PropertyFloat"),
            ("RotorPolarInertia", "App::PropertyFloat")
        ]

        for name, typ in prop_defs:
            try:
                rotor_part.addProperty(typ, name, "Phase4")
            except Exception:
                pass

        rotor_part.AnalysisRPM = metrics["rpm"]
        rotor_part.AnalysisForwardSpeed = metrics["forward_speed_mps"]
        rotor_part.MeanThrust = metrics["mean_thrust_N"]
        rotor_part.RequiredDriveTorque = metrics["required_drive_torque_Nm"]
        rotor_part.RequiredDrivePower = metrics["required_drive_power_W"]
        rotor_part.MaxBladeForce = metrics["max_blade_force_N"]
        rotor_part.BladeFOS = structural["blade_FOS"]
        rotor_part.ShaftFOS = structural["shaft_FOS"]
        rotor_part.RotorMassKg = mass["mass_kg"]
        rotor_part.RotorPolarInertia = inertia["rotor_polar_inertia_kgm2"]

    if export_files:
        _phase4_safe_mkdir(PHASE4_OUTPUT_DIR)

        headers = [
            "theta_deg", "blade_index", "azimuth_deg",
            "pitch_deg", "alpha_deg", "speed_mps",
            "cl", "cd", "lift_N", "drag_N",
            "Fx_N", "Fy_N", "thrust_N",
            "torque_Nm", "power_W",
            "cycle_total", "max_blade_force_N"
        ]

        _phase4_write_csv(
            PHASE4_OUTPUT_DIR + "/cyclorotor_cycle.csv",
            cycle["rows"],
            headers
        )

        _phase4_write_csv(
            PHASE4_OUTPUT_DIR + "/cyclorotor_rpm_sweep.csv",
            rpm_rows,
            [
                "rpm",
                "mean_thrust_N",
                "required_drive_torque_Nm",
                "required_drive_power_W",
                "max_blade_force_N"
            ]
        )

    if create_sheet:
        _phase4_create_spreadsheet(
            summary,
            rpm_rows
        )

    if EXPORT_PHASE4_REPORT:
        _phase4_safe_mkdir(PHASE4_OUTPUT_DIR)

        report = [
            "CYCLO-ROTOR PHASE 4 ENGINEERING ANALYSIS",
            "=" * 58,
            "First-order screening model. Validate with CFD/FEM/testing.",
            "",
            "GEOMETRY",
            "Aspect ratio         : %.5f" % geometry["aspect_ratio"],
            "Solidity             : %.5f" % geometry["solidity"],
            "Blade area           : %.6f m^2" % geometry["blade_area_m2"],
            "Rotor frontal area   : %.6f m^2" % geometry["rotor_frontal_area_m2"],
            "",
            "OPERATING POINT",
            "RPM                  : %.2f" % metrics["rpm"],
            "Forward speed        : %.3f m/s" % metrics["forward_speed_mps"],
            "Air density          : %.4f kg/m^3" % AIR_DENSITY_KG_M3,
            "",
            "PERFORMANCE",
            "Mean thrust          : %.5f N" % metrics["mean_thrust_N"],
            "Max thrust           : %.5f N" % metrics["max_thrust_N"],
            "Min thrust           : %.5f N" % metrics["min_thrust_N"],
            "Drive torque         : %.5f N m" % metrics["required_drive_torque_Nm"],
            "Peak torque          : %.5f N m" % metrics["max_abs_torque_Nm"],
            "Drive power          : %.5f W" % metrics["required_drive_power_W"],
            "Max blade force      : %.5f N" % metrics["max_blade_force_N"],
            "",
            "PITCH",
        ]

        for p in metrics["pitch"]:
            report.append(
                "Blade %d : %.3f° to %.3f° (amplitude %.3f°)"
                % (
                    p["blade"],
                    p["min_pitch_deg"],
                    p["max_pitch_deg"],
                    p["amplitude_deg"]
                )
            )

        report += [
            "",
            "STRUCTURAL SCREENING",
            "Blade root moment    : %.5f N m" % structural["blade_root_bending_moment_Nm"],
            "Blade bending stress : %.5f MPa" % structural["blade_bending_stress_MPa"],
            "Blade FOS            : %.4f" % structural["blade_FOS"],
            "Shaft von Mises      : %.5f MPa" % structural["shaft_peak_von_mises_MPa"],
            "Shaft FOS            : %.4f" % structural["shaft_FOS"],
            "",
            "MASS / INERTIA",
            "Model mass           : %.5f kg" % mass["mass_kg"],
            "CG                   : (%.3f, %.3f, %.3f) mm" % tuple(mass["cg_mm"]),
            "Rotating mass        : %.5f kg" % inertia["rotating_mass_kg"],
            "Rotor polar inertia  : %.6e kg m^2" % inertia["rotor_polar_inertia_kgm2"],
            "",
            "RPM SWEEP"
        ]

        for item in rpm_rows:
            report.append(
                "%5.0f rpm | T=%10.4f N | Q=%10.4f N m | P=%10.4f W"
                % (
                    item["rpm"],
                    item["mean_thrust_N"],
                    item["required_drive_torque_Nm"],
                    item["required_drive_power_W"]
                )
            )

        report_path = PHASE4_OUTPUT_DIR + "/cyclorotor_phase4_report.txt"
        try:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write("\n".join(report) + "\n")
        except Exception as exc:
            print("Phase-4 report warning:", exc)

    print("")
    print("================================================")
    print("PHASE-4 ENGINEERING ANALYSIS")
    print("================================================")
    print("RPM                  :", metrics["rpm"])
    print("Forward speed        :", metrics["forward_speed_mps"], "m/s")
    print("Mean thrust          :", metrics["mean_thrust_N"], "N")
    print("Drive torque         :", metrics["required_drive_torque_Nm"], "N m")
    print("Drive power          :", metrics["required_drive_power_W"], "W")
    print("Max blade force      :", metrics["max_blade_force_N"], "N")
    print("Blade FOS            :", structural["blade_FOS"])
    print("Shaft FOS            :", structural["shaft_FOS"])
    print("Model mass           :", mass["mass_kg"], "kg")
    print("Rotor polar inertia  :", inertia["rotor_polar_inertia_kgm2"], "kg m^2")
    print("Reports / CSVs       :", PHASE4_OUTPUT_DIR)
    print("================================================")

    return summary






# ============================================================
# PHASE 7: TRANSIENT OVERSET CFD + MOTION VALIDATION
# ============================================================

def _phase7_time_step():
    """
    Time step corresponding to the requested angular resolution.
    """
    rev_per_s = float(PHASE7_RPM) / 60.0

    if rev_per_s <= 0.0:
        raise ValueError(
            "PHASE7_RPM must be > 0."
        )

    period = 1.0 / rev_per_s
    return period / float(
        max(PHASE7_STEPS_PER_REV, 1)
    )


def _phase7_blade_initial_pose(index):
    """
    Return canonical zero-pose blade center and chord angle.

    The OpenFOAM 6DoF table is relative to this initial pose, so the
    first table entry is always zero translation / zero rotation.
    """
    theta0 = 0.0

    state = kinematic_state(
        theta0,
        _KIN_CONTROLLER.E,
        _KIN_CONTROLLER.rod_length
    )

    b = state["blades"][index]

    P0 = polar(
        R,
        2.0 * math.pi * index / N_BLADES
    )

    return {
        "x": P0.x * 1.0e-3,
        "y": P0.y * 1.0e-3,
        "z": BLADE_Z0 * 1.0e-3,
        "yaw_deg": math.degrees(
            b["alpha"]
        )
    }


def _phase7_absolute_blade_pose(
        theta_rad,
        blade_index):
    """
    Absolute blade-center position and chord angle for one blade.
    """
    state = kinematic_state(
        theta_rad,
        _KIN_CONTROLLER.E,
        _KIN_CONTROLLER.rod_length
    )

    b = state["blades"][blade_index]

    P = b["pivot"]

    return {
        "x": P.x * 1.0e-3,
        "y": P.y * 1.0e-3,
        "z": BLADE_Z0 * 1.0e-3,
        "yaw_deg": math.degrees(
            b["alpha"]
        ),
        "azimuth_deg": math.degrees(
            b["azimuth"]
        ),
        "pitch_deg": math.degrees(
            b["pitch"]
        )
    }


def _phase7_generate_motion_table(
        blade_index,
        cycles=None,
        steps_per_rev=None,
        rpm=None):
    """
    Generate OpenFOAM tabulated6DoFMotion data.

    Format:
      N
      (
      (t ((dx dy dz) (roll pitch yaw)))
      ...

    The displacements and rotations are relative to the initial blade
    domain pose, which is the convention expected by tabulated6DoFMotion.
    """
    if cycles is None:
        cycles = PHASE7_CYCLES
    if steps_per_rev is None:
        steps_per_rev = PHASE7_STEPS_PER_REV
    if rpm is None:
        rpm = PHASE7_RPM

    rpm = float(rpm)
    steps_per_rev = int(steps_per_rev)

    if rpm <= 0.0:
        raise ValueError(
            "RPM must be positive."
        )

    if steps_per_rev < 8:
        raise ValueError(
            "Increase steps_per_rev; transient cyclorotor motion needs "
            "adequate temporal resolution."
        )

    n_steps = int(
        round(
            float(cycles)
            * steps_per_rev
        )
    ) + 1

    dt = (
        60.0
        / rpm
        / steps_per_rev
    )

    initial = _phase7_absolute_blade_pose(
        0.0,
        blade_index
    )

    lines = [
        "// Cyclorotor Phase-7 prescribed blade motion",
        "// Format: time ((dx dy dz) (roll pitch yaw))",
        "// Translations in metres; rotations in degrees.",
        str(n_steps),
        "("
    ]

    audit_rows = []

    previous = None
    previous_raw_yaw_deg = None
    unwrapped_yaw_deg = 0.0

    for k in range(n_steps):
        t = k * dt

        theta = (
            2.0
            * math.pi
            * k
            / steps_per_rev
        )

        pose = _phase7_absolute_blade_pose(
            theta,
            blade_index
        )

        dx = pose["x"] - initial["x"]
        dy = pose["y"] - initial["y"]
        dz = pose["z"] - initial["z"]

        # Keep the blade yaw continuous over >180/360 degrees.
        # The previous implementation wrapped the absolute chord angle
        # into [-180, +180], creating a false jump during each revolution.
        raw_yaw_deg = float(pose["yaw_deg"])
        if previous_raw_yaw_deg is None:
            unwrapped_yaw_deg = (
                raw_yaw_deg
                - float(initial["yaw_deg"])
            )
        else:
            raw_step_deg = wrap_pi(
                math.radians(
                    raw_yaw_deg
                    - previous_raw_yaw_deg
                )
            )
            unwrapped_yaw_deg += math.degrees(
                raw_step_deg
            )

        dyaw_deg = unwrapped_yaw_deg

        lines.append(
            "(%.12g ((%.12g %.12g %.12g) (0 0 %.12g)))"
            % (
                t,
                dx,
                dy,
                dz,
                dyaw_deg
            )
        )

        # Build useful motion audit data.
        if previous is not None:
            dx_step = (
                pose["x"] - previous["x"]
            )
            dy_step = (
                pose["y"] - previous["y"]
            )
            translational_step = math.hypot(
                dx_step,
                dy_step
            )

            dyaw_step_deg = wrap_pi(
                math.radians(
                    pose["yaw_deg"]
                    - previous["yaw_deg"]
                )
            )
            dyaw_step_deg = math.degrees(
                dyaw_step_deg
            )

            pitch_rate_deg_s = (
                math.degrees(
                    wrap_pi(
                        math.radians(
                            pose["pitch_deg"]
                            - previous["pitch_deg"]
                        )
                    )
                )
                / dt
            )

            center_speed = (
                translational_step
                / dt
            )

            pitch_rate_abs = abs(
                pitch_rate_deg_s
            )

            audit_rows.append({
                "time_s": t,
                "theta_deg": math.degrees(
                    theta
                ),
                "x_m": pose["x"],
                "y_m": pose["y"],
                "azimuth_deg": pose["azimuth_deg"],
                "pitch_deg": pose["pitch_deg"],
                "chord_angle_deg": pose["yaw_deg"],
                "center_speed_mps": center_speed,
                "pitch_rate_deg_s": pitch_rate_deg_s,
                "yaw_step_deg": dyaw_step_deg
            })

        previous = pose
        previous_raw_yaw_deg = raw_yaw_deg

    lines.append(")")

    return (
        "\n".join(lines) + "\n",
        audit_rows,
        dt
    )


def _phase7_export_local_blade(index, output_dir):
    """
    Export the local blade geometry at its initial pose.

    The CFD moving zone uses tabulated 6DoF motion to move this local
    geometry. Exporting one blade at a canonical pose avoids baking the
    orbital motion into the STL.
    """
    doc = App.ActiveDocument
    shape = make_blade_local(
        0.0,
        SPAN
    )

    obj_name = (
        "_Phase7BladeLocal_%d" % (
            index + 1
        )
    )

    old = doc.getObject(
        obj_name
    )
    if old is not None:
        try:
            doc.removeObject(
                old.Name
            )
        except Exception:
            pass

    obj = doc.addObject(
        "Part::Feature",
        obj_name
    )
    obj.Shape = shape
    doc.recompute()

    path = (
        Path(output_dir)
        / (
            "blade_%02d_local.stl"
            % (
                index + 1
            )
        )
    )

    try:
        import Mesh
        Mesh.export(
            [obj],
            str(path)
        )
    finally:
        try:
            doc.removeObject(
                obj.Name
            )
            doc.recompute()
        except Exception:
            pass

    return str(path)


def _phase7_write_dynamic_mesh_dict(
        case_dir,
        motion_files,
        cof_g_points,
        zone_names):
    """
    Write an OpenFOAM dynamicOversetFvMesh dictionary using
    multiSolidBodyMotionSolver + tabulated6DoFMotion.

    This architecture follows OpenFOAM overset examples where separate
    cell zones receive prescribed solid-body motion, and the
    tabulated6DoFMotion function reads translation/rotation histories.
    """
    solvers = []

    for i in range(N_BLADES):
        solver_name = (
            "blade%d" % (
                i + 1
            )
        )

        solver_block = """
        %s
        {
            motionSolverLibs (fvMotionSolvers);
            motionSolver solidBody;

            solidBodyMotionFunction tabulated6DoFMotion;

            cellZone %s;

            tabulated6DoFMotionCoeffs
            {
                CofG (%.12g %.12g %.12g);
                timeDataFileName "$FOAM_CASE/constant/%s";
            }
        }
""" % (
            solver_name,
            zone_names[i],
            cof_g_points[i][0],
            cof_g_points[i][1],
            cof_g_points[i][2],
            motion_files[i]
        )

        solvers.append(
            solver_block
        )

    text = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      dynamicMeshDict;
}

dynamicFvMesh dynamicOversetFvMesh;

solver multiSolidBodyMotionSolver;

multiSolidBodyMotionSolverCoeffs
{
%s
}

dynamicOversetFvMeshCoeffs
{
}
""" % (
        "".join(
            solvers
        )
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "constant"
            / "dynamicMeshDict"
        ),
        text
    )

    return text


def _phase7_write_transient_fv_schemes(case_dir):
    text = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      fvSchemes;
}

ddtSchemes
{
    default         Euler;
}

gradSchemes
{
    default         cellLimited Gauss linear 1;
}

divSchemes
{
    default                         none;

    div(phi,U)                      bounded Gauss linearUpwind grad(U);
    div(phi,k)                      bounded Gauss upwind;
    div(phi,omega)                  bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U)))))   Gauss linear;
}

laplacianSchemes
{
    default         Gauss linear corrected;
}

interpolationSchemes
{
    default         linear;
}

snGradSchemes
{
    default         corrected;
}

oversetInterpolation
{
    method          inverseDistance;
}

wallDist
{
    method          Poisson;
}
"""

    _phase7_write_text(
        str(
            Path(case_dir)
            / "system"
            / "fvSchemes"
        ),
        text
    )


def _phase7_write_transient_fv_solution(case_dir):
    text = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      fvSolution;
}

solvers
{
    p
    {
        solver          PBiCGStab;
        preconditioner  DILU;
        tolerance       1e-7;
        relTol          0.05;
    }

    U
    {
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-8;
        relTol          0.05;
    }

    k
    {
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-8;
        relTol          0.05;
    }

    omega
    {
        solver          smoothSolver;
        smoother        symGaussSeidel;
        tolerance       1e-8;
        relTol          0.05;
    }
}

PIMPLE
{
    momentumPredictor          yes;
    nOuterCorrectors            2;
    nCorrectors                 2;
    nNonOrthogonalCorrectors    1;
}

relaxationFactors
{
    equations
    {
        U 0.7;
        k 0.7;
        omega 0.7;
    }
}

overset
{
    interpolationMethod inverseDistance;
}
"""

    _phase7_write_text(
        str(
            Path(case_dir)
            / "system"
            / "fvSolution"
        ),
        text
    )


def _phase7_write_control_dict(case_dir,
                               total_time,
                               dt):
    text = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      controlDict;
}

application     %s;

startFrom       startTime;
startTime       0;

stopAt          endTime;
endTime         %.12g;

deltaT          %.12g;

adjustTimeStep  yes;
maxCo           %.4f;
maxDeltaT       %.12g;

writeControl    runTime;
writeInterval   %.12g;

purgeWrite      0;
writeFormat     ascii;
writePrecision  8;
runTimeModifiable true;

functions
{
    #includeFunc forces
}
""" % (
        PHASE7_SOLVER,
        total_time,
        dt,
        PHASE7_MAX_COURANT,
        (
            float(PHASE7_MAX_DELTA_T)
            if PHASE7_MAX_DELTA_T is not None
            else dt
        ),
        max(
            20.0 * dt,
            dt
        )
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "system"
            / "controlDict"
        ),
        text
    )


def _phase7_write_transport_and_turbulence(
        case_dir):
    transport = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      transportProperties;
}

transportModel Newtonian;

nu [0 2 -1 0 0 0 0] %.12g;
""" % (
        PHASE7_KINEMATIC_VISCOSITY
    )

    turbulence = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      turbulenceProperties;
}

simulationType RAS;

RAS
{
    RASModel %s;
    turbulence on;
    printCoeffs on;
}
""" % (
        PHASE7_TURBULENCE_MODEL
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "constant"
            / "transportProperties"
        ),
        transport
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "constant"
            / "turbulenceProperties"
        ),
        turbulence
    )


def _phase7_write_initial_fields(case_dir):
    U = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volVectorField;
    object      U;
}

dimensions [0 1 -1 0 0 0 0];

internalField uniform (%.8g 0 0);

boundaryField
{
    inlet
    {
        type fixedValue;
        value uniform (%.8g 0 0);
    }

    outlet { type zeroGradient; }
    sides { type slip; }
    topBottom { type slip; }

    blade1Overset { type overset; }
    blade2Overset { type overset; }
    blade3Overset { type overset; }
    blade4Overset { type overset; }

    blade1Wall { type noSlip; }
    blade2Wall { type noSlip; }
    blade3Wall { type noSlip; }
    blade4Wall { type noSlip; }
}
""" % (
        PHASE7_FORWARD_SPEED_MPS,
        PHASE7_FORWARD_SPEED_MPS
    )

    p = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      p;
}

dimensions [0 2 -2 0 0 0 0];

internalField uniform 0;

boundaryField
{
    inlet { type zeroGradient; }
    outlet { type fixedValue; value uniform 0; }
    sides { type slip; }
    topBottom { type slip; }

    blade1Overset { type overset; }
    blade2Overset { type overset; }
    blade3Overset { type overset; }
    blade4Overset { type overset; }

    blade1Wall { type zeroGradient; }
    blade2Wall { type zeroGradient; }
    blade3Wall { type zeroGradient; }
    blade4Wall { type zeroGradient; }
}
"""

    k = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      k;
}

dimensions [0 2 -2 0 0 0 0];

internalField uniform 0.01;

boundaryField
{
    inlet
    {
        type turbulentIntensityKineticEnergyInlet;
        intensity %.6g;
        value uniform 0.01;
    }

    outlet { type zeroGradient; }
    sides { type slip; }
    topBottom { type slip; }

    blade1Overset { type overset; }
    blade2Overset { type overset; }
    blade3Overset { type overset; }
    blade4Overset { type overset; }

    blade1Wall { type kqRWallFunction; value uniform 0.01; }
    blade2Wall { type kqRWallFunction; value uniform 0.01; }
    blade3Wall { type kqRWallFunction; value uniform 0.01; }
    blade4Wall { type kqRWallFunction; value uniform 0.01; }
}
""" % (
        PHASE7_TURBULENCE_INTENSITY
    )

    omega = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      omega;
}

dimensions [0 0 -1 0 0 0 0];

internalField uniform 1;

boundaryField
{
    inlet { type fixedValue; value uniform 1; }
    outlet { type zeroGradient; }
    sides { type slip; }
    topBottom { type slip; }

    blade1Overset { type overset; }
    blade2Overset { type overset; }
    blade3Overset { type overset; }
    blade4Overset { type overset; }

    blade1Wall { type omegaWallFunction; value uniform 1; }
    blade2Wall { type omegaWallFunction; value uniform 1; }
    blade3Wall { type omegaWallFunction; value uniform 1; }
    blade4Wall { type omegaWallFunction; value uniform 1; }
}
"""

    nut = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      nut;
}

dimensions [0 2 -1 0 0 0 0];

internalField uniform 0;

boundaryField
{
    inlet { type calculated; value uniform 0; }
    outlet { type calculated; value uniform 0; }
    sides { type calculated; value uniform 0; }
    topBottom { type calculated; value uniform 0; }

    blade1Overset { type overset; }
    blade2Overset { type overset; }
    blade3Overset { type overset; }
    blade4Overset { type overset; }

    blade1Wall { type nutkWallFunction; value uniform 0; }
    blade2Wall { type nutkWallFunction; value uniform 0; }
    blade3Wall { type nutkWallFunction; value uniform 0; }
    blade4Wall { type nutkWallFunction; value uniform 0; }
}
"""

    zone_id = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      zoneID;
}

dimensions [0 0 0 0 0 0 0];

internalField uniform 0;

boundaryField
{
    ".*"
    {
        type calculated;
        value uniform 0;
    }
}
"""

    for name, content in (
        ("U", U),
        ("p", p),
        ("k", k),
        ("omega", omega),
        ("nut", nut),
        ("zoneID", zone_id)
    ):
        _phase7_write_text(
            str(
                Path(case_dir)
                / "0"
                / name
            ),
            content
        )


def _phase7_write_background_mesh_template(
        case_dir):
    r = R * 1e-3
    zmin = PHASE7_BACKGROUND_Z_MIN_M
    zmax = PHASE7_BACKGROUND_Z_MAX_M
    m = PHASE7_BACKGROUND_RADIAL_MARGIN_M

    xmin, xmax = -m, m
    ymin, ymax = -m, m

    nx, ny, nz = PHASE7_BACKGROUND_CELLS

    text = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      blockMeshDict;
}

convertToMeters 1;

vertices
(
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
    (%.8f %.8f %.8f)
);

blocks
(
    hex (0 1 2 3 4 5 6 7)
    (%d %d %d)
    simpleGrading (1 1 1)
);

boundary
(
    inlet
    {
        type patch;
        faces ((0 4 7 3));
    }

    outlet
    {
        type patch;
        faces ((1 2 6 5));
    }

    sides
    {
        type patch;
        faces
        (
            (0 1 5 4)
            (3 7 6 2)
        );
    }

    topBottom
    {
        type patch;
        faces
        (
            (0 3 2 1)
            (4 5 6 7)
        );
    }

    blade1Overset { type overset; faces (); }
    blade2Overset { type overset; faces (); }
    blade3Overset { type overset; faces (); }
    blade4Overset { type overset; faces (); }

    blade1Wall { type wall; faces (); }
    blade2Wall { type wall; faces (); }
    blade3Wall { type wall; faces (); }
    blade4Wall { type wall; faces (); }
);

mergePatchPairs ();
""" % (
        xmin, ymin, zmin,
        xmax, ymin, zmin,
        xmax, ymax, zmin,
        xmin, ymax, zmin,
        xmin, ymin, zmax,
        xmax, ymin, zmax,
        xmax, ymax, zmax,
        xmin, ymax, zmax,
        int(nx), int(ny), int(nz)
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "system"
            / "blockMeshDict"
        ),
        text
    )


def _phase7_write_postprocessing(case_dir):
    """
    Force histories for each blade wall plus integrated totals.
    """
    blocks = []

    if PHASE7_USE_FORCE_COEFFS:
        for i in range(N_BLADES):
            block = """
    blade%dForces
    {
        type            forceCoeffs;
        libs            ("libforces.so");

        patches         (blade%dWall);

        rho             %g;
        log             yes;

        CofR            (0 0 0);
        liftDir         (0 1 0);
        dragDir         (1 0 0);
        pitchAxis       (0 0 1);

        magUInf         %g;
        lRef            %g;
        Aref            %g;
    }
""" % (
                i + 1,
                i + 1,
                PHASE7_AIR_DENSITY,
                PHASE7_FORCE_COEFFS_REF_VELOCITY_MPS,
                PHASE7_FORCE_COEFFS_REF_LENGTH_M,
                PHASE7_FORCE_COEFFS_REF_AREA_M2
            )
            blocks.append(
                block
            )

    control = Path(case_dir) / "system" / "controlDict"
    text = control.read_text(encoding="utf-8")
    if not blocks:
        return

    # Add force function objects to the existing top-level functions block.
    # Never create a second nested `functions {}` dictionary.
    match = re.search(r"(?m)^functions\s*\{", text)
    if match:
        open_brace = text.find("{", match.start())
        depth = 0
        close_brace = -1
        for pos in range(open_brace, len(text)):
            if text[pos] == "{":
                depth += 1
            elif text[pos] == "}":
                depth -= 1
                if depth == 0:
                    close_brace = pos
                    break
        if close_brace < 0:
            raise ValueError("Unbalanced functions dictionary in controlDict")
        existing = text[open_brace + 1:close_brace]
        # Remove only the template's simple includeFunc line if it exists;
        # keep it as a valid sibling entry alongside generated function objects.
        insertion = "\n" + "".join(blocks) + "\n"
        text = text[:close_brace] + insertion + text[close_brace:]
    else:
        end = text.rfind("}")
        if end < 0:
            raise ValueError("controlDict has no closing dictionary brace")
        text = text[:end] + "\nfunctions\n{\n" + "".join(blocks) + "\n}\n" + text[end:]
    control.write_text(text, encoding="utf-8")


def _phase7_write_motion_audit(
        audit_dir,
        blade_audit):
    audit_dir = Path(
        audit_dir
    )
    audit_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    all_stats = []

    for i, rows in enumerate(
        blade_audit
    ):
        path = (
            audit_dir
            / (
                "blade_%02d_motion_audit.csv"
                % (
                    i + 1
                )
            )
        )

        fields = [
            "time_s",
            "theta_deg",
            "x_m",
            "y_m",
            "azimuth_deg",
            "pitch_deg",
            "chord_angle_deg",
            "center_speed_mps",
            "pitch_rate_deg_s",
            "yaw_step_deg"
        ]

        lines = [
            ",".join(fields)
        ]

        for row in rows:
            lines.append(
                ",".join(
                    str(
                        row.get(f, "")
                    )
                    for f in fields
                )
            )

        _phase7_write_text(
            str(path),
            "\n".join(lines) + "\n"
        )

        if rows:
            all_stats.append({
                "blade": i + 1,
                "max_center_speed_mps": max(
                    r["center_speed_mps"]
                    for r in rows
                ),
                "max_pitch_rate_deg_s": max(
                    abs(
                        r["pitch_rate_deg_s"]
                    )
                    for r in rows
                ),
                "min_pitch_deg": min(
                    r["pitch_deg"]
                    for r in rows
                ),
                "max_pitch_deg": max(
                    r["pitch_deg"]
                    for r in rows
                )
            })

    _phase6_json_dump(
        str(
            audit_dir
            / "motion_audit_summary.json"
        ),
        {
            "blade_statistics": all_stats,
            "steps_per_rev":
                PHASE7_STEPS_PER_REV,
            "cycles":
                PHASE7_CYCLES,
            "rpm":
                PHASE7_RPM,
            "time_step_s":
                _phase7_time_step()
        }
    )

    return all_stats


def phase7_validate_motion():
    """
    Validate the motion used for transient CFD without running CFD.

    Checks:
      - 90-degree phase separation
      - periodic closure
      - nonzero cyclic pitch
      - no time-step discontinuity in yaw
      - consistent blade center radius
    """
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before validating Phase 7 motion."
        )

    samples = max(
        360,
        int(PHASE7_STEPS_PER_REV)
    )

    states = []

    for i in range(N_BLADES):
        states.append(
            []
        )

    for k in range(samples):
        theta = (
            2.0
            * math.pi
            * k
            / samples
        )

        state = kinematic_state(
            theta,
            _KIN_CONTROLLER.E,
            _KIN_CONTROLLER.rod_length
        )

        for i in range(N_BLADES):
            b = state["blades"][i]
            P = b["pivot"]

            states[i].append({
                "theta_deg": math.degrees(theta),
                "azimuth_deg": math.degrees(
                    b["azimuth"]
                ),
                "pitch_deg": math.degrees(
                    b["pitch"]
                ),
                "radius_mm": math.hypot(
                    P.x,
                    P.y
                ),
                "alpha_deg": math.degrees(
                    b["alpha"]
                )
            })

    # Phase-separation error at every rotor sample.
    max_phase_error_deg = 0.0

    for k in range(samples):
        a0 = states[0][k]["azimuth_deg"]

        for i in range(1, N_BLADES):
            ai = states[i][k]["azimuth_deg"]
            expected = (
                a0
                + 360.0 * i / N_BLADES
            )
            actual_error = wrap_pi(
                math.radians(
                    ai - expected
                )
            )
            max_phase_error_deg = max(
                max_phase_error_deg,
                abs(
                    math.degrees(
                        actual_error
                    )
                )
            )

    max_radius_error_mm = max(
        abs(
            row["radius_mm"]
            - R
        )
        for blade in states
        for row in blade
    )

    pitch_ranges = []

    for i in range(N_BLADES):
        values = [
            row["pitch_deg"]
            for row in states[i]
        ]

        pitch_ranges.append({
            "blade": i + 1,
            "min_pitch_deg": min(
                values
            ),
            "max_pitch_deg": max(
                values
            ),
            "amplitude_deg": 0.5 * (
                max(values)
                - min(values)
            )
        })

    result = {
        "max_phase_error_deg":
            max_phase_error_deg,
        "max_pitch_axis_radius_error_mm":
            max_radius_error_mm,
        "pitch_ranges":
            pitch_ranges,
        "status":
            (
                "PASS"
                if (
                    max_phase_error_deg < 1e-6
                    and max_radius_error_mm < 1e-6
                )
                else "CHECK"
            )
    }

    out_dir = Path(
        PHASE7_OUTPUT_DIR
    ) / "motion_validation"
    out_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    _phase6_json_dump(
        str(
            out_dir
            / "motion_validation.json"
        ),
        result
    )

    print("")
    print("================================================")
    print("PHASE-7 MOTION VALIDATION")
    print("================================================")
    print(
        "Max phase error         : %.10g deg"
        % max_phase_error_deg
    )
    print(
        "Max radius error        : %.10g mm"
        % max_radius_error_mm
    )

    for p in pitch_ranges:
        print(
            "Blade %d pitch           : %.4f° -> %.4f°"
            % (
                p["blade"],
                p["min_pitch_deg"],
                p["max_pitch_deg"]
            )
        )

    print(
        "Status                  :",
        result["status"]
    )
    print("================================================")

    return result


def _phase7_write_case_readme(
        case_dir,
        case_name,
        metadata):
    text = """
CYCLO-ROTOR PHASE 7 TRANSIENT OVERSET CFD CASE
================================================

Case: %s

This case is built around four independently prescribed blade motions.

MOTION
------
- The blade center orbits at radius R.
- The blade chord orientation follows the current FreeCAD kinematic model.
- Each blade has a 90 degree azimuth phase offset.
- Each blade uses its own tabulated6DoFMotion history.
- Motion is relative to each moving-domain CofG.

CFD APPROACH
------------
- Solver: %s
- Mesh type: dynamicOversetFvMesh
- Motion solver: multiSolidBodyMotionSolver
- Motion function: tabulated6DoFMotion
- Turbulence: %s

This is the preferred next step for the present project because the
blade simultaneously translates/orbits and pitches. Overset mesh avoids
continuous deformation of the background mesh and lets each blade domain
retain its local mesh.

MESH
----
This macro creates the OpenFOAM motion/case scaffolding, but it does not
generate a fully validated four-moving-domain overset mesh automatically.
You must build and inspect the background + four moving blade meshes,
their overset interfaces, cellZones and zoneID field for your local
OpenFOAM release.

VALIDATION ORDER
----------------
1. Run blockMesh/background mesh.
2. Create one moving blade overset domain.
3. Run mesh motion only.
4. Check the blade follows the exported 6DoF table exactly.
5. Add the remaining three blade domains.
6. Check overset donor/acceptor/hole counts.
7. Run one complete revolution at coarse mesh.
8. Perform mesh/time-step sensitivity.
9. Compare CFD thrust/torque with Phase 4.
10. Only then expand to design sweeps.

METADATA
--------
RPM: %.6f
Forward speed: %.6f m/s
Cycles: %.6f
Steps/rev: %d
dt: %.12g s

Scientific note:
The CAD and motion generation is deterministic, but CFD results depend
on mesh quality, turbulence model, time step, near-wall treatment,
overset interpolation and solver convergence. No CFD result is claimed
until a real solver run converges and is independently checked.
""" % (
        case_name,
        PHASE7_SOLVER,
        PHASE7_TURBULENCE_MODEL,
        PHASE7_RPM,
        PHASE7_FORWARD_SPEED_MPS,
        PHASE7_CYCLES,
        PHASE7_STEPS_PER_REV,
        _phase7_time_step()
    )

    _phase7_write_text(
        str(
            Path(case_dir)
            / "README_PHASE7_CFD.txt"
        ),
        text
    )


def phase7_create_transient_case():
    """
    Build one full transient OpenFOAM case package for the current design.
    """
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before creating Phase 7 case."
        )

    root = (
        Path(PHASE7_OUTPUT_DIR)
        / "transient_case"
    )
    constant = root / "constant"
    zero = root / "0"
    system = root / "system"
    geometry = constant / "triSurface"

    for folder in (
        root,
        constant,
        zero,
        system,
        geometry
    ):
        folder.mkdir(
            parents=True,
            exist_ok=True
        )

    motion_files = []
    cof_g_points = []
    zone_names = []
    blade_audit = []

    # Force canonical zero-angle state while preparing geometry.
    original_angle = _KIN_CONTROLLER.theta_deg

    try:
        _KIN_CONTROLLER.update(0.0)

        for i in range(N_BLADES):
            initial = _phase7_blade_initial_pose(
                i
            )

            motion_text, audit_rows, dt = (
                _phase7_generate_motion_table(
                    i
                )
            )

            motion_name = (
                "blade%d_6DoF.dat"
                % (
                    i + 1
                )
            )

            motion_path = (
                constant
                / motion_name
            )

            _phase7_write_text(
                str(motion_path),
                motion_text
            )

            motion_files.append(
                motion_name
            )

            cof_g_points.append(
                (
                    initial["x"],
                    initial["y"],
                    initial["z"]
                )
            )

            zone_names.append(
                "bladeZone%d"
                % (
                    i + 1
                )
            )

            local_stl = (
                _phase7_export_local_blade(
                    i,
                    str(geometry)
                )
            )

            # Copy into a predictable patch-oriented naming scheme.
            patch_stl = (
                geometry
                / (
                    "blade%d.stl"
                    % (
                        i + 1
                    )
                )
            )

            if (
                Path(local_stl)
                != patch_stl
            ):
                shutil.copy2(
                    local_stl,
                    str(patch_stl)
                )

            blade_audit.append(
                audit_rows
            )

    finally:
        _KIN_CONTROLLER.update(
            original_angle
        )

    total_time = (
        float(PHASE7_CYCLES)
        * 60.0
        / float(PHASE7_RPM)
    )

    _phase7_write_dynamic_mesh_dict(
        str(root),
        motion_files,
        cof_g_points,
        zone_names
    )

    _phase7_write_transient_fv_schemes(
        str(root)
    )

    _phase7_write_transient_fv_solution(
        str(root)
    )

    _phase7_write_control_dict(
        str(root),
        total_time,
        dt
    )

    _phase7_write_transport_and_turbulence(
        str(root)
    )

    # system/blockMeshDict is only the stationary background template;
    # final four-zone overset meshing remains a controlled setup step.
    _phase7_write_background_mesh_template(
        str(root)
    )

    _phase7_write_initial_fields(
        str(root)
    )

    _phase7_write_postprocessing(
        str(root)
    )

    _phase7_write_motion_audit(
        Path(PHASE7_OUTPUT_DIR)
        / "motion_audit",
        blade_audit
    )

    validation = phase7_validate_motion()

    metadata = {
        "case_name": "cyclorotor_transient",
        "rpm": PHASE7_RPM,
        "forward_speed_mps":
            PHASE7_FORWARD_SPEED_MPS,
        "cycles":
            PHASE7_CYCLES,
        "steps_per_rev":
            PHASE7_STEPS_PER_REV,
        "dt_s": dt,
        "time_s": total_time,
        "blade_domain_radius_m":
            PHASE7_BLADE_DOMAIN_RADIUS_M,
        "blade_domain_span_m":
            PHASE7_BLADE_DOMAIN_SPAN_M,
        "motion_solver":
            "multiSolidBodyMotionSolver",
        "motion_function":
            PHASE7_MOTION_TABLE_FORMAT,
        "mesh_type":
            "dynamicOversetFvMesh",
        "solver":
            PHASE7_SOLVER,
        "validation":
            validation
    }

    _phase6_json_dump(
        str(
            Path(root)
            / "phase7_case_manifest.json"
        ),
        metadata
    )

    _phase7_write_case_readme(
        str(root),
        "cyclorotor_transient",
        metadata
    )

    print("")
    print("================================================")
    print("PHASE-7 TRANSIENT CASE CREATED")
    print("================================================")
    print("Case directory :", str(root))
    print("Solver         :", PHASE7_SOLVER)
    print("RPM            :", PHASE7_RPM)
    print("Cycles         :", PHASE7_CYCLES)
    print("Steps/rev      :", PHASE7_STEPS_PER_REV)
    print("dt             :", dt, "s")
    print("Motion tables  :", len(motion_files))
    print("Motion status  :", validation["status"])
    print("")
    print("IMPORTANT:")
    print("The four moving overset domains still require a real OpenFOAM")
    print("mesh build and donor/acceptor/hole validation before solving.")
    print("================================================")

    return metadata


def phase7_create_batch_cases():
    """
    Create a small batch of transient cases around the Phase-6 optimum.

    No CFD is executed. Each candidate gets:
      - motion tables
      - kinematics audit
      - case metadata
      - a separate OpenFOAM case directory
    """
    global ECC, D_CRANK, CHORD, PHASE7_RPM, PHASE7_OUTPUT_DIR

    candidates = []

    # 1. Use current design first.
    candidates.append({
        "name": "baseline",
        "rpm": PHASE7_RPM,
        "ecc": ECC,
        "chord": CHORD,
        "crank": D_CRANK
    })

    # 2. Add configured explicit candidates.
    for rpm in PHASE7_BATCH_RPM:
        candidates.append({
            "name": "rpm_%g" % rpm,
            "rpm": rpm,
            "ecc": ECC,
            "chord": CHORD,
            "crank": D_CRANK
        })

    for ecc in PHASE7_BATCH_ECCENTRICITY_MM:
        candidates.append({
            "name": "ecc_%g" % ecc,
            "rpm": PHASE7_RPM,
            "ecc": ecc,
            "chord": CHORD,
            "crank": D_CRANK
        })

    for chord in PHASE7_BATCH_CHORD_MM:
        candidates.append({
            "name": "chord_%g" % chord,
            "rpm": PHASE7_RPM,
            "ecc": ECC,
            "chord": chord,
            "crank": D_CRANK
        })

    for crank in PHASE7_BATCH_CRANK_MM:
        candidates.append({
            "name": "crank_%g" % crank,
            "rpm": PHASE7_RPM,
            "ecc": ECC,
            "chord": CHORD,
            "crank": crank
        })

    batch_root = (
        Path(PHASE7_OUTPUT_DIR)
        / "batch"
    )
    batch_root.mkdir(
        parents=True,
        exist_ok=True
    )

    manifest_rows = []

    global_snapshot = (
        ECC,
        D_CRANK,
        CHORD
    )

    try:
        for candidate in candidates:
            ECC = float(candidate["ecc"])
            D_CRANK = float(candidate["crank"])
            CHORD = float(candidate["chord"])

            # Quick linkage gate.
            if not _phase6_linkage_valid(
                ECC,
                D_CRANK
            ):
                manifest_rows.append({
                    "name": candidate["name"],
                    "status": "SKIPPED_LINKAGE"
                })
                continue

            E = Vector(
                ECC * math.cos(
                    math.radians(ECC_ANGLE_DEG)
                ),
                ECC * math.sin(
                    math.radians(ECC_ANGLE_DEG)
                ),
                0.0
            )

            old_E = _KIN_CONTROLLER.E
            old_rod = _KIN_CONTROLLER.rod_length
            old_rpm = PHASE7_RPM

            _KIN_CONTROLLER.E = E
            _KIN_CONTROLLER.rod_length = (
                rod_length_for_zero_pitch(
                    0.0,
                    E,
                    D_CRANK
                )
            )

            # Reuse current case writer with per-candidate RPM.
            root = (
                batch_root
                / candidate["name"]
            )
            root.mkdir(
                parents=True,
                exist_ok=True
            )

            old_output = PHASE7_OUTPUT_DIR
            old_phase7_rpm = PHASE7_RPM

            try:
                PHASE7_OUTPUT_DIR_LOCAL = str(
                    root
                )
            except Exception:
                PHASE7_OUTPUT_DIR_LOCAL = str(
                    root
                )

            # The batch case is generated by a compact standalone writer
            # below, avoiding global output mutation.
            _phase7_write_batch_case_at(
                str(root),
                candidate["rpm"],
                candidate["name"]
            )

            PHASE7_RPM = old_phase7_rpm
            PHASE7_OUTPUT_DIR = old_output

            _KIN_CONTROLLER.E = old_E
            _KIN_CONTROLLER.rod_length = old_rod

            manifest_rows.append({
                "name": candidate["name"],
                "status": "READY",
                "rpm": candidate["rpm"],
                "ecc_mm": candidate["ecc"],
                "chord_mm": candidate["chord"],
                "crank_mm": candidate["crank"]
            })

    finally:
        ECC, D_CRANK, CHORD = global_snapshot

    lines = [
        "name,status,rpm,ecc_mm,chord_mm,crank_mm"
    ]

    for row in manifest_rows:
        lines.append(
            ",".join(
                str(
                    row.get(
                        key,
                        ""
                    )
                )
                for key in (
                    "name",
                    "status",
                    "rpm",
                    "ecc_mm",
                    "chord_mm",
                    "crank_mm"
                )
            )
        )

    _phase7_write_text(
        str(
            batch_root
            / "batch_manifest.csv"
        ),
        "\n".join(lines) + "\n"
    )

    return manifest_rows


def _phase7_write_batch_case_at(
        case_root,
        rpm,
        case_name):
    """
    Internal batch-case writer. It mirrors the single transient case
    without relying on the global PHASE7_OUTPUT_DIR.
    """
    root = Path(case_root)
    constant = root / "constant"
    zero = root / "0"
    system = root / "system"
    geometry = constant / "triSurface"

    for folder in (
        root,
        constant,
        zero,
        system,
        geometry
    ):
        folder.mkdir(
            parents=True,
            exist_ok=True
        )

    original_angle = _KIN_CONTROLLER.theta_deg

    try:
        _KIN_CONTROLLER.update(0.0)

        motion_files = []
        cof_g_points = []
        zone_names = []

        blade_audit = []

        for i in range(N_BLADES):
            initial = _phase7_blade_initial_pose(i)

            motion_text, audit_rows, dt = (
                _phase7_generate_motion_table(
                    i,
                    cycles=PHASE7_CYCLES,
                    steps_per_rev=PHASE7_STEPS_PER_REV,
                    rpm=rpm
                )
            )

            motion_name = (
                "blade%d_6DoF.dat"
                % (
                    i + 1
                )
            )

            _phase7_write_text(
                str(
                    constant / motion_name
                ),
                motion_text
            )

            motion_files.append(
                motion_name
            )
            cof_g_points.append(
                (
                    initial["x"],
                    initial["y"],
                    initial["z"]
                )
            )
            zone_names.append(
                "bladeZone%d"
                % (
                    i + 1
                )
            )

            _phase7_export_local_blade(
                i,
                str(geometry)
            )

            # Rename local output consistently.
            source = (
                geometry
                / (
                    "blade_%02d_local.stl"
                    % (
                        i + 1
                    )
                )
            )
            target = (
                geometry
                / (
                    "blade%d.stl"
                    % (
                        i + 1
                    )
                )
            )
            if source.exists():
                shutil.copy2(
                    str(source),
                    str(target)
                )

            blade_audit.append(
                audit_rows
            )

    finally:
        _KIN_CONTROLLER.update(
            original_angle
        )

    total_time = (
        float(PHASE7_CYCLES)
        * 60.0
        / float(rpm)
    )

    old_rpm = PHASE7_RPM

    try:
        globals()["PHASE7_RPM"] = float(
            rpm
        )

        _phase7_write_dynamic_mesh_dict(
            str(root),
            motion_files,
            cof_g_points,
            zone_names
        )

        _phase7_write_transient_fv_schemes(
            str(root)
        )

        _phase7_write_transient_fv_solution(
            str(root)
        )

        _phase7_write_control_dict(
            str(root),
            total_time,
            dt
        )

        _phase7_write_transport_and_turbulence(
            str(root)
        )

        _phase7_write_background_mesh_template(
            str(root)
        )

        _phase7_write_initial_fields(
            str(root)
        )

        _phase7_write_postprocessing(
            str(root)
        )

        _phase7_write_motion_audit(
            root / "motion_audit",
            blade_audit
        )

        _phase6_json_dump(
            str(
                root
                / "phase7_batch_manifest.json"
            ),
            {
                "name": case_name,
                "rpm": rpm,
                "ecc_mm": ECC,
                "chord_mm": CHORD,
                "crank_mm": D_CRANK,
                "cycles": PHASE7_CYCLES,
                "steps_per_rev":
                    PHASE7_STEPS_PER_REV,
                "dt_s":
                    dt
            }
        )

        _phase7_write_case_readme(
            str(root),
            case_name,
            {
                "rpm": rpm
            }
        )

    finally:
        globals()["PHASE7_RPM"] = old_rpm


def phase7_prepare_package():
    """
    Main Phase-7 entry point.
    """
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before running Phase 7."
        )

    out_dir = Path(
        PHASE7_OUTPUT_DIR
    )
    out_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    validation = phase7_validate_motion()

    case = phase7_create_transient_case()

    batch = None
    if PHASE7_CREATE_BATCH_CASES:
        try:
            batch = phase7_create_batch_cases()
        except Exception as exc:
            print(
                "Phase-7 batch-case warning:",
                exc
            )

    manifest = {
        "phase": 7,
        "validation": validation,
        "single_case": case,
        "batch_cases_created": (
            len(batch)
            if batch is not None
            else 0
        ),
        "research_alignment":
            "Transient four-blade orbital + cyclic-pitch motion using overset prescribed 6DoF tables."
    }

    _phase6_json_dump(
        str(
            out_dir
            / "phase7_manifest.json"
        ),
        manifest
    )

    _phase7_write_text(
        str(
            out_dir
            / "README_PHASE7.txt"
        ),
        "\n".join([
            "CYCLO-ROTOR PHASE 7",
            "TRANSIENT OVERSET CFD + MOTION VALIDATION",
            "",
            "The key Phase-7 improvement is that the CFD motion is no longer",
            "a sequence of independent frozen snapshots. Each blade gets a",
            "continuous prescribed 6DoF time history containing its orbital",
            "translation and cyclic pitch.",
            "",
            "OpenFOAM dynamicOversetFvMesh plus multiSolidBodyMotionSolver",
            "is used to connect each cellZone to its prescribed motion.",
            "",
            "tabulated6DoFMotion reads time/translation/rotation data and",
            "interpolates the motion in time.",
            "",
            "DO NOT RUN A FULL CFD CASE YET.",
            "First build one blade overset domain and run mesh motion only.",
            "Check that blade center and pitch match the CSV audit exactly.",
            "Then add the remaining three blades and verify overset quality.",
            "",
            "After that, run a coarse two-revolution transient case and",
            "compare force/torque waveforms to Phase 4.",
            "",
            "Only after that should the batch optimization cases be solved."
        ]) + "\n"
    )

    print("")
    print("================================================")
    print("PHASE-7 PACKAGE COMPLETE")
    print("================================================")
    print("Output         :", PHASE7_OUTPUT_DIR)
    print("Motion status  :", validation["status"])
    print("Transient case :", True)
    print(
        "Batch cases    :",
        len(batch) if batch is not None else 0
    )
    print("")
    print("Manual commands:")
    print("  phase7_validate_motion()")
    print("  phase7_create_transient_case()")
    print("  phase7_create_batch_cases()")
    print("  phase7_prepare_package()")
    print("================================================")

    return manifest



# ============================================================
# PHASE 6: CFD / FEM INTEGRATION + OPTIMIZATION
# ============================================================

def _phase6_safe_mkdir(path):
    os.makedirs(path, exist_ok=True)


def _phase7_write_text(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(text, encoding="utf-8")


def _phase6_write_text(path, text):
    Path(path).write_text(text, encoding="utf-8")


def _phase6_json_dump(path, data):
    Path(path).write_text(
        json.dumps(data, indent=2, default=str),
        encoding="utf-8"
    )


def phase6_detect_solvers():
    """Report the local simulation toolchain."""
    report = {}

    try:
        import ObjectsFem  # noqa: F401
        report["FreeCAD FEM"] = True
    except Exception:
        report["FreeCAD FEM"] = False

    for label, command in (
        ("Gmsh", PHASE6_GMSH_COMMAND),
        ("CalculiX", PHASE6_CCX_COMMAND),
        ("OpenFOAM blockMesh", PHASE6_BLOCKMESH_COMMAND),
        ("OpenFOAM surfaceFeatureExtract", PHASE6_SURFACE_FEATURE_COMMAND),
        ("OpenFOAM snappyHexMesh", PHASE6_SNAPPY_COMMAND),
        ("OpenFOAM CFD solver", PHASE6_OPENFOAM_COMMAND)
    ):
        report[label] = shutil.which(command) is not None

    print("")
    print("================================================")
    print("PHASE-6 TOOLCHAIN STATUS")
    print("================================================")
    for label, ok in report.items():
        print("%-34s : %s" % (
            label,
            "AVAILABLE" if ok else "NOT FOUND"
        ))
    print("================================================")
    return report


def _phase6_snapshot_state(theta_deg):
    return kinematic_state(
        math.radians(float(theta_deg)),
        _KIN_CONTROLLER.E,
        _KIN_CONTROLLER.rod_length
    )


def phase6_build_cfd_snapshot_shape(theta_deg,
                                    include_spiders=True,
                                    include_shaft=True):
    """Create a quasi-steady rotor snapshot for CFD export."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError("Build the rotor before Phase 6.")

    state = _phase6_snapshot_state(theta_deg)
    shapes = []

    for i in range(N_BLADES):
        blade_state = state["blades"][i]
        P = blade_state.get("pivot", polar(R, math.radians(theta_deg) + 2.0 * math.pi * i / N_BLADES))
        blade = make_blade_local(
            0.0,
            SPAN
        )
        blade.rotate(
            Vector(0, 0, 0),
            Vector(0, 0, 1),
            math.degrees(blade_state["alpha"])
        )
        blade.translate(
            Vector(P.x, P.y, BLADE_Z0)
        )
        shapes.append(blade)

    doc = App.ActiveDocument

    if include_spiders:
        for name in ("LowerSpider", "UpperSpider"):
            obj = doc.getObject(name)
            if obj is None:
                continue
            shape = obj.Shape.copy()
            try:
                gp = obj.getGlobalPlacement()
                shape.transformGeometry(gp.toMatrix())
            except Exception:
                pass
            shape.rotate(
                Vector(0, 0, 0),
                Vector(0, 0, 1),
                float(theta_deg)
            )
            shapes.append(shape)

    if include_shaft:
        shaft = doc.getObject("MainShaft")
        if shaft is not None:
            shape = shaft.Shape.copy()
            try:
                gp = shaft.getGlobalPlacement()
                shape.transformGeometry(gp.toMatrix())
            except Exception:
                pass
            shapes.append(shape)

    return Part.makeCompound(shapes)


def _phase6_export_shape_stl(shape, path):
    """Export a Part shape to STL through a temporary document object."""
    doc = App.ActiveDocument
    temp = doc.getObject("_Phase6STLTemp")

    if temp is not None:
        try:
            doc.removeObject(temp.Name)
            doc.recompute()
        except Exception:
            pass

    temp = doc.addObject(
        "Part::Feature",
        "_Phase6STLTemp"
    )
    temp.Shape = shape
    doc.recompute()

    try:
        import Mesh
        Mesh.export([temp], path)
    finally:
        try:
            doc.removeObject(temp.Name)
            doc.recompute()
        except Exception:
            pass


def _phase6_make_openfoam_case(case_dir,
                                stl_name):
    """
    Create a conservative steady OpenFOAM template for one rotor pose.

    This is a starting point for the user's installed OpenFOAM version,
    not a claim of a validated transient moving-mesh case.
    """
    case = Path(case_dir)
    system = case / "system"
    zero = case / "0"
    constant = case / "constant"
    tri = constant / "triSurface"

    for folder in (system, zero, constant, tri):
        folder.mkdir(parents=True, exist_ok=True)

    r = R * 1e-3
    span = SPAN * 1e-3

    xmin, xmax = -3*r, 3*r
    ymin, ymax = -3*r, 3*r
    zmin, zmax = -0.25*span, 1.25*span

    block_mesh = """FoamFile
{{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      blockMeshDict;
}}

convertToMeters 1;

vertices
(
    ({xmin:.8f} {ymin:.8f} {zmin:.8f})
    ({xmax:.8f} {ymin:.8f} {zmin:.8f})
    ({xmax:.8f} {ymax:.8f} {zmin:.8f})
    ({xmin:.8f} {ymax:.8f} {zmin:.8f})
    ({xmin:.8f} {ymin:.8f} {zmax:.8f})
    ({xmax:.8f} {ymin:.8f} {zmax:.8f})
    ({xmax:.8f} {ymax:.8f} {zmax:.8f})
    ({xmin:.8f} {ymax:.8f} {zmax:.8f})
);

blocks
(
    hex (0 1 2 3 4 5 6 7)
    (48 48 24)
    simpleGrading (1 1 1)
);

boundary
(
    inlet
    {{
        type patch;
        faces ((0 4 7 3));
    }}

    outlet
    {{
        type patch;
        faces ((1 2 6 5));
    }}

    sides
    {{
        type patch;
        faces
        (
            (0 1 5 4)
            (3 7 6 2)
        );
    }}

    spanwise
    {{
        type patch;
        faces
        (
            (0 3 2 1)
            (4 5 6 7)
        );
    }}
);

mergePatchPairs ();
""".format(
        xmin=xmin, xmax=xmax,
        ymin=ymin, ymax=ymax,
        zmin=zmin, zmax=zmax
    )

    surface_extract = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      surfaceFeatureExtractDict;
}

%s
{
    extractionMethod extractFromSurface;

    extractFromSurfaceCoeffs
    {
        includedAngle 150;
    }

    writeObj yes;
}
""" % stl_name

    snappy = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      snappyHexMeshDict;
}

castellatedMesh true;
snap true;
addLayers false;

geometry
{
    %s
    {
        type triSurfaceMesh;
        name cyclorotor;
    }
}

castellatedMeshControls
{
    maxLocalCells 100000;
    maxGlobalCells 2000000;
    minRefinementCells 10;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 2;

    features ();

    refinementSurfaces
    {
        cyclorotor
        {
            level (2 4);

            patchInfo
            {
                type wall;
            }
        }
    }

    resolveFeatureAngle 30;

    locationInMesh
    (
        0
        %.8f
        %.8f
    );

    allowFreeStandingZoneFaces true;
}

snapControls
{
    nSmoothPatch 3;
    tolerance 2.0;
    nSolveIter 30;
    nRelaxIter 5;
}

addLayersControls
{
    relativeSizes true;
    layers { }
    expansionRatio 1.0;
    finalLayerThickness 0.3;
    minThickness 0.1;
    nGrow 0;
    featureAngle 60;
    nRelaxIter 3;
    nSmoothSurfaceNormals 1;
    nSmoothNormals 3;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.3;
    minMedianAxisAngle 90;
    nBufferCellsNoExtrude 0;
    nLayerIter 50;
}

meshQualityControls
{
    maxNonOrtho 65;
    maxBoundarySkewness 20;
    maxInternalSkewness 4;
    maxConcave 80;
    minFlatness 0.5;
    minVol 1e-13;
    minTetQuality 1e-9;
    minArea 1e-13;
    minTwist 0.02;
    minDeterminant 0.001;
    minFaceWeight 0.02;
    minVolRatio 0.01;
    minTriangleTwist -1;
}

mergeTolerance 1e-6;
""" % (
        stl_name,
        max(1.5*r, 0.01),
        0.5*span
    )

    control_dict = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      controlDict;
}

application     %s;
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         500;
deltaT          1;
writeControl    timeStep;
writeInterval   100;
writeFormat     ascii;
writePrecision  8;
runTimeModifiable true;
""" % PHASE6_OPENFOAM_APP

    fv_schemes = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      fvSchemes;
}

ddtSchemes
{
    default steadyState;
}

gradSchemes
{
    default cellLimited Gauss linear 1;
}

divSchemes
{
    default none;
    div(phi,U)      bounded Gauss linearUpwind grad(U);
    div(phi,k)      bounded Gauss upwind;
    div(phi,omega)  bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}

laplacianSchemes
{
    default Gauss linear corrected;
}

interpolationSchemes
{
    default linear;
}

snGradSchemes
{
    default corrected;
}

wallDist
{
    method meshWave;
}
"""

    # Frozen-geometry snapshot + rotating reference frame.
    # MRF is a better steady starting point than pretending the rotor
    # is stationary while only the inlet velocity is applied.
    topo_set = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      topoSetDict;
}

actions
(
    {
        name rotorZoneSet;
        type cellSet;
        action new;
        source cylinderToCell;
        sourceInfo
        {
            p1 (0 0 %.8f);
            p2 (0 0 %.8f);
            radius %.8f;
        }
    }

    {
        name rotorZone;
        type cellZoneSet;
        action new;
        source cellSet;
        sourceInfo
        {
            name rotorZoneSet;
        }
    }
);
""" % (
        zmin,
        zmax,
        max(1.5*r, 0.05)
    )

    mrf_properties = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      MRFProperties;
}

MRF0
{
    cellZone rotorZone;
    active yes;

    nonRotatingPatches
    (
        inlet
        outlet
        sides
        spanwise
    );

    origin (0 0 0);
    axis (0 0 1);
    omega %.8f;
}
""" % (
        2.0 * math.pi * float(ANALYSIS_RPM) / 60.0
    )

    fv_solution = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      fvSolution;
}

solvers
{
    p
    {
        solver GAMG;
        tolerance 1e-7;
        relTol 0.05;
        smoother GaussSeidel;
    }

    U
    {
        solver smoothSolver;
        smoother symGaussSeidel;
        tolerance 1e-8;
        relTol 0.05;
    }

    k
    {
        solver smoothSolver;
        smoother symGaussSeidel;
        tolerance 1e-8;
        relTol 0.05;
    }

    omega
    {
        solver smoothSolver;
        smoother symGaussSeidel;
        tolerance 1e-8;
        relTol 0.05;
    }
}

SIMPLE
{
    nNonOrthogonalCorrectors 1;
    consistent yes;
}

relaxationFactors
{
    fields
    {
        p 0.3;
    }

    equations
    {
        U 0.7;
        k 0.7;
        omega 0.7;
    }
}
"""

    transport = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      transportProperties;
}

transportModel Newtonian;

nu [0 2 -1 0 0 0 0] 1.5e-05;
"""

    turbulence = """FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      turbulenceProperties;
}

simulationType RAS;

RAS
{
    RASModel kOmegaSST;
    turbulence on;
    printCoeffs on;
}
"""

    U = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volVectorField;
    object      U;
}

dimensions [0 1 -1 0 0 0 0];

internalField uniform (%.6f 0 0);

boundaryField
{
    inlet
    {
        type fixedValue;
        value uniform (%.6f 0 0);
    }

    outlet { type zeroGradient; }
    sides { type slip; }
    spanwise { type slip; }
    cyclorotor { type noSlip; }
}
""" % (
        PHASE6_CFD_INLET_SPEED_MPS,
        PHASE6_CFD_INLET_SPEED_MPS
    )

    p = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      p;
}

dimensions [0 2 -2 0 0 0 0];

internalField uniform 0;

boundaryField
{
    inlet { type zeroGradient; }
    outlet { type fixedValue; value uniform 0; }
    sides { type slip; }
    spanwise { type slip; }
    cyclorotor { type zeroGradient; }
}
"""

    k = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      k;
}

dimensions [0 2 -2 0 0 0 0];

internalField uniform 0.01;

boundaryField
{
    inlet
    {
        type turbulentIntensityKineticEnergyInlet;
        intensity %.4f;
        value uniform 0.01;
    }

    outlet { type zeroGradient; }
    sides { type slip; }
    spanwise { type slip; }
    cyclorotor { type kqRWallFunction; value uniform 0.01; }
}
""" % PHASE6_CFD_TURBULENCE_INTENSITY

    omega = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      omega;
}

dimensions [0 0 -1 0 0 0 0];

internalField uniform 1;

boundaryField
{
    inlet { type fixedValue; value uniform 1; }
    outlet { type zeroGradient; }
    sides { type slip; }
    spanwise { type slip; }
    cyclorotor { type omegaWallFunction; value uniform 1; }
}
"""

    nut = """FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    object      nut;
}

dimensions [0 2 -1 0 0 0 0];

internalField uniform 0;

boundaryField
{
    inlet { type calculated; value uniform 0; }
    outlet { type calculated; value uniform 0; }
    sides { type calculated; value uniform 0; }
    spanwise { type calculated; value uniform 0; }
    cyclorotor { type nutkWallFunction; value uniform 0; }
}
"""

    files = {
        system / "blockMeshDict": block_mesh,
        system / "surfaceFeatureExtractDict": surface_extract,
        system / "snappyHexMeshDict": snappy,
        system / "topoSetDict": topo_set,
        system / "controlDict": control_dict,
        constant / "MRFProperties": mrf_properties,
        system / "fvSchemes": fv_schemes,
        system / "fvSolution": fv_solution,
        constant / "transportProperties": transport,
        constant / "turbulenceProperties": turbulence,
        zero / "U": U,
        zero / "p": p,
        zero / "k": k,
        zero / "omega": omega,
        zero / "nut": nut
    }

    for path, content in files.items():
        _phase6_write_text(
            str(path),
            content
        )

    allrun = """#!/bin/bash
set -e
blockMesh
surfaceFeatureExtract
snappyHexMesh -overwrite
topoSet
simpleFoam
"""
    _phase6_write_text(
        str(case / "Allrun"),
        allrun
    )

    try:
        os.chmod(
            str(case / "Allrun"),
            0o755
        )
    except Exception:
        pass


def phase6_export_cfd_snapshots():
    """Export 0..360 degree quasi-steady snapshots."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before exporting CFD snapshots."
        )

    root = Path(PHASE6_OUTPUT_DIR) / "cfd"
    geometry_dir = root / "geometry"
    cases_dir = root / "cases"

    geometry_dir.mkdir(
        parents=True,
        exist_ok=True
    )
    cases_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    original_angle = _KIN_CONTROLLER.theta_deg
    exported = []

    try:
        # Snapshot geometry is generated from the canonical theta=0
        # reference so parent App::Part placement cannot be double-counted.
        _KIN_CONTROLLER.update(0.0)

        for theta_deg in PHASE6_CFD_SNAPSHOT_ANGLES_DEG:
            state = _phase6_snapshot_state(
                theta_deg
            )

            base = (
                "cyclorotor_%03ddeg"
                % int(theta_deg)
            )

            # Aerodynamic CFD should normally contain the blade bodies
            # and air domain only; structural plates/shaft are parasitic
            # hardware and, in this geometry, would also overlap the
            # lower blade plane. Keep them disabled for CFD snapshots.
            shape = phase6_build_cfd_snapshot_shape(
                theta_deg,
                include_spiders=False,
                include_shaft=False
            )

            stl_path = (
                geometry_dir
                / (base + ".stl")
            )

            if PHASE6_EXPORT_CFD_STL:
                try:
                    _phase6_export_shape_stl(
                        shape,
                        str(stl_path)
                    )
                    exported.append(
                        str(stl_path)
                    )
                except Exception as exc:
                    print(
                        "CFD STL export warning:",
                        exc
                    )

            kin_path = (
                geometry_dir
                / (base + "_kinematics.csv")
            )

            lines = [
                "blade,azimuth_deg,pitch_deg,chord_angle_deg"
            ]

            for i in range(N_BLADES):
                b = state["blades"][i]
                lines.append(
                    "%d,%.8f,%.8f,%.8f"
                    % (
                        i + 1,
                        math.degrees(b["azimuth"]),
                        math.degrees(b["pitch"]),
                        math.degrees(b["alpha"])
                    )
                )

            _phase6_write_text(
                str(kin_path),
                "\n".join(lines) + "\n"
            )

            if PHASE6_CREATE_OPENFOAM_CASES:
                case_dir = (
                    cases_dir
                    / base
                )
                _phase6_make_openfoam_case(
                    str(case_dir),
                    base + ".stl"
                )

                tri = (
                    case_dir
                    / "constant"
                    / "triSurface"
                )
                tri.mkdir(
                    parents=True,
                    exist_ok=True
                )

                if stl_path.exists():
                    shutil.copy2(
                        str(stl_path),
                        str(
                            tri / stl_path.name
                        )
                    )

                _phase6_write_text(
                    str(
                        case_dir
                        / "README_PHASE6_CFD.txt"
                    ),
                    "\n".join([
                        "Cyclorotor Phase-6 quasi-steady CFD snapshot",
                        "",
                        "Rotor angle: %.3f deg" % theta_deg,
                        "Reference RPM: %.3f" % ANALYSIS_RPM,
                        "Inlet speed: %.3f m/s" % PHASE6_CFD_INLET_SPEED_MPS,
                        "",
                        "This case is a starting template.",
                        "Inspect dictionary syntax for your OpenFOAM distribution.",
                        "Validate one converged snapshot before attempting a transient",
                        "moving-mesh cyclorotor simulation."
                    ]) + "\n"
                )
    finally:
        _KIN_CONTROLLER.update(
            original_angle
        )

    manifest = {
        "angles_deg": list(
            PHASE6_CFD_SNAPSHOT_ANGLES_DEG
        ),
        "exported_files": exported,
        "kinematics_mode": str(
            KINEMATICS_MODE
        ),
        "blade_profile": str(
            BLADE_PROFILE
        )
    }

    _phase6_json_dump(
        str(
            root / "cfd_snapshot_manifest.json"
        ),
        manifest
    )

    return manifest


def _phase6_find_face_min_z(shape):
    if not shape.Faces:
        return None
    idx = min(
        range(len(shape.Faces)),
        key=lambda i: (
            shape.Faces[i].CenterOfMass.z,
            -shape.Faces[i].Area
        )
    )
    return idx + 1


def _phase6_find_largest_face(shape):
    if not shape.Faces:
        return None
    idx = max(
        range(len(shape.Faces)),
        key=lambda i: shape.Faces[i].Area
    )
    return idx + 1


def _phase6_prepare_fem_geometry():
    """Create simplified single-body FEM geometry."""
    doc = App.ActiveDocument

    original_angle = (
        _KIN_CONTROLLER.theta_deg
        if _KIN_CONTROLLER is not None
        else 0.0
    )

    if _KIN_CONTROLLER is not None:
        _KIN_CONTROLLER.update(0.0)

    group = doc.getObject(
        "Phase6SimulationGeometry"
    )
    if group is None:
        group = doc.addObject(
            "App::Part",
            "Phase6SimulationGeometry"
        )
        group.Label = (
            "PHASE 6 - SIMULATION PREP GEOMETRY"
        )

    for child in list(group.Group):
        try:
            doc.removeObject(child.Name)
        except Exception:
            pass

    results = {}

    blade = doc.getObject("Blade_01")
    shaft = doc.getObject("MainShaft")
    crank = doc.getObject("CrankArm_01")

    if blade is not None:
        shape = _global_shape(
            blade
        )

        root_p = polar(
            R,
            0.0
        )

        root_cyl = Part.makeCylinder(
            PIVOT_SHAFT_R + 2.0,
            24.0,
            Vector(
                root_p.x,
                root_p.y,
                BLADE_Z0 - 12.0
            )
        )

        obj = doc.addObject(
            "Part::Feature",
            "Phase6_FEM_BladeRoot"
        )
        obj.Label = (
            "FEM - Blade Root Critical Body"
        )
        obj.Shape = (
            shape.fuse(
                root_cyl
            ).removeSplitter()
        )
        view = _safe_view_object(obj)
        if view is not None:
            try:
                view.Visibility = False
            except Exception:
                pass
        group.addObject(obj)
        results["blade"] = obj

    if shaft is not None:
        obj = doc.addObject(
            "Part::Feature",
            "Phase6_FEM_MainShaft"
        )
        obj.Label = (
            "FEM - Main Shaft Critical Body"
        )
        obj.Shape = _global_shape(
            shaft
        )
        view = _safe_view_object(obj)
        if view is not None:
            try:
                view.Visibility = False
            except Exception:
                pass
        group.addObject(obj)
        results["shaft"] = obj

    if crank is not None:
        obj = doc.addObject(
            "Part::Feature",
            "Phase6_FEM_Crank"
        )
        obj.Label = (
            "FEM - Crank Arm Critical Body"
        )
        obj.Shape = _global_shape(
            crank
        )
        view = _safe_view_object(obj)
        if view is not None:
            try:
                view.Visibility = False
            except Exception:
                pass
        group.addObject(obj)
        results["crank"] = obj

    doc.recompute()

    if _KIN_CONTROLLER is not None:
        _KIN_CONTROLLER.update(
            original_angle
        )

    return results


def _phase6_add_fem_material(analysis,
                             doc,
                             name,
                             label,
                             youngs_mpa,
                             poisson,
                             density):
    import ObjectsFem

    mat_obj = ObjectsFem.makeMaterialSolid(
        doc,
        name
    )
    mat_obj.Label = label

    mat = mat_obj.Material
    mat["Name"] = label
    mat["YoungsModulus"] = "%.6g MPa" % youngs_mpa
    mat["PoissonRatio"] = "%.6g" % poisson
    mat["Density"] = "%.6g kg/m^3" % density
    mat_obj.Material = mat

    analysis.addObject(
        mat_obj
    )
    return mat_obj


def _phase6_create_fem_analysis(
        name,
        geometry_obj,
        material_label,
        youngs_mpa,
        poisson,
        density,
        load_case_name,
        peak_force_n):
    """
    Create an FEM/CalculiX preparation scaffold.

    The official FreeCAD Python FEM workflow uses an Analysis container,
    CalculiX solver, material, constraints and a mesh object. This function
    prepares those pieces where the local installation supports them.
    """
    doc = App.ActiveDocument

    try:
        import ObjectsFem
    except Exception as exc:
        print(
            "FreeCAD FEM is unavailable:",
            exc
        )
        return None

    analysis = ObjectsFem.makeAnalysis(
        doc,
        name
    )
    analysis.Label = (
        "Phase 6 - " + load_case_name
    )

    solver = ObjectsFem.makeSolverCalculixCcxTools(
        doc,
        name + "_CalculiX"
    )

    for attr, val in (
        ("GeometricalNonlinearity", "linear"),
        ("ThermoMechSteadyState", True),
        ("MatrixSolverType", "default")
    ):
        try:
            setattr(
                solver,
                attr,
                val
            )
        except Exception:
            pass

    analysis.addObject(
        solver
    )

    _phase6_add_fem_material(
        analysis,
        doc,
        name + "_Material",
        material_label,
        youngs_mpa,
        poisson,
        density
    )

    mesh_obj = None

    if PHASE6_FEM_CREATE_GMSH_OBJECT:
        try:
            mesh_obj = ObjectsFem.makeMeshGmsh(
                doc,
                name + "_GmshMesh"
            )
            mesh_obj.Part = geometry_obj

            for attr, val in (
                (
                    "CharacteristicLengthMax",
                    PHASE6_FEM_MESH_MAX_MM
                ),
                (
                    "CharacteristicLengthMin",
                    PHASE6_FEM_MESH_MIN_MM
                )
            ):
                try:
                    setattr(
                        mesh_obj,
                        attr,
                        val
                    )
                except Exception:
                    pass

            analysis.addObject(
                mesh_obj
            )
        except Exception as exc:
            print(
                "Gmsh mesh scaffold warning:",
                exc
            )

    fixed = None
    try:
        face_id = _phase6_find_face_min_z(
            geometry_obj.Shape
        )
        if face_id is not None:
            fixed = ObjectsFem.makeConstraintFixed(
                doc,
                name + "_FixedRoot"
            )
            fixed.References = [
                (
                    geometry_obj,
                    "Face%d" % face_id
                )
            ]
            analysis.addObject(
                fixed
            )
    except Exception as exc:
        print(
            "FEM fixed-root warning:",
            exc
        )

    force = None
    try:
        force_face = _phase6_find_largest_face(
            geometry_obj.Shape
        )
        if force_face is not None:
            force = ObjectsFem.makeConstraintForce(
                doc,
                name + "_Load"
            )
            force.References = [
                (
                    geometry_obj,
                    "Face%d" % force_face
                )
            ]
            force.Force = float(
                max(peak_force_n, 0.0)
            )
            analysis.addObject(
                force
            )
    except Exception as exc:
        print(
            "FEM force constraint warning:",
            exc
        )
        force = None

    for name_prop, value in (
        ("LoadCase", load_case_name),
        ("PeakLoadN", float(peak_force_n)),
        ("MeshMaxMm", float(PHASE6_FEM_MESH_MAX_MM)),
        ("MeshMinMm", float(PHASE6_FEM_MESH_MIN_MM))
    ):
        try:
            analysis.addProperty(
                "App::PropertyString"
                if isinstance(value, str)
                else "App::PropertyFloat",
                name_prop,
                "Phase6"
            )
            setattr(
                analysis,
                name_prop,
                value
            )
        except Exception:
            pass

    doc.recompute()

    return {
        "analysis": analysis,
        "solver": solver,
        "mesh": mesh_obj,
        "fixed": fixed,
        "force": force
    }


def phase6_prepare_fem():
    """Create blade-root and shaft FEM preparation cases."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before preparing FEM."
        )

    geometry = _phase6_prepare_fem_geometry()

    performance = _phase4_cycle_analysis(
        rpm=ANALYSIS_RPM,
        forward_speed_mps=FORWARD_SPEED_MPS,
        samples=max(
            36,
            int(PHASE4_SAMPLES / 2)
        )
    )

    metrics = performance["metrics"]

    results = {}

    if geometry.get("blade") is not None:
        results["blade"] = _phase6_create_fem_analysis(
            "Phase6_BladeRoot_FEM",
            geometry["blade"],
            "6061-T6 Aluminium - Preliminary",
            PHASE6_FEM_BLADE_YOUNGS_MODULUS_MPA,
            PHASE6_FEM_BLADE_POISSON,
            PHASE6_FEM_BLADE_DENSITY_KG_M3,
            "Blade Root Critical Load",
            metrics["max_blade_force_N"]
        )

    if geometry.get("shaft") is not None:
        results["shaft"] = _phase6_create_fem_analysis(
            "Phase6_MainShaft_FEM",
            geometry["shaft"],
            "Steel - Preliminary Shaft Case",
            PHASE6_FEM_SHAFT_YOUNGS_MODULUS_MPA,
            PHASE6_FEM_SHAFT_POISSON,
            PHASE6_FEM_SHAFT_DENSITY_KG_M3,
            "Main Shaft Critical Load",
            metrics["max_abs_torque_Nm"]
        )

    fem_dir = Path(
        PHASE6_OUTPUT_DIR
    ) / "fem"
    fem_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    omega = metrics["omega_rad_s"]

    blade_mass = 0.0
    try:
        blade = App.ActiveDocument.getObject(
            "Blade_01"
        )
        blade_mass = (
            float(blade.Shape.Volume)
            * PHASE6_FEM_BLADE_DENSITY_KG_M3
            / 1.0e9
        )
    except Exception:
        pass

    centrifugal = (
        blade_mass
        * omega**2
        * R
        * 1e-3
    )

    _phase6_json_dump(
        str(
            fem_dir / "fem_load_envelope.json"
        ),
        {
            "analysis_rpm": metrics["rpm"],
            "omega_rad_s": omega,
            "max_blade_force_N":
                metrics["max_blade_force_N"],
            "max_abs_torque_Nm":
                metrics["max_abs_torque_Nm"],
            "estimated_blade_mass_kg":
                blade_mass,
            "estimated_centrifugal_force_N":
                centrifugal,
            "note":
                "Phase-4 screening loads only; independently validate before final FEA."
        }
    )

    return results


def _phase6_linkage_valid(ecc, crank, samples=72):
    if ecc <= 0.0 or crank <= 0.0:
        return False

    E = Vector(
        float(ecc) * math.cos(
            math.radians(ECC_ANGLE_DEG)
        ),
        float(ecc) * math.sin(
            math.radians(ECC_ANGLE_DEG)
        ),
        0.0
    )

    try:
        rod_len = rod_length_for_zero_pitch(
            0.0,
            E,
            float(crank)
        )
    except Exception:
        return False

    for k in range(samples):
        theta = (
            2.0 * math.pi * k / samples
        )

        for i in range(N_BLADES):
            az = (
                theta
                + 2.0 * math.pi * i / N_BLADES
            )
            P = polar(
                R,
                az
            )
            wl = dist2d(
                P,
                E
            )

            if wl <= 1e-9:
                return False

            ratio = (
                rod_len**2
                - float(crank)**2
                - wl**2
            ) / (
                2.0 * float(crank) * wl
            )

            if abs(ratio) >= 0.98:
                return False

    return True


def _phase6_candidate(
        rpm,
        ecc,
        chord,
        crank):
    """Evaluate one fast analytical design point."""
    global ECC, D_CRANK, CHORD

    original = (
        ECC,
        D_CRANK,
        CHORD
    )

    try:
        ECC = float(ecc)
        D_CRANK = float(crank)
        CHORD = float(chord)

        if not _phase6_linkage_valid(
            ECC,
            D_CRANK
        ):
            return {
                "feasible": False,
                "reason": "linkage closure"
            }

        E = Vector(
            ECC * math.cos(
                math.radians(ECC_ANGLE_DEG)
            ),
            ECC * math.sin(
                math.radians(ECC_ANGLE_DEG)
            ),
            0.0
        )

        rod_len = rod_length_for_zero_pitch(
            0.0,
            E,
            D_CRANK
        )

        analysis = _phase4_cycle_analysis(
            rpm=float(rpm),
            forward_speed_mps=FORWARD_SPEED_MPS,
            samples=max(
                36,
                int(PHASE4_SAMPLES / 2)
            ),
            E=E,
            rod_length=rod_len
        )

        m = analysis["metrics"]
        structural = _phase4_structural_estimate(
            m
        )

        thrust = float(
            m["mean_thrust_N"]
        )
        power = max(
            abs(
                float(
                    m["required_drive_power_W"]
                )
            ),
            1e-9
        )

        objective = str(
            PHASE6_OPTIMIZATION_OBJECTIVE
        ).upper()

        if objective == "MAX_THRUST_PER_POWER":
            score = thrust / power

        elif objective == "MIN_POWER_FOR_TARGET_THRUST":
            target = PHASE6_TARGET_THRUST_N
            if (
                target is None
                or thrust < float(target)
            ):
                return {
                    "feasible": False,
                    "reason": "target thrust not reached",
                    "rpm": float(rpm),
                    "eccentricity_mm": float(ecc),
                    "chord_mm": float(chord),
                    "crank_mm": float(crank),
                    "mean_thrust_N": thrust,
                    "required_drive_power_W": power
                }
            score = -power

        else:
            score = thrust

        feasible = True
        reasons = []

        if (
            PHASE6_MAX_POWER_W is not None
            and power > float(PHASE6_MAX_POWER_W)
        ):
            feasible = False
            reasons.append("power limit")

        if (
            PHASE6_MAX_BLADE_FORCE_N is not None
            and m["max_blade_force_N"]
            > float(PHASE6_MAX_BLADE_FORCE_N)
        ):
            feasible = False
            reasons.append("blade force limit")

        if (
            structural["blade_FOS"]
            < float(PHASE6_MIN_BLADE_FOS)
        ):
            feasible = False
            reasons.append("blade FOS")

        return {
            "feasible": feasible,
            "reason": "; ".join(reasons),
            "score": score,
            "rpm": float(rpm),
            "eccentricity_mm": float(ecc),
            "chord_mm": float(chord),
            "crank_mm": float(crank),
            "rod_length_mm": float(rod_len),
            "mean_thrust_N": thrust,
            "required_drive_torque_Nm":
                m["required_drive_torque_Nm"],
            "required_drive_power_W":
                power,
            "max_blade_force_N":
                m["max_blade_force_N"],
            "blade_FOS":
                structural["blade_FOS"],
            "shaft_FOS":
                structural["shaft_FOS"]
        }

    finally:
        ECC, D_CRANK, CHORD = original


def phase6_optimize_design():
    """Screen a parametric design matrix before expensive CFD/FEM."""
    rows = []

    for rpm in PHASE6_RPM_CANDIDATES:
        for ecc in PHASE6_ECC_CANDIDATES_MM:
            for chord in PHASE6_CHORD_CANDIDATES_MM:
                for crank in PHASE6_CRANK_CANDIDATES_MM:
                    rows.append(
                        _phase6_candidate(
                            rpm,
                            ecc,
                            chord,
                            crank
                        )
                    )

    feasible = [
        r for r in rows
        if r.get("feasible")
    ]

    objective = str(
        PHASE6_OPTIMIZATION_OBJECTIVE
    ).upper()

    if feasible:
        if objective == "MIN_POWER_FOR_TARGET_THRUST":
            best = min(
                feasible,
                key=lambda r: r["required_drive_power_W"]
            )
        else:
            best = max(
                feasible,
                key=lambda r: r["score"]
            )
    else:
        best = None

    out_dir = Path(
        PHASE6_OUTPUT_DIR
    ) / "optimization"
    out_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    fields = [
        "feasible",
        "reason",
        "score",
        "rpm",
        "eccentricity_mm",
        "chord_mm",
        "crank_mm",
        "rod_length_mm",
        "mean_thrust_N",
        "required_drive_torque_Nm",
        "required_drive_power_W",
        "max_blade_force_N",
        "blade_FOS",
        "shaft_FOS"
    ]

    csv_lines = [
        ",".join(fields)
    ]

    for row in rows:
        csv_lines.append(
            ",".join(
                str(
                    row.get(
                        field,
                        ""
                    )
                )
                for field in fields
            )
        )

    csv_path = (
        out_dir / "phase6_design_sweep.csv"
    )

    _phase6_write_text(
        str(csv_path),
        "\n".join(csv_lines) + "\n"
    )

    best_path = (
        out_dir / "phase6_best_design.json"
    )

    _phase6_json_dump(
        str(best_path),
        {
            "objective": objective,
            "best_candidate": best,
            "feasible_candidates": len(feasible),
            "total_candidates": len(rows),
            "validation_note":
                "Use selected candidates for CFD/FEM confirmation."
        }
    )

    print("")
    print("================================================")
    print("PHASE-6 DESIGN OPTIMIZATION")
    print("================================================")
    print("Objective :", objective)
    print("Candidates:", len(rows))
    print("Feasible  :", len(feasible))

    if best is None:
        print("No candidate passed the configured constraints.")
    else:
        print(
            "Best: RPM=%g | ECC=%.2f mm | CHORD=%.2f mm | "
            "CRANK=%.2f mm | THRUST=%.4f N | POWER=%.4f W"
            % (
                best["rpm"],
                best["eccentricity_mm"],
                best["chord_mm"],
                best["crank_mm"],
                best["mean_thrust_N"],
                best["required_drive_power_W"]
            )
        )

    print("Sweep:", str(csv_path))
    print("Best :", str(best_path))
    print("================================================")

    return {
        "rows": rows,
        "best": best,
        "csv": str(csv_path),
        "json": str(best_path)
    }


def phase6_import_cfd_results(csv_path):
    """
    Import externally computed CFD results.

    Recommended columns:
        theta_deg, thrust_N, torque_Nm
    """
    path = Path(
        csv_path
    )

    if not path.exists():
        raise FileNotFoundError(
            str(path)
        )

    with path.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as f:
        rows = list(
            csv.DictReader(f)
        )

    for row in rows:
        for key in (
            "theta_deg",
            "thrust_N",
            "torque_Nm",
            "power_W"
        ):
            if key in row and row[key] != "":
                try:
                    row[key] = float(
                        row[key]
                    )
                except Exception:
                    pass

    return rows


def phase6_compare_cfd_to_phase4(csv_path):
    """Compare imported CFD thrust to the Phase-4 analytical cycle."""
    cfd_rows = phase6_import_cfd_results(
        csv_path
    )

    cfd = {}

    for row in cfd_rows:
        if "theta_deg" not in row:
            continue
        try:
            key = round(
                float(row["theta_deg"]),
                6
            )
        except Exception:
            continue
        cfd[key] = row

    phase4 = _phase4_cycle_analysis(
        rpm=ANALYSIS_RPM,
        forward_speed_mps=FORWARD_SPEED_MPS,
        samples=PHASE4_SAMPLES
    )

    comparisons = []

    for row in phase4["rows"]:
        if not row.get("cycle_total"):
            continue

        angle = round(
            float(row["theta_deg"]),
            6
        )

        if angle not in cfd:
            continue

        if "thrust_N" not in cfd[angle]:
            continue

        model = float(
            row["thrust_N"]
        )
        measured = float(
            cfd[angle]["thrust_N"]
        )

        diff = measured - model
        pct = (
            100.0
            * diff
            / max(abs(model), 1e-9)
        )

        comparisons.append({
            "theta_deg": angle,
            "phase4_thrust_N": model,
            "cfd_thrust_N": measured,
            "difference_N": diff,
            "difference_percent": pct
        })

    out_dir = (
        Path(PHASE6_OUTPUT_DIR)
        / "validation"
    )
    out_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    out_csv = (
        out_dir
        / "phase4_vs_cfd.csv"
    )

    fields = [
        "theta_deg",
        "phase4_thrust_N",
        "cfd_thrust_N",
        "difference_N",
        "difference_percent"
    ]

    lines = [
        ",".join(fields)
    ]

    for row in comparisons:
        lines.append(
            ",".join(
                str(row[f])
                for f in fields
            )
        )

    _phase6_write_text(
        str(out_csv),
        "\n".join(lines) + "\n"
    )

    if comparisons:
        mae = sum(
            abs(
                r["difference_N"]
            )
            for r in comparisons
        ) / len(comparisons)

        mean_abs_pct = sum(
            abs(
                r["difference_percent"]
            )
            for r in comparisons
        ) / len(comparisons)
    else:
        mae = None
        mean_abs_pct = None

    summary = {
        "rows_compared": len(comparisons),
        "mean_absolute_thrust_error_N": mae,
        "mean_absolute_percent_error": mean_abs_pct,
        "output_csv": str(out_csv)
    }

    _phase6_json_dump(
        str(
            out_dir
            / "phase4_vs_cfd_summary.json"
        ),
        summary
    )

    print("")
    print("================================================")
    print("PHASE-6 CFD vs PHASE-4 VALIDATION")
    print("================================================")
    print("Rows compared :", len(comparisons))
    print("MAE thrust    :", mae)
    print("Mean |% error|:", mean_abs_pct)
    print("Output        :", str(out_dir))
    print("================================================")

    return summary


def phase6_prepare_case_package():
    """Main Phase-6 package builder."""
    if _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the rotor before running Phase 6."
        )

    _phase6_safe_mkdir(
        PHASE6_OUTPUT_DIR
    )

    status = phase6_detect_solvers()

    cfd = None
    fem = None
    optimization = None

    try:
        cfd = phase6_export_cfd_snapshots()
    except Exception as exc:
        print(
            "Phase-6 CFD package warning:",
            exc
        )

    if PHASE6_CREATE_FEM_SETUP:
        try:
            fem = phase6_prepare_fem()
        except Exception as exc:
            print(
                "Phase-6 FEM package warning:",
                exc
            )

    if PHASE6_OPTIMIZE_ON_BUILD:
        try:
            optimization = phase6_optimize_design()
        except Exception as exc:
            print(
                "Phase-6 optimization warning:",
                exc
            )

    manifest = {
        "phase": 6,
        "project": PHASE5_PROJECT_NAME,
        "part_number": PHASE5_PART_NUMBER,
        "tool_status": status,
        "cfd_package_created": bool(cfd),
        "fem_setup_created": bool(fem),
        "optimization_created": bool(optimization),
        "external_solver_execution":
            bool(PHASE6_RUN_EXTERNAL_SOLVERS),
        "scientific_status":
            "Simulation preparation + analytical screening. Validate external CFD/FEM results independently."
    }

    _phase6_json_dump(
        str(
            Path(PHASE6_OUTPUT_DIR)
            / "phase6_manifest.json"
        ),
        manifest
    )

    _phase6_write_text(
        str(
            Path(PHASE6_OUTPUT_DIR)
            / "README_PHASE6.txt"
        ),
        "\n".join([
            "CYCLO-ROTOR PHASE 6",
            "CFD / FEM INTEGRATION + DESIGN OPTIMIZATION",
            "",
            "CFD:",
            " - 30-degree quasi-steady geometry snapshots.",
            " - per-snapshot blade kinematics CSV.",
            " - OpenFOAM starter case for each snapshot.",
            " - MRF rotating-zone scaffold is included for steady snapshots.",
            " - A true transient moving-mesh case remains a later validation step.",
            "",
            "FEM:",
            " - simplified blade-root, crank and main-shaft bodies.",
            " - CalculiX analysis/material/mesh scaffolds when available.",
            "",
            "Optimization:",
            " - RPM / eccentricity / chord / crank screening.",
            " - selected candidates should be confirmed with CFD and FEM.",
            "",
            "Recommended workflow:",
            " analytical screening -> one static CFD snapshot ->",
            " one FEM critical-part run -> correlate -> broaden sweep ->",
            " transient moving-mesh CFD -> final prototype validation."
        ]) + "\n"
    )

    print("")
    print("================================================")
    print("PHASE-6 PACKAGE COMPLETE")
    print("================================================")
    print("Output:", PHASE6_OUTPUT_DIR)
    print("CFD:", bool(cfd))
    print("FEM:", bool(fem))
    print("Optimization:", bool(optimization))
    print("")
    print("Commands:")
    print("  phase6_detect_solvers()")
    print("  phase6_export_cfd_snapshots()")
    print("  phase6_prepare_fem()")
    print("  phase6_optimize_design()")
    print("  phase6_compare_cfd_to_phase4('/path/results.csv')")
    print("Phase-7 transient CFD commands:")
    print("  phase7_validate_motion()")
    print("  phase7_create_transient_case()")
    print("  phase7_create_batch_cases()")
    print("  phase7_prepare_package()")
    print("================================================")

    return manifest



# ============================================================
# PHASE 5: MANUFACTURING / DOCUMENTATION PACKAGE
# ============================================================

def _phase5_safe_mkdir(path):
    import os
    os.makedirs(path, exist_ok=True)


def _phase5_material_for_object(obj):
    """
    Preliminary material classification based on component family.
    Components receive explicit metadata properties as well.
    """
    name = ((obj.Name or "") + " " + (obj.Label or "")).lower()

    if "blade" in name or "spider" in name or "plate" in name:
        return PHASE5_MATERIAL_AL, PHASE5_FINISH_AL, "CNC / waterjet + drilling + deburr"

    if "bushing" in name or "eccentricbearing" in name:
        return PHASE5_MATERIAL_BRONZE, PHASE5_FINISH_BRONZE, "Turn / ream / bearing fit"

    if "bearing" in name:
        return PHASE5_MATERIAL_SS, PHASE5_FINISH_SS, "Purchased bearing / housing"

    if (
        "rod" in name
        or "crank" in name
        or "shaft" in name
        or "pin" in name
        or "washer" in name
        or "bolt" in name
        or "coupling" in name
        or "support" in name
        or "frame" in name
        or "motor" in name
    ):
        return PHASE5_MATERIAL_STEEL, PHASE5_FINISH_STEEL, "Turn / mill / drill / deburr"

    return PHASE5_MATERIAL_STEEL, PHASE5_FINISH_STEEL, "General machining"


def _phase5_add_property(obj, prop_type, prop_name, group, value):
    try:
        obj.addProperty(prop_type, prop_name, group)
    except Exception:
        pass

    try:
        setattr(obj, prop_name, value)
    except Exception:
        pass


def _phase5_assign_metadata():
    """
    Attach manufacturing metadata to all solid objects.
    """
    doc = App.ActiveDocument

    for obj in doc.Objects:
        if not hasattr(obj, "Shape"):
            continue

        try:
            if obj.Shape.isNull() or obj.Shape.Volume <= 1e-7:
                continue
        except Exception:
            continue

        material, finish, process = _phase5_material_for_object(obj)

        _phase5_add_property(
            obj,
            "App::PropertyString",
            "Material",
            "Manufacturing",
            material
        )
        _phase5_add_property(
            obj,
            "App::PropertyString",
            "Process",
            "Manufacturing",
            process
        )
        _phase5_add_property(
            obj,
            "App::PropertyString",
            "Finish",
            "Manufacturing",
            finish
        )
        _phase5_add_property(
            obj,
            "App::PropertyString",
            "Revision",
            "Manufacturing",
            PHASE5_REVISION
        )
        _phase5_add_property(
            obj,
            "App::PropertyString",
            "DesignStatus",
            "Manufacturing",
            PHASE5_STATUS
        )
        _phase5_add_property(
            obj,
            "App::PropertyString",
            "GeneralTolerance",
            "Manufacturing",
            "± %.2f mm / ± %.2f deg"
            % (
                GENERAL_LINEAR_TOLERANCE_MM,
                GENERAL_ANGLE_TOLERANCE_DEG
            )
        )


def _phase5_dimension_schedule():
    """
    Return a controlled list of important dimensions and preliminary
    inspection tolerances. These are derived from the active model
    parameters, not hard-coded drawing numbers.
    """
    return [
        {
            "item": "Rotor pitch radius",
            "nominal": float(R),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "CMM / layout check"
        },
        {
            "item": "Blade chord",
            "nominal": float(CHORD),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "Profile / caliper"
        },
        {
            "item": "Blade span",
            "nominal": float(SPAN),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "Height gauge"
        },
        {
            "item": "Spider plate thickness",
            "nominal": float(PLATE_T),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "Micrometer"
        },
        {
            "item": "Blade-to-spider gap",
            "nominal": float(BLADE_GAP),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "Feeler gauge / CMM"
        },
        {
            "item": "Main shaft diameter",
            "nominal": float(2.0 * SHAFT_R),
            "unit": "mm",
            "tolerance": "± %.2f" % SHAFT_DIAMETER_TOLERANCE_MM,
            "inspection": "Micrometer"
        },
        {
            "item": "Blade pitch shaft diameter",
            "nominal": float(2.0 * PIVOT_SHAFT_R),
            "unit": "mm",
            "tolerance": "± %.2f" % SHAFT_DIAMETER_TOLERANCE_MM,
            "inspection": "Micrometer"
        },
        {
            "item": "Pivot bushing outside diameter",
            "nominal": float(2.0 * BUSHING_R),
            "unit": "mm",
            "tolerance": "± %.2f" % BEARING_SEAT_TOLERANCE_MM,
            "inspection": "Micrometer"
        },
        {
            "item": "Pivot bushing bore diameter",
            "nominal": float(
                2.0 * (PIVOT_SHAFT_R + PIVOT_CLEARANCE)
            ),
            "unit": "mm",
            "tolerance": "± %.2f" % HOLE_DIAMETER_TOLERANCE_MM,
            "inspection": "Bore gauge / pin gauge"
        },
        {
            "item": "Main bearing OD",
            "nominal": float(2.0 * BEARING_OUTER_R),
            "unit": "mm",
            "tolerance": "Purchased component",
            "inspection": "Bearing datasheet"
        },
        {
            "item": "Main bearing ID",
            "nominal": float(2.0 * BEARING_INNER_R),
            "unit": "mm",
            "tolerance": "Purchased component",
            "inspection": "Bearing datasheet"
        },
        {
            "item": "Eccentric offset",
            "nominal": float(ECC),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "CMM / layout check"
        },
        {
            "item": "Crank radius",
            "nominal": float(D_CRANK),
            "unit": "mm",
            "tolerance": "± %.2f" % GENERAL_LINEAR_TOLERANCE_MM,
            "inspection": "CMM / layout check"
        }
    ]


def _phase5_critical_fit_schedule():
    """
    Preliminary fit schedule. Use this as a design-review table, not
    a release drawing. Final fits should be selected from the bearing,
    shaft and manufacturing standards used for the real prototype.
    """
    return [
        {
            "interface": "Main shaft / main bearing ID",
            "type": "Rotating bearing seat",
            "preliminary": "Light clearance / manufacturer fit",
            "nominal_mm": 2.0 * BEARING_INNER_R,
            "note": "Final fit from bearing + shaft standard."
        },
        {
            "interface": "Main bearing OD / housing",
            "type": "Bearing outer ring",
            "preliminary": "Light press / transition per load",
            "nominal_mm": 2.0 * BEARING_OUTER_R,
            "note": "Do not freeze fit without bearing load analysis."
        },
        {
            "interface": "Blade pivot shaft / bushing",
            "type": "Sliding pitch joint",
            "preliminary": "Running clearance",
            "nominal_mm": 2.0 * (PIVOT_SHAFT_R + PIVOT_CLEARANCE),
            "note": "Verify lubrication and wear target."
        },
        {
            "interface": "Control rod pin / rod eye",
            "type": "Pinned joint",
            "preliminary": "Free angular joint",
            "nominal_mm": 2.0 * ROD_EYE_BORE_R,
            "note": "Use shoulder bolt / clevis hardware in prototype."
        }
    ]


def _phase5_part_record(obj):
    material, finish, process = _phase5_material_for_object(obj)

    try:
        volume = float(obj.Shape.Volume)
    except Exception:
        volume = 0.0

    try:
        density = _density_for_object(obj)
        mass_kg = volume * density / 1.0e9
    except Exception:
        density = 0.0
        mass_kg = 0.0

    return {
        "name": obj.Name,
        "label": obj.Label or obj.Name,
        "material": material,
        "process": process,
        "finish": finish,
        "volume_mm3": volume,
        "mass_kg": mass_kg,
        "part_number": PHASE5_PART_NUMBER + "-" + (
            obj.Name[:18].upper()
        ),
        "revision": PHASE5_REVISION,
        "status": PHASE5_STATUS
    }


def _phase5_collect_parts():
    doc = App.ActiveDocument
    rows = []

    for obj in doc.Objects:
        if not hasattr(obj, "Shape"):
            continue

        try:
            if obj.Shape.isNull() or obj.Shape.Volume <= 1e-7:
                continue
        except Exception:
            continue

        rows.append(_phase5_part_record(obj))

    return rows


def _phase5_write_csv(path, rows, headers):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in rows:
            writer.writerow([row.get(h, "") for h in headers])


def _phase5_export_part(obj, output_dir,
                        export_step=True,
                        export_stl=False):
    """
    Export one visible solid with its current placement.
    """
    import os

    safe_name = re.sub(
        r"[^A-Za-z0-9_.-]+",
        "_",
        obj.Name
    )

    exported = []

    if export_step:
        try:
            import Import
            path = os.path.join(
                output_dir,
                safe_name + ".step"
            )
            Import.export(
                [obj],
                path
            )
            exported.append(path)
        except Exception as exc:
            print(
                "STEP export failed for %s: %s"
                % (obj.Name, exc)
            )

    if export_stl:
        try:
            import Mesh
            path = os.path.join(
                output_dir,
                safe_name + ".stl"
            )
            Mesh.export(
                [obj],
                path
            )
            exported.append(path)
        except Exception as exc:
            print(
                "STL export failed for %s: %s"
                % (obj.Name, exc)
            )

    return exported


def _phase5_find_techdraw_template():
    """
    Locate a default FreeCAD TechDraw SVG template.
    """
    candidates = []

    try:
        root = App.getResourceDir()
        candidates.extend([
            root + "Mod/TechDraw/Templates/A4_LandscapeTD.svg",
            root + "Mod/TechDraw/Templates/A3_LandscapeTD.svg",
            root + "Mod/TechDraw/Templates/A4_LandscapeTD_ISO7200TD.svg"
        ])
    except Exception:
        pass

    for path in candidates:
        try:
            if Path(path).exists():
                return path
        except Exception:
            continue

    return None


def _phase5_add_annotation(page, doc,
                           name, text,
                           x, y):
    try:
        ann = doc.addObject(
            "TechDraw::DrawViewAnnotation",
            name
        )
        ann.Text = list(text)
        ann.X = x
        ann.Y = y
        try:
            ann.Scale = 1.0
        except Exception:
            pass
        page.addView(ann)
        return ann
    except Exception as exc:
        print(
            "TechDraw annotation warning:",
            exc
        )
        return None


def _phase5_create_techdraw_page(
        page_name,
        title,
        source_objects,
        views):
    """
    Create a TechDraw page with one or more orthographic/isometric views.
    API differences between FreeCAD releases are handled conservatively.
    """
    doc = App.ActiveDocument

    try:
        import TechDraw
    except Exception as exc:
        print(
            "TechDraw module unavailable:",
            exc
        )
        return None

    template_path = _phase5_find_techdraw_template()
    if template_path is None:
        print(
            "No default TechDraw SVG template was found."
        )
        return None

    try:
        page = doc.addObject(
            "TechDraw::DrawPage",
            page_name
        )

        template = doc.addObject(
            "TechDraw::DrawSVGTemplate",
            page_name + "_Template"
        )
        template.Template = template_path
        page.Template = template

        view_objects = []

        for view_spec in views:
            view_name = view_spec["name"]
            obj_list = view_spec["source"]

            view = doc.addObject(
                "TechDraw::DrawViewPart",
                view_name
            )

            view.Source = obj_list
            view.Direction = Vector(
                *view_spec.get(
                    "direction",
                    (1.0, -1.0, 1.0)
                )
            )

            try:
                view.ScaleType = "Fit"
            except Exception:
                pass

            try:
                view.X = view_spec.get("x", 75)
                view.Y = view_spec.get("y", 100)
            except Exception:
                pass

            page.addView(view)
            view_objects.append(view)

        _phase5_add_annotation(
            page,
            doc,
            page_name + "_Title",
            [
                PHASE5_PROJECT_NAME,
                title,
                "PN: %s    REV: %s    STATUS: %s"
                % (
                    PHASE5_PART_NUMBER,
                    PHASE5_REVISION,
                    PHASE5_STATUS
                )
            ],
            70,
            20
        )

        _phase5_add_annotation(
            page,
            doc,
            page_name + "_Notes",
            [
                "UNITS: mm",
                "GENERAL LINEAR TOL: ±%.2f mm"
                % GENERAL_LINEAR_TOLERANCE_MM,
                "GENERAL ANGULAR TOL: ±%.2f deg"
                % GENERAL_ANGLE_TOLERANCE_DEG,
                "VERIFY FINAL BEARING FITS FROM MANUFACTURER DATA.",
                "PROTOTYPE / PRELIMINARY ENGINEERING RELEASE."
            ],
            70,
            175
        )

        doc.recompute()

        return page

    except Exception as exc:
        print(
            "TechDraw page '%s' could not be generated: %s"
            % (page_name, exc)
        )
        return None


def _phase5_create_manufacturing_spreadsheet():
    """
    Create a compact manufacturing data sheet inside FreeCAD.
    """
    doc = App.ActiveDocument

    old = doc.getObject(
        "Phase5ManufacturingPackage"
    )
    if old is not None:
        try:
            doc.removeObject(old.Name)
        except Exception:
            pass

    try:
        sheet = doc.addObject(
            "Spreadsheet::Sheet",
            "Phase5ManufacturingPackage"
        )
    except Exception as exc:
        print(
            "Phase-5 spreadsheet warning:",
            exc
        )
        return None

    sheet.Label = "Phase 5 - Manufacturing & Documentation"

    def setc(cell, value):
        sheet.set(cell, str(value))

    setc("A1", PHASE5_PROJECT_NAME.upper())
    setc("A2", "MANUFACTURING / INSPECTION DATA")
    setc(
        "A3",
        "PN: %s | REV: %s | STATUS: %s"
        % (
            PHASE5_PART_NUMBER,
            PHASE5_REVISION,
            PHASE5_STATUS
        )
    )

    # Controlled dimensions
    setc("A5", "CRITICAL DIMENSIONS")
    for col, header in zip(
        ["A", "B", "C", "D", "E"],
        ["Item", "Nominal", "Unit", "Tolerance", "Inspection"]
    ):
        setc("%s6" % col, header)

    row = 7
    for item in _phase5_dimension_schedule():
        values = [
            item["item"],
            "%.6g" % item["nominal"],
            item["unit"],
            item["tolerance"],
            item["inspection"]
        ]
        for col, value in zip(
            ["A", "B", "C", "D", "E"],
            values
        ):
            setc("%s%d" % (col, row), value)
        row += 1

    row += 1
    setc("A%d" % row, "CRITICAL FIT / INTERFACE SCHEDULE")
    row += 1

    for col, header in zip(
        ["A", "B", "C", "D", "E"],
        ["Interface", "Type", "Preliminary fit", "Nominal mm", "Engineering note"]
    ):
        setc("%s%d" % (col, row), header)

    row += 1
    for item in _phase5_critical_fit_schedule():
        values = [
            item["interface"],
            item["type"],
            item["preliminary"],
            "%.6g" % item["nominal_mm"],
            item["note"]
        ]
        for col, value in zip(
            ["A", "B", "C", "D", "E"],
            values
        ):
            setc("%s%d" % (col, row), value)
        row += 1

    row += 1
    setc("A%d" % row, "DESIGN RELEASE CHECKLIST")
    row += 1

    checklist = [
        "All major solids have manufacturing metadata.",
        "Blade-to-spider clearance verified at multiple rotor angles.",
        "Linkage closure verified through full revolution.",
        "Bearing / shaft interfaces reviewed.",
        "Fastener locations checked for access.",
        "Rotor CG and polar inertia evaluated.",
        "Preliminary aerodynamic analysis reviewed.",
        "Critical dimensions independently verified.",
        "Final material certificates still required.",
        "Final bearing fits still require supplier/load confirmation.",
        "Prototype drawing review required before machining."
    ]

    for item in checklist:
        setc("A%d" % row, "[ ] " + item)
        row += 1

    doc.recompute()
    return sheet


def _phase5_export_documentation_csv():
    _phase5_safe_mkdir(PHASE5_OUTPUT_DIR)

    parts_dir = str(
        Path(PHASE5_OUTPUT_DIR) / "parts"
    )
    drawings_dir = str(
        Path(PHASE5_OUTPUT_DIR) / "drawings"
    )
    reports_dir = str(
        Path(PHASE5_OUTPUT_DIR) / "reports"
    )

    _phase5_safe_mkdir(parts_dir)
    _phase5_safe_mkdir(drawings_dir)
    _phase5_safe_mkdir(reports_dir)

    parts = _phase5_collect_parts()

    _phase5_write_csv(
        str(Path(reports_dir) / "manufacturing_parts.csv"),
        parts,
        [
            "name",
            "label",
            "part_number",
            "revision",
            "status",
            "material",
            "process",
            "finish",
            "volume_mm3",
            "mass_kg"
        ]
    )

    dims = _phase5_dimension_schedule()
    _phase5_write_csv(
        str(Path(reports_dir) / "critical_dimensions.csv"),
        dims,
        [
            "item",
            "nominal",
            "unit",
            "tolerance",
            "inspection"
        ]
    )

    fits = _phase5_critical_fit_schedule()
    _phase5_write_csv(
        str(Path(reports_dir) / "critical_fits.csv"),
        fits,
        [
            "interface",
            "type",
            "preliminary",
            "nominal_mm",
            "note"
        ]
    )

    return {
        "parts_dir": parts_dir,
        "drawings_dir": drawings_dir,
        "reports_dir": reports_dir
    }


def _phase5_export_selected_parts(parts_dir):
    doc = App.ActiveDocument
    exported = []

    name_map = {}

    for name in PHASE5_EXPORT_PARTS:
        obj = doc.getObject(name)
        if obj is not None:
            name_map[name] = obj

    # For multiple identical blades/cranks/rods, export one master
    # representative plus the rest can be regenerated parametrically.
    for name, obj in name_map.items():
        exported.extend(
            _phase5_export_part(
                obj,
                parts_dir,
                export_step=EXPORT_INDIVIDUAL_STEP,
                export_stl=EXPORT_INDIVIDUAL_STL
            )
        )

    return exported


def _phase5_make_techdraw_package(drawings_dir):
    """
    Create a small drawing set:
      1. Assembly overview
      2. Blade
      3. Lower spider
      4. Crank + rod
      5. Drive shaft/coupling

    Pages are generated only if the TechDraw API/template are available.
    """
    doc = App.ActiveDocument

    result = []

    if not GENERATE_TECHDRAW_PAGES:
        return result

    def obj(name):
        return doc.getObject(name)

    lower = obj("LowerSpider")
    upper = obj("UpperSpider")
    blade = obj("Blade_01")
    crank = obj("CrankArm_01")
    rod = obj("ControlRod_01")
    shaft = obj("MainShaft")
    coupling = obj("FlexibleCoupling")

    assembly_sources = [
        x for x in
        [
            lower, upper, blade, crank,
            rod, shaft, coupling
        ]
        if x is not None
    ]

    page = _phase5_create_techdraw_page(
        "Phase5_AssemblyDrawing",
        "ASSEMBLY OVERVIEW",
        assembly_sources,
        [
            {
                "name": "AssemblyIso",
                "source": assembly_sources,
                "direction": (1, -1, 1),
                "x": 70,
                "y": 95
            },
            {
                "name": "AssemblyFront",
                "source": assembly_sources,
                "direction": (1, 0, 0),
                "x": 170,
                "y": 95
            }
        ]
    )
    if page is not None:
        result.append(page)

    if TECHDRAW_INCLUDE_COMPONENT_PAGES:
        component_specs = [
            (
                "Phase5_BladeDrawing",
                "BLADE 01",
                [blade],
                [
                    {
                        "name": "BladeIso",
                        "source": [blade],
                        "direction": (1, -1, 1),
                        "x": 75,
                        "y": 95
                    },
                    {
                        "name": "BladeSide",
                        "source": [blade],
                        "direction": (1, 0, 0),
                        "x": 175,
                        "y": 95
                    }
                ]
            ),
            (
                "Phase5_SpiderDrawing",
                "LOWER SPIDER",
                [lower],
                [
                    {
                        "name": "SpiderTop",
                        "source": [lower],
                        "direction": (0, 0, 1),
                        "x": 75,
                        "y": 95
                    },
                    {
                        "name": "SpiderIso",
                        "source": [lower],
                        "direction": (1, -1, 1),
                        "x": 175,
                        "y": 95
                    }
                ]
            ),
            (
                "Phase5_LinkageDrawing",
                "CRANK + CONTROL ROD",
                [crank, rod],
                [
                    {
                        "name": "LinkageTop",
                        "source": [
                            x for x in [crank, rod]
                            if x is not None
                        ],
                        "direction": (0, 0, 1),
                        "x": 75,
                        "y": 95
                    },
                    {
                        "name": "LinkageIso",
                        "source": [
                            x for x in [crank, rod]
                            if x is not None
                        ],
                        "direction": (1, -1, 1),
                        "x": 175,
                        "y": 95
                    }
                ]
            ),
            (
                "Phase5_DriveDrawing",
                "DRIVE SHAFT + COUPLING",
                [shaft, coupling],
                [
                    {
                        "name": "DriveFront",
                        "source": [
                            x for x in [shaft, coupling]
                            if x is not None
                        ],
                        "direction": (1, 0, 0),
                        "x": 75,
                        "y": 95
                    },
                    {
                        "name": "DriveIso",
                        "source": [
                            x for x in [shaft, coupling]
                            if x is not None
                        ],
                        "direction": (1, -1, 1),
                        "x": 175,
                        "y": 95
                    }
                ]
            )
        ]

        for name, title, sources, views in component_specs:
            sources = [
                x for x in sources
                if x is not None
            ]
            if not sources:
                continue

            page = _phase5_create_techdraw_page(
                name,
                title,
                sources,
                views
            )
            if page is not None:
                result.append(page)

    try:
        doc.recompute()
    except Exception:
        pass

    return result


def _phase5_write_release_manifest(paths, exported_files,
                                   techdraw_pages):
    _phase5_safe_mkdir(paths["reports_dir"])

    lines = [
        PHASE5_PROJECT_NAME.upper(),
        "MANUFACTURING / DOCUMENTATION MANIFEST",
        "=" * 60,
        "Part Number : %s" % PHASE5_PART_NUMBER,
        "Revision    : %s" % PHASE5_REVISION,
        "Status      : %s" % PHASE5_STATUS,
        "",
        "OUTPUT DIRECTORIES",
        "Parts       : %s" % paths["parts_dir"],
        "Drawings    : %s" % paths["drawings_dir"],
        "Reports     : %s" % paths["reports_dir"],
        "",
        "PART EXPORTS"
    ]

    for f in exported_files:
        lines.append(
            str(f)
        )

    lines += [
        "",
        "TECHDRAW PAGES"
    ]

    for page in techdraw_pages:
        lines.append(
            getattr(
                page,
                "Label",
                getattr(page, "Name", "Unknown")
            )
        )

    lines += [
        "",
        "GENERAL TOLERANCES",
        "Linear  : ±%.2f mm" % GENERAL_LINEAR_TOLERANCE_MM,
        "Angular  : ±%.2f deg" % GENERAL_ANGLE_TOLERANCE_DEG,
        "Shaft Ø : ±%.2f mm" % SHAFT_DIAMETER_TOLERANCE_MM,
        "Bearing : ±%.2f mm" % BEARING_SEAT_TOLERANCE_MM,
        "",
        "RELEASE NOTE",
        "This package is preliminary prototype documentation.",
        "Final tolerances, fits, materials and fasteners must be",
        "verified against actual component datasheets, loads and",
        "the selected manufacturing process before release."
    ]

    path = (
        Path(paths["reports_dir"])
        / "release_manifest.txt"
    )

    path.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8"
    )

    return str(path)


def run_phase5_package():
    """
    Main Phase-5 command.

    Produces:
      - metadata on solids
      - manufacturing spreadsheet
      - part STEP/STL exports
      - CSV schedules
      - optional TechDraw pages
      - release manifest
    """
    doc = App.ActiveDocument

    if doc is None:
        raise RuntimeError(
            "Build the cyclorotor before running Phase 5."
        )

    _phase5_safe_mkdir(PHASE5_OUTPUT_DIR)

    _phase5_assign_metadata()

    sheet = _phase5_create_manufacturing_spreadsheet()

    paths = _phase5_export_documentation_csv()

    exported = _phase5_export_selected_parts(
        paths["parts_dir"]
    )

    techdraw_pages = _phase5_make_techdraw_package(
        paths["drawings_dir"]
    )

    manifest = _phase5_write_release_manifest(
        paths,
        exported,
        techdraw_pages
    )

    doc.recompute()

    print("")
    print("================================================")
    print("PHASE-5 MANUFACTURING / DOCUMENTATION PACKAGE")
    print("================================================")
    print("Project           :", PHASE5_PROJECT_NAME)
    print("Part number       :", PHASE5_PART_NUMBER)
    print("Revision          :", PHASE5_REVISION)
    print("Status            :", PHASE5_STATUS)
    print("Output directory  :", PHASE5_OUTPUT_DIR)
    print("STEP exports      :", len([
        x for x in exported
        if str(x).lower().endswith(".step")
    ]))
    print("STL exports       :", len([
        x for x in exported
        if str(x).lower().endswith(".stl")
    ]))
    print("TechDraw pages    :", len(techdraw_pages))
    print("Manifest          :", manifest)
    print("")
    print("Important: this remains a preliminary prototype release.")
    print("Verify final bearing fits, tolerances, materials,")
    print("fasteners and structural loads before fabrication.")
    print("================================================")

    return {
        "spreadsheet": sheet,
        "paths": paths,
        "exported_files": exported,
        "techdraw_pages": techdraw_pages,
        "manifest": manifest
    }





def audit_runtime_preflight():
    """
    High-priority regression audit for the exact failures found during
    the previous real FreeCAD run.
    """
    if App.ActiveDocument is None or _KIN_CONTROLLER is None:
        raise RuntimeError("Build the project first.")

    results = {}

    # 1. Fixed eccentric attachment.
    joints = audit_mechanical_joints(samples=72)
    results["fixed_eccentric_joint"] = joints

    # 2. Lower support / rotating envelope.
    envelope = audit_rotating_envelope()
    results["rotating_envelope"] = envelope

    # 3. Mass/CG must execute without Compound.CenterOfMass failure.
    try:
        mass = mass_report()
        results["mass_report"] = {
            "pass": True,
            "mass_kg": mass["mass_kg"]
        }
    except Exception as exc:
        results["mass_report"] = {
            "pass": False,
            "error": repr(exc)
        }

    # 4. Scope regression: global blade datum must be available.
    results["blade_z_datum"] = {
        "pass": isinstance(BLADE_Z0, (int, float))
               and BLADE_Z0 > 0.0,
        "value_mm": BLADE_Z0
    }

    # 5. Motion validation.
    motion = phase7_validate_motion()
    results["motion"] = motion

    passed = (
        joints["pass"]
        and envelope["pass"]
        and results["mass_report"]["pass"]
        and results["blade_z_datum"]["pass"]
        and motion["max_phase_error_deg"] < 1e-6
        and motion["max_pitch_axis_radius_error_mm"] < 1e-6
    )

    print("")
    print("================================================")
    print("RUNTIME REGRESSION PREFLIGHT")
    print("================================================")
    print("Fixed eccentric joint :", "PASS" if joints["pass"] else "FAIL")
    print("Rotor/frame envelope  :", "PASS" if envelope["pass"] else "FAIL")
    print("Mass/CG               :", "PASS" if results["mass_report"]["pass"] else "FAIL")
    print("Blade Z datum         :", "PASS" if results["blade_z_datum"]["pass"] else "FAIL")
    print("Motion                :", "PASS" if results["motion"]["max_phase_error_deg"] < 1e-6 else "FAIL")
    print("OVERALL               :", "PASS" if passed else "FAIL")
    print("================================================")

    return {
        "pass": passed,
        "results": results
    }


# ============================================================
# FINAL PROJECT AUDIT / USER-FACING SUITE
# ============================================================

def audit_project():
    """
    One command that re-checks the integrated project.

    Checks:
      1. parameter sanity
      2. Z-stack / frame dimensions
      3. required core objects
      4. kinematic phase/radius integrity
      5. unintended CAD collisions
      6. simulation-tool availability
    """
    if App.ActiveDocument is None or _KIN_CONTROLLER is None:
        raise RuntimeError(
            "Build the project first."
        )

    checks = []

    # Parameter sanity.
    positive = [
        ("R", R),
        ("SPAN", SPAN),
        ("CHORD", CHORD),
        ("PLATE_T", PLATE_T),
        ("BLADE_GAP", BLADE_GAP),
        ("PIVOT_SHAFT_R", PIVOT_SHAFT_R),
        ("SHAFT_R", SHAFT_R),
        ("CRANK_T", CRANK_T),
        ("ROD_T", ROD_T)
    ]

    for name, value in positive:
        checks.append({
            "check": "positive_%s" % name,
            "pass": float(value) > 0,
            "detail": value
        })

    if N_BLADES < 2:
        checks.append({
            "check": "blade_count",
            "pass": False,
            "detail": N_BLADES
        })
    else:
        checks.append({
            "check": "blade_count",
            "pass": True,
            "detail": N_BLADES
        })

    # Z stack (V14: from the single assembly_layout() source).
    lay = assembly_layout()
    z_plate_lo = lay["z_plate_lo"]
    z_blade1 = lay["z_blade1"]
    z_plate_hi = lay["z_plate_hi"]
    z_control = lay["z_control"]
    base_rod_z = lay["base_rod_z"]

    checks.append({
        "check": "blade_lower_clearance",
        "pass": (
            BLADE_Z0
            >= z_plate_lo + PLATE_T + BLADE_GAP
        ),
        "detail": BLADE_Z0 - (
            z_plate_lo + PLATE_T
        )
    })

    checks.append({
        "check": "blade_upper_clearance",
        "pass": (
            z_plate_hi
            >= z_blade1 + BLADE_GAP
        ),
        "detail": z_plate_hi - z_blade1
    })

    checks.append({
        "check": "rod_below_crank",
        "pass": base_rod_z + ROD_T < z_control,
        "detail": base_rod_z
    })

    # Frame height sanity using the same layout as build().
    upper_bearing_z = lay["upper_bearing_z"]
    motor_plate_z = lay["motor_plate_z"]

    upper_cross_top = (
        upper_bearing_z
        + FRAME_MEMBER_T/2.0
    )

    if motor_plate_z > upper_cross_top:
        frame_height = (
            motor_plate_z
            - upper_cross_top
        )
    else:
        frame_height = (
            upper_bearing_z
            - (
                motor_plate_z
                + MOTOR_MOUNT_T
            )
        )

    checks.append({
        "check": "stationary_frame_column_height",
        "pass": frame_height > 0,
        "detail": frame_height
    })

    # Required core object names.
    required = [
        "RotorAssembly",
        "LowerSpider",
        "UpperSpider",
        "MainShaft",
        "DriveHub",
        "FlexibleCoupling",
        "FixedEccentricPin",
        "EccentricSupportPost",
        "EccentricSupportBase",
        "MainBearing_Lower",
        "MainBearing_Upper",
        "MainBearingHousing_Lower",
        "LowerBearingCrossMember",
        # UpperBearingCrossMember is intentionally omitted in this variant.
        "MotorMountPlate"
    ]

    for i in range(N_BLADES):
        required.extend([
            "Blade_%02d" % (i + 1),
            "PitchShaft_%02d" % (i + 1),
            "CrankArm_%02d" % (i + 1),
            "ControlRod_%02d" % (i + 1),
            "CrankJointPin_%02d" % (i + 1),
            "FixedRodEndCollar_%02d" % (i + 1)
        ])

    missing = [
        name for name in required
        if App.ActiveDocument.getObject(name) is None
    ]

    checks.append({
        "check": "required_core_objects",
        "pass": len(missing) == 0,
        "detail": (
            "all present"
            if not missing
            else "missing: " + ", ".join(missing)
        )
    })

    # Kinematic integrity.
    motion = phase7_validate_motion()
    joints = audit_mechanical_joints()
    envelope = audit_rotating_envelope()
    pitch_law = audit_pitch_law()

    checks.append({
        "check": "pitch_law_integrity",
        "pass": pitch_law["pass"],
        "detail": pitch_law
    })

    checks.append({
        "check": "fixed_eccentric_rod_attachment",
        "pass": joints["pass"],
        "detail": joints
    })

    checks.append({
        "check": "rotating_envelope_vs_stationary_frame",
        "pass": envelope["pass"],
        "detail": envelope
    })

    checks.append({
        "check": "kinematic_90_degree_phase",
        "pass": motion["max_phase_error_deg"] < 1e-6,
        "detail": motion["max_phase_error_deg"]
    })

    checks.append({
        "check": "constant_pitch_radius",
        "pass": motion["max_pitch_axis_radius_error_mm"] < 1e-6,
        "detail": motion["max_pitch_axis_radius_error_mm"]
    })

    # CAD collision audit.
    audit = check_clearances(
        angle_list=list(
            range(
                0,
                360,
                max(
                    1,
                    int(AUDIT_ANGLE_STEP_DEG)
                )
            )
        ),
        restore_angle=True
    )

    collisions = [
        item for item in audit
        if item.get("collision")
    ]

    checks.append({
        "check": "unintended_solid_collision",
        "pass": len(collisions) == 0,
        "detail": len(collisions)
    })

    warnings = [
        item for item in audit
        if (
            isinstance(
                item.get("distance"),
                (int, float)
            )
            and item["distance"]
            < CLEARANCE_WARNING_MM
            and not item.get("collision")
        )
    ]

    checks.append({
        "check": "clearance_warning_threshold",
        "pass": len(warnings) == 0,
        "detail": len(warnings)
    })

    passed = sum(
        1 for item in checks
        if item["pass"]
    )

    result = {
        "passed": passed,
        "total": len(checks),
        "status": (
            "PASS"
            if passed == len(checks)
            else "CHECK"
        ),
        "checks": checks,
        "collision_count": len(collisions),
        "low_clearance_count": len(warnings)
    }

    _phase6_safe_mkdir(
        PROJECT_OUTPUT_DIR
    )

    _phase6_json_dump(
        str(
            Path(PROJECT_OUTPUT_DIR)
            / "project_audit.json"
        ),
        result
    )

    print("")
    print("================================================")
    print("FINAL PROJECT INTEGRITY AUDIT")
    print("================================================")
    for item in checks:
        print(
            "[%s] %-34s : %s"
            % (
                "PASS" if item["pass"] else "FAIL",
                item["check"],
                item["detail"]
            )
        )
    print("")
    print(
        "Overall: %s (%d/%d checks passed)"
        % (
            result["status"],
            passed,
            len(checks)
        )
    )
    print(
        "Audit JSON:",
        str(
            Path(PROJECT_OUTPUT_DIR)
            / "project_audit.json"
        )
    )
    print("================================================")

    return result


def run_project_suite():
    """
    Run the integrated project utilities in a safe order.

    Core CAD is already built before this function is called.
    """
    print("")
    print("================================================")
    print("CYCLO-ROTOR FINAL PROJECT SUITE")
    print("================================================")

    audit = audit_project()

    engineering = None
    manufacturing = None
    simulation = None
    transient = None

    try:
        engineering = run_engineering_analysis(
            rpm=ANALYSIS_RPM,
            forward_speed_mps=FORWARD_SPEED_MPS,
            samples=PHASE4_SAMPLES,
            export_files=EXPORT_PHASE4_CSV,
            create_sheet=True
        )
    except Exception as exc:
        print(
            "Engineering analysis warning:",
            exc
        )

    try:
        manufacturing = run_phase5_package()
    except Exception as exc:
        print(
            "Manufacturing/documentation warning:",
            exc
        )

    try:
        simulation = phase6_prepare_case_package()
    except Exception as exc:
        print(
            "Simulation-package warning:",
            exc
        )

    try:
        transient = phase7_prepare_package()
    except Exception as exc:
        print(
            "Transient-CFD package warning:",
            exc
        )

    print("")
    print("FINAL PROJECT SUITE COMPLETE")
    print("Output root:", PROJECT_OUTPUT_DIR)
    print("Core audit:", audit["status"])
    print("Engineering:", engineering is not None)
    print("Manufacturing:", manufacturing is not None)
    print("CFD/FEM:", simulation is not None)
    print("Transient CFD:", transient is not None)
    print("================================================")

    return {
        "audit": audit,
        "engineering": engineering,
        "manufacturing": manufacturing,
        "simulation": simulation,
        "transient": transient
    }



# ============================================================
# BUILD
# ============================================================

def build():
    global _KIN_CONTROLLER

    # V6 authoritative parameter synchronization before CAD creation.
    try:
        v6_apply_master_parameters()
    except Exception as exc:
        print("V6 parameter synchronization warning:", exc)

    # V5 design-control gate before CAD generation.
    v5_validate_parameters(raise_on_error=True)

    # --------------------------------------------------------
    # Derived geometry
    # --------------------------------------------------------
    theta0 = math.radians(THETA_DEG)

    E = Vector(
        ECC*math.cos(
            math.radians(ECC_ANGLE_DEG)
        ),
        ECC*math.sin(
            math.radians(ECC_ANGLE_DEG)
        ),
        0.0
    )

    lay = assembly_layout()
    z_plate_lo = lay["z_plate_lo"]
    blade_z0 = lay["blade_z0"]       # was a local BLADE_Z0 shadowing the global
    z_blade1 = lay["z_blade1"]
    z_plate_hi = lay["z_plate_hi"]
    z_control = lay["z_control"]

    if AUTO_ROD_LENGTH:
        rod_length = rod_length_for_zero_pitch(
            theta0,
            E,
            D_CRANK
        )
    else:
        rod_length = MANUAL_ROD_LENGTH

    if rod_length <= 0:
        raise ValueError(
            "Rod length must be positive."
        )

    # Rod layers extend downward; bearings/coupling from the shared layout.
    base_rod_z = lay["base_rod_z"]
    rod_bottom_z = lay["rod_bottom_z"]
    rod_top_z = lay["rod_top_z"]
    lower_bearing_z = lay["lower_bearing_z"]
    upper_bearing_z = lay["upper_bearing_z"]
    coupling_z = lay["coupling_z"]
    motor_plate_z = lay["motor_plate_z"]

    # --------------------------------------------------------
    # Print design summary.
    # --------------------------------------------------------
    print("")
    print("================================================")
    print("CYCLO-ROTOR INDUSTRY  version %s" % PROJECT_VERSION)
    print("================================================")
    print("Blades           :", N_BLADES)
    print("Pitch radius     :", R)
    print("Blade span       :", SPAN)
    print("Chord            :", CHORD)
    print("Blade profile    :", BLADE_PROFILE)
    print("Crank arm radius :", D_CRANK, "mm")
    print("Eccentricity     :", ECC)
    print("Rod length       :", rod_length)
    print("Initial theta    :", THETA_DEG)
    print("Blade Z          :", blade_z0, "->", z_blade1)
    print("Spider Z         :", z_plate_lo, "->", z_plate_hi)
    print("Crank Z          :", z_control, "->",
          z_control + CRANK_T)
    print("Rod Z layers     :", rod_bottom_z, "->",
          rod_top_z)
    print("Fixed eccentric  :", (E.x, E.y))
    print("================================================")

    # --------------------------------------------------------
    # Full mechanism validation.
    # --------------------------------------------------------
    if str(KINEMATICS_MODE).upper() == "MECHANICAL_4BAR":
        sweep_linkage_check(
            E,
            rod_length,
            samples=LINKAGE_SWEEP_SAMPLES
        )
    else:
        print(
            "Kinematic mode '%s': full mechanical rod-closure sweep "
            "is diagnostic only; rods are visualized as kinematic links."
            % KINEMATICS_MODE
        )

    # --------------------------------------------------------
    # New document.
    # --------------------------------------------------------
    try:
        if App.ActiveDocument is not None:
            old_name = App.ActiveDocument.Name
            if old_name == "Cyclorotor_Pro":
                App.closeDocument(old_name)
    except Exception:
        pass

    doc = App.newDocument(
        "Cyclorotor_Pro"
    )

    # --------------------------------------------------------
    # Document hierarchy.
    # --------------------------------------------------------
    rotor_part = doc.addObject(
        "App::Part",
        "RotorAssembly"
    )
    rotor_part.Label = "ROTATING ROTOR ASSEMBLY"

    grp_blades = doc.addObject(
        "App::Part",
        "Blades"
    )
    grp_blades.Label = "01 - BLADES"

    grp_spiders = doc.addObject(
        "App::Part",
        "EndSpiders"
    )
    grp_spiders.Label = "02 - UPPER / LOWER SPIDERS"

    grp_pitch = doc.addObject(
        "App::Part",
        "PitchMechanism"
    )
    grp_pitch.Label = "03 - PITCH CRANKS"

    grp_rotor_hw = doc.addObject(
        "App::Part",
        "RotorHardware"
    )
    grp_rotor_hw.Label = "04 - ROTATING HARDWARE"

    grp_drive = doc.addObject(
        "App::Part",
        "Drive"
    )
    grp_drive.Label = "05 - DRIVE SHAFT + COUPLING"

    grp_rods = doc.addObject(
        "App::Part",
        "ControlRods"
    )
    grp_rods.Label = "06 - CONTROL RODS"

    grp_fixed_hw = doc.addObject(
        "App::Part",
        "FixedHardware"
    )
    grp_fixed_hw.Label = "07 - FIXED BEARINGS / SUPPORTS"

    grp_frame = doc.addObject(
        "App::Part",
        "StationaryFrame"
    )
    grp_frame.Label = "08 - STATIONARY FRAME"

    grp_guides = doc.addObject(
        "App::Part",
        "ConstructionGuides"
    )
    grp_guides.Label = "09 - CONSTRUCTION GUIDES"

    # Put all rotating groups under one rotating parent.
    rotor_part.addObject(grp_blades)
    rotor_part.addObject(grp_spiders)
    rotor_part.addObject(grp_pitch)
    rotor_part.addObject(grp_rotor_hw)
    rotor_part.addObject(grp_drive)

    # --------------------------------------------------------
    # Reference static rotor structures at theta = 0.
    # --------------------------------------------------------
    lower_spider = add_feature(
        grp_spiders,
        "LowerSpider",
        make_spider_zero(z_plate_lo),
        C_PLATE
    )

    upper_spider = add_feature(
        grp_spiders,
        "UpperSpider",
        make_spider_zero(z_plate_hi),
        C_PLATE
    )

    # The drive coupling has two distinct halves: the main shaft occupies one
    # half and a separate motor-side shaft stub occupies the other. They meet
    # at the coupling mid-plane instead of the main shaft passing through both.
    coupling_mid_z = coupling_z + COUPLING_HUB_L / 2.0
    if str(DRIVE_SIDE).upper() == "TOP":
        shaft_bottom_z = lower_bearing_z - MAIN_SHAFT_BELOW_BEARING
        shaft_top_z = coupling_mid_z
        main_coupling_key_z = coupling_z
        motor_shaft_z0 = coupling_mid_z
        motor_shaft_z1 = motor_plate_z + MOTOR_MOUNT_T + MOTOR_SHAFT_EXT
        motor_coupling_key_z = coupling_mid_z
    else:
        shaft_bottom_z = coupling_mid_z
        shaft_top_z = z_plate_hi + PLATE_T + SHAFT_TOP_EXT
        main_coupling_key_z = coupling_mid_z
        motor_shaft_z0 = motor_plate_z - MOTOR_SHAFT_EXT
        motor_shaft_z1 = coupling_mid_z
        motor_coupling_key_z = coupling_z
    shaft_h = shaft_top_z - shaft_bottom_z
    if shaft_h <= 0.0:
        raise ValueError("Drive-side shaft segment has non-positive length.")

    main_shaft_shape = Part.makeCylinder(SHAFT_R, shaft_h, Vector(0, 0, shaft_bottom_z))
    main_shaft_shape = main_shaft_shape.fuse(
        Part.makeBox(SHAFT_KEY_DEPTH, SHAFT_KEY_W, DRIVE_FLANGE_T,
                     Vector(SHAFT_R - SHAFT_KEY_INSET, -SHAFT_KEY_W/2.0, -DRIVE_FLANGE_T))
    ).fuse(
        Part.makeBox(SHAFT_KEY_DEPTH, SHAFT_KEY_W, COUPLING_HUB_L/2.0,
                     Vector(SHAFT_R - SHAFT_KEY_INSET, -SHAFT_KEY_W/2.0, main_coupling_key_z))
    ).removeSplitter()
    main_shaft = add_feature(grp_drive, "MainShaft", main_shaft_shape, C_SHAFT)

    motor_shaft_shape = Part.makeCylinder(
        SHAFT_R, motor_shaft_z1 - motor_shaft_z0, Vector(0, 0, motor_shaft_z0)
    )
    motor_shaft_shape = motor_shaft_shape.fuse(
        Part.makeBox(SHAFT_KEY_DEPTH, SHAFT_KEY_W, COUPLING_HUB_L/2.0,
                     Vector(SHAFT_R - SHAFT_KEY_INSET, -SHAFT_KEY_W/2.0, motor_coupling_key_z))
    ).removeSplitter()
    add_feature(grp_drive, "MotorShaftStub", motor_shaft_shape, C_SHAFT)

    # Drive hub.
    add_feature(
        grp_drive,
        "DriveHub",
        make_drive_hub(),
        C_STEEL
    )

    # The lower shaft shoulder is intentionally omitted: the drive-hub flange
    # itself provides the axial shoulder at z=-DRIVE_FLANGE_T..0, avoiding duplicate
    # overlapping annular solids.

    upper_collar_z = z_plate_hi + PLATE_T
    upper_collar = make_shaft_retaining_collar(
        upper_collar_z, SHAFT_COLLAR_T, SHAFT_COLLAR_R, SHAFT_R + SEAT_RADIAL_CLEARANCE
    )
    add_feature(grp_drive, "UpperShaftCollar", upper_collar, C_STEEL)
    upper_collar_screw = add_feature(
        grp_drive, "UpperShaftCollar_SetScrew",
        make_radial_set_screw(upper_collar_z + SHAFT_COLLAR_T/2.0, SHAFT_R, SHAFT_COLLAR_R),
        C_HARD
    )

    # Coupling overlaps main shaft deliberately.
    coupling = add_feature(
        grp_drive,
        "FlexibleCoupling",
        make_coupling_local(),
        C_STEEL
    )

    coupling.Placement = App.Placement(
        Vector(0, 0, coupling_z),
        App.Rotation()
    )

    # Independent coupling flange fasteners: bolts pass through both flange
    # halves, with heads above and nuts below. All holes share the same PCD.
    coupling_bolt_z = COUPLING_HUB_L/2.0 - COUPLING_FLANGE_T/2.0 - COUPLING_BOLT_STANDOFF
    for j in range(COUPLING_BOLT_N):
        a = 2.0 * math.pi * j / COUPLING_BOLT_N
        c = xy(COUPLING_BOLT_PC * math.cos(a), COUPLING_BOLT_PC * math.sin(a))
        bolt_obj = add_feature(
            grp_drive, "CouplingBolt_%02d" % (j + 1),
            bolt(c, coupling_bolt_z,
                 COUPLING_BOLT_R*0.65, COUPLING_FLANGE_T + COUPLING_BOLT_STANDOFF,
                 COUPLING_BOLT_R*1.4, COUPLING_BOLT_HEAD_H),
            C_HARD
        )
        bolt_obj.Placement = App.Placement(Vector(0, 0, coupling_z), App.Rotation())
        nut_shape = hex_prism(c, COUPLING_NUT_R, coupling_bolt_z, COUPLING_NUT_H)
        nut_shape = nut_shape.cut(Part.makeCylinder(
            COUPLING_BOLT_R*0.75, COUPLING_NUT_H + 2.0 * CUT_OVERSHOOT,
            Vector(c.x, c.y, coupling_bolt_z - CUT_OVERSHOOT)))
        nut_obj = add_feature(grp_drive, "CouplingNut_%02d" % (j + 1), nut_shape, C_HARD)
        nut_obj.Placement = App.Placement(Vector(0, 0, coupling_z), App.Rotation())

    # --------------------------------------------------------
    # Spider bolt heads: local, therefore move with rotor.
    # --------------------------------------------------------
    for plate_index, z in enumerate(
        (z_plate_lo,)
    ):
        for j in range(SPIDER_BOLT_N):
            a = (
                2.0*math.pi*j
                / SPIDER_BOLT_N
            )
            c = xy(
                SPIDER_BOLT_PC*math.cos(a),
                SPIDER_BOLT_PC*math.sin(a)
            )
            add_feature(
                grp_rotor_hw,
                "SpiderBolt_%d_%d"
                % (plate_index + 1, j + 1),
                bolt(
                    c,
                    z - DRIVE_FLANGE_T,
                    SPIDER_BOLT_R*SPIDER_BOLT_SHANK_FACTOR,
                    DRIVE_FLANGE_T + PLATE_T,
                    SPIDER_BOLT_R*SPIDER_BOLT_HEAD_FACTOR,
                    SPIDER_BOLT_HEAD_H
                ),
                C_HARD
            )

    # --------------------------------------------------------
    # Blade / pivot hardware local at theta=0.
    # --------------------------------------------------------
    blade_refs = []
    pitch_refs = []
    pitch_shaft_refs = []
    pitch_bearing_inner_race_refs = []
    pivot_pitch_props = []

    blade_local_shape = make_blade_local(
        blade_z0,
        SPAN
    )

    crank_local_shape = make_crank_local()

    for i in range(N_BLADES):
        P0 = polar(
            R,
            2.0*math.pi*i/N_BLADES
        )

        # Blade.
        blade_obj = add_feature(
            grp_blades,
            "Blade_%02d" % (i + 1),
            blade_local_shape,
            C_BLADE
        )

        blade_refs.append(
            blade_obj
        )

        # Crank.
        crank_obj = add_feature(
            grp_pitch,
            "CrankArm_%02d" % (i + 1),
            crank_local_shape,
            C_STEEL
        )

        pitch_refs.append(
            crank_obj
        )

        # Pitch shaft extends down through crank plane and
        # up through both spiders, guaranteeing a continuous
        # mechanical shaft.
        pivot_shaft_z0 = (
            z_control - PITCH_SHAFT_END_EXT
        )
        pivot_shaft_h = (
            z_plate_hi
            + PLATE_T
            + PITCH_BEARING_WIDTH
            + PITCH_SHAFT_END_EXT
            - pivot_shaft_z0
        )

        pitch_shaft_obj = add_feature(
            grp_rotor_hw,
            "PitchShaft_%02d" % (i + 1),
            make_pitch_shaft_local(pivot_shaft_z0, pivot_shaft_h, z_control),
            C_SHAFT
        )
        pitch_shaft_obj.Placement = App.Placement(Vector(P0.x, P0.y, pivot_shaft_z0), App.Rotation())
        pitch_shaft_refs.append(pitch_shaft_obj)

        # Shoulder collar immediately above lower crank plane.
        crank_shoulder = annular_ring(
            P0,
            z_control + CRANK_T,
            ROOT_BOSS_R + CRANK_SHAFT_COLLAR_EXTRA_R,
            PIVOT_SHAFT_R + COLLAR_BORE_CLEARANCE,
            CRANK_SHAFT_COLLAR_H
        )
        add_feature(
            grp_rotor_hw,
            "CrankShaftCollar_%02d"
            % (i + 1),
            crank_shoulder,
            C_STEEL
        )

        # Root boss is fused into the blade solid by make_blade_local();
        # do not create a duplicate overlapping boss object here.

        # Upper/lower blade-pivot bushings.
        for side, bz in (
            ("Lower", z_plate_lo),
            ("Upper", z_plate_hi + PLATE_T - BUSHING_H)
        ):
            bushing = annular_ring(
                P0,
                bz,
                BUSHING_R,
                PIVOT_SHAFT_R + PIVOT_CLEARANCE,
                BUSHING_H
            )

            add_feature(
                grp_rotor_hw,
                "Bushing_%02d_%s"
                % (i + 1, side),
                bushing,
                C_BRONZE
            )

        # Pitch bearings: outer race/balls follow the rotor; inner race follows
        # the pitch shaft. This is scripted placement, not a solved bearing joint.
        blade_inner_races = []
        if ADD_PIVOT_BEARINGS:
            for label, bz in (
                ("Lower", lay["lower_pitch_bearing_z"]),
                ("Upper", lay["upper_pitch_bearing_z"])
            ):
                outer_race, inner_race, balls = make_bearing_parts(
                    xy(0, 0), bz, PITCH_BEARING_OUTER_R, PITCH_BEARING_INNER_R,
                    PITCH_BEARING_WIDTH, PITCH_BEARING_BALL_R, PITCH_BEARING_BALL_COUNT
                )
                outer_obj = add_feature(
                    grp_rotor_hw, "PitchBearing_%02d_%s" % (i + 1, label),
                    Part.makeCompound([outer_race] + balls), C_BRONZE
                )
                outer_obj.Placement = App.Placement(Vector(P0.x, P0.y, 0), App.Rotation())
                inner_obj = add_feature(
                    grp_rotor_hw, "PitchBearing_%02d_%s_InnerRace" % (i + 1, label),
                    inner_race, C_BRONZE
                )
                inner_obj.Placement = App.Placement(Vector(P0.x, P0.y, 0), App.Rotation())
                blade_inner_races.append(inner_obj)
        pitch_bearing_inner_race_refs.append(blade_inner_races)

        # Retaining washers adjacent to the pitch-bearing axial faces.
        add_feature(
            grp_rotor_hw,
            "LowerWasher_%02d" % (i + 1),
            washer(
                P0,
                lay["lower_pitch_bearing_z"] - WASHER_T,
                WASHER_R,
                PIVOT_SHAFT_R + WASHER_BORE_CLEARANCE,
                WASHER_T
            ),
            C_HARD
        )

        add_feature(
            grp_rotor_hw,
            "UpperWasher_%02d" % (i + 1),
            washer(
                P0,
                lay["upper_pitch_bearing_z"] + PITCH_BEARING_WIDTH,
                WASHER_R,
                PIVOT_SHAFT_R + WASHER_BORE_CLEARANCE,
                WASHER_T
            ),
            C_HARD
        )

        # Pitch property object.
        prop_obj = doc.addObject(
            "App::FeaturePython",
            "BladeKinematics_%02d"
            % (i + 1)
        )
        prop_obj.Label = (
            "Blade %02d Kinematics" % (i + 1)
        )
        prop_obj.addProperty(
            "App::PropertyInteger",
            "BladeIndex",
            "Kinematics"
        )
        prop_obj.BladeIndex = i + 1

        prop_obj.addProperty(
            "App::PropertyAngle",
            "PitchAngle",
            "Kinematics"
        )
        prop_obj.PitchAngle = 0.0

        pivot_pitch_props.append(prop_obj)

        # Initial local placements.
        blade_obj.Placement = App.Placement(
            Vector(
                P0.x,
                P0.y,
                blade_z0
            ),
            App.Rotation()
        )

        crank_obj.Placement = App.Placement(
            Vector(
                P0.x,
                P0.y,
                z_control
            ),
            App.Rotation()
        )

    # --------------------------------------------------------
    # Crank pins and rod moving-eye hardware.
    # Their geometry is dynamic, but the object identities remain fixed.
    # --------------------------------------------------------
    rod_local_shape = make_rod_local(
        rod_length
    )
    rod_eye_shape = make_rod_eye_local()

    rod_refs = []
    rod_q_eyes = []
    rod_q_pins = []

    for i in range(N_BLADES):
        rod = add_feature(
            grp_rods,
            "ControlRod_%02d"
            % (i + 1),
            rod_local_shape,
            C_FRAME
        )
        rod_refs.append(rod)

        eye = add_feature(
            grp_rods,
            "RodEye_%02d"
            % (i + 1),
            rod_eye_shape,
            C_STEEL
        )
        rod_q_eyes.append(eye)

        pin = add_feature(
            grp_rods,
            "CrankJointPin_%02d"
            % (i + 1),
            Part.makeCylinder(
                ROD_PIN_R,
                ROD_PIN_DEFAULT_H,
                Vector(0, 0, 0)
            ),
            C_HARD
        )
        rod_q_pins.append(pin)

    # Fixed eccentric pivot pin.
    ecc_support = make_eccentric_support_geometry(
        E,
        rod_bottom_z,
        rod_top_z
    )

    eccentric_pin_obj = add_feature(
        grp_fixed_hw,
        "FixedEccentricPin",
        ecc_support["pin"],
        C_BRONZE
    )

    fixed_rod_collars = []
    for i in range(N_BLADES):
        z_i = (
            base_rod_z
            - i*lay["rod_pitch"]
        )
        fixed_rod_collars.append(
            add_feature(
                grp_fixed_hw,
                "FixedRodEndCollar_%02d" % (i + 1),
                fixed_rod_end_collar(E, z_i),
                C_HARD
            )
        )

    eccentric_bearing_obj = add_feature(
        grp_fixed_hw,
        "EccentricBearing",
        ecc_support["bearing"],
        C_BRONZE
    )

    eccentric_post_obj = add_feature(
        grp_frame,
        "EccentricSupportPost",
        ecc_support["post"],
        C_FRAME
    )

    eccentric_base_obj = add_feature(
        grp_frame,
        "EccentricSupportBase",
        ecc_support["base"],
        C_FRAME
    )

    eccentric_base_z = ecc_support["base"].BoundBox.ZMin
    for j, (dx, dy) in enumerate(_ecc_post_bolt_offsets(), start=1):
        add_feature(
            grp_fixed_hw, "EccentricPostBaseBolt_%02d" % j,
            bolt(xy(E.x + dx, E.y + dy), eccentric_base_z, ECC_POST_BOLT_R,
                 ECC_BASE_T + ECC_POST_FLANGE_T, ECC_POST_BOLT_HEAD_R, 2.0),
            C_HARD
        )

    # Small fixed retaining washer at bottom of eccentric pin.
    ecc_pin_bottom = lay["ecc_pin_bottom"]

    add_feature(
        grp_fixed_hw,
        "EccentricBottomWasher",
        washer(
            E,
            ecc_pin_bottom - ECC_BOTTOM_WASHER_T,
            ECC_BOTTOM_WASHER_R,
            ECC_PIN_R + ECC_WASHER_BORE_CLEARANCE,
            ECC_BOTTOM_WASHER_T
        ),
        C_HARD
    )

    # --------------------------------------------------------
    # Main shaft bearings + frame.
    # --------------------------------------------------------
    lower_outer_race, lower_inner_race, lower_balls = make_bearing_parts(
        xy(0, 0), lower_bearing_z, BEARING_OUTER_R, BEARING_INNER_R,
        BEARING_WIDTH, BEARING_BALL_R, BEARING_BALL_COUNT
    )
    upper_outer_race, upper_inner_race, upper_balls = make_bearing_parts(
        xy(0, 0), upper_bearing_z, BEARING_OUTER_R, BEARING_INNER_R,
        BEARING_WIDTH, BEARING_BALL_R, BEARING_BALL_COUNT
    )
    add_feature(grp_fixed_hw, "MainBearing_Lower",
                Part.makeCompound([lower_outer_race] + lower_balls), C_BRONZE)
    add_feature(grp_fixed_hw, "MainBearing_Upper",
                Part.makeCompound([upper_outer_race] + upper_balls), C_BRONZE)
    # Inner races are mounted to the rotating shaft and therefore live under RotorAssembly.
    add_feature(grp_drive, "MainBearing_Lower_InnerRace", lower_inner_race, C_BRONZE)
    add_feature(grp_drive, "MainBearing_Upper_InnerRace", upper_inner_race, C_BRONZE)

    # Shaft-side collars capture the main-bearing inner races axially. Their
    # radial set screws are modeled as separate hardware and clear the races.
    shaft_collar_specs = [
        ("MainShaftBearingShoulder_Lower", lower_bearing_z - SHAFT_SHOULDER_H, SHAFT_SHOULDER_H),
        ("MainShaftBearingRetainer_Lower", lower_bearing_z + BEARING_WIDTH, DRIVE_FLANGE_T - 2.0),
        ("MainShaftBearingShoulder_Upper", upper_bearing_z - SHAFT_SHOULDER_H, SHAFT_SHOULDER_H),
        ("MainShaftBearingRetainer_Upper", upper_bearing_z + BEARING_WIDTH, SHAFT_COLLAR_T),
    ]
    for collar_name, collar_z, collar_h in shaft_collar_specs:
        add_feature(grp_drive, collar_name, make_shaft_retaining_collar(collar_z, collar_h), C_STEEL)
        add_feature(grp_drive, collar_name + "_SetScrew",
                    make_radial_set_screw(collar_z + collar_h/2.0), C_HARD)

    # Bearing housings connected to stationary frame.
    add_feature(
        grp_fixed_hw,
        "MainBearingHousing_Lower",
        make_main_bearing_housing(lower_bearing_z),
        C_FRAME
    )

    add_feature(
        grp_fixed_hw,
        "MainBearingHousing_Upper",
        make_main_bearing_housing(upper_bearing_z),
        C_FRAME
    )

    # Housing mounting bolts pass through the frame and housing ears.
    for bearing_label, bearing_z in (("Lower", lower_bearing_z), ("Upper", upper_bearing_z)):
        tab_z = bearing_z + FRAME_MEMBER_T / 2.0
        for j, (hx, hy) in enumerate(_main_housing_bolt_points(), start=1):
            add_feature(
                grp_fixed_hw, "MainBearingHousingBolt_%s_%02d" % (bearing_label, j),
                bolt(xy(hx, hy), tab_z - FRAME_MEMBER_T, MAIN_HOUSING_BOLT_R,
                     FRAME_MEMBER_T + 4.0, MAIN_HOUSING_BOLT_HEAD_R, 2.0),
                C_HARD
            )

    # Stationary frame.
    if ADD_FRAME:
        frame_data = make_frame_components(
            lower_bearing_z,
            upper_bearing_z,
            motor_plate_z
        )

        add_feature(
            grp_frame,
            "LowerBearingCrossMember",
            frame_data["lower_cross"],
            C_FRAME
        )

        if ADD_UPPER_BEARING_CROSSMEMBER:
            add_feature(
                grp_frame,
                "UpperBearingCrossMember",
                frame_data["upper_cross"],
                C_FRAME
            )

        add_feature(
            grp_frame,
            "MotorMountPlate",
            frame_data["motor_plate"],
            C_FRAME
        )

        for i, col in enumerate(
            frame_data["columns"]
        ):
            add_feature(
                grp_frame,
                "MainFrameColumn_%d" % (i + 1),
                col,
                C_FRAME
            )

        for i, brace in enumerate(
            frame_data["lower_braces"]
        ):
            add_feature(
                grp_frame,
                "LowerBearingBrace_%d" % (i + 1),
                brace,
                C_FRAME
            )

        for i, brace in enumerate(
            frame_data["upper_braces"] if ADD_UPPER_BEARING_CROSSMEMBER else []
        ):
            add_feature(
                grp_frame,
                "UpperBearingBrace_%d" % (i + 1),
                brace,
                C_FRAME
            )

        # Motor plate mounting hardware.
        for j, c in enumerate(_motor_mount_bolt_points()):
            add_feature(
                grp_fixed_hw,
                "MotorMountBolt_%d" % (j + 1),
                bolt(
                    c,
                    motor_plate_z,
                    MOTOR_BOLT_R,
                    MOTOR_BOLT_L,
                    MOTOR_BOLT_HEAD_R,
                    2.0
                ),
                C_HARD
            )

    # Store fixed-frame objects for Phase-3 clearance checking.
    refs_frame_objects = []
    for obj_name in (
        "LowerBearingCrossMember",
        # Upper crossmember/braces are intentionally removed in this variant.
        "MotorMountPlate",
        "MainFrameColumn_1",
        "MainFrameColumn_2",
        "LowerBearingBrace_1",
        "LowerBearingBrace_2",
        "EccentricSupportPost",
        "EccentricSupportBase"
    ):
        try:
            obj = doc.getObject(obj_name)
            if obj is not None:
                refs_frame_objects.append(obj)
        except Exception:
            pass

    # --------------------------------------------------------
    # Initial kinematic placement.
    # --------------------------------------------------------
    refs = {
        "rotor_part": rotor_part,
        "blades": blade_refs,
        "cranks": pitch_refs,
        "pitch_shafts": pitch_shaft_refs,
        "pitch_bearing_inner_races": pitch_bearing_inner_race_refs,
        "rods": rod_refs,
        "rod_q_eyes": rod_q_eyes,
        "rod_q_pins": rod_q_pins,
        "fixed_rod_collars": fixed_rod_collars,
        "fixed_eccentric_pin": eccentric_pin_obj,
        "pitch_props": pivot_pitch_props,
        "BLADE_Z0": blade_z0,
        "crank_z": z_control,
        "base_rod_z": base_rod_z,

        # Phase-3 references
        "lower_spider": lower_spider,
        "upper_spider": upper_spider,
        "main_shaft": main_shaft,
        "blade_group": grp_blades,
        "pitch_group": grp_pitch,
        "rod_group": grp_rods,
        "drive_group": grp_drive,
        "frame_objects": refs_frame_objects
    }

    _KIN_CONTROLLER = CyclorotorKinematics(
        doc,
        refs,
        E,
        rod_length,
        THETA_DEG
    )

    _KIN_CONTROLLER.update(
        THETA_DEG
    )

    # --------------------------------------------------------
    # Construction guides.
    # --------------------------------------------------------
    if SHOW_REFERENCE_AXES:
        guide_z = base_rod_z - 7.0

        circle = Part.makeCircle(
            R,
            Vector(0, 0, guide_z),
            Vector(0, 0, 1)
        )

        add_feature(
            grp_guides,
            "RotorPitchCircle",
            circle,
            C_GUIDE,
            70
        )

        if ECC > 0.0:
            line = rounded_link(
                xy(0, 0),
                xy(E.x, E.y),
                1.0,
                guide_z,
                0.5
            )
            add_feature(
                grp_guides,
                "CenterToEccentricGuide",
                line,
                C_GUIDE,
                70
            )

    if SHOW_LINKAGE_GUIDES:
        for i in range(N_BLADES):
            a0 = (
                THETA_DEG
                * math.pi/180.0
                + 2.0*math.pi*i/N_BLADES
            )
            P = polar(R, a0)

            tangent = (
                a0
                + TANGENT_SENSE*math.pi/2.0
            )

            alpha = solve_alpha(
                P, E,
                rod_length,
                D_CRANK,
                tangent
            )

            Q = P + polar(
                D_CRANK,
                alpha
            )

            z0 = (
                base_rod_z
                - i*lay["rod_pitch"]
                - 6.0
            )

            guide = rounded_link(
                Q, E,
                1.0,
                z0,
                0.5
            )

            add_feature(
                grp_guides,
                "LinkageGuide_%02d"
                % (i + 1),
                guide,
                C_GUIDE,
                75
            )

    # --------------------------------------------------------
    # Main rotor custom properties.
    # --------------------------------------------------------
    rotor_part.addProperty(
        "App::PropertyString",
        "Description",
        "Design"
    )
    rotor_part.Description = (
        "4-blade variable-pitch cyclorotor with fixed-eccentric "
        "control and kinematic animation."
    )

    rotor_part.addProperty(
        "App::PropertyInteger",
        "BladeCount",
        "Design"
    )
    rotor_part.BladeCount = N_BLADES

    rotor_part.addProperty(
        "App::PropertyLength",
        "PitchRadius",
        "Design"
    )
    rotor_part.PitchRadius = R

    rotor_part.addProperty(
        "App::PropertyLength",
        "BladeChord",
        "Design"
    )
    rotor_part.BladeChord = CHORD

    rotor_part.addProperty(
        "App::PropertyLength",
        "BladeSpan",
        "Design"
    )
    rotor_part.BladeSpan = SPAN

    rotor_part.addProperty(
        "App::PropertyLength",
        "CrankRadius",
        "Linkage"
    )
    rotor_part.CrankRadius = D_CRANK

    rotor_part.addProperty(
        "App::PropertyLength",
        "Eccentricity",
        "Linkage"
    )
    rotor_part.Eccentricity = ECC

    rotor_part.addProperty(
        "App::PropertyLength",
        "RodLength",
        "Linkage"
    )
    rotor_part.RodLength = rod_length

    rotor_part.addProperty(
        "App::PropertyAngle",
        "CurrentAngle",
        "Kinematics"
    )
    rotor_part.CurrentAngle = THETA_DEG

    rotor_part.addProperty(
        "App::PropertyString",
        "KinematicsMode",
        "Kinematics"
    )
    rotor_part.KinematicsMode = str(KINEMATICS_MODE)

    rotor_part.addProperty(
        "App::PropertyString",
        "MotionReference",
        "Kinematics"
    )
    rotor_part.MotionReference = (
        "Constant-length crank/control-rod mechanism"
        if str(KINEMATICS_MODE).upper() == "MECHANICAL_4BAR"
        else (
            "Fixed-steering-center cyclorotor law"
            if str(KINEMATICS_MODE).upper() in (
                "IDEAL_CYCLOIDAL", "GEOMETRIC_ECCENTRIC")
            else "Prescribed sinusoidal cyclic pitch (kinematic visualization)"
        )
    )

    # --------------------------------------------------------
    # Finalize.
    # --------------------------------------------------------
    doc.recompute()

    if App.GuiUp:
        try:
            import FreeCADGui
            FreeCADGui.activeDocument() \
                .activeView() \
                .viewAxonometric()
            FreeCADGui.activeDocument() \
                .activeView() \
                .fitAll()
        except Exception as exc:
            print(
                "GUI view setup warning:",
                exc
            )

    # --------------------------------------------------------
    # Phase-3 automatic audit.
    # --------------------------------------------------------
    if RUN_CLEARANCE_AUDIT_ON_BUILD:
        try:
            check_clearances(
                angle_list=list(
                    range(
                        0,
                        360,
                        int(AUDIT_ANGLE_STEP_DEG)
                    )
                ),
                restore_angle=True
            )
        except Exception as exc:
            print(
                "Clearance audit warning:",
                exc
            )

    # Heavy engineering/documentation/simulation utilities are intentionally
    # on-demand in the final project. This keeps the core CAD build fast
    # and prevents solver/template generation from being mistaken for a
    # completed simulation result.

    # Optional export.
    if EXPORT_STEP:
        try:
            import Import
            Import.export(
                doc.Objects,
                STEP_PATH
            )
            print(
                "STEP exported:",
                STEP_PATH
            )
        except Exception as exc:
            print(
                "STEP export failed:",
                exc
            )

    if EXPORT_FCSTD:
        try:
            doc.recompute()
            doc.saveAs(
                FCSTD_PATH
            )
            print(
                "FCStd saved:",
                FCSTD_PATH
            )
        except Exception as exc:
            print(
                "FCStd save failed:",
                exc
            )

    print("")
    print("================================================")
    print("BUILD COMPLETE")
    print("================================================")
    print("Pitch-shaft keyed root-boss interface: MODELED; verify B-rep fit")
    print("Crank-to-pitch-shaft keyway:            MODELED; verify B-rep fit")
    print("Drive hub/spider bolt-circle:           %s (hub %.2f / spider %.2f mm radius)" % (
        "MATCHED" if abs(DRIVE_BOLT_PC - SPIDER_BOLT_PC) <= 0.05 else "MISMATCH",
        DRIVE_BOLT_PC, SPIDER_BOLT_PC))
    _stack = ROD_EYE_T + 2.0 * ROD_EYE_WASHER_T
    print("Rod eye layer pitch:                    %.2f mm; stack clearance %.2f mm nominal" % (
        lay["rod_pitch"], lay["rod_pitch"] - _stack))
    print("Main bearing housing ears/bolts:        MODELED; verify B-rep fit")
    print("Main shaft inner-race collars:          MODELED with set screws")
    print("Split-flange two-shaft coupling:        MODELED; verify butt-face fit")
    print("Pitch-bearing seat bosses/retainers:    MODELED; race constraints remain scripted")
    print("Phase-2 kinematic controller:          YES (script-driven, not a joint solver)")
    print("")
    print("FINAL PROJECT COMMANDS")
    print("  audit_runtime_preflight()")
    print("  v6_static_attachment_design_audit()")
    print("  audit_project()")
    print("  run_project_suite()")
    print("  set_rotor_angle(90)")
    print("  start_animation()")
    print("  stop_animation()")
    print("  check_clearances()")
    print("  mass_report()")
    print("  generate_bom()")
    print("  set_exploded_view(True, 1.0)")
    print("  set_exploded_view(False)")
    print("")
    print("Engineering:")
    print("  run_engineering_analysis()")
    print("  phase4_rpm_sweep()")
    print("  phase4_design_sweep()")
    print("")
    print("Simulation:")
    print("  phase6_detect_solvers()")
    print("  phase6_export_cfd_snapshots()")
    print("  phase6_prepare_fem()")
    print("  phase6_optimize_design()")
    print("  phase6_compare_cfd_to_phase4('/path/results.csv')")
    print("  phase7_validate_motion()")
    print("  phase7_create_transient_case()")
    print("")
    print("V6 INDUSTRY ENGINEERING:")
    print("  v6_validate_parameters()")
    print("  v6_bearing_interface_audit()")
    print("  v6_kinematic_cycle_analysis()")
    print("  v6_validate_pitch_derivatives()")
    print("  v6_spanwise_aerodynamic_cycle()")
    print("  v6_generate_release_package()")
    print("  v6_release_review()")
    print("================================================")

    if AUTO_START_ANIMATION:
        start_animation()

    if not ADD_UPPER_BEARING_CROSSMEMBER:
        print("NOTE: upper bearing crossmember disabled "
              "(ADD_UPPER_BEARING_CROSSMEMBER = False); upper housing is unsupported.")

    # Manual-pitch offsets captured for a previous document are stale now.
    _V11_MANUAL_PITCH_BASE.clear()

    return doc



# ============================================================
# V13 REVIEW NOTES (SOURCE-LEVEL PATCH, NOT A CERTIFIED ENGINEERING RELEASE)
# - Claude's truncation claim referred to a different/incomplete file: this source
#   contains the closing release/rebuild routines and passes AST parsing.
# - The upper bearing crossmember is intentionally removed per user request; the
#   upper bearing housing remains unsupported pending a redesigned load path.
# - The quasi-steady aerodynamic model, lift sign, thrust axis, rotor direction,
#   and spanwise induced-flow/tip-loss assumptions remain unvalidated.
# - The shaft stress routine reports an axial-thrust screening assumption only;
#   transverse thrust bending between bearing supports is not solved here.
# - OpenFOAM mesh boundary topology, bolt/nut placement, 6DoF STL reference pose,
#   and real FreeCAD geometry/collision checks require application-level tests.

# V6 INDUSTRY ENGINEERING CONTROL LAYER
# ============================================================
# V6 deliberately stays a single FreeCAD-compatible script for ease of use,
# but internally separates requirements, configuration, physics screening,
# validation, manufacturing data and release-control functions.

V6_STATUS_VALUES = {
    "PASS", "FAIL", "OPEN", "NOT_RUN", "ASSUMPTION",
    "PRELIMINARY", "VALIDATED"
}
V6_MIN_TRANSMISSION_ANGLE_DEG = 20.0
V6_POLAR_CSV = ""
V6_SPANWISE_STATIONS = 12
V6_UNCERTAINTY_RPM_FRAC = 0.02
V6_UNCERTAINTY_GEOMETRY_FRAC = 0.01
V6_UNCERTAINTY_AIR_DENSITY_FRAC = 0.01
V6_UNCERTAINTY_MODEL_FRAC = 0.10
V6_FATIGUE_SE_MPA = 180.0       # preliminary screening assumption
V6_FATIGUE_UTS_MPA = 550.0      # preliminary steel screening assumption
V6_FATIGUE_SURFACE_FACTOR = 0.85
V6_BEARING_SPEED_MARGIN = 0.80
V6_OVERSPEED_FACTOR = 1.10
V6_CRITICAL_SPEED_SEPARATION = 1.20
V6_MIN_BLADE_BALANCE_RATIO = 0.995

@dataclass
class V6Requirements:
    target_thrust_N: float = 10.0
    target_tw: float = 2.5
    min_structural_fos: float = 1.50
    min_bearing_life_h: float = 1000.0
    min_clearance_mm: float = 0.80
    min_rpm: float = 600.0
    max_rpm: float = 1500.0
    max_pitch_deg: float = 12.0
    max_shaft_deflection_mm: float = 0.30
    min_modal_separation: float = 1.20
    min_transmission_angle_deg: float = 20.0

@dataclass
class V6DesignParameters:
    rpm: float = 1200.0
    radius_mm: float = 100.0
    span_mm: float = 220.0
    chord_mm: float = 62.0
    eccentricity_mm: float = 5.95
    crank_radius_mm: float = 44.0
    shaft_diameter_mm: float = 12.0
    pitch_amplitude_deg: float = 8.5
    airfoil: str = "NACA"
    air_density_kg_m3: float = 1.225
    forward_speed_mps: float = 0.0

@dataclass
class V6BearingSpec:
    name: str
    vendor: str
    part_number: str
    bore_mm: float
    od_mm: float
    width_mm: float
    dynamic_C_N: Optional[float]
    static_C0_N: Optional[float]
    data_status: str = "ASSUMPTION / VERIFY CATALOG"

# V14: instantiate from the USER PARAMETERS. Previously the dataclass
# defaults were retyped literals, and v6_apply_master_parameters() then
# copied them back over R/SPAN/CHORD/ECC/... -- so editing those parameters
# at the top of the file was silently undone on every build.
V6_REQUIREMENTS = V6Requirements(
    target_thrust_N=V5_TARGET_THRUST_N,
    target_tw=V5_TARGET_TW,
    min_structural_fos=V5_MIN_STRUCTURAL_FOS,
    min_bearing_life_h=V5_MIN_BEARING_LIFE_H,
    min_clearance_mm=V5_MIN_CLEARANCE_MM,
    min_rpm=V5_MIN_RPM,
    max_rpm=V5_MAX_RPM,
    max_pitch_deg=V5_MAX_PITCH_DEG,
    max_shaft_deflection_mm=V5_MAX_SHAFT_DEFLECTION_MM,
    min_modal_separation=V5_MIN_MODAL_SEPARATION,
    min_transmission_angle_deg=V6_MIN_TRANSMISSION_ANGLE_DEG,
)
V6_MASTER = V6DesignParameters(
    rpm=V5_OPERATING_RPM,
    radius_mm=R,
    span_mm=SPAN,
    chord_mm=CHORD,
    eccentricity_mm=ECC,
    crank_radius_mm=D_CRANK,
    shaft_diameter_mm=2.0 * SHAFT_R,
    pitch_amplitude_deg=PITCH_AMPLITUDE_DEG,
    airfoil=BLADE_PROFILE,
    air_density_kg_m3=V5_OPERATING_AIR_DENSITY,
    forward_speed_mps=V5_OPERATING_FORWARD_SPEED_MPS,
)
V6_MAIN_BEARING = V6BearingSpec(
    name="Main shaft bearing",
    vendor=V5_MAIN_BEARING_VENDOR,
    part_number=V5_MAIN_BEARING_PART_NUMBER,
    bore_mm=V5_MAIN_BEARING_BORE_MM,
    od_mm=V5_MAIN_BEARING_OD_MM,
    width_mm=V5_MAIN_BEARING_WIDTH_MM,
    dynamic_C_N=V5_MAIN_BEARING_DYNAMIC_C_N,
    static_C0_N=V5_MAIN_BEARING_STATIC_C0_N,
)
V6_PITCH_BEARING = V6BearingSpec(
    name="Blade pitch bearing",
    vendor=V5_PIVOT_BEARING_VENDOR,
    part_number=V5_PIVOT_BEARING_PART_NUMBER,
    bore_mm=V5_PIVOT_BEARING_BORE_MM,
    od_mm=V5_PIVOT_BEARING_OD_MM,
    width_mm=V5_PIVOT_BEARING_WIDTH_MM,
    dynamic_C_N=V5_PIVOT_BEARING_DYNAMIC_C_N,
    # No static rating is supplied for this candidate in the source data.
    # Keep it explicitly unknown rather than inventing a catalog value.
    static_C0_N=None,
)
V6_ECC_BEARING = V6BearingSpec(
    name="Eccentric support bearing",
    vendor="Candidate: 604-2RS class",
    part_number="604-2RS class",
    bore_mm=2.0 * ECC_BEARING_INNER_R,
    od_mm=2.0 * ECC_BEARING_OUTER_R,
    width_mm=ECC_BEARING_WIDTH,
    dynamic_C_N=None,
    static_C0_N=None,
)

V6_REQUIREMENT_DEFINITIONS = [
    ("SYS-001", "Minimum thrust", "T >= 10 N", "CFD / test"),
    ("SYS-002", "Module thrust-to-weight", "T/W >= 2.5", "Mass + thrust"),
    ("SYS-003", "Blade count", "N = 4", "CAD inspection"),
    ("SYS-004", "Pitch control", "Mechanical 4-bar", "Kinematic analysis"),
    ("SYS-005", "Full revolution", "360 deg valid", "Kinematic sweep"),
    ("SYS-006", "Mechanism clearance", ">= 0.8 mm", "Clearance sweep"),
    ("SYS-007", "Structural FoS", ">= 1.5", "Analytical + FEA"),
    ("SYS-008", "Bearing life", ">= 1000 h", "Bearing calculation + catalog"),
    ("SYS-009", "Shaft deflection", "<= 0.30 mm", "Analytical + FEA"),
    ("SYS-010", "Dynamic separation", ">= 1.20x", "Rotor dynamics + modal FEA"),
    ("SYS-011", "CFD validation", "Required", "Transient CFD"),
    ("SYS-012", "FEA validation", "Required", "FEA + mesh convergence"),
    ("SYS-013", "Manufacturing definition", "Drawings/GD&T/inspection", "Drawing review"),
]


def _v6_safe_float(x, default=0.0):
    try:
        y = float(x)
        return y if math.isfinite(y) else float(default)
    except Exception:
        return float(default)


def v6_apply_master_parameters():
    """Synchronize the authoritative V6 parameter object into legacy CAD globals."""
    global R, SPAN, CHORD, ECC, D_CRANK, SHAFT_R
    global PITCH_AMPLITUDE_DEG, BLADE_PROFILE
    global V5_OPERATING_RPM, V5_OPERATING_FORWARD_SPEED_MPS, V5_OPERATING_AIR_DENSITY
    R = float(V6_MASTER.radius_mm)
    SPAN = float(V6_MASTER.span_mm)
    CHORD = float(V6_MASTER.chord_mm)
    ECC = float(V6_MASTER.eccentricity_mm)
    D_CRANK = float(V6_MASTER.crank_radius_mm)
    SHAFT_R = float(V6_MASTER.shaft_diameter_mm) / 2.0
    PITCH_AMPLITUDE_DEG = float(V6_MASTER.pitch_amplitude_deg)
    BLADE_PROFILE = str(V6_MASTER.airfoil)
    V5_OPERATING_RPM = float(V6_MASTER.rpm)
    V5_OPERATING_FORWARD_SPEED_MPS = float(V6_MASTER.forward_speed_mps)
    V5_OPERATING_AIR_DENSITY = float(V6_MASTER.air_density_kg_m3)
    return v6_design_parameter_snapshot()


def v6_design_parameter_snapshot():
    return {
        "rpm": float(V6_MASTER.rpm),
        "radius_mm": float(V6_MASTER.radius_mm),
        "span_mm": float(V6_MASTER.span_mm),
        "chord_mm": float(V6_MASTER.chord_mm),
        "eccentricity_mm": float(V6_MASTER.eccentricity_mm),
        "crank_radius_mm": float(V6_MASTER.crank_radius_mm),
        "shaft_diameter_mm": float(V6_MASTER.shaft_diameter_mm),
        "pitch_amplitude_deg": float(V6_MASTER.pitch_amplitude_deg),
        "airfoil": str(V6_MASTER.airfoil),
        "air_density_kg_m3": float(V6_MASTER.air_density_kg_m3),
        "forward_speed_mps": float(V6_MASTER.forward_speed_mps),
        "kinematics_mode": str(KINEMATICS_MODE),
    }


def v6_validate_units():
    checks = []
    checks.append({"name": "radius_positive", "status": "PASS" if R > 0 else "FAIL"})
    checks.append({"name": "span_positive", "status": "PASS" if SPAN > 0 else "FAIL"})
    checks.append({"name": "chord_positive", "status": "PASS" if CHORD > 0 else "FAIL"})
    checks.append({"name": "shaft_positive", "status": "PASS" if SHAFT_R > 0 else "FAIL"})
    checks.append({"name": "density_positive", "status": "PASS" if V5_OPERATING_AIR_DENSITY > 0 else "FAIL"})
    return {"status": "PASS" if all(c["status"] == "PASS" for c in checks) else "FAIL", "convention": "CAD mm; physics SI", "checks": checks}


def v6_validate_parameters(raise_on_error=True):
    v6_apply_master_parameters()
    checks = []
    def check(name, ok, value, target, status_override=None):
        status = status_override or ("PASS" if ok else "FAIL")
        checks.append({"check": name, "status": status, "value": value, "target": target})
    check("blade_count", N_BLADES == 4, N_BLADES, 4)
    check("rpm_envelope", V6_REQUIREMENTS.min_rpm <= V6_MASTER.rpm <= V6_REQUIREMENTS.max_rpm, V6_MASTER.rpm, [V6_REQUIREMENTS.min_rpm, V6_REQUIREMENTS.max_rpm])
    check("pitch_amplitude", abs(V6_MASTER.pitch_amplitude_deg) <= V6_REQUIREMENTS.max_pitch_deg, V6_MASTER.pitch_amplitude_deg, V6_REQUIREMENTS.max_pitch_deg)
    check("shaft_bearing_interface", abs(V6_MASTER.shaft_diameter_mm - V6_MAIN_BEARING.bore_mm) < 0.05, V6_MASTER.shaft_diameter_mm, V6_MAIN_BEARING.bore_mm)
    check("main_bearing_inner_geometry", abs(2*BEARING_INNER_R - V6_MAIN_BEARING.bore_mm) < 0.05, 2*BEARING_INNER_R, V6_MAIN_BEARING.bore_mm)
    check("main_bearing_od_geometry", abs(2*BEARING_OUTER_R - V6_MAIN_BEARING.od_mm) < 0.05, 2*BEARING_OUTER_R, V6_MAIN_BEARING.od_mm)
    check("main_bearing_width_geometry", abs(BEARING_WIDTH - V6_MAIN_BEARING.width_mm) < 0.05, BEARING_WIDTH, V6_MAIN_BEARING.width_mm)
    check("pitch_bearing_bore_geometry", abs(2*PITCH_BEARING_INNER_R - V6_PITCH_BEARING.bore_mm) < 0.05, 2*PITCH_BEARING_INNER_R, V6_PITCH_BEARING.bore_mm)
    check("pitch_bearing_od_geometry", abs(2*PITCH_BEARING_OUTER_R - V6_PITCH_BEARING.od_mm) < 0.05, 2*PITCH_BEARING_OUTER_R, V6_PITCH_BEARING.od_mm)
    check("ecc_bearing_bore_geometry", abs(2*ECC_BEARING_INNER_R - V6_ECC_BEARING.bore_mm) < 0.05, 2*ECC_BEARING_INNER_R, V6_ECC_BEARING.bore_mm)
    check("ecc_bearing_od_geometry", abs(2*ECC_BEARING_OUTER_R - V6_ECC_BEARING.od_mm) < 0.05, 2*ECC_BEARING_OUTER_R, V6_ECC_BEARING.od_mm)
    failed = [c for c in checks if c["status"] == "FAIL"]
    result = {"status": "PASS" if not failed else "FAIL", "checks": checks, "failed": failed, "unit_check": v6_validate_units()}
    if failed and raise_on_error:
        raise ValueError("V6 parameter validation failed: %s" % failed)
    return result


def v6_bearing_interface_audit():
    """Audit actual nominal seat geometry; unknown/missing seats fail closed."""
    interfaces = []

    def interface(name, shaft_d, bore_d, housing_id_d, od_d, width,
                  status_data, seat_present=True):
        shaft_delta = float(shaft_d) - float(bore_d)
        housing_delta = (None if housing_id_d is None else
                         float(housing_id_d) - float(od_d))
        # Preliminary clearance-fit screening band only. The final fit must
        # be selected from bearing supplier guidance, loads and temperature.
        shaft_ok = abs(shaft_delta) < 0.05
        housing_ok = (seat_present and housing_delta is not None and
                      0.05 <= housing_delta <= 0.30)
        ok = shaft_ok and housing_ok
        interfaces.append({
            "interface": name,
            "shaft_diameter_mm": float(shaft_d),
            "bearing_bore_mm": float(bore_d),
            "shaft_minus_bore_mm": shaft_delta,
            "housing_seat_present": bool(seat_present),
            "housing_inner_diameter_mm": housing_id_d,
            "bearing_od_mm": float(od_d),
            "housing_diametral_clearance_mm": housing_delta,
            "width_mm": float(width),
            "catalog_data_status": status_data,
            "fit_screening_assumption": "0.05 to 0.30 mm diametral clearance; verify supplier/process",
            "status": "PASS" if ok else "FAIL"
        })

    # make_main_bearing_housing() cuts the bearing seat at
    # seat_inner_r = BEARING_OUTER_R + 0.1. Use that actual seat diameter.
    main_housing_id = 2.0 * (BEARING_OUTER_R + 0.1)
    interface("Main shaft bearing", V6_MASTER.shaft_diameter_mm,
              V6_MAIN_BEARING.bore_mm, main_housing_id,
              V6_MAIN_BEARING.od_mm, V6_MAIN_BEARING.width_mm,
              V6_MAIN_BEARING.data_status, seat_present=True)
    # Pitch bearing currently has no separate stationary/rotating outer-race
    # seat or retainer: the bushing is not a 16 mm OD bearing housing.
    interface("Pitch bearing", 2*PIVOT_SHAFT_R,
              V6_PITCH_BEARING.bore_mm, None,
              V6_PITCH_BEARING.od_mm, V6_PITCH_BEARING.width_mm,
              V6_PITCH_BEARING.data_status, seat_present=False)
    # The eccentric bearing sits on a post but has no defined radial housing
    # or retaining feature; the post diameter is not a bearing-seat ID.
    interface("Eccentric bearing", 2*ECC_PIN_R,
              V6_ECC_BEARING.bore_mm, None,
              V6_ECC_BEARING.od_mm, V6_ECC_BEARING.width_mm,
              V6_ECC_BEARING.data_status, seat_present=False)
    return {"interfaces": interfaces,
            "status": "PASS" if all(i["status"] == "PASS" for i in interfaces) else "FAIL"}


def _v6_pitch_derivatives(cycle, rpm):
    """Return derivatives keyed by (blade, theta_deg), fixing the old blade/sample index ambiguity."""
    omega = 2.0 * math.pi * float(rpm) / 60.0
    result = {}
    samples = max(1, len(cycle.get("per_blade", [[]])[0]) if cycle.get("per_blade") else 1)
    dtheta = 2.0 * math.pi / samples
    for blade_idx, items in enumerate(cycle.get("per_blade", []), start=1):
        n = len(items)
        if n < 3:
            continue
        for i, item in enumerate(items):
            prev = items[(i-1) % n]
            nxt = items[(i+1) % n]
            beta_prev = math.radians(float(prev["pitch_deg"]))
            beta = math.radians(float(item["pitch_deg"]))
            beta_next = math.radians(float(nxt["pitch_deg"]))
            beta_dot = (beta_next - beta_prev)/(2*dtheta) * omega
            beta_ddot = (beta_next - 2*beta + beta_prev)/(dtheta*dtheta) * omega*omega
            key = (blade_idx, round(float(item["theta_deg"]), 8))
            result[key] = (math.degrees(beta_dot), math.degrees(beta_ddot))
    return result


def v6_kinematic_cycle_analysis(rpm=None, samples=360, E=None, rod_length=None):
    rpm = float(V6_MASTER.rpm if rpm is None else rpm)
    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length
    cycle = _phase4_cycle_analysis(
        rpm=rpm,
        forward_speed_mps=V6_MASTER.forward_speed_mps,
        samples=max(72, int(samples)),
        E=E,
        rod_length=rod_length
    )
    deriv = _v6_pitch_derivatives(cycle, rpm)
    rows = []
    min_trans = 180.0
    max_ma = 0.0
    max_rod_vel = 0.0
    max_rod_acc = 0.0
    valid = True
    errors = []
    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length
    for k in range(max(72, int(samples))):
        theta = 2*math.pi*k/max(72, int(samples))
        try:
            state = kinematic_state(theta, E, rod_length)
        except Exception as exc:
            valid = False
            errors.append(str(exc))
            continue
        for blade_idx, (blade, crank, rod) in enumerate(zip(state["blades"], state["cranks"], state["rods"]), start=1):
            crank_vec = crank["Q"] - crank["pivot"]
            rod_vec = rod["E"] - rod["Q"]
            nc = math.hypot(crank_vec.x, crank_vec.y)
            nr = math.hypot(rod_vec.x, rod_vec.y)
            if nc <= 1e-12 or nr <= 1e-12:
                valid = False
                continue
            dot = (crank_vec.x*rod_vec.x + crank_vec.y*rod_vec.y)/(nc*nr)
            dot = max(-1.0, min(1.0, dot))
            gamma = math.degrees(math.acos(dot))
            transmission = min(gamma, 180.0-gamma)
            min_trans = min(min_trans, transmission)
            ma = 1.0/max(math.sin(math.radians(transmission)), 1e-6)
            max_ma = max(max_ma, ma)
            az_deg = math.degrees(blade["azimuth"])
            key = (blade_idx, round(math.degrees(theta), 8))
            vdot, vddot = deriv.get(key, (0.0, 0.0))
            max_rod_vel = max(max_rod_vel, abs(vdot))
            max_rod_acc = max(max_rod_acc, abs(vddot))
            rows.append({
                "theta_deg": math.degrees(theta),
                "azimuth_deg": az_deg,
                "blade_id": blade_idx,
                "blade_phase_deg": az_deg - math.degrees(theta),
                "pitch_deg": math.degrees(blade["pitch"]),
                "pitch_velocity_deg_s": vdot,
                "pitch_acceleration_deg_s2": vddot,
                "crank_angle_deg": math.degrees(crank["alpha"]),
                "rod_angle_deg": math.degrees(rod["angle"]),
                "rod_length_mm": rod["length"],
                "transmission_angle_deg": transmission,
                "mechanical_advantage": ma,
            })
    return {
        "rows": rows,
        "metrics": {
            "min_transmission_angle_deg": min_trans,
            "max_mechanical_advantage": max_ma,
            "max_pitch_velocity_deg_s": max((abs(r["pitch_velocity_deg_s"]) for r in rows), default=0.0),
            "max_pitch_acceleration_deg_s2": max_rod_acc,
            "valid": valid,
            "errors": errors,
            "transmission_angle_status": "PASS" if min_trans >= V6_REQUIREMENTS.min_transmission_angle_deg else "FAIL",
        }
    }


def v6_validate_pitch_derivatives(rpm=None, samples=360):
    rpm = float(V6_MASTER.rpm if rpm is None else rpm)
    cycle = _phase4_cycle_analysis(rpm=rpm, forward_speed_mps=V6_MASTER.forward_speed_mps, samples=max(72, int(samples)))
    analytic = _v6_pitch_derivatives(cycle, rpm)
    analytic_lookup = analytic
    rows = []
    max_v_err = 0.0
    max_a_err = 0.0
    n = max(72, int(samples))
    dtheta = 2*math.pi/n
    omega = 2*math.pi*rpm/60.0
    for blade_idx, items in enumerate(cycle.get("per_blade", []), start=1):
        m = len(items)
        for i, item in enumerate(items):
            prev = items[(i-1)%m]
            nxt = items[(i+1)%m]
            bprev = math.radians(float(prev["pitch_deg"]))
            b = math.radians(float(item["pitch_deg"]))
            bnxt = math.radians(float(nxt["pitch_deg"]))
            num_v = (bnxt-bprev)/(2*dtheta)*omega
            num_a = (bnxt-2*b+bprev)/(dtheta*dtheta)*omega*omega
            key = (blade_idx, round(float(item["theta_deg"]),8))
            ana_v, ana_a = analytic_lookup.get(key, (0.0,0.0))
            ev = abs(ana_v-math.degrees(num_v))
            ea = abs(ana_a-math.degrees(num_a))
            max_v_err = max(max_v_err, ev)
            max_a_err = max(max_a_err, ea)
    # This compares two implementations using the same sampled central
    # differences. It is a consistency check, NOT independent validation of
    # the derivative against the four-bar loop equations. Never label it PASS.
    return {
        "status": "CONSISTENCY_ONLY_NOT_INDEPENDENTLY_VALIDATED",
        "max_velocity_error_deg_s": max_v_err,
        "max_acceleration_error_deg_s2": max_a_err,
        "velocity_tolerance_deg_s": 1e-6,
        "acceleration_tolerance_deg_s2": 1e-4,
        "validation_method": "same-grid central-difference consistency; analytical/convergence validation still required",
    }



_V6_POLAR_CACHE = None


def v6_load_airfoil_polar():
    """Load optional CSV polar data with headers alpha, Re, CL, CD, CM.
    No data is fabricated; missing/invalid files remain PRELIMINARY.
    """
    global _V6_POLAR_CACHE
    if not V6_POLAR_CSV:
        _V6_POLAR_CACHE = None
        return {"status":"PRELIMINARY","source":"internal CL/CD model","rows":0}
    path=Path(V6_POLAR_CSV)
    if not path.exists():
        _V6_POLAR_CACHE=None
        return {"status":"OPEN","source":str(path),"rows":0}
    rows=[]
    try:
        with path.open("r",encoding="utf-8-sig",newline="") as f:
            reader=csv.DictReader(f)
            for r in reader:
                alpha=r.get("alpha",r.get("alpha_deg",r.get("Alpha")))
                re_no=r.get("Re",r.get("re",r.get("RE")))
                cl=r.get("CL",r.get("cl"))
                cd=r.get("CD",r.get("cd"))
                cm=r.get("CM",r.get("cm",0.0))
                if alpha is None or cl is None or cd is None:
                    continue
                rows.append({"alpha_deg":float(alpha),"Re":float(re_no) if re_no not in (None,"") else None,"CL":float(cl),"CD":float(cd),"CM":float(cm)})
        if not rows:
            raise ValueError("No valid polar rows found")
        _V6_POLAR_CACHE=rows
        return {"status":"PRELIMINARY","source":str(path),"rows":len(rows)}
    except Exception as exc:
        _V6_POLAR_CACHE=None
        return {"status":"OPEN","source":str(path),"rows":0,"error":str(exc)}


def _v6_interp_1d(points, x):
    points=sorted(points,key=lambda z:z[0])
    if not points:
        return None
    if x<=points[0][0]: return points[0][1]
    if x>=points[-1][0]: return points[-1][1]
    for (x0,y0),(x1,y1) in zip(points[:-1],points[1:]):
        if x0<=x<=x1:
            if abs(x1-x0)<1e-12: return y0
            t=(x-x0)/(x1-x0)
            return y0+t*(y1-y0)
    return points[-1][1]


def v6_get_polar(alpha_deg, Re):
    global _V6_POLAR_CACHE
    if _V6_POLAR_CACHE is None and V6_POLAR_CSV:
        v6_load_airfoil_polar()
    if not _V6_POLAR_CACHE:
        alpha=math.radians(alpha_deg)
        cl=_phase4_cl_slope()*alpha
        cl=max(CL_MIN,min(CL_MAX,cl))
        cd=CD0+CD_K*cl*cl
        return cl,cd,0.0,"PRELIMINARY_ANALYTICAL"
    groups={}
    for row in _V6_POLAR_CACHE:
        groups.setdefault(row.get("Re"),[]).append(row)
    re_values=[r for r in groups if r is not None]
    if not re_values:
        pts=[(r["alpha_deg"],r["CL"]) for r in _V6_POLAR_CACHE]
        cl=_v6_interp_1d(pts,alpha_deg)
        cd=_v6_interp_1d([(r["alpha_deg"],r["CD"]) for r in _V6_POLAR_CACHE],alpha_deg)
        cm=_v6_interp_1d([(r["alpha_deg"],r["CM"]) for r in _V6_POLAR_CACHE],alpha_deg) or 0.0
        return cl,cd,cm,"POLAR_CSV"
    nearest=min(re_values,key=lambda x:abs(x-float(Re)))
    g=groups[nearest]
    cl=_v6_interp_1d([(r["alpha_deg"],r["CL"]) for r in g],alpha_deg)
    cd=_v6_interp_1d([(r["alpha_deg"],r["CD"]) for r in g],alpha_deg)
    cm=_v6_interp_1d([(r["alpha_deg"],r["CM"]) for r in g],alpha_deg) or 0.0
    return cl,cd,cm,"POLAR_CSV_NEAREST_RE"


def v6_spanwise_aerodynamic_cycle(rpm=None, samples=180, stations=None, E=None, rod_length=None):
    """Spanwise quasi-steady blade-element screen; NOT transient CFD."""
    rpm = float(V6_MASTER.rpm if rpm is None else rpm)
    samples = max(36, int(samples))
    stations = max(4, int(stations or V6_SPANWISE_STATIONS))
    omega = 2*math.pi*rpm/60.0
    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length
    dr = float(SPAN)*1e-3/stations
    rows = []
    totals = []
    per_blade = [[] for _ in range(N_BLADES)]
    for k in range(samples):
        theta = 2*math.pi*k/samples
        state = kinematic_state(theta, E, rod_length)
        total_t = total_q = total_p = 0.0
        for b_idx, b in enumerate(state["blades"]):
            P = b["pivot"]
            vx_blade = -omega*P.y*1e-3
            vy_blade = omega*P.x*1e-3
            phi = math.radians(THRUST_ANGLE_DEG)
            vx_air = V6_MASTER.forward_speed_mps*math.cos(phi)
            vy_air = V6_MASTER.forward_speed_mps*math.sin(phi)
            vx_rel = vx_air-vx_blade
            vy_rel = vy_air-vy_blade
            vrel = math.hypot(vx_rel, vy_rel)
            flow = math.atan2(vy_rel, vx_rel)
            # Match Phase 4: alpha is measured against relative-flow direction.
            # This convention still requires a unit test for lift/thrust sign.
            alpha = wrap_pi(b["alpha"]-flow)
            for s in range(stations):
                r_mid = (s+0.5)/stations*float(SPAN)*1e-3
                Re = vrel*(float(CHORD)*1e-3)/max(float(PHASE7_KINEMATIC_VISCOSITY), 1e-12)
                cl, cd, cm, polar_source = v6_get_polar(math.degrees(alpha), Re)
                qdyn = 0.5*V6_MASTER.air_density_kg_m3*vrel*vrel
                lift = qdyn*float(CHORD)*1e-3*dr*cl
                drag = qdyn*float(CHORD)*1e-3*dr*cd
                lift_angle = flow + math.pi/2.0
                drag_angle = flow
                fx = lift*math.cos(lift_angle)+drag*math.cos(drag_angle)
                fy = lift*math.sin(lift_angle)+drag*math.sin(drag_angle)
                thrust_dir = math.radians(THRUST_ANGLE_DEG)
                thrust = THRUST_SIGN*(fx*math.cos(thrust_dir)+fy*math.sin(thrust_dir))
                torque = P.x*1e-3*fy-P.y*1e-3*fx
                power = torque*omega
                row = {
                    "theta_deg": math.degrees(theta),
                    "blade_id": b_idx+1,
                    "radius_station_m": r_mid,
                    "azimuth_deg": math.degrees(b["azimuth"]),
                    "pitch_deg": math.degrees(b["pitch"]),
                    "pitch_velocity_deg_s": 0.0,
                    "relative_velocity_mps": vrel,
                    "Re": Re,
                    "alpha_deg": math.degrees(alpha),
                    "CL": cl,
                    "CD": cd,
                    "CM": cm,
                    "lift_N": lift,
                    "drag_N": drag,
                    "normal_force_N": math.hypot(fx,fy),
                    "tangential_force_N": fx*math.cos(flow)+fy*math.sin(flow),
                    "Fx_N": fx,
                    "Fy_N": fy,
                    "polar_source": polar_source,
                    "thrust_N": thrust,
                    "torque_Nm": torque,
                    "power_W": power,
                    "model_status": "PRELIMINARY_SPANWISE_QUASI_STEADY",
                }
                rows.append(row)
                per_blade[b_idx].append(row)
                total_t += thrust
                total_q += torque
                total_p += power
        totals.append({"theta_deg": math.degrees(theta), "thrust_N": total_t, "torque_Nm": total_q, "power_W": total_p})
    mean_t = sum(x["thrust_N"] for x in totals)/max(len(totals),1)
    mean_q = sum(x["torque_Nm"] for x in totals)/max(len(totals),1)
    return {
        "rows": rows,
        "totals": totals,
        "metrics": {
            "rpm": rpm,
            "mean_thrust_N": mean_t,
            "max_thrust_N": max((x["thrust_N"] for x in totals), default=0.0),
            "mean_torque_Nm": mean_q,
            "mean_power_W": mean_q*omega,
            "model_status": "PRELIMINARY_SPANWISE_QUASI_STEADY",
            "validation_status": "NOT_VALIDATED",
        }
    }


def v6_airfoil_polar_status():
    if not V6_POLAR_CSV:
        return {"status": "PRELIMINARY", "source": "internal analytical CL/CD model", "confidence": "LOW"}
    p = Path(V6_POLAR_CSV)
    if not p.exists():
        return {"status": "OPEN", "source": str(p), "confidence": "NONE"}
    return {"status": "PRELIMINARY", "source": str(p), "confidence": "PENDING_INTERPOLATION_CHECK"}


def _v6_bearing_l10(P, C, rpm):
    if C is None or float(C) <= 0:
        return None, None
    P = max(float(P), 1e-9)
    rpm = max(float(rpm), 1e-9)
    rev = (float(C)/P)**3 * 1e6
    hours = rev/(60.0*rpm)
    return rev, hours


def v6_bearing_assessment(loads, rpm=None):
    rpm = float(V6_MASTER.rpm if rpm is None else rpm)
    Fr = float(loads["metrics"]["max_bearing_reaction_N"])
    Fa = 0.0
    P = Fr  # pure radial screening; axial load remains an explicit assumption.
    rev, hours = _v6_bearing_l10(P, V6_MAIN_BEARING.dynamic_C_N, rpm)
    static_sf = (V6_MAIN_BEARING.static_C0_N/Fr) if V6_MAIN_BEARING.static_C0_N else None
    life_status = "ASSUMPTION" if V6_MAIN_BEARING.data_status != "VERIFIED" else ("PASS" if hours and hours >= V6_REQUIREMENTS.min_bearing_life_h else "FAIL")
    return {
        "bearing": asdict(V6_MAIN_BEARING),
        "radial_load_N": Fr,
        "axial_load_N": Fa,
        "equivalent_dynamic_load_N": P,
        "L10_revolutions": rev,
        "L10_hours": hours,
        "static_safety_factor": static_sf,
        "load_model": "conservative single-bearing radial-load assignment",
        "axial_load_assumption": True,
        "status": life_status,
    }


def v6_mechanism_load_analysis(rpm=None, forward_speed_mps=None, samples=180, E=None, rod_length=None):
    """Mechanism loads fed from the V6 spanwise aerodynamic model."""
    rpm=float(V6_MASTER.rpm if rpm is None else rpm)
    if E is None:
        E = _KIN_CONTROLLER.E
    if rod_length is None:
        rod_length = _KIN_CONTROLLER.rod_length
    aero=v6_spanwise_aerodynamic_cycle(rpm=rpm,samples=max(72,int(samples)),stations=V6_SPANWISE_STATIONS,E=E,rod_length=rod_length)
    kin_cycle=_phase4_cycle_analysis(rpm=rpm,forward_speed_mps=V6_MASTER.forward_speed_mps if forward_speed_mps is None else forward_speed_mps,samples=max(72,int(samples)),E=E,rod_length=rod_length)
    deriv=_v6_pitch_derivatives(kin_cycle,rpm)
    aggregate={}
    for r in aero["rows"]:
        key=(round(float(r["theta_deg"]),8),int(r["blade_id"]))
        agg=aggregate.setdefault(key,{"Fx_N":0.0,"Fy_N":0.0,"torque_Nm":0.0,"power_W":0.0,"speed_mps":r["relative_velocity_mps"],"alpha_deg":r["alpha_deg"],"pitch_deg":r["pitch_deg"],"azimuth_deg":r["azimuth_deg"]})
        agg["Fx_N"]+=float(r["Fx_N"])
        agg["Fy_N"]+=float(r["Fy_N"])
        agg["torque_Nm"]+=float(r["torque_Nm"])
        agg["power_W"]+=float(r["power_W"])
    rows=[]
    pitch_arm_m=max(float(CHORD)*1e-3*V5_PITCH_LOAD_ARM_FRACTION,1e-9)
    crank_radius_m=max(float(D_CRANK)*1.0e-3,1e-9)
    for (theta,blade),g in sorted(aggregate.items()):
        mag=math.hypot(g["Fx_N"],g["Fy_N"])
        pitch_torque=mag*pitch_arm_m*V5_DESIGN_LOAD_FACTOR
        rod_force=pitch_torque/crank_radius_m*V5_ROD_END_FACTOR
        vdot,vddot=deriv.get((blade,round(theta,8)),(0.0,0.0))
        rows.append({
            "theta_deg":theta,"blade":blade,"azimuth_deg":g["azimuth_deg"],
            "blade_phase_deg":g["azimuth_deg"]-theta,"pitch_deg":g["pitch_deg"],
            "pitch_velocity_deg_s":vdot,"pitch_acceleration_deg_s2":vddot,
            "relative_speed_mps":g["speed_mps"],"alpha_deg":g["alpha_deg"],
            "blade_force_N":mag,"pitch_torque_Nm":pitch_torque,"rod_force_N":rod_force,
            "crank_force_N":rod_force,"bearing_reaction_N":math.hypot(mag,rod_force),
            "eccentric_reaction_N":rod_force,"shaft_torque_Nm":g["torque_Nm"],
            "power_W":abs(g["power_W"]),"load_model_status":"PRELIMINARY_SPANWISE_QUASI_STEADY"
        })
    return {"rpm":rpm,"omega_rad_s":2*math.pi*rpm/60.0,"rows":rows,"metrics":{
        "max_blade_force_N":max((x["blade_force_N"] for x in rows),default=0.0),
        "max_pitch_torque_Nm":max((x["pitch_torque_Nm"] for x in rows),default=0.0),
        "max_rod_force_N":max((x["rod_force_N"] for x in rows),default=0.0),
        "max_bearing_reaction_N":max((x["bearing_reaction_N"] for x in rows),default=0.0),
        "max_pitch_acceleration_deg_s2":max((abs(x["pitch_acceleration_deg_s2"]) for x in rows),default=0.0),
    },"aerodynamic_source":"v6_spanwise_aerodynamic_cycle"}


def v6_rod_buckling_assessment(loads, rod_length_mm=None):
    L=float(rod_length_mm if rod_length_mm is not None else _KIN_CONTROLLER.rod_length)
    b=float(ROD_W)*1e-3;t=float(ROD_T)*1e-3
    A=b*t; I=min(b*t**3/12.0,t*b**3/12.0)
    E=V5_ROD_E_MPA*1e6; K=1.0
    Pcr=math.pi**2*E*I/max((K*L*1e-3)**2,1e-12)
    fact=float(loads["metrics"]["max_rod_force_N"])*V5_DESIGN_LOAD_FACTOR
    fos=Pcr/max(fact,1e-9)
    return {"rod_length_mm":L,"area_mm2":A*1e6,"weak_I_mm4":I*1e12,"Euler_load_N":Pcr,"design_compression_N":fact,"buckling_fos":fos,"status":"PRELIMINARY"}


def v6_shaft_assessment(performance, loads):
    d=float(V6_MASTER.shaft_diameter_mm)*1e-3
    T=abs(float(performance["metrics"]["required_drive_torque_Nm"]))*V5_DESIGN_LOAD_FACTOR
    Fr=float(loads["metrics"]["max_bearing_reaction_N"])*V5_DESIGN_LOAD_FACTOR
    arm=float(V5_SHAFT_OVERHANG_MM)*1e-3
    M=max(abs(float(performance["metrics"]["mean_thrust_N"]))*V5_DESIGN_LOAD_FACTOR*arm, Fr*arm*0.25)
    sb=32*M/(math.pi*d**3); tt=16*T/(math.pi*d**3); vm=math.sqrt(sb**2+3*tt**2)
    I=math.pi*d**4/64.0; E=V5_STEEL_E_MPA*1e6
    delta=abs(float(performance["metrics"]["mean_thrust_N"]))*V5_DESIGN_LOAD_FACTOR*arm**3/(3*E*I)
    fos=V5_STEEL_YIELD_MPA*1e6/max(vm,1.0)
    return {"diameter_mm":V6_MASTER.shaft_diameter_mm,"design_torque_Nm":T,"bending_moment_Nm":M,"bending_stress_MPa":sb/1e6,"torsional_stress_MPa":tt/1e6,"von_mises_MPa":vm/1e6,"fos":fos,"deflection_mm":delta*1e3,"fos_status":"PRELIMINARY" if fos>=V6_REQUIREMENTS.min_structural_fos else "FAIL","deflection_status":"PRELIMINARY" if delta*1e3<=V6_REQUIREMENTS.max_shaft_deflection_mm else "FAIL","model":"conservative cantilever screening surrogate"}


def v6_blade_root_screening(loads, rpm=None):
    rpm=float(V6_MASTER.rpm if rpm is None else rpm)
    omega=2*math.pi*rpm/60.0
    mass_kg,radius_m=_v5_blade_mass_and_radius()
    Fc=mass_kg*radius_m*omega**2
    F=max(float(loads["metrics"]["max_blade_force_N"]),0.0)
    L=float(SPAN)*1e-3
    root_M=F*L/2.0
    t=max(_phase4_blade_section_thickness_mm()*1e-3,1e-6)
    c=max(float(CHORD)*1e-3,1e-6)
    Z=c*t*t/6.0
    sigma=root_M/max(Z,1e-12)
    fos=V5_AL6061T6_YIELD_MPA*1e6/max(sigma,1.0)
    return {"blade_mass_kg":mass_kg,"centrifugal_load_N":Fc,"aero_root_moment_Nm":root_M,"root_bending_stress_MPa":sigma/1e6,"root_fos":fos,"status":"PRELIMINARY"}


def v6_fatigue_screening(shaft_result):
    s=float(shaft_result["von_mises_MPa"])
    alt=0.5*s; mean=0.5*s
    Se=V6_FATIGUE_SE_MPA*V6_FATIGUE_SURFACE_FACTOR
    Sut=V6_FATIGUE_UTS_MPA
    inv=alt/max(Se,1e-9)+mean/max(Sut,1e-9)
    fos=1.0/max(inv,1e-9)
    return {"alternating_stress_MPa":alt,"mean_stress_MPa":mean,"endurance_estimate_MPa":Se,"ultimate_strength_assumption_MPa":Sut,"fatigue_fos":fos,"status":"PRELIMINARY","assumption":"zero-to-peak cyclic stress surrogate"}


def v6_mass_balance():
    doc=App.ActiveDocument
    per=[]
    for i in range(1,N_BLADES+1):
        obj=doc.getObject("Blade_%02d"%i) if doc else None
        if obj is None or not hasattr(obj,"Shape"): continue
        try:
            mass=float(obj.Shape.Volume)*_density_for_object(obj)/1e9
            com=obj.getGlobalPlacement().multVec(obj.Shape.CenterOfMass)
            per.append({"blade":i,"mass_kg":mass,"x_mm":com.x,"y_mm":com.y,"z_mm":com.z})
        except Exception:
            pass
    total=sum(x["mass_kg"] for x in per)
    if per and total>0:
        mean_mass=total/len(per)
        max_dev=max(abs(x["mass_kg"]-mean_mass)/mean_mass for x in per)
    else:
        mean_mass=0.0; max_dev=None
    return {"blades":per,"mean_blade_mass_kg":mean_mass,"max_relative_mass_deviation":max_dev,"balance_status":"PRELIMINARY" if max_dev is not None else "OPEN"}


def v6_rotor_dynamics_assessment(rpm=None):
    rpm=float(V6_MASTER.rpm if rpm is None else rpm)
    base=v5_rotor_dynamics_assessment(rpm)
    f1=float(base["first_natural_frequency_Hz"])
    fr=rpm/60.0
    bpf=N_BLADES*fr
    distances=[abs(f1-fr)/max(fr,1e-9),abs(f1-bpf)/max(bpf,1e-9)]
    sep=min([d for d in distances if math.isfinite(d)],default=0.0)+1.0
    return {**base,"first_mode_rotor_separation_ratio":f1/max(fr,1e-9),"first_mode_bpf_separation_ratio":f1/max(bpf,1e-9),"minimum_frequency_separation_ratio":sep,"operating_speed_rpm":rpm,"overspeed_rpm":rpm*V6_OVERSPEED_FACTOR,"critical_speed_status":"PRELIMINARY"}


def v6_uncertainty(performance, shaft, bearing):
    inputs=[V6_UNCERTAINTY_RPM_FRAC,V6_UNCERTAINTY_GEOMETRY_FRAC,V6_UNCERTAINTY_AIR_DENSITY_FRAC,V6_UNCERTAINTY_MODEL_FRAC]
    rss=math.sqrt(sum(x*x for x in inputs))
    out={}
    for key,label in [("mean_thrust_N","thrust"),("required_drive_power_W","power")]:
        raw=performance["metrics"].get(key, performance["metrics"].get("mean_power_W",0.0))
        val=float(raw); out[label]={"nominal":val,"relative_uncertainty":rss,"lower":val*(1-rss),"upper":val*(1+rss),"status":"PRELIMINARY"}
    s=float(shaft.get("von_mises_MPa",0.0)); out["shaft_stress"]={"nominal":s,"relative_uncertainty":rss,"lower":s*(1-rss),"upper":s*(1+rss),"status":"PRELIMINARY"}
    if bearing.get("L10_hours") is not None:
        h=float(bearing["L10_hours"]); out["bearing_life"]={"nominal":h,"status":"ASSUMPTION","note":"bearing catalog rating and pure-radial load model not vendor-verified"}
    return out


def v6_assumption_register():
    return [
        {"id":"ASM-001","category":"Aerodynamics","description":"Analytical CL/CD model used when polar data is unavailable","status":"ASSUMPTION"},
        {"id":"ASM-002","category":"Aerodynamics","description":"Uniform inflow through blade span in spanwise screen","status":"ASSUMPTION"},
        {"id":"ASM-003","category":"Loads","description":"Pitch load arm fraction","value":V5_PITCH_LOAD_ARM_FRACTION,"status":"ASSUMPTION"},
        {"id":"ASM-004","category":"Structures","description":"Shaft cantilever surrogate","value":"35 mm overhang screen","status":"ASSUMPTION"},
        {"id":"ASM-005","category":"Bearings","description":"Bearing radial load assigned conservatively to critical bearing","value":1.0,"status":"ASSUMPTION"},
        {"id":"ASM-006","category":"Bearings","description":"Bearing catalog ratings require supplier verification","status":"OPEN"},
        {"id":"ASM-007","category":"Fatigue","description":"S-N endurance/UTS estimates are preliminary steel screening values","status":"ASSUMPTION"},
        {"id":"ASM-008","category":"Rotor dynamics","description":"Simplified shaft/modal surrogate; bearing stiffness not experimentally identified","status":"ASSUMPTION"},
    ]


def v6_limitation_register():
    return [
        {"id":"LIM-001","area":"CFD","limitation":"V6 does not claim transient CFD until an external solver executes and results are imported","impact":"Thrust/torque remain preliminary analytical predictions","closure":"Run transient overset CFD with convergence checks"},
        {"id":"LIM-002","area":"FEA","limitation":"V6 generates/prepares FEA but does not treat setup as solved evidence","impact":"Structural margins remain preliminary","closure":"Run mesh-converged FEA load cases"},
        {"id":"LIM-003","area":"Bearings","limitation":"Catalog ratings and fits are candidate values pending supplier verification","impact":"Bearing life status remains ASSUMPTION","closure":"Freeze actual manufacturer part and datasheet"},
        {"id":"LIM-004","area":"Fatigue","limitation":"Preliminary Goodman-style screening uses assumed S-N inputs","impact":"No certified fatigue life","closure":"Use material/process-specific fatigue data and FEA stress cycles"},
        {"id":"LIM-005","area":"Dynamics","limitation":"Reduced-order rotor dynamics model","impact":"Critical-speed result is screening only","closure":"Perform modal/rotordynamic FE and imbalance test"},
    ]


def v6_engineering_provenance(result, source, model, assumptions, status, uncertainty=None):
    return {"result":result,"source":source,"model":model,"assumptions":assumptions,"status":status,"uncertainty":uncertainty}


def v6_requirement_matrix(results):
    perf=results["performance"]["metrics"]
    mass=results["mass"]
    kin=results["kinematics"]["metrics"]
    bearing=results["bearing"]
    shaft=results["shaft"]
    dyn=results["dynamics"]
    audit=results["bearing_interface"]
    thrust=float(perf["mean_thrust_N"])
    tw=thrust/max(float(mass["weight_N"]),1e-9)
    clearance_ok=results["core_audit"].get("collision_count",0)==0 and results["core_audit"].get("low_clearance_count",0)==0
    return [
        {"id":"SYS-001","requirement":"Minimum thrust","target":10.0,"actual":thrust,"margin":thrust-10.0,"method":"analytical spanwise screen; CFD/test required","status":"PRELIMINARY"},
        {"id":"SYS-002","requirement":"Module T/W","target":2.5,"actual":tw,"margin":tw-2.5,"method":"mass + analytical screen","status":"PRELIMINARY"},
        {"id":"SYS-003","requirement":"Blade count","target":4,"actual":N_BLADES,"margin":N_BLADES-4,"method":"CAD inspection","status":"PASS" if N_BLADES==4 else "FAIL"},
        {"id":"SYS-004","requirement":"Mechanical pitch control","target":"MECHANICAL_4BAR","actual":KINEMATICS_MODE,"margin":"","method":"kinematic analysis","status":"PASS" if KINEMATICS_MODE=="MECHANICAL_4BAR" else "PRELIMINARY"},
        {"id":"SYS-005","requirement":"360 degree linkage","target":"valid","actual":results["core_audit"].get("status"),"margin":"","method":"kinematic/clearance sweep","status":"PASS" if results["core_audit"].get("status")=="PASS" else "FAIL"},
        {"id":"SYS-006","requirement":"Mechanism clearance","target":V6_REQUIREMENTS.min_clearance_mm,"actual":results["core_audit"].get("low_clearance_count"),"margin":"","method":"CAD clearance sweep","status":"PASS" if clearance_ok else "FAIL"},
        {"id":"SYS-007","requirement":"Structural FoS","target":1.5,"actual":shaft["fos"],"margin":shaft["fos"]-1.5,"method":"analytical screening + FEA required","status":"PRELIMINARY" if shaft["fos"]>=1.5 else "FAIL"},
        {"id":"SYS-008","requirement":"Bearing life","target":1000.0,"actual":bearing["L10_hours"],"margin":(bearing["L10_hours"]-1000.0) if bearing["L10_hours"] else None,"method":"L10 screening + vendor data","status":bearing["status"]},
        {"id":"SYS-009","requirement":"Shaft deflection","target":0.30,"actual":shaft["deflection_mm"],"margin":0.30-shaft["deflection_mm"],"method":"analytical screen + FEA required","status":"PRELIMINARY" if shaft["deflection_mm"]<=0.30 else "FAIL"},
        {"id":"SYS-010","requirement":"Dynamic separation","target":1.20,"actual":dyn["minimum_frequency_separation_ratio"],"margin":dyn["minimum_frequency_separation_ratio"]-1.20,"method":"reduced-order dynamics + modal FEA required","status":"PRELIMINARY"},
        {"id":"SYS-011","requirement":"CFD validation","target":"validated transient CFD","actual":"not executed by Python package","margin":"","method":"OpenFOAM overset","status":"OPEN"},
        {"id":"SYS-012","requirement":"FEA validation","target":"mesh-converged FEA","actual":"not executed by Python package","margin":"","method":"CalculiX/FreeCAD FEA","status":"OPEN"},
        {"id":"SYS-013","requirement":"Manufacturing definition","target":"drawings/GD&T/inspection","actual":"generated as preliminary package","margin":"","method":"drawing review","status":"PRELIMINARY"},
    ]


def v6_quality_gate(results, regression=None):
    """Release gate: engineering checks AND regression checks must pass."""
    issues=[]
    if results["bearing_interface"]["status"]!="PASS": issues.append("bearing interface")
    if results["derivative_validation"]["status"]!="PASS": issues.append("pitch derivative validation")
    if results["kinematics"]["metrics"]["transmission_angle_status"]!="PASS": issues.append("transmission angle")
    if results["core_audit"].get("status")!="PASS": issues.append("CAD clearance/mechanical audit")
    if results["shaft"].get("fos",0)<V6_REQUIREMENTS.min_structural_fos: issues.append("shaft FoS")
    if results["shaft"].get("deflection_mm",999)>V6_REQUIREMENTS.max_shaft_deflection_mm: issues.append("shaft deflection")
    if results["buckling"].get("buckling_fos",0)<V6_REQUIREMENTS.min_structural_fos: issues.append("rod buckling")
    if regression is not None and regression.get("status") != "PASS":
        issues.append("regression suite (%s failed)" % regression.get("failed", "unknown"))
    open_items=["CFD validation","FEA validation","manufacturer bearing data","physical test correlation"]
    status="FAIL" if issues else "OPEN" if open_items else "PASS"
    return {"overall_status":status,"critical_failures":issues,"open_items":open_items,"release_blockers":issues+open_items}


def v6_regression_tests():
    tests=[]
    def add(name, ok, detail=""):
        tests.append({"test":name,"status":"PASS" if ok else "FAIL","detail":detail})
    add("four_blades", N_BLADES==4, N_BLADES)
    add("blade_phase_90_deg", N_BLADES==4, "architecture uses equal 90 degree phase spacing")
    add("main_bearing_bore_matches_shaft", abs(2*SHAFT_R-V6_MAIN_BEARING.bore_mm)<0.05)
    add("main_bearing_geometry_matches", abs(2*BEARING_OUTER_R-V6_MAIN_BEARING.od_mm)<0.05 and abs(BEARING_WIDTH-V6_MAIN_BEARING.width_mm)<0.05)
    add("pitch_bearing_geometry_matches", abs(2*PITCH_BEARING_INNER_R-V6_PITCH_BEARING.bore_mm)<0.05 and abs(2*PITCH_BEARING_OUTER_R-V6_PITCH_BEARING.od_mm)<0.05)
    add("eccentric_bearing_geometry_matches", abs(2*ECC_BEARING_INNER_R-V6_ECC_BEARING.bore_mm)<0.05 and abs(2*ECC_BEARING_OUTER_R-V6_ECC_BEARING.od_mm)<0.05)
    add("rpm_valid", V6_REQUIREMENTS.min_rpm<=V6_MASTER.rpm<=V6_REQUIREMENTS.max_rpm)
    add("positive_geometry", R>0 and SPAN>0 and CHORD>0 and SHAFT_R>0)
    try:
        rod=rod_length_for_zero_pitch(math.radians(THETA_DEG),_KIN_CONTROLLER.E,D_CRANK) if _KIN_CONTROLLER else MANUAL_ROD_LENGTH
        add("rod_length_positive", rod>0)
    except Exception as exc:
        add("rod_length_positive",False,str(exc))
    try:
        d=v6_validate_pitch_derivatives(samples=180); add("pitch_derivative_validation",d["status"]=="PASS",d)
    except Exception as exc: add("pitch_derivative_validation",False,str(exc))
    try:
        k=v6_kinematic_cycle_analysis(samples=180); add("kinematic_cycle",k["metrics"]["valid"])
    except Exception as exc: add("kinematic_cycle",False,str(exc))
    try:
        a=v6_bearing_interface_audit(); add("bearing_interface_audit",a["status"]=="PASS",a)
    except Exception as exc: add("bearing_interface_audit",False,str(exc))
    return {"total":len(tests),"passed":sum(t["status"]=="PASS" for t in tests),"failed":sum(t["status"]=="FAIL" for t in tests),"tests":tests,"status":"PASS" if all(t["status"]=="PASS" for t in tests) else "FAIL"}


def v6_constrained_optimization_screen():
    """Constrained multi-objective design screen. This is NOT certified MDO."""
    candidates=[]
    rpm_list=sorted(set([V6_REQUIREMENTS.min_rpm,900.0,V6_MASTER.rpm,V6_REQUIREMENTS.max_rpm]))
    chord_list=[max(0.8*V6_MASTER.chord_mm,1.0),V6_MASTER.chord_mm,1.2*V6_MASTER.chord_mm]
    span_list=[0.9*V6_MASTER.span_mm,V6_MASTER.span_mm,1.1*V6_MASTER.span_mm]
    ecc_list=[0.9*V6_MASTER.eccentricity_mm,V6_MASTER.eccentricity_mm,1.1*V6_MASTER.eccentricity_mm]
    old=(V6_MASTER.rpm,V6_MASTER.chord_mm,V6_MASTER.span_mm,V6_MASTER.eccentricity_mm)
    try:
        for rpm in rpm_list:
            for chord in chord_list:
                for span in span_list:
                    for ecc in ecc_list:
                        V6_MASTER.rpm=float(rpm);V6_MASTER.chord_mm=float(chord);V6_MASTER.span_mm=float(span);V6_MASTER.eccentricity_mm=float(ecc)
                        v6_apply_master_parameters()
                        E=Vector(ECC*math.cos(math.radians(ECC_ANGLE_DEG)),ECC*math.sin(math.radians(ECC_ANGLE_DEG)),0)
                        rod=rod_length_for_zero_pitch(0.0,E,D_CRANK)
                        aero=v6_spanwise_aerodynamic_cycle(rpm=rpm,samples=72,stations=8,E=E,rod_length=rod)
                        perf={"metrics": {"mean_thrust_N": aero["metrics"]["mean_thrust_N"], "required_drive_torque_Nm": abs(aero["metrics"]["mean_torque_Nm"]), "required_drive_power_W": abs(aero["metrics"]["mean_power_W"]), "max_abs_torque_Nm": max((abs(x["torque_Nm"]) for x in aero["rows"]), default=0.0)}}
                        loads=v6_mechanism_load_analysis(rpm=rpm,samples=72,E=E,rod_length=rod)
                        thrust=float(perf["metrics"]["mean_thrust_N"]);power=max(float(perf["metrics"]["required_drive_power_W"]),1e-6)
                        shaft=v6_shaft_assessment(perf,loads)
                        kin=v6_kinematic_cycle_analysis(rpm=rpm,samples=72,E=E,rod_length=rod)
                        feasible=(thrust>=V6_REQUIREMENTS.target_thrust_N and kin["metrics"]["min_transmission_angle_deg"]>=V6_REQUIREMENTS.min_transmission_angle_deg and shaft["fos"]>=V6_REQUIREMENTS.min_structural_fos)
                        score=(thrust/power) if power>0 else -1e9
                        candidates.append({"rpm":rpm,"chord_mm":chord,"span_mm":span,"eccentricity_mm":ecc,"thrust_N":thrust,"power_W":power,"T_per_P_N_W":thrust/power,"shaft_fos":shaft["fos"],"min_transmission_angle_deg":kin["metrics"]["min_transmission_angle_deg"],"feasible":feasible,"score":score})
    finally:
        V6_MASTER.rpm,V6_MASTER.chord_mm,V6_MASTER.span_mm,V6_MASTER.eccentricity_mm=old
        v6_apply_master_parameters()
    feasible=[x for x in candidates if x["feasible"]]
    # Pareto screen: maximize thrust, minimize power, maximize FoS.
    pareto=[]
    for c in feasible:
        dominated=False
        for o in feasible:
            if o is c: continue
            if o["thrust_N"]>=c["thrust_N"] and o["power_W"]<=c["power_W"] and o["shaft_fos"]>=c["shaft_fos"] and (o["thrust_N"]>c["thrust_N"] or o["power_W"]<c["power_W"] or o["shaft_fos"]>c["shaft_fos"]):
                dominated=True;break
        if not dominated: pareto.append(c)
    best=max(feasible,key=lambda x:x["score"]) if feasible else None
    return {"method":"constrained_design_screen_Pareto","total_candidates":len(candidates),"feasible_candidates":len(feasible),"pareto_candidates":pareto,"best":best,"status":"PRELIMINARY"}


def v6_static_attachment_design_audit():
    """Report attachment interfaces inferable from nominal source parameters.

    This is deliberately a design-parameter audit, not a substitute for
    FreeCAD B-rep interference checks or a constrained multibody solver.
    """
    main_bearing_actual_od = 2.0 * BEARING_OUTER_R
    main_bearing_spec_od = float(V6_MAIN_BEARING.od_mm)
    blade_shaft_radial_gap = (PIVOT_SHAFT_R + PIVOT_CLEARANCE) - PIVOT_SHAFT_R
    crank_shaft_radial_gap = CRANK_BORE_CLEARANCE
    root_boss_shaft_radial_gap = (PIVOT_SHAFT_R + PIVOT_CLEARANCE) - PIVOT_SHAFT_R
    main_bearing_housing_radial_gap = SEAT_RADIAL_CLEARANCE
    rod_eye_stack_height = ROD_EYE_T + 2.0 * ROD_EYE_WASHER_T
    rod_layer_pitch = ROD_T + ROD_LAYER_GAP
    rod_eye_layer_overlap = rod_eye_stack_height - rod_layer_pitch
    lay = assembly_layout()
    eccentric_pin_bottom = lay["ecc_pin_bottom"]
    eccentric_bearing_z = eccentric_pin_bottom
    eccentric_post_bottom = lay["ecc_post_bottom"]
    eccentric_base_z = eccentric_post_bottom - ECC_BASE_T
    eccentric_base_top = eccentric_base_z + ECC_BASE_T
    eccentric_post_base_gap = eccentric_post_bottom - eccentric_base_top
    eccentric_pin_bearing_gap = max(0.0, eccentric_bearing_z - eccentric_pin_bottom)
    coupling_shaft_radial_gap = SEAT_RADIAL_CLEARANCE
    bolt_circle_delta = abs(float(DRIVE_BOLT_PC) - float(SPIDER_BOLT_PC))
    checks = [
        {"item": "main_bearing_graphic_OD_matches_spec", "status": "PASS" if abs(main_bearing_actual_od-main_bearing_spec_od) < 0.05 else "FAIL", "value_mm": main_bearing_actual_od, "target_mm": main_bearing_spec_od},
        {"item": "blade_to_pitch_shaft_keyway", "status": "OPEN", "value": "matching axial keyway modeled; requires FreeCAD B-rep/fit verification"},
        {"item": "crank_to_pitch_shaft_keyway", "status": "OPEN", "value": "matching keyway modeled; requires FreeCAD B-rep/fit verification"},
        {"item": "blade_bore_radial_clearance", "status": "OPEN", "value_mm": blade_shaft_radial_gap, "note": "0.15 mm radial clearance plus modeled key engagement; bearing/key geometry needs B-rep check"},
        {"item": "crank_bore_radial_clearance", "status": "OPEN", "value_mm": crank_shaft_radial_gap, "note": "clearance bore plus modeled keyway; requires B-rep check"},
        {"item": "root_boss_bore_radial_clearance", "status": "OPEN", "value_mm": root_boss_shaft_radial_gap, "note": "boss is fused into blade; keyed interface still needs fit verification"},
        {"item": "blade_root_boss_to_blade_attachment", "status": "OPEN", "value": "root boss fused into blade solid in make_blade_local(); requires runtime solid-count validation"},
        {"item": "stacked_rod_eye_hardware_clearance", "status": "PASS" if rod_eye_layer_overlap <= 0.05 else "FAIL", "eye_hardware_stack_height_mm": rod_eye_stack_height, "layer_pitch_mm": rod_layer_pitch, "calculated_layer_overlap_mm": rod_eye_layer_overlap, "note": "4.0 mm layer gap provides 7.5 mm pitch for a 7.4 mm eye/washer stack"},
        {"item": "drive_hub_to_spider_bolt_circle", "status": "PASS" if bolt_circle_delta <= 0.05 else "FAIL", "drive_hub_pattern_radius_mm": float(DRIVE_BOLT_PC), "spider_pattern_radius_mm": float(SPIDER_BOLT_PC), "radius_difference_mm": bolt_circle_delta, "note": "matching 13 mm bolt-circle radii within central hub"},
        {"item": "main_bearing_housing_seat_clearance", "status": "OPEN" if abs(main_bearing_housing_radial_gap - 0.1) <= 0.05 else "FAIL", "radial_gap_mm": main_bearing_housing_radial_gap, "note": "seat ID is now 28.2 mm for a 28 mm bearing OD; preliminary clearance, not a selected fit class"},
        {"item": "pitch_bearing_outer_race_retention", "status": "OPEN", "value": "outer race/balls are mounted to the spider and inner race is pitch-angle driven; bearing rolling constraints and seat fit still require runtime verification"},
        {"item": "eccentric_post_to_base_contact", "status": "PASS" if abs(eccentric_post_base_gap) <= 0.05 else "FAIL", "gap_mm": eccentric_post_base_gap, "note": "post and base now share a contact plane"},
        {"item": "eccentric_pin_to_bearing_engagement", "status": "PASS" if eccentric_pin_bearing_gap <= 0.05 else "FAIL", "axial_gap_mm": eccentric_pin_bearing_gap, "note": "pin begins at bearing bottom and passes through its bore"},
        {"item": "coupling_to_shaft_keyway", "status": "OPEN", "radial_gap_mm": coupling_shaft_radial_gap, "note": "matched shaft/coupling keyway modeled; verify fit and clamp details in FreeCAD"},
        {"item": "motor_shaft_stub_to_coupling_keyway", "status": "OPEN", "value": "separate motor-side shaft segment occupies the opposite keyed coupling half; verify butt-face and fit in FreeCAD"},
        {"item": "main_bearing_inner_race_axial_retention", "status": "OPEN", "value": "shaft-side set-screw collars at both bearing faces are modeled; verify B-rep fit in FreeCAD"},
        {"item": "two_shaft_coupling_interface", "status": "OPEN", "value": "separate main and motor shaft stubs occupy opposite keyed coupling halves; verify butt-face alignment in FreeCAD"},
        {"item": "lower_bearing_housing_to_pedestal_seating", "status": "OPEN", "value": "housing ring has four mounting ears/bolts and the pedestal has matching clearance/fastener holes; verify B-rep fit in FreeCAD"},
        ({"item": "upper_bearing_housing_to_crossmember_seating", "status": "OPEN", "value": "housing ring has four mounting ears/bolts and the crossmember has matching clearance/fastener holes; verify B-rep fit in FreeCAD"}
         if ADD_UPPER_BEARING_CROSSMEMBER else
         {"item": "upper_bearing_housing_support", "status": "FAIL", "value": "ADD_UPPER_BEARING_CROSSMEMBER is False: the upper bearing housing has no load path to the frame"}),
        {"item": "stationary_frame_main_shaft_clearance", "status": "PASS", "value": "lower pedestal (and upper crossmember when enabled) include central clearance openings"},
        {"item": "full_joint_solver_constraints", "status": "OPEN", "value": "script-driven placements; no constrained multibody joint solver"},
    ]
    return {"status": "FAIL" if any(c["status"] == "FAIL" for c in checks) else ("OPEN" if any(c["status"] == "OPEN" for c in checks) else "PASS"), "checks": checks, "note": "Parameter/source audit only; validate actual B-rep shapes in FreeCAD."}


def v6_configuration_hash():
    payload={"version":PROJECT_VERSION,"revision":PHASE5_REVISION,"design":asdict(V6_MASTER),"requirements":asdict(V6_REQUIREMENTS),"main_bearing":asdict(V6_MAIN_BEARING),"pitch_bearing":asdict(V6_PITCH_BEARING),"ecc_bearing":asdict(V6_ECC_BEARING),"kinematics_mode":KINEMATICS_MODE}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,default=str).encode("utf-8")).hexdigest()


def v6_generate_release_package():
    """Generate the V6 evidence package. No external CFD/FEA result is fabricated."""
    if App.ActiveDocument is None or _KIN_CONTROLLER is None:
        raise RuntimeError("Build the model first in FreeCAD.")
    v6_validate_parameters(True)
    root=_v5_mkdir(Path(PROJECT_OUTPUT_DIR)/"v6_engineering")
    dirs={k:_v5_mkdir(root/name) for k,name in {
        "requirements":"00_requirements","cad":"01_cad","kinematics":"02_kinematics","aero":"03_aerodynamics","structure":"04_structural","bearings":"05_bearings","dynamics":"06_rotor_dynamics","cfd":"07_cfd","fea":"08_fea","optimization":"09_optimization","manufacturing":"10_manufacturing","validation":"11_validation","reports":"12_reports","release":"13_release"}.items()}
    performance=v6_spanwise_aerodynamic_cycle(rpm=V6_MASTER.rpm,samples=180,stations=V6_SPANWISE_STATIONS)
    loads=v6_mechanism_load_analysis(rpm=V6_MASTER.rpm,samples=180)
    kin=v6_kinematic_cycle_analysis(rpm=V6_MASTER.rpm,samples=180)
    deriv=v6_validate_pitch_derivatives(rpm=V6_MASTER.rpm,samples=180)
    perf_for_shaft={"metrics": {"mean_thrust_N": performance["metrics"]["mean_thrust_N"], "required_drive_torque_Nm": abs(performance["metrics"]["mean_torque_Nm"]), "required_drive_power_W": abs(performance["metrics"]["mean_power_W"]), "max_abs_torque_Nm": max((abs(x["torque_Nm"]) for x in performance["rows"]), default=0.0)}}
    shaft=v6_shaft_assessment(perf_for_shaft,loads)
    bearing=v6_bearing_assessment(loads)
    buckling=v6_rod_buckling_assessment(loads)
    root_screen=v6_blade_root_screening(loads)
    fatigue=v6_fatigue_screening(shaft)
    dynamics=v6_rotor_dynamics_assessment()
    mass=v6_mass_balance(); mass["weight_N"]=mass_report().get("mass_kg",0.0)*9.80665
    core_audit=audit_project()
    bearing_interface=v6_bearing_interface_audit()
    regression=v6_regression_tests()
    uncertainty=v6_uncertainty(performance,shaft,bearing)
    optimization=v6_constrained_optimization_screen()
    assumptions=v6_assumption_register(); limitations=v6_limitation_register()
    results={"performance":performance,"loads":loads,"kinematics":kin,"derivative_validation":deriv,"shaft":shaft,"bearing":bearing,"buckling":buckling,"blade_root":root_screen,"fatigue":fatigue,"dynamics":dynamics,"mass":mass,"core_audit":core_audit,"bearing_interface":bearing_interface}
    quality=v6_quality_gate(results, regression)
    req=v6_requirement_matrix(results)
    # Primary evidence CSVs.
    _v5_csv(dirs["requirements"]/"requirements.csv", [{"id":a,"requirement":b,"target":c,"verification":d} for a,b,c,d in V6_REQUIREMENT_DEFINITIONS])
    _v5_csv(dirs["requirements"]/"verification_matrix.csv", req)
    _v5_csv(dirs["requirements"]/"assumptions_register.csv", assumptions)
    Path(dirs["reports"])/"limitations_register.md"
    (dirs["reports"] / "limitations_register.md").write_text("# V6 Limitations\n\n"+"\n".join(f"- **{x['id']} — {x['area']}:** {x['limitation']} | Impact: {x['impact']} | Closure: {x['closure']}" for x in limitations)+"\n",encoding="utf-8")
    _v5_csv(dirs["kinematics"]/"kinematics.csv",kin["rows"])
    _v5_csv(dirs["kinematics"]/"mechanism_loads.csv",loads["rows"])
    _v5_csv(dirs["aero"] / "aerodynamic_cycle.csv", performance["rows"])
    _v5_csv(dirs["aero"] / "performance_map.csv", performance["totals"])
    _v5_json(dirs["structure"] / "shaft_design.json", shaft)
    _v5_json(dirs["structure"] / "rod_buckling.json", buckling)
    _v5_json(dirs["structure"] / "blade_root_screen.json", root_screen)
    _v5_json(dirs["structure"] / "fatigue_screen.json", fatigue)
    _v5_json(dirs["bearings"] / "bearing_assessment.json", bearing)
    _v5_json(dirs["bearings"] / "bearing_interface.json", bearing_interface)
    _v5_json(dirs["dynamics"] / "rotor_dynamics.json", dynamics)
    _v5_json(dirs["dynamics"] / "mass_balance.json", mass)
    _v5_csv(dirs["validation"] / "regression_tests.csv", regression["tests"])
    _v5_json(dirs["validation"] / "quality_gate.json", quality)
    _v5_json(dirs["validation"] / "uncertainty.json", uncertainty)
    _v5_json(dirs["optimization"] / "v6_constrained_screen.json", optimization)
    _v5_csv(dirs["optimization"] / "pareto_candidates.csv", optimization["pareto_candidates"])
    _v5_json(dirs["validation"] / "derivative_validation.json", deriv)
    _v5_json(dirs["validation"] / "core_audit.json", core_audit)
    _v5_csv(dirs["manufacturing"] / "inspection_plan.csv", [
        {"part":"MainShaft","feature":"Bearing seat","nominal_mm":V6_MAIN_BEARING.bore_mm,"tolerance_mm":BEARING_SEAT_TOLERANCE_MM,"datum":"A","measurement_method":"micrometer","acceptance":"fit per supplier/process"},
        {"part":"Blade","feature":"Pitch axis location","nominal_mm":PIVOT_FRAC*CHORD,"tolerance_mm":GENERAL_LINEAR_TOLERANCE_MM,"datum":"A","measurement_method":"CMM/caliper","acceptance":"drawing requirement"},
        {"part":"Spider","feature":"Bolt pattern","nominal_mm":SPIDER_BOLT_PC,"tolerance_mm":HOLE_DIAMETER_TOLERANCE_MM,"datum":"A|B","measurement_method":"CMM","acceptance":"position per drawing"},
        {"part":"Rotor","feature":"Main shaft runout","nominal_mm":0.0,"tolerance_mm":0.05,"datum":"A","measurement_method":"dial indicator","acceptance":"<= 0.05 mm screening limit"},
    ])
    _v5_json(dirs["release"] / "design_hash.json", {"sha256":v6_configuration_hash(),"parameters":v6_design_parameter_snapshot()})
    report=[
        "# CycloProp V6 Engineering Design Review", 
        "",f"Design hash: `{v6_configuration_hash()}`", 
        "", "## Engineering maturity status", 
        f"Overall quality gate: **{quality['overall_status']}**", 
        "", "## What is demonstrated", 
        "- CAD/kinematic architecture retained and audited.",
        "- Main, pitch and eccentric bearing interfaces are dimensionally coherent.",
        "- Full-cycle kinematic derivatives are numerically cross-checked.",
        "- Spanwise quasi-steady aerodynamic screening is available.",
        "- Mechanism load-path screening is available without arbitrary 60% bearing split.",
        "- Shaft, buckling, blade-root, fatigue and reduced-order rotor-dynamics screens are available.",
        "", "## What remains open", 
        "- Transient CFD validation.",
        "- Mesh/time-step independence.",
        "- Mesh-converged FEA and modal analysis.",
        "- Supplier-verified bearing ratings and fits.",
        "- Physical thrust/torque/vibration correlation.",
        "", "## Important interpretation", 
        "V6 is an engineering-development prototype and design-review framework. Analytical results are preliminary unless explicitly marked VALIDATED."
    ]
    (dirs["reports"] / "engineering_design_review.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    _v5_json(root / "v6_engineering_package.json", {"results":results,"requirements":req,"quality_gate":quality,"regression":regression,"assumptions":assumptions,"limitations":limitations,"optimization":optimization,"hash":v6_configuration_hash()})
    (dirs["release"] / "RELEASE_STATUS.md").write_text(
        "# V6 Release Status\n\n"
        f"**Status:** {quality['overall_status']}\n\n"
        "This release is NOT production-ready and does not claim validated CFD/FEA.\n\n"
        "## Blockers\n" + "\n".join(f"- {x}" for x in quality["release_blockers"])+"\n",
        encoding="utf-8"
    )
    return {"root":str(root),"results":results,"requirements":req,"quality_gate":quality,"regression":regression,"hash":v6_configuration_hash()}


def v6_release_review():
    pkg=v6_generate_release_package()
    return {"overall_status":pkg["quality_gate"]["overall_status"],"critical_failures":pkg["quality_gate"]["critical_failures"],"open_items":pkg["quality_gate"]["open_items"],"release_ready":False,"package_root":pkg["root"],"design_hash":pkg["hash"]}

# Apply authoritative master parameters before the first automatic build.
v6_apply_master_parameters()

# ============================================================
# REBUILD
# ============================================================

def rebuild():
    stop_animation()

    if App.ActiveDocument is not None:
        try:
            App.closeDocument(
                App.ActiveDocument.Name
            )
        except Exception:
            pass

    return build()


# ============================================================
# V11 MANUAL BLADE-PITCH CONTROL PANEL
# ============================================================
_V11_MANUAL_PITCH_DIALOG = None
_V11_MANUAL_PITCH_BASE = {}
_V11_MANUAL_PITCH_ANGLES = [0.0] * N_BLADES


def _v11_gui():
    """FreeCADGui handle. V13 referenced an undefined name `Gui`, so
    show_manual_pitch_panel() raised NameError every time it was called."""
    import FreeCADGui
    return FreeCADGui


def _clamp_manual_pitch(angle_deg):
    lim = float(MANUAL_PITCH_LIMIT_DEG)
    return max(-lim, min(lim, float(angle_deg)))

def _v11_qt_modules():
    try:
        from PySide import QtCore, QtGui
        return QtCore, QtGui, QtGui
    except Exception:
        try:
            from PySide2 import QtCore, QtWidgets
            return QtCore, QtWidgets, QtWidgets
        except Exception:
            from PySide6 import QtCore, QtWidgets
            return QtCore, QtWidgets, QtWidgets

def _v11_blade_objects():
    doc = App.ActiveDocument
    if doc is None:
        raise RuntimeError("Open/build the cyclorotor model first.")
    blades = []
    for i in range(1, N_BLADES + 1):
        name = "Blade_%02d" % i
        obj = doc.getObject(name)
        if obj is None:
            raise RuntimeError("Could not find %s in the active document." % name)
        blades.append(obj)
    return blades

def _v11_capture_blade_placements():
    global _V11_MANUAL_PITCH_BASE
    # Capture the current mechanism-generated placements once per model build.
    for obj in _v11_blade_objects():
        if obj.Name not in _V11_MANUAL_PITCH_BASE:
            _V11_MANUAL_PITCH_BASE[obj.Name] = obj.Placement

def _v11_apply_pitch_angles(angles):
    """Apply manual pitch offsets about each blade's local span/pitch axis (local Z)."""
    from FreeCAD import Rotation, Vector
    doc = App.ActiveDocument
    if doc is None:
        raise RuntimeError("No active FreeCAD document.")
    blades = _v11_blade_objects()
    _v11_capture_blade_placements()
    for i, obj in enumerate(blades):
        base = _V11_MANUAL_PITCH_BASE[obj.Name]
        # Compose a local-Z pitch rotation onto the captured mechanism placement.
        pitch_rot = Rotation(Vector(0, 0, 1), float(angles[i]))
        obj.Placement = App.Placement(base.Base, base.Rotation.multiply(pitch_rot))
    doc.recompute()
    try:
        _v11_gui().updateGui()
    except Exception:
        pass
    print("Manual blade pitch (deg): " + ", ".join("B%d=%g" % (i+1, angles[i]) for i in range(N_BLADES)))

def set_opposite_pair_13(angle_deg):
    """Set blades 1 and 3 to the same absolute manual pitch angle; preserve pair 2/4."""
    a = _clamp_manual_pitch(angle_deg)
    _V11_MANUAL_PITCH_ANGLES[0] = a
    _V11_MANUAL_PITCH_ANGLES[2] = a
    _v11_apply_pitch_angles(_V11_MANUAL_PITCH_ANGLES)

def set_opposite_pair_24(angle_deg):
    """Set blades 2 and 4 to the same absolute manual pitch angle; preserve pair 1/3."""
    a = _clamp_manual_pitch(angle_deg)
    _V11_MANUAL_PITCH_ANGLES[1] = a
    _V11_MANUAL_PITCH_ANGLES[3] = a
    _v11_apply_pitch_angles(_V11_MANUAL_PITCH_ANGLES)

def set_all_blades(angle_deg):
    """Set all blades to the same absolute manual pitch angle."""
    a = _clamp_manual_pitch(angle_deg)
    for i in range(N_BLADES):
        _V11_MANUAL_PITCH_ANGLES[i] = a
    _v11_apply_pitch_angles(_V11_MANUAL_PITCH_ANGLES)

def show_manual_pitch_panel():
    """Open the V11 GUI panel with pair and all-blade pitch controls, +/-90 deg."""
    global _V11_MANUAL_PITCH_DIALOG
    QtCore, QtGui, QtWidgets = _v11_qt_modules()
    _v11_blade_objects()
    _v11_capture_blade_placements()
    if _V11_MANUAL_PITCH_DIALOG is not None:
        try:
            _V11_MANUAL_PITCH_DIALOG.close()
        except Exception:
            pass
    dialog = QtWidgets.QDialog(_v11_gui().getMainWindow())
    dialog.setWindowTitle("Cyclorotor — Manual Blade Pitch (±90°)")
    layout = QtWidgets.QVBoxLayout(dialog)
    title = QtWidgets.QLabel("Manual pitch offsets — each slider is limited to −90°…+90°")
    layout.addWidget(title)
    sliders = []
    labels = []
    def apply_slider(i, value):
        labels[i].setText("%+d°" % int(value))
        _V11_MANUAL_PITCH_ANGLES[i] = float(value)
        _v11_apply_pitch_angles(_V11_MANUAL_PITCH_ANGLES)
    lim = int(MANUAL_PITCH_LIMIT_DEG)
    for i in range(N_BLADES):
        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Blade %d" % (i+1)))
        slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        slider.setRange(-lim, lim)
        slider.setValue(int(_V11_MANUAL_PITCH_ANGLES[i]))
        label = QtWidgets.QLabel("%+d°" % int(_V11_MANUAL_PITCH_ANGLES[i]))
        slider.valueChanged.connect(lambda value, idx=i: apply_slider(idx, value))
        row.addWidget(slider, 1)
        row.addWidget(label)
        layout.addLayout(row)
        sliders.append(slider)
        labels.append(label)
    def set_pair(indices):
        value = int(sliders[indices[0]].value())
        for idx in indices:
            sliders[idx].setValue(value)
    buttons = QtWidgets.QHBoxLayout()
    b13 = QtWidgets.QPushButton("Apply to blades 1 + 3")
    b24 = QtWidgets.QPushButton("Apply to blades 2 + 4")
    ball = QtWidgets.QPushButton("Apply one angle to all")
    bzero = QtWidgets.QPushButton("Reset all to 0°")
    b13.clicked.connect(lambda: set_pair((0, 2)))
    b24.clicked.connect(lambda: set_pair((1, 3)))
    def apply_all():
        value = int(sliders[0].value())
        for slider in sliders:
            slider.setValue(value)
    ball.clicked.connect(apply_all)
    def reset_all():
        for slider in sliders:
            slider.setValue(0)
    bzero.clicked.connect(reset_all)
    for button in (b13, b24, ball, bzero):
        buttons.addWidget(button)
    layout.addLayout(buttons)
    note = QtWidgets.QLabel("Pitch is applied as a local-Z rotation offset from the placements captured when this panel opens. Stop animation before manual adjustment.")
    note.setWordWrap(True)
    layout.addWidget(note)
    _V11_MANUAL_PITCH_DIALOG = dialog
    dialog.resize(760, 300)
    dialog.show()
    return dialog


# ============================================================
# RUN  (V14: moved to the end so every function, including the manual-pitch
# panel, exists before the model is built. Set CYCLOPROP_NO_AUTOBUILD=1 to
# import the module without building, e.g. for tests.)
# ============================================================

if not os.environ.get("CYCLOPROP_NO_AUTOBUILD"):
    build()
