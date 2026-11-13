# PAPER_0301 - Rezaeiha, Montazeri, Blocken (2018): Towards accurate CFD simulations of VAWTs - guidelines for azimuthal increment, domain size, convergence

**Relevance: ADJACENT (VAWT, fixed pitch, URANS). The most cited CFD best-practice paper for rotating-blade machines.**

## A. Bibliographic
- ID: PAPER_0301
- Title: Towards accurate CFD simulations of vertical axis wind turbines at different tip speed ratios and solidities: Guidelines for azimuthal increment, domain size and convergence
- Authors: Abdolrahim Rezaeiha, Hamid Montazeri, Bert Blocken
- Year: 2018 (Crossref issued 2018-01; OpenAlex lists 2017 online)
- Venue: Energy Conversion and Management 156, 301-316
- DOI: 10.1016/j.enconman.2017.11.026 (verified in Crossref and OpenAlex)
- URL: https://doi.org/10.1016/j.enconman.2017.11.026 ; OA PDF listed by OpenAlex: https://www.sciencedirect.com/science/article/pii/S0196890417310786/pdf
- Type: journal article (open access per OpenAlex)
- Full-text status: **ABSTRACT ONLY**. The publisher PDF returned HTTP 403 to automated fetch; no bypass attempted. Abstract text obtained from the Semantic Scholar API.
- Institution: not verified from retrieved metadata
- How verified: Crossref metadata + OpenAlex + Semantic Scholar abstract, 2026-11-07
- NOTE: the brief calls this "Rezaeiha, Kalkman & Blocken ECM 2018". The ECM paper has authors Rezaeiha, Montazeri, Blocken. The Kalkman co-authored paper is the Renewable Energy 2017 domain-size paper (PAPER_0302).

## B. Objective (from abstract)
Quantify the effect of azimuthal increment (time step), domain size and number of revolutions to statistical convergence on URANS VAWT results at various tip speed ratios (lambda) and solidities (sigma).

## C. Design / parameters studied
Two VAWTs validated against wind-tunnel data; 110 CFD simulations in total. Rotor dimensions: not reported in the abstract (not read).

## D. Equations
None extracted (abstract only).

## F. CFD method (abstract-level only)
- Unsteady RANS with the 4-equation transition SST (gamma-Re_theta SST) model.
- Quoted from abstract: azimuthal increment d_theta of at least 0.5 deg for moderate-to-high lambda, **0.1 deg for low-to-moderate lambda** (dynamic stall and blade-wake interaction need finer steps); inlet >= 15 and outlet >= 10 turbine diameters from the turbine centre; **20-30 revolutions** for a statistically converged solution.
- Mesh counts, y+, solver: **not reported in what was read**.

## G. Experiments
Validation against two wind-tunnel datasets (details not read).

## H. Findings and limitations
See F. Limitations: fixed-pitch VAWT, Re_c and lambda ranges differ from a cyclorotor; the domain rule is in turbine diameters for a freestream wind turbine, not for a hovering rotor.

## Engineering verdict
HIGH as an order-of-magnitude check of required time step (0.1-0.5 deg) and convergence (20-30 rev). Hover cyclorotor has no freestream, so the domain-size rule must be re-derived. Obtain full text before quoting beyond the abstract.

## Design implications
Budget CFD for >= 20-30 revolutions and d_theta <= 0.5 deg (0.1 deg where blades see deep stall, as a high-pitch cyclorotor does).

## What we should test
Own time-step test: 1, 0.5, 0.25 deg/step on a 2D case, tracking convergence of mean thrust and torque per revolution.
