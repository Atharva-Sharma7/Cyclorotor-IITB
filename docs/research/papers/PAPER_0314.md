# PAPER_0314 - Migliore & Wolfe (1980): The effects of flow curvature on the aerodynamics of Darrieus wind turbines

**Relevance: ADJACENT (Darrieus VAWT) but the source of the virtual camber / virtual incidence concept applied to cyclorotors. Analytical (conformal mapping) + experiment.**

## A. Bibliographic
- ID: PAPER_0314
- Title: The Effects of Flow Curvature on the Aerodynamics of Darrieus Wind Turbines (OSTI title: Effects of flow curvature on the aerodynamics of Darrieus wind turbines)
- Authors: P. G. Migliore, W. P. Wolfe (Dept. of Aerospace Engineering, West Virginia University; scan header). The Irwin 2026 text cites it as Migliore, Wolfe and Fanucci 1980; the scan I read lists two authors with J. B. Fanucci acknowledged.
- Year: July 1980. Report ORO-5135-7717, US DOE contract EY-76-C-05-5135
- DOI: 10.2172/5049529 (Crossref verified)
- URL: https://www.osti.gov/servlets/purl/5049529 (public)
- Type: government report
- Full-text status: **FULL TEXT** (OSTI scan, OCR extracted; OCR quality poor with spaced letters; abstract, test-set description, conclusions and chapter structure read; appendix B equations NOT read)
- Institution: West Virginia University

## B. Objective
Show theoretically and experimentally that flow curvature (blade chord comparable to orbit radius) changes the effective camber and incidence of Darrieus blades, and to transform the geometric airfoil in curved flow into a virtual equivalent in rectilinear flow with conformal mapping so that published section data can be applied.

## C. Experiments / geometry
NACA0015 blades, outdoor straight-bladed Darrieus model; "small" blades chord 17.4 cm, c/R = 0.114, AR 18.7; "large" blades chord 39.7 cm, c/R = 0.260, AR 8.2. Reynolds range: not extracted.

## D. Equations
Conformal-mapping transformation equations are in Appendix B (p. 69); virtual camber and incidence depend on solidity-related blade angle, TSR, c/R and orbital position (conclusions). **Not extracted; do not use without reading the original.** Blade drag extraction equations 1-7 exist (chord-force/torque analysis), not reproduced.

## F. CFD: none (1980 analytical/experimental).

## G. Experiments
Large blades (c/R = 0.26) showed a marked decrease in power coefficient versus small blades (Fig 5 vs Fig 2), attributed to flow-curvature effects; the paper disagrees with a NASA (Muraca) conclusion that curvature can be neglected for c/R of about 0.10.

## H. Findings and limitations
- Virtual airfoil (altered camber and incidence) and large radial boundary-layer pressure gradients are the primary phenomena; sectional data for the virtual airfoil represent the actual aerodynamics better than data for the geometric airfoil.
- Authors could not quantitatively evaluate centrifugal boundary layer effects.
- Under most circumstances flow curvature is detrimental; variable camber with variable pitch is suggested as a way to exploit it.
- The research was for c/R up to 0.26; our c/R = 0.6 is outside the tested range.

## Engineering verdict
HIGH for concept and citation; the quantitative transformation is something we should implement from Appendix B or from the QBlade implementation (PAPER_0317). At c/R = 0.6 the virtual camber is large.

## Design implications
Expect effective positive/negative camber to change sign between upper and lower half of the rotor; an asymmetric pitch or a cambered section can compensate (see PAPER_0308).

## What we should test
Implement the conformal map for c/R = 0.6 and plot virtual camber / incidence vs azimuth; check with 2D CFD flow-field.
