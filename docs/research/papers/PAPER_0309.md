# PAPER_0309 - Irwin, Toal, Krishna (2026b): A low-fidelity method for aerofoil shape optimisation for curvilinear blade kinematics

**Relevance: DIRECTLY cyclorotor (hover). Contains an analytical single-streamtube model validated against PIV, and a URANS recipe.**

## A. Bibliographic
- ID: PAPER_0309
- Title: A Low-Fidelity Method for Aerofoil Shape Optimisation for Curvilinear Blade Kinematics
- Authors: Benjamin Irwin, David Toal, Swathi Krishna (University of Southampton, UK)
- Year: 2026 (arXiv v1, 21 Aug 2026). Venue: arXiv physics.flu-dyn preprint
- DOI: 10.48550/arXiv.2608.20951 (arXiv ID from PDF header; OpenAlex listed it as arxiv.2608.20951)
- URL: https://arxiv.org/pdf/2608.20951
- Type: preprint; code at github.com/BenIrwin95/Low-Fidelity-Cyclorotor-Aerofoil-Optimiser (as cited in text)
- Full-text status: **FULL TEXT** (downloaded, text-extracted; methods and key sections read)
- Institution: University of Southampton

## B. Objective
Replace CFD-based aerofoil optimisation by a single-streamtube + camberline criteria method; test across blade counts and chords; compare with pitch-kinematics optimisation.

## C. Design
Baseline: R 150 mm, chord 80 mm, span 200 mm, 4 blades, pitch +-45 deg, Re 30,000, NACA0015, water, 24 RPM (Table 1). Variants: 2-bladed with 160 mm chord, other blade counts at constant solidity.

## D. Equations
- Single streamtube / actuator-disk throughflow model (Cogan & Gagnon 2022): uniform through-flow velocity in the streamtube, blade forces by linear lift relation L = (rho/2) V^2 c * 2 pi alpha (the printed form was garbled; this is a reconstruction of "linear lift relation"), iterate thrust and induced throughflow to convergence. Validated: throughflow/velocity ratio vs PIV: 4 blades baseline 0.44 (PIV) vs 0.41 (model) = -7%, optimised 0.44 vs 0.42 = -5%; 1 blade 0.22 vs 0.26 = +18%, 0.23 vs 0.26 = +13% (Table 2).
- Validity: higher blade count / solidity; error rises for low solidity. Valid for hover only.

## F. CFD method (Section 2.2)
- ANSYS Fluent, 2D URANS, k-omega SST, overset mesh, **2000 timesteps/rev (0.18 deg)**, **120 blade-passes**, average over last 10 revolutions.
- Cost: **about 60 hours per configuration on 40 cores** (Southampton Iridis).
- URANS used to rank aerofoils, not to determine absolute loads; Appendix A: URANS predicted presence/absence of separation but vortices were stronger and longer-lived than in PIV; separation origin differed (mid-chord in PIV vs leading edge in URANS).
- Results (Table 3): FM baseline 0.39 (thrust 3.00 N, torque 0.49 N m); optimised FM 0.65 (3.52 N, 0.37 N m); the low-fidelity optimum reaches 77% of the FM improvement of high-fidelity optimisation.

## G. Experiments
PIV data from PAPER_0308. 

## H. Findings and limitations
Trailing-edge loading matters more at long chord; pitch-kinematics optimisation gives similar FM gains but substantially lower thrust. Preprint, not peer reviewed (as retrieved). URANS caveats above.

## Engineering verdict
HIGH for (i) the cheap low-order throughflow model (usable for our pre-CFD sizing) and (ii) its explicit statement that URANS ranking is reliable but absolute magnitudes are not.

## Design implications
A single-streamtube model with linear lift gives throughflow to within about 7% at 4 blades, 13-18% at 1 blade. Use it to set effective angle of attack before choosing pitch amplitude.

## What we should test
Implement the single-streamtube iteration and compare against our 2D URANS throughflow; report error.
