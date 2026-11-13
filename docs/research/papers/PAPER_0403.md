# PAPER_0403 - US 9,346,535 B1 Ring cam for cycloidal rotor pitch (Adams, USAF)

## A. Bibliographic
- ID: PAPER_0403. Title: Ring cam and ring cam assembly for dynamically controlling pitch of cycloidal rotor blades
- Inventor: Zachary H. Adams; assignee: US Department of the Air Force
- Priority 2012-04-05 (prov. 61/620,773); filed 2013-02-12; granted 2016-05-24. Status: expired for non-payment of fees.
- Patent number: US9346535B1. URL: https://patents.google.com/patent/US9346535
- Type: patent. Full-text status: OPEN (Google Patents page read; the page's equation rendering was garbled).
- Institution: USAF (inventor from Maryland/Purdue cyclogyro work). Verified: Google Patents page.

## B. Objective
Replace the four-bar with a cam so the pitch schedule can be any shape and change with advance ratio; give cyclic and collective control.

## C. Design architecture
Ring cam with the cam surface on the inside of a ring slightly larger than the rotor; one follower per blade, pressed against the surface by centrifugal force; cross-section varies along axis (one profile per advance ratio). Translating the ring in Y,Z adds roughly sinusoidal terms (cyclic/collective); rotating it sets thrust direction. Dimensions: not reported.

## D. Equations
Advance ratio mu = V/(Omega r). Zero-angle-of-attack schedule theta(phi, mu) = arctan( mu sin(phi) / (mu cos(phi) + 1) ) (R: source rendering garbled, verify against PDF before use).

## E. Pitch-control mechanism
- Advantages: arbitrary schedule; centrifugal preload (no spring); no per-blade actuator.
- Disadvantages: follower tracking error between cam sides; cannot make the ~180 deg swing near mu = 1; original geometry limited to mu < 0.7 by interference, later < 0.85; wear and friction at high rpm. The patent says the four-bar "can achieve only a cyclic pitch control" and cannot give forward-flight kinematics.
- Student manufacturability: medium-low (3D contoured cam).

## G. Results: operated to curtate mu < 0.85; schedule "not optimum".

## H. Findings, verdict, implications, tests
- Limitations: no numbers for mass, rpm, loads.
- Verdict: MEDIUM (useful as an upgrade path and as rationale for four-bar in a hover-only module).
- Implications: stay four-bar for hover; keep cam as future work. Test: none now.
