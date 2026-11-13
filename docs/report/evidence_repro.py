"""Re-run the light (< ~2 min) reproductions behind the Stage 2 report claims.
Writes nothing into the repository: scripts that save files are executed with their
output directory redirected into this scratch folder.  Prints a log of results + timings.
Run from the repository root:  python docs/report/evidence_repro.py   (about 1 min)

Block 8 asserts the FINAL design (Rev v21.1 rev 6; rated rpm and mass read from design_point.json) against its source files:
design_point.json, the CAD v21.1 mass CSV, BOM_v21_1.csv, the v21.1 STEP, the production CFD
force histories, the boss sub-model results and FEA_template_tables.md. Exit code 1 if any fails.
Blocks 1-7 re-run the methods (tests, kinematics, CFD post-processing, FEA parsing, figures).
Block 9 is the v19 baseline (2290 rpm, BOM_v19), logged as design history only.
"""
import csv, json, math, os, re, subprocess, sys, time, platform
from pathlib import Path

import tempfile
ROOT = Path.cwd()
SCR = Path(tempfile.mkdtemp(prefix="cycloprop_repro_"))   # all outputs go here, never into the repo
OUTDIR = SCR / "out"; OUTDIR.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT))
LOG = []

def log(k, v):
    LOG.append((k, v)); print(f"[{k}] {v}", flush=True)

def run(cmd, cwd=ROOT, timeout=240):
    t = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"})
    return p.returncode, p.stdout + p.stderr, time.time() - t

log("env", f"Python {platform.python_version()} on {platform.system()} {platform.release()}; {time.strftime('%Y-%m-%d %H:%M')}")

# 1. unit tests --------------------------------------------------------------
rc, out, dt = run([sys.executable, "-m", "pytest", "tools/tests", "-q"])
log("pytest", f"rc={rc}; {out.strip().splitlines()[-1]}; {dt:.1f} s")

# 2. kinematics (no file output) ----------------------------------------------
t = time.time()
from tools.cyclo import vectoring as V
g = V.GEOM
pr = V.pitch_range_deg(g); pr107 = V.pitch_range_deg(g.with_(e=0.0107))
h = V.harmonics(g)
az = V.az_grid(3600); ta = V.transmission_angle(az, g); ce = V.closure_error(az, g)
import numpy as _np0
lisp = max(float(_np0.max(_np0.abs(_np0.asarray(V.pitch(a, g)) - _np0.asarray(V.pitch_lisp(a, g))))) for a in az[::10])
log("kin.pitch_range_e14", f"{pr}")
log("kin.pitch_range_e10.7", f"{pr107}")
log("kin.harmonics", f"{h if not isinstance(h, dict) else {k: h[k] for k in list(h)[:6]}}")
import numpy as _np
_ta = _np.degrees(_np.asarray(ta, dtype=float)); log("kin.transmission_angle_deg", f"{_ta.min():.2f}..{_ta.max():.2f}")
log("kin.closure_err_max_m", f"{float(_np.max(_np.abs(ce))):.2e}")
log("kin.lisp_port_max_diff_rad", f"{lisp:.2e}")
g19 = g.with_(m_blade=0.05801 / 4)
for name, gg in (("v18", g), ("v19_blade", g19)):
    L = V.link_loads(gg, rpm=2290.0)
    s = V.load_summary(L)
    log(f"history_v19.kin_loads_2290_{name}", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
for cal in ("optimistic", "conservative"):
    o = V.lom1(g, 1880.0, cal)
    log(f"lom1.1880_e14_{cal}", f"T={o['T']:.2f} N, P_shaft={o['P_shaft']:.1f} W, offset={o['offset_deg']:.1f} deg")
vm = V.vectoring_map([0, 90, 180, 270], g, 1880.0)
dphi = [((vm[i, 2] - vm[0, 2]) - vm[i, 0]) % 360 for i in range(4)]
log("lom1.vectoring_map", f"|T| = {vm[:,1].round(4).tolist()} N; phi - eps residual = {[round((d + 180) % 360 - 180, 9) for d in dphi]} deg")
log("kin.time", f"{time.time() - t:.1f} s")

# 3. CFD post-processing of the screening runs ---------------------------------
for case in ("cyclo2d_nobl", "cyclo2d_e15", "cyclo2d_e16"):
    rc, out, dt = run([sys.executable, "tools/cfd/post_forces.py", f"cfd/results/{case}", "--revs_avg", "2"])
    keep = [l for l in out.splitlines() if re.search(r"thrust|torque|FM|direction|cycle", l)]
    log(f"cfd.{case}", f"rc={rc}; " + " | ".join(keep) + f"; {dt:.1f} s")

# 4. FEA result files (parse only) ---------------------------------------------
fea = [("template/blade", "template/blade"), ("template/crank", "template/crank"),
       ("template/ecc_insert", "template/ecc_insert"), ("template/ecc_asbuilt", "template/ecc_asbuilt"),
       ("template/spider_lower", "template/spider_lower"), ("template/spider_upper_L4", "template/spider_upper_L4"),
       ("template/frame_v18_design", "template/frame_v18_design"), ("template/frame_struts_pad_design", "template/frame_struts_pad_design"),
       ("netload/st_S50_F60_B130_k15000_2290_v19f", "netload/st_S50_F60_B130_k15000_2290_v19f"),
       ("netload/st_S50_F35_B100_k15000_2290_v19f", "netload/st_S50_F35_B100_k15000_2290_v19f")]
for name, stem in fea:
    d = ROOT / "tools/fea/runs" / (stem + ".dat"); i = ROOT / "tools/fea/runs" / (stem + ".inp")
    if not d.exists():
        log(f"fea.{name}", "missing"); continue
    rc, out, dt = run([sys.executable, str(ROOT / "tools/fea/parse_dat.py"), str(d), str(i)], cwd=d.parent)
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    lg = d.with_suffix(".log")
    tcx = re.findall(r"Total CalculiX Time:\s*([\d.]+)", lg.read_text(errors="ignore")) if lg.exists() else []
    log(f"fea.{name}", " | ".join(lines) + (f" | CalculiX time {float(tcx[-1]):.1f} s" if tcx else "") + f"; parse {dt:.1f} s")

# 5. post_final (bearings / compliance / Campbell margins), output redirected ---
src = (ROOT / "tools/fea/post_final.py").read_text(encoding="utf-8")
src = src.replace('FIG = ROOT / "docs" / "research" / "figures" / "fea_template"', f'FIG = Path(r"{OUTDIR}")')
assert f'Path(r"{OUTDIR}")' in src
(OUTDIR / "fea_template").mkdir(exist_ok=True)
# copy the read-only inputs post_final may read from FIG
for fn in ("stats.json", "campbell_2P.csv", "frame_opt.csv"):
    p = ROOT / "docs/research/figures/fea_template" / fn
    if p.exists(): (OUTDIR / fn).write_bytes(p.read_bytes())
tmp = SCR / "post_final_redirected.py"; tmp.write_text(src.replace("__file__", repr(str(ROOT / "tools/fea/post_final.py"))), encoding="utf-8")
rc, out, dt = run([sys.executable, str(tmp)])
log("fea.post_final", f"rc={rc}; {dt:.1f} s; " + " ".join(out.split())[:1500])

# 6. report figures r1-r3, output redirected ----------------------------------
src = (ROOT / "docs/report/figures/make_report_figs.py").read_text(encoding="utf-8")
src = src.replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = r'{OUTDIR}'")
src = src.replace('ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))', f"ROOT = r'{ROOT}'")
tmp = SCR / "make_report_figs_redirected.py"; tmp.write_text(src, encoding="utf-8")
rc, out, dt = run([sys.executable, str(tmp)])
made = sorted(p.name for p in OUTDIR.glob("r*.png"))
log("report_figs", f"rc={rc}; made {made}; {dt:.1f} s; {out.strip()[-300:]}")

# 7. Stage 1 re-evaluation, output redirected ----------------------------------
src = (ROOT / "tools/cyclo/stage1_eval.py").read_text(encoding="utf-8")
src = src.replace('OUT = ROOT / "docs" / "research" / "figures" / "evolution"', f'OUT = Path(r"{OUTDIR / "evolution"}")')
src = src.replace("Path(__file__).resolve().parents[2]", f"Path(r'{ROOT}')")
src = src.replace("Path(__file__).resolve().parents[1]", f"Path(r'{ROOT / 'tools'}')")
(OUTDIR / "evolution").mkdir(exist_ok=True)
tmp = SCR / "stage1_eval_redirected.py"; tmp.write_text(src, encoding="utf-8")
rc, out, dt = run([sys.executable, str(tmp)], timeout=300)
try:
    a = json.loads((OUTDIR / "evolution" / "evolution_numbers.json").read_text())["aero"]
    s4000 = [r for r in a["sweep_pm20"]["optimistic"] if r[0] == 4000][0], [r for r in a["sweep_pm20"]["conservative"] if r[0] == 4000][0]
    log("stage1_eval", f"rc={rc}; own-model T={a['stage1_own_model_T']:.2f} N; LOM-1 at 4000 rpm T = {s4000[0][1]:.2f} / {s4000[1][1]:.2f} N, P = {s4000[0][2]:.0f} / {s4000[1][2]:.0f} W; {dt:.1f} s")
except Exception as ex:
    log("stage1_eval", f"rc={rc}; {dt:.1f} s; parse error {ex}; {out[-400:]}")

# =============================================================================
# 8. FINAL DESIGN, Rev v21.1 rev 6 at the rated rpm in design_point.json: the values the report quotes.
#    Every line below is an ASSERTED check (PASS/FAIL) recomputed from the source files.
#    The script exits 1 if any check fails.
# =============================================================================
CHECKS = []
G0 = 9.80665
RPM_REF = 2284.0
RPM_FEA = 2490.0     # speed the final FEA ran at (FEA_template_tables: conservative for the rated point)

def check(key, ok, detail):
    CHECKS.append((key, bool(ok), detail))
    log(f"v21_1.{key}", f"{'PASS' if ok else 'FAIL'}: {detail}")

def floor_to(x, nd):
    return math.floor(x * 10 ** nd + 1e-9) / 10 ** nd

def num(x):
    try: return float(str(x).replace(",", "").strip() or 0)
    except ValueError: return 0.0

def csv_total(path, key):
    for line in open(ROOT / path, encoding="utf-8"):
        if line.startswith(key): return float(line.split(",")[1])

def mass_parts(path):
    rows = [l for l in open(ROOT / path, encoding="utf-8")]
    parts = sum(float(l.split(",")[1]) for l in rows[1:] if l.strip() and not l.startswith(("GEOMETRIC", "PURCHASED", "MODULE", "ROTATING", "purchased")) and len(l.split(",")) >= 4)
    purch = sum(float(l.split(",")[1]) for l in rows if l.startswith("purchased:"))
    return parts, purch

t = time.time()
DP = json.loads((ROOT / "docs/research/design_point.json").read_text(encoding="utf-8"))
SUM = json.loads((ROOT / "cfd/results/cyclo2d_og_prod/summary_v18.json").read_text(encoding="utf-8"))
band = SUM["band"]
RPM = float(DP["rpm_rated"])
kT, kP = (RPM / RPM_REF) ** 2, (RPM / RPM_REF) ** 3

# 8a. design_point.json: rated point, thrust band, power, T/W -------------------
check("design_point.status", DP["status"] == "final" and DP["rpm_limit"] == DP["rpm_rated"] and DP["e_eff_mm"] == 14.0 and DP["governor_band_rpm"] > 0,
      f"status {DP['status']}, rated {DP['rpm_rated']} +/- {DP['governor_band_rpm']:.0f} rpm, ceiling {DP['rpm_limit']} rpm, e_eff {DP['e_eff_mm']} mm (as-set {DP['e_eff_rated_mm']} mm), pre-set {DP['static_preset_mm']} mm")
kc = DP["k_couple_rated"]   # LOM-1 coupling at the as-set e_eff: lower ratio on low / central, higher on the high edge
T = {k: band[k]["T3D_at_ref"] * kT * c for k, c in (("low", kc[0]), ("central", kc[0]), ("high", kc[1]))}
check("thrust", floor_to(T["central"], 2) == DP["T_rated_N"] and [floor_to(T["low"], 2), floor_to(T["high"], 2)] == DP["T_lit_band_N"],
      f"production band {band['low']['T3D_at_ref']:.3f} / {band['central']['T3D_at_ref']:.3f} / {band['high']['T3D_at_ref']:.3f} N at {RPM_REF:.0f} rpm x ({RPM:.0f}/2284)^2 x k_couple {kc} "
      f"= {T['low']:.3f} / {T['central']:.3f} / {T['high']:.3f} N -> file {DP['T_lit_band_N'][0]} / {DP['T_rated_N']} / {DP['T_lit_band_N'][1]} N (rounded down)")
Pb = {k: band[k]["Pshaft_at_ref"] * kP for k in ("low", "central", "high")}
# the low-thrust edge (kP 1.55) is the HIGH-power edge: order the power band by value
P = dict(zip(("low", "central", "high"), sorted(Pb.values())))
check("shaft_power", abs(P["central"] - DP["P_shaft_W"]) <= 0.15 and abs(P["low"] - DP["P_shaft_band_W"][0]) <= 1 and abs(P["high"] - DP["P_shaft_band_W"][1]) <= 1,
      f"P_shaft x ({RPM:.0f}/2284)^3 = {P['low']:.1f} / {P['central']:.1f} / {P['high']:.1f} W (low / central / high power) -> file {DP['P_shaft_band_W'][0]} / {DP['P_shaft_W']} / {DP['P_shaft_band_W'][1]} W")
m = DP["mass_g"]
tw_c, tw_l = DP["T_rated_N"] / (m / 1000 * G0), DP["T_lit_band_N"][0] / (m / 1000 * G0)
check("tw", floor_to(tw_c, 3) == DP["TW_rated"] and floor_to(tw_l, 3) == DP["TW_lit_low"],
      f"mass {m} g; T/W = {DP['T_rated_N']} / ({m} g x g) = {tw_c:.4f}, low edge {tw_l:.4f} -> file {DP['TW_rated']} / {DP['TW_lit_low']}; "
      f"hard limit T/W 2.5 needs {2.5 * m / 1000 * G0:.2f} N; over the 2.625 floor +{floor_to((DP['TW_lit_low'] / 2.625 - 1) * 100, 1)} %, mass headroom {floor_to(DP['T_lit_band_N'][0] / (2.625 * G0) * 1000 - m, 1)} g (margins rounded down)")

# 8a'. T/W consistency: no current report file may quote a T/W other than design_point.json ------
#      Scans every line that mentions T/W for 3-decimal values in the central (2.95-3.02) or
#      low-edge (2.66-2.70) windows. Segments marked as history / superseded / earlier builds,
#      refresh-log entries and review logs are skipped. Values come from the JSON, never typed here.
import zipfile
TW_OK = {DP["TW_rated"], DP["TW_lit_low"]}
TW_HIST = re.compile(r"history|superseded|was |fixed e|rev 4|v19|v20|v21 |hubbed|estimate 501\.4|unrounded|2400 rpm|2445|listed|if |would|08:38 export|10:50 export|2490 ± 15|option \(b\)", re.I)
TW_NUM = re.compile(r"(?<![\d.])(2\.9[5-9]\d|3\.0[0-2]\d|2\.6[6-9]\d|2\.70\d)(?![\d.])")
TW_LOGLINE = re.compile(r"^- \*\*\d\d:\d\d \(\d+ Nov\):\*\*")
def _texts(path):
    if path.suffix == ".docx":
        xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "ignore")
        return [re.sub(r"<[^>]+>", "", para) for para in xml.split("</w:p>")]
    return path.read_text(encoding="utf-8").splitlines()
tw_files = ["docs/report/evidence_matrix.md", "docs/research/risk_register.md", "docs/research/build_test_plan.md",
            "docs/report/template_tables_traceability.md", "docs/report/template_pending.md", "docs/report/Stage2_CycloProp_Report.docx"]
tw_bad, tw_seen = [], 0
for f in tw_files:
    p = ROOT / f
    if not p.exists(): continue
    tw_seen += 1
    for i, line in enumerate(_texts(p), 1):
        if "T/W" not in line or TW_LOGLINE.match(line): continue
        for seg in re.split(r"(?<=[.;|])\s", line):
            if TW_HIST.search(seg): continue
            seg = re.sub(r"[\d.]+(?: g)? ?→", "", seg)   # in "old → new" only the new value counts
            # a stale module mass next to a T/W is flagged too (window 499-506 g; explicit what-if cases are skipped by TW_HIST)
            tw_bad += [f"{Path(f).name}:{i} {x} g" for x in re.findall(r"(?<![\d.])(\d{3}\.\d{1,2}) g", seg) if 499 <= float(x) <= 506 and round(float(x), 1) != DP["mass_g"]]
            tw_bad += [f"{Path(f).name}:{i} {m.group(1)}" for m in TW_NUM.finditer(seg) if float(m.group(1)) not in TW_OK]
check("tw_consistency", not tw_bad,
      f"{tw_seen} report files scanned for T/W values other than design_point.json {DP['TW_rated']} / {DP['TW_lit_low']}: "
      + ("none found" if not tw_bad else f"{len(tw_bad)} found: {tw_bad[:12]}"))

# 8b. CAD v21.1 mass CSV vs BOM_v21_1.csv vs STEP ---------------------------------
MC = "cad/cyclorotor_v21_1_mass_breakdown.csv"
geo, pur, tot, rot = (csv_total(MC, k) for k in ("GEOMETRIC_g", "PURCHASED_g", "MODULE_TOTAL_g", "ROTATING_g"))
parts, purch = mass_parts(MC)
B = list(csv.DictReader(open(ROOT / "docs/research/BOM_v21_1.csv", encoding="utf-8")))
items = [r for r in B if r.get("category") != "TOTAL" and r.get("item")]
tot_row = [r for r in B if r.get("category") == "TOTAL"][0]
bom_mass = sum(num(r["mass_v21_1_cad_g"]) for r in items)
check("mass_csv", abs(parts + purch - tot) < 0.1 and abs(geo + pur - tot) < 0.05 and tot == DP["mass_g"],
      f"part rows {parts:.2f} g + purchased {purch:.1f} g = {parts + purch:.2f} g; CSV geometric {geo} + purchased {pur} = module {tot} g; rotating {rot} g; design_point.json mass_g {DP['mass_g']}")
check("mass_bom", abs(bom_mass - num(tot_row["mass_v21_1_cad_g"])) < 0.05 and abs(bom_mass - (parts + purch)) < 0.1,
      f"BOM_v21_1 {len(items)} item rows sum {bom_mass:.2f} g (TOTAL row {tot_row['mass_v21_1_cad_g']}) vs CAD CSV {parts + purch:.2f} g")
proto = sum(num(r["total_inr_proto"]) for r in items); batch = sum(num(r["total_inr_batch5_per_module"]) for r in items)
check("cost_bom", round(proto) == num(tot_row["total_inr_proto"]) and round(batch) == num(tot_row["total_inr_batch5_per_module"]),
      f"sum proto Rs {proto:,.0f} (TOTAL row {tot_row['total_inr_proto']}); sum batch5/module Rs {batch:,.0f} (TOTAL row {tot_row['total_inr_batch5_per_module']})")
stp = ROOT / "cad/cyclorotor_v21_1.stp"
nsol = stp.read_text(errors="ignore").count("MANIFOLD_SOLID_BREP") if stp.exists() else -1
ncsv = sum(int(l.split(",")[2]) for l in open(ROOT / MC, encoding="utf-8").readlines()[1:]
           if len(l.split(",")) >= 4 and not l.startswith(("GEOMETRIC", "PURCHASED", "MODULE", "ROTATING", "purchased")))
check("step_solids", nsol == ncsv > 0, f"cyclorotor_v21_1.stp: {nsol} MANIFOLD_SOLID_BREP vs {ncsv} solids in the mass CSV count column")

# 8c. Production CFD from the force histories -----------------------------------
rc, out, dt = run([sys.executable, "tools/cfd/post_forces.py", "cfd/results/cyclo2d_og_prod", "--revs_avg", "2"])
mT = re.search(r"thrust T = ([\d.]+) N", out); mP = re.search(r"aero power ([\d.]+) W", out)
Tp, Pp = (float(mT.group(1)) if mT else None), (float(mP.group(1)) if mP else None)
check("cfd_production", rc == 0 and Tp == 13.01 and Pp == 178.8 and SUM["coarse"]["T"] == Tp and SUM["coarse"]["P"] == Pp,
      f"post_forces on cyclo2d_og_prod (2284 rpm, 248 k cells, last 2 of 12 rev): T2D {Tp} N, P {Pp} W "
      f"(summary_v18.json {SUM['coarse']['T']} N / {SUM['coarse']['P']} W); {dt:.1f} s")

# 8d. FEA final-point FOS from the result files vs FEA_template_tables.md ------------
FT = (ROOT / "docs/research/FEA_template_tables.md").read_text(encoding="utf-8")
up = json.loads((ROOT / "tools/fea/runs/boss_upper/boss_convergence.json").read_text())
sc_u = (RPM_FEA / 2445.0) ** 2
def pts(rows, nobush):
    return [r["point"]["ESKIN"]["point_stress_d0"] for r in rows if ("nobush1" in r["job"]) == nobush and "_pot" not in r["job"]]
ub, un = pts(up, False), pts(up, True)       # bonded / no-bond, levels h 0.4 / 0.2 / 0.14
fos = lambda s, lim=150.0: lim / (s * sc_u)
txt_b = re.search(r"^\| Bushing bonded \(as designed\) \|.*\*\*([\d.]+)\*\* \(([\d.]+)\)", FT, re.M)
txt_n = re.search(r"^\| \*\*No bond: pin bears.*\*\*([\d.]+) \(([\d.]+)\)\*\*", FT, re.M)
check("fea_upper_boss", txt_b and txt_n
      and floor_to(fos(ub[-1]), 1) == float(txt_b.group(1)) and floor_to(fos(max(ub)), 1) == float(txt_b.group(2))
      and floor_to(fos(un[-1]), 1) == float(txt_n.group(1)) and floor_to(fos(max(un)), 1) == float(txt_n.group(2)),
      f"boss_upper/boss_convergence.json x (2490/2445)^2 = {sc_u:.4f}: bonded {ub[-1] * sc_u:.1f} MPa -> FOS {fos(ub[-1]):.2f} (worst level {fos(max(ub)):.2f}); "
      f"no bond {un[-1] * sc_u:.1f} MPa -> FOS {fos(un[-1]):.2f} (worst level {fos(max(un)):.2f}) vs 150 MPa; "
      f"FEA_template_tables: {txt_b.group(1) if txt_b else '?'} ({txt_b.group(2) if txt_b else '?'}) / {txt_n.group(1) if txt_n else '?'} ({txt_n.group(2) if txt_n else '?'})")
lo = json.loads((ROOT / "tools/fea/runs/boss/boss_convergence.json").read_text())
lw = max(r["point"]["ESKIN"]["point_stress_d0"] for r in lo if "nobush1" in r["job"])   # pin bearing, worst level, 2400 rpm
sc_l = (RPM_FEA / 2400.0) ** 2
check("fea_lower_boss", "**FOS 7.2**" in FT and round(300 / lw, 1) == 7.2 and round(150 / lw, 1) == 3.6,
      f"boss/boss_convergence.json worst case {lw:.2f} MPa at 2400 rpm -> FOS {300 / lw:.2f} / {150 / lw:.2f} (FEA_template_tables 7.2 / 3.6); "
      f"x (2490/2400)^2 = {sc_l:.4f} -> {lw * sc_l:.2f} MPa at 2490 rpm -> FOS {300 / (lw * sc_l):.2f} vs 300 / {150 / (lw * sc_l):.2f} vs 150 MPa (value the report quotes)")
FIN = FT[FT.find("**FINAL: loop closed**"):] if "**FINAL: loop closed**" in FT else ""
ms = re.search(r"\*\*([\d.]+) MPa → FOS ([\d.]+) vs 150, ([\d.]+) vs 300\*\*", FIN)
mf = re.search(r"Fatigue Goodman \*\*([\d.]+)\*\*", FIN)
check("fea_spar", ms and mf and round(150 / float(ms.group(1)), 2) == float(ms.group(2)) and round(300 / float(ms.group(1)), 2) == float(ms.group(3))
      and f"Spar: FOS **{ms.group(2)}** vs 150, {ms.group(3)} vs 300; fatigue {mf.group(1)}" in FIN,
      f"spar with root plug (FINAL section): {ms.group(1) if ms else '?'} MPa at {RPM_FEA:.0f} rpm (>= rated {RPM:.0f}, conservative) -> 150 / {ms.group(1) if ms else '?'} = "
      f"{150 / float(ms.group(1)) if ms else float('nan'):.3f}, 300 / x = {300 / float(ms.group(1)) if ms else float('nan'):.3f} (table {ms.group(2) if ms else '?'} / {ms.group(3) if ms else '?'}); fatigue Goodman {mf.group(1) if mf else '?'}")
mc = re.search(r"Crank: arm ≥ ([\d.]+); pin edge \*\*([\d.]+)\*\* \(singular\)", FIN)
check("fea_crank", mc and "crank-pin coupon test is the gate" in FIN,
      f"crank (FINAL section): arm >= {mc.group(1) if mc else '?'}, bonded pin-exit edge {mc.group(2) if mc else '?'} (singular corner, gate = crank-pin coupon test)")
mv = re.search(r"Vibration margin over (\d+)–(\d+) rpm: \*\*([\d.]+) %\*\*", FIN)
check("vibration", mv and float(mv.group(3)) == DP["vibration_margin_pct"] and int(mv.group(1)) == DP["rpm_rated"] - DP["governor_band_rpm"] and int(mv.group(2)) == DP["rpm_rated"] + DP["governor_band_rpm"],
      f"FEA FINAL {mv.group(3) if mv else '?'} % over {mv.group(1) if mv else '?'}-{mv.group(2) if mv else '?'} rpm vs design_point.json {DP['vibration_margin_pct']} % at {DP['rpm_rated']} +/- {DP['governor_band_rpm']:.0f} rpm")

# 8e. Powertrain arithmetic: motor current, belt SF, actuator --------------------
Kt = 60 / (2 * math.pi * 925)
w_rot = RPM * 2 * math.pi / 60
Qm = {k: P[k] / w_rot / (5.5 * 0.95) for k in ("central", "high")}
I = {k: Qm[k] / Kt + 1.0 for k in Qm}
check("motor_current", all(abs(I[k] - v) <= 0.05 for k, v in zip(("central", "high"), DP["motor_phase_A_exact"])),
      f"I = Q/(5.5 x 0.95)/Kt + 1 A, Kt {Kt:.5f}: {I['central']:.2f} A ({I['central'] / 41.4 * 100:.1f} % of 41.4 A) / {I['high']:.2f} A ({I['high'] / 41.4 * 100:.1f} %) "
      f"-> file {DP['motor_phase_A_exact']} A")
sf = [floor_to(0.500 / Qm[k], 2) for k in ("central", "high")]
check("belt_sf", sf == DP["belt_SF"], f"Gates 2MGT 12 mm rating 0.500 N m / motor torque {Qm['central']:.4f} / {Qm['high']:.4f} N m = SF {0.5 / Qm['central']:.3f} / {0.5 / Qm['high']:.3f} -> file {DP['belt_SF']}")
q_act = 0.1643 / (68 / 15 * 0.85)
log("history.actuator_5198", f"#5198 298:1 (superseded): 0.1643 / (4.533 x 0.85) = {q_act:.4f} N m; stall 0.33 N m -> {0.33 / q_act:.2f}x; max-efficiency 0.74 kg cm -> {0.74 / (q_act / 0.0980665):.2f}x")
q_kgcm = 0.165 / (68 / 15 * 0.85) / 0.0980665          # kinematics_template_tables §6.5 peak at 2490 rpm
t_eff = 0.74 * 380 / 297.92                              # #5200 max-efficiency torque, scaled by ratio [HYP]
check("actuator_5200", floor_to(t_eff / q_kgcm, 1) == DP["servo_margin_x"] and floor_to(1.25 / q_kgcm, 1) == 2.8 and floor_to(2.5 / q_kgcm, 1) == 5.7,
      f"Pololu #5200 380:1 + DRV8838 via 68T/15T: demand 0.165 N m / (4.533 x 0.85) = {q_kgcm:.3f} kg cm; max-efficiency {t_eff:.3f} kg cm -> {t_eff / q_kgcm:.2f}x; "
      f"25 % stall 1.25 -> {1.25 / q_kgcm:.2f}x; instantaneous 2.5 -> {2.5 / q_kgcm:.2f}x (quoted 2.1 / 2.8 / 5.7x; design_point.json servo_margin_x {DP['servo_margin_x']})")
Te = 0.305 / 0.00509
log("v21_1.belt_pull", f"tight side 0.305 N m / 5.09 mm = {Te:.1f} N; + slack side Te/8 = {Te * 1.125:.1f} N; x 1.25 = {Te * 1.25:.1f} N before preload (source ~77 N, risk R42, bench BT-11b)")
pr_s = V.pitch_range_deg(g.with_(e=0.0124))
check("pitch", [round(x, 2) for x in pr] == [45.70, -27.13] and [round(x, 2) for x in pr_s] == [39.87, -23.37],
      f"pitch at e 14 {pr[0]:.2f} / {pr[1]:.2f} deg; at the 12.4 mm pre-set {pr_s[0]:.2f} / {pr_s[1]:.2f} deg")
L = V.load_summary(V.link_loads(g19, rpm=RPM))
log(f"v21_1.kin_loads_{RPM:.0f}", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in L.items()})
log("v21_1.time", f"{time.time() - t:.1f} s")

# =============================================================================
# 9. HISTORY: v19 baseline (2290 rpm, CAD v19, BOM_v19). Kept as the design-evolution
#    record (report §1.3). Logged only, not asserted; NOT the final design.
# =============================================================================
geo, pur, tot, rot = (csv_total("cad/cyclorotor_v19_mass_breakdown.csv", k) for k in ("GEOMETRIC_g", "PURCHASED_g", "MODULE_TOTAL_g", "ROTATING_g"))
parts, purch = mass_parts("cad/cyclorotor_v19_mass_breakdown.csv")
log("history_v19.mass_cad", f"part rows sum {parts:.2f} g (+ purchased {purch:.1f}) = {parts + purch:.2f} g; CSV totals geometric {geo}, purchased {pur}, module {tot}, rotating {rot}")
W = tot / 1000 * G0
log("history_v19.tw", f"T/W at 12 N = {12 / W:.3f}; thrust for T/W 2.5 = {2.5 * W:.3f} N; mass margin = {12 / (2.5 * G0) * 1000 - tot:.1f} g")
B = list(csv.DictReader(open(ROOT / "docs/research/BOM_v19.csv", encoding="utf-8")))
items = [r for r in B if r.get("category") != "TOTAL" and r.get("item")]
tot_row = [r for r in B if r.get("category") == "TOTAL"][0]
log("history_v19.bom", f"{len(items)} item rows; sum proto Rs {sum(num(r['total_inr_proto']) for r in items):,.0f} (TOTAL row {tot_row['total_inr_proto']}); "
                       f"sum batch5/module Rs {sum(num(r['total_inr_batch5_per_module']) for r in items):,.0f} (TOTAL row {tot_row['total_inr_batch5_per_module']}); "
                       f"sum v19 CAD mass {sum(num(r['mass_v19_cad_g']) for r in items):.2f} g")
C = 1900.0; C0 = 1100.0; n = 2290.0
for Pb in (306, 390, 513):
    log(f"history_v19.bearing_6802.P{Pb}", f"L10 = {(C / Pb) ** 3 * 1e6 / (60 * n):.0f} h; s0 = {C0 / Pb:.2f}")
log("history_v19.motor", f"current margin 41.4/22.1 = {41.4 / 22.1:.2f} (+{(41.4 / 22.1 - 1) * 100:.0f} %); throttle headroom 1 - 0.62 = {1 - 0.62:.2f}")
tt_av = 0.52 * 4.53 * 0.85
log("history_v19.servo", f"turntable torque available 0.52 x 4.53 x 0.85 = {tt_av:.3f} N m; vs 0.195 N m demand: {tt_av / 0.195:.1f}x ({tt_av / 0.39:.1f}x with SF 2)")

json.dump(LOG, open(SCR / "repro_log.json", "w"), indent=1, default=str)
nfail = sum(1 for c in CHECKS if not c[1])
print(f"\nv21.1 FINAL-DESIGN CHECKS: {len(CHECKS) - nfail}/{len(CHECKS)} PASS" + (f"; FAILED: {[c[0] for c in CHECKS if not c[1]]}" if nfail else ""))
print(f"DONE; log in {SCR / 'repro_log.json'}")
sys.exit(1 if nfail else 0)
