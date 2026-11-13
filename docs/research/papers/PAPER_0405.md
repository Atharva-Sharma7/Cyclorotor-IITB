# PAPER_0405 - US 11,591,084 B2 Texas A&M "Cycloidal rotor micro-air vehicle"

## A. Bibliographic
- ID: PAPER_0405. Title: Cycloidal rotor micro-air vehicle
- Inventors: Moble Benedict, Carl C. Runco, David A. Coleman; assignee Texas A&M University System
- US 16/473,698 filed 2018-01-03 (PCT/US2018/012231), priority 2017-01-03; granted 2023-02-28. Active. Funding ARL W911NF-08-2-0004.
- URL: https://patents.google.com/patent/US11591084 . Type: patent.
- Full-text status: OPEN (Google page read; first 100k of 155k chars; claims unread).
- Institution: Texas A&M (Benedict lab). Verified: Google Patents.

## B. Objective
A ~29 g hover-capable twin-cyclorotor MAV with servo-based thrust vectoring.

## C. Design architecture (patent in inches; SI converted)
- Rotor radius ~1 in (25.4 mm); blade semi-elliptical, max chord ~0.8 in (20.3 mm), span ~1.3 in (33 mm), mass < 0.2 g; UD prepreg carbon frame + central spar + Mylar skin; pitch-axis rods 0.7 mm carbon; pitch links ~0.01 g each; rotor assembly ~3 g; motor ~2.5 g; servo ~1 g; 240 mAh LiPo ~3.7 g; autopilot ~1.3 g; total ~29 g.
- Performance: 4 blades with 45 deg amplitude best; ~10 g thrust per rotor at ~4000 rpm using ~1.28 W; tail rotor 8-10 g; hover in enclosure with roll/pitch within +/-10 deg.

## D. Equations: none in the text read. Defined: theta (pitch relative to travel direction), phi (thrust vector direction from vertical), Omega.

## E. Pitch-control mechanism
Passive 4-bar; a ~1 g servo rotates a central offset link on the shaft to change the phasing (thrust direction anywhere perpendicular to rotor axis); pitch links hinge beyond the shaft end, between the carbon end frames (crash protected). Amplitude fixed by geometry; magnitude via rpm.
- Advantages: tiny actuator, instant vectoring.
- Disadvantages: tail rotor needed for torque; roll/yaw gyroscopic coupling; 6 blades more thrust but less efficient than 4; heaviest blade deflected too much; blade-root deflection loses thrust.
- Student manufacturability: medium (micro-scale carbon work; at R = 100 mm easier).

## G. Results: see C. Hover only.

## H. Findings, verdict, implications, tests
- Verdict: HIGH. Proven "fixed-amplitude four-bar + servo-rotated offset" architecture.
- Implications: keep 4 blades; keep blade deflection small (stiff spar); servo phase gives thrust direction.
- Test: servo-phase sweep vs measured force direction; blade tip deflection at design rpm.
