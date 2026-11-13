# CycloProp Challenge — Official Requirements (verified 2026-11-07)

## Source and verification

| Item | Value |
|---|---|
| Primary source | PUSHPAK Grand Challenge 2026 website, IIT Bombay Aerospace: https://www.aero.iitb.ac.in/pushpak (Grand Challenge page, route `/grand-challenge`) |
| How obtained | The site is a JavaScript single-page app. The text below was extracted from the site's production bundle (`/pushpak/assets/index-CQAnY6Iy.js`), downloaded 2026-11-07. It is the page's displayed content, read directly. |
| Secondary source (aggregator, not authoritative) | https://www.startupgrantsindia.com/competitions/cycloprop-advanced-uav-propulsion-challenge-techfest-iit-bombay (consistent with primary) |
| Registration | Mandatory via techfest.org → Competitions → PUSHPAK Grand Challenge (techfest.org is also a JS app; not independently read) |
| Submission e-mail | Aggregator gives `pushpak_gc2026@aero.iitb.ac.in` — verify against official registration confirmation |
| Re-check | The bundle file name changes when the site is redeployed. Re-verify before each submission. |

Official name: **Grand Challenge 2 — "CycloProp: Advanced UAV Propulsion Challenge" — Indigenous cycloidal rotor module design for drone applications.** Hosted by IITB under PUSHPAK (National Mission on Drone Technology, MeitY).

## Hard requirements (verbatim table from the official site)

| Parameter | Target |
|---|---|
| Thrust capacity | At least 10 N |
| Thrust-to-weight ratio | Greater than 2.5 |
| Rotor type | Cycloidal rotor with blade-pitch variation |
| Thrust vectoring | Demonstrated through kinematic and performance analysis |
| Design support | CAD and CAE-supported design |
| Analysis requirement | Kinematic, aerodynamic, and structural simulations |
| Final outcome | Build-ready cyclorotor design suitable for future prototype development |

> Official note (verbatim): "The thrust-to-weight ratio shall be estimated based on the complete cyclorotor module, including rotor blades, frame, pitch mechanism, motor, actuator, and associated mounting hardware."

### Derived implications (our calculation, not official text)
- T ≥ 10 N and T/W > 2.5 → **complete module mass m < 10 / (2.5 × 9.80665) = 0.408 kg** (at exactly 10 N). Each extra newton of thrust allows ~40.8 g more mass.
- The mass budget includes motor, actuator(s) for thrust vectoring, and mounts. **Battery and ESC are not explicitly listed.** Whether the ESC or controller counts is UNKNOWN. Assume conservatively that it counts, or ask the organisers.
- **Thrust vectoring is mandatory.** A fixed-eccentric mechanism with no means of changing the thrust direction does not meet it. We need phase (eccentric-angle) control, and probably magnitude (eccentricity) control too.
- The evaluation is on **design feasibility**, not a measured flight or bench test. Credibility of the thrust and mass predictions is what earns points (30 % of the score).
- Not specified: rotor envelope dimensions, power or voltage limit, RPM limit, noise, test conditions (hover / static assumed), safety factor, battery. All are **UNKNOWN**. We must state our own assumptions explicitly.

## Evaluation criteria (official weights)

| Criterion | Weight |
|---|---|
| Feasibility of achieving 10 N thrust | 15 |
| Feasibility of achieving thrust-to-weight ratio > 2.5 | 15 |
| Kinematic design of blade-pitch & thrust-vectoring mechanism | 15 |
| Aerodynamic analysis or simulation quality | 15 |
| Structural design and strength assessment | 15 |
| Manufacturability, material selection, and cost realism | 10 |
| CAD quality, integration readiness, and packaging | 5 |
| Presentation, viva, and technical clarity | 10 |
| **Total** | **100** |

The final score is based on the detailed design report, CAE evidence, final presentation and viva.

## Stages and deliverables (official)

**Stage 1 — Preliminary design** (work 22 Aug – 27 Sep 2026, results 02 Oct 2026). Required content: concept and configuration; preliminary rotor sizing; blade arrangement and pitch-control concept; estimated thrust and power; estimated module weight and T/W; initial material and manufacturing approach; team capability and execution plan. Up to 15 teams are shortlisted and receive INR 1 lakh each.

**Stage 2 — Detailed design** (work 03 Oct – 02 Dec 2026; **submission deadline on or before 02 December 2026**; results 06 Dec 2026). Required content:
1. CAD model of the complete cyclorotor module
2. Kinematic model of the blade-pitch mechanism
3. Aerodynamic analysis or simulation for thrust prediction
4. Structural analysis of blades, supports, frame, shaft, critical linkages
5. Motor, actuator, bearing, and controller selection
6. Material selection and mass estimate
7. Thrust-to-weight ratio estimate
8. Manufacturability and assembly plan
9. Bill of materials and cost estimate
10. Risk assessment and mitigation plan
11. Build and test plan for the next phase

The timeline card also lists: detailed engineering design, simulation results, subsystem architecture, implementation methodology, technology stack, risk assessment, prototype roadmap.

**Stage 3 / Finale** — up to 10 teams are shortlisted. Presentation, viva and technical defence at IITB Techfest, **16–18 December 2026**. Prizes: Zenith INR 3 L, Horizon INR 2.5 L, Vector INR 2 L, Ascent ×2 INR 1.5 L each. Up to 5 winners get prototype-development support.

## UNKNOWN (must not be invented)
- Whether our team passed Stage 1 and is in Stage 2 (ask the team)
- Maximum rotor dimensions or envelope
- Electrical power, voltage or battery constraints
- Whether ESC, controller and wiring count in module mass
- Operating condition for "10 N" (static hover thrust at sea level assumed)
- Required safety factors and report format or page limits
- Whether a specific CAE software is required
