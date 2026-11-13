# PAPER_0315 - Sheldahl & Klimas (1981): Aerodynamic characteristics of seven symmetrical airfoil sections through 180-degree angle of attack (Sandia SAND80-2114)

**Relevance: ADJACENT (VAWT airfoil database). Low-order models need full-range lift/drag; WARNING on Reynolds range.**

## A. Bibliographic
- ID: PAPER_0315
- Title: Aerodynamic characteristics of seven symmetrical airfoil sections through 180-degree angle of attack for use in aerodynamic analysis of vertical axis wind turbines
- Authors: R. E. Sheldahl, P. C. Klimas (Sandia National Laboratories)
- Year: March 1981 (Crossref/OSTI). Venue: Sandia report (report number SAND80-2114 is the commonly cited number; not displayed in the Crossref record, verify on cover page)
- DOI: 10.2172/6548367 (Crossref verified)
- URL: https://www.osti.gov/servlets/purl/6548367
- Type: government report
- Full-text status: **FULL TEXT** (downloaded; abstract, index of tables read; tables themselves not parsed)
- Institution: Sandia National Laboratories

## B. Objective
Provide 0-180 deg lift, drag, moment data for NACA0009, 0012, 0012H, 0015 (measured) and an extension to NACA0018, 0021, 0025 using a property synthesiser.

## C. Data
Tables for lift and drag (and moments) of NACA0012, 0015, 0018, 0021, 0025 for **10^4 < Re <= 5 x 10^6**. Wind-tunnel measurements were made at "moderate" Re: the figure captions list **0.36 x 10^6, 0.50 x 10^6 and 0.68 x 10^6** (and similar). Values below those are synthesised/extrapolated by the Reynolds-number extrapolation described in the report.

## D. Equations
Re-extrapolation relations (section "Reynolds Number Extrapolation", p. 11) - not extracted.

## F, G
No CFD. Wind tunnel at Re about 3.6e5-6.8e5.

## H. Findings and limitations
**Our rotor sees Re_c of 2e4-8e4: below any measured point in this dataset.** Tabulated values there come from extrapolation, ignore laminar separation bubbles and hysteresis, and are not valid for thin-boundary-layer low-Re effects.

## Engineering verdict
MEDIUM: usable only as a crude sanity check or as the post-stall 360 deg extension of low-Re data; do not use as primary data at Re < 1e5.

## Design implications
Use measured low-Re polar data (UIUC low-speed tests; see search log follow-ups, not obtained) or 2D CFD polars for NACA0012/0015 at Re 2e4-1e5 in any DMST/BEM model.

## What we should test
Compare Xfoil/CFD polar at Re 5e4 against the Sandia synthesis to quantify error before using any BEM.
