# PAPER_0303 - Rezaeiha, Montazeri, Blocken (2019): On the accuracy of turbulence models for CFD of VAWTs

**Relevance: ADJACENT (VAWT). Turbulence-model comparison, 7 models plus inviscid.**

## A. Bibliographic
- ID: PAPER_0303
- Title: On the accuracy of turbulence models for CFD simulations of vertical axis wind turbines
- Authors: Abdolrahim Rezaeiha, Hamid Montazeri, Bert Blocken
- Year: 2019 (August). Venue: Energy 180, 838-857
- DOI: 10.1016/j.energy.2019.05.053 (Crossref verified)
- URL: https://doi.org/10.1016/j.energy.2019.05.053 ; OA PDF per OpenAlex: https://www.sciencedirect.com/science/article/pii/S0360544219309168/pdf
- Type: journal article
- Full-text status: **ABSTRACT ONLY** (S2 abstract; PDF not fetched because sister ScienceDirect URLs returned 403)
- Institution: not verified

## B. Objective
Compare SA, RNG k-eps, realizable k-eps, SST k-omega, SST + intermittency (SSTI), k-kl-omega, transition SST (TSST) and inviscid for VAWT URANS against three experimental datasets (dynamic stall regime, optimal regime, highly rotational regime).

## F. CFD / Findings (abstract level)
- Results very sensitive to turbulence model, especially C_P.
- Inviscid, SA, RNG k-eps, realizable k-eps and k-kl-omega "clearly fail" to reproduce VAWT performance.
- Only the SST variants (SST, SSTI, TSST) agree reasonably with all datasets; **transitional SST (SSTI, TSST) recommended as models of choice in the transitional flow regime**.
- Mesh, time step, y+: not read.

## H. Limitations
Wind-turbine Re_c range, fixed pitch; abstract-only reading.

## Engineering verdict
HIGH for the turbulence-model decision. Note SA gave under 10% power error in the Xisto cyclogyro validation (PAPER_0306), so SA vs SST is case dependent; this study does not recommend SA.

## Design implications
k-omega SST baseline; add gamma-Re_theta transition SST as a sensitivity variant for Re_c about 2e4-8e4, where laminar separation bubbles are expected.

## What we should test
Same 2D rotor with SST, transition SST and SA; compare mean thrust and torque at one RPM.
