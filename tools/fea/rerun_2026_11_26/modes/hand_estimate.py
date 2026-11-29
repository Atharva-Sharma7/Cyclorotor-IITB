"""Independent hand estimate of the first rotor bending (whirl) mode: Dunkerley (lower bound) and Rayleigh (upper bound)
on a 1D axis model, plus a single-mode gyroscopic split. It does not use rotor_fe.py or the 3D model.

1D model: the CFRP shaft (EI = 110 GPa x pi/4 (10^4 - 8.75^4); shear area 0.5 G A) from z 0 to 364 on two lateral springs
k at the 61804 centres (270.5, 340.5). The rotor parts are lumped along z at their CAD heights with their mass, their
diametral moment of inertia J_d and polar moment J_p (rings and blades at their radius). Two bounds for the cage between
the hubs (z 0 and 261.5): (S) only the shaft is stiff there, (R) the cage is rigid there.
Rayleigh uses the static deflection under loads proportional to the masses; Dunkerley sums m a_ii + J b_ii.
Gyroscopic split (stationary frame, one mode, shape = Rayleigh shape):
    m* w^2 -/+ Om J* w - k* = 0,  m* = sum m w_i^2 + J_d psi_i^2,  J* = sum J_p psi_i^2,  k* = w_R^2 m*.
Usage: python -B hand_estimate.py -> hand_estimate.json
"""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TAU = 2 * math.pi
E = 110000.0
RO, RI = 10.0, 8.75
I = math.pi / 4 * (RO ** 4 - RI ** 4)
A = math.pi * (RO ** 2 - RI ** 2)
Z1, Z2 = 270.5, 340.5

# stations: (z mm, mass g, r2 mm^2 of the mass about the axis (for J_p = m r2, J_d = m r2 / 2 + m dz^2/12))
R_PIN = math.hypot(110 + 25 * math.cos(math.radians(-83.87)), 25 * math.sin(math.radians(-83.87)))   # mean pitch 6.13 deg
R_CRK = math.hypot(110 + 14.34 * math.cos(math.radians(-83.87)), 14.34 * math.sin(math.radians(-83.87)))
R_BLD2 = 110.0 ** 2 + 15.64 ** 2 + 20.2 ** 2        # blade CG offset 15.64 mm aft, section radius of gyration ~20 mm
# spider polar r^2 by hand: hub 1.081 g (r2 195), bosses 4 x 0.104 g (12100), arms 4 x 0.946 g (uniform 17..103: 4093),
# rims 4 x 1.063 g (pivot-to-pivot chord between the bosses: about 0.64 x 110^2)
R2_SPD = (1.081 * 195 + 4 * 0.104 * 12100 + 4 * 0.946 * 4093 + 4 * 1.063 * 0.64 * 12100) / 9.533
st = []
for j in range(4):
    st += [(-28.75, 2.7128, R_PIN ** 2), (-25.5 - 5 * j, 1.0, R_PIN ** 2), (-24.72 - 5 * j, 1.383, R_PIN ** 2)]
st += [(-17.25, 4 * 3.344, R_CRK ** 2), (-11.5, 4 * 0.449, 110.0 ** 2), (-4.0, 4 * 0.6475, 110.0 ** 2),
       (0.25, 4 * 0.305, 110.0 ** 2), (-3.5, 9.53, R2_SPD), (3.0, 4.13, 141.6), (14.0, 4 * 0.6075, 110.0 ** 2)]
# blades + spars (4..254 and the spar 254..268) in 10 stations
nb = 10
for k in range(nb):
    z = 4 + (k + 0.5) * 25.0
    st.append((z, 4 * (16.13 / nb), R_BLD2))
    st.append((z, 4 * (8.065 * 250 / 287.5 / nb), 110.0 ** 2))
st += [(0.25, 4 * 8.065 * 7.5 / 287.5, 110.0 ** 2)]              # spar between the lower spider and the blade root
st += [(261.5, 9.53, R2_SPD), (255.0, 4.13, 141.6), (261.0, 4 * 0.6475, 110.0 ** 2), (264.0, 4 * 8.065 * 14 / 287.5, 110.0 ** 2)]
st += [(270.5, 7.0, 118.0), (340.5, 7.0, 118.0), (305.5, 6.36, 106.0), (354.0, 12.45 + 1.6, 600.0)]
for k in range(13):                                   # shaft 0..364
    z = (k + 0.5) * 28.0
    st.append((z, 41.54 / 13, 88.0))
st = [s for s in st if s[1] > 0]


def model(k, G, cage_rigid, n=364):
    """1D Timoshenko beam (w, psi) z 0..364, springs k at Z1, Z2; lumped masses at stations. Returns K, M, Jp, z."""
    z = np.linspace(0, 364, n + 1)
    nn = len(z)
    K = np.zeros((2 * nn, 2 * nn))
    for e in range(n):
        L = z[e + 1] - z[e]
        zm = 0.5 * (z[e] + z[e + 1])
        EI = E * I * (1e6 if (cage_rigid and 0.0 <= zm <= 261.5) else 1.0)
        ph = 12 * EI / (0.5 * G * A * L * L)
        c = EI / ((1 + ph) * L ** 3)
        ke = c * np.array([[12, 6 * L, -12, 6 * L], [6 * L, (4 + ph) * L * L, -6 * L, (2 - ph) * L * L],
                           [-12, -6 * L, 12, -6 * L], [6 * L, (2 - ph) * L * L, -6 * L, (4 + ph) * L * L]])
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        K[np.ix_(idx, idx)] += ke
    for zz in (Z1, Z2):
        i = int(np.argmin(abs(z - zz)))
        K[2 * i, 2 * i] += k
    M = np.zeros(2 * nn)
    Jp = np.zeros(nn)
    for zz, mg, r2 in st:
        m = mg * 1e-6
        if zz < 0:                                    # parts below the shaft end hang rigidly from z = 0
            i = 0
            dz = zz - 0.0
        else:
            i = int(np.argmin(abs(z - zz)))
            dz = zz - z[i]
        # rigid offset dz along the axis: u = w + dz psi
        M[2 * i] += m
        M[2 * i + 1] += m * r2 / 2 + m * dz * dz
        Jp[i] += m * r2
        # coupling term m dz (w psi) kept in a separate list
        model.coup.append((i, m * dz))
    return z, K, M, Jp


def solve(k, G, cage_rigid):
    model.coup = []
    z, K, Mdiag, Jp = model(k, G, cage_rigid)
    M = np.diag(Mdiag)
    for i, c in model.coup:
        M[2 * i, 2 * i + 1] += c
        M[2 * i + 1, 2 * i] += c
    Kinv = np.linalg.inv(K)
    # Dunkerley: 1/w^2 >= sum over lumps of (lump mass matrix x flexibility) diagonal terms
    dunk = float(np.trace(Kinv @ M))
    # Rayleigh with the static deflection under unit-g lateral loads on the lumped masses
    F = M @ np.tile([1.0, 0.0], len(z))
    phi = Kinv @ F
    w2R = float(phi @ F / (phi @ M @ phi))
    # exact first mode of the 1D model
    ev = np.linalg.eigvals(Kinv @ M)
    w2E = 1.0 / float(np.max(ev.real))
    # gyroscopic split at 2495 rpm on the Rayleigh shape
    psi = phi[1::2]
    mstar = float(phi @ M @ phi)
    Jstar = float((Jp * psi * psi).sum())
    kstar = w2R * mstar
    Om = 2495 * TAU / 60
    wF = (Om * Jstar + math.sqrt((Om * Jstar) ** 2 + 4 * mstar * kstar)) / (2 * mstar)
    wB = (-Om * Jstar + math.sqrt((Om * Jstar) ** 2 + 4 * mstar * kstar)) / (2 * mstar)
    return dict(dunkerley_hz=1 / math.sqrt(dunk) / TAU, exact_1d_hz=math.sqrt(w2E) / TAU, rayleigh_hz=math.sqrt(w2R) / TAU,
                gyro_2495_F_hz=wF / TAU, gyro_2495_B_hz=wB / TAU, Jp_over_Jd_star=Jstar / (mstar - float(sum(
                    Mdiag[0::2] * phi[0::2] ** 2))) if mstar > 0 else None)


if __name__ == "__main__":
    tot = sum(s[1] for s in st)
    print("lumped rotor mass %.1f g (3D model 242.6 g)" % tot)
    out = dict(total_mass_g=tot, cases={})
    for k in (4100.0, 7500.0, 15000.0, 30000.0):
        for G in (5000.0, 9000.0):
            for rigid in (False, True):
                r = solve(k, G, rigid)
                key = "k%.1f_G%d_%s" % (k / 1000, G, "cage rigid" if rigid else "shaft only")
                out["cases"][key] = r
                print("%-28s Dunkerley %6.1f  1D exact %6.1f  Rayleigh %6.1f Hz | 2495 rpm F %6.1f B %6.1f" % (
                    key, r["dunkerley_hz"], r["exact_1d_hz"], r["rayleigh_hz"], r["gyro_2495_F_hz"], r["gyro_2495_B_hz"]))
    (HERE / "hand_estimate.json").write_text(json.dumps(out, indent=1))
