# Mechanical design and manufacturing research (CycloProp, Stage 2)

Version 0.1, 2026-11-07. Author role: mechanical design and manufacturing. Companion file: `component_catalog.csv`.
Tags: [FT] full text read, [ABS] abstract only, [CALC] our first-pass calculation (script in session scratchpad; formulas shown), [WEB] web listing (reseller or maker page, accessed 2026-11-07, many via search-result summaries, not all fetched), [HYP] hypothesis, UNVERIFIED = not confirmed from a maker datasheet; do not design on it without confirming.
Standards and texts are cited by name only: Shigley's *Mechanical Engineering Design*, Roark's *Formulas for Stress and Strain*, Peterson's *Stress Concentration Factors*, ISO 281 (rolling bearing life), ISO 286-1 (limits and fits), ISO 21940-11 (rotor balance quality grades), SKF *Rolling Bearings* catalogue method for oscillating bearings.

---

## 0. Headline results

1. Baseline geometry used for all calcs: 4 blades, orbit radius R = 110 mm, chord c = 70 mm, span L = 250 mm, NACA 0015, 2400 rpm (Omega = 251 rad/s, tip speed 27.6 m/s), pitch amplitude 40 deg, shaft power 200 W (T = 0.80 N m).
2. A 20 g blade sees **139 N centrifugal load at 2400 rpm, 217 N at 3000 rpm** [CALC]. This is the dominant structural load (about 11x the peak aero normal force on a blade). Everything (spar, pivot bearings, end frames) is sized by it.
3. **Direct drive is not viable** with any catalogued sub-100 g outrunner: 0.80 N m at 2400 rpm needs about 32 A in a KV380 motor against a 14-16 A rating [CALC]. A **2.5:1 belt reduction with a KV380 motor on 6S** brings the motor to about 13 A, 6000 rpm [CALC]. This also means the ESC must be 6S-capable (all ESCs found are 2-4S).
4. **Blade CG must sit on the pitch axis** (offset e within +/-1 mm). Each 1 mm of CG offset adds a 0.14 N m steady torque (F_c e) that loads the rods, crank, servo and spar torsion [CALC]. The patents in PAPER_0404 say the same in words.
5. **Blade torsion is a design driver.** A bare 6/4 mm CFRP tube driven from one end twists about 7.4 deg at the far end from pitch inertia alone; a closed CFRP skin box (2 plies) reduces it to about 0.4 deg [CALC]. Open (film-covered) blades are not acceptable (PAPER_0101: GJ matters).
6. Preliminary mass budget: **about 378 g nominal (266 to 541 g linear range)** without stationary end plates; **about 423 g nominal** with them (over the 408 g limit at 10 N). T/W at 12 N is 3.24 (nominal); the T/W = 2.5 mass limit is 408 g at 10 N and 489 g at 12 N. Mass control is the top risk.
7. Eccentric-rotation servo torque is the weakest sized item: bound of 6 kg cm (CG on axis) to 12 kg cm (CG 5 mm aft) before safety factor [CALC]. 2 kg cm class micro servos are insufficient; use a 21.9 g HS-5085MG class servo plus a 2:1 gear sector, or accept a heavier 43 g servo.

---

## 1. Architecture options (mechanical)

### 1.1 Rotor and frame

| ID | Description | Pros | Cons | Mass impact (g, vs A2) | Evidence |
|---|---|---|---|---|---|
| A2 | 4 blades, spiders (4 arms per side) as rotating end frames, stationary through-tube, 4-bar to servo-rotated eccentric ring | Lightest; proven TAMU layout [FT 0405]; rods stay outside the airflow | No end plates, so aero FM about 0.54 per [FT 0206] | 0 | 0405, 0401 |
| A3 | A2 plus stationary thin sandwich end plates (about 250 mm dia, 3 mm foam, 1 ply CFRP each side) | FM 0.54 to 0.72 reported [FT 0206] | +35 to +60 g, plates must be carried by the frame; blade-to-plate gap 1 mm tolerance | +45 | 0206, 0208 |
| A5 | 3 blades, larger chord | Fewer joints, about -25 g | Aero re-sizing; higher pitch loads per blade | -25 | 0401 (3 blades), 0101 |
| A4 | Variable eccentricity (second actuator) | Magnitude control | +25 to +40 g, more bearing load | +30 | 0404, 0407 |

Recommendation: A2 as baseline; A3 only if the mass budget closes after measurement.

### 1.2 Drive train

| Option | Mass (g) | Feasibility at 200 W, 2400 rpm | Notes |
|---|---|---|---|
| Direct drive, MN3508/MN4006 | 0 extra | **Fails** (32 A needed) [CALC] | |
| Direct drive, large low-KV (5010 360KV, 112 g; U8-class) | 0 extra | Heavy: motor alone is 28 percent of the module | 5010 is the cheap Indian fallback (Rs 1,509 [WEB]) |
| **GT2 belt 2.5:1 + MN4006 KV380, 6S** | +10 to +22 | 13.1 A, copper loss about 33 W [CALC] | Preferred. Belt tension about 52 N for 0.33 N m on a 20T pulley [CALC]; GT2 6 mm belt rating UNVERIFIED |
| Spur gears (brass or POM, module 0.5) | +15 to +30 | Same electrical case | Noisier, heavier, backlash; used by Parsons (4:1 brass) [FT 0401] |
| Gimbal motors | 124 g, 1.5 A rated load | Fails | Rejected |

### 1.3 Shaft architecture

- **S1 (preferred, from Parsons Gen 2 [FT 0401]):** stationary CFRP through-tube (10/8 mm), rotor end frames turn on bearings at the tube ends, belt pulley on the driven end frame, pitch mechanism outside the rotor at one end. No rotating-shaft torsion; the tube sees thrust and weight only.
- S2: rotating shaft with motor on one end. Needs a stiffer shaft and an additional bearing pair; saves nothing.

### 1.4 Pitch linkage detail choices

- Crank arm a = 25 mm gives the hub eccentricity e_c = a sin(40 deg) = 16.1 mm (45 deg: 17.7 mm) [CALC, rule from PAPER_0401]. Rod length about 100 to 110 mm.
- Single-ended crank (crank on one end only) is lightest but twists the blade; a bi-ended crank doubles rods. Prefer single-ended with a **closed skin box**.
- Mixed 4/5-bar with one master rod [FT 0407] reduces ring bearings but degrades per-blade pitch fidelity. Evaluate with `tools/cyclo`.

---

## 2. Component catalogue (summary; full rows in `component_catalog.csv`)

All prices are INR approximate unless stated. Accessed 2026-11-07. Maker pages that were fetched: T-Motor MN3508 and MN4006 store pages. Everything else is from search-result summaries and should be re-checked before ordering.

### 2.1 Motors

| Part | Model | Mass (g) | Rating | Price | Source |
|---|---|---|---|---|---|
| Outrunner | T-Motor MN3508 KV380 | 82 (no cable), 103 (with) | 3-6S, 14 A max cont (180 s), 310 W, Ri 205 mOhm | Rs 5,893 to 7,334 (USD 69.90) | https://store.tmotor.com/goods-354-MN3508.html ; https://zbotic.in/product/t-motor-mn3508-kv380-brushless-motor-for-drone/ |
| Outrunner | **T-Motor MN4006 KV380** | 57 (text) / 68 (with cable) | 4-6S, 16 A peak (180 s), 380 W, Ri 194 mOhm, no continuous rating | UNVERIFIED (USD 149.90 maker page, maybe a pair) | https://store.tmotor.com/product/mn4006-kv380-motor-antigravity-type.html |
| Outrunner | SunnySky V3508 KV380 | 97 to 105 | 16 A/30 s, 400 W (reseller) | UNVERIFIED | https://stg.robu.in/product/sunny-sky-v3508-kv380-brushless-motors |
| Outrunner | generic 5010 360KV | 112 | ratings UNVERIFIED | Rs 1,509 to 1,819 | https://flyrobo.in/5010-360kv-high-torque-brushless-motor |
| Gimbal | iPower GM4108H-120T | 124 | 1.5 A load; 1200-1800 g cm | UNVERIFIED | https://shop.iflight.com/ipower-motor-gm4108h-120t-brushless-gimbal-motor-pro217 |

Sizing observations [CALC]: MN4006 Kt = 60/(2 pi KV) = 0.0251 N m/A, so its peak torque limit is about 0.40 N m; the MN3508 limit is 0.35 N m. For T_rotor = 0.80 N m the required reduction is at least 2.2:1 even at the current limit. At 2.5:1: Tm = 0.328 N m, I = 13.1 A, V required = n/KV + I Ri = 6000/380 + 13.1 x 0.194 = 18.3 V, which is above 4S (14.8 V) so 6S is needed. Copper loss 33 W is about 16 percent of shaft power, so continuous running will heat a 60 g motor; test runs should be short (2 to 3 min) until measured.

### 2.2 ESC

| Model | Mass (g) | Rating | Price | Source |
|---|---|---|---|---|
| Emax Bullet 30A | 3.9 | 2-4S only | UNVERIFIED | https://kitsguru.com/products/emax-d-shot-bullet-series-30a-2-4s-blheli_s-esc-3-9g-support-onshot42-multishot |
| T-Motor F 30A | 4.3 | 2-4S only | UNVERIFIED | https://www.getfpv.com/tiger-motor-f-30a-2-4s-esc-blheli-s-w-dshot.html |
| Racerstar RS30A V2 | 6.26 | 2-4S only | UNVERIFIED | https://rcmumbai.com/4x-racerstar-rs30a-v2-30a-blheli-s-esc-opto.html |
| Sunrise Cicada 30A | 9.1 | 2-4S only | Rs 3,500 per set of 4 | https://rcmumbai.com/sunrise-cicada-blheli-s-30a-2-4s-esc-set-of-4.html |

Gap: no 6S, 30 A, sub-15 g ESC with source was found. Open task: find a 6S 30-40 A ESC (budget 10 g, range 6 to 16 g).

### 2.3 Servos for the eccentric

| Model | Mass (g) | Torque | Price | Source |
|---|---|---|---|---|
| **Hitec HS-5085MG** | 21.9 | up to 8.5 kg cm at highest voltage per Hitec table summary (voltage mapping UNVERIFIED) | USD 48.99; robu.in listing exists | https://www.robotshop.com/products/hitec-hs-5085mg-219g-standard-voltage-metal-gear-digital-micro-servo |
| Emax ES3005HV | 43 | 8 / 10 / 11 kg cm at 6 / 7.4 / 8.4 V | UNVERIFIED | https://www.rotorama.com/product/emax-es3005hv |
| KST X12-508 | 20 | 6.2 kg cm (voltage UNVERIFIED) | UNVERIFIED | https://www.digitec.ch/en/s1/product/kst-x12-508-rc-servos-6610827 |
| Emax ES08MA II | 12 | 1.6 / 2.0 kg cm at 4.8 / 6 V | Rs 885 (IndiaMART) | https://servodatabase.com/servo/emax/es08ma |
| Hitec HS-5065MG | UNVERIFIED | about 2.2 kg cm at 6 V | USD 31.5 to 42.6 | https://alofthobbies.com/products/hitec-hs-5065mg-servo-2-2-kg-30-55-oz-in-11-sec |
| TowerPro MG90S | 13.4 | UNVERIFIED | Rs 229 | https://robocraze.com/products/mg90s-servo-motor |

Required torque (derived in section 4.7): about 6 kg cm (CG on axis), up to about 12 kg cm (CG 5 mm aft), before a safety factor of 2. Therefore only HS-5085MG with a 2:1 sector, or ES3005HV, plausibly works. Thrust vectoring needs only about +/-60 deg of eccentric rotation, so a 2:1 gear sector on a 120-deg-travel servo is acceptable.

### 2.4 Bearings

| Use | Part | Size (mm) | C (N) | C0 (N) | Mass (g) | Price | Source |
|---|---|---|---|---|---|---|---|
| Blade pivots (baseline) | SKF 623-2Z | 3 x 10 x 4 | 540 | 180 | 1.5 to 2 (reseller) | Rs 19 (generic) to 247 (NSK) | https://www.coolenbearings.com/skf/ball-bearings/deep-groove/623-2z |
| Blade pivots (light option) | MR85ZZ / MF85ZZ (flanged) | 5 x 8 x 2.5 | 218 (EZO) to 305 (NSK) | 91 to 131 | 0.3 to 1.0 | UNVERIFIED | https://www.oss.nsk.com/mf85zzmc3p6-apn.html |
| Eccentric ring / main tube | 688ZZ | 8 x 16 x 5 | 1250 to 1270 | UNVERIFIED | UNVERIFIED (est. 4) | Rs 77 each (pack of 10) | https://kramp.com/shop-us/en/p/deep-groove-ball-bearing-8x16x4mm-ina-fag--688 |
| Alternative | 683ZZ (3x7x3), 685ZZ (5x11x5) | | UNVERIFIED | | | 685ZZ Rs 37 | https://robocraze.com/products/radial-ball-bearing-685zz-for-3d-printer |

Warning: generic ZZ bearings carry grease that can fling out at 40 Hz oscillation and 700 g acceleration; specify greased 2RS or 2Z from a branded maker for the pivots and re-lube with a low-viscosity lithium or synthetic grease (type UNVERIFIED).

### 2.5 Materials and stock

| Material | Property (source) | Price |
|---|---|---|
| Pultruded CFRP tube 6 x 4 x 1000 | density 1.5 g/cc; 23.6 g/m [CALC]; E and strength UNVERIFIED (assumed E = 130 GPa) | Rs 417 to 999 (https://www.tntecomp.com/products/pultruded-carbon-fibre-tube-hollow-6mm-x-4mm-x-1000mm ; https://indianrobostore.com/product/6-x-4-x-1000-mm-carbon-fiber-tube-thickness-1mm) |
| CFRP sheet 2 mm / 3 mm | density about 1.6 g/cc (UNVERIFIED) | Rs 1,000 (2 mm sheet), Rs 2,500 (500x500x3 mm) (https://m.indiamart.com/carbonmatrix-composites/fiber-sheet.html) |
| ROHACELL 31 IG-F | 32 +/-7 kg/m3; comp. 0.4 MPa; G 13 MPa; shear strength 0.4 MPa | UNVERIFIED (https://media.easycomposites.eu/datasheets/Rohacell-IG-F-TDS.pdf) |
| ROHACELL 71 IG-F | 75 +/-15 kg/m3; comp. 1.5 MPa; G 29 MPa; shear 1.3 MPa | UNVERIFIED |
| Bambu PAHT-CF (PA-CF) | 1.06 g/cc; tensile E 3860 (XY) / 2180 (Z) MPa; sigma_u 92 / 47 MPa; flexural E 4230 MPa; flexural strength 125 MPa (dry) | UNVERIFIED (https://uwaterloo.ca/rapid-prototyping-centre/sites/default/files/uploads/documents/bambu_paht-cf_technical_data_sheet_v2.pdf) |
| Al 6061-T6 | 2.70 g/cc; Sy 270-276, UTS 310 MPa; fatigue about 95 MPa (cycles not stated) | UNVERIFIED (https://www.makeitfrom.com/compare/6061-T6-Aluminum/7075-T6-Aluminum) |
| Al 7075-T6 | 2.81 g/cc; Sy 503, UTS 572 MPa; Se' = 159 MPa at 5e8 cycles (AA data, "not for design") | UNVERIFIED (https://quickparts.com/wp-content/uploads/2024/05/Aluminum-7075.pdf) |
| PETG | about 1.27 g/cc typical (UNVERIFIED) | FDM print Rs 3-8/g typical, Rs 20/g one listing |
| PA12 SLS/MJF | not confirmed | Rs 32-40/cm3 (IamRapid), Rs 60-80/g (IndiaMART) (https://iamrapid.com/pricing/) |

---

## 3. Blade construction options (c = 70 mm, L = 250 mm, NACA 0015)

Geometry [CALC, numeric integration of the NACA 4-digit thickness equation]: section area = 0.1021 c^2 = 500 mm2; perimeter = 2.057 c = 144 mm; volume = 125 cm3; thickness at the 25 percent pivot = 10.4 mm; section centroid at 0.418 c from the LE (so the CG must be moved forward 10 mm to the pivot using LE ballast or a heavy spar).

| Option | Construction | Mass estimate (g) | Notes |
|---|---|---|---|
| O1 (baseline) | ROHACELL 31 IG-F core, 2 plies of 3K twill CFRP (cured 150 gsm/ply), 6/4 CFRP spar tube along the pivot axis, end fittings | **25.4** (low 17.1, high 33.9) | closed torsion box; GJ about 8 N m2 [CALC] |
| O2 | FDM/SLS PA-CF shell, 0.8 mm walls plus 15 percent ribs, 6/4 CFRP spar | 44.7 (PAHT-CF), 51.7 (PETG), 29.5 (foamed PLA at 0.6 g/cc, UNVERIFIED) | Too heavy unless foamed; thin printed walls are weak in Z. Good for prototypes and fit checks |
| O3 | Balsa ribs plus CFRP spar plus film covering | 16.7 | Open section: torsion GJ about the tube only (0.4 N m2). Not recommended [PAPER_0101] |
| Ref | Solid Al 6061 (as v14 CAD) | 338 | Four blades = 1.35 kg. Excluded |

Calculation basis for O1: core = V x 32 kg/m3 = 4.0 g; skin = perimeter x span x plies x gsm = 0.144 x 0.25 x 2 x 0.150 kg/m2 = 10.8 g; spar = 23.6 g/m x 0.28 m = 6.6 g; fittings (two plugs, crank) 3 g; resin and adhesive 1 g.

Stiffness [CALC]:
- Torsion, thin closed section (Bredt-Batho): GJ = 4 A^2 G / (s/t) with A = 500 mm2, s = 144 mm, t = 0.30 mm, G = 4 GPa (woven ply, UNVERIFIED) gives 8.4 N m2. A bare 6/4 tube: GJ = G (pi/32)(D^4 - d^4) = 0.41 N m2 (G = 4 GPa, UNVERIFIED).
- Bending, tube alone: EI = 130 GPa x 5.1e-11 m4 = 6.6 N m2. Skin shell (elliptic thin-wall estimate, E = 50 GPa): 45 N m2 flatwise, 303 N m2 chordwise. All E values are assumptions that must be checked by a three-point bending coupon.
- Reference from PAPER_0101: GJ was 0.25 N m2 for a NACA blade of 152 mm span and 0.004 N m2 for the 1 percent plate; our blade has about 2x the span, so we need about 8x the GJ for the same twist per unit load, and the box achieves it.

Recommended: O1 with a 1 ply unidirectional (UD) strip at +/-45 deg under the skin at the root for torsion, and LE tungsten or lead ballast tuned per blade to put the CG on the axis (mass allocation inside the 25 g).

---

## 4. First-pass structural calculations [CALC]

Inputs unless stated: R = 0.110 m, m_b = 20 g, Omega = 251.3 rad/s (2400 rpm), c = 0.070 m, L = 0.250 m, pitch amplitude theta1 = 40 deg = 0.698 rad, harmonic factor 1.3 on theta_ddot (four-bar asymmetry, assumption).

### 4.1 Centrifugal load

F_c = m Omega^2 R.

| m_b (g) | 2000 rpm | 2400 rpm | 3000 rpm |
|---|---|---|---|
| 15 | 72 N | 104 N | 163 N |
| 20 | 97 N | 139 N | 217 N |
| 25 | 121 N | 174 N | 271 N |
| 30 | 145 N | 208 N | 326 N |

Sensitivity: R = 100 mm gives 126 N, R = 130 mm gives 164 N (20 g, 2400 rpm). Acceleration at the blade is 708 g at 2400 rpm, 1107 g at 3000 rpm. Load per pivot bearing is F_c/2 = 70 N plus the rod share (below).

Aero check: q = 0.5 rho (Omega R)^2 = 459 Pa; peak blade normal force about q c L C_L (C_L = 1.5 assumed) = 12 N, so F_c/F_aero = 11.5 (consistent with the "about 20x" remark in PAPER_0101).

### 4.2 Blade spar bending (supported at both ends)

Uniform radial load w = F_c/L = 556 N/m. Simply supported (conservative: bearings do not give end fixity): M_max = w L^2/8 = 4.34 N m; deflection delta = 5 w L^4/(384 EI).

| Section | Z (m3) | sigma (MPa) | delta (mm) |
|---|---|---|---|
| Tube 6/4 only | 1.70e-8 | **255** | **4.3** (6 percent of chord) |
| Tube 8/6 only | 3.5e-8 | 126 | 1.6 |
| Tube 6/4 + CFRP skin shell (EI = 52 N m2) | n/a | skin shares load | **0.54** |

Interpretation: the bare tube is not acceptable (255 MPa on a tube of unverified strength; 4.3 mm bowing changes R locally by 4 percent). The skin-shell blade (O1) carries most of it. Span scaling at constant linear density: M_max = 2.78 N m at L = 200 mm, 3.36 at 220, 5.45 at 280 N m, so span is a strong lever (M proportional to L^2); recommend keeping L <= 240 mm unless the coupon test shows margin. Aero lateral load of 8 N adds only 0.25 N m.

Static safety factor target 2.0 on CFRP ultimate (at least 3 where strength is unverified). Fatigue: 40 Hz for tens of minutes is 1e5 cycles per 40 min; CFRP at 1e7+ cycles should be limited to about 30 percent of ultimate for first design (UNVERIFIED, test coupons).

### 4.3 Blade pitch dynamics and rod load

Blade inertia about the CG: I_cg = 0.9 m c^2/12 = 7.35e-6 kg m2 (factor 0.9 assumed for the foam-skin section; a measured bifilar value is needed). I_theta = I_cg + m e^2, where e is the CG offset from the pivot.

Inertial torque: T_in = I_theta theta1 Omega^2 x 1.3 = 7.85e-6 x 0.698 x 63,165 x 1.3 = 0.45 N m (alternating, +/-).
Centrifugal ("propeller") torque from CG offset: the radial force F_c acts at a tangential lever e cos(theta) (theta measured from the tangent), so M_prop = F_c e cos(theta), a nearly steady bias of 0.139 N m per mm of CG offset (not proportional to sin theta as in an earlier draft of this analysis; that was a mistake and is withdrawn).

| CG offset e | T_in (+/-) | Bias F_c e | Peak T (conservative sum) | F_rod at a = 25 mm | F_rod at a = 35 mm |
|---|---|---|---|---|---|
| 0 mm | 0.42 N m | 0 | 0.42 N m | **17 N** | 12 N |
| 2 mm | 0.43 | 0.28 | 0.70 | 28 N | 20 N |
| 5 mm | 0.45 | 0.70 | 1.15 | 46 N | 33 N |

A larger crank arm lowers rod load but raises the eccentricity needed (e_c = a sin 40 deg = 16 mm at 25 mm, 22.5 mm at 35 mm), and the eccentric ring/hub grows (mass). a = 25 to 30 mm is the compromise.

Design rod load: use **F_rod = 36 N (e = 5 mm case, a = 25 mm) as the design envelope** for rods, ring bearing and fatigue until blade CG tolerance is demonstrated; target e within +/-1 mm which brings it to about 20 N.

Rod buckling (Euler pin-ended, E = 130 GPa UNVERIFIED): P_cr = pi^2 E I / l^2. A 3 mm solid CFRP rod, l = 110 mm: 422 N (factor 11 on 36 N). A 2 mm rod, l = 110 mm: 83 N (factor 2.3, marginal; avoid). Rod ends must be rod-end bearings or small bearings, not bare holes (wear at 40 Hz).

### 4.4 Torsional twist (single-ended drive)

Twist at the far end for uniform torque and a crank at one end: phi = T L / (2 GJ).

| Case | Tube only (GJ = 0.41) | Skin box (GJ = 8.4) |
|---|---|---|
| Inertial torque 0.42 N m | **7.4 deg** | 0.36 deg |
| Steady bias, e = 5 mm (0.70 N m) | 12.2 deg | 0.60 deg |

At 40 deg total amplitude, a 0.4 deg twist costs about 1 percent of local pitch, whereas 7 to 12 deg is not acceptable. The skin box is mandatory, or crank both ends.

### 4.5 Pivot pins, bearing seats, bonds

Radial load per pivot bearing P_r = sqrt((F_c/2)^2 + (F_rod/2)^2) = 72 N (F_c = 139 N, F_rod = 36 N). Pin shear tau = P/A: 3 mm steel pin 10.2 MPa, 4 mm pin 5.7 MPa (negligible against about 200+ MPa for stainless 304 or 17-4PH, strengths UNVERIFIED). Pin bending with 3 mm overhang: 81 MPa (3 mm), 34 MPa (4 mm). Bearing stress on a 10 mm bore in a 3 mm CFRP plate: 2.4 MPa (CFRP bearing strength in plate is typically a few hundred MPa; UNVERIFIED) so seats need pad thickness, not strength. Spar-to-fitting bond: tau = T/(2 pi r^2 l) = 0.90 N m / (2 pi x 3e-3^2 x 8e-3) = 2.0 MPa for an 8 mm lap on the 6 mm tube; epoxy shear capacity is typically 15 to 25 MPa (UNVERIFIED), so SF about 8 even before a fatigue knockdown. Use a locating pin through the fitting as well.

### 4.6 Bearing life (ISO 281 basic rating life; SKF oscillation treatment)

L10 (million revolutions) = (C/P)^3 for ball bearings. The blade oscillates +/-45 deg at f = 40 Hz. For large amplitudes (gamma above about 15 deg) the SKF method treats it as continuous rotation at an equivalent speed: one cycle sweeps 4 x 45 = 180 deg of relative ring rotation = 0.5 rev, so n_eq = 40 x 0.5 x 60 = 1200 rpm. Note: ISO 281 does not cover this regime precisely; true oscillation life for a fixed load angle is usually shorter because the same raceway arc is loaded (take results as a ceiling).

| Bearing | C (N) | P = 72 N (2400 rpm, m = 20 g) | Worst case 3000 rpm, 25 g, P = 138 N |
|---|---|---|---|
| SKF 623-2Z | 540 | C/P = 7.5, L10 = 426 Mrev = **5,900 h** | C/P = 3.9, L10 = 60 Mrev = 661 h |
| MR85ZZ (EZO value) | 218 | C/P = 3.0, L10 = 28 Mrev = **390 h** | 3.9 Mrev = **43 h** |
| MR85ZZ (NSK value) | 305 | 4.3, 77 Mrev = 1,070 h | 10.7 Mrev = 119 h |
| 688 | 1270 | 17.7, 5,540 Mrev = 77,000 h | not needed |

Conclusion: 623-class pivots are fine for a competition build with a test campaign of tens of hours; MR85 is marginal and only for a lightweight variant at lower rpm. Mass penalty of 623 over MR85: 8 bearings x (1.5 to 0.5) = about 8 g.

Eccentric ring bearing (turns at 2400 rpm under the vector sum of rod forces, bounded at 2 F_rod = 72 N): 688 gives 38,000 h; 623 gives 2,900 h. Use 688 (or a 6800-series thin-section bearing; rating not found, UNVERIFIED).

Main end-frame bearings on the through-tube: loaded by thrust 12 N plus rotor weight 2 N plus unbalance 0.3 N; trivial. Choose by fit (e.g. 688 or 685), not by life.

### 4.7 Servo torque for the eccentric (bound)

The four rods impose a steady (0P) force on the eccentric bearing equal to about N/2 x F_amp x cos(phase) = 2 F_rod (1P parts cancel between four evenly spaced blades; 2P cancel too). Servo holding torque, worst-case bound: tau = 2 F_rod e_c.

| Case | F_rod | e_c | tau | with SF 2 |
|---|---|---|---|---|
| CG on axis | 18 N | 16 mm | 0.58 N m = **5.9 kg cm** | 11.7 kg cm |
| CG 5 mm aft | 36 N | 16 mm | 1.15 N m = 11.7 kg cm | 23.5 kg cm |

This is an upper bound (actual torque is the derivative of the phase-dependent work and depends on the true 4-bar dynamics); run the dynamic model in `tools/cyclo` to get the real number. Even so it excludes 2 kg cm servos.

### 4.8 Drive shaft and tube

Shaft torque T = P/Omega = 200/251.3 = 0.80 N m at 2400 rpm (0.64 at 3000 rpm). If a rotating shaft were used (S2), solid steel 4 mm: tau = 16 T/(pi d^3) = 64 MPa (191 MPa with a 3x start-up factor, too high); 5 mm: 33 MPa (98); 6 mm: 19 MPa (57). In S1 the belt torque goes through the end-frame hub (CFRP spider) and the through-tube sees no torque.

Through-tube (CFRP 10/8, EI = 37.7 N m2, 320 mm span, 160 g rotor mass, simply supported central-mass model): omega_n = sqrt(48 EI/(m L^3)) = 587 rad/s = **5,600 rpm** versus 2400 to 3000 rpm operating, a ratio 1.9 to 2.3. The Parsons rig resonated at about 800 rpm because of its cantilever mounting [FT 0401], so a measured modal test is mandatory; this model ignores bearing and frame compliance and will overpredict.

Frame: 12 N thrust at 150 mm cantilever: M = 1.8 N m; 20 x 4 mm CFRP section (two 2 mm plates bonded or a 4 mm plate): sigma = 6 M/(b h^2) = 34 MPa. The frame is stiffness-limited, not strength-limited.

### 4.9 Fatigue of the crank (Shigley Marin method)

Material Al 7075-T6: Sut = 572 MPa, Se' = 159 MPa (5e8 cycles, UNVERIFIED listing). Se = ka kb kc kd ke Se' with ka = 4.51 Sut^-0.265 = 0.838 (machined), kb = 0.9 (small rectangular section), kc = kd = 1, ke = 0.814 (99 percent reliability): **Se = 98 MPa**.

Crank root bending moment M = T x 1 (the whole pitch torque passes through the crank): alternating from T_in, mean from the CG bias. Stress concentration Kt = 2 (hole near root; Peterson chart values).

| Crank section | e = 0 mm | e = 5 mm |
|---|---|---|
| 8 x 2.5 mm | sa = 101 MPa, n_f = 0.97 (**fails**) | sa = 108, sm = 150, Goodman n = 0.73 (**fails**) |
| 10 x 4 mm | sa = 32, n = 3.1 | sa = 34, sm = 47, n = 2.35 |
| 12 x 4 mm | n = 3.7 | n = 2.8 |

Conclusion: **cranks need at least 10 x 4 mm in 7075-T6 (about 2.8 g each)** or steel; I earlier assumed 0.8 g cranks in the mass table, so crank mass is corrected in the budget below. Alternatively use the spar itself and a bonded CFRP crank plate (fatigue UNVERIFIED).

### 4.10 Safety factors adopted

| Item | Static SF | Fatigue |
|---|---|---|
| Aluminium parts | 1.5 on yield | Goodman n >= 1.5 at 99 percent reliability |
| CFRP (unverified strength) | 3.0 on ultimate | limit working stress to 30 percent of ultimate |
| Bearings | L10 >= 500 h at design load, C/P >= 6 where possible | |
| Bonded joints | 4 on shear | |
| Overspeed (blades, frame) | proof-spin at 1.2 x max rpm (2.0 x on centrifugal load, since F proportional to rpm^2) | |

---

## 5. Preliminary mass budget (about 400 g module, A2 without end plates)

| Item | Nominal (g) | Low | High | Basis |
|---|---|---|---|---|
| Blades x4 (O1) | 100 | 68 | 136 | 25.4 g each [CALC]; low/high from 17.1/33.9 g |
| Rotating end frames (2 sides) | 28 | 20 | 40 | CFRP spiders, 4 arms/side, Al hubs |
| Pivot bearings x8 (623) | 12 | 10 | 16 | 1.5 to 2 g each [WEB] |
| Cranks x4 (10x4 Al 7075), rods x4, rod ends, eccentric ring + 688 | 28 | 18 | 40 | cranks 11 g (4 x 2.8), rods and rod-end bearings 8 g, ring and bearing 9 g |
| Through-tube + main bearings + hardware | 14 | 10 | 22 | CFRP 10/8: 42 g/m x 0.3 m = 12.7 g (density 1.5) |
| Belt + two GT2 pulleys + tensioning | 14 | 10 | 22 | estimate, UNVERIFIED |
| Motor MN4006 KV380 | 68 | 57 | 80 | [WEB] |
| ESC 6S 30 A | 10 | 6 | 16 | estimate, UNVERIFIED |
| Servo HS-5085MG + 2:1 gear sector + horn | 26 | 16 | 48 | 21.9 g + gear [WEB]; high = ES3005HV (43 g) |
| Servo mount + eccentric collar | 8 | 5 | 12 | estimate |
| Frame (CFRP side plates, motor mount, standoffs) | 45 | 30 | 70 | estimate |
| Fasteners (M2/M3 steel and Ti) | 15 | 10 | 25 | estimate |
| Wiring, connectors | 10 | 6 | 14 | estimate |
| **Total** | **378** | **266** | **541** | |

Note: a first quick sum (349 g nominal) used 80 g for blades and 19 g for the linkage; after sizing the blade (25.4 g each) and crank (2.8 g each), the corrected nominal is **378 g**. Ranges are linear sums, so the true spread is narrower than low-to-high (root-sum-square of the item spreads is about +/-45 g, 1 sigma-ish, an assumption).

- With stationary end plates (A3): +45 g (35 to 60) gives **423 g nominal**, over 408 g for 10 N.
- T/W = T/(m g): at 12 N, 378 g gives 3.24; 541 g gives 2.26. At 10 N, 378 g gives 2.70; 408 g is exactly 2.50.
- Mass limit for T/W = 2.5: 408 g at 10 N, 489 g at 12 N.
- Excluded from budget (to confirm with organisers): battery (6S 1000 mAh LiPo is about 150 g (UNVERIFIED) so it cannot be on board), flight electronics, test stand. If the rules count the battery, the design cannot meet T/W 2.5 with this motor class.

Levers if over budget: O1 with 1 ply skin and 5/3 spar (saves 8 g per blade, 32 g total, torsion needs recheck); drop to 3 blades (-25 g); thinner frame; Ti or plastic fasteners; MR85 pivots (-8 g, life risk).

---

## 6. Materials and processes

### 6.1 Materials

| Use | Choice | Why | Caution |
|---|---|---|---|
| Blade skin | 3K twill CFRP prepreg or wet layup, 2 plies | closed torsion box | cure and mould; weight depends on resin content |
| Blade core | ROHACELL 31 IG-F | 32 kg/m3, CNC/hot-wire shaped | not locally available (UNVERIFIED); fallback: XPS or PVC foam (UNVERIFIED) |
| Spar | pultruded CFRP tube 6/4 | cheap in India | pultruded tubes crack under local clamping; E, strength unverified |
| Cranks, hubs, pulleys | Al 7075-T6 (CNC) | fatigue 159 MPa at 5e8 cycles (AA) | notch sensitive; anodise for wear |
| Frame, spiders | CFRP plate 2 to 3 mm, Al 6061 inserts | high specific stiffness | edge delamination; seal and drill carefully; CFRP dust hazard |
| Prototype parts, jigs | PETG / PAHT-CF printing | fit checks, balance fixtures, bearing seat prototypes | PAHT-CF Z-strength 47 MPa; moisture-sensitive |
| Pins | stainless 304 / 17-4PH shoulder screws | no dowels (PAPER_0401 failure) | strengths UNVERIFIED |

### 6.2 Manufacturing processes (student-accessible)

| Process | Used for | Tolerance (typical, UNVERIFIED unless noted) | Indicative India cost | Notes |
|---|---|---|---|---|
| CNC milling (VMC / hobby router) | Al cranks, hubs, pulleys, bearing carriers | +/-0.02 mm | Rs 800 to 2,500 per small part (estimate) | order 10 parts for spares |
| CNC router or waterjet of CFRP plate | spiders, frame plates | +/-0.1 to 0.2 mm | Rs 1,000 to 3,000 per sheet cut (estimate; quote needed) | waterjet avoids dust; ream bearing bores |
| Laser cutting | acrylic/foam templates, gaskets, shim stock | +/-0.1 mm | Rs 5 to 15 per cm cut (estimate) | do not laser CFRP (resin burn, toxic fumes) |
| Hot-wire foam cutting | blade cores | +/-0.3 mm | in-house wire (Rs 500) | template-guided; sand to profile |
| Wet-layup in 3D-printed or CNC mould | blade skins | +/-0.2 mm on profile | mould Rs 1,500 to 4,000 | vacuum bagging for 150 gsm/ply; cure 60 C |
| FDM printing (PETG / PAHT-CF) | prototypes, jigs, shrouds | +/-0.2 mm | Rs 3 to 8 per g typical; Rs 20/g on one listing | 0.1 mm hole undersize; ream |
| SLS / MJF PA12 | optional final hub, brackets | +/-0.3 mm | Rs 32-40 per cm3 (IamRapid) | porous; seal before bearing seats |
| Lathe / reaming | pin fits, spacer bushings | +/-0.01 mm | Rs 300 to 800 per part | |

Indicative prototype cost (India, INR), order-of-magnitude [estimate]: motor 6,000 to 7,500; ESC 900 to 3,500; servo 4,000 to 6,000 (import); bearings 1,500; CFRP tube and sheet 2,000 to 4,000; foam and prepreg 3,000 to 6,000; CNC parts 8,000 to 15,000; fasteners and misc 2,000; 3D printing 1,500 to 3,000; battery and charger 6,000 to 10,000 (if not owned). Total about Rs 35,000 to 60,000 for a first complete module plus one spare blade set. A full costed BOM follows once the design freezes.

---

## 7. Balancing and vibration

ISO 21940-11 permissible residual specific unbalance e_per = G x 1000 / Omega (micrometres, G in mm/s), U_per = m e_per.

| Grade | rpm | e_per (um) | U_per, total rotating mass 150 g (g mm) | per plane (g mm) | equivalent mass at R = 110 mm per plane |
|---|---|---|---|---|---|
| G6.3 | 2400 | 25.1 | 3.76 | 1.88 | 0.017 g |
| G6.3 | 3000 | 20.1 | 3.01 | 1.50 | 0.014 g |
| G2.5 | 2400 | 9.9 | 1.49 | 0.75 | 0.007 g |
| G2.5 | 3000 | 8.0 | 1.19 | 0.60 | 0.005 g |

Meaning: blade-to-blade mass differences must be trimmed to about 0.02 g (G6.3) at R = 110 mm. A 1 g mismatch makes 110 g mm of unbalance and a 6.9 N rotating force at 2400 rpm (58 percent of the 12 N thrust, which swamps a load cell). Practical plan: weigh and CG-balance each blade (knife-edge and balance mass at the LE), then dynamic balance the finished rotor on a two-plane rig (e.g. a bench with a phase-sensing accelerometer, trim with adhesive tungsten or lead putty at the end frames). Target G6.3 minimum, G2.5 desirable. PAPER_0401's rule: balance parts to 0.01 g; use shoulder screws, not dowels.

Vibration:
- Excitations: 1P (rotation) 40 Hz; blade passing 4P = 160 Hz; pitching harmonics at 40, 80, 120 Hz.
- Required: first rotor/frame natural frequency above 1.5 x 4P (240 Hz) or well below 0.5 x 1P (20 Hz) for the test stand; target stand resonance away from 33 to 50 Hz and 160 Hz (Parsons: resonance about 800 rpm cantilevered [FT 0401]).
- Isolate load cell mounting from motor torque reaction; use a stiff frame on a torsion-free test stand; Campbell diagram from a tap test before running above 1000 rpm.

---

## 8. Clearances, tolerances and fits

Per ISO 286-1 fundamental deviations/IT grades (IT5 4/5/6/8 um for 1-3/3-6/6-10/10-18 mm; IT6 6/8/9/11 um; IT7 10/12/15/18 um). Standard practice, not tested.

| Feature | Dimension | Fit | Limits | Notes |
|---|---|---|---|---|
| 3 mm pivot pin in bearing bore | 3 mm | h5 (inner ring light interference/transition, loads rotate with pin) | 0 / -0.004 mm | bearing bore tolerance for ABEC 1 miniature is about 0/-0.008 mm so fit is approximately 0 to +0.008 interference to clearance |
| 4 mm pin in rod eye | 4 mm | g6 on pin with H7 bore | pin -0.004/-0.012, bore +0.012/0 mm | clearance 4 to 24 um; use a bearing or bushing instead of bare hole |
| Bearing outer seat in Al | 10 mm (623) | H7 / transition with retaining compound | +0.015 / 0 | seal with anaerobic retainer for CFRP/plastic |
| Bearing seat 16 mm (688) | 16 mm | H7 | +0.018 / 0 | |
| MR85 seat | 8 mm | H7 | +0.015 / 0 | flange seat depth 0.6 mm |
| Seats in printed parts | print 0.1 to 0.15 mm undersize, ream | H7 target | | PETG creeps; use Al insert for bearing seats |
| Blade-to-end-frame axial gap | 0.3 to 0.5 mm | | | blade must not rub the end frame; set with 0.1 mm shims, wavy washer for preload |
| Blade tip to end plate gap (A3) | 1.0 +/-0.3 mm | | | aero (PAPER_0206) and mechanical |
| Rod length tolerance | l | +/-0.05 mm | | 0.2 mm length error shifts pitch by about 0.5 deg (rule: sin A = e_c/a, PAPER_0401 found wrong rods gave 0/+20 deg instead of +/-10); set by adjustable rod ends (M2 turnbuckle) |
| Pitch zero reference | | +/-0.3 deg | | dial indicator or encoder at one blade |
| Pivot-axis parallelism to rotor axis | over 250 mm | 0.05 mm | | machine both end frames in one set-up |
| Pivot orbit radius | R | +/-0.05 mm | | position by dowel-free reamed holes |
| Axial play of rotor | | 0.1 to 0.2 mm | | preload with wavy washer |

---

## 9. Safety and test guards

Energy of a released blade [CALC]: E = 0.5 m v^2 = 0.5 x 0.02 x 27.6^2 = 7.6 J at 2400 rpm, 12 J at 3000 rpm (about the energy of a hard tennis serve strike on a 20 g fragment moving at 28 to 35 m/s). Failure of an F_c = 139 N joint releases that energy within a millisecond.

1. Enclose the rotor with a containment shroud around the full circumference except the thrust opening: 3 mm polycarbonate (or 2 mm PC plus 5 mm slotted fibreglass-ribbed mesh) with stand-offs; no part of the person within the tangent plane of the rotor. Containment thickness needs a ballistic check; polycarbonate performance at this energy is UNVERIFIED, test with a spare blade.
2. Operate from behind a barrier or remotely; 5 m cable or wireless throttle with a hard emergency cut (switch plus ESC arming interlock).
3. Spin-up ramp over 30 s; limit rpm by firmware; proof-spin each rotor to 1.2 x design rpm in a pit/box before first thrust test.
4. Blade and fastener inspection before every session (cracks, bond lines, pivot play), with a log; limited life: retire blades after 5 h (tentative, until a fatigue test).
5. LiPo safety: LiPo bag and fire-safe charging, 6S cell check, fuse in the supply line.
6. Mount the module on a rigid stand with a tether on a load cell only after a balance check; do not hold by hand.
7. Dust and fumes: no dry sanding or laser cutting of CFRP without a respirator and extraction.
8. Hearing and eye protection during runs above 1500 rpm; label the keep-out zone.

---

## 10. Risks (ranked)

| Rank | Risk | Cause | Mitigation |
|---|---|---|---|
| 1 | **Mass overrun** (high-case 541 g > 408 g) | Blades 25 g each, cranks 2.8 g each, motor 68 g, frame 45 g, A3 end plates +45 g | Early weighing; mass model in CAD; 3-blade fallback; 1-ply skin; MR85 pivots; drop plates; confirm what the rules count (battery) |
| 2 | **Pitch mechanism load and fatigue**: rod/crank fatigue, bearing life, servo torque | Pitch torque 0.4-1.1 N m at 40 Hz; CG offset; 7075 crank at 8x2.5 fails (n = 0.7-0.97); servo needs 6-12 kg cm | CG on axis +/-1 mm, 10x4 cranks, 688 ring bearing, 2:1 servo sector, vibration/pitch encoder test before thrust runs |
| 3 | **Blade torsion/bending and tip centrifugal load** | Bare tube twists 7 deg; skin must be a closed box; spar stress 255 MPa without skin; 217 N at 3000 rpm | O1 closed box with coupon-verified E/G; span <= 240 mm; limit rpm to 2400 until tested |
| 4 | Drive train: motor thermal and 6S/ESC availability | 33 W copper loss in a 60 g motor; no 6S micro ESC found | Short runs; temperature probe; source 6S ESC; MN3508 as thermal back-up; fall back to 5010 360KV (112 g) for rig |
| 5 | Resonance and unbalance | Parsons: resonance at 800 rpm; G6.3 requires 0.02 g at R | Modal test; two-plane balancing; Campbell diagram |
| 6 | Supply chain: Rohacell, 6S ESC, HS-5085MG, T-Motor in India | Single-source, lead times | Order early; substitute list in CSV; Rs 5,893-7,334 listed for MN3508 with stock gaps |
| 7 | Bearing lubrication/wear at 40 Hz oscillation | Grease migration | branded 2RS, re-lube, replace at 20 h |
| 8 | Many numbers UNVERIFIED | CFRP tube E and strength, GT2 belt rating, 688 mass, 683 ratings, PETG density, servo torque table | Material coupon tests; datasheet requests; weigh parts on receipt |

---

## 11. Verification tests to schedule (mechanical)

1. Weigh every part on a 0.01 g scale; update the budget table weekly.
2. Three-point bend coupons of tube, skin, and foam-skin sandwich; torsion test of a 250 mm blade (E, G, GJ).
3. Bifilar/pendulum test for blade I_theta and CG location (pivot offset).
4. Pitch-vs-azimuth measurement vs the `tools/cyclo` model (PAPER_0401 test list).
5. Pull test of a blade at 1.5 x F_c (208 N) on a fixture; pivot bearing play check.
6. Servo torque measurement on a spin rig at 1000, 1500, 2000 rpm.
7. Modal tap test of frame; Campbell diagram.
8. Balance to G6.3 then G2.5; vibration spectra at 40/80/160 Hz.
9. Fatigue soak: 1 h at 2000 rpm with inspection, then 3000 rpm 15 min with sacrificial blades.

---

## 12. Open items for the team

- Confirm whether the battery and ESC count in the 408 g.
- Find a 6S micro ESC and its mass.
- Get the Hitec HS-5085MG torque table and T-Motor MN4006 continuous rating from the makers.
- Choose crank arm (25 vs 30 mm) once aerodynamic pitch amplitude (40 vs 45 deg, asymmetry) is frozen.
- Replace assumed values (E for CFRP tube 130 GPa, G of skin 4 GPa, I_cg factor 0.9, harmonic factor 1.3) with measured ones.
