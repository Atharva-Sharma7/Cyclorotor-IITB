# PAPER_0321: Using URANS CFD to optimize the pitching motion and path of the cycloidal rotor blades

## A. Bibliographic information
- **Paper ID**: PAPER_0321
- **Title**: Using URANS CFD to optimize the pitching motion and path of the cycloidal rotor blades
- **Author**: Korbinian Kasper (from the repository file name `MA_Kasper.pdf` and search-result text; first name per search summary, **to be confirmed**)
- **Year**: 2022 (per search result; to be confirmed)
- **Type**: Master's thesis, University of Stuttgart, Institute of Aerodynamics and Gas Dynamics (IAG)
- **Handle**: http://hdl.handle.net/11682/12825 ; item page https://elib.uni-stuttgart.de/items/ce694878-bfaf-442f-9ac8-313969461888 ; PDF https://elib.uni-stuttgart.de/bitstream/11682/12825/1/MA_Kasper.pdf
- **Full-text access status**: METADATA ONLY (search-engine snippet). The repository returned an Anubis bot-protection "Access Denied" page to the automated fetch on 2026-11-07, and it was **not bypassed**. Read it manually in a browser.
- **How verified**: web search result snippets only. Evidence grade D.

## B–H. Content (from search snippets only; DO NOT treat as read)
- 2D URANS of 1–4-blade cyclorotors using the OpenFOAM built-in overset solver `overPimpleDyMFoam` (chimera required for multiple blades).
- Mesh: structured blade grid merged with an unstructured Cartesian background.
- Arbitrary pitching and blade path described by B-splines, implemented as separate OpenFOAM motion classes.
- Optimisation with Dakota (evolutionary algorithm), driven by a Python script that sets up, monitors and post-processes each case.
- Reported best: four-blade, circular path, optimised pitching, **FM = 0.758 [CFD, 2D]**. The "constant angular velocity" drive results are stated by the author to be invalid because of a trajectory pre-calculation error.

**Engineering verdict:** Highly relevant (methodology) — unread.
**Design implications:** It is direct open-source precedent for our OpenFOAM overset pitching-blade setup and for a Python + Dakota optimisation loop. A 2D FM of 0.758 is consistent with 2D overpredicting 3D efficiency [CFD 0208].
**What we should test:** reproduce the overset set-up (smoke tests in `CFD_methodology.md` §0A.1). Once the PDF is read, extract mesh sizes, time step, motion-class design and validation.
