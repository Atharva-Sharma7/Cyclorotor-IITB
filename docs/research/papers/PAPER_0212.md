# PAPER_0212: Unsteady Aerodynamic Optimization of Airfoil for Cycloidal Propellers Based on Surrogate Model

## A. Bibliographic
- **ID**: PAPER_0212
- **Title**: Unsteady Aerodynamic Optimization of Airfoil for Cycloidal Propellers Based on Surrogate Model
- **Authors**: Jiwei Tang, Yu Hu, Bifeng Song, Hui Yang
- **Year**: 2017
- **Venue**: Journal of Aircraft 54(4), 1241-1256
- **DOI**: 10.2514/1.C033649 (verified Crossref)
- **URL**: https://arc.aiaa.org/doi/pdf/10.2514/1.C033649 (OpenAlex lists bronze OA; script access returned an HTML page)
- **Type**: journal article (CFD + surrogate optimisation)
- **Full-text access status**: ABSTRACT ONLY
- **Institution**: Northwestern Polytechnical University, Xi'an, China
- **How verified**: Crossref and OpenAlex metadata and abstract; PDF not retrieved.

## B. Objective
Optimise the airfoil of a cycloidal propeller for hover using CST parametrisation, Latin hypercube sampling, URANS+sliding-mesh CFD, kriging surrogate and genetic algorithm.

## C. Design architecture
Micro 4-blade cycloidal propeller with baseline NACA0015; other geometry not reported (abstract only).

## D. Equations
Not available.

## E. Pitch mechanism
Not reported.

## F. CFD / numerical method
Time-dependent incompressible RANS with sliding mesh; verified on an oscillating NACA0012 case and baseline cycloidal propeller (details not in abstract).

## G. Experiments and results (with source location)
Abstract: optimised airfoil increases figure of merit by 18.31 percent at the design rotation speed, with improvement over a wide rpm range.

## H. Findings and limitations
Airfoil shape (not just thickness) is worth about 18 percent FM at micro scale; supports thick/optimised sections. Optimised shape not given in abstract.

## Engineering verdict
Relevant for airfoil selection; need full text for the optimised shape.

## Design implications
NACA0015 baseline is a sensible starting point; a modest FM gain is available from airfoil optimisation.

## What we should test
Compare NACA0015 vs 0020 vs cambered/curvilinear sections (cf. 0206: 0020 best without plates, 0015 best with plates).
