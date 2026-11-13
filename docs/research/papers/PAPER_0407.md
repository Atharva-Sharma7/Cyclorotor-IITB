# PAPER_0407 - US 11,053,003 B2 Pitch Aeronautics, cyclorotor thrust control, transmission, mounting

## A. Bibliographic
- ID: PAPER_0407. Title: Cyclorotor thrust control, transmission and mounting system
- Inventor: Zachary Adams; assignee Pitch Aeronautics LLC. US 16/192,737 filed 2018-11-15; pub. US20200156783A1 2020-05-21; granted 2021-07-06. Active.
- URL: https://patents.google.com/patent/US11053003 . Type: patent. Full text: OPEN (page read). Verified: Google Patents.

## B. Objective
Linear-actuator-positioned cam/eccentric plus a geared drive to control orientation and magnitude of cyclorotor thrust.

## C. Design architecture
Frame, geared main shaft (pinion on motor, main gear on shaft), two roughly perpendicular linear actuators (one pinned, one fixed) acting on a cam attach bracket that slides in the plane perpendicular to the axis; Hall sensor for closed-loop rpm. No dimensions.

## D. Equations: none (qualitative: amplitude scales with radial displacement, phase with displacement angle).

## E. Pitch-control mechanism
Bracket radial displacement = amplitude; displacement angle = phase; 360 deg vectoring. Mixed 4-bar/5-bar: a single rotating pitch link sits in an eccentric bearing (true 4-bar for one blade); the other pitch links attach near its centre, so they only approximate its motion, avoiding several heavy bearings on the bracket. Prior art: all-rotating-link 4-bar (many bearings) and 5-bar (pinned joint).
- Advantages: fewer bearings (mass); XY variable eccentricity; geared drive gives torque at low rpm.
- Disadvantages: other blades' pitch is an approximation (lower pitch-law fidelity); actuators scale with vehicle (SMA for MAV).
- Student manufacturability: medium.

## G. Results: none.

## H. Findings, verdict, implications, tests
- Verdict: HIGH for the bearing-count / mass-saving idea.
- Implication: if bearing count or inertia is a problem, consider one master rod with slaved links; verify per-blade pitch error with the kinematics script first.
- Test: per-blade pitch error vs azimuth.
