# PAPER_0209: Parametric Analysis of a Large-Scale Cycloidal Rotor in Hovering Conditions

## A. Bibliographic
- **ID**: PAPER_0209
- **Title**: Parametric Analysis of a Large-Scale Cycloidal Rotor in Hovering Conditions
- **Authors**: Carlos M. Xisto, J. A. Leger, J. C. Pascoa, L. Gagnon, P. Masarati, D. Angeli, A. Dumas
- **Year**: 2017 (vol 30 issue 1; online 2016)
- **Venue**: Journal of Aerospace Engineering (ASCE) 30(1)
- **DOI**: 10.1061/(ASCE)AS.1943-5525.0000658 (verified Crossref/OpenAlex)
- **URL**: https://ascelibrary.com/doi/10.1061/(ASCE)AS.1943-5525.0000658 ; green OA copy listed https://re.public.polimi.it/bitstream/11311/1014622/4/XISTC_OA_01-17.pdf (returned HTTP 403 to automated access)
- **Type**: journal article (2D URANS + analytical)
- **Full-text access status**: ABSTRACT ONLY
- **Institution**: University of Beira Interior (Portugal), Chalmers (Sweden), Politecnico di Milano, Univ. Modena and Reggio Emilia (Italy) (OpenAlex affiliations)
- **How verified**: Crossref and OpenAlex metadata verified; abstract from OpenAlex; green PDF blocked (403) - not downloaded. Dekterev 2018 (0208) states its 2D model is verified against this paper's data.

## B. Objective
Four key design parameters of a large (payload > 100 kg) cyclogyro in hover: airfoil section, number of blades, chord-to-radius ratio, pitching-axis location; analytical model + 2D URANS sliding-mesh CFD validated against experiments.

## C. Design architecture
From abstract only: large-scale cyclogyro; parameters varied: airfoil, blade count, c/R, pivot (pitching axis) position. All dimensions, radius, rpm, Re: not reported (abstract only). Dekterev (0208) quotes this work's configuration as D = 1.2 m, NACA0016, c = 0.3 m (secondary, unverified).

## D. Equations
Not available (abstract only).

## E. Pitch mechanism
Pitching axis location studied up to 35 percent chord from leading edge; pitch law not stated in abstract.

## F. CFD / numerical method
Per abstract: finite-volume discretisation of 2D unsteady RANS on multiple sliding meshes, validated against experimental data. Turbulence model, mesh, steps: not reported (abstract only).

## G. Experiments and results (with source location)
Abstract claims: (1) airfoil thickness significantly affects performance, partly contradicting small/micro-scale findings; (2) increasing the number of blades could REDUCE rotor efficiency; (3) c/R around 0.5 gives highest efficiency; (4) for large rotors thrust increases as the pitching axis moves away from the leading edge, up to 35 percent chord, in contrast to micro-scale cyclogyros; (5) simplified analytical tools have shortcomings in non-ideal flow.

## H. Findings and limitations
Abstract-level only. Differs from UMD micro-scale (Benedict: airfoil thickness insensitive at low Re; Runco: more blades -> better PL). Large scale, high Re, 2D CFD - 2D over-predicts (see 0208).

## Engineering verdict
Highly relevant (key UBI paper) but numbers need the full text. Scale effect is the interesting claim.

## Design implications
Our rotor sits between micro and large scale: test thickness and blade count rather than assume UMD trends. c/R about 0.5, pivot 25-35 percent chord are consistent with UMD.

## What we should test
Fetch the full text via the library/author copy (not obtained here); in the meantime run our own blade-count (2,3,4,5,6) and thickness sweeps at fixed c/R and fixed solidity.
