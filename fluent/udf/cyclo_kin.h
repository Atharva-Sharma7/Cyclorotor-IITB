/* Four-bar pitch kinematics of the CycloDrone-M2 module (CAD v21.1 rev 6), plain C.
 * Same equations as fluent/tools/kin.py and tools/cfd/make_cyclo2d.py; checked against them by
 * fluent/tools/test_udf_kinematics.py.
 *
 * Conventions: rotor axis z, rotor turns CLOCKWISE. Theta(t) = rotor angle turned so far
 * (clockwise positive). Blade j (0..3) has its pivot at azimuth psi_j = j*90deg - Theta.
 * cyk_alpha(psi) = absolute direction of the chord line (TE -> LE), radians.
 */
#ifndef CYCLO_KIN_H
#define CYCLO_KIN_H
#include <math.h>

/* ---- operating point and linkage (edit here, then recompile) ---- */
#define CYK_RPM        2480.0     /* rated speed, docs/research/design_point.json            */
#define CYK_RAMP_REVS  2.0        /* smooth (1-cos) spin-up over this many revolutions        */
#define CYK_E          0.014      /* effective eccentricity e_eff (m)                         */
#define CYK_ECC_DEG    0.0        /* eccentric (thrust-vector) phase angle (deg)              */
#define CYK_R          0.110      /* pivot radius (m)                                         */
#define CYK_D          0.025      /* crank length (m)                                         */
#define CYK_L          0.11508    /* push-rod length (m)                                      */
#define CYK_NB         4

#define CYK_PI 3.14159265358979323846

static double cyk_omega0(void) { return CYK_RPM * 2.0 * CYK_PI / 60.0; }
static double cyk_period(void) { return 2.0 * CYK_PI / cyk_omega0(); }

static double cyk_wrap(double a)
{
    while (a > CYK_PI) a -= 2.0 * CYK_PI;
    while (a <= -CYK_PI) a += 2.0 * CYK_PI;
    return a;
}

/* rotor angle Theta(t) (rad, clockwise positive) with the smooth spin-up */
static double cyk_theta(double t)
{
    double w = cyk_omega0(), tr = CYK_RAMP_REVS * cyk_period();
    if (t <= 0.0) return 0.0;
    if (tr <= 0.0) return w * t;
    if (t < tr) return w * (0.5 * t - tr / (2.0 * CYK_PI) * sin(CYK_PI * t / tr));
    return w * (0.5 * tr + (t - tr));
}

/* absolute chord direction of a blade whose pivot is at azimuth psi */
static double cyk_alpha(double psi)
{
    double ex = CYK_E * cos(CYK_ECC_DEG * CYK_PI / 180.0), ey = CYK_E * sin(CYK_ECC_DEG * CYK_PI / 180.0);
    double px = CYK_R * cos(psi), py = CYK_R * sin(psi);
    double tg = psi - CYK_PI / 2.0;                       /* clockwise tangent */
    double wx = px - ex, wy = py - ey, wl = sqrt(wx * wx + wy * wy);
    double r = (CYK_L * CYK_L - CYK_D * CYK_D - wl * wl) / (2.0 * CYK_D * wl);
    double b = atan2(wy, wx), dl, a1, a2;
    if (r > 1.0) r = 1.0;
    if (r < -1.0) r = -1.0;
    dl = acos(r);
    a1 = b - dl; a2 = b + dl;
    return (fabs(cyk_wrap(a1 - tg)) <= fabs(cyk_wrap(a2 - tg))) ? a1 : a2;
}

/* pitch angle (deg) from the clockwise tangent to the chord, blade j at time t */
static double cyk_pitch_deg(int j, double t)
{
    double psi = j * CYK_PI / 2.0 - cyk_theta(t);
    return cyk_wrap(cyk_alpha(psi) - (psi - CYK_PI / 2.0)) * 180.0 / CYK_PI;
}

/* Angular velocities for a time step that ends at t (Fluent passes the new time level):
 * the angle increment over [t - dt, t] divided by dt, so the mesh lands exactly on the
 * kinematic position at the end of every step (no drift over many revolutions).
 * Rotor: absolute, about +z (negative = clockwise).
 * Blade j: RELATIVE to the rotor zone, about its pivot, about +z.                             */
static double cyk_rotor_omega(double t, double dt)
{
    return -(cyk_theta(t) - cyk_theta(t - dt)) / dt;
}

static double cyk_blade_rel_omega(int j, double t, double dt)
{
    double th1 = cyk_theta(t), th0 = cyk_theta(t - dt);
    double a1 = cyk_alpha(j * CYK_PI / 2.0 - th1), a0 = cyk_alpha(j * CYK_PI / 2.0 - th0);
    /* orientation in the rotor frame = absolute orientation + Theta (the frame turned by -Theta) */
    return (cyk_wrap(a1 - a0) + (th1 - th0)) / dt;
}
#endif
