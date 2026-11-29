"""Re-verify the CycloDrone-M2 Stage 2 headline numbers from the files shipped with the project.

Run from the project folder (the repository root, or 3_Project_Files in the submission zip):

    python tools/verify_stage2.py            # all checks, about 10 s
    python tools/verify_stage2.py --tests    # also run the unit tests (pytest tools/tests)

Every check recomputes a number from its source data and compares it with the value quoted in the report.
Needs only the Python standard library (numpy for the kinematics check). Prints PASS / FAIL per check.
"""
from __future__ import annotations

import csv
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G0 = 9.80665
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str) -> None:
    RESULTS.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def dn(x: float, d: int) -> float:
    return math.floor(x * 10 ** d) / 10 ** d


def design_point():
    dp = json.loads((ROOT / "cad/v21_3/design_point_v21_3.json").read_text(encoding="utf-8"))
    m = dp["mass_g"] / 1000.0
    tw_c = dn(dp["T_rated_N"] / (m * G0), 3)
    tw_l = dn(dp["T_lit_band_N"][0] / (m * G0), 3)
    check("T/W from thrust and mass", abs(tw_c - dp["TW_rated"]) < 2e-3 and abs(tw_l - dp["TW_lit_low"]) < 2e-3,
          f"{dp['T_rated_N']} N / ({dp['mass_g']} g x g) = {tw_c} (file {dp['TW_rated']}); low edge {tw_l} (file {dp['TW_lit_low']})")
    check("Requirements met", dp["T_rated_N"] >= 10.0 and dp["TW_lit_low"] > 2.5,
          f"thrust {dp['T_rated_N']} N >= 10 N; T/W low edge {dp['TW_lit_low']} > 2.5")
    return dp


def production_cfd():
    txt = (ROOT / "cfd/results/cyclo2d_og_prod20/revs_9_20.txt").read_text(encoding="utf-8")
    rows = {int(m.group(1)): float(m.group(2)) for m in re.finditer(r"^\s*(\d+)\s+([\d.]+)\s+[\d.]+", txt, re.M)}
    mean = sum(rows[r] for r in range(13, 21)) / 8
    check("Production CFD, settled mean (revs 13-20)", abs(mean - 13.239) < 0.002,
          f"mean of the 8 revolution means = {mean:.3f} N (2D x 0.25 m); quoted 13.239 N")
    u = (ROOT / "cfd/results/unum_v21_3.txt").read_text(encoding="utf-8")
    mt = re.search(r"U_num thrust = RSS\(stat ([\d.]+), grid alone ([\d.]+), time step ([\d.]+), outer ([\d.]+)\) = ([\d.]+)", u)
    comps = [float(mt.group(i)) for i in range(1, 5)]
    rss = math.sqrt(sum(c * c for c in comps))
    check("Numerical uncertainty (RSS)", abs(rss - 1.58) < 0.01, f"RSS{tuple(comps)} = {rss:.2f} %; quoted 1.58 %")
    return mean, rss / 100


def design_point_chain(dp, t2d, u_t):
    r = t2d / 13.01                       # anchor moved from the v18 production run to the settled prod20 mean
    k_trim, f = 0.9984, (2485 / 2480) ** 2
    u_old = 0.0502178
    tc = 14.55 * r * f * k_trim
    tl = 13.09 * r * (1 - u_t) / (1 - u_old) * f * k_trim
    check("Design-point thrust at 2485 rpm", dn(tc, 2) == dp["T_rated_N"] and abs(dn(tl, 2) - dp["T_lit_band_N"][0]) <= 0.01,
          f"central {tc:.3f} -> {dn(tc, 2)} N (file {dp['T_rated_N']}); low edge {tl:.3f} -> {dn(tl, 2)} N (file {dp['T_lit_band_N'][0]})")


def two_code():
    hover_fl = json.loads((ROOT / "fluent/results/WIND0_HOVER_summary.json").read_text(encoding="utf-8"))["T2D_N"]
    txt = (ROOT / "cfd/farm/results/post_OF1_OF2.txt").read_text(encoding="utf-8")
    of = float(re.search(r"og_2495 hover reference.*?revs 11-12: axial ([\d.]+)", txt, re.S).group(1))
    d = 100 * (of / hover_fl - 1)
    check("Two-code hover check (OpenFOAM vs Fluent)", abs(d) < 1.0, f"OpenFOAM {of:.2f} N vs Fluent {hover_fl:.3f} N: {d:+.1f} %")
    return hover_fl


def wind(hover_fl):
    quoted = {"1": -11.1, "2": -15.9, "3": 2.2, "4": 27.2, "5": 113.5, "6": -13.1, "7": 50.9, "8": -16.7, "4m": -38.0}
    ok, parts = True, []
    for c, q in quoted.items():
        s = json.loads((ROOT / f"fluent/wind/{c}/summary.json").read_text(encoding="utf-8"))
        d = 100 * (s["axial_N"] / hover_fl - 1)
        ok &= abs(d - q) < 0.3
        parts.append(f"{c}: {d:+.1f} %")
    check("Wind study, thrust vs hover (9 Fluent cases)", ok, "; ".join(parts))


def mass():
    rows = list(csv.reader(open(ROOT / "cad/v21_3/cyclorotor_v21_3_mass_breakdown.csv", encoding="utf-8")))
    parts = {r[0]: float(r[1]) for r in rows[1:] if len(r) == 4 and not r[0].startswith("purchased")}
    tot = {r[0]: float(r[1]) for r in rows if len(r) == 2}
    geo = sum(parts.values())
    check("CAD mass breakdown sums", abs(geo - tot["GEOMETRIC_g"]) < 0.1 and abs(geo + tot["PURCHASED_g"] - tot["MODULE_TOTAL_g"]) < 0.1,
          f"parts {geo:.1f} g + purchased {tot['PURCHASED_g']} g = {geo + tot['PURCHASED_g']:.1f} g; module {tot['MODULE_TOTAL_g']} g")
    bom = list(csv.DictReader(open(ROOT / "docs/research/BOM_v21_3.csv", encoding="utf-8")))
    bt = [r for r in bom if r.get("category") == "TOTAL"][0]
    check("BOM total mass equals the CAD", abs(float(bt["mass_v21_3_cad_g"]) - tot["MODULE_TOTAL_g"]) < 0.05,
          f"BOM {bt['mass_v21_3_cad_g']} g, CAD {tot['MODULE_TOTAL_g']} g; {len(bom) - 1} BOM lines")


def kinematics():
    sys.path.insert(0, str(ROOT / "tools/flight"))
    import kin211  # noqa: E402
    hi, lo = kin211.pitch_range(0.0)
    check("Pitch schedule from the four-bar (e 14 mm)", abs(hi - 45.70) < 0.02 and abs(lo + 27.13) < 0.02,
          f"+{hi:.2f} / {lo:.2f} deg; quoted +45.70 / -27.13 deg")


def tests():
    import importlib.util
    if importlib.util.find_spec("pytest") is None:
        print("[SKIP] Unit tests: pytest is not installed here (pip install -r requirements.txt, then re-run with --tests)")
        return
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", str(ROOT / "tools/tests")], cwd=ROOT, capture_output=True, text=True)
    tail = (r.stdout.strip().splitlines() or ["no output"])[-1]
    check("Unit tests (pytest tools/tests)", r.returncode == 0, tail)


def main() -> int:
    print(f"CycloDrone-M2 Stage 2: re-verifying headline numbers in {ROOT}\n")
    dp = design_point()
    t2d, u_t = production_cfd()
    design_point_chain(dp, t2d, u_t)
    hover = two_code()
    wind(hover)
    mass()
    kinematics()
    if "--tests" in sys.argv:
        tests()
    n_ok = sum(ok for _, ok, _ in RESULTS)
    print(f"\n{n_ok} of {len(RESULTS)} checks passed.")
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
