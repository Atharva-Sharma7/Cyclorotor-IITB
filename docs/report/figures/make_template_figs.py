"""Extra figures (final design: CAD v21.1, 2490 rpm) for the Word template (Stage2_CycloProp_Report.docx).
Run: python docs/report/figures/make_template_figs.py   (< 5 s)
r4  power vs rpm band (screening CFD scaled P ~ rpm^3, k_P 1.0-1.4, 10 % tare; LOM-1 points)
r5  power and signal flow (selected parts, component_selection.md)
r6  four-bar linkage layout at e = 14 mm, eps = 0 (closure as kinematics_vectoring_report.md s1)
r7  assembly sequence (manufacturing_assembly_plan.md s5)
"""
import os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 9, "figure.dpi": 150})

# r4 -------------------------------------------------------------------------
rpm = np.linspace(1700, 2500, 200)
P2D = 101.5 * (rpm / 1880) ** 3                       # B0 2D aero power, CFD_results_v16
fig, ax = plt.subplots(figsize=(6.4, 3.3))
ax.fill_between(rpm, P2D * 1.0 * 1.1, P2D * 1.4 * 1.1, color="#fbd38d", alpha=.6,
                label="CFD 2D x k_P 1.0-1.4, +10 % tare (wide band)")
ax.plot(rpm, P2D * 1.10 * 1.1, color="#c05621", label="CFD central (k_P 1.10): 223 W at 2290 rpm")
ax.errorbar([2290], [(282 + 364) / 2], yerr=[[41], [41]], fmt="s", color="#2b6cb0", capsize=4,
            label="LOM-1 shaft power 282-364 W")
ax.axhline(306, ls="--", color="grey", lw=.8); ax.text(1710, 310, "drive check point B (e = 15 slot) 306 W", fontsize=9)
ax.axvline(2290, ls=":", color="k", lw=.8); ax.axvspan(2400, 2500, color="#e2e8f0")
ax.text(2405, 120, "rpm limit\n2400", fontsize=9)
ax.set_xlabel("rotor speed (rpm)"); ax.set_ylabel("shaft power (W)"); ax.set_ylim(100, 420)
ax.grid(alpha=.3); ax.legend(fontsize=7, loc="upper left"); fig.tight_layout()
fig.savefig(os.path.join(HERE, "r4_power_band.png"), dpi=200); plt.close(fig)


# r5 -------------------------------------------------------------------------
# final drive (design_point.json drive_package; component_selection.md s3c; design_margin_study.md s9.4)
def box(ax, x, y, w, h, t, c="#ebf8ff", ec="#2b6cb0", fs=8.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02", fc=c, ec=ec, lw=1))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs)


def arr(ax, x0, y0, x1, y1, c="k", ls="-", t=None, fs=7.5):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="->", color=c, ls=ls, lw=1.3))
    if t:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + .18, t, fontsize=fs, ha="center", color=c)


fig, ax = plt.subplots(figsize=(9.2, 4.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
box(ax, 0.05, 3.7, 1.75, 1.0, "6S LiPo / bench PSU\n21-25 V\n(off-module)", "#fff5f5", "#c53030")
box(ax, 2.2, 3.7, 1.9, 1.0, "iFlight BLITZ E55\n55 A, BLHeli_32\n5.7 g", "#fff5f5", "#c53030")
box(ax, 4.5, 3.7, 2.1, 1.0, "T-Motor V2812 KV925\n13 695 rpm\n0.255 / 0.317 N m", "#fff5f5", "#c53030")
box(ax, 7.0, 3.7, 2.95, 1.0, "Gates 2MGT 12 mm, 130T\n16T / 88T = 5.5 : 1\nrotor 2490 rpm (governor cap)", "#fff5f5", "#c53030")
box(ax, 0.05, 1.95, 1.75, 0.9, "5 V / 6 V supply\n(vehicle / bench)", "#fffff0", "#b7791f")
box(ax, 2.2, 0.35, 2.3, 1.45, "Raspberry Pi Pico 2\nmodule controller\n(off-module, 3 g)\nrpm loop + vector trim")
box(ax, 5.0, 1.95, 2.1, 0.9, "DRV8838 driver\n+ Pololu #5200\n380:1, encoder, ~11 g")
box(ax, 7.6, 1.95, 2.35, 0.9, "68T / 15T gear 4.53 : 1\nturntable -> eccentric pin")
box(ax, 5.0, 0.2, 2.1, 0.9, "Hall index on turntable\n(homing)", "#f0fff4", "#2f855a")
box(ax, 0.05, 0.25, 1.75, 1.0, "Thrust command\n|T|, phi_T\n(vehicle FC)", "#faf5ff", "#6b46c1")
arr(ax, 1.8, 4.2, 2.2, 4.2, "#c53030", t="power")
arr(ax, 4.1, 4.2, 4.5, 4.2, "#c53030", t="3-phase")
arr(ax, 6.6, 4.2, 7.0, 4.2, "#c53030")
arr(ax, 1.8, 2.4, 5.0, 2.4, "#b7791f", t="gearmotor supply")
arr(ax, 3.35, 1.8, 3.35, 3.7, "#2b6cb0")
ax.text(3.45, 2.9, "throttle + eRPM\ntelemetry", fontsize=7.5, color="#2b6cb0")
arr(ax, 4.5, 1.4, 5.0, 2.0, "#2b6cb0"); ax.text(4.55, 1.2, "PWM / dir,\nencoder", fontsize=7.5, color="#2b6cb0")
arr(ax, 7.1, 2.4, 7.6, 2.4, "k")
arr(ax, 5.0, 0.65, 4.5, 0.85, "#2f855a", t="index")
arr(ax, 1.8, 0.75, 2.2, 0.95, "#6b46c1")
ax.text(5.0, 5.0, "Power (red), actuator supply (amber), signals (blue, green).  eps_cmd = phi_desired - phi0(rpm);  rpm_cmd from the |T| map, governor cap 2490 +- 25 rpm",
        ha="center", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "r5_power_signal.png"), dpi=200); plt.close(fig)

# r6 -------------------------------------------------------------------------
R, a, L, e, eps = 110.0, 25.0, 115.08, 14.0, 0.0
E = e * np.array([np.cos(eps), np.sin(eps)])


def solve(psi):
    P = R * np.array([np.cos(psi), np.sin(psi)])
    dvec = E - P; d = np.hypot(*dvec); g = np.arctan2(dvec[1], dvec[0])
    phi = g + np.arccos((a * a + d * d - L * L) / (2 * a * d))
    C = P + a * np.array([np.cos(phi), np.sin(phi)])
    th = (phi - (psi - np.pi / 2) + np.pi) % (2 * np.pi) - np.pi
    return P, C, phi, th


ths = np.degrees([solve(p)[3] for p in np.radians(np.arange(0, 360, 0.5))])
fig, ax = plt.subplots(figsize=(5.6, 5.6))
ax.add_patch(Circle((0, 0), R, fill=False, ls="--", color="grey"))
ax.add_patch(Circle((0, 0), e, fill=False, ls=":", color="#c05621"))
for k in range(4):
    psi = np.radians(10 + 90 * k)
    P, C, phi, th = solve(psi)
    cd = np.array([np.cos(phi), np.sin(phi)])           # chord direction, LE on the crank side
    le = P + 0.25 * 70 * cd; te = P - 0.75 * 70 * cd
    ax.plot([te[0], le[0]], [te[1], le[1]], color="#2d3748", lw=5, solid_capstyle="round")
    ax.plot([P[0], C[0]], [P[1], C[1]], color="#2b6cb0", lw=2.5)
    ax.plot([C[0], E[0]], [C[1], E[1]], color="#2f855a", lw=1.5)
    ax.plot(*P, "ko", ms=4); ax.plot(*C, "o", color="#2b6cb0", ms=3)
    ax.text(*(P * 1.22), f"blade {k+1}\npsi={np.degrees(psi):.0f} deg\ntheta={np.degrees(th):+.1f} deg", ha="center", fontsize=9)
ax.plot(*E, "o", color="#c05621", ms=7); ax.plot(0, 0, "k+", ms=10)
ax.annotate("eccentric pin E\n(e = 14 mm, turntable angle eps)", E, (25, -40), fontsize=9, arrowprops=dict(arrowstyle="->"))
ax.set_aspect("equal"); ax.set_xlim(-175, 175); ax.set_ylim(-175, 175)
ax.set_title(f"Four-bar layout, R 110, crank 25 (blue), rod 115.08 (green); "
             f"pitch range {ths.max():+.2f} / {ths.min():+.2f} deg", fontsize=10)
ax.text(-170, -168, "clockwise rotation; theta > 0 = nose-out; blade drawn as chord (LE on crank side)", fontsize=8.5)
ax.grid(alpha=.2); fig.tight_layout()
fig.savefig(os.path.join(HERE, "r6_linkage_layout.png"), dpi=200); plt.close(fig)
print("pitch range check", round(ths.max(), 2), round(ths.min(), 2))

# r7 -------------------------------------------------------------------------
# CAD v21.1 (cad_v21_1_report.md s2; design_margin_study.md s9.4; manufacturing_assembly_plan.md s5)
fig, ax = plt.subplots(figsize=(9.6, 5.0)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
steps = [("SA1 Blades x4 (+1 spare)\nmould, vacuum bag,\nweigh to 0.01 g,\nballast CG to 25 % chord", 0.05, 3.3),
         ("SA2 Rotor cage\nbushings in spiders,\nhubs bonded in jig,\n20 x 17.5 CFRP shaft", 2.55, 3.3),
         ("SA3 Pitch linkage\ncranks set with gauge,\nrods 115.08 +-0.05 in jig,\nrod-eye bearings", 5.05, 3.3),
         ("SA4 Upper plate\n77 mm cartridge, 2 x 61804\n70 mm apart; motor on 4 Al\nstandoffs, hubless 16T", 7.55, 3.3),
         ("SA5 Lower plate\nspigot, 6800, Al insert,\nO4 dowel, 68T turntable,\nPololu #5200 + 15T pinion", 0.05, 0.3),
         ("SA6 Standoffs and struts\nend plugs bonded in jig,\nlengths matched 0.05 mm", 2.55, 0.3),
         ("Final, top-down\nrotor hangs from upper\nbearings; rod eyes on pin;\nstandoffs; 12 mm belt", 5.05, 0.3),
         ("Checks\nrun-out, pitch +45.70 /\n-27.13 +-0.5 deg, balance\nG6.3, spin-rig run-up", 7.55, 0.3)]
for t, x, y in steps:
    box(ax, x, y, 2.4, 1.6, t, fs=8.8)
for x0, y0, x1, y1 in [(2.45, 4.1, 2.55, 4.1), (4.95, 4.1, 5.05, 4.1), (7.45, 4.1, 7.55, 4.1), (8.75, 3.3, 6.25, 1.9),
                       (2.45, 1.1, 2.55, 1.1), (4.95, 1.1, 5.05, 1.1), (7.45, 1.1, 7.55, 1.1)]:
    arr(ax, x0, y0, x1, y1)
ax.text(3.3, 2.55, "Steps that need care: spar through both bushings; rod-eye stack on the pin in order 4 -> 1;\n"
        "bearing preload (0.1-0.2 mm axial play); static pre-set 12.4 mm", ha="center", fontsize=8.8, color="#c53030")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "r7_assembly_sequence.png"), dpi=200); plt.close(fig)
print("ok")
