"""Gyroscopic eigen-analysis, mode classification, Campbell data, separation margins and run-up crossings for the
v21.3 rotor model (build_v21_3.py).  Rotor sense: clockwise seen from +z (CAD, CFD, LOAD-1), so Om_s = -|Om|.

Each mode shape is split into its nodal-diameter (ND) content over the four blades (discrete Fourier transform of the
spar-node displacements in local radial / tangential / axial components).  Every component with a significant share
is reported with the frequency at which a stationary observer (bearings, frame) sees it:
  W  : ND 1 (whirl: cage tilt / translation with shaft bending); f_s = |f_r + Om_s/2pi| or |f_r - Om_s/2pi| from the
       rotation sense of the shaft (or cage) motion in the rotating frame; F / B = whirl with / against the spin.
  T0 / A0 / R0 : ND 0 (all blades in phase), dominated by tangential (torsion), axial or radial motion; f_s = f_r.
  D2 : ND 2 (no net hub force or moment); the rotating-frame frequency f_r is reported, flagged, because it is only
       excited by blade loads of order 2, 6, ... in the rotating frame.
Near-coincident modes of different ND families can mix (the four rod planes make the rotor slightly asymmetric);
the component bookkeeping keeps both parts of such a mode.
"""
from __future__ import annotations

import math

import numpy as np

TAU = 2 * math.pi
BAND = (2485.0, 2505.0)
ORDERS = (1, 2, 3, 4)
SIG = 0.10          # share above which a component counts for margins
DOM = 0.30          # share above which a component is plotted / used for crossings


def classify(m, om_s, w, Y, fmax_hz=400.0):
    sel = np.where(w / TAU <= fmax_hz)[0]
    q = m.full_shapes(Y[:, sel])
    sh = np.array(m.sets["shaft"])
    psi = np.array(m.sets["psi"])
    spars = m.sets["spars"]
    nsp = min(len(s) for s in spars)
    out = []
    for c, k in enumerate(sel):
        v = q[:, c]
        px, py = v[6 * sh], v[6 * sh + 1]
        cp = float((abs(px + 1j * py) ** 2).sum())
        cm = float((abs(px - 1j * py) ** 2).sum())
        U = np.zeros((4, nsp, 3), complex)
        for j, (s, ps) in enumerate(zip(spars, psi)):
            er = np.array([math.cos(ps), math.sin(ps), 0.0])
            et = np.array([-math.sin(ps), math.cos(ps), 0.0])
            idx = np.array(s[:nsp])
            u = np.c_[v[6 * idx], v[6 * idx + 1], v[6 * idx + 2]]
            U[j] = np.c_[u @ er, u @ et, u[:, 2]]
        Cm = [(U * np.exp(-1j * nd * psi)[:, None, None]).sum(0) for nd in range(4)]
        E = np.array([float((abs(x) ** 2).sum()) for x in Cm])
        Et = E.sum() + 1e-300
        shaft_share = (cp + cm) / ((cp + cm) + float((abs(U) ** 2).sum()) / 4 + 1e-300)
        f_r = w[k] / TAU
        comps = []
        e1 = (E[1] + E[3]) / Et
        if e1 > 0.02:
            # sense of the ND1 motion in the rotating frame: shaft if it moves, else the blades (E1 <-> C-, E3 <-> C+)
            if shaft_share > 0.05:
                plus = cp >= cm
            else:
                plus = E[3] >= E[1]
            rate = w[k] + om_s if plus else om_s - w[k]
            comps.append(dict(cls="W", dir=("F" if rate * om_s > 0 else "B") if om_s != 0 else "F",
                              f_s=abs(rate) / TAU, share=e1))
        if E[0] / Et > 0.02:
            comp = (abs(Cm[0]) ** 2).sum(0)
            comps.append(dict(cls=("R0", "T0", "A0")[int(np.argmax(comp))], dir="0", f_s=f_r, share=E[0] / Et))
        if E[2] / Et > 0.02:
            comps.append(dict(cls="D2", dir="2", f_s=f_r, share=E[2] / Et))
        comps.sort(key=lambda d: -d["share"])
        out.append(dict(f_r=f_r, E=(E / Et).round(4).tolist(), shaft_share=shaft_share, comps=comps,
                        cls=comps[0]["cls"], dir=comps[0]["dir"], f_s=comps[0]["f_s"]))
    return out


def sweep(m, rpms, nb=120, fmax_hz=400.0, bound=True):
    """Campbell sweep on a fixed Ritz basis (modes at 0 and at the top speed). Returns rows per speed."""
    om_top = -max(rpms) * TAU / 60
    m.basis([0.0, om_top], nb)
    rows = []
    for rpm in rpms:
        om = -rpm * TAU / 60
        w, Y = m.solve_reduced(om)
        modes = classify(m, om, w, Y, fmax_hz)
        row = dict(rpm=rpm, modes=modes)
        if bound:
            lam = np.clip(m.real_reduced(om), 0.0, None)     # a free drive (pulley unlocked) has a rigid rotation mode
            O = abs(om)
            lo = np.sqrt(O * O + lam) - O
            hi = np.sqrt(O * O + lam) + O
            nck = min(len(w), 40)
            ok_first = bool(w[0] >= lo[0] * (1 - 1e-9))
            ok_all = bool(np.all((w[:nck] >= lo[:nck] * (1 - 1e-9)) & (w[:nck] <= hi[:nck] * (1 + 1e-9))))
            Gr = om * 0.5 * (m.Gr1 - m.Gr1.T)
            gnorm = float(np.abs(np.linalg.eigvals(Gr)).max() / (2 * O)) if O > 0 else 0.0
            row["bound"] = dict(f1=w[0] / TAU, f1_lower=lo[0] / TAU, f_real_min=math.sqrt(lam[0]) / TAU,
                                first_ok=ok_first, all_ok=ok_all, G_norm_over_2Om=gnorm)
        rows.append(row)
    return rows


def entries(row, smin):
    out = []
    for i, d in enumerate(row["modes"]):
        for c in d["comps"]:
            if c["share"] >= smin:
                out.append(dict(mode=i, cls=c["cls"], dir=c["dir"], f_s=c["f_s"], share=c["share"], f_r=d["f_r"]))
    return out


def fam(e):
    return e["cls"] + (e["dir"] if e["cls"] == "W" else "")


def margins(rows, band=BAND, fmax=260.0, ref_rpm=2495.0):
    """Worst separation |f - kP| / kP over the band for every significant component present at the reference speed."""
    br = [r for r in rows if band[0] - 1e-6 <= r["rpm"] <= band[1] + 1e-6]
    ref = min(br, key=lambda r: abs(r["rpm"] - ref_rpm))
    out = {}
    counts = {}
    for e in sorted(entries(ref, SIG), key=lambda e: e["f_s"]):
        if e["f_s"] > fmax:
            continue
        name = fam(e)
        counts[name] = counts.get(name, 0) + 1
        key = "%s%d" % (name, counts[name])
        pts = []
        for r in br:
            cand = [x for x in entries(r, 0.05) if fam(x) == name]
            if not cand:
                continue
            x = min(cand, key=lambda x: abs(x["f_s"] - e["f_s"]))
            if abs(x["f_s"] - e["f_s"]) < 3.0:
                pts.append((r["rpm"], x["f_s"]))
        p = np.array(sorted(pts))
        sep = {}
        for k in ORDERS:
            ex = k * p[:, 0] / 60.0
            dl = p[:, 1] - ex
            sep[k] = 0.0 if (dl.min() < 0 < dl.max()) else float((abs(dl) / ex).min() * 100)
        out[key] = dict(f2495=e["f_s"], f_r=e["f_r"], share=e["share"], f_band=(float(p[:, 1].min()), float(p[:, 1].max())),
                        sep=sep, frame=("rotating" if e["cls"] == "D2" else "stationary"))
    return out


def crossings(rows, rpm_max=2756.0, fmax=260.0):
    """Run-up crossings of 1P..4P (components with share >= DOM, matched between speeds by family and frequency)."""
    rows = sorted(rows, key=lambda r: r["rpm"])
    out = []
    for r0, r1 in zip(rows[:-1], rows[1:]):
        e1s = entries(r1, DOM)
        for e0 in entries(r0, DOM):
            if e0["f_s"] > fmax or e0["cls"] == "D2":
                continue
            cand = [x for x in e1s if fam(x) == fam(e0)]
            if not cand:
                continue
            e1 = min(cand, key=lambda x: abs(x["f_s"] - e0["f_s"]))
            if abs(e1["f_s"] - e0["f_s"]) > 5.0:
                continue
            for k in ORDERS:
                g0 = e0["f_s"] - k * r0["rpm"] / 60
                g1 = e1["f_s"] - k * r1["rpm"] / 60
                if g0 * g1 < 0 or g0 == 0:
                    t = g0 / (g0 - g1)
                    rpm = r0["rpm"] + t * (r1["rpm"] - r0["rpm"])
                    if 0 < rpm <= rpm_max:
                        out.append(dict(family=fam(e0), order=k, rpm=float(rpm),
                                        f_hz=float(e0["f_s"] + t * (e1["f_s"] - e0["f_s"]))))
    # merge duplicates (both parts of a mixed pair, or neighbouring matches)
    out.sort(key=lambda d: (d["family"], d["order"], d["rpm"]))
    merged = []
    for d in out:
        if merged and merged[-1]["family"] == d["family"] and merged[-1]["order"] == d["order"] and abs(merged[-1]["rpm"] - d["rpm"]) < 15:
            continue
        merged.append(d)
    return sorted(merged, key=lambda d: d["rpm"])


def campbell_points(rows, smin=DOM):
    """(family, rpm, f_s, share) for plotting."""
    pts = []
    for r in rows:
        for e in entries(r, smin):
            pts.append((fam(e), r["rpm"], e["f_s"], e["share"]))
    return pts
