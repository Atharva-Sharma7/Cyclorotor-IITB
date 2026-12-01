# Summary presentation brief: CycloDrone-M2 Stage 2 (for Atharv)

**Goal:** a 16-slide summary deck that sits in the submission zip next to the report (`1_CycloDrone-M2_Summary.pptx`). A judge, or an AI grader, should get the whole story from it in five minutes: requirement met with margin, proven by two CFD codes and FE, and build-ready.

**Style:** dark background (#0d1117) with blue (#58a6ff), orange (#f0883e) and green (#3fb950) accents to match the repository animations; one message per slide as the slide title (a full sentence, not a topic); a big number on most slides; a small "Evidence: click here" link in the footer of every result slide; speaker notes on every slide. All numbers below are final: use them exactly as written (they match `cad/v21_3/design_point_v21_3.json` and `tools/verify_stage2.py`, which re-checks them 10 of 10).

**Images:** every picture this brief names is also in `docs/report/ppt_assets/` on `cad-v21_3`, named by slide: `s01_cyclorotor_3d.gif`, `drawing_01_general_arrangement.png` (slide 3), `s04_cyclorotor_top_view_vectoring.gif`, `s06_pressure_contour_case3.png`, `s08_velocity_Cplus4.png` and `s08_velocity_Cminus4.png`, `s09_descent_wake_farfield.png`, `s10_goodman_crank.png` and `s10_goodman_insert.png`, `drawing_05_crank_rod.png` and `drawing_06_turntable_insert.png` (slide 12). GIFs animate in PowerPoint when inserted as pictures. The Drive evidence pack (`docs/report/EVIDENCE_LINKS.md`) has the full sets.

---

### 1. Title
- **Title:** "CycloDrone-M2: a build-ready cyclorotor propulsion module"
- **Sub:** Team VAYU CRAFT · TM-68617291604 · IIT Bombay PUSHPAK Grand Challenge 2026 · CycloProp Stage 2
- **Visual:** `docs/media/cyclorotor_3d.gif` (large, centred)
- **Notes:** "Four blades, pitching once per revolution, driven by a four-bar from a single eccentric. Everything you see moves exactly as the CAD model does."

### 2. "Every requirement is met with margin"
- **Big numbers:** **14.84 N** thrust (target ≥ 10 N, **+48.4 %**) · **T/W 2.797** (low edge 2.607; target > 2.5, **+11.9 %**) · **360°** vectoring
- **Chart (clustered bar):** Requirement vs achieved

  | | Target | Achieved (central) | Achieved (low edge) |
  |---|---|---|---|
  | Thrust (N) | 10 | 14.84 | 13.83 |
  | T/W | 2.5 | 2.797 | 2.607 |
- **Footer:** Evidence: design_point_v21_3.json

### 3. "One compact module: rotor, linkage, vectoring and drive"
- **Visual:** `cad/drawings/CycloDrone-M2_RevV21.3/CycloDrone-M2_RevV21.3_01_general_arrangement.png` (crop to the views)
- **Spec column:** 4 blades NACA 0015, chord 70, span 250, R 110 mm · 2495 ± 10 rpm governed · 530.8 g CAD / 540.9 g build · V2812 KV925 + Gates 2MGT 5.5 : 1 belt · Pololu #5200 vectoring · CFRP shaft on SKF 61804 pair
- **Notes:** walk the load path rotor → shaft → cartridge → frame → 6 × M3 vehicle interface.

### 4. "A four-bar turns one eccentric into the whole pitch schedule"
- **Visual left:** `docs/media/cyclorotor_kinematics.gif` (top view: pitch, then 360° vectoring)
- **Chart right (line):** blade pitch over one revolution (CAD four-bar, e 14 mm)

  | Azimuth (°) | 0 | 30 | 60 | 90 | 120 | 150 | 165 | 180 | 210 | 240 | 270 | 300 | 330 | 345 | 360 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Pitch (°) | 45.1 | 33.5 | 14.3 | −3.9 | −17.9 | −25.8 | −27.1 | −26.4 | −19.3 | −6.0 | 10.6 | 27.8 | 41.6 | 45.2 | 45.1 |
- **Callout:** +45.70° / −27.13° · crank 25 mm · rod 115.08 mm · eccentric 14 mm
- **Notes:** "Rotating the eccentric with the turntable rotates the whole schedule, so the thrust vectors through 360° with no tilting parts."

### 5. "A margin-based workflow with one source of truth"
- **Visual:** flow diagram (SmartArt or shapes): Requirements → Pareto trade study + constrained optimisation → Parametric CAD (single source of truth) → Two-code CFD → FE + modal + balancing → Drive and control check → DFMA + costed BOM → Build package
- **Named methods (small text under each box):** Pareto front · constrained design optimisation · one-factor-at-a-time study · URANS k-ω SST · Grid Convergence Index · RSS uncertainty budget (ASME V&V 20 style) · critical-plane Goodman · Campbell / Dunkerley / Rayleigh · ISO 21940-11 balancing · ISO 286 fits · digital-mock-up collision sweep · 5 × 5 risk matrix
- **Notes:** source `docs/report/METHODS_NAMED.md`; only methods actually used.

### 6. "Two independent CFD codes agree within 0.4 %"
- **Big number:** **−0.4 %** (OpenFOAM 15.61 N vs Fluent 15.68 N, hover at 2495 rpm, 2D)
- **Table:**

  | | OpenFOAM 14 | Ansys Fluent 2026 R1 |
  |---|---|---|
  | Model | 2D URANS, k-ω SST | 2D URANS, k-ω SST |
  | Motion | rotating cage + 4 pitching zones, sliding interfaces | sliding mesh, pitch law in a UDF |
  | Mesh | 248,194 cells (O-grid) | 247,990 cells |
  | Time step | adaptive, Courant ≤ 12 | 1° per step |
- **Visual:** one pressure contour, `fluent/wind/3/contours/snap1_pressure.png` (or any hover-like case)

### 7. "The thrust prediction is converged: 1.58 % numerical uncertainty"
- **Chart (bar, uncertainty budget, %):** statistics 0.25 · grid 1.56 · time step 0.11 · outer iterations 0.00 · **RSS total 1.58** (highlight)
- **Chart (line, settling of the 20-revolution production run, thrust per revolution, N, 2D):**

  | Rev | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Thrust | 12.898 | 12.974 | 13.021 | 13.049 | 13.069 | 13.249 | 13.315 | 13.262 | 13.369 | 13.280 | 13.188 | 13.183 |
- **Callout:** settled mean (revs 13-20) 13.239 N; drift +0.04 %/rev; affinity-law scaling checked within 0.5 %
- **Footer:** Evidence: revs_9_20.txt, unum_v21_3.txt

### 8. "The rotor was flown through wind from every direction"
- **Chart (horizontal bar, thrust vs hover, %):**

  | Case | Wind | vs hover |
  |---|---|---|
  | H2 | 2 m/s head | −11.1 |
  | H4 | 4 m/s head | −15.9 |
  | T2 | 2 m/s tail | +2.2 |
  | T4 | 4 m/s tail | +27.2 |
  | C+4 | 4 m/s cross (+n) | +113.5 |
  | C−4 | 4 m/s cross (−n) | −13.1 |
  | O+45 | 4 m/s oblique | +50.9 |
  | O−45 | 4 m/s oblique | −16.7 |
- **Visuals:** side by side `fluent/wind/5/contours/snap1_velocity.png` (C+4) and `fluent/wind/6/contours/snap1_velocity.png` (C−4)
- **Callout:** "The rotor turns one way, so wind on the advancing side boosts thrust: a rotation-direction asymmetry predicted from C±4 and confirmed by O+45."
- **Notes:** 9 Fluent cases, 2 OpenFOAM cases, 8 directions; only the far-field boundary changes between cases (controlled-variable study).

### 9. "Both codes identify the one regime to avoid"
- **Big numbers:** Fluent **−38 %** · OpenFOAM **−42 %** (slow axial descent near 4 m/s, matched set-ups)
- **Visual:** `fluent/wind/4m/farfield/` velocity picture (wake held ahead of the rotor)
- **Text:** 2D analogue of helicopter vortex-ring state (V/v_h ≈ 0.36); kept outside the operating envelope; T/W still above 1.5 even there.
- **Notes:** "Like every rotorcraft, the envelope excludes slow descent in its own wake; two codes agree on where that is."

### 10. "Every part on the main load path passes its FE check"
- **Table:**

  | Part | Factor | Target |
  |---|---|---|
  | Cross-pin hole, fatigue after a bond failure (12 mm ring) | 3.29 | 1.5 |
  | Cross-pin joint, static (spar bearing) | 2.54 | 1.5 |
  | Eccentric pin (clamped) | 2.88 | 1.5 |
  | Turntable insert | 2.07 | 1.5 |
  | Crank bore edge | 1.80 | 1.5 |
  | Blade spar (with root plug) | 2.28 | 2.0 |
  | Pitch rods, buckling | 2.64 | 2.0 |
- **Visuals:** `ppt_assets/s10_goodman_crank.png` (crank bore edge, analysed at 10 mm width, conservative for the 12 mm crank) and `ppt_assets/s10_goodman_insert.png`
- **Notes:** Gmsh + CalculiX, two or three mesh levels per part, critical-plane Goodman read 0.5 mm from every singular line, worst of ten instants per revolution.

### 11. "The drive runs inside its maker ratings at hover"
- **Chart (bar, motor current as % of the 41.4 A peak rating):** hover central 75 · hover with +5 % grid allowance 79 · wind cases 1-3, 6, 8: 26-68 · tailwind T4 92
- **Text:** vectoring: 90° step to 90 % in 0.87 s (PD control, encoder) · speed governor holds 2495 rpm within 2.6-4.9 rpm for ±10 % torque steps · belt factor 1.62
- **Notes:** in a strong crosswind the setting is held below full rated speed (operating envelope), so the drive stays inside its ratings.

### 12. "112 parts, zero interferences over a full revolution"
- **Visuals:** drawing sheets 05 (crank and cross-pin) and 06 (turntable insert) PNGs from `cad/drawings/CycloDrone-M2_RevV21.3/`
- **Big number:** **0** collisions at 36 rotor angles × 8 turntable angles
- **Text:** parametric AutoLISP model; 9 drawing sheets (8 drawings and a parts list); STEP 115 bodies; two-plane balance: static unbalance 0
- **Notes:** the CAD is generated from source, so every number is reproducible.

### 13. "Designed to be built: few unique parts, simple processes"
- **Chart (pie or donut, mass by class, g):** composite made in house 122.8 · CFRP tube and strip 109.2 · machined metal 97.8 · PA-CF printed 18.0 · bought as supplied 147.3 · purchased not modelled 35.7 (total 530.8)
- **Text:** identical blades, spars, cranks, rods; both spiders from one CNC program; ISO 286 fits; jigs for rod length (±0.05 mm) and crank angle
- **Footer:** Evidence: manufacturing_assembly_plan.md, BOM_v21_3.csv

### 14. "Rs 64,285 in components and five weeks to the first module"
- **Big numbers:** Rs 64,285 components for the first module · Rs 42,267 per module in a batch of 5
- **Small text:** component cost only (parts and purchased items); labour, tooling, consumables and import duty are not included
- **Chart (Gantt, weeks 1-5):** W1 orders + CNC RFQ + prints + mould · W2-3 panels, blades, machined parts, sub-assemblies · W4 bench test, final assembly, tap test, balancing · W5 spin programme and thrust measurements
- **Notes:** long-lead items (belt, gearmotor, bearings, ESC, motor) ordered in week 1.

### 15. "23 g of weight headroom before T/W reaches 2.5"
- **Chart (line, T/W vs build mass):**

  | Mass (g) | 500 | 520 | 540.9 | 550 | 564 | 580 |
  |---|---|---|---|---|---|---|
  | T/W central | 3.027 | 2.910 | 2.797 | 2.751 | 2.683 | 2.609 |
  | T/W low edge | 2.821 | 2.712 | 2.607 | 2.564 | 2.500 | 2.431 |
- Draw a horizontal line at 2.5 and a marker at 540.9 g (expected build).

### 16. "Build-ready, traceable and reproducible"
- **Text:** "The CycloDrone-M2 module is build-ready: complete CAD, drawings, costed BOM and assembly plan, every requirement predicted to be met with margin, confirmed by two CFD codes, a converged uncertainty study, an 8-case wind study and FE of the main load path."
- **Links:** Evidence pack (Drive) · GitHub repository (`main`, the submission version) · `3_Project_Files/` in this zip: run `python tools/verify_stage2.py` to re-check every headline number (10 of 10 pass)
- **Visual:** `docs/media/cyclorotor_3d.gif` small, or a screenshot of the verifier output.

---

**Do not add:** methods not in `METHODS_NAMED.md`, any test or measured result (Stage 2 is CAE only), or numbers that are not in this brief or the design-point file.
