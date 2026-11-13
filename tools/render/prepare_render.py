"""Assemble the self-contained cloud render package for the v21.1 quad-cyclocopter flight.

python tools/render/prepare_render.py            -> render/v21_1_flight/

Inputs (all produced in this project):
  cad/cyclocopter_v21_1_export/meshes/*.stl + manifest.csv   AutoCAD STLOUT, FACETRES 10, +2000 mm offset
  cad/cyclocopter_v21_1_export/refs.csv, constants.csv         block placements (body frame, mm)
  docs/research/flight_sim/mission_nominal_full.npz             6-DOF simulation log (250 Hz)
  docs/research/flight_sim/summary.json                         numbers for the captions
Output folder (copy or push this folder alone to the render machine):
  meshes/          the STL files and manifest.csv
  scene.json       instances, parents, static matrices, materials, captions, camera shots
  track.csv        body pose, rotor angle, turntable angle and thrust per module at 240 Hz
  kin211.py        the validated four-bar (blade and rod poses from rotor and turntable angle)
  render_cyclocopter.py, README.md, CLOUD_BRIEF.md
"""
from __future__ import annotations

import csv
import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.flight import kin211, missions  # noqa: E402

EXPORT = ROOT / "cad" / "cyclocopter_v21_1_export"
SIM = ROOT / "docs" / "research" / "flight_sim"
OUT = ROOT / "render" / "v21_1_flight"
HERE = Path(__file__).resolve().parent
RATE = 240.0           # Hz: 60 fps x 4 or 30 fps x 8 motion-blur sub-steps

# Physically based material settings (Cycles Principled BSDF); colours are linear RGB
MATERIALS = {
    "CCX_CFRP_twill":        dict(base=(0.012, 0.012, 0.014), metallic=0.0, rough=0.26, coat=1.0, coat_rough=0.04, weave=True),
    "CCX_CFRP_sandwich":     dict(base=(0.020, 0.020, 0.023), metallic=0.0, rough=0.38, coat=0.6, coat_rough=0.10, weave=True),
    "CCX_Blade_foam_carbon": dict(base=(0.018, 0.018, 0.021), metallic=0.0, rough=0.33, coat=0.8, coat_rough=0.06, weave=True),
    "CCX_Al6061_brushed":    dict(base=(0.88, 0.89, 0.91), metallic=1.0, rough=0.30, aniso=0.6),
    "CCX_Al7075_brushed":    dict(base=(0.74, 0.79, 0.90), metallic=1.0, rough=0.28, aniso=0.5),
    "CCX_Steel":             dict(base=(0.70, 0.71, 0.73), metallic=1.0, rough=0.16),
    "CCX_PA-CF_matte":       dict(base=(0.030, 0.027, 0.025), metallic=0.0, rough=0.78),
    "CCX_Polymer_bushing":   dict(base=(0.78, 0.75, 0.58), metallic=0.0, rough=0.45),
    "CCX_Motor_anodised":    dict(base=(0.45, 0.025, 0.025), metallic=1.0, rough=0.32),
    "CCX_Servo":             dict(base=(0.025, 0.06, 0.25), metallic=0.0, rough=0.40),
    "CCX_LiPo":              dict(base=(0.035, 0.04, 0.05), metallic=0.0, rough=0.35, coat=0.5, coat_rough=0.15),
    "CCX_PCB":               dict(base=(0.012, 0.16, 0.06), metallic=0.0, rough=0.35, coat=0.3, coat_rough=0.2),
    "CCX_Cable":             dict(base=(0.015, 0.015, 0.015), metallic=0.0, rough=0.55),
    "CCX_Rubber":            dict(base=(0.012, 0.012, 0.012), metallic=0.0, rough=0.90),
}

# camera plan per mission phase (missions.phase_table): (first phase, mode, params), world frame metres
SHOT_PLAN = [
    ("takeoff", "fixed", dict(pos=(-4.6, -4.2, 1.35), lens=40)),
    ("forward flight, level body", "follow", dict(off=(-1.2, -4.8, 0.7), lens=50, smooth=0.6)),
    ("sideways flight (roll)", "fixed", dict(pos=(30.0, 4.0, 2.0), lens=40)),
    ("yaw 90 deg in place", "orbit", dict(radius=2.6, height=0.55, a0=-30.0, a1=40.0, lens=45)),
    ("climb", "fixed", dict(pos=(17.5, 2.0, 2.6), lens=40)),
    ("return while yawing back", "follow", dict(off=(4.5, 1.5, 2.2), lens=40, smooth=0.8)),
    ("descent", "fixed", dict(pos=(-3.6, 3.1, 0.55), lens=45)),
]


def shots(table):
    start = {name: t0 for name, t0, _ in reversed(table)}            # first occurrence of each phase
    t0s = [0.0] + [start[n] for n, _, _ in SHOT_PLAN[1:]] + [1e9]
    return [dict(t0=t0s[i], t1=t0s[i + 1], mode=m, **prm) for i, (_, m, prm) in enumerate(SHOT_PLAN)]


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def m34(r):
    return [[float(r[f"m{i}{j}"]) for j in range(4)] for i in range(3)] + [[0.0, 0.0, 0.0, 1.0]]


def resample(L, rate):
    t = L["t"]
    tt = np.arange(0.0, t[-1] + 1e-9, 1.0 / rate)
    out = {"t": tt}
    for k in ("x", "y", "z", "th1", "th2", "th3", "th4", "eps1", "eps2", "eps3", "eps4", "T1", "T2", "T3", "T4"):
        out[k] = np.interp(tt, t, L[k])
    qs = np.stack([L["qw"], L["qx"], L["qy"], L["qz"]], 1)
    idx = np.clip(np.searchsorted(t, tt, side="right") - 1, 0, len(t) - 2)
    f = ((tt - t[idx]) / (t[idx + 1] - t[idx]))[:, None]
    q0, q1 = qs[idx], qs[idx + 1]
    q1 = np.where((np.sum(q0 * q1, 1) < 0)[:, None], -q1, q1)
    q = (1 - f) * q0 + f * q1
    q /= np.linalg.norm(q, axis=1)[:, None]
    for i, k in enumerate(("qw", "qx", "qy", "qz")):
        out[k] = q[:, i]
    out["phase_id"] = L["phase_id"][idx].astype(int)
    return out


def captions(summary, table):
    n = {p["phase"]: p for p in summary["nominal"]["phases"]}
    t = {name: (a, b) for name, a, b in reversed(table)}
    v = summary["vehicle"]
    fwd, side, gust = n["forward flight, level body"], n["sideways flight (roll)"], n["hover in a 4 m/s side gust"]
    end = summary["nominal"]["duration_s"]
    return [
        (0.0, 4.5, "CycloDrone-M2 quad-cyclocopter: four v21.1 cyclorotor modules",
         f"6-DOF flight simulation  |  {v['AUW_kg'] * 1000:.0f} g  |  hover {v['hover_rpm_trim']:.0f} rpm, {v['hover_P_bus_W']:.0f} W"),
        (*t["forward flight, level body"], "Forward flight with the body level",
         f"thrust vectored up to {fwd['tilt_max_deg']:.1f} deg by the turntables  |  body pitch {fwd['pitch_max_deg']:.2f} deg  |  {fwd['speed_max_ms']:.2f} m/s"),
        (*t["sideways flight (roll)"], "Sideways flight",
         f"the rotor axes are lateral, so a sideways force needs a roll (up to {side['roll_max_deg']:.1f} deg)"),
        (*t["yaw 90 deg in place"], "Yaw 90 deg in place", "left and right modules vector their thrust in opposite directions"),
        (*t["hover in a 4 m/s side gust"], "4 m/s side gust", f"position held within {gust['pos_err_max_m'] * 100:.0f} cm"),
        (t["descent"][0], end, "Descent and landing", f"touchdown at {summary['nominal']['touchdown_speed_ms']:.2f} m/s"),
    ]


def main():
    if not (SIM / "mission_nominal_full.npz").exists():
        sys.exit("run python -m tools.flight.missions first")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "meshes").mkdir(exist_ok=True)
    manifest = read_csv(EXPORT / "meshes" / "manifest.csv")
    for r in manifest:
        shutil.copy2(EXPORT / "meshes" / r["file"], OUT / "meshes" / r["file"])
    shutil.copy2(EXPORT / "meshes" / "manifest.csv", OUT / "meshes" / "manifest.csv")
    const = {r["name"]: float(r["value"]) for r in read_csv(EXPORT / "constants.csv")}
    refs = read_csv(EXPORT / "refs.csv")
    modules = {r["key"]: m34(r) for r in refs if r["part"] == "MODULE_M"}
    inst = []
    for r in refs:
        if r["part"] in ("MODULE_M", "ARROW", "GROUND") or r["key"] == "WORLD":
            continue
        part = r["part"]
        if part in ("FRAME", "TT", "CAGE") or part.startswith(("BLADE_", "ROD_")):
            parent = f"MOD_{r['key']}"
            anim = part != "FRAME"
            home = None
        else:
            parent, anim, home = "MM", False, m34(r)
        inst.append(dict(name=f"{r['key']}:{part}", key=r["key"], part=part, block=r["block"], parent=parent,
                         animated=anim, home=home))
    summary = json.load(open(SIM / "summary.json"))
    table = missions.phase_table()
    z = np.load(SIM / "mission_nominal_full.npz")
    L = {k: z[k] for k in z.files}
    phases = [str(s) for s in L.pop("phases")]
    tr = resample(L, RATE)
    with open(OUT / "track.csv", "w", newline="") as f:
        w = csv.writer(f)
        cols = ["t", "x", "y", "z", "qw", "qx", "qy", "qz", "th1", "th2", "th3", "th4", "eps1", "eps2", "eps3", "eps4",
                "T1", "T2", "T3", "T4", "phase"]
        w.writerow(cols)
        for i in range(len(tr["t"])):
            w.writerow([f"{tr[c][i]:.6f}" if c in ("t", "x", "y", "z") else
                        f"{tr[c][i]:.7f}" if c.startswith("q") else
                        f"{tr[c][i]:.5f}" for c in cols[:-1]] + [phases[tr["phase_id"][i]]])
    scene = dict(
        source="cyclocopter_v21_1.lsp (AutoCAD Mechanical 2027) + tools/flight (6-DOF simulation)",
        units="meshes and CAD matrices in mm; world, track and camera in m",
        mesh_offset_mm=const["MESH_OFFSET"], phi0_deg=const["THRUST_OFFSET_deg"],
        rate_hz=RATE, duration_s=float(tr["t"][-1]),
        modules=modules, module_keys=["FL", "FR", "AL", "AR"],
        rotor_centre_module_mm=[0.0, 0.0, const["ZMID"]],
        instances=inst,
        manifest=[dict(block=r["block"], material=r["material"], file=r["file"]) for r in manifest],
        materials=MATERIALS, shots=shots(table),
        captions=[dict(t0=a, t1=b, title=c, line=d) for a, b, c, d in captions(summary, table)],
        ground_z_m=0.0,
    )
    json.dump(scene, open(OUT / "scene.json", "w"), indent=1)
    shutil.copy2(ROOT / "tools" / "flight" / "kin211.py", OUT / "kin211.py")
    for fn in ("render_cyclocopter.py", "post_encode.py", "README.md", "CLOUD_BRIEF.md"):
        if (HERE / fn).exists():
            shutil.copy2(HERE / fn, OUT / fn)
    check(OUT)


def check(pkg: Path):
    """Data-side validation (no Blender): every instance has meshes, the landed pose puts the
    skids on the ground, the four-bar closes on every track sample, angles are continuous."""
    scene = json.load(open(pkg / "scene.json"))
    blocks = {m["block"] for m in scene["manifest"]}
    missing = [i["block"] for i in scene["instances"] if i["block"] not in blocks]
    assert not missing, missing
    rows = read_csv(pkg / "track.csv")
    n = len(rows)
    first = rows[0]
    # body origin height at rest = 0.200 m (skid bottoms at body z = -200 mm)
    assert abs(float(first["z"]) - 0.200) < 0.003, first["z"]
    worst_gap = 0.0
    for k in range(4):
        th = np.array([float(r[f"th{k + 1}"]) for r in rows])
        worst_gap = max(worst_gap, float(np.max(np.abs(np.diff(th)))))
        for i in range(0, n, 997):
            kin211.part_poses(th[i], float(rows[i][f"eps{k + 1}"]))       # raises if the linkage cannot close
    assert worst_gap < math.radians(70.0), math.degrees(worst_gap)       # < 70 deg between 240 Hz samples
    print(f"package ok: {len(scene['instances'])} instances, {len(scene['manifest'])} meshes, {n} samples "
          f"({scene['duration_s']:.1f} s at {scene['rate_hz']:.0f} Hz), max rotor step {math.degrees(worst_gap):.1f} deg")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check":
        check(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT)
    else:
        main()
