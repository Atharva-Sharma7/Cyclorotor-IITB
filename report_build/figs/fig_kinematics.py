"""Kinematics figures: N1 (how the rotor makes thrust), N10 (linkage geometry), N11 (pitch schedule and
parameter sweeps), N12 (thrust steering). Display frame: thrust axis up, rotor turns clockwise.
Blade position psi is measured from the top of the orbit in the direction of rotation (module az = -psi)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "figs"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402

import facts as F  # noqa: E402
from frames import to_display  # noqa: E402
from kin import GEOM, pitch_deg, vec  # noqa: E402
from style import PALETTE as P, SERIES, save, setup  # noqa: E402

R, A, L, E, C = GEOM.R, GEOM.a, GEOM.L, GEOM.e, GEOM.c
OMEGA = 2284 * 2 * math.pi / 60


def naca(n=50):
    x = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    yt = 5 * 0.15 * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    return np.concatenate([x, x[::-1]]), np.concatenate([yt, -yt[::-1]])


def blade_outline(az, g=GEOM):
    """Display-frame outline of the blade at module azimuth az (LE along the crank, pivot at 25 % chord)."""
    th = math.radians(pitch_deg(np.array([az]), g)[0])
    tg = az - math.pi / 2                                  # direction of motion, clockwise rotor
    u = np.array([math.cos(tg + th), math.sin(tg + th)])   # towards the leading edge
    nrm = np.array([-u[1], u[0]])
    xs, ys = naca()
    piv = np.array([R * math.cos(az), R * math.sin(az)])
    s = (0.25 - xs) * C                                    # distance along u from the pivot (LE at +0.25c)
    pts = piv[None, :] + s[:, None] * u[None, :] + (ys * C)[:, None] * nrm[None, :]
    X, Y = to_display(pts[:, 0], pts[:, 1])
    return np.column_stack([X, Y]), th


def phase_forces(psis, half=4.0):
    """Mean blade force (module frame) at blade positions psis [deg], pooled over the 4 blades, last 2 turns."""
    b = pd.read_csv(ROOT / "data" / "forces" / "og_prod_blades.csv")
    b = b[b["t"] > b["t"].iloc[-1] - 2 * 60 / 2284]
    az0 = {1: 0.0, 2: 90.0, 3: 180.0, 4: 270.0}
    rows = []
    for j in range(1, 5):
        psi = np.mod(np.degrees(OMEGA * b["t"].to_numpy()) - az0[j], 360)
        rows.append(pd.DataFrame({"psi": psi, "Fx": b[f"Fx{j}"], "Fy": b[f"Fy{j}"]}))
    d = pd.concat(rows)
    out = []
    for p in psis:
        dd = np.abs((d["psi"] - p + 180) % 360 - 180)
        m = dd < half
        out.append((d.loc[m, "Fx"].mean(), d.loc[m, "Fy"].mean()))
    return np.array(out)


def n1():
    fig, ax = plt.subplots(figsize=(6.0, 6.75))
    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(R * np.cos(th), R * np.sin(th), color=P["grey"], lw=0.8, ls="--")
    psis = np.arange(0, 360, 30)
    forces = phase_forces(psis)
    k = 0.0042                                              # m per N
    for psi, (fx, fy) in zip(psis, forces):
        az = math.radians(-psi)
        poly, thp = blade_outline(az)
        ax.add_patch(Polygon(poly, fc="#9AA9B8", ec=P["ink"], lw=0.6))
        px, py = to_display(np.array([R * math.cos(az)]), np.array([R * math.sin(az)]))
        fX, fY = to_display(np.array([fx]), np.array([fy]))
        ax.annotate("", xy=(px[0] + k * fX[0], py[0] + k * fY[0]), xytext=(px[0], py[0]),
                    arrowprops=dict(arrowstyle="-|>", color=P["vermillion"], lw=1.4, mutation_scale=9))
        rlab = R + 0.047
        lx, ly = to_display(np.array([rlab * math.cos(az)]), np.array([rlab * math.sin(az)]))
        ax.text(lx[0], ly[0], f"ψ {psi}°\nθ {math.degrees(thp):+.0f}°".replace("-", "−"), fontsize=6.6,
                ha="center", va="center", color=P["ink"])
    tx, ty = to_display(np.array([F.v("T2D_2284") * 0.0 + 12.85]), np.array([2.06]))
    s = 0.0085
    ax.annotate("", xy=(s * tx[0], s * ty[0]), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=P["blue"], lw=2.6, mutation_scale=16))
    # the leader runs through the gap between the ψ 300° and ψ 330° labels to a point on the blue arrow
    ax.annotate("net rotor force\n(" + F.t("tilt_2284") + " off vertical,\n13.0 N 2D-equivalent)",
                xy=(-0.0120, 0.0749), xytext=(-0.125, 0.116), fontsize=7.0, ha="right", va="center",
                multialignment="left", color=P["blue"],
                arrowprops=dict(arrowstyle="-", color=P["blue"], lw=0.6, relpos=(1.0, 0.5), shrinkA=2, shrinkB=0))
    ax.annotate("", xy=(0.1 + k * 10, -0.205), xytext=(0.1, -0.205),
                arrowprops=dict(arrowstyle="-|>", color=P["vermillion"], lw=1.4, mutation_scale=9))
    ax.text(0.1, -0.196, "10 N on one blade", fontsize=6.8, color=P["ink"])
    # downwash: below the ψ 180° label, opposite to the net force (9.1° from the vertical)
    ax.annotate("", xy=(0.0132, -0.2333), xytext=(0.004, -0.176),
                arrowprops=dict(arrowstyle="-|>", color=P["sky"], lw=2.0, mutation_scale=14))
    ax.text(0.026, -0.212, "downwash", fontsize=7.5, color=P["ink"])
    ax.annotate("", xy=(0.075, 0.172), xytext=(-0.06, 0.18),
                arrowprops=dict(arrowstyle="-|>", color=P["ink"], lw=1.0, connectionstyle="arc3,rad=-0.2"))
    ax.text(-0.075, 0.195, "rotation (clockwise, 2284 rpm)", fontsize=7.5, color=P["ink"])
    ax.set_xlim(-0.2, 0.2); ax.set_ylim(-0.245, 0.22); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Blades at 12 positions with their four-bar pitch θ and the mean CFD force on a blade there\n"
                 "(red arrows: 2D CFD at 2284 rpm, mean of the last two turns, 2D-equivalent for 250 mm span)",
                 fontsize=8.5, loc="left")
    return save(fig, "N1_orbit")


def n10():
    fig, ax = plt.subplots(figsize=(5.6, 5.8))
    th = np.linspace(0, 2 * np.pi, 300)
    ax.plot(R * np.cos(th), R * np.sin(th), color=P["grey"], lw=0.8, ls="--")
    for psi in (0, 90, 180, 270):
        poly, _ = blade_outline(math.radians(-psi - 60))
        ax.add_patch(Polygon(poly, fc="#E2E7EC", ec="#B0B8C0", lw=0.5))
    az = math.radians(-60.0)
    poly, thp = blade_outline(az)
    ax.add_patch(Polygon(poly, fc="#9AA9B8", ec=P["ink"], lw=0.8))
    beta = float(vec.fourbar(GEOM).crank_angle(np.array([az]))[0])
    Pm = np.array([R * math.cos(az), R * math.sin(az)])
    Cm = Pm + A * np.array([math.cos(beta), math.sin(beta)])
    Em = np.array([E, 0.0])
    D = lambda q: np.array(to_display(np.array([q[0]]), np.array([q[1]]))).ravel()  # noqa: E731
    O, Pd, Cd, Ed = D([0, 0]), D(Pm), D(Cm), D(Em)
    links = [(O, Ed, P["green"], f"e = {E * 1000:.0f} mm"), (O, Pd, P["grey"], f"R = {R * 1000:.0f} mm"),
             (Pd, Cd, P["vermillion"], f"crank a = {A * 1000:.0f} mm"), (Cd, Ed, P["blue"], f"rod L = {L * 1000:.2f} mm")]
    for a_, b_, col, lab in links:
        ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color=col, lw=2.2, solid_capstyle="round")
    for q, name in ((O, "O"), (Pd, "P (pivot)"), (Cd, "C"), (Ed, "E (eccentric pin)")):
        ax.plot(*q, "o", ms=5, color=P["ink"])
    ax.text(O[0] - 0.012, O[1] - 0.012, "O", fontsize=8)
    ax.text(Ed[0] - 0.047, Ed[1] + 0.006, "E (eccentric pin)", fontsize=7.5)
    ax.text(Pd[0] - 0.03, Pd[1] + 0.006, "P (pivot)", fontsize=7.5)
    ax.text(Cd[0] + 0.004, Cd[1] - 0.009, "C (crank pin)", fontsize=7.5)
    mid = lambda a_, b_: (a_ + b_) / 2  # noqa: E731
    for (a_, b_, col, lab), off in zip(links, [(-0.042, -0.006), (-0.012, -0.022), (0.006, 0.006), (-0.03, 0.014)]):
        m = mid(a_, b_)
        ax.text(m[0] + off[0], m[1] + off[1], lab, fontsize=7.5, color=P["ink"],
                bbox=dict(fc="white", ec=col, lw=0.6, pad=1.2, alpha=0.9))
    tgd = D(Pm + 0.05 * np.array([math.cos(az - math.pi / 2), math.sin(az - math.pi / 2)]))
    ax.plot([Pd[0], tgd[0]], [Pd[1], tgd[1]], color=P["ink"], ls=":", lw=1)
    ax.text(tgd[0] + 0.002, tgd[1] - 0.008, "tangent\n(direction of motion)", fontsize=6.8)
    ax.text(Pd[0] + 0.02, Pd[1] + 0.03, f"θ = {math.degrees(thp):+.1f}°\n(chord vs tangent)", fontsize=7.5)
    ax.plot([0, 0], [0, R], color=P["ink"], lw=0.6, ls="--")
    ax.text(0.004, R + 0.004, "ψ = 0 (thrust axis)", fontsize=7.2)
    ax.text(0.015, 0.08, "ψ = 60°", fontsize=7.5)
    ax.set_xlim(-0.06, 0.175); ax.set_ylim(-0.04, 0.15); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Four-bar pitch linkage of one blade (design dimensions, e = 14 mm)", fontsize=8.5, loc="left")
    return save(fig, "N10_linkage")


def pitch_curve(g=GEOM, n=1441):
    """Pitch over one turn; NaN where the linkage cannot close (that combination is not buildable)."""
    psi = np.linspace(0, 360, n)
    try:
        return psi, pitch_deg(np.radians(-psi), g)
    except ValueError:
        return psi, np.full_like(psi, np.nan)


def n11():
    fig = plt.figure(figsize=(6.8, 6.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.42, wspace=0.28)
    ax = fig.add_subplot(gs[0, :])
    psi, thv = pitch_curve()
    # least-squares first harmonic of the actual schedule ("pure sinusoid of the same amplitude")
    M = np.column_stack([np.ones_like(psi), np.cos(np.radians(psi)), np.sin(np.radians(psi))])
    coef, *_ = np.linalg.lstsq(M, thv, rcond=None)
    ax.plot(psi, M @ coef, color=P["grey"], lw=1.2, ls="--", label="first-harmonic sinusoid")
    ax.plot(psi, thv, color=P["blue"], lw=2, label="four-bar schedule, e = 14 mm (design)")
    for x in (90, 180, 270):
        ax.axvline(x, color=P["ink"], lw=0.6, ls=":")
    imax, imin = np.argmax(thv), np.argmin(thv)
    ax.annotate(f"{thv[imax]:+.2f}° at ψ = {psi[imax]:.0f}°", xy=(psi[imax], thv[imax]), xytext=(250, 47),
                fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6, color=P["ink"]))
    ax.annotate(f"{thv[imin]:+.2f}° at ψ = {psi[imin]:.0f}°", xy=(psi[imin], thv[imin]), xytext=(205, -33),
                fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6, color=P["ink"]))
    ax.set_xlim(0, 360); ax.set_xticks(range(0, 361, 45)); ax.set_ylim(-35, 52)
    ax.set_xlabel("blade position ψ from the top of the orbit, in the direction of rotation (°)")
    ax.set_ylabel("pitch θ (°), nose-out positive")
    ax.set_title("(a) Pitch against blade position (the other three blades follow 90° apart)", loc="left")
    ax.legend(fontsize=7.2, loc="upper center")
    ax = fig.add_subplot(gs[1, 0])
    es = np.linspace(0.008, 0.016, 17)
    for k, a in enumerate((0.022, 0.025, 0.028)):
        tops, bots = [], []
        for e in es:
            _, th_ = pitch_curve(GEOM.with_(a=a, e=e), 721)
            tops.append(th_.max()); bots.append(th_.min())
        ax.plot(es * 1000, tops, color=SERIES[k], lw=1.8, label=f"crank {a * 1000:.0f} mm")
        ax.plot(es * 1000, bots, color=SERIES[k], lw=1.8, ls="--")
    ax.plot([14, 14], [45.70, -27.13], "o", color=P["ink"], ms=5, label="design (e 14, crank 25)")
    ax.set_xlabel("eccentricity e (mm)"); ax.set_ylabel("top (solid) / bottom (dashed) pitch (°)")
    ax.set_title(f"(b) Pitch limits vs e, rod {L * 1000:.2f} mm", loc="left", fontsize=8.5)
    ax.legend(fontsize=6.8, loc="center right")
    ax = fig.add_subplot(gs[1, 1])
    cos_g0 = (L ** 2 - R ** 2 - A ** 2) / (2 * R * A)          # keeps the e = 0 pitch at the design value
    av = np.linspace(0.018, 0.032, 15)
    for k, e in enumerate((0.012, 0.014, 0.016)):
        tops, bots = [], []
        for a in av:
            Lr = math.sqrt(R ** 2 + a ** 2 + 2 * R * a * cos_g0)
            _, th_ = pitch_curve(GEOM.with_(a=a, L=Lr, e=e), 721)
            tops.append(th_.max()); bots.append(th_.min())
        ax.plot(av * 1000, tops, color=SERIES[k], lw=1.8, label=f"e = {e * 1000:.0f} mm")
        ax.plot(av * 1000, bots, color=SERIES[k], lw=1.8, ls="--")
    ax.plot([25], [45.70], "o", color=P["ink"], ms=5); ax.plot([25], [-27.13], "o", color=P["ink"], ms=5)
    ax.set_xlabel("crank length a (mm)"); ax.set_ylabel("top (solid) / bottom (dashed) pitch (°)")
    ax.set_title("(c) Pitch limits vs crank length", loc="left", fontsize=8.5)
    ax.legend(fontsize=6.8, loc="center right")
    return save(fig, "N11_pitch")


def n12():
    eps = np.linspace(-180, 180, 721)
    phi0 = F.v("tilt_2284")
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.1), gridspec_kw=dict(wspace=0.3))
    for k, n in enumerate((2000, 2284, 2485, 2505)):
        T = F.thrust(n, trim=False)[0]
        phi = np.radians(eps + phi0)
        axs[0].plot(eps, T * np.cos(phi), color=SERIES[k], lw=1.8, label=f"{n} rpm")
        axs[1].plot(eps, T * np.sin(phi), color=SERIES[k], lw=1.8)
    for a in axs:
        a.axvline(-phi0, color=P["ink"], lw=0.9, ls="--")
        a.axvspan(-phi0 - 10, -phi0 + 10, color="#EEEEEE", zorder=0)
        a.set_xlim(-180, 180); a.set_xticks(range(-180, 181, 60)); a.axhline(0, color=P["ink"], lw=0.5)
        a.set_xlabel("turntable angle ε (°)")
    axs[0].set_ylabel("thrust component (N)")
    axs[0].set_title("(a) Vertical component", loc="left"); axs[1].set_title("(b) Side component", loc="left")
    axs[0].legend(fontsize=6.8, loc="upper left")
    return save(fig, "N12_steering")


if __name__ == "__main__":
    setup()
    for f in (n1, n10, n11, n12):
        print("wrote", f())
