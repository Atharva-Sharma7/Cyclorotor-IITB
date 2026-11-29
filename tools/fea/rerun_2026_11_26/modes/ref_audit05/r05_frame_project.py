"""A05 r05: replicate the project's own frame beam model (frame_opt.build) to find out what produced
frame_kbrg_v21.json (12.49 / 11.77 N/um) and the 186 / 188 Hz modes, then show which stiffness carries it."""
import json
import re
import sys
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE / "work" / "fea"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(W))
from ccx_replica import Deck, Replica  # noqa: E402

# frame_opt.py only needs two small parsing helpers from post_netload; avoid its import side effects
pn = types.ModuleType("post_netload")


def deck_loads(p):
    xyz, loads, mode = {}, {}, None
    for ln in Path(p).read_text().splitlines():
        if ln.startswith("*"):
            mode = "node" if ln.strip() == "*NODE" else ("cload" if ln.startswith("*CLOAD") else None)
            continue
        q = [s.strip() for s in ln.split(",")]
        if mode == "node" and len(q) == 4:
            xyz[int(q[0])] = tuple(map(float, q[1:]))
        elif mode == "cload" and len(q) == 3:
            loads.setdefault(int(q[0]), [0.0, 0.0])[int(q[1]) - 1] += float(q[2])
    return xyz, loads


pn.deck_loads = deck_loads
pn.bearing_names = lambda p: tuple(int(re.search(r"\*NSET,NSET=NBRG%d\n(\d+)" % i, Path(p).read_text()).group(1)) for i in (1, 2))
sys.modules["post_netload"] = pn
sys.modules["post_final"] = types.ModuleType("post_final")
import frame_opt as fo  # noqa: E402  (copy in work/fea)

src = W / "runs" / "netload"
src.mkdir(parents=True, exist_ok=True)
txt = (W / "runs" / "st_S50_F60_B130_k15000_2290_v19f.inp").read_text()
(src / "st_S50_F60_B130_2290_v19f.inp").write_text(txt)
fo.TUBES["45x25"] = (2.25, 1.0)

ref = json.loads(Path("C:/CycloProp/Cyclorotor-IITB-main/tools/fea/runs/frame_kbrg_v21.json").read_text())
print("project frame_kbrg_v21.json:", json.dumps(ref["NB1_dir1"]), json.dumps(ref["NB2_dir1"]))


def solve(cfg, stiff=None):
    L, geo = fo.build(cfg)
    t = "\n".join(L)
    head = t[:t.index("*STEP")]
    if stiff:
        head = stiff(head)
    nb1 = int(re.search(r"\*NSET,NSET=NB1\n(\d+)", head).group(1))
    nb2 = int(re.search(r"\*NSET,NSET=NB2\n(\d+)", head).group(1))
    nlo = int(re.search(r"\*NSET,NSET=NLO\n(\d+)", head).group(1))
    deck = head + "*STEP\n*STATIC\n*CLOAD\n" + "".join("%d,%d,0.\n" % (n, d) for n in (nb1, nb2, nlo) for d in (1, 2)) + "*END STEP\n"
    R = Replica(deck)
    out = np.zeros((3, 3))
    for j, n in enumerate((nb1, nb2, nlo)):
        R.d.cload = [(n, 1, 1000.0)]
        R.static(0.0)
        for i, m in enumerate((nb1, nb2, nlo)):
            out[i, j] = R.centre(m)[0] / 1000.0
    R.mass_matrix()
    R.tangent(large=False, stress=False, soft=False)
    f = R.modes(6)
    return out, f, geo


cases = {
    "u5 .5 pad10 strut 5x3": dict(n_struts=3, tube="5x3", core_up=5, pad_w=46, pad_core=10, core_lo=12, skin_lo=0.3,
                                  kscale_up=0.5382513661202186, kscale_lo=0.48347869524276993),
    "u5 .5 pad10 strut 4.5x2.5": dict(n_struts=3, tube="45x25", core_up=5, pad_w=46, pad_core=10, core_lo=12, skin_lo=0.3,
                                      kscale_up=0.5382513661202186, kscale_lo=0.48347869524276993),
    "M2 u14 .3 strut 5x3": dict(n_struts=3, tube="5x3", core_up=14, skin_up=0.3, pad_w=46, pad_core=14, core_lo=12, skin_lo=0.3,
                                kscale_up=0.4617457231627918, kscale_lo=0.48347869524276993),
    "M2 u14 .3 strut 4.5x2.5": dict(n_struts=3, tube="45x25", core_up=14, skin_up=0.3, pad_w=46, pad_core=14, core_lo=12,
                                    skin_lo=0.3, kscale_up=0.4617457231627918, kscale_lo=0.48347869524276993),
}
res = {}
for name, cfg in cases.items():
    C, f, geo = solve(cfg)
    Z1, Z2 = geo["Z_B1"], geo["Z_B2"]
    a1 = (Z2 + 32.0) / (Z2 - Z1)
    r = np.array([a1, 1 - a1, 0.0])          # bearing reactions per N at the rods, z = -32
    pin = np.array([0.0, 0.0, 1.0])
    u = C @ (r - pin)
    shift = u[0] * a1 + u[1] * (1 - a1) - u[2]
    te = fo.teq(cfg["core_up"], cfg.get("skin_up", 0.5))
    ea_model = 50000 * cfg["kscale_up"] * te * 20.0
    ea_real = 50000 * 2 * cfg.get("skin_up", 0.5) * 20.0
    print("%-28s k1 %.3f k2 %.3f N/um cross %+.6f mm/kN | c_frame %.5f mm/N | modes %s | upper-arm EA model/real %.2f" % (
        name, 1e-3 / C[0, 0], 1e-3 / C[1, 1], C[0, 1] * 1000, shift, np.round(f[:4], 2).tolist(), ea_model / ea_real))
    res[name] = dict(k1=1e-3 / C[0, 0], k2=1e-3 / C[1, 1], cross_mm_per_kN=C[0, 1] * 1000, c_frame=shift, modes=f.tolist(),
                     flex=C.tolist(), EA_model_over_real=ea_model / ea_real)

# same model, but with the upper-plate arm membrane stiffness of the real skins (bending EI kept)
def real_membrane(cfg):
    te = fo.teq(cfg["core_up"], cfg.get("skin_up", 0.5))
    tf = cfg.get("skin_up", 0.5)
    EI = 50000 * cfg["kscale_up"] * 20.0 * te ** 3 / 12
    EA = 50000 * 2 * tf * 20.0
    t = (12 * EI / EA) ** 0.5                 # rectangle with that EA and that EI out of plane, width 20
    E = EA / (20.0 * t)

    def edit(head):
        for a in ("90", "210", "330"):
            head = re.sub(r"\*MATERIAL,NAME=MEPLATEU_%s\n\*ELASTIC\n[^\n]+" % a,
                          "*MATERIAL,NAME=MEPLATEU_%s\n*ELASTIC\n%g,0.3" % (a, E), head)
            head = re.sub(r"(\*BEAM SECTION,ELSET=EPLATEU_%s,MATERIAL=MEPLATEU_%s,SECTION=RECT)\n[^\n]+" % (a, a),
                          r"\1\n%g,20" % t, head)
        return head
    return edit


for name, cfg in cases.items():
    C, f, geo = solve(cfg, real_membrane(cfg))
    print("%-28s REAL skin EA in the upper arms: k1 %.3f k2 %.3f N/um cross %+.6f mm/kN | modes %s" % (
        name, 1e-3 / C[0, 0], 1e-3 / C[1, 1], C[0, 1] * 1000, np.round(f[:4], 2).tolist()))
    res[name + " | real membrane"] = dict(k1=1e-3 / C[0, 0], k2=1e-3 / C[1, 1], cross_mm_per_kN=C[0, 1] * 1000, modes=f.tolist())
(HERE / "r05_frame_project.json").write_text(json.dumps(res, indent=1))
