/* cyclo_motion_switch.c (copy of cyclo_motion.c + speed switch, 27-11-2026) - CycloDrone-M2 (CAD v21.1 rev 6) 2D cyclorotor motion for Ansys Fluent.
 *
 * Same kinematics as the team's OpenFOAM production case (tools/cfd/make_cyclo2d.py):
 *   rotor: clockwise about +z, smooth spin-up  w(t) = W (1 - cos(pi t / Tr)) / 2  for t < Tr
 *   blade j: exact four-bar pitch (crank 25 mm, rod 115.08 mm, eccentricity e) about its pivot,
 *            prescribed RELATIVE TO THE ROTOR ZONE:  phi_j(t) = alpha(az0_j - theta(t)) - alpha0_j + theta(t)
 * Rates are angle differences over the step, (phi(t) - phi(t - dt)) / dt, so the summed rotation
 * telescopes exactly to phi(t): no drift (closure requirement from Stasko et al. 2022).
 *
 * Run-time settings (Fluent scheme variables, defaults in brackets):
 *   cyclo/rpm [2480]  cyclo/ramp-revs [2]  cyclo/ecc [0.014 m]  cyclo/tshift [0]  cyclo/b1wall-id [26]
 *   tshift = 1 shifts the evaluation window by one step (only if pitch_check shows a one-step lag).
 */
#include "udf.h"

#define NB 4
#define R_P   0.110      /* pivot radius (m) */
#define CRANK 0.025
#define ROD   0.11508
#define SENSE (-1.0)     /* clockwise */

static real rpv(const char *name, real dflt)
{
    return RP_Variable_Exists_P((char *)name) ? RP_Get_Real((char *)name) : dflt;
}

static real omega_rated(void) { return rpv("cyclo/rpm", 2480.0) * 2.0 * M_PI / 60.0; }

/* rotor angle (rad, positive = clockwise) of the original run at cyclo/rpm */
static real theta_base(real t)
{
    real W = omega_rated();
    real Tr = rpv("cyclo/ramp-revs", 2.0) * 2.0 * M_PI / W;
    if (t <= 0.0) return 0.0;
    if (Tr > 0.0 && t < Tr) return 0.5 * W * (t - Tr / M_PI * sin(M_PI * t / Tr));
    return 0.5 * W * Tr + W * (t - Tr);
}

/* SPEED SWITCH (27-11-2026, v21.3 runs A2): restart from a converged run and continue at cyclo/rpm2 from flow
 * time cyclo/t-switch. The angle is continuous at the switch, so blade azimuth, pitch and pivot stay exact.
 * Without the two variables this is identical to cyclo_motion.c. */
static real theta(real t)
{
    real ts = rpv("cyclo/t-switch", -1.0);
    real W2 = rpv("cyclo/rpm2", -1.0) * 2.0 * M_PI / 60.0;
    if (ts > 0.0 && W2 > 0.0 && t > ts) return theta_base(ts) + W2 * (t - ts);
    return theta_base(t);
}

static real wrapa(real a)
{
    while (a > M_PI) a -= 2.0 * M_PI;
    while (a <= -M_PI) a += 2.0 * M_PI;
    return a;
}

/* absolute chord angle of a blade whose pivot is at azimuth az (four-bar, eccentric angle 0) */
static real alpha(real az)
{
    real E = rpv("cyclo/ecc", 0.014);
    real px = R_P * cos(az), py = R_P * sin(az);
    real tg = az + SENSE * M_PI / 2.0;
    real wx = px - E, wy = py;
    real wl = sqrt(wx * wx + wy * wy);
    real r = (ROD * ROD - CRANK * CRANK - wl * wl) / (2.0 * CRANK * wl);
    real b, dl, a1, a2;
    if (r > 1.0) r = 1.0;
    if (r < -1.0) r = -1.0;
    b = atan2(wy, wx);
    dl = acos(r);
    a1 = b - dl; a2 = b + dl;
    return (fabs(wrapa(a1 - tg)) <= fabs(wrapa(a2 - tg))) ? a1 : a2;
}

static void window(real time, real dtime, real *t0, real *t1)
{
    real s = rpv("cyclo/tshift", 0.0) * dtime;
    *t1 = time + s;
    *t0 = time + s - dtime;
}

static void set_axis(real axis[3], real origin[3], real velocity[3], real ox, real oy)
{
    axis[0] = 0.0; axis[1] = 0.0; axis[2] = 1.0;
    origin[0] = ox; origin[1] = oy; origin[2] = 0.0;
    velocity[0] = velocity[1] = velocity[2] = 0.0;
}

DEFINE_ZONE_MOTION(rotor_motion, omega, axis, origin, velocity, time, dtime)
{
    real t0, t1;
    window(time, dtime, &t0, &t1);
    *omega = -(theta(t1) - theta(t0)) / dtime;          /* clockwise = negative about +z */
    set_axis(axis, origin, velocity, 0.0, 0.0);
}

static real blade_rate(int j, real time, real dtime)
{
    real t0, t1, th0, th1, az0 = 2.0 * M_PI * j / NB;
    window(time, dtime, &t0, &t1);
    th0 = theta(t0); th1 = theta(t1);
    return (wrapa(alpha(az0 - th1) - alpha(az0 - th0)) + (th1 - th0)) / dtime;
}

/* one explicit DEFINE per blade: Fluent scans the source text for DEFINE_ macros.
 * For a zone moving RELATIVE TO another zone, Fluent takes the returned origin as the CURRENT absolute
 * position of the rotation centre (F0 test, 21 Nov: a fixed initial pivot made the blade drift away).
 * cyclo/origin-mode: 2 = pivot at the start of the step (default; F0 check: TE-pivot 52.500 mm all revolution), 1 = end of step (0.4 mm error),
 * 0 = initial pivot (wrong; kept only for the record). */
static void blade_motion(int j, real *omega, real *axis, real *origin, real *velocity, real time, real dtime)
{
    real t0, t1, th = 0.0, az;
    int mode = (int)rpv("cyclo/origin-mode", 2.0);
    window(time, dtime, &t0, &t1);
    if (mode == 1) th = theta(t1);
    else if (mode == 2) th = theta(t0);
    az = 2.0 * M_PI * j / NB - th;
    *omega = blade_rate(j, time, dtime);
    set_axis(axis, origin, velocity, R_P * cos(az), R_P * sin(az));
}

DEFINE_ZONE_MOTION(blade1_motion, omega, axis, origin, velocity, time, dtime)
{
    blade_motion(0, omega, axis, origin, velocity, time, dtime);
}

DEFINE_ZONE_MOTION(blade2_motion, omega, axis, origin, velocity, time, dtime)
{
    blade_motion(1, omega, axis, origin, velocity, time, dtime);
}

DEFINE_ZONE_MOTION(blade3_motion, omega, axis, origin, velocity, time, dtime)
{
    blade_motion(2, omega, axis, origin, velocity, time, dtime);
}

DEFINE_ZONE_MOTION(blade4_motion, omega, axis, origin, velocity, time, dtime)
{
    blade_motion(3, omega, axis, origin, velocity, time, dtime);
}

/* Kinematic check: measured chord angle of blade 1 from its wall nodes vs the four-bar target.
 * Works serial or parallel (global reductions); node 0 appends to pitch_check.csv in the working directory.
 * Columns: time, rotor angle (deg, CW), measured chord angle, target chord angle, error (deg). */
DEFINE_EXECUTE_AT_END(pitch_check)
{
#if !RP_HOST
    Domain *d = Get_Domain(1);
    Thread *tf = Lookup_Thread(d, (int)rpv("cyclo/b1wall-id", 26.0));
    face_t f;
    Node *v;
    int n;
    real t = CURRENT_TIME, th = theta(t);
    real pvx = R_P * cos(-th), pvy = R_P * sin(-th);     /* blade 1 pivot, az0 = 0 */
    real dmax = 0.0, sx = 0.0, sy = 0.0, cnt = 0.0, d2, tex, tey, lmax = 0.0, lx = 0.0, ly = 0.0, gl;
    real cx = 0.0, cy = 0.0, cn = 0.0;
    real meas, targ;
    begin_f_loop(f, tf)
    {
        if (PRINCIPAL_FACE_P(f, tf))
            f_node_loop(f, tf, n)
            {
                v = F_NODE(f, tf, n);
                d2 = (NODE_X(v) - pvx) * (NODE_X(v) - pvx) + (NODE_Y(v) - pvy) * (NODE_Y(v) - pvy);
                if (d2 > dmax) dmax = d2;
                cx += NODE_X(v); cy += NODE_Y(v); cn += 1.0;
            }
    }
    end_f_loop(f, tf)
    dmax = PRF_GRHIGH1(dmax);
    cx = PRF_GRSUM1(cx); cy = PRF_GRSUM1(cy); cn = PRF_GRSUM1(cn);
    if (cn > 0.0) { cx /= cn; cy /= cn; }
    begin_f_loop(f, tf)                                     /* TE = mean of nodes within 0.3 mm of max distance */
    {
        if (PRINCIPAL_FACE_P(f, tf))
            f_node_loop(f, tf, n)
            {
                v = F_NODE(f, tf, n);
                d2 = sqrt((NODE_X(v) - pvx) * (NODE_X(v) - pvx) + (NODE_Y(v) - pvy) * (NODE_Y(v) - pvy));
                if (d2 > sqrt(dmax) - 3.0e-4) { sx += NODE_X(v); sy += NODE_Y(v); cnt += 1.0; }
            }
    }
    end_f_loop(f, tf)
    sx = PRF_GRSUM1(sx); sy = PRF_GRSUM1(sy); cnt = PRF_GRSUM1(cnt);
    if (cnt < 1.0) return;
    tex = sx / cnt; tey = sy / cnt;
    begin_f_loop(f, tf)                                     /* LE = node farthest from the TE */
    {
        if (PRINCIPAL_FACE_P(f, tf))
            f_node_loop(f, tf, n)
            {
                v = F_NODE(f, tf, n);
                d2 = (NODE_X(v) - tex) * (NODE_X(v) - tex) + (NODE_Y(v) - tey) * (NODE_Y(v) - tey);
                if (d2 > lmax) { lmax = d2; lx = NODE_X(v); ly = NODE_Y(v); }
            }
    }
    end_f_loop(f, tf)
    gl = PRF_GRHIGH1(lmax);
    if (lmax < gl) { lx = 0.0; ly = 0.0; cnt = 0.0; } else cnt = 1.0;   /* only the owner contributes */
    lx = PRF_GRSUM1(lx); ly = PRF_GRSUM1(ly); cnt = PRF_GRSUM1(cnt);
    lx /= cnt; ly /= cnt;
    meas = atan2(ly - tey, lx - tex);
    targ = alpha(-th);
    if (I_AM_NODE_ZERO_P)
    {
        FILE *fp = fopen("pitch_check.csv", "a");
        if (fp)
        {
            fprintf(fp, "%.9e,%.6f,%.6f,%.6f,%.6f,%.6e,%.6e,%.6e,%.6e,%.6e,%.6e,%.6e,%.6e,%.6e\n", t, th * 180.0 / M_PI,
                    meas * 180.0 / M_PI, targ * 180.0 / M_PI, wrapa(meas - targ) * 180.0 / M_PI,
                    pvx, pvy, tex, tey, lx, ly, cx, cy, sqrt(dmax));
            fclose(fp);
        }
    }
#endif
}
