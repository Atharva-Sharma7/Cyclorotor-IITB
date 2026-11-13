# PAPER_0406 - US 10,994,840 B1 Thrust vectoring control of a cyclorotor (Adams, USAF)

## A. Bibliographic
- ID: PAPER_0406. Title: Thrust vectoring control of a cyclorotor
- Inventor: Zachary H. Adams; assignee: US Air Force. Provisional 62/546,412 (2017-08-16); filed 2017-12-04 (US 15/830,581); granted 2021-05-04. Family member US 11,440,655 (not read).
- URL: https://patents.google.com/patent/US10994840 . Type: patent.
- Full-text status: OPEN (page read; 100k of 186k chars). Verified: Google Patents.

## B. Objective
Translate a control cam in two perpendicular axes (frame + two positioners with hydraulic cylinders and servo valves) to vector the thrust of larger cyclorotors (airship, VTOL, ship, turbine).

## C. Design architecture / D. Equations
No dimensions, equations or linkage geometry in the text read.

## E. Pitch-control mechanism
Cam position relative to drive shaft in the rotation plane sets amplitude and phase of the cyclic pitch; movement along the axis or rotation adapts to forward speed. At curtate advance ratios the cam cannot translate perpendicular to the axis because it would exceed the limits of the blade bell-crank.
- Advantages: fast in-plane vectoring, no vehicle tilting, off-the-shelf hydraulic parts.
- Disadvantages: hydraulics too heavy for 100 mm drone; rotation/z responses slower.

## G. Results: none given.

## H. Findings, verdict, implications, tests
- Verdict: LOW-MEDIUM (scale mismatch). Useful only as confirmation that offset travel is bounded by the bell-crank / pitch-arm geometry.
- Implication: limit eccentricity so e/L4 stays below the target amplitude sine (see PAPER_0401).
