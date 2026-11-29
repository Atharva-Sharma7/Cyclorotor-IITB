"""Joint optimisation of the v21.1 design point (rpm x shaft/bearing option x mass levers x slot e_eff).

Inputs, all read from files:
  mass        newest cad/cyclorotor_v<N>_mass_breakdown.csv (v21: 477.4 g) via margin_study.read_mass
  thrust/power margin_study.read_anchor(): production 2D CFD band when final, else the screening B0 anchor
  windows     tools/fea/runs/netload/window_v21.json (drivetrain-select, tools/fea/window_v21.py): stationary mode
              images per shaft option for bearing supports 7.5 / 15 / 30 N/um and rigid, 1900-2600 rpm in 50 rpm
              steps; re-tracked exactly as window_v21.windows() does; frame 188.3 Hz included.  Margin = worst
              distance of any image from 1P/2P/4P (and frame from 2P/4P) over the 7.5-30 N/um bracket, linearly
              interpolated between the 50 rpm grid points.
  compliance  same JSON: fold_at_2400.c_total (rods, sprung 15 N/um + frame 0.008 mm/N), shaft_vm35 (MPa at the
              35 N net load), R_brg (N per bearing at 35 N)
  delta mass  handover/drivetrain-select.md "CAD v21.1 changes" options table (shaft + bearings + cartridge vs v21);
              +2.5 g upper hub for every 20 mm shaft (same section: "C21_HUB_RO_UP 11.5 -> 13.5, ~ +2.5 g")
  bearings    component_selection.md sec. 5.5: SKF 61804-2RS1 C 4.03 kN, C0 2.32 kN; 6802 C 1.9, C0 1.1
  levers      M2 upper plate 0.3/14/0.3 -3.6 g (FEA_template_tables.md); M4 lighter actuator -6 g (low end of
              -6...-9, bom-manufacturing.md M4); e_eff 15 via LOM-1 (vectoring.lom1) with the x2.9 CFD power
              correction used in margin_study.py
Run: python tools/cyclo/optimise_v21_1.py [--final]
Out: docs/research/figures/summary/optimise_v21_1.json, s6_v21_1_window.png, and (with the chosen point)
     docs/research/design_point.json via margin_study.write_design_point.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cyclo import margin_study as ms  # noqa: E402
from cyclo import vectoring as v  # noqa: E402
from cyclo import coupled_thrust as ct  # noqa: E402

ROOT = ms.ROOT
WIN = ROOT / "tools/fea/runs/netload/window_v21.json"
RPMS = list(range(1900, 2601, 50))
F_FRAME = 188.3
# support bracket 7.5-15 N/um: drivetrain-select.md "v21.1 update: justified support-stiffness bracket" (bearing Hertz
# stiffness 43-77 N/um in series with the frame 12.5 / 11.8 N/um -> ~10 N/um nominal; 30 N/um and rigid not physical)
KS = ("7500.0", "15000.0")
K_INFO = "30000.0"     # reported only
HUB20 = 2.5
# delta mass vs v21 (g), drivetrain-select.md "CAD v21.1 changes" options table; bearing data component_selection.md 5.5
OPTIONS = {
    "v21":             dict(label="15 x 11.5, 6802, span 50 (v21)", dm=0.0, D=15, d=11.5, span=50, brg="6802"),
    "s15x13":          dict(label="15 x 13, 6802, span 50", dm=-15.1, D=15, d=13, span=50, brg="6802"),
    "s15x12_5":        dict(label="15 x 12.5, 6802, span 50", dm=-9.8, D=15, d=12.5, span=50, brg="6802"),
    "v21_span70":      dict(label="15 x 11.5, 6802, span 70", dm=11.1, D=15, d=11.5, span=70, brg="6802"),
    "s17x14":          dict(label="17 x 14, 61803, span 50", dm=0.1, D=17, d=14, span=50, brg="61803"),
    "s17x14_span70":   dict(label="17 x 14, 61803, span 70", dm=11.2, D=17, d=14, span=70, brg="61803"),
    "s20x18":          dict(label="20 x 18, 61804, span 50", dm=14.4 + HUB20, D=20, d=18, span=50, brg="61804"),
    "s20x18_span70":   dict(label="20 x 18, 61804, span 70", dm=24.7 + HUB20, D=20, d=18, span=70, brg="61804"),
    "s20x18_span90":   dict(label="20 x 18, 61804, span 90", dm=35.1 + HUB20, D=20, d=18, span=90, brg="61804"),
    "s20x17":          dict(label="20 x 17, 61804, span 50", dm=28.7 + HUB20, D=20, d=17, span=50, brg="61804"),
    "s20x17_span70":   dict(label="20 x 17, 61804, span 70", dm=40.0 + HUB20, D=20, d=17, span=70, brg="61804"),
    "s20x17_5_span70": dict(label="20 x 17.5, 61804, span 70", dm=32.5 + HUB20, D=20, d=17.5, span=70, brg="61804"),
    "s20x17_5_span90": dict(label="20 x 17.5, 61804, span 90", dm=43.3 + HUB20, D=20, d=17.5, span=90, brg="61804"),
}
BRG = {"6802": (1.90, 1.10), "61803": (1.68, 1.02), "61804": (4.03, 2.32)}   # C, C0 kN (component_selection.md 5.5)
# mass levers with FOS kept: drivetrain-select.md "Other mass levers with FOS >= 2" and "M4 actuator option"
LEV = {
    "M2":    dict(dm=-3.6, text="upper plate 0.3/14/0.3 + pad (plate 14.6 mm, z-stack +8.6 mm)"),
    "M4":    dict(dm=-6.7, text="Pololu #5198 298:1 gearmotor + encoder with DRV8838 #2990 replaces XL330-M288-T"),
    "PIN4":  dict(dm=-1.6, text="eccentric pin 5 -> 4 mm (insert bore 4 mm)"),
    "ROD15": dict(dm=-2.6, text="rods 2 -> 1.5 mm wall (eye bosses kept)"),
    "STRUT": dict(dm=-1.2, text="frame struts 5 x 3 -> 4.5 x 2.5 (compliance +0.001 mm/N)"),
}
import itertools  # noqa: E402
LEVERS = {"none": ()}
for _n in range(1, len(LEV) + 1):
    for _c in itertools.combinations(LEV, _n):
        LEVERS["+".join(_c)] = _c
# vectoring actuator (revision 5, external review): Pololu #5200 380:1 HPCB 6 V with 12 CPR encoder, design basis = its
# maximum-efficiency torque, 0.74 kg cm (#5198 298:1 specs page, https://www.pololu.com/product/5198/specs) x 380/297.92
# (same motor; #5200 page gives no max-efficiency point [HYP]) = 0.944 kg cm.  Pololu calls stall torque theoretical.
# final-geometry FEA at 2490 rpm, no rpm^2 scaling (FEA_template_tables.md 'Final-geometry checks at 2490 rpm',
# tools/fea/final_checks_v21_1.py, runs/final_v21_1/*.json; drivetrain-select 13 Nov). Used for the chosen geometry
# in place of the scaled v19/v20 values; the crank uses the singular pin-exit edge (1.63), not the arm (>= 4.2).
FINAL_FEA = {"Blade spar (vs 150 MPa screen)": (2.02, 2490.0),
             "Crank 7075 (Goodman)": (1.63, 2490.0),
             "Crank pin Ø4 (Goodman)": (2.95, 2490.0)}
# as-built Campbell (CAD v21.1 rev 6, rotating mass 216.4 g with the spar root plugs; drivetrain-select 13 Nov,
# FEA_template_tables.md 'Final-geometry checks'): worst margin over rated +/- 25 rpm and supports 7.5-30 N/um, in %.
# The 7.5 N/um forward whirl drops 92.5 -> 92.0 Hz, so 2P at 2515 rpm is 9.8 %.  Used in --as-built mode in place of
# window_v21.json (which predates the plugs); only the rated speeds it lists are searched.
# rpm: (worst margin %, governor band +/- rpm).  Options offered by drivetrain-select: (a) 2480 +/- 25 rpm, 10.2 %;
# (b) 2490 with the governor held to +/- 15 rpm (top 2505), 10.2 %.  2490 +/- 25 (9.8 %) fails the 10 % rule.
# Coordinator decision 13 Nov: keep the +/- 25 rpm governor band (a tighter band is a control claim that cannot be
# verified without hardware), so 2490 (9.8 %) fails and the rated speed drops to 2480 rpm (10.2 % soft-support 2P,
# 11.4 % frame 4P, top of band 2505 rpm).
AS_BUILT_CAMPBELL = {2490: (9.8, 25.0), 2480: (10.2, 25.0)}
ASB = {"on": False}
# spar with the root plug (rev 6): span-governed 65.9 MPa -> FOS 2.28 vs 150 (root 74 -> 45 MPa); drivetrain-select 13 Nov
SPAR_PLUG_FOS = (2.28, 2490.0)
KGCM = 0.0980665
POLOLU_MAXEFF = 0.74 * 380 / 297.92 * KGCM          # N m at the gearmotor output (#5200, design basis)
POLOLU_STALL = 5.0 * KGCM                            # N m, #5200 theoretical stall (reference only)
XL330_TT, POLOLU_TT = 2.0, POLOLU_MAXEFF * (68 / 15) * 0.85     # N m at the turntable
BOSS_UP_SUB = (55.31, 2445.0)   # upper-spider boss, no-bond (pin bears on skins) worst case: skin point stress d0 at the
#   coarsest (highest) mesh level, MPa, at 81.2 N / 2445 rpm (FEA_template_tables.md 'Upper-spider boss, refined sub-model';
#   tools/fea/runs/boss_upper/boss_convergence.json, boss_h0.4_nopot_nobush1); linear model, load ~ rpm^2
BOSS_SUB = (3.6, 123.6)    # lower-spider boss worst-case FOS vs 150 MPa at 123.6 N per boss (boss_submodel.py, drivetrain-select.md)
OFFICIAL = dict(T=10.0, TW=2.5)
# drive packages: component_selection.md §3b (A, B) and §3c (C), drivetrain-select 13 Nov.  dm vs the v21 drive (V2812,
# 72T/16T 4.5:1, 9 mm 2MGT, BLITZ E55).  Mass ranges are taken at their heavy end (never in our favour).
DRIVES = {
    "C": dict(label="V2812 KV925 + E55 + 12 mm Gates 2MGT belt, 16T/88T 5.5:1", ratio=5.5, KV=925.0, Kt=60 / (2 * math.pi * 925), I0=1.0,
              Ri=0.060, burst=41.4, esc=55.0, belt=0.500, dm=1.9 + 2.8,
              src="§3c: 88T PA-CF 10.1 g vs 72T 8.3 g + belt 130T (+1.9 g); 9 mm -> 12 mm belt +2.8 g (belt +0.8, 16T +0.4, "
                  "88T face 11->14 mm +1.6); belt rating at the motor pulley = Gates LP&P p.17 16T/6 mm 2.07 lb-in @ 12 000 / "
                  "1.88 @ 14 000 rpm, interpolated at 13 695 rpm (2490 x 5.5) = 1.909 lb-in = 0.2157 N m, x 2.32 (12 mm width "
                  "factor) x 1.00 (130T length) = 0.500 N m (drivetrain-select 13 Nov gave 0.507 at 13 450 rpm)"),
    "A": dict(label="V2812 KV925 + BLITZ E80 + 9 mm belt, 4.5:1", ratio=4.5, KV=925.0, Kt=60 / (2 * math.pi * 925), I0=1.0,
              Ri=0.060, burst=41.4, esc=80.0, belt=0.425, dm=8.8, src="§3a/§3b: E80 +3.8 (9.5 g) to +8.8 g (14.5 g)"),
    "B": dict(label="V3115 900KV + BLITZ E80 + 12 mm belt, 4.5:1", ratio=4.5, KV=900.0, Kt=0.01061, I0=1.4, Ri=0.0427,
              burst=64.4, esc=80.0, belt=0.425 * 12 / 9, dm=32.6 + 8.8 + 4.0,
              src="§3b: motor +32.6, E80 +3.8..8.8, belt +2..4 g; 12 mm rating = 9 mm x 12/9 [HYP, Gates table not read]"),
}


def set_drive(k):
    d = DRIVES[k]
    ms.RATIO, ms.KV, ms.KT, ms.I0, ms.RI, ms.BURST_A, ms.BELT_NM = d["ratio"], d["KV"], d["Kt"], d["I0"], d["Ri"], d["burst"], d["belt"]
    return d


# ------------------------------------------------------------------ vibration windows (as tools/fea/window_v21.py)
def _margin(rpm, imgs):
    P1 = rpm / 60.0
    m = 9.9
    for fs, _ in imgs:
        for h in (1, 2, 4):
            m = min(m, abs(fs - h * P1) / (h * P1))
    for h in (2, 4):
        m = min(m, abs(F_FRAME - h * P1) / (h * P1))
    return m


def _retrack(res):
    new = {}
    for k, rows in res["imgs"].items():
        rows = dict((int(r), vv) for r, vv in rows)
        fr = {}
        for rpm, im in rows.items():
            Om = rpm / 60.0
            fr[rpm] = sorted((fs - Om) if kd == "F" else ((fs + Om) if kd == "B" else fs) for fs, kd in im)
        tracks = [[f] for f in fr[RPMS[0]]]
        for rpm in RPMS[1:]:
            avail = list(fr[rpm])
            for tr in tracks:
                j = int(np.argmin([abs(a - tr[-1]) for a in avail])) if avail else None
                tr.append(avail.pop(j) if j is not None else np.nan)
        Om = np.array(RPMS) / 60.0
        out = {rpm: [] for rpm in RPMS}
        for tr in tracks:
            tr = np.array(tr, float)
            ok = np.isfinite(tr)
            slope = np.polyfit(Om[ok], tr[ok], 1)[0] if ok.sum() > 2 else 0.0
            kd = "F" if slope < -0.5 else ("B" if slope > 0.5 else "0")
            for i, rpm in enumerate(RPMS):
                if np.isfinite(tr[i]):
                    f = tr[i]
                    out[rpm].append((float(f + Om[i] if kd == "F" else (abs(f - Om[i]) if kd == "B" else f)), kd))
        new[k] = out
    return new


def windows():
    d = json.loads(WIN.read_text())
    out = {}
    for name, res in d.items():
        if name not in OPTIONS:
            continue
        tr = _retrack(res)
        wm = [min(_margin(r, tr[k][r]) for k in KS) for r in RPMS]
        rig = [_margin(r, tr[K_INFO][r]) for r in RPMS]
        f = res["fold_at_2400"]
        out[name] = dict(OPTIONS[name], margin=wm, margin_rigid=rig, c_total=f["c_total"], vm35=f["shaft_vm35"],
                         R35=f["R_brg"], fea_fold=f["fold"], fea_fold125=f["fold125"], fea_eset=f["e_set"])
    return out


RPM_SEARCH = list(range(2300, 2400, 10)) + list(range(2400, 2481, 5)) + list(range(2490, 2561, 10))
GOV = 25.0   # rpm: the margin must hold over rated +/- the speed-governor band, not at one point


def vib(o, rpm):
    band = np.linspace(rpm - GOV, rpm + GOV, 11)
    return (float(np.interp(band, RPMS, o["margin"]).min()), float(np.interp(band, RPMS, o["margin_rigid"]).min()))


# ------------------------------------------------------------------ slot setting e_eff 15 (LOM-1 + LOAD-1 deltas)
def e_effects(e_mm):
    if abs(e_mm - 14.0) < 1e-9:
        return None
    g0 = v.GEOM
    g = g0.with_(e=e_mm * 1e-3)
    T, P = [], []
    for c in v.CALIBRATIONS:
        a, b = v.lom1(g0, 2290, c), v.lom1(g, 2290, c)
        T.append(b["T"] / a["T"] - 1); P.append(b["P_shaft"] / a["P_shaft"] - 1)
    s0 = v.load_summary(v.link_loads(g0, 2290, v.pitching_assembly(g0, balanced=True), aero=False))
    s1 = v.load_summary(v.link_loads(g, 2290, v.pitching_assembly(g, balanced=True), aero=False))
    u0 = v.load_summary(v.link_loads(g0, 2290, v.pitching_assembly(g0), x_cp=0.15 * g0.c))
    u1 = v.load_summary(v.link_loads(g, 2290, v.pitching_assembly(g), x_cp=0.15 * g.c))
    m = v.schedule_metrics(g)
    return dict(T_gain=(min(T), max(T)), P_pen_lom=float(np.mean(P)),
                k_mean=s1["F_pin_mean"] / s0["F_pin_mean"], k_peak=s1["F_pin_max"] / s0["F_pin_max"],
                k_rod=abs(u1["T_rod_min"]) / abs(u0["T_rod_min"]),
                k_tau=max(s1["tau_absmax"], u1["tau_absmax"]) / max(s0["tau_absmax"], u0["tau_absmax"]),
                top=m["top"], bot=m["bot"], mean=m["mean"], mu=(m["mu_min"], m["mu_max"]))


# ------------------------------------------------------------------ one candidate
def evaluate(o, oname, rpm, mass_g, e_eff=14.0, rod=None, esc_A=ms.ESC_A, crank_t=4.5, lever="none"):
    """margin_study.evaluate (all its rows), then the shaft-dependent rows replaced by the option's FEA values."""
    r = ms.evaluate(f"{oname} | {rpm} rpm | e {e_eff:g} | {lever}", rpm, 115.08, mass_g, spar_cut=True, rod=rod,
                    shaft_di=11.5, crank_t=crank_t, esc_A=esc_A)
    e = r["extra"]
    s = (rpm / 2290) ** 2
    rodd = rod or dict(k_mean=1.0, k_peak=1.0)
    E, F = ms.fpin_curve()
    levs = LEVERS[lever]
    c = o["c_total"] + (0.001 if "STRUT" in levs else 0.0)
    k = rodd["k_mean"]
    e_set = e_eff - c * k * np.interp(e_eff, E, F) * s
    # offset-speed coupling (coupled_thrust.py): the slot is machined to 0.1 mm, so the as-set pre-set gives
    # e_eff(rpm) slightly off the target; thrust follows the LOM-1 ratio at the actual e_eff over the target e.
    e_cad = round(float(e_set), 1)
    k_lo, k_hi = ct.k_rel(rpm, e_cad, c * k, e_eff)
    for key, kk in (("T_c", k_lo), ("T_lo", k_lo), ("T_k080", k_lo), ("T_hi", k_hi), ("T_k100", k_hi)):
        e[key] = e[key] * kk
    W_ = mass_g / 1000 * ms.G0
    thr_rows = {"Thrust, best estimate": e["T_c"], "Thrust, low end of band": e["T_lo"],
                # T/W from the thrust as reported (rounded down to 0.01 N), so T / (m g) reproduces the printed value
                "T/W, best estimate": math.floor(e["T_c"] * 100) / 100 / W_,
                "T/W, low end of band": math.floor(e["T_lo"] * 100) / 100 / W_}
    e.update(k_couple=(k_lo, k_hi), e_set_cad=e_cad, e_eff_actual=ct.e_eff(rpm, e_cad, c * k))
    f_nom, f_soft = ms.fold(e_set, c, k, E, F), ms.fold(e_set, 1.25 * c, k, E, F)
    if o.get("fea_fold125"):          # the FEA fold at +25 % compliance (window_v21.json) when lower: never in our favour
        f_soft = min(f_soft, float(o["fea_fold125"]))
    Fp, Fd = e["F_peak"], 60 * rodd["k_peak"] * s
    sig = lambda F_: o["vm35"] * F_ / 35.0
    C, C0 = BRG[o["brg"]]
    rr = o["R35"] / (117 + 6.0 * 35)                     # span effect on the reaction (FEA, same 35 N net load)
    Pp, Pd = (117 + 6.0 * Fp) * rr, (117 + 6.0 * Fd + 36) * rr
    vm, vr = vib(o, rpm)
    if ASB["on"] and oname == "s20x17_5_span70" and int(rpm) in AS_BUILT_CAMPBELL:
        vm = AS_BUILT_CAMPBELL[int(rpm)][0] / 100.0
    new = {
        "Fold speed vs 1.10 × rated": f_nom,
        "Fold speed, +25 % compliance, vs 1.10 × rated": f_soft,
        "6802 L10 at the peak load": (C * 1000 / Pp) ** 3 * 1e6 / (60 * rpm),
        "6802 s0 at the design load": C0 * 1000 / Pd,
        "Shaft at peak load (vs 150 screen)": 150 / sig(Fp),
        "Shaft at peak load (vs 240 UD fatigue est.)": 240 / sig(Fp),
        "Shaft at 60 N-class design load (vs 240)": 240 / sig(Fd),
        "Vectoring actuator margin": (POLOLU_TT if "M4" in levs else XL330_TT) / e["tau_tt"],
    }
    scale = {"Eccentric pin Ø5": (4 / 5) ** 3 if "PIN4" in levs else 1.0,
             "Rods, Euler buckling": (1.5 / 2) ** 3 if "ROD15" in levs else 1.0}
    rows = []
    for x in r["rows"]:
        if x["item"].startswith("Campbell") or x["item"].startswith("Lower-spider boss"):
            continue
        x = dict(x)
        if x["item"] in thr_rows:
            x["value"] = float(thr_rows[x["item"]])
        if x["item"] in FINAL_FEA and oname == "s20x17_5_span70":
            fos, n0 = FINAL_FEA[x["item"]]
            if ASB["on"] and x["item"].startswith("Blade spar"):
                fos, n0 = SPAR_PLUG_FOS
            x["value"] = fos * (n0 / rpm) ** 2            # stresses ~ rpm^2 (loads are inertial + aero)
        if x["item"] in new:
            x["value"] = float(new[x["item"]])
        if x["item"] in scale:
            x["value"] *= scale[x["item"]]
            if scale[x["item"]] != 1.0:
                x["item"] = x["item"].replace("Ø5", "Ø4").replace("Rods,", "Rods 1.5 mm wall,")
        x["item"] = x["item"].replace("6802", f"Main bearing {o['brg']}")
        rows.append(x)
    j = next(i for i, x in enumerate(rows) if x["item"].startswith("ESC current")) + 1
    rows[j:j] = [
        dict(group="Drive", item="Motor current at the high power edge vs 80 % of 41.4 A (10-s rating)", value=e["I_hi"],
             unit="A", limit=0.8 * ms.BURST_A, kind="max"),
        dict(group="Drive", item=f"ESC current at the high power edge vs 70 % of {esc_A:g} A", value=e["I_hi"],
             unit="A", limit=0.7 * esc_A, kind="max"),
        dict(group="Drive", item="Belt SF at the high power edge", value=ms.BELT_NM / e["Tm_hi"],
             unit="", limit=1.4, kind="min")]
    for x in rows:
        if x["item"].startswith("Belt SF (9 mm"):
            x["item"] = "Belt SF, central"
        if x["item"].startswith("Motor phase current vs 0.6"):
            x["item"] = f"Motor current, central, vs 0.6 × {ms.BURST_A:g} A (10-s rating)"
            x["limit"] = 0.6 * ms.BURST_A
        if x["item"].startswith("Motor current at the high power edge"):
            x["item"] = f"Motor current at the high power edge vs 0.8 × {ms.BURST_A:g} A (10-s rating)"
    rows.insert(16, dict(group="Rotor", item="Vibration margin, 1P/2P/4P/frame, supports 7.5–15 N/µm, rated ± 25 rpm", value=vm * 100,
                         unit="%", limit=10.0, kind="min"))
    i = next(j for j, x in enumerate(rows) if x["item"].startswith("Upper-spider"))
    rows[i] = dict(group="Composite FOS", item="Upper-spider boss, sub-model worst case (no bond, vs 150)",
                   value=150.0 / (BOSS_UP_SUB[0] * (rpm / BOSS_UP_SUB[1]) ** 2), unit="", limit=2.0, kind="min")
    rows.insert(i, dict(group="Composite FOS", item="Lower-spider boss, sub-model worst case (no bond, vs 150)",
                        value=BOSS_SUB[0] * BOSS_SUB[1] / e["boss_lo"], unit="", limit=2.0, kind="min"))
    rows.append(dict(group="Composite FOS", item="Frame struts, Euler SF", value=2.25 if "STRUT" in levs else 3.3,
                     unit="", limit=2.0, kind="min"))
    for x in rows:
        x["margin_pct"] = (x["value"] / x["limit"] - 1) * 100 if x["kind"] == "min" else (1 - x["value"] / x["limit"]) * 100
        x["met"] = bool(x["margin_pct"] >= -1e-9)
    e.update(e_set=float(e_set), fold=f_nom, fold_soft=f_soft, vib=vm, vib_rigid=vr, c_total=c, shaft=o["label"],
             e_eff=e_eff, lever=lever, option=oname)
    r.update(rows=rows, extra=e, option=oname, lever=lever, e_eff=e_eff)
    return r


def score(r):
    """Feasibility tiers. hard = vibration >= 10 %, fold(+25 %) >= 1.1 x rated, every official limit >= 5 %;
    full = every study target met (thrust low end >= 13 N included)."""
    e = r["extra"]
    W = r["mass"] / 1000 * ms.G0
    rows = {x["item"]: x for x in r["rows"]}
    vib_ok = rows["Vibration margin, 1P/2P/4P/frame, supports 7.5–15 N/µm, rated ± 25 rpm"]["met"]
    fold_ok = rows["Fold speed, +25 % compliance, vs 1.10 × rated"]["met"]
    official_ok = e["T_lo"] >= 1.05 * OFFICIAL["T"] and e["T_lo"] / W >= 1.05 * OFFICIAL["TW"]   # low end of the literature band
    fails = [x["item"] for x in r["rows"] if not x["met"]]
    # production anchor: low-edge thrust >= 12.5 N (coordinator, 13 Nov); screening: >= 13 N.  Drive rows (motor, ESC,
    # belt) are listed but not ranked: no candidate inside a vibration window meets them on the v21 drive, so the drive
    # is re-sized for the chosen point (drivetrain-select) instead of the point being moved off the window
    t_min = 12.5 if ms.ANCHOR["kind"] == "production" else 13.0
    drive = [f for f in fails if any(x["item"] == f and x["group"] == "Drive" for x in r["rows"])]
    return dict(hard=vib_ok and fold_ok and official_ok, T13=e["T_lo"] >= t_min, fails=fails, drive_fails=drive,
                TW_lo=e["T_lo"] / W, TW_c=e["T_c"] / W, TW_cons=e["T_k080"] / W)


def write_dp(best, M, dS, W, final):
    """design_point.json from the chosen candidate (margin_study.write_design_point, then the v21.1 fields)."""
    o = W[best["option"]]
    e = best["extra"]
    deltas = dict(dS)
    deltas[f"shaft/bearing option {o['label']} (drivetrain-select.md v21.1 options table, incl. hub)"] = o["dm"]
    for L in LEVERS[best["lever"]]:
        deltas[f"{L} {LEV[L]['text']}"] = LEV[L]["dm"]
    dp = ms.write_design_point(best, M, deltas, final)
    # controller limit: the lower of fold(+25 %)/1.1 and the top of the safe window that contains rated (- 25 rpm band)
    top = best["rpm"]
    if ASB["on"]:
        top = best["rpm"]                                 # the governor ceiling is the rated speed (band in governor_band_rpm)
    else:
        while top + 10 <= RPMS[-1] and vib(o, top + 10)[0] >= 0.10:
            top += 10
    fold_lim = int(math.floor(e["fold_soft"] / 1.1 / 10) * 10)
    lim = min(fold_lim, top)
    sec = "design_margin_study.md"
    dp.update({
        "generated_by": "tools/cyclo/optimise_v21_1.py" + (" --final" if final else ""),
        "design_point": best["name"],
        "rpm_limit": lim,
        "shaft": o["label"].split(",")[0] + " CFRP",
        "main_bearings": {"61804": "SKF 61804-2RS1 (20 x 32 x 7)", "6802": "6802-2RS", "61803": "61803"}[o["brg"]],
        "bearing_span_mm": o["span"],
        "e_eff_mm": best["e_eff"],
        "static_preset_mm": round(e["e_set"], 1),
        "mass_levers": best["lever"],
        "vibration_margin_pct": math.floor(e["vib"] * 1000) / 10,
        "vibration_margin_30Nperum_pct": math.floor(e["vib_rigid"] * 1000) / 10,
        "fold_soft_rpm": int(math.floor(e["fold_soft"])),
        "P_shaft_band_W": [math.floor(e["P_band"][0]), math.ceil(e["P_band"][1])],
        "rotor_torque_Nm": [round(e["P"] / (best["rpm"] * math.pi / 30), 3), round(e["P_hiedge"] / (best["rpm"] * math.pi / 30), 3)],
        "motor_phase_A_high_edge": round(e["I_hi"], 1),
    })
    if "M4" in LEVERS[best["lever"]]:
        dp["servo_margin_x"] = math.floor(POLOLU_MAXEFF / e["tau_servo"] * 10) / 10
        dp["vectoring_actuator"] = "Pololu #5200 380:1 Micro Metal Gearmotor HPCB 6V, 12 CPR encoder, back connector + DRV8838"
        dp["servo_margin_basis"] = "max-efficiency torque 0.944 kg cm (0.0926 N m), not stall"
        dp["servo_margin_stall_x"] = math.floor(POLOLU_STALL / e["tau_servo"] * 10) / 10
        dp["source"]["servo_margin_x"] = (f"{sec} §9.7 / kinematics_template_tables.md §6.5: Pololu #5200 380:1 max-efficiency torque "
                                          "= #5198 specs-page 0.74 kg cm x 380/297.92 [HYP: same motor] = 0.0926 N m / servo_torque_Nm "
                                          "(turntable peak torque / (68/15 x 0.85)); Pololu: stall torque is theoretical")
        dp["source"]["servo_margin_stall_x"] = "reference only: #5200 theoretical stall 5.0 kg cm (Pololu category table) / servo_torque_Nm"
    pk = best.get("drive", "C")
    dd = DRIVES[pk]
    dp.update({"drive_package": f"{pk}: {dd['label']}", "belt_ratio": dd["ratio"],
               "motor_phase_A_exact": [round(e["I"], 2), round(e["I_hi"], 2)],
               "motor_current_pct_of_10s_rating": [round(e["I"] / dd["burst"] * 100, 1), round(e["I_hi"] / dd["burst"] * 100, 1)],
               "belt_SF": [math.floor(dd["belt"] / e["Tm"] * 100) / 100, math.floor(dd["belt"] / e["Tm_hi"] * 100) / 100]})
    dp["source"].update({"drive_package": f"component_selection.md {dd['src']}; {sec} §9.4",
                         "belt_SF": f"rating {dd['belt']:g} N m at the 16T pulley ({dd['src']}) / motor torque (central, high edge)"})
    def _ag(x):                       # 4 significant digits, rounded against us (down for 'min' rows, up for 'max')
        dec = max(0, 3 - int(math.floor(math.log10(abs(x["value"]))))) if x["value"] else 0
        f = math.floor if x["kind"] == "min" else math.ceil
        return f"{f(x['value'] * 10 ** dec) / 10 ** dec:.{dec}f}"
    open_ = [f"{x['item']}: {_ag(x)} vs {x['limit']:.4g} ({math.floor(x['margin_pct'] * 10) / 10:+.1f} %)"
             for x in best["rows"] if not x["met"]]
    dp["open_items"] = open_
    dp["source"].update({
        "P_shaft_band_W": "production band P_shaft high-thrust edge / low-thrust edge at 2284 rpm x (rpm/2284)^3",
        "rotor_torque_Nm": "P_shaft (central, high power edge) / rotor angular speed",
        "motor_phase_A_high_edge": f"{sec} §9: P at the high power edge / (omega x {ms.RATIO:g} x 0.95) / Kt + 1 A (Kt from {ms.KV:g} KV)",
    })
    dp["source"].update({
        "rpm_limit": f"{sec} §9: min(fold +25 % {e['fold_soft']:.0f} rpm / 1.1 = {fold_lim}, top of the ≥ 10 % vibration window {top}); "
                     "window from tools/fea/runs/netload/window_v21.json (drivetrain-select, tools/fea/window_v21.py)",
        "rpm_rated": f"{sec} §9 (joint optimisation, tools/cyclo/optimise_v21_1.py)",
        "vibration_margin_pct": "worst of 1P/2P/4P/frame over supports 7.5–15 N/µm (drivetrain-select.md justified bracket) and rated ± 25 rpm; window_v21.json re-tracked as window_v21.windows()",
        "static_preset_mm": "e_eff − c_total F(e_eff) (n/2290)², c_total from window_v21.json fold_at_2400, F = FEA F_pin_curve_v19",
        "shaft": "handover/drivetrain-select.md 'CAD v21.1 changes' options table",
    })
    dp["margins_not_met"] = [x["item"] for x in best["rows"] if not x["met"]]
    G0 = ms.G0
    dn = lambda x, nd: math.floor(x * 10 ** nd) / 10 ** nd
    W_ = dp["mass_g"] / 1000 * G0
    dp["TW_rated"] = dn(dp["T_rated_N"] / W_, 3)
    dp["TW_lit_low"] = dn(dp["T_lit_band_N"][0] / W_, 3)
    A = ms.ANCHOR
    cc = e["c_total"]
    r_fast = ct.rpm_for(10.0, A["T"]["lit_hi"], A["ref"], e["e_set_cad"], cc, "max")
    r_slow = ct.rpm_for(10.0, A["T"]["cons_lo"], A["ref"], e["e_set_cad"], cc, "min")
    dp["rpm_for_10N_fixed_e14"] = dp["rpm_for_10N"]
    dp["rpm_for_10N"] = [math.floor(r_fast), math.ceil(r_slow)]
    dp["c_total_mm_per_N"] = round(cc, 5)
    dp["e_eff_rated_mm"] = round(e["e_eff_actual"], 3)
    dp["k_couple_rated"] = [round(e["k_couple"][0], 5), round(e["k_couple"][1], 5)]
    dp["source"].update({
        "TW_rated": "T_rated_N (as reported, rounded down to 0.01 N) / (mass_g / 1000 x 9.80665), rounded down to 0.001",
        "TW_lit_low": "T_lit_band_N[0] (as reported) / (mass_g / 1000 x 9.80665), rounded down to 0.001",
        "rpm_for_10N": "coupled_thrust.py: CFD band x (n/2284)^2 x k_e(n) with e_eff(n) from the as-set pre-set; fastest = band "
                       "high with the higher LOM-1 calibration ratio, slowest = band low with the lower (rounded outward)",
        "rpm_for_10N_fixed_e14": "same, with e fixed at 14 mm (T proportional to rpm^2), for comparison",
        "k_couple_rated": "LOM-1 thrust ratio at e_eff(rated) from the as-set pre-set over the 14 mm target (lower, higher calibration); "
                          "applied to the thrust band",
    })
    if ASB["on"] and int(best["rpm"]) in AS_BUILT_CAMPBELL:
        vm_ab, band = AS_BUILT_CAMPBELL[int(best["rpm"])]
        dp["governor_band_rpm"] = band
        dp["source"]["vibration_margin_pct"] = (f"as-built Campbell (CAD v21.1 rev 6, rotating 216.4 g with spar root plugs; drivetrain-select "
                                                f"13 Nov): worst of 1P/2P/4P/frame over 7.5-30 N/um and rated +/- {band:g} rpm "
                                                f"(governor band); 2490 +/- 25 rpm would give 9.8 %")
        dp["source"]["governor_band_rpm"] = ("coordinator decision 13 Nov: drivetrain-select option (a), rated 2480 +/- 25 rpm (top 2505) -> 10.2 % "
                                             "soft / 11.4 % frame; option (b) 2490 +/- 15 rpm rejected (governor band not verifiable without hardware)")
    if best.get("as_built"):
        dp["mass_basis"] = (f"as built: cad/cyclorotor_v21_1_mass_breakdown.csv MODULE_TOTAL_g {best['mass']:g} g (CAD v21.1; "
                            f"spec 501.4 g, deviations line by line in docs/research/cad_v21_1_report.md §4)")
        dp["basis"] = "as-built CAD v21.1 (optimise_v21_1.py --as-built)"
    (ROOT / "docs" / "research" / "design_point.json").write_text(json.dumps(dp, indent=1))
    return dp



def fig_margins(best, dp):
    """s5_design_margins: every check of the final design point against its margin target (one bar per check)."""
    import textwrap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, BAD, INK, INK2, MUTED, GRID, SURF = "#2a78d6", "#d03b3b", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df", "#fcfcfb"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "figure.facecolor": SURF, "axes.facecolor": SURF,
                         "savefig.facecolor": SURF, "axes.edgecolor": MUTED, "axes.spines.top": False,
                         "axes.spines.right": False, "xtick.color": INK2, "ytick.color": INK2})
    rows = best["rows"]
    y = np.arange(len(rows))[::-1]
    fig_, ax = plt.subplots(figsize=(13.33, 9.0))
    fig_.subplots_adjust(left=0.40, right=0.86, top=0.86, bottom=0.08)
    cap = lambda m: max(min(m, 150), -60)
    m = [cap(r["margin_pct"]) for r in rows]
    ax.barh(y, m, height=0.62, color=BLUE, zorder=2)
    for yi, r, mm in zip(y, rows, m):
        if not r["met"]:
            ax.text(mm - 2, yi, "✘", color=BAD, fontsize=10, ha="right", va="center", fontweight="bold", zorder=3)
    ax.axvline(0, color=INK, lw=1.3, zorder=3)
    band = dp.get("governor_band_rpm", 25.0)
    lab_ = lambda t: t.replace("rated ± 25 rpm", f"rated ± {band:g} rpm").replace("7.5–15 N/µm", "7.5–30 N/µm" if band != 25.0 else "7.5–15 N/µm")
    ax.set_yticks(y); ax.set_yticklabels([textwrap.shorten(lab_(r["item"]), 66) for r in rows], fontsize=8.8)
    ax.set_xlim(-60, 150); ax.grid(axis="x", color=GRID)
    ax.set_xlabel("Margin over the target limit (%)   ·   bars left of 0 miss the target   ·   values above 150 % are cut off")
    for yi, r in zip(y, rows):
        u, v_ = r["unit"], r["value"]
        dec = 0 if abs(v_) >= 100 else 2 if abs(v_) < 10 else 1
        rnd = math.floor if r["kind"] == "min" else math.ceil        # displayed values rounded against us
        val = f"{rnd(v_ * 10 ** dec) / 10 ** dec:.{dec}f}"
        lim = f"{r['limit']:.4g}"
        ax.text(1.01, yi, f"{val}{(' ' + u) if u and u != '×' else ''}  (limit {lim})", transform=ax.get_yaxis_transform(),
                fontsize=8.2, color=INK2, va="center")
    fig_.text(0.02, 0.955, "Design margins at the final design point", fontsize=19, fontweight="bold", color=INK)
    fig_.text(0.02, 0.922, f"{dp['design_point']} · {dp['mass_g']:.1f} g ({'as-built CAD v21.1' if dp.get('basis') else 'spec mass'}) · "
              f"T/W {dp['TW_rated']:.3f} central / {dp['TW_lit_low']:.3f} low edge", fontsize=10.5, color=INK2)
    fig_.text(0.02, 0.895, "Targets: thrust ≥ 12.5 N, T/W ≥ 2.75, FOS ≥ 2 composites / 1.5 metals, Campbell ≥ 10 % over rated ± governor band, "
              "fold ≥ 1.1 × rated, actuator ≥ 2×, §3c drive limits.", fontsize=9.5, color=INK2)
    fig_.text(0.02, 0.015, "Source: tools/cyclo/optimise_v21_1.py --final; production CFD band (summary_v18.json), window_v21.json, "
              "FEA_template_tables.md (incl. upper-spider sub-model), component_selection.md §3c; details in "
              "docs/research/design_margin_study.md §9.", fontsize=7.5, color=INK2)
    out = ms.OUT
    out.mkdir(parents=True, exist_ok=True)
    fig_.savefig(out / "s5_design_margins.png", dpi=300); fig_.savefig(out / "s5_design_margins.pdf")
    plt.close(fig_)

def main():
    final = "--final" in sys.argv
    ms.ANCHOR = ms.read_anchor()
    if final and ms.ANCHOR["kind"] != "production":
        raise SystemExit("--final refused: the production CFD band is not final/converged yet")
    M = ms.read_mass()
    dS = {kk: x for kk, x in ms.mass_changes(M).items() if not kk.startswith("shaft")}
    base = M["total"] + sum(dS.values())
    W = windows()
    e15 = e_effects(15.0)
    known_residual = set()      # the lower-spider boss is now closed by the sub-model (row included)
    nlev = {kk: len(cc) for kk, cc in LEVERS.items()}

    def key(r):
        sc = r["score"]
        extra_fails = [f for f in sc["fails"] if f not in known_residual and f not in sc["drive_fails"]]
        return (not sc["hard"], not sc["T13"], len(extra_fails), len(sc["drive_fails"]), -round(sc["TW_lo"], 3),
                nlev[r["lever"]], r["e_eff"], r["rpm"])
    pk_best, pk_res = {}, {}
    # --as-built: the CAD v21.1 build (cad/cyclorotor_v21_1_mass_breakdown.csv MODULE_TOTAL_g; deviations line by line in
    # docs/research/cad_v21_1_report.md §4).  Geometry, drive and levers are fixed at the built configuration; only the
    # rated speed is re-searched, with the CAD mass in place of the spec mass.
    as_built = None
    if "--as-built" in sys.argv:
        import csv
        rows_ab = {r[0]: r for r in csv.reader((ROOT / "cad" / "cyclorotor_v21_1_mass_breakdown.csv").open(encoding="utf-8")) if r}
        ASB["on"] = True
        as_built = dict(drive="C", option="s20x17_5_span70", lever="M2+M4+PIN4+ROD15+STRUT", e_eff=14.0,
                        mass=float(rows_ab["MODULE_TOTAL_g"][1]))
    for pk in DRIVES:
        if as_built and pk != as_built["drive"]:
            continue
        d = set_drive(pk)
        res_pk = []
        for oname, o in W.items():
            if as_built and oname != as_built["option"]:
                continue
            for e_eff, rod in ((14.0, None), (15.0, e15)):
                if as_built and e_eff != as_built["e_eff"]:
                    continue
                for lever, combo in LEVERS.items():
                    if as_built and lever != as_built["lever"]:
                        continue
                    m = base + o["dm"] + d["dm"] + sum(LEV[L]["dm"] for L in combo)
                    if as_built:
                        m = as_built["mass"]
                    for rpm in (sorted(AS_BUILT_CAMPBELL) if as_built else RPM_SEARCH):
                        r = evaluate(o, oname, rpm, m, e_eff, rod, d["esc"], 4.5, lever)
                        r["score"] = score(r)
                        r["drive"] = pk
                        res_pk.append(r)
        res_pk.sort(key=key)
        pk_best[pk] = res_pk[0]
        pk_res[pk] = res_pk
    # package choice (coordinator rule 13 Nov): a package must meet the hard set (vibration, fold, >= 5 % on the
    # official limits at the low edge); among those, no drive-limit misses first, then the higher low-end T/W
    def pk_key(pk):
        r = pk_best[pk]
        return (not r["score"]["hard"], len(r["score"]["drive_fails"]), -r["score"]["TW_lo"])
    chosen_pk = sorted(pk_best, key=pk_key)[0]
    print("\ndrive packages (best point each):")
    for pk, r in pk_best.items():
        e_, sc = r["extra"], r["score"]
        print(f"  {pk} {DRIVES[pk]['label']:48s} dm {DRIVES[pk]['dm']:+5.1f} g | {r['name']} | {r['mass']:.1f} g | "
              f"T {e_['T_c']:.2f}/{e_['T_lo']:.2f} TW {sc['TW_c']:.3f}/{sc['TW_lo']:.3f} | I {e_['I']:.1f}/{e_['I_hi']:.1f} A "
              f"({e_['I'] / DRIVES[pk]['burst'] * 100:.0f}/{e_['I_hi'] / DRIVES[pk]['burst'] * 100:.0f} % of {DRIVES[pk]['burst']:g}) "
              f"ESC {e_['I'] / DRIVES[pk]['esc'] * 100:.0f}/{e_['I_hi'] / DRIVES[pk]['esc'] * 100:.0f} % | belt SF "
              f"{DRIVES[pk]['belt'] / e_['Tm']:.2f}/{DRIVES[pk]['belt'] / e_['Tm_hi']:.2f} | thr {e_['throttle']:.1f} | copper "
              f"{e_['I'] ** 2 * DRIVES[pk]['Ri']:.0f}/{e_['I_hi'] ** 2 * DRIVES[pk]['Ri']:.0f} W | hard {sc['hard']} | fails {sc['fails']}")
    print("CHOSEN PACKAGE:", chosen_pk)
    set_drive(chosen_pk)
    allres = pk_res[chosen_pk]
    pk_res.clear()
    # selection: hard constraints; then thrust low end >= 13 N; then the fewest study-target misses
    # (beyond the known spider-boss residual); then the fewest unverified levers; then max low-end T/W
    allres.sort(key=key)
    best = allres[0]
    # best per (option, e, lever): for the comparison table
    table = {}
    for r in allres:
        kk = (r["option"], r["e_eff"], r["lever"])
        if kk not in table:
            table[kk] = r
    OUT = ms.OUT
    summ = []
    for (on, ee, lv), r in sorted(table.items(), key=lambda kv: key(kv[1])):
        sc = r["score"]
        summ.append(dict(option=on, label=W[on]["label"], e_eff=ee, lever=lv, rpm=r["rpm"], mass=round(r["mass"], 1),
                         T_c=round(r["extra"]["T_c"], 2), T_lo=round(r["extra"]["T_lo"], 2), TW_lo=round(sc["TW_lo"], 3),
                         TW_c=round(sc["TW_c"], 3), vib=round(r["extra"]["vib"] * 100, 1),
                         vib_rigid=round(r["extra"]["vib_rigid"] * 100, 1), fold125=round(r["extra"]["fold_soft"]),
                         I=round(r["extra"]["I"], 2), hard=sc["hard"], T13=sc["T13"], fails=sc["fails"]))
    win_tab = {n: dict(label=o["label"], dm=o["dm"], safe=[r for r, m in zip(RPMS, o["margin"]) if m >= 0.10],
                       margin=[round(x * 100, 1) for x in o["margin"]], c_total=o["c_total"], vm35=o["vm35"],
                       fea_fold125=o["fea_fold125"]) for n, o in W.items()}
    (OUT / "optimise_v21_1.json").write_text(json.dumps(dict(anchor=ms.ANCHOR, mass=M, base_mass=base, e15=e15,
                                                             windows=win_tab, best_per_combo=summ,
                                                             chosen=dict(name=best["name"], rows=best["rows"],
                                                                         extra=best["extra"])),
                                                        indent=1, default=float))
    print("anchor:", ms.ANCHOR["kind"], "|", ms.ANCHOR["source"])
    print(f"base mass {base:.1f} g ({M['path']}), ESC {M['esc']} {M['esc_A']:g} A; e15: "
          + (json.dumps({kk: (round(x, 3) if isinstance(x, float) else x) for kk, x in e15.items()}) if e15 else "-"))
    for n, w in win_tab.items():
        print(f"  window {n:16s} {w['safe']}")
    print("\nbest per combination (sorted):")
    for s_ in summ[:30]:
        print(f"  {'H' if s_['hard'] else '-'}{'T' if s_['T13'] else '-'} {s_['label']:26s} e{s_['e_eff']:g} {s_['lever']:6s} "
              f"{s_['rpm']} rpm {s_['mass']:6.1f} g T {s_['T_c']:.2f}/{s_['T_lo']:.2f} TW {s_['TW_c']:.3f}/{s_['TW_lo']:.3f} "
              f"vib {s_['vib']:4.1f}% (rigid {s_['vib_rigid']:4.1f}) fold125 {s_['fold125']} I {s_['I']:.1f}  fails {s_['fails']}")
    print("\nCHOSEN:", best["name"], f"{best['mass']:.1f} g")
    for x in best["rows"]:
        print(f"  {'OK ' if x['met'] else 'NO '} {x['item']:<56} {x['value']:9.2f} {x['unit']:<4} lim {x['limit']:8.2f}  {x['margin_pct']:+6.1f} %")
    if as_built:
        best["as_built"] = True
    dp = write_dp(best, M, dS, W, final)
    if final:
        fig_margins(best, dp)
    print("\ndesign_point.json:", json.dumps({kk: x for kk, x in dp.items() if kk != "source"}, indent=1))
    return best, M, dS, W, final


if __name__ == "__main__":
    main()
