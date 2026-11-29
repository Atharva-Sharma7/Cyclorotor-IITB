# Next step: 3D CFD of the rotor (plan and cost, 29 Nov 2026)

Drop-in text for the report's "next steps" / CFD limitations. Every figure below is an estimate from runs already made; nothing here is a computed 3D result.

## Why

The 3D thrust and power in this report come from the 2D CFD times correction factors: thrust k_T = 0.95 (band 0.90-1.00), power k_P = 1.35 (band 1.15-1.55), from published cyclorotor work. These factors carry the blade-tip losses, the spanwise flow and the end effects that a 2D section cannot see. A 3D run measures them for this rotor directly, so k_T and k_P become computed values instead of literature values.

## Method: stretch the 2D mesh along the span

- The blades are straight, with one section along the span, and they pitch in-plane (about a spanwise axis). So the 2D mesh can be stretched (extruded) along the span, and the moving-mesh set-up of the 2D case (rotating cage, each blade zone pitching, non-conformal sliding interfaces) carries over unchanged.
- Blade tips: the 2D mesh is first made with the blade interiors filled with cells. After the extrusion, those interior cells are removed only across the blade span (0.25 m), which leaves finite blades with real tips; above and below the tips the same cells stay as air. OpenFOAM tools: `extrudeMesh`, `topoSet`, `subsetMesh`.
- The far field grows to a cylinder that also extends above and below the rotor.
- Code: OpenFOAM 14, as for the 2D runs. Fluent Student is not an option: its limit of about 1 million cells is too small for any 3D rotor mesh.

## Size

- In-plane: the 2D production mesh (248,194 cells) coarsened to about 125,000 cells away from the blades; blade boundary layers kept.
- Span: 24 layers: 16 across the 0.25 m blade span, 4 graded layers beyond each tip.
- Total: about 125,000 × 24 ≈ **3 million cells**. Memory about 6 GB.
- A 2D run on the same coarsened in-plane mesh is made alongside, so k_T = T_3D / T_2D compares like with like.

## Cost

- Basis: the 2D hover reference og_2495 (248,194 cells, 8 cores) ran 12 revolutions in 8.9 h, i.e. about 0.74 h per revolution.
- 3D: about 12 × the cells on 3 × the cores (24), assuming the same Courant-limited time step (set in-plane) and near-linear scaling to 24 cores: **about 3 h per revolution**.
- About 6 revolutions (spin-up plus a 2-revolution average): **about 18 h** of running.
- Mesh build and debugging (blade interiors, extrusion, moving zones and interfaces in 3D): 1-2 days.
- Total: **about 3-4 days on one 24-core workstation** (or a rented cloud machine of the same size).

## What it gives

- k_T and k_P for this rotor, replacing the literature factors and narrowing the 3D thrust and power bands.
- The spanwise load distribution and the tip-vortex losses.
- Check: the mid-span section load of the 3D run against the 2D run on the same mesh.
