"""Angular orbit fit in a fixed SSB ICRS frame. No object lookup or online ephemeris."""
from dataclasses import dataclass

import numpy as np
import rebound
from astropy import units as u
from astropy.coordinates import EarthLocation
from astropy.time import Time
from astropy.utils import data, iers
from scipy.optimize import least_squares

# NAIF gm_de440.tpc, km^3/s^2. Planet IDs denote system barycentres, including EMB.
GM_KM = {10: 1.3271244004127942e11, 1: 2.2031868551400003e4, 2: 3.2485859200000000e5,
         3: 4.0350323562548019e5, 4: 4.2828375815756102e4, 5: 1.2671276409999998e8,
         6: 3.7940584841799997e7, 7: 5.7945563999999985e6, 8: 6.8365271005803989e6,
         9: 9.7550000000000000e2}
# MPC ObsCodes.html: east longitude (deg), rho*cos(phi'), rho*sin(phi').
MPC = {'T09': (204.52396, 0.941711, 0.337239), 'W84': (289.19358, 0.865572, -0.499793),
       '568': (204.5278, 0.94171, 0.33725), 'T14': (204.53109, 0.941717, 0.337240)}
AU = 149597870.7
YEAR = 365.25
C = 299792.458 * 86400 / AU
ASEC = 180 * 3600 / np.pi
EPOCH = 2457388.5  # 2016-01-01 00 TDB
GM = {i: g * 86400**2 / AU**3 for i, g in GM_KM.items()}
# Fit units AU, AU/Julian year; propagation units AU and TDB day.
DAY_UNITS = np.array([1., 1., 1., 1/YEAR, 1/YEAR, 1/YEAR])
STEP = 1.e-5  # central differences, displacement in AU or AU/Julian year


def terrestrial(code):
    lon, c, s = MPC[code]
    lon = np.deg2rad(lon)
    return 6378.137 * np.array([c*np.cos(lon), c*np.sin(lon), s])


@dataclass(frozen=True)
class Receptions:
    t: np.ndarray
    observer: np.ndarray

    def subset(self, use):
        return Receptions(self.t[use], self.observer[use])


def receive(kernel, utc, codes):
    """Construct observer anew from UTC, IERS-B, MPC and Earth DE440s."""
    data.conf.allow_internet = False
    iers.conf.auto_download = False
    locations = EarthLocation.from_geocentric(*np.array([terrestrial(c) for c in codes]).T, unit=u.km)
    with iers.earth_orientation_table.set(iers.IERS_B.open(iers.IERS_B_FILE)):
        time = Time(utc, scale='utc', location=locations)
        site = locations.get_gcrs_posvel(time)[0].xyz.to_value(u.km)
        jd, fraction = time.tdb.jd1, time.tdb.jd2
    earth = kernel[0, 3].compute(jd, fraction) + kernel[3, 399].compute(jd, fraction)
    return Receptions(jd - EPOCH + fraction, ((earth + site)/AU).T)


def frame(ra_deg, dec_deg):
    a, d = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    ca, sa, cd, sd = np.cos(a), np.sin(a), np.cos(d), np.sin(d)
    east = np.column_stack((-sa, ca, np.zeros_like(sa)))
    north = np.column_stack((-sd*ca, -sd*sa, cd))
    ray = np.column_stack((cd*ca, cd*sa, sd))
    return np.stack((east, north, ray), axis=1)


def tangent(vectors, axes):
    """Gnomonic arcsec in the supplied local east/north axes, shape (dates, clones, 2)."""
    v = vectors @ axes.transpose(0, 2, 1)
    if np.any(v[..., 2] <= 0):
        raise ValueError('ray inversion outside the tangent hemisphere')
    return ASEC * v[..., :2] / v[..., 2, None]


def starting_ray_fit(times, axes, whiten):
    # Minimise the two components of the miss vector normal to each observed ray,
    # temporarily assuming straight-line motion. No orbital-distance or energy prior.
    t = times.t / YEAR
    normals = axes[:, :2]
    a = np.concatenate((normals, normals*t[:, None, None]), axis=2)
    b = (normals @ times.observer[:, :, None]).reshape(len(t), 2)
    aw = (whiten @ a.reshape(len(t), -1)).reshape(-1, 6)
    x, _, rank, _ = np.linalg.lstsq(aw, (whiten @ b).ravel(), rcond=None)
    if rank != 6:
        raise ValueError('degenerate initial ray fit')
    return x


def clones(x, step=STEP):
    d = np.eye(6)*step
    return np.vstack((x, x+d, x-d))


def difference(y, step=STEP):
    return ((y[:, 1:7] - y[:, 7:13]) / (2*step)).transpose(0, 2, 1)


class Propagator:
    """Newtonian IAS15. Exactly massless simultaneous trajectories for numerical Jacobians."""
    def __init__(self, kernel):
        mass = np.array(list(GM.values()))
        xv = np.array([np.concatenate(kernel[0, i].compute_and_differentiate(EPOCH)) for i in GM])/AU
        self.mass = mass
        self.base = rebound.Simulation()
        self.base.G = 1.
        self.base.integrator = 'ias15'
        self.base.integrator.epsilon = 1.e-9
        self.base.dt = 1.
        for m, (x, y, z, vx, vy, vz) in zip(mass, xv, strict=True):
            self.base.add(m=m, x=x, y=y, z=z, vx=vx, vy=vy, vz=vz)
        self.base.N_active = len(mass)

    def propagate(self, offsets, states):
        base = self.base.copy()
        for x, y, z, vx, vy, vz in states * DAY_UNITS:
            base.add(m=0., x=x, y=y, z=z, vx=vx, vy=vy, vz=vz)
        order = np.argsort(offsets)
        cut = np.searchsorted(offsets[order], 0.)
        out = np.empty((len(order), base.N, 6))
        for indices in (order[:cut][::-1], order[cut:]):
            if not len(indices):
                continue
            sim = base.copy()
            for i in indices:
                sim.integrate(float(offsets[i]), exact_finish_time=1)
                sim.serialize_particle_data(xyzvxvyvz=out[i])
        return out

    def rays(self, times, states):
        xv = self.propagate(times.t, states)
        n = len(self.mass)
        target = xv[:, n:]
        diff = xv[:, None, :n, :3] - target[:, :, None, :3]
        invr3 = np.einsum('...i,...i->...', diff, diff)**(-1.5)
        acc = np.einsum('npki,npk,k->npi', diff, invr3, self.mass)
        r = target[:, :, :3] - times.observer[:, None, :]
        v = target[:, :, 3:]
        # Observer stays at reception. Taylor-expand only the short light trip,
        # including curvature; validate separately against direct integrations.
        emission = r
        for _ in range(3):
            tau = np.linalg.norm(emission, axis=2, keepdims=True) / C
            emission = r + tau*(0.5*tau*acc - v)
        return emission


def invert(prop, times, axes, noise):
    # noise is one-axis covariance between epochs. E and N have the same model.
    white = np.linalg.inv(np.linalg.cholesky(noise))
    x0 = starting_ray_fit(times, axes, white)
    last = None
    residual = jacobian = None

    def evaluate(x):
        nonlocal last, residual, jacobian
        if not np.array_equal(x, last):
            z = tangent(prop.rays(times, clones(x)), axes)
            residual = (white @ z[:, 0]).ravel()
            jacobian = (white @ difference(z).reshape(len(z), -1)).reshape(-1, 6)
            last = x.copy()
        return residual, jacobian

    result = least_squares(lambda x: evaluate(x)[0], x0, jac=lambda x: evaluate(x)[1],
                           method='lm', x_scale='jac', max_nfev=50,
                           ftol=1.e-10, gtol=1.e-10, xtol=2.e-13)
    if not result.success:
        raise ValueError(result.message)
    return result.x
