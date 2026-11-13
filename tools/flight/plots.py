"""Figures for docs/research/flight_simulation_report.md (static PNG, light surface).

python -m tools.flight.plots   (after python -m tools.flight.missions)

Style: dataviz reference palette - categorical slots in fixed order (FL blue, FR orange,
AL aqua, AR yellow), setpoints as muted dashed reference lines, hairline solid grid,
one y-scale per panel (no dual axes), phase bands in neutral gray.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "docs" / "research" / "flight_sim"
FIG = D / "figures"

SURF, INK, INK2, MUTED, GRID, BASE, BAND = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#f0efec"
S = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]          # slots 1-4
MODS = ["FL", "FR", "AL", "AR"]
SHORT = {"takeoff": "takeoff", "hover": "hover", "forward flight, level body": "forward 24 m",
         "yaw 90 deg in place": "yaw 90°", "sideways flight (roll)": "sideways 8 m", "climb": "climb",
         "hover in a 4 m/s side gust": "gust", "return while yawing back": "return + yaw",
         "descent": "descent", "touchdown": "land"}


def setup():
    plt.rcParams.update({
        "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9.5,
        "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
        "axes.edgecolor": BASE, "axes.labelcolor": INK2, "axes.titlecolor": INK, "axes.titlesize": 10.5,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.5,
        "legend.frameon": False, "legend.fontsize": 9, "legend.labelcolor": INK2,
    })


def load(name):
    z = np.load(D / f"mission_{name}_full.npz", allow_pickle=False)
    L = {k: z[k] for k in z.files}
    L["phase_names"] = [str(s) for s in L.pop("phases")]
    return L


def phase_list(L):
    """[(number, name, t0, t1)] of the flying phases, numbered 1.. in time order."""
    pid = L["phase_id"].astype(int)
    t = L["t"]
    edges = np.where(np.diff(pid) != 0)[0] + 1
    out = []
    for a, b in zip(np.r_[0, edges], np.r_[edges, len(t) - 1]):
        name = L["phase_names"][pid[a]]
        if name not in ("ground idle", "off"):
            out.append((len(out) + 1, name, float(t[a]), float(t[b])))
    return out


def phase_bands(ax, L, labels=True, t_lim=None):
    """Alternate gray bands per flight phase, numbered at the top (key: phase_key)."""
    y1 = ax.get_ylim()[1]
    for num, name, a, b in phase_list(L):
        if t_lim and (b < t_lim[0] or a > t_lim[1]):
            continue
        if num % 2 == 0:
            ax.axvspan(a, b, color=BAND, lw=0, zorder=0)
        if labels:
            ax.text(0.5 * (a + b), y1, str(num), ha="center", va="bottom", fontsize=8, color=INK2, clip_on=False)


def phase_key(fig, L, y=0.005):
    txt = "   ".join(f"{n} {SHORT.get(name, name)}" for n, name, _, _ in phase_list(L))
    fig.text(0.01, y, "Phases: " + txt, fontsize=8.2, color=INK2, ha="left", va="bottom")


def end_labels(ax, x, ys, names, colors, dx=0.6):
    """Direct labels at the right end, nudged apart to avoid collisions."""
    order = np.argsort(ys)
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.055
    placed = []
    for i in order:
        y = ys[i]
        if placed and y - placed[-1] < gap:
            y = placed[-1] + gap
        placed.append(y)
        ax.text(x + dx, y, names[i], color=INK2, fontsize=8.5, va="center")
        ax.plot([x], [ys[i]], "o", ms=3.5, color=colors[i], zorder=5, clip_on=False)


def cg_xyz(L):
    q = np.stack([L["qw"], L["qx"], L["qy"], L["qz"]], 1)
    return q


def fig_path(L, cg_off):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.0), gridspec_kw=dict(width_ratios=[1.0, 1.15]))
    x, y, z = L["x"], L["y"], L["z"]
    t = L["t"]
    a1.plot(L["xd"], L["yd"], "--", color=MUTED, lw=1.2, label="setpoint (CG)")
    a1.plot(x, y, color=S[0], lw=1.8, label="flown (body origin)")
    # heading glyphs: every 1.6 m of travel, plus one per phase while hovering
    last = None
    for k in range(0, len(t), 25):
        if L["Fz_ground"][k] > 1e-6:
            continue
        pt = np.array([x[k], y[k]])
        if last is None or np.linalg.norm(pt - last) > 1.6:
            yaw = np.radians(L["yaw"][k])
            a1.annotate("", xy=(x[k] + 0.75 * np.cos(yaw), y[k] + 0.75 * np.sin(yaw)), xytext=(x[k], y[k]),
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, mutation_scale=8))
            last = pt
    k = int(np.argmin(np.abs(t - 40.0)))
    yaw = np.radians(L["yaw"][k])
    a1.annotate("", xy=(x[k] + 0.75 * np.cos(yaw), y[k] + 0.75 * np.sin(yaw)), xytext=(x[k], y[k]),
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, mutation_scale=8))
    a1.plot(x[0], y[0], "o", color=INK, ms=5)
    a1.text(0.4, -1.2, "take-off and landing", color=INK2, fontsize=8.5)
    a1.text(12.0, -1.1, "forward 24 m, body level", color=INK2, fontsize=8.5, ha="center")
    a1.text(24.7, 4.0, "sideways 8 m," + chr(10) + "rolled", color=INK2, fontsize=8.5, ha="left", va="center")
    a1.text(24.7, 8.9, "yaw 90°, climb," + chr(10) + "4 m/s gust", color=INK2, fontsize=8.5, ha="left", va="center")
    a1.text(10.5, 5.1, "return, yawing back", color=INK2, fontsize=8.5, ha="center", rotation=18)
    a1.set_xlim(-3, 31)
    a1.set_ylim(-3, 11)
    a1.set_aspect("equal")
    a1.set_xlabel("x, north (m)")
    a1.set_ylabel("y, west (m)")
    a1.set_title("Plan view (arrows = heading)")
    a1.legend(loc="upper left")
    a2.plot(t, L["zd"], "--", color=MUTED, lw=1.2, label="setpoint (CG)")
    a2.plot(t, z - cg_off, color=S[0], lw=1.8, label="flown (CG)")
    a2.set_xlabel("time (s)")
    a2.set_ylabel("height of the CG (m)")
    a2.set_ylim(0, 4.2)
    phase_bands(a2, L)
    a2.set_title("Height", pad=16)
    a2.legend(loc="upper left")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    phase_key(fig, L)
    fig.savefig(FIG / "fig1_mission_path.png", dpi=160)
    plt.close(fig)


def fig_attitude(L):
    t = L["t"]
    fig, ax = plt.subplots(3, 1, figsize=(13, 7.6), sharex=True)
    ax[0].plot(t, L["roll"], color=S[0], label="roll (right side down +)")
    ax[0].plot(t, L["pitch"], color=S[1], label="pitch (nose up +)")
    ax[0].set_ylabel("deg")
    ax[0].set_ylim(-12, 12)
    phase_bands(ax[0], L)
    ax[0].set_title("Attitude: the body stays level in forward flight and rolls only for sideways force", pad=16)
    ax[0].legend(loc="lower left", ncols=2)
    ax[1].plot(t, L["yawd"], "--", color=MUTED, lw=1.2, label="setpoint")
    ax[1].plot(t, L["yaw"], color=S[0], label="yaw")
    ax[1].set_ylabel("yaw (deg)")
    ax[1].set_ylim(-15, 105)
    phase_bands(ax[1], L, labels=False)
    ax[1].legend(loc="upper left")
    spd = np.sqrt(L["vx"] ** 2 + L["vy"] ** 2 + L["vz"] ** 2)
    ax[2].plot(t, spd, color=S[0], label="ground speed")
    ax[2].set_ylabel("speed (m/s)")
    ax[2].set_xlabel("time (s)")
    ax[2].set_ylim(0, 4.5)
    phase_bands(ax[2], L, labels=False)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    phase_key(fig, L)
    fig.savefig(FIG / "fig2_attitude.png", dpi=160)
    plt.close(fig)


def fig_rotors(L):
    t = L["t"]
    fig, ax = plt.subplots(2, 1, figsize=(13, 6.4), sharex=True)
    for j in range(4):
        ax[0].plot(t, L[f"rpm{j + 1}"], color=S[j], lw=1.3, label=MODS[j])
        ax[1].plot(t, L[f"tilt{j + 1}"], color=S[j], lw=1.3, label=MODS[j])
    ax[0].axhline(2490, color=INK2, lw=0.9)
    ax[0].text(1.0, 2490 + 25, "governor ceiling 2490 rpm", color=INK2, fontsize=8.5)
    ax[0].set_ylim(0, 2700)
    ax[0].set_ylabel("rotor speed (rpm)")
    phase_bands(ax[0], L)
    ax[0].set_title("Rotor speeds (thrust magnitude) and thrust-vector tilt (turntable angle) per module", pad=16)
    ax[0].legend(loc="lower right", ncols=4)
    ax[1].set_ylabel("thrust tilt from body +Z (deg)\n+ = toward the nose")
    ax[1].set_xlabel("time (s)")
    ax[1].set_ylim(-20, 20)
    phase_bands(ax[1], L, labels=False)
    ax[1].legend(loc="lower right", ncols=4)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    phase_key(fig, L)
    fig.savefig(FIG / "fig3_rotors.png", dpi=160)
    plt.close(fig)


def fig_power(L):
    t = L["t"]
    fig, ax = plt.subplots(3, 1, figsize=(13, 7.0), sharex=True)
    ax[0].plot(t, L["P_bus"], color=S[0])
    ax[0].set_ylabel("battery power (W)")
    ax[0].set_ylim(0, max(1400, L["P_bus"].max() * 1.1))
    phase_bands(ax[0], L)
    ax[0].set_title("Battery: power, loaded pack voltage and state of charge (6S 4000 mAh)", pad=16)
    ax[1].plot(t, L["V_bus"], color=S[0])
    ax[1].set_ylabel("pack voltage (V)")
    phase_bands(ax[1], L, labels=False)
    ax[2].plot(t, 100 * L["soc"], color=S[0])
    ax[2].set_ylabel("state of charge (%)")
    ax[2].set_xlabel("time (s)")
    phase_bands(ax[2], L, labels=False)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    phase_key(fig, L)
    fig.savefig(FIG / "fig4_power.png", dpi=160)
    plt.close(fig)


def fig_gust(L, cg_off_vec):
    t = L["t"]
    m = (t >= 40.0) & (t <= 48.0)
    tt = t[m]
    # CG = body origin + R cg; the CG setpoint is fixed during this hover
    q = np.stack([L["qw"][m], L["qx"][m], L["qy"][m], L["qz"][m]], 1)
    from .model import q_to_R
    cg = np.array([np.array([L["x"][m][i], L["y"][m][i], L["z"][m][i]]) + q_to_R(q[i]) @ cg_off_vec for i in range(len(tt))])
    dx = 100 * (cg[:, 0] - L["xd"][m])
    dz = 100 * (cg[:, 2] - L["zd"][m])
    fig, ax = plt.subplots(4, 1, figsize=(10, 8.4), sharex=True)
    ax[0].plot(tt, L["wind_x"][m], color=S[0])
    ax[0].set_ylabel("gust (m/s)")
    ax[0].set_title("Gust rejection in hover: 4 m/s, 1-cosine over 2 s, from the drone's left side")
    ax[1].plot(tt, dx, color=S[0], label="along the gust")
    ax[1].plot(tt, dz, color=S[1], label="vertical")
    ax[1].set_ylabel("CG offset (cm)")
    ax[1].legend(loc="upper right", ncols=2)
    ax[2].plot(tt, L["roll"][m], color=S[0])
    ax[2].set_ylabel("roll (deg)")
    left = 0.5 * (L["rpm1"][m] + L["rpm3"][m])
    right = 0.5 * (L["rpm2"][m] + L["rpm4"][m])
    ax[3].plot(tt, left, color=S[0], label="left pair (FL, AL)")
    ax[3].plot(tt, right, color=S[1], label="right pair (FR, AR)")
    ax[3].set_ylabel("rotor speed (rpm)")
    ax[3].set_xlabel("time (s)")
    ax[3].legend(loc="upper right", ncols=2)
    fig.tight_layout()
    fig.savefig(FIG / "fig5_gust.png", dpi=160)
    plt.close(fig)


def pos_err(L, cg_off_vec):
    from .model import q_to_R
    q = np.stack([L["qw"], L["qx"], L["qy"], L["qz"]], 1)
    n = len(L["t"])
    e = np.zeros(n)
    for i in range(0, n):
        cg = np.array([L["x"][i], L["y"][i], L["z"][i]]) + q_to_R(q[i]) @ cg_off_vec
        e[i] = np.linalg.norm(cg - np.array([L["xd"][i], L["yd"][i], L["zd"][i]]))
    return e


def fig_robust(Ln, Lr, cg_n, cg_r):
    fig, ax = plt.subplots(2, 1, figsize=(13, 6.0), sharex=True)
    air_n = Ln["Fz_ground"] < 1e-6
    air_r = Lr["Fz_ground"] < 1e-6
    en, er = pos_err(Ln, cg_n), pos_err(Lr, cg_r)
    ax[0].plot(Ln["t"], np.where(air_n, 100 * en, np.nan), color=S[0], label="nominal")
    ax[0].plot(Lr["t"], np.where(air_r, 100 * er, np.nan), color=S[1], label="robustness case")
    ax[0].set_ylabel("CG tracking error (cm)")
    phase_bands(ax[0], Ln)
    ax[0].set_title("Same mission, same controller: nominal plant vs low-edge thrust, phi0 +21.8 deg, CG +15 mm, wind", pad=16)
    ax[0].legend(loc="upper left", ncols=2)
    rn = np.max(np.stack([Ln[f"rpm{j}"] for j in range(1, 5)]), axis=0)
    rr = np.max(np.stack([Lr[f"rpm{j}"] for j in range(1, 5)]), axis=0)
    ax[1].plot(Ln["t"], rn, color=S[0], label="nominal")
    ax[1].plot(Lr["t"], rr, color=S[1], label="robustness case")
    ax[1].axhline(2490, color=INK2, lw=0.9)
    ax[1].text(1.0, 2490 + 20, "governor ceiling 2490 rpm", color=INK2, fontsize=8.5)
    ax[1].set_ylim(0, 2700)
    ax[1].set_ylabel("highest rotor speed (rpm)")
    ax[1].set_xlabel("time (s)")
    phase_bands(ax[1], Ln, labels=False)
    ax[1].legend(loc="lower right", ncols=2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    phase_key(fig, Ln)
    fig.savefig(FIG / "fig6_robustness.png", dpi=160)
    plt.close(fig)


def fig_trims():
    rows = list(csv.DictReader(open(D / "trims.csv")))
    lev = [r for r in rows if r["level"] == "True"]
    pit = [r for r in rows if r["level"] == "False"]
    V = np.array([float(r["V"]) for r in lev])
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.2))
    ax[0].plot(V, [float(r["P_bus_total"]) for r in lev], "-o", color=S[0], ms=3.5, label="body level, thrust vectored")
    ax[0].plot(V, [float(r["P_bus_total"]) for r in pit], "-o", color=S[1], ms=3.5, label="body pitched (multirotor style)")
    ax[0].set_xlabel("airspeed (m/s)")
    ax[0].set_ylabel("battery power (W)")
    ax[0].set_ylim(0, 1300)
    ax[0].set_title("Power in level flight: the two ways cost the same")
    ax[0].legend(loc="lower right")
    ax[1].plot(V, [0.0 for _ in lev], "-o", color=S[0], ms=3.5, label="body level: body pitch")
    ax[1].plot(V, [float(r["tilt_deg"]) for r in lev], "--", color=S[0], lw=1.2, label="body level: thrust tilt")
    ax[1].plot(V, [float(r["pitch_deg"]) for r in pit], "-o", color=S[1], ms=3.5, label="body pitched: body pitch")
    ax[1].set_xlabel("airspeed (m/s)")
    ax[1].set_ylabel("angle (deg)")
    ax[1].set_title("What changes is the attitude of the airframe")
    ax[1].legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "fig7_trims.png", dpi=160)
    plt.close(fig)


def fig_endurance():
    from . import missions as X
    from . import model as M
    p = M.default_params()
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for j, cap in enumerate((4.0, 5.0, 6.0)):
        mins, tab, info = X.endurance(p, cap, 0.14 * cap)
        tt = np.array([r[0] for r in tab]) / 60.0
        vv = np.array([r[2] for r in tab])
        ax.plot(tt, vv, color=S[j], label=f"6S {cap * 1000:.0f} mAh ({info['m']:.2f} kg AUW)")
        ax.text(tt[-1] + 0.08, vv[-1], f"{mins:.1f} min", color=INK2, fontsize=8.5, va="center")
        ax.plot([tt[-1]], [vv[-1]], "o", color=S[j], ms=3.5)
    ax.set_xlabel("hover time (min), to 20 % state of charge")
    ax.set_ylabel("loaded pack voltage (V)")
    ax.set_xlim(0, 7)
    ax.set_title("Hover endurance at 1.7 m (quasi-steady, from the simulation's power model)")
    ax.legend(loc="lower left")
    fig.tight_layout()
    fig.savefig(FIG / "fig8_endurance.png", dpi=160)
    plt.close(fig)


def main():
    setup()
    FIG.mkdir(parents=True, exist_ok=True)
    s = json.load(open(D / "summary.json"))
    cg = np.array(s["vehicle"]["CG_cad_m"])
    Ln = load("nominal")
    fig_path(Ln, -cg[2])                       # CG height = body-origin height - 0.0297 m (level body)
    fig_attitude(Ln)
    fig_rotors(Ln)
    fig_power(Ln)
    fig_gust(Ln, cg)
    if (D / "mission_robust_full.npz").exists():
        Lr = load("robust")
        fig_robust(Ln, Lr, cg, cg + np.array([0.015, 0.0, 0.0]))
    if (D / "trims.csv").exists():
        fig_trims()
    fig_endurance()
    print("figures in", FIG)


if __name__ == "__main__":
    main()
