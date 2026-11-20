/* ANSYS Fluent UDF for the 2D CycloDrone-M2 (v21.1 rev 6) sliding-mesh case.
 *
 * Compile it (Fluent > User-Defined > Functions > Compiled..., add cyclo_udf.c and the headers
 * cyclo_kin.h and zone_ids.h, Build, Load). Hooks provided:
 *
 *   rotor_motion        DEFINE_ZONE_MOTION  -> cell zone "rotor",  Mesh Motion, UDF
 *   blade1_motion..4    DEFINE_ZONE_MOTION  -> cell zones "blade1".."blade4", Mesh Motion,
 *                                              Relative To Cell Zone = rotor, UDF
 *   cyclo_forces        DEFINE_EXECUTE_AT_END -> Function Hooks > Execute at End
 *                                              writes cyclo_forces.csv every time step
 *
 * The blade zones' motion is RELATIVE to the rotor zone: Fluent first rotates them with the rotor,
 * then about their own pivot by the four-bar pitch increment. The rotation origin of each blade
 * zone is its pivot position at t = 0 (Fluent moves it with the parent zone).
 */
#include "udf.h"
#include "cyclo_kin.h"
#include "zone_ids.h"

static void blade_motion(int j, real *omega, real axis[3], real origin[3], real velocity[3],
                         real time, real dtime)
{
    double a0 = j * CYK_PI / 2.0;
    *omega = (real) cyk_blade_rel_omega(j, (double) time, (double) dtime);
    axis[0] = 0.0; axis[1] = 0.0; axis[2] = 1.0;
    origin[0] = (real) (CYK_R * cos(a0)); origin[1] = (real) (CYK_R * sin(a0)); origin[2] = 0.0;
    velocity[0] = velocity[1] = velocity[2] = 0.0;
}

DEFINE_ZONE_MOTION(rotor_motion, omega, axis, origin, velocity, time, dtime)
{
    *omega = (real) cyk_rotor_omega((double) time, (double) dtime);
    axis[0] = 0.0; axis[1] = 0.0; axis[2] = 1.0;
    origin[0] = origin[1] = origin[2] = 0.0;
    velocity[0] = velocity[1] = velocity[2] = 0.0;
}
DEFINE_ZONE_MOTION(blade1_motion, omega, axis, origin, velocity, time, dtime) { blade_motion(0, omega, axis, origin, velocity, time, dtime); }
DEFINE_ZONE_MOTION(blade2_motion, omega, axis, origin, velocity, time, dtime) { blade_motion(1, omega, axis, origin, velocity, time, dtime); }
DEFINE_ZONE_MOTION(blade3_motion, omega, axis, origin, velocity, time, dtime) { blade_motion(2, omega, axis, origin, velocity, time, dtime); }
DEFINE_ZONE_MOTION(blade4_motion, omega, axis, origin, velocity, time, dtime) { blade_motion(3, omega, axis, origin, velocity, time, dtime); }

/* Forces per unit depth (N/m) on each blade wall and the shaft, and their moments about the
 * rotor axis (origin). Pressure + viscous. One row per time step, appended to cyclo_forces.csv. */
DEFINE_EXECUTE_AT_END(cyclo_forces)
{
#if !RP_HOST
    Domain *d = Get_Domain(1);
    int walls[5] = {ZID_WALL1, ZID_WALL2, ZID_WALL3, ZID_WALL4, ZID_SHAFT};
    real f[5][3], m[5][3], x0[3] = {0.0, 0.0, 0.0};
    real t = CURRENT_TIME;
    int k;
    for (k = 0; k < 5; k++) {
        Thread *tf = Lookup_Thread(d, walls[k]);
        f[k][0] = f[k][1] = f[k][2] = m[k][0] = m[k][1] = m[k][2] = 0.0;
        Compute_Force_And_Moment(d, tf, x0, f[k], m[k], TRUE);
    }
#if RP_NODE
    if (I_AM_NODE_ZERO_P)
#endif
    {
        FILE *fp = fopen("cyclo_forces.csv", "a");
        if (fp != NULL) {
            if (ftell(fp) == 0)
                fprintf(fp, "time,step,theta_deg,pitch1_deg,pitch2_deg,pitch3_deg,pitch4_deg,"
                            "fx1,fy1,mz1,fx2,fy2,mz2,fx3,fy3,mz3,fx4,fy4,mz4,fx_shaft,fy_shaft,mz_shaft\n");
            fprintf(fp, "%.9e,%d,%.6f,%.4f,%.4f,%.4f,%.4f", (double) t, N_TIME,
                    cyk_theta((double) t) * 180.0 / CYK_PI,
                    cyk_pitch_deg(0, t), cyk_pitch_deg(1, t), cyk_pitch_deg(2, t), cyk_pitch_deg(3, t));
            for (k = 0; k < 5; k++)
                fprintf(fp, ",%.6e,%.6e,%.6e", (double) f[k][0], (double) f[k][1], (double) m[k][2]);
            fprintf(fp, "\n");
            fclose(fp);
        }
    }
#endif
}
