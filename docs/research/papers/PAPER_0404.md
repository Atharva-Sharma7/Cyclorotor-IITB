# PAPER_0404 - US 11,479,356 B2 CycloTech "Driver device for an aircraft"

## A. Bibliographic
- ID: PAPER_0404. Title: Driver device for an aircraft
- Inventors: Michael Winderl, Stephan Lanser; assignee CycloTech GmbH (Austria)
- US 16/771,868 filed 2018-12-11, priority DE 102017011890.6 (2017-12-14); granted 2022-10-25 (pub. US20210229803A1). Active; estimated expiry 2039 (Google; not a legal opinion).
- URL: https://patents.google.com/patent/US11479356 . Type: patent.
- Full-text status: OPEN, Google page read but only the first 100k of 184k characters; claims not read.
- Verified: Google Patents.

## B. Objective
Reduce the load on the eccentric bearing / offset-adjust unit caused by blade centrifugal force transmitted through the connecting rod, and suppress higher harmonics of the pitch motion.

## C. Design architecture
Cyclogyro rotor; blades on a circular path, pivoting about an axis parallel to the rotor axis; connecting rod (conrod) from an adjustable eccentric offset device to a coupling point on each blade (can be a lever arm outside the profile). Pitch swing about +/-50 deg at non-zero offset. Five blades strongly suppress higher harmonics. Absolute rotor size: not reported.

## D. Equations
None in the portion read. Numeric claims: coupling angle at zero offset 5-15 deg (preferred 8-12, most preferred 9.5-10.5; load minimum near 10 deg); blade bearing axis shifted toward rotor axis by about 3.4 mm (wgx) where mean offset-device force crosses zero (for their blade, size not reported); twist angle limited to ~20 deg. Results are from model calculations, no test data.

## E. Pitch-control mechanism (variable-eccentricity four-bar)
Zero offset -> zero pitch; offset magnitude -> amplitude; offset direction -> thrust vector.
- Problem stated: centrifugal load is carried radially through the conrod into the eccentric bearing; larger offsets raise pitch and bearing load, can destabilise the system and "destroy" the rotor; higher harmonics cause vibration.
- Remedies: (1) coupling point angled ~10 deg off the tangent line; (2) blade bearing axis moved toward rotor axis / leading edge relative to the blade CG so the conrod stays in tension.
- Disadvantages: self-retention if the angle is too acute; pin instead of disk lengthens the rotor axially.
- Student manufacturability: variable eccentric unit hard; the pivot-vs-CG placement is a free design choice.

## G. Results: model only.

## H. Findings, verdict, implications, tests
- Verdict: HIGH relevance (industry statement of the structural failure mode of eccentric-rod pitch).
- Implications: place blade CG at or slightly aft of the pivot so the rod stays in tension; size pitch-arm bearings for centrifugal load at design rpm; consider 5 blades only if mass/inertia budget allows.
- Test: strain-gauge or high-speed video check for rod slack vs rpm.
