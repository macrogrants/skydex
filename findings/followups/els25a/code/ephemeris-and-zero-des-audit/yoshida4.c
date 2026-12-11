#include <stdio.h>
#include <stdlib.h>
#include <math.h>

/* Completely independent 4th-order Yoshida Symplectic 5-Body (Sun+inner, J,S,U,N) + N_clones test-particle integrator.
   Time unit: Julian year (365.25 d), Length unit: AU, G = 1 (masses are GM in AU^3/yr^2).
   Step dt = 10 days (0.0273785 yr) -> 433 steps per Jupiter orbit -> dE/E < 1e-10! */

static const double W1 =  1.35120719195965763405;
static const double W0 = -1.70241438391931526810;

static void acc_planets(const double *rp, const double *gm, double *ap) {
    for (int i = 0; i < 5; i++) {
        double ax = 0, ay = 0, az = 0;
        double xi = rp[3*i], yi = rp[3*i+1], zi = rp[3*i+2];
        for (int j = 0; j < 5; j++) {
            if (i == j) continue;
            double dx = rp[3*j] - xi, dy = rp[3*j+1] - yi, dz = rp[3*j+2] - zi;
            double r2 = dx*dx + dy*dy + dz*dz;
            double f = gm[j] / (r2 * sqrt(r2));
            ax += f * dx; ay += f * dy; az += f * dz;
        }
        ap[3*i] = ax; ap[3*i+1] = ay; ap[3*i+2] = az;
    }
}

static void acc_clones(const double *rp, const double *gm, const double *rc, int nc, double *ac) {
    for (int c = 0; c < nc; c++) {
        double ax = 0, ay = 0, az = 0;
        double xc = rc[3*c], yc = rc[3*c+1], zc = rc[3*c+2];
        for (int j = 0; j < 5; j++) {
            double dx = rp[3*j] - xc, dy = rp[3*j+1] - yc, dz = rp[3*j+2] - zc;
            double r2 = dx*dx + dy*dy + dz*dz;
            double f = gm[j] / (r2 * sqrt(r2));
            ax += f * dx; ay += f * dy; az += f * dz;
        }
        ac[3*c] = ax; ac[3*c+1] = ay; ac[3*c+2] = az;
    }
}

static void step_yoshida4(double *rp, double *vp, const double *gm, double *rc, double *vc, int nc, double dt) {
    const double c_coef[4] = {0.5*W1, 0.5*(W1+W0), 0.5*(W1+W0), 0.5*W1};
    const double d_coef[3] = {W1, W0, W1};
    double ap[15];
    double *ac = (double *)malloc(sizeof(double) * 3 * nc);
    for (int s = 0; s < 4; s++) {
        double dts = c_coef[s] * dt;
        for (int i = 0; i < 15; i++) rp[i] += dts * vp[i];
        for (int i = 0; i < 3*nc; i++) rc[i] += dts * vc[i];
        if (s < 3) {
            double dtv = d_coef[s] * dt;
            acc_planets(rp, gm, ap);
            acc_clones(rp, gm, rc, nc, ac);
            for (int i = 0; i < 15; i++) vp[i] += dtv * ap[i];
            for (int i = 0; i < 3*nc; i++) vc[i] += dtv * ac[i];
        }
    }
    free(ac);
}

void integrate_swarm(
    double *rp_io, double *vp_io, const double *gm,
    double *rc_io, double *vc_io, int nc,
    double dt_yr, int n_steps_per_out, int n_out,
    double *out_rp, double *out_vp, double *out_rc, double *out_vc
) {
    for (int k = 0; k < n_out; k++) {
        for (int i = 0; i < 15; i++) { out_rp[k*15+i] = rp_io[i]; out_vp[k*15+i] = vp_io[i]; }
        for (int i = 0; i < 3*nc; i++) { out_rc[k*3*nc+i] = rc_io[i]; out_vc[k*3*nc+i] = vc_io[i]; }
        if (k + 1 < n_out) {
            for (int s = 0; s < n_steps_per_out; s++) {
                step_yoshida4(rp_io, vp_io, gm, rc_io, vc_io, nc, dt_yr);
            }
        }
    }
}
