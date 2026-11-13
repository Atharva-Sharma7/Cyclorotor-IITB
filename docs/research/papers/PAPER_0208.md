# PAPER_0208: Investigation of the effects of end faces design on parameters of cycloidal rotor

## A. Bibliographic
- **ID**: PAPER_0208
- **Title**: Investigation of the effects of end faces design on parameters of cycloidal rotor
- **Authors**: Ar. A. Dekterev, A. A. Dekterev, D. A. Dekterev, Y. N. Goryunov
- **Year**: 2018
- **Venue**: Journal of Physics: Conference Series 1105, 012029 (Thermophysics 2018)
- **DOI**: 10.1088/1742-6596/1105/1/012029 (verified Crossref)
- **URL**: https://iopscience.iop.org/article/10.1088/1742-6596/1105/1/012029/pdf
- **Type**: conference paper (CFD)
- **Full-text access status**: FULL TEXT (open access, CC-BY 3.0)
- **Institution**: Kutateladze Institute of Thermophysics SB RAS, Novosibirsk; Siberian Federal University, Krasnoyarsk (Russia)
- **How verified**: Downloaded PDF via fetch tool, pdftotext, read in full (4 pages). Table 1 layout was scrambled; column assignment checked by efficiency = thrust/power arithmetic.

## B. Objective
Show that 2D simulation of a cycloidal rotor is inadequate, and quantify the effect of open vs closed rotor end faces on thrust, power and efficiency using 3D CFD.

## C. Design architecture
- Rotor D = 1.2 m (R = 0.6 m), length L = 1.2 m
- Blade profile NACA0016, chord 300 mm (c/R = 0.5); blade number not stated in text I read (literature range quoted 4-6)
- Kinematics 'identical to' Xisto et al. 2017 / Leger / Benedict-type sinusoidal (refs [1],[4],[5])
- Speeds 800, 1000, 1200 rpm
- Endplates: open vs closed end faces compared
- Literature summary quoted for ~1 m rotors (not own result): 4-6 blades, chord 0.3 m, NACA0016-0018, max pitch 30-35 deg

## D. Equations
None.

## E. Pitch mechanism
Not detailed; sinusoidal kinematics from refs, realised with sliding grids.

## F. CFD / numerical method
URANS, two-parameter SST model (symbol garbled in extraction, presumably k-omega SST) with wall functions; 2nd-order space and time; sliding grids for pitching. Mesh size, time step, revolutions: not reported. 2D model verified against Xisto et al. (Fig. 1).

## G. Experiments and results (with source location)
Table 1 (kgF thrust, kW power, kgF/kW efficiency), reassembled by arithmetic check:
- 800 rpm: 2D 158.0 kgF, 32 kW, 4.94; 3D closed 150.8 kgF, 35.6 kW, 4.2; 3D open 165.1 kgF, 51 kW, 3.2
- 1000 rpm: 2D 247.2, 61 kW, 4.05; 3D closed 234.4, 63 kW, 3.7; 3D open 249.1, 94.5 kW, 2.6
- 1200 rpm: 2D 349.6, 101 kW, 3.46; 3D closed 345.5, 121 kW, 2.86; 3D open 374.1, 169 kW, 2.2
Open ends: thrust 10-15 percent higher but power much higher; closed-end efficiency about 50 percent higher (Conclusions). Open ends show strong air suction into the sides.

## H. Findings and limitations
- Closed end faces (end plates acting as winglets) strongly raise efficiency; supports 0206 and conflicts with UVLM winglet conclusion in 0204.
- 2D CFD over-predicts efficiency relative to 3D closed (4.94 vs 4.2 kgF/kW at 800 rpm: +18 percent) and relative to 3D open by 54 percent.
- No experimental validation of the 3D cases; mesh/time step missing.

## Engineering verdict
Useful: quantifies 2D-vs-3D error and end-plate benefit at large scale (power several kW to 100+ kW class).

## Design implications
Do not trust 2D CFD for absolute efficiency; use 2D only for relative trends. Closed end faces recommended. Note kgF/kW (about 9.81 N per kW) is thrust-to-power, comparable to power loading.

## What we should test
Add end plates (open vs closed) in our CFD and experiment; confirm the +50 percent efficiency scale of benefit.
