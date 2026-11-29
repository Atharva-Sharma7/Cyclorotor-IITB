"""Eccentric pre-set, loaded eccentricity e_eff(rpm) and limit (fold) speed, CAD v21.3 (task 2, 26 Nov 2026).

Pin force: the task-1 linkage model (../loads/linkage_model.py), mean force of the four rods on the eccentric pin
over a revolution, along (F_a) and across (F_c) the eccentric direction, as a function of e = |E_eff|, at
n_ref = 2505 rpm.  Every term (inertia, aero, friction) scales with n^2.  Aero from the e = 14 CFD, mapped by
blade azimuth at other e (approximation).

Equilibrium (vector, isotropic compliance c, pre-set E_set = (e_set, 0)):
    E_eff = E_set + c s F(E_eff),  s = (n / n_ref)^2
    -> along:  e = e_set cos(phi) + c s F_a(e);   across:  e_set sin(phi) = c s F_c(e)
    -> g(e) = e - c s F_a(e) - sqrt(e_set^2 - (c s F_c(e))^2) = 0; the operating point is the smallest root
       above the static setting; the limit (fold) speed is where that root disappears.
Compliance per support case (sources and derivation in README.md):
    c(k) = 1.01 * c_cage_rigid(Ø4) + A2 / k + c_frame + c_ecc_pin
with c_cage_rigid(Ø4) = 0.041576 - 0.008 - A2_deck/15000 - 0.00213 (project CalculiX value, window_v21.json,
minus its frame term, minus the 15 N/um spring term, minus the Ø2-pin artefact of audit A05), A2 = a1^2 + a2^2 the
exact rigid-body spring term of the two-bearing support, c_frame = 0.008 + 0.001 (window_v21.py; struts,
design_margin_study.md), c_ecc_pin = 0.00017 (Ø4 pin cantilever above the insert boss, hand formula).
Also reproduces the old project result (12.39 mm, fold 2980 rpm at +25 %) with the old inputs.
Usage: python -P -E -B limit_speed.py     -> limit_speed.json, eeff_vs_rpm.png (this folder)
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
LOADS = HERE.parent / "loads"
REPO = HERE.parents[3]
sys.path.insert(0, str(LOADS)); sys.path.insert(0, str(REPO))
import linkage_model as lm  # noqa: E402
import linkage_loads as ll  # noqa: E402

AERO = str(LOADS / "aero_og_prod_r2_h36.npz")
N_REF, N_OP, N_TOP, N_TARGET = 2505.0, 2495.0, 2505.0, 1.1 * 2505.0

# ------------------------------------------------------------------ compliance build-up (mm/N)
Z1, Z2 = 269.5, 339.5                     # 61804 centres: CART_Z0 267 + 2.5, span 70 (window_v21 s20x17_5_span70)


def spring_term(zbar):
    a1 = (Z2 - zbar) / (Z2 - Z1); a2 = (zbar - Z1) / (Z2 - Z1)
    return a1 * a1 + a2 * a2


A2_DECK = spring_term(-32.0)              # deck rod levels -24.5 .. -39.5
A2_CAD = spring_term(-33.0)               # CAD 684ZZ centres -25.5 .. -40.5
C_PROJECT_15 = 0.041576075642857147       # window_v21.json s20x17_5_span70 fold_at_2400 c_total (incl. C_FRAME)
C_FRAME_W, C_STRUTS = 0.008, 0.001
PIN_ARTEFACT = 0.00213                    # audit A05 (CalculiX replica); hand Euler-Bernoulli estimate in README
C_RIGID_D2 = C_PROJECT_15 - C_FRAME_W - A2_DECK / 15000.0
C_RIGID_D4 = C_RIGID_D2 - PIN_ARTEFACT
Z_SCALE = 1.01                            # CAD loads 1 mm lower than the deck: about +1 % (estimate, README)
C_ECC_PIN = None                          # computed below


def ecc_pin_compliance():
    """Mean deflection of the four MR84ZZ points of a Ø4 steel cantilever pin (fixed at the insert boss top,
    z -43) under four equal loads at h = 18, 13, 8, 3 mm, per newton of total load."""
    EI = 210000.0 * math.pi * 4.0 ** 4 / 64
    h = [18.0, 13.0, 8.0, 3.0]
    tot = 0.0
    for hi in h:
        for hj in h:
            lo, hi_ = min(hi, hj), max(hi, hj)
            tot += lo * lo * (3 * hi_ - lo) / (6 * EI)
    return tot / 16.0


C_ECC_PIN = ecc_pin_compliance()


def c_total(k_N_per_um):
    return Z_SCALE * C_RIGID_D4 + A2_CAD / (k_N_per_um * 1000.0) + C_FRAME_W + C_STRUTS + C_ECC_PIN


# ------------------------------------------------------------------ pin force curve
def fcurve(blade="SF16", mu=0.0, aero_factor=1.0, rod=115.08, e_grid=None):
    e_grid = np.round(np.arange(8.0, 19.901, 0.05), 3) if e_grid is None else e_grid
    Fa, Fc, ok = [], [], []
    for e in e_grid:
        try:
            k, body, rodb, src, bl, rot = ll.run_case(lm.Geometry(L=rod, e=float(e)), blade, N_REF, mu,
                                                      AERO if aero_factor else None, aero_factor)
            Fa.append(float(rot["Fpin"][0].mean())); Fc.append(float(rot["Fpin"][1].mean())); ok.append(True)
        except (ValueError, FloatingPointError):
            Fa.append(np.nan); Fc.append(np.nan); ok.append(False)
    e_grid = np.asarray(e_grid)[np.array(ok)]
    return e_grid, np.array(Fa)[np.array(ok)], np.array(Fc)[np.array(ok)]


# ------------------------------------------------------------------ equilibrium solver
class Curve:
    def __init__(self, e, Fa, Fc, n_ref=N_REF):
        self.e, self.Fa, self.Fc, self.n_ref = e, Fa, Fc, n_ref
        self.ef = np.arange(e[0], e[-1] + 1e-9, 0.002)
        self.Faf = np.interp(self.ef, e, Fa); self.Fcf = np.interp(self.ef, e, Fc)

    def g(self, e_set, c, n):
        s = (n / self.n_ref) ** 2
        cc = c * s * self.Fcf
        rad = e_set ** 2 - cc ** 2
        return self.ef - c * s * self.Faf - np.sqrt(np.maximum(rad, 0.0))

    def eq(self, e_set, c, n):
        """Smallest root of g above the static setting (stable branch), or None (no equilibrium)."""
        gg = self.g(e_set, c, n)
        start = np.searchsorted(self.ef, e_set - 1e-12)
        start = max(start - 1, 0)
        idx = np.nonzero((gg[start:-1] <= 0) & (gg[start + 1:] > 0))[0]
        if gg[start] > 0:
            return float(self.ef[start])
        if len(idx) == 0:
            return None
        i = start + idx[0]
        t = -gg[i] / (gg[i + 1] - gg[i])
        return float(self.ef[i] + t * (self.ef[i + 1] - self.ef[i]))

    def phi_deg(self, e_set, c, n, e):
        s = (n / self.n_ref) ** 2
        return math.degrees(math.asin(c * s * float(np.interp(e, self.ef, self.Fcf)) / e_set))

    def e_set_for(self, e_target, c, n):
        s = (n / self.n_ref) ** 2
        Fa = float(np.interp(e_target, self.ef, self.Faf)); Fc = float(np.interp(e_target, self.ef, self.Fcf))
        return math.hypot(e_target - c * s * Fa, c * s * Fc)

    def fold(self, e_set, c, lo=0.0, hi=6000.0):
        if self.eq(e_set, c, hi) is not None:
            return None
        if self.eq(e_set, c, lo + 1.0) is None:
            return lo
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if self.eq(e_set, c, mid) is None:
                hi = mid
            else:
                lo = mid
        return lo

    def loop_gain(self, c, n, e):
        s = (n / self.n_ref) ** 2
        return c * s * float(np.interp(e, self.ef, np.gradient(self.Faf, self.ef)))


# ------------------------------------------------------------------ old project reproduction
def old_project():
    """post_final.fcurve / post_netload.equilibrium with the old inputs: LOAD-1, v19 blade 14.5 g, other v18
    masses, no aero, |mean F| at 2290 rpm; c = 0.043 mm/N; rated 2490 rpm.  Expected 12.39 mm and 2980 rpm."""
    from tools.cyclo import vectoring as v
    G19 = v.GEOM.with_(m_blade=0.0145)
    E = np.arange(10.0, 19.51, 0.25)
    F = np.array([v.load_summary(v.link_loads(g=G19.with_(e=e / 1000), rpm=2290.0, aero=False))["F_pin_mean"]
                  for e in E])
    cur = Curve(E, F, np.zeros_like(F), n_ref=2290.0)
    c = 0.043
    es = cur.e_set_for(14.0, c, 2490.0)
    # the project's own grid-based fold (5 rpm steps, e grid to 19.5 mm), re-implemented
    def eq_proj(e_set, cc, rpm):
        s = (rpm / 2290.0) ** 2
        ee = np.arange(e_set, E[-1] + 1e-9, 0.01)
        gg = ee - e_set - cc * np.interp(ee, E, F) * s
        idx = np.nonzero(gg >= 0)[0]
        return None if len(idx) == 0 else ee[idx[0]]
    fold_proj = lambda e_set, cc: next((float(r - 5) for r in np.arange(300, 3001, 5) if eq_proj(e_set, cc, r) is None), None)
    return dict(F14=float(np.interp(14.0, E, F)), e_set=es, fold_nominal_project_method=fold_proj(es, c),
                fold125_project_method=fold_proj(es, 1.25 * c), fold125_this_solver=cur.fold(es, 1.25 * c),
                fold_nominal_this_solver=cur.fold(es, c), expected=dict(e_set=12.393, fold=None, fold125=2980.0))


# ------------------------------------------------------------------ main
def main():
    out = dict(compliance=dict(C_PROJECT_15=C_PROJECT_15, C_FRAME_W=C_FRAME_W, C_STRUTS=C_STRUTS, A2_DECK=A2_DECK,
                               A2_CAD=A2_CAD, PIN_ARTEFACT=PIN_ARTEFACT, C_RIGID_D2=C_RIGID_D2, C_RIGID_D4=C_RIGID_D4,
                               Z_SCALE=Z_SCALE, C_ECC_PIN=C_ECC_PIN,
                               cases={str(k): c_total(k) for k in (7.5, 15.0, 30.0)}))
    out["old_project_reproduction"] = old_project()
    curves = {}
    for name, (bc, mu, af) in {"SF16_mu0_a1": ("SF16", 0.0, 1.0), "SF16_mu0.09_a1": ("SF16", 0.09, 1.0),
                               "SF16_mu0_a1.25": ("SF16", 0.0, 1.25), "SF16_mu0_a0": ("SF16", 0.0, 0.0),
                               "U16_mu0_a1": ("U16", 0.0, 1.0), "SF14_mu0_a1": ("SF14", 0.0, 1.0)}.items():
        e, Fa, Fc = fcurve(bc, mu, af)
        curves[name] = Curve(e, Fa, Fc)
        out.setdefault("fcurves", {})[name] = dict(e=e.tolist(), Fa=Fa.tolist(), Fc=Fc.tolist(),
                                                   F14=[float(np.interp(14.0, e, Fa)), float(np.interp(14.0, e, Fc))],
                                                   e_max=float(e[-1]))
    res = []
    for cname, cur in curves.items():
        for k in (7.5, 15.0, 30.0):
            c = c_total(k)
            for et in (14.0, 14.4):
                es = cur.e_set_for(et, c, N_OP)
                row = dict(curve=cname, k=k, c=c, e_target_2495=et, e_set=es,
                           e_eff_2505=cur.eq(es, c, N_TOP), loop_gain_2495=cur.loop_gain(c, N_OP, et),
                           phi_2495_deg=cur.phi_deg(es, c, N_OP, et),
                           fold_nominal=cur.fold(es, c),
                           fold_c125_untrimmed=cur.fold(es, 1.25 * c),
                           fold_c125_retrimmed=cur.fold(cur.e_set_for(et, 1.25 * c, N_OP), 1.25 * c),
                           e_set_c125=cur.e_set_for(et, 1.25 * c, N_OP),
                           e_eff_2495_c125_untrimmed=cur.eq(es, 1.25 * c, N_OP),
                           fold_c075_untrimmed=cur.fold(es, 0.75 * c),
                           e_eff_2495_c075_untrimmed=cur.eq(es, 0.75 * c, N_OP),
                           e_eff_static_set_124=None)
                res.append(row)
        # the drawing pre-set 12.4 mm (left as drawn), nominal and +25 %
        for k in (7.5, 15.0, 30.0):
            c = c_total(k)
            res.append(dict(curve=cname, k=k, c=c, e_target_2495=None, e_set=12.4, e_eff_2505=cur.eq(12.4, c, N_TOP),
                            e_eff_2495=cur.eq(12.4, c, N_OP), fold_nominal=cur.fold(12.4, c),
                            fold_c125_untrimmed=cur.fold(12.4, 1.25 * c), e_eff_2495_c125=cur.eq(12.4, 1.25 * c, N_OP)))
    out["results"] = res
    # requirement search: compliance that meets 2756 rpm at e_eff 14.4 (trimmed), per curve
    req = {}
    for cname, cur in curves.items():
        def fold_at(c, et=14.4):
            return cur.fold(cur.e_set_for(et, c, N_OP), c) or 1e9
        lo, hi = 0.005, 0.2
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if fold_at(mid) >= N_TARGET:
                lo = mid
            else:
                hi = mid
        req[cname] = dict(c_max_for_2756_trimmed_14p4=lo, c_max_for_2756_trimmed_14p0=None)
        lo, hi = 0.005, 0.2
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if fold_at(mid, 14.0) >= N_TARGET:
                lo = mid
            else:
                hi = mid
        req[cname]["c_max_for_2756_trimmed_14p0"] = lo
    out["requirement"] = req
    (HERE / "limit_speed.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out["compliance"], indent=1))
    print("old project:", json.dumps(out["old_project_reproduction"], indent=1))
    for cname in curves:
        print(cname, "F(14) =", ["%.2f" % x for x in out["fcurves"][cname]["F14"]], "e_max", out["fcurves"][cname]["e_max"])
    for r in res:
        if r.get("e_target_2495") is not None:
            print("%-15s k %4.1f c %.5f e_t %.1f e_set %.3f  fold %s  +25%% untrim %s retrim %s (e_set %.3f)  gain %.3f phi %.1f" % (
                r["curve"], r["k"], r["c"], r["e_target_2495"], r["e_set"], fmt(r["fold_nominal"]),
                fmt(r["fold_c125_untrimmed"]), fmt(r["fold_c125_retrimmed"]), r["e_set_c125"], r["loop_gain_2495"],
                r["phi_2495_deg"]))
        else:
            print("%-15s k %4.1f set 12.4: e(2495) %s  fold %s  +25%% %s  e(2495,+25%%) %s" % (
                r["curve"], r["k"], fmt(r["e_eff_2495"], 3), fmt(r["fold_nominal"]), fmt(r["fold_c125_untrimmed"]),
                fmt(r["e_eff_2495_c125"], 3)))
    print(json.dumps(req, indent=1))
    plot(curves, out)


def fmt(x, d=0):
    return "none" if x is None else ("%.*f" % (d, x))


def plot(curves, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, INK2, SURF, GRID = "#0b0b0b", "#52514e", "#fcfcfb", "#e4e3df"
    COL = {7.5: "#2a78d6", 15.0: "#eb6834", 30.0: "#1baf7a"}
    cur = curves["SF16_mu0_a1"]
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8), facecolor=SURF)
    for ax in axs:
        ax.set_facecolor(SURF)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(colors=INK2, labelsize=8); ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax = axs[0]
    for k in (7.5, 15.0, 30.0):
        c = c_total(k)
        es = cur.e_set_for(14.4, c, N_OP)
        fd = cur.fold(es, c) or 6000
        n = np.arange(0, min(fd, 3400) + 1, 5.0)
        ax.plot(n, [cur.eq(es, c, x) or np.nan for x in n], color=COL[k], lw=2,
                label="%g N/µm, c %.4f mm/N: pre-set %.2f mm, limit %s rpm" % (k, c, es, fmt(cur.fold(es, c))))
        es2 = cur.e_set_for(14.4, 1.25 * c, N_OP)
        fd2 = cur.fold(es2, 1.25 * c) or 6000
        n2 = np.arange(0, min(fd2, 3400) + 1, 5.0)
        ax.plot(n2, [cur.eq(es2, 1.25 * c, x) or np.nan for x in n2], color=COL[k], lw=1.5, ls="--",
                label="  +25 %% compliance, re-trimmed (pre-set %.2f mm): limit %s rpm" % (es2, fmt(fd2)))
    ax.axvspan(2485, 2505, color="#d9d8d3", alpha=0.6, lw=0)
    ax.text(2480, 10.15, "governed band 2485-2505", fontsize=7, color=INK2, rotation=90, va="bottom", ha="right")
    ax.axvline(N_TARGET, color=INK2, lw=0.8, ls=":")
    ax.text(N_TARGET + 8, 10.15, "2756 = 1.1 x 2505", fontsize=7, color=INK2, rotation=90, va="bottom")
    ax.axhspan(14.0, 14.4, color="#d9d8d3", alpha=0.5, lw=0)
    ax.set_xlim(0, 3400); ax.set_ylim(10, 20)
    ax.set_xlabel("rotor speed (rpm)", fontsize=8.5, color=INK2); ax.set_ylabel("loaded eccentricity e_eff (mm)", fontsize=8.5, color=INK2)
    ax.set_title("e_eff vs rpm, pre-set for 14.4 mm at 2495 rpm (trim-window top), SF16 blade, aero x1.0", fontsize=9, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=6.8, loc="upper left")
    ax = axs[1]
    for nm, col in (("SF16_mu0_a1", "#2a78d6"), ("U16_mu0_a1", "#eb6834"), ("SF14_mu0_a1", "#1baf7a")):
        f = out["fcurves"][nm]
        ax.plot(f["e"], f["Fa"], color=col, lw=2, label=nm.replace("_mu0_a1", "") + " along slot")
    f = out["fcurves"]["SF16_mu0_a1"]
    ax.plot(f["e"], f["Fc"], color="#eda100", lw=2, label="SF16 across slot")
    ax.set_xlim(8, 20); ax.set_ylim(-60, 300)
    ax.axvline(14.0, color=INK2, lw=0.8, ls=":")
    ax.set_xlabel("eccentricity e (mm)", fontsize=8.5, color=INK2); ax.set_ylabel("mean pin force at 2505 rpm (N)", fontsize=8.5, color=INK2)
    ax.set_title("Mean eccentric-pin force vs e (rod 115.08 mm; toggle at 19.92 mm)", fontsize=9, loc="left", color=INK)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "eeff_vs_rpm.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
