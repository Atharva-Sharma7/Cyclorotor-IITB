"""Four-bar pitch kinematics of the v21.1 module (same solver as tools/cfd/make_cyclo2d.py).

Rotor axis z, clockwise rotation. Blade j's pivot sits at azimuth psi_j = psi_j0 - Theta(t),
psi_j0 = j * 90 deg, Theta = rotor rotation angle (clockwise positive).
alpha(psi) is the absolute direction (rad) of the chord line, pointing TE -> LE.
Pitch = alpha - (psi - 90 deg), i.e. the angle from the clockwise tangent to the chord.
"""
import math

N, R, C, TK, PIV = 4, 0.110, 0.070, 0.15, 0.25      # blades, pivot radius, chord, t/c, pivot (m)
D, L = 0.025, 0.11508                               # crank, rod (m)
SENSE = -1.0                                        # clockwise rotor


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def alpha(psi, e=0.014, ecc_deg=0.0):
    """Absolute chord direction for a blade whose pivot is at azimuth psi (rad)."""
    ex, ey = e * math.cos(math.radians(ecc_deg)), e * math.sin(math.radians(ecc_deg))
    px, py = R * math.cos(psi), R * math.sin(psi)
    tg = psi + SENSE * math.pi / 2
    wx, wy = px - ex, py - ey
    wl = math.hypot(wx, wy)
    r = (L * L - D * D - wl * wl) / (2 * D * wl)
    b, dl = math.atan2(wy, wx), math.acos(max(-1.0, min(1.0, r)))
    return min((b - dl, b + dl), key=lambda a: abs(wrap(a - tg)))


def pitch_deg(psi, e=0.014, ecc_deg=0.0):
    return math.degrees(wrap(alpha(psi, e, ecc_deg) - (psi - math.pi / 2)))


def rotor_angle(t, omega, t_ramp):
    """Rotor rotation angle (rad, clockwise positive) with a smooth (1 - cos) spin-up over t_ramp."""
    if t_ramp <= 0:
        return omega * t
    if t < t_ramp:
        return omega * (0.5 * t - t_ramp / (2 * math.pi) * math.sin(math.pi * t / t_ramp))
    return omega * (0.5 * t_ramp + (t - t_ramp))


if __name__ == "__main__":
    print("pitch at t=0, blades 1-4:", [round(pitch_deg(j * math.pi / 2), 3) for j in range(N)])
    ps = [pitch_deg(math.radians(a)) for a in range(360)]
    print("max / min pitch: %.2f / %.2f deg" % (max(ps), min(ps)))
