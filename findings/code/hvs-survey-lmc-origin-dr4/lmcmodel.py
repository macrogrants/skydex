"""Time-dependent Milky Way + LMC model for back-tracing hypervelocity stars.

MW   : Miyamoto-Nagai disk (6.8e10 Msun, a=3, b=0.28 kpc) + Hernquist bulge (5e9, a=0.5) + NFW halo with virial mass
       M200 (0.8e12 'light' or 1.5e12 'heavy'); the NFW scale radius is solved so that v_c(8.122 kpc) = 229 km/s in
       both, i.e. both MWs match the local rotation curve and differ in their outer mass (escape speed).
LMC  : Hernquist sphere of mass M_LMC (1e11 or 2e11), scale radius set so v_c(8.7 kpc) = 91.7 km/s (van der Marel &
       Kallivayalil 2014; the Erkal et al. 2019 convention). Present phase space: RA 80.894, Dec -69.756,
       d = 49.59 kpc (Pietrzynski+2019), pm = (1.910, 0.229) mas/yr (Kallivayalil+2013), v_los = 262.2 km/s.
Dynamics (rigid-body, as in Gomez+2015 / Erkal+2019): the MW centre and the LMC centre are point masses moving under
       each other's full potential (MW reflex motion included); the LMC also feels Chandrasekhar dynamical friction from
       the MW halo with ln(Lambda) = ln(1 + r / (1.6 a_LMC)) ... floored at 1, and sigma = v_c(r)/sqrt(2).
       The centre trajectories are integrated once (leapfrog, dt = 0.05 Myr) and tabulated; test particles are then
       integrated in the potential of the two moving centres (prescribed), forward or backward in time.
Frame: inertial; at t = 0 the MW centre is at rest at the origin of astropy's Galactocentric frame (v4.0).
"""
from math import erf, exp, pi, sqrt

import numpy as np

G = 4.30091e-6           # kpc (km/s)^2 / Msun
KMS = 1.0227121650537077e-3   # 1 km/s in kpc/Myr
C2 = KMS ** 2
MD, AD, BD = 6.8e10, 3.0, 0.28
MB, AB = 5e9, 0.5
R0, VC0 = 8.122, 229.0
RHOC = 136.0             # critical density, Msun/kpc^3 (h = 0.7)


def _m(u):
    return np.log(1 + u) - u / (1 + u)


class MW:
    def __init__(self, m200):
        self.m200 = m200
        r200 = (3 * m200 / (4 * pi * 200 * RHOC)) ** (1 / 3)
        vd2 = G * MD * R0 ** 2 / (R0 ** 2 + (AD + BD) ** 2) ** 1.5
        vb2 = G * MB * R0 / (R0 + AB) ** 2
        mh_r0 = (VC0 ** 2 - vd2 - vb2) * R0 / G      # halo mass inside R0 required
        # solve rs: m200 * m(R0/rs)/m(r200/rs) = mh_r0
        lo, hi = 1.0, 200.0
        for _ in range(200):
            rs = sqrt(lo * hi)
            f = m200 * _m(R0 / rs) / _m(r200 / rs) - mh_r0
            if f > 0:
                lo = rs
            else:
                hi = rs
        self.rs, self.r200 = rs, r200
        self.M0 = m200 / _m(r200 / rs)

    def acc(self, x):
        R2 = x[..., 0] ** 2 + x[..., 1] ** 2
        z = x[..., 2]
        sb = np.sqrt(z ** 2 + BD ** 2)
        dd = (R2 + (AD + sb) ** 2) ** 1.5
        r = np.sqrt(R2 + z ** 2) + 1e-9
        f = -G * MB / (r + AB) ** 2 / r - G * self.M0 * _m(r / self.rs) / r ** 3
        return np.stack([-G * MD * x[..., 0] / dd + f * x[..., 0], -G * MD * x[..., 1] / dd + f * x[..., 1],
                         -G * MD * z * (AD + sb) / (sb * dd) + f * z], -1)

    def menc(self, r):
        return MD * r ** 3 / (r ** 2 + (AD + BD) ** 2) ** 1.5 + MB * r ** 2 / (r + AB) ** 2 + self.M0 * _m(r / self.rs)

    def rho_halo(self, r):
        u = r / self.rs
        return self.M0 / (4 * pi * self.rs ** 3) / (u * (1 + u) ** 2)

    def vc(self, r):
        return np.sqrt(-self.acc(np.array([[r, 0.0, 0.0]]))[0, 0] * r)


class LMC:
    def __init__(self, mass):
        self.mass = mass
        self.a = sqrt(G * mass * 8.7) / 91.7 - 8.7

    def acc(self, x):
        r = np.linalg.norm(x, axis=-1)[..., None] + 1e-9
        return -G * self.mass * x / (r * (r + self.a) ** 2)


def lmc_now():
    import astropy.units as u
    from astropy.coordinates import SkyCoord, Galactocentric
    c = SkyCoord(ra=80.894 * u.deg, dec=-69.756 * u.deg, distance=49.59 * u.kpc, pm_ra_cosdec=1.910 * u.mas / u.yr,
                 pm_dec=0.229 * u.mas / u.yr, radial_velocity=262.2 * u.km / u.s).transform_to(Galactocentric())
    return c.cartesian.xyz.to(u.kpc).value, c.velocity.d_xyz.to(u.km / u.s).value


class Model:
    """Tabulated centre trajectories from t=0 back to t=-T (and they are reused for forward integration of mocks)."""

    def __init__(self, m200, mlmc, T=1000.0, dt=0.05, reflex=True, friction=True):
        self.mw, self.lmc = MW(m200), LMC(mlmc)
        self.name = f"MW{m200 / 1e12:.1f}e12_LMC{mlmc / 1e11:.0f}e11"
        self.dt, self.n = dt, int(round(T / dt))
        xm, vm = np.zeros(3), np.zeros(3)
        xl, vl = lmc_now()
        vl = vl * KMS
        X_m, X_l, V_m, V_l = [xm.copy()], [xl.copy()], [vm.copy()], [vl.copy()]
        h = -dt

        def acc(xm, vm, xl, vl):
            d = xl - xm
            al = self.mw.acc(d[None])[0] * C2
            am = self.lmc.acc((xm - xl)[None])[0] * C2 if reflex else np.zeros(3)
            if friction:
                vr = (vl - vm) / KMS
                s = np.linalg.norm(vr)
                r = np.linalg.norm(d)
                sig = self.mw.vc(r) / sqrt(2)
                X = s / (sqrt(2) * sig)
                lnL = max(np.log(1 + r / (1.6 * self.lmc.a)), 1.0)
                fac = erf(X) - 2 * X / sqrt(pi) * exp(-X * X)
                al = al + (-4 * pi * G ** 2 * self.lmc.mass * self.mw.rho_halo(r) * lnL * fac / s ** 3 * vr) * C2
            return am, al

        am, al = acc(xm, vm, xl, vl)
        for _ in range(self.n):
            vm += 0.5 * h * am; vl += 0.5 * h * al
            xm += h * vm; xl += h * vl
            am, al = acc(xm, vm, xl, vl)
            vm += 0.5 * h * am; vl += 0.5 * h * al
            X_m.append(xm.copy()); X_l.append(xl.copy()); V_m.append(vm.copy()); V_l.append(vl.copy())
        self.t = -dt * np.arange(self.n + 1)                 # Myr, 0 .. -T
        self.xm, self.xl = np.array(X_m), np.array(X_l)
        self.vm, self.vl = np.array(V_m) / KMS, np.array(V_l) / KMS   # km/s

    def acc(self, x, k):
        return (self.mw.acc(x - self.xm[k]) + self.lmc.acc(x - self.xl[k])) * C2

    def integrate(self, pos, vel, k0=0, k1=None, every=0):
        """Leapfrog test particles on the centre grid from index k0 to k1 (k1 > k0: backward in time; k1 < k0:
        forward). Returns closest approaches to the MW centre (Sgr A*) and LMC centre, computed exactly along each
        straight step segment, with time, offset vector and relative speed at the minimum; optionally a path sample."""
        k1 = self.n if k1 is None else k1
        step = 1 if k1 > k0 else -1
        h = -self.dt * step
        x = np.array(pos, float).copy()
        v = np.array(vel, float).copy() * KMS
        N = len(x)
        out = {c: dict(r=np.full(N, np.inf), t=np.zeros(N), off=np.zeros((N, 3)), vrel=np.zeros(N)) for c in ("gc", "lmc")}
        path = []
        a = self.acc(x, k0)
        k = k0
        while k != k1:
            x_old = x.copy()
            v += 0.5 * h * a
            x += h * v
            k += step
            a = self.acc(x, k)
            v += 0.5 * h * a
            for c, X, V in (("gc", self.xm, self.vm), ("lmc", self.xl, self.vl)):
                d0 = x_old - X[k - step]
                d1 = x - X[k]
                dd = d1 - d0
                s = np.clip(-np.sum(d0 * dd, 1) / np.maximum(np.sum(dd * dd, 1), 1e-30), 0, 1)
                dmin = d0 + s[:, None] * dd
                r = np.linalg.norm(dmin, axis=1)
                m = r < out[c]["r"]
                if m.any():
                    o = out[c]
                    o["r"][m] = r[m]
                    o["t"][m] = self.t[k - step] + s[m] * (self.t[k] - self.t[k - step])
                    o["off"][m] = dmin[m]
                    o["vrel"][m] = np.linalg.norm(v[m] / KMS - V[k][None], axis=1) if m.sum() else 0
            if every and (k % every == 0):
                path.append((self.t[k], x.copy()))
        return out, x, v / KMS, path
