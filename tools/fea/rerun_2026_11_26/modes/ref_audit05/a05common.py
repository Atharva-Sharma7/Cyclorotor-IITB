"""A05 common helpers: build the project's v21.1 rotor deck (copy of cage_netload.py), run it through ccx_replica,
classify modes by nodal diameter from the mode shape."""
import importlib
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "work" / "fea"))
sys.path.insert(0, str(HERE / "work"))
from ccx_replica import Replica, qep  # noqa: E402

PROJECT = Path("C:/CycloProp/Cyclorotor-IITB-main")


def cage_module(shell_g=14.5):
    """cage_netload (copy) set up exactly as final_checks_v21_1.campbell() sets it."""
    os.environ.update(CART_Z0="267", BLADE_SHELL_G=repr(float(shell_g)), EPIN_R="2.0", EPIN_RHO_X="1.9", SPAR_T="0.8",
                      HUB_MASS_G="0", SPAR_ROOT_MASS_G="0")
    import cage_netload as cn
    importlib.reload(cn)
    cn.SHAFT_RO, cn.SHAFT_T = 10.0, 1.25
    cn.M_PULLEY = 11.7e-6
    return cn


def campbell_deck(cn, rpm, k, edit=None):
    M = cn.Model(70.0, k)
    txt = M.deck(M.campbell_steps(float(rpm)), "A05")
    if edit:
        txt = edit(txt, M)
    return txt, M


def spar_rows(R, M):
    """Transformation rows giving (radial, tangential, axial) of every span node for each of the four spars."""
    o = R.o2n
    out, psi = [], []
    for foot, mid, a, pin in M.spars:
        er, et, ez = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])
        rows = []
        for n in [foot] + list(mid[1:-1:4]):
            sec = [o[n]] if n in R.rig else list(R.group[n][:4])
            W = np.zeros((3 * len(sec), 3))
            for i in range(len(sec)):
                W[3 * i:3 * i + 3] = np.array([er, et, ez]).T / len(sec)
            idx = np.array([3 * s + j for s in sec for j in range(3)])
            rows.append((R.T[idx], W))
        out.append(rows)
        psi.append(a)
    return out, np.array(psi)


def classify(R, M, w2, cc, om):
    """Complex modes: rotating-frame f, signed nodal diameter m (+1 forward, -1 backward w.r.t. spin +z, 0, 2)
    and stationary-frame frequency f + m Omega (for m = 0, +-1)."""
    f, V = qep(w2, cc, vectors=True)
    rows, psi = spar_rows(R, M)
    local = []
    for j in range(4):
        blk = []
        for T, W in rows[j]:
            blk.append(W.T @ (T @ R.Z))
        local.append(np.vstack(blk))
    local = np.array(local)                                   # 4, nloc, nmode
    u = local @ V
    out = []
    Om = abs(om) / 2 / math.pi
    s = 1 if om > 0 else -1
    for k, fk in enumerate(f):
        e = {}
        for m in (0, 1, -1, 2):
            c = (u[:, :, k] * np.exp(-1j * m * psi)[:, None]).sum(0)
            e[m] = float((abs(c) ** 2).sum())
        m = max(e, key=e.get)
        share = e[m] / sum(e.values())
        mm = m * s if abs(m) == 1 else m
        fs = abs(fk + mm * Om) if abs(m) == 1 else fk
        comp = (abs(u[:, :, k]) ** 2).sum(0)
        out.append(dict(fr=float(fk), n=mm, share=share, fs=float(fs),
                        rad=float(comp[0::3].sum() / comp.sum()), tan=float(comp[1::3].sum() / comp.sum()),
                        ax=float(comp[2::3].sum() / comp.sum())))
    return out


def run(deck_text, M, rpm, as_ccx=False, nev=16, circ_scale=1.0, extra_M=None, extra_K=None, extra_C=None, hook=None):
    R = Replica(deck_text, circ_scale=circ_scale)
    om = rpm * 2 * math.pi / 60
    R.static(om * om, cload=False)
    R.tangent()
    R.mass_matrix()
    if hook:
        hook(R, M, om)
    real = R.modes(nev)
    f = R.whirl(om, as_ccx=as_ccx)
    md = classify(R, M, R.w2, R.cc, om)
    return dict(R=R, real=real, f=f, modes=md)
