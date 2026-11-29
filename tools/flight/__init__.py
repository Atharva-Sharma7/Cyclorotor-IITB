"""6-DOF flight simulation of the v21.1 quad-cyclocopter (CycloDrone-M2 Rev v21.1 modules).

Modules:
  cadmass   mass, CG and inertia from the AutoCAD export (cad/cyclocopter_v21_1_export)
  kin211    Python port of the v21.1 four-bar (c211:blade-state) and the CAD part poses
  model     plant: rigid body, rotors, drive, battery, vectoring actuators, aero, ground
  control   cascaded position / attitude control and thrust-vector allocation
  sim       fixed-step integrator, mission runner, logging
  missions  scenarios (nominal mission, robustness, endurance, trims) -> docs/research/flight_sim/
Report: docs/research/flight_simulation_report.md
"""
