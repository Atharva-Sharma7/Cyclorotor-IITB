"""Static checks of the CalculiX decks without running ccx: every element node exists, every set / surface entry
exists, face numbers 1-4, each step's *CLOAD sums to its intended unit resultant, keywords per step.
python check_decks.py [deck ...]   (default: all decks in decks/)"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

import common as C


def parse(path):
    nodes, elems, sets, surfs, steps = {}, {}, {}, {}, []
    mode, name, cur = None, None, None
    for raw in Path(path).read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("**"):
            continue
        if line.startswith("*"):
            kw = line.upper()
            mode = None
            if kw.startswith("*NODE") and not kw.startswith("*NODE PRINT") and not kw.startswith("*NODE FILE"):
                mode = "node"
            elif kw.startswith("*ELEMENT"):
                mode = "elem"
            elif kw.startswith("*NSET") or kw.startswith("*ELSET"):
                mode = "set"; name = re.search(r"SET=(\w+)", kw).group(1); sets[name] = []
            elif kw.startswith("*SURFACE"):
                mode = "surf"; name = re.search(r"NAME=(\w+)", kw).group(1); surfs[name] = []
            elif kw.startswith("*STEP"):
                cur = dict(cload={}, kw=[]); steps.append(cur)
            elif kw.startswith("*CLOAD"):
                mode = "cload"
            if cur is not None:
                cur["kw"].append(kw.split(",")[0])
            continue
        p = [x.strip() for x in line.split(",") if x.strip()]
        if mode == "node":
            nodes[int(p[0])] = tuple(map(float, p[1:4]))
        elif mode == "elem":
            elems[int(p[0])] = [int(x) for x in p[1:]]
        elif mode == "set":
            sets[name] += p
        elif mode == "surf":
            surfs[name].append((int(p[0]), p[1]))
        elif mode == "cload":
            nid, dof, val = int(p[0]), int(p[1]), float(p[2])
            cur["cload"].setdefault(dof, 0.0)
            cur["cload"][dof] += val
            cur.setdefault("cload_m", []).append((nid, dof, val))
    return nodes, elems, sets, surfs, steps


def check(path):
    nodes, elems, sets, surfs, steps = parse(path)
    meta = json.loads(Path(str(path)[:-4] + ".json").read_text())
    bad = []
    missing = sum(1 for e in elems.values() for n in e if n not in nodes)
    if missing:
        bad.append("element nodes missing: %d" % missing)
    if any(len(e) != 10 for e in elems.values()):
        bad.append("element with != 10 nodes")
    for s, ids in sets.items():
        for x in ids:
            if x.isdigit() and int(x) not in nodes and int(x) not in elems:
                bad.append("set %s entry %s missing" % (s, x)); break
    for s, faces in surfs.items():
        if any(e not in elems or f not in ("S1", "S2", "S3", "S4") for e, f in faces):
            bad.append("surface %s bad entry" % s)
    if len(steps) != len(meta["unit_cases"]):
        bad.append("steps %d != unit cases %d" % (len(steps), len(meta["unit_cases"])))
    res = []
    for st, uc in zip(steps, meta["unit_cases"]):
        F = np.array([st["cload"].get(d, 0.0) for d in (1, 2, 3)])
        name = uc["name"]
        if name[0] in "BR" and name[-1] in "XY":
            want = np.array([1.0, 0, 0]) if name[-1] == "X" else np.array([0, 1.0, 0])
            ok = np.abs(F - want).max() < 1e-9
            # moment about z of the applied forces must put the resultant at the stated height
            M = np.zeros(3)
            for nid, dof, val in st.get("cload_m", []):
                f = np.zeros(3); f[dof - 1] = val
                M += np.cross(np.array(nodes[nid]), f)
            zres = (M[1] / F[0]) if name[-1] == "X" else (-M[0] / F[1])     # M = r x F: My = z Fx, Mx = -z Fy
            ok &= abs(zres - uc["info"]["z_resultant"]) < 1e-6
            res.append((name, ok, F.round(12).tolist(), round(zres, 4)))
            if not ok:
                bad.append("unit case %s resultant %s z %.4f" % (name, F, zres))
        elif name in ("SP",):
            if np.abs(F).max() > 1e-9:
                bad.append("SP not self-balanced %s" % F)
        if "*STATIC" not in st["kw"] or "*NODE FILE" not in st["kw"]:
            bad.append("step %s missing *STATIC / *NODE FILE" % name)
    return dict(deck=Path(path).name, nodes=len(nodes), elements=len(elems), sets=len(sets), surfaces=len(surfs),
                steps=len(steps), problems=bad, ok=not bad, resultants=res)


if __name__ == "__main__":
    decks = [Path(a) for a in sys.argv[1:]] or sorted(C.DECKS.glob("*.inp"))
    out = [check(d) for d in decks]
    C.write_json(C.HERE / "check_decks.json", out)
    for o in out:
        print("%-22s nodes %7d elems %7d sets %2d surfs %d steps %2d  %s" % (
            o["deck"], o["nodes"], o["elements"], o["sets"], o["surfaces"], o["steps"],
            "OK" if o["ok"] else "PROBLEMS: %s" % o["problems"][:3]))
