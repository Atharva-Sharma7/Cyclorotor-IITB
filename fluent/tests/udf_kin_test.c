/* Mimics Fluent's mesh update: each step the rotor zone turns by omega_rotor*dt and each blade
 * zone additionally turns about its (moving) pivot by omega_rel*dt. Prints, every 15 deg of
 * rotation, the blade pivot positions and absolute chord angles reached this way. */
#include <stdio.h>
#include <stdlib.h>
#include "../udf/cyclo_kin.h"
int main(int argc, char **argv)
{
    double dth = argc > 1 ? atof(argv[1]) : 0.25, revs = argc > 2 ? atof(argv[2]) : 10;
    double dt = dth * CYK_PI / 180.0 / cyk_omega0(), t = 0, rot = 0, rel[4] = {0, 0, 0, 0};
    long n, nsteps = (long) (revs * 360.0 / dth + 0.5), every = (long) (15.0 / dth + 0.5);
    for (n = 1; n <= nsteps; n++) {
        int j;
        t = n * dt;
        rot += cyk_rotor_omega(t, dt) * dt;
        for (j = 0; j < 4; j++) rel[j] += cyk_blade_rel_omega(j, t, dt) * dt;
        if (n % every == 0)
            for (j = 0; j < 4; j++) {
                double a0 = j * CYK_PI / 2;
                printf("%.10e %d %.12f %.12f %.12f\n", t, j, CYK_R * cos(a0 + rot), CYK_R * sin(a0 + rot),
                       cyk_alpha(a0) + rot + rel[j]);
            }
    }
    return 0;
}
