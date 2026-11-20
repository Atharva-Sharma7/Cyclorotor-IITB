# Fluent 2D CFD of the CycloDrone-M2 module (CAD v21.1 rev 6): guide

This folder holds an ANSYS Fluent (Student licence) version of the 2D URANS simulation of the rotor
mid-span section at the rated design point, **2480 rpm**. Each step below says:

- **What the script did:** what was already done for you, and how.
- **Do it by hand:** how to do the same thing yourself in the Ansys GUI, so you learn the software.
- **Check:** what you should see if it worked.

You can follow the guide in two ways. **Fast:** use the ready-made mesh and go to Step 4.
**Learning:** do Steps 1–3 by hand as well and compare your result with the scripted one.

> **Status (20 Nov 2026):** the geometry, mesh, UDF kinematics and post-processing were built and
> tested in Linux, without Fluent. The `.msh` file passed an independent check (all 248,414 cells
> are closed and have positive area). The UDF's motion code was compiled and stepped through
> 10 revolutions with the same update rule Fluent uses: the blades stay on the four-bar positions
> to within 1e-7°. **Nothing has been run in Fluent yet.** The first session on your PC is where
> the journal commands and Fluent's own mesh check get confirmed; expect to fix a few things then.

---

## 0. What we are simulating, and why like this

| Item | Value | Source |
|---|---|---|
| Section | mid-span cut, z = 129 mm (blade span z 4–254) | `cad/cyclorotor_v21_1.stp` |
| Blades | 4 × NACA 0015 (open TE), chord 70 mm, pivot at 25 % chord | measured from the CAD: `geometry/section_measurements.json` |
| Pivot radius | 110 mm | CAD |
| Pitch | passive four-bar: crank 25 mm, rod 115.08 mm, e_eff 14 mm → +45.70° / −27.13° | CAD, `docs/research/cad_v21_1_report.md` |
| Pitch at t = 0 (blades 1–4) | +45.14°, +10.59°, −26.41°, −3.92° | measured on the CAD cut, identical to the kinematics |
| Shaft | Ø20 mm (the OpenFOAM runs used Ø15) | CAD |
| Speed | 2480 rpm clockwise, U_tip 28.6 m/s, Re_c 1.33 × 10⁵ | `docs/research/design_point.json` |
| Air | ρ 1.2 kg/m³, μ 1.8 × 10⁻⁵ Pa·s (ν 1.5 × 10⁻⁵) | same as the OpenFOAM cases |

**Why 2D?** A wall-resolved 3D rotor needs 4–18 M cells. The Student licence stops at about 1 M,
so 3D is not possible on it. The 2D mid-span section gives the per-metre forces. These are then
scaled to the 250 mm span and corrected 2D→3D with the band already used in the report
(`docs/research/CFD_results_v18.md` §5).

**Why URANS (unsteady)?** Each blade's angle of attack changes all the time as the rotor turns, so
the flow never becomes steady. We step through time and average over the last 2 revolutions.

**Why a "nested sliding mesh"?** Two motions happen together: the whole rotor spins, and each blade
also pitches about its own pivot. The domain is cut into zones that move rigidly:

```
farfield  (stationary ring, out to R = 2.2 m = 20 rotor radii)
  └─ rotor  (ring that rotates at 2480 rpm; has the shaft wall and 4 holes)
       └─ blade1..blade4  (a disc of R 60 mm round each pivot: rotates WITH the rotor,
                           and additionally about its pivot by the four-bar pitch)
```

Zones touch only along circles, the red lines in the picture. Fluent lets the meshes slide past each
other on those circles. These are **mesh interfaces**: the nodes on the two sides do not line up, and
Fluent interpolates the fluxes across them. Nothing in the mesh deforms, so the cells keep their
quality at every blade angle.

![mesh](figures/mesh_overview.png)

---

## 1. Files

| File | What it is |
|---|---|
| `geometry/section_z129.stp` | The mid-span cut of the frozen CAD (blade outlines with the spar bore, shaft ring), moved to z = 0 |
| `geometry/section_measurements.json` | Chord, thickness, pivot and pitch of each blade measured on the cut |
| `mesh/cyclo2d_v21_1.msh.gz` | **The Fluent mesh** (ASCII, gzip-compressed (Fluent reads `.gz` directly), metres, 248,414 cells, 22 named zones) |
| `mesh/cyclo2d_v21_1.msh.json` | Mesh statistics and zone IDs |
| `udf/cyclo_udf.c`, `udf/cyclo_kin.h`, `udf/zone_ids.h` | The UDF: rotor and blade motion, plus a force logger |
| `journal/01_import_mesh.jou` | Reads the mesh, checks it, creates the 5 interfaces |
| `journal/02_run.jou` | Runs the case you set up and saved |
| `tools/extract_section.py` | Step 1 script (STEP → 2D section + measurements) |
| `tools/mesh_fluent2d.py` | Step 2 script (Gmsh mesh → Fluent `.msh`, and `zone_ids.h`) |
| `tools/check_msh.py` | Independent check of a `.msh` (closed cells, positive area, total area) |
| `tools/kin.py` | Four-bar kinematics (the same equations as `tools/cfd/make_cyclo2d.py`) |
| `tools/post_fluent.py` | Thrust, power and FM from `cyclo_forces.csv`, compared with OpenFOAM |
| `tests/test_udf_kinematics.py` | Compiles the UDF kinematics with gcc and checks the blade positions |

To regenerate anything: `pip install gmsh numpy matplotlib`, then run the scripts from the repo root.

---

## Step 1: geometry, the mid-span section of the frozen CAD

**What the script did** (`tools/extract_section.py`):
1. Imported `cad/cyclorotor_v21_1.stp` (83 solids, mm, rotor axis = z).
2. Picked the 4 blade bodies (the ones spanning z 4–254) and the shaft.
3. Intersected them with the plane z = 129 mm, the middle of the span.
4. Measured each cut. Result: chord 70.000 mm, thickness 10.498 mm (t/c 0.150), pivot at 25.0 % chord,
   within 0.15 mm of the NACA 0015 formula. The pitch angles are identical to the kinematics.
5. Moved the cut faces to z = 0 and saved them as `section_z129.stp`. Fluent 2D needs the geometry
   in the XY plane.

**Do it by hand (SpaceClaim, or Discovery in newer versions):**
1. Open Workbench and drag a **Fluid Flow (Fluent)** system onto the schematic. Right-click
   **Geometry → Edit Geometry in SpaceClaim**. Then **File → Open** `cad/cyclorotor_v21_1.stp`
   and check that the units are mm.
2. **Design → Plane**: click the XY plane, then move it up 129 mm along Z (Pull or Move with a typed
   distance). That puts it at mid-span.
3. Switch to **Section mode** (Design tab, or key `X`) with that plane selected. You now see the cut
   through everything.
4. Select the 4 blade cut faces and the shaft cut face. **Copy, then Paste**: they become separate
   surface bodies.
5. Delete or hide the 83 solids. Move the pasted surfaces down 129 mm so they lie in z = 0.
6. You only need the **outer** outline of each blade. The spar bore inside the blade is solid
   material, so fill it in (select the inner circle edge, then **Fill**).
7. Draw the zone circles in a sketch on the XY plane: far field R 2200 mm, rotor R 178 mm, shaft
   R 10 mm, and a R 60 mm circle round each pivot at (±110, 0) and (0, ±110). Turn each region into its
   own surface with **Split** / **Fill**, so you end up with farfield, rotor and blade1–4 faces.
8. In the **Groups** panel, create **Named Selections** with exactly the names used in this guide
   (`outer`, `shaft`, `blade1-wall`, …). Fluent turns each name into a zone.

> **Easier hand route:** skip steps 2–6 and **File → Open** `fluent/geometry/section_z129.stp`
> instead. It already is the 2D cut at z = 0.

---

## Step 2: the mesh

**What the script did** (`tools/mesh_fluent2d.py`, using Gmsh):

| Region | Mesh | Why |
|---|---|---|
| Around each blade | **structured O-grid of quads**: 150 points on each surface (clustered at LE/TE), 22 layers, first cell **0.02 mm**, growth 1.13 | Puts y⁺ ≈ 1 on the blade, which k-ω SST needs to resolve the boundary layer down to the wall (no wall functions) |
| Blunt trailing edge | 3 cells across it (TE is 0.22 mm thick) | Avoids squashed cells at a sharp TE |
| Rest of each blade disc | triangles 0.6 mm (blade) → 1.2 mm (disc edge) | Resolves the wake and the vortex shed at each pitch reversal |
| Rotor ring | triangles 2 mm at the interfaces | Matches the size on both sides of each sliding interface |
| Far field | triangles growing to 120 mm at R = 2.2 m | Far boundary 20 R away, so it does not affect the rotor |

Then it wrote the mesh in **Fluent's own `.msh` format**, with these zone IDs:

| ID | Name | Type |
|---|---|---|
| 2 / 3 / 4–7 | `farfield` / `rotor` / `blade1`–`blade4` | fluid (cell zones) |
| 20 | `outer` | pressure-outlet |
| 21 / 22 | `far-interface` / `rotor-interface` | interface (pair) |
| 23 | `shaft` | wall |
| 24–27 / 28–31 | `rotor-hole1..4` / `blade-disc1..4` | interface (pairs) |
| 32–35 | `blade1-wall` … `blade4-wall` | wall |

Result: **248,414 cells, 139,971 nodes**, about the same as the OpenFOAM production mesh (248,194),
so the two codes can be compared one to one. The Student limit is about 1 M.

**Do it by hand (Ansys Meshing, from the Workbench Mesh cell):**
1. **Mesh → Physics Preference: CFD, Solver: Fluent.** Element order: Linear.
2. **Face Meshing** on the farfield and rotor faces: triangles. On each blade disc, apply
   **Inflation** to the blade-wall edges: *First Layer Thickness* 0.02 mm, *Maximum Layers* 22,
   *Growth Rate* 1.13.
3. **Edge Sizing**: blade wall edges, 150 divisions each side with bias toward LE/TE. Interface circles:
   the **same** element size on both sides of each pair (2 mm rotor/far field, 1.2 mm blade discs).
4. **Face Sizing**: blade discs 1.2 mm, rotor 2 mm. Far field: let it grow (sphere of influence, or
   a growth rate of 1.15).
5. **Generate**. Look at **Statistics → Mesh Metric: Orthogonal Quality**: the minimum should be
   above 0.1, and above 0.2 is better.
6. Watch the cell count (Student limit). If it is too high, coarsen the far field first. Never coarsen
   the blade layers.

**Check:** `python fluent/tools/check_msh.py fluent/mesh/cyclo2d_v21_1.msh.gz` prints
`cells with area <= 0: 0`.

---

## Step 3: start Fluent

1. Make a working folder on your PC, for example `C:\CFD\cyclorotor\fluent\case\`. Copy the whole
   `fluent/` folder there, keeping the same subfolders.
2. Start **Fluent** on its own, not from Workbench, so you can see each step. In the Launcher:
   - **Dimension: 2D**
   - **Options: Double Precision** (needed: the blade cells are 0.02 mm next to a 2.2 m domain)
   - **Parallel: 4 processes**, or whatever your licence allows
   - **Working directory:** `...\fluent\case`
3. Click **Start**. The console at the bottom accepts **TUI** text commands. Every GUI action has a
   TUI equivalent, and a **journal** (`.jou`) is just a list of them.

> **Learning tip:** **File → Write → Start Journal** records everything you click, as TUI
> commands. Record the setup the first time you do it by hand. That is the easiest way to learn
> the TUI, and it gives you a reusable script.

---

## Step 4: read the mesh, check it, create the interfaces

**Scripted:** **File → Read → Journal** → `../journal/01_import_mesh.jou`.

**By hand:**
1. **File → Read → Mesh** → `../mesh/cyclo2d_v21_1.msh.gz`.
2. **Domain → Mesh → Check**. Expect *Done*, no errors, and *minimum volume* positive.
   **Report Quality**: minimum orthogonal quality above 0.1.
3. **Domain → Mesh → Scale**: the domain extents should be −2.2 to 2.2 **m**. If they show 2200,
   the mesh was read as mm; scale it by 0.001.
4. **Display → Mesh**: zoom onto a blade and compare with the picture above.
5. **Domain → Interfaces → Mesh → Create/Edit**. Create 5 interfaces:

   | Name | Side 1 | Side 2 |
   |---|---|---|
   | `if-rotor` | `rotor-interface` | `far-interface` |
   | `if-blade1` | `blade-disc1` | `rotor-hole1` |
   | `if-blade2` | `blade-disc2` | `rotor-hole2` |
   | `if-blade3` | `blade-disc3` | `rotor-hole3` |
   | `if-blade4` | `blade-disc4` | `rotor-hole4` |

   Leave *Periodic*, *Coupled* and *Mapped* **off**: this is a plain sliding interface.

**Check:** **Domain → Mesh → Check** again, now with no warnings about unconnected interface zones.

---

## Step 5: General and Models

1. **Setup → General**: *Type* **Pressure-Based**, *Time* **Transient**, *2D Space* **Planar**.
   Velocity formulation **Absolute**.
2. **Setup → Models → Viscous → k-omega, SST**. Leave the defaults; no transition model. That matches
   the OpenFOAM runs, and it is the same choice Irwin et al. made in Fluent for their cyclorotor
   validation case (`docs/research/CFD_validation_plan.md`).
3. **Energy: off.** At Mach 0.08 the flow is incompressible.

**Why SST:** near the wall it behaves like k-ω, which is good for boundary layers in adverse pressure
gradients and works down to y⁺ ≈ 1. Away from the wall it behaves like k-ε, which is less sensitive to
the free-stream turbulence value.

---

## Step 6: material

**Setup → Materials → Fluid → air → Create/Edit**: *Density* **constant 1.2**, *Viscosity*
**constant 1.8e-05**. **Change/Create.** Fluent's default air is 1.225 and 1.7894e-5; we use the same
values as the OpenFOAM cases so the comparison is clean.

---

## Step 7: compile and load the UDF

A **UDF** (User-Defined Function) is C code that Fluent compiles and calls. Ours supplies:

| Function | Type | Used for |
|---|---|---|
| `rotor_motion` | `DEFINE_ZONE_MOTION` | the rotor's angular velocity: smooth spin-up over 2 revolutions, then 2480 rpm, clockwise |
| `blade1_motion` … `blade4_motion` | `DEFINE_ZONE_MOTION` | each blade's pitch rate **relative to the rotor**, from the exact four-bar equations, about its pivot |
| `cyclo_forces` | `DEFINE_EXECUTE_AT_END` | after every time step, appends forces and moments on each blade and the shaft to `cyclo_forces.csv` |

**How the blade motion works:** in the rotor's frame, each blade turns about its pivot by the change
in its four-bar angle plus the rotor's own turn. For every time step, the UDF computes the *exact angle
change* over that step and divides by Δt. Fluent then moves the zone by ω·Δt and lands exactly on the
four-bar position, with no build-up of error over many revolutions. The speed, eccentricity and
linkage lengths are `#define`s at the top of `cyclo_kin.h`. Edit them there to run another rpm or
another eccentric angle (thrust vectoring), then rebuild.

**By hand:** **User-Defined → Functions → Compiled…**
1. *Source Files → Add* `../udf/cyclo_udf.c`. *Header Files → Add* `../udf/cyclo_kin.h` and
   `../udf/zone_ids.h`.
2. Tick **Use Built-In Compiler** (Fluent 2023 R1 and later ship one; no Visual Studio needed).
3. Library name `libudf`, then **Build**, wait for *Done*, then **Load**.

**Check:** the console lists `rotor_motion`, `blade1_motion`…`blade4_motion` and `cyclo_forces`.

---

## Step 8: cell zone conditions, where the motion is assigned

**Setup → Cell Zone Conditions**, then double-click each zone:

| Zone | Material | Mesh Motion | Relative To Cell Zone | Rotation-Axis Origin | UDF (Zone Motion Function) |
|---|---|---|---|---|---|
| `farfield` | air | off | – | – | – |
| `rotor` | air | **on** | absolute | (0, 0) | `rotor_motion::libudf` |
| `blade1` | air | **on** | **rotor** | (0.11, 0) | `blade1_motion::libudf` |
| `blade2` | air | **on** | **rotor** | (0, 0.11) | `blade2_motion::libudf` |
| `blade3` | air | **on** | **rotor** | (−0.11, 0) | `blade3_motion::libudf` |
| `blade4` | air | **on** | **rotor** | (0, −0.11) | `blade4_motion::libudf` |

For each moving zone: tick **Mesh Motion**, go to the **Mesh Motion** tab, and under *UDF → Zone
Motion Function* choose the function. The UDF also sets the origin, so the origin boxes are
overwritten, but type the values anyway so the panel is readable. Use **Mesh Motion**, not
**Frame Motion**. Frame Motion is MRF, a steady approximation that does not move the blades.

**Check (important):** **Domain → Dynamic Mesh → Display Zone Motion** (called *Preview Mesh
Motion* in some versions). Preview up to these times and compare blade 1 with the table:

| Time (s) | Revolutions | Rotor turned | Blade 1 pivot (m) | Blade 1 leading edge (m) | Pitch |
|---|---|---|---|---|---|
| 0.0483871 | 2.00 | 360° | (0.1100, 0.0000) | (0.1224, −0.0123) | +45.14° |
| 0.0544355 | 2.25 | 450° | (0.0000, −0.1100) | (−0.0175, −0.1088) | −3.92° |
| 0.0604839 | 2.50 | 540° | (−0.1100, 0.0000) | (−0.1022, 0.0157) | −26.41° |

The rotor turns clockwise, so blade 1 goes from the right side (+x) to the bottom (−y). If it goes
to the top instead, the sign is wrong. **After previewing, reload the case**, because the preview
really moves the mesh.

---

## Step 9: boundary conditions

| Zone | Type | Settings |
|---|---|---|
| `outer` | **pressure-outlet** | Gauge pressure 0. *Backflow Pressure Specification:* **Total Pressure** (air drawn in from rest has zero total pressure, the same as OpenFOAM's `totalPressure` + `pressureInletOutletVelocity`). Backflow turbulence: intensity **1 %**, viscosity ratio **10** |
| `blade1-wall` … `blade4-wall`, `shaft` | wall | **Stationary wall, relative to adjacent cell zone** (the default). That means the wall moves with its zone. No slip |
| the 10 interface zones | interface | nothing to set (they belong to the mesh interfaces) |

**Reference Values** (Setup → Reference Values): *Depth* **1 m**. In 2D, Fluent forces are per metre of
depth. The post-processing script scales them to the 250 mm blade span.

---

## Step 10: solution methods and controls

**Solution → Methods:**

| Setting | Value | Why |
|---|---|---|
| Pressure–Velocity Coupling | **Coupled** | Solves pressure and velocity together, robust for fast-moving meshes and large time steps |
| Gradient | Least Squares Cell Based | The default, accurate on mixed triangle and quad meshes |
| Pressure | Second Order | |
| Momentum | **Second Order Upwind** | |
| Turbulent KE, Specific Dissipation | Second Order Upwind | (OpenFOAM used first order for k and ω; switch to First Order to copy it exactly) |
| Transient Formulation | **Bounded Second Order Implicit** | Second-order accurate in time, stays bounded |

**Solution → Controls:** keep the defaults (Flow Courant Number 200, explicit relaxation 0.75).
**Solution → Monitors → Residuals:** set every convergence absolute criterion to **1e-4**.

---

## Step 11: monitors, so you can watch the forces live

1. **Function Hooks:** **User-Defined → Function Hooks → Execute at End** → add
   `cyclo_forces::libudf`. This writes `cyclo_forces.csv` in the working folder.
2. As a cross-check, also create Fluent's own reports. **Solution → Report Definitions → New → Force
   Report → Force**:
   - `fx-total`: zones `blade1-wall` … `blade4-wall` and `shaft`, direction (1, 0)
   - `fy-total`: the same zones, direction (0, 1)
   - **Moment** report `mz-total`: the same zones, center (0, 0)

   For each one, tick **Report File** and **Report Plot**, frequency 1 time step. The UDF CSV
   and these files should agree. If they don't, tell me.

**Initialisation (Solution → Initialization → Standard):** velocity 0, gauge pressure 0,
turbulent kinetic energy **0.1224** m²/s², specific dissipation rate **816** 1/s. These match 1 %
intensity and viscosity ratio 10 at U_tip. Then **Initialize**.

Then **File → Write → Case** → `cyclo_setup.cas.h5`.

---

## Step 12: run

| Setting | Value | Why |
|---|---|---|
| Time Step Size | **1.680108e-05 s** | 0.25° of rotation per step (1440 steps per revolution). Irwin et al. used 0.18°, our OpenFOAM run used 0.05–0.28° |
| Number of Time Steps | **14400** | 10 revolutions: 2 spin-up, 6 settling, 2 averaged |
| Max Iterations/Time Step | **20** | Each step usually converges to 1e-4 in 5–10 |
| Autosave | data every 1440 steps (1 revolution), keep 3 | Lets you restart after a crash |

**GUI:** **Solution → Run Calculation**, enter the values, then **Calculate**.
**Batch, overnight, no GUI:** open a terminal in `fluent\case` and run

```bash
fluent 2ddp -t4 -g -i ../journal/02_run.jou
```

**How long?** It depends on your CPU. A rough planning figure for 250 k cells on 4 cores is
3–15 hours. Time the first 100 steps and multiply by 144.

**What to watch:**
- **Residuals** should drop below 1e-4 inside each time step. If they hit the 20-iteration limit
  every step, halve the time step.
- **Forces** (`fx-total` plot) settle into a repeating 4-per-revolution pattern after about 4–6
  revolutions.
- **Divergence** (floating-point error) usually happens during spin-up. Reload, halve the time step
  for the first 2 revolutions, then restore it.

---

## Step 13: results and comparison with OpenFOAM

```bash
python fluent/tools/post_fluent.py fluent/case/cyclo_forces.csv --plot fluent/case/forces.png
```

It prints the 2D-equivalent thrust (scaled to 250 mm span), direction, aerodynamic power, FM, the
per-revolution thrust (to judge convergence), and the OpenFOAM production result scaled to 2480 rpm
for comparison:

| Quantity | OpenFOAM og_prod (2284 rpm) | OpenFOAM scaled to 2480 rpm (T ∝ n², P ∝ n³) | Fluent (this case) |
|---|---|---|---|
| T₂D (250 mm span) | 13.01 N | 15.34 N | to be run |
| Direction atan2(Fx, Fy) | 80.9° | 80.9° | to be run |
| P_aero | 178.8 W | 228.9 W | to be run |
| FM₂D | 0.723 | (about the same) | to be run |

The scaled values are an approximation, so agreement within about ±10 % on thrust and power is the
target, the same acceptance as the code-to-code validation plan. The case differs from OpenFOAM in
the shaft (Ø20 vs Ø15), the time step (fixed 0.25° vs Courant-limited) and the k/ω discretisation;
each of these is small.

**Pictures for the report (Results → Graphics → Contours):** vorticity magnitude (shows the shed
vortices), static pressure, and velocity magnitude, for the whole rotor at the last time step. Use
*Results → Animations* to record vorticity over one revolution.

---

## Glossary

| Term | Meaning |
|---|---|
| URANS | Unsteady Reynolds-Averaged Navier–Stokes: time-accurate flow, turbulence modelled rather than resolved |
| y⁺ | Dimensionless distance of the first cell from the wall. SST without wall functions wants y⁺ ≈ 1 |
| Sliding mesh | Rigid mesh zones moving past each other along non-conformal interfaces |
| MRF / Frame Motion | Steady approximation with the mesh frozen in place. **Not** used here: the blades must really move |
| Journal / TUI | Text commands for Fluent. Good for repeatable runs |
| UDF | C code compiled into Fluent to add things the GUI can't do, here the four-bar motion |
| GCI | Grid Convergence Index: the error estimate from running two or three mesh sizes |
