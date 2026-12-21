"""Self-contained Milky Way orbit integrator (galpy C-ext is unavailable).

Potential: Miyamoto-Nagai disk + spherical logarithmic halo (bulge neglected;
subdominant at R=8 kpc). Calibrated to local constraints:
    v_c(8 kpc) = 232.3 km/s,  nu(8) ~ 74 km/s/kpc  (T_z ~ 83 Myr).

Units for integration: length kpc, time Myr, velocity kpc/Myr.
    VEL = 1 km/s in kpc/Myr            = 1.022712e-3
    ACC = 1 (km/s)^2/kpc in kpc/Myr^2  = VEL^2
"""
import numpy as np
from scipy.integrate import solve_ivp

G = 4.30091e-6            # kpc (km/s)^2 Msun^-1
VEL = 1.022712165e-3      # kpc/Myr per km/s
ACC = VEL**2              # kpc/Myr^2 per (km/s)^2/kpc

# ---- calibration targets ----
VC_TARGET = 232.3         # km/s at R=8
NU_TARGET = 74.0          # km/s/kpc vertical frequency at R=8


class MWPotential:
    def __init__(self, Md, a, b, vh, rc=0.5):
        self.Md, self.a, self.b, self.vh, self.rc = Md, a, b, vh, rc

    # --- potential (km/s)^2, R,z in kpc ---
    def phi(self, R, z):
        A = self.a + np.sqrt(z**2 + self.b**2)
        phi_d = -G * self.Md / np.sqrt(R**2 + A**2)
        phi_h = 0.5 * self.vh**2 * np.log(R**2 + z**2 + self.rc**2)
        return phi_d + phi_h

    # --- acceleration components in (km/s)^2/kpc (i.e. -grad phi) ---
    def accel_kms(self, x, y, z):
        R = np.sqrt(x**2 + y**2)
        Rt = np.sqrt(z**2 + self.b**2)
        A = self.a + Rt
        den_d = (R**2 + A**2)**1.5
        den_h = R**2 + z**2 + self.rc**2
        dph_dR = G * self.Md * R / den_d + self.vh**2 * R / den_h
        dph_dz = G * self.Md * A * z / (Rt * den_d) + self.vh**2 * z / den_h
        if R > 1e-9:
            ax = -dph_dR * x / R
            ay = -dph_dR * y / R
        else:
            ax = ay = 0.0
        az = -dph_dz
        return ax, ay, az

    # --- diagnostics ---
    def vcirc(self, R):
        h = 1e-4
        dph_dR = (self.phi(R + h, 0.0) - self.phi(R - h, 0.0)) / (2 * h)
        return np.sqrt(max(R * dph_dR, 0.0))

    def nu(self, R):
        h = 1e-3
        d2 = (self.phi(R, h) - 2 * self.phi(R, 0.0) + self.phi(R, -h)) / h**2
        return np.sqrt(max(d2, 0.0))


def calibrate(a=2.5, b=0.3, rc=0.5):
    """Solve for (Md, vh) hitting vcirc(8)=VC_TARGET and nu(8)=NU_TARGET."""
    from scipy.optimize import fsolve
    def eqs(p):
        Md, vh = p
        pot = MWPotential(Md, a, b, vh, rc)
        return [pot.vcirc(8.0) - VC_TARGET, pot.nu(8.0) - NU_TARGET]
    sol, info, ier, msg = fsolve(eqs, [7e10, 160.0], full_output=True)
    Md, vh = sol
    return MWPotential(Md, a, b, vh, rc), ier == 1, msg


def integrate_back(pot, state0, t_myr, nsteps=700):
    """Integrate state0=[x,y,z,vx,vy,vz] (kpc, kpc/Myr) from t=0 back to t_myr<0.
    Returns (t[Myr], traj[nt,6]) with positions in kpc, velocities kpc/Myr."""
    x, y, z, vx, vy, vz = state0
    def rhs(t, s):
        ax, ay, az = pot.accel_kms(s[0], s[1], s[2])
        return [s[3], s[4], s[5], ax * ACC, ay * ACC, az * ACC]
    t_eval = np.linspace(0.0, t_myr, nsteps)
    sol = solve_ivp(rhs, (0.0, t_myr), [x, y, z, vx, vy, vz],
                    t_eval=t_eval, method='DOP853', rtol=1e-10, atol=1e-12)
    return sol.t, sol.y.T   # (nt,6)


if __name__ == '__main__':
    pot, ok, msg = calibrate()
    print(f'calibration converged: {ok}  ({msg})')
    print(f'  Md = {pot.Md:.4e} Msun,  vh = {pot.vh:.2f} km/s,  a={pot.a}, b={pot.b}, rc={pot.rc}')
    for R in (4.0, 6.0, 8.0, 12.0, 15.0):
        print(f'  v_c({R:4.1f}) = {pot.vcirc(R):6.1f} km/s   nu({R:4.1f}) = {pot.nu(R):5.1f} km/s/kpc')
    print(f'  T_z(8) = {2*np.pi/(pot.nu(8.0)*VEL):.1f} Myr   (nu*VEL -> 1/Myr)')

    # --- circular orbit at R=8: should stay circular, conserve energy ---
    vc = pot.vcirc(8.0) * VEL          # kpc/Myr
    state0 = [8.0, 0.0, 0.020, 0.0, vc, 0.0]
    E0 = 0.5 * (state0[3]**2 + state0[4]**2 + state0[5]**2) + pot.phi(8.0, 0.020) * ACC
    t, traj = integrate_back(pot, state0, -700.0, nsteps=701)
    R = np.hypot(traj[:, 0], traj[:, 1])
    v2 = (traj[:, 3]**2 + traj[:, 4]**2 + traj[:, 5]**2)
    E = 0.5 * v2 + (pot.phi(np.hypot(traj[:, 0], traj[:, 1]), traj[:, 2])) * ACC
    print(f'\ncircular orbit over 700 Myr: R in [{R.min():.4f},{R.max():.4f}] kpc (want ~8.0)')
    print(f'  energy drift |dE/E| = {abs((E-E0)/E0).max():.2e}  (want < 1e-6)')