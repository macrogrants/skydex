"""Replay the astrometric comparisons from a SkyDex checkout, using DE440s.

Usage: python replay.py de440s.bsp path/to/data
Based on the earlier James Mifflin SkyDex replay for rubin-rl00jyk-orbit-test.
Run inside a full checkout for access to the gravity integrator. See notes.txt.
Dependencies: Python 3.11+, numpy, scipy, pyerfa, astropy, astropy-iers-data,
jplephem and a Linux C compiler. Uses the integrator from the author's
mifflin-decam-subaru-links entry. No network requests or pixel downloads.

design.json supplies the observatory constants (east longitude in degrees,
rho*cos(phi'), rho*sin(phi')), barycentric ICRF starting states (au, au/day)
and explicit fit and evaluation subsets. Times are UTC on input and TDB for
dynamics. All rows have equal weight per coordinate. Predictions after fitting
a subset are retrospective tests of a selected association, subject to selection effects.
"""
import sys
import json
import csv
import hashlib
import ctypes
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.utils import iers
from jplephem.spk import SPK
import erfa
iers.conf.auto_download = False
ROOT = Path(sys.argv[2])
K = Path(sys.argv[1])
if hashlib.sha256(K.read_bytes()).hexdigest() != 'c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2':
    raise ValueError('Expected the JPL DE440s ephemeris')
eph = SPK.open(str(K))
AU = 149597870.7
C = 173.14463267424
AS = 206264.8062471
GM = np.array([132712440041.2794, 22031.86855, 324858.592, 403503.235625,
               42828.375816, 126712764.1, 37940584.84, 5794556.4, 6836527.1,
               975.5]) * 86400**2 / AU**3

def jpl(body, t):
    return eph[0, body].compute(2400000.5, t).T / AU

def norm(x):
    return np.linalg.norm(x, axis=-1)

def unit(x):
    return x / norm(x)[..., None]

def rms(x):
    return np.sqrt(np.mean(norm(x)**2))

t0 = np.arange(43000., 63000.)
bodies = np.ascontiguousarray(np.stack([jpl(i, t0) for i in [10, *range(1, 10)]], axis=1))
source = next(q for q in Path(__file__).resolve().parents if q.name == 'findings') / 'code/mifflin-decam-subaru-links/gravity.c'
with tempfile.TemporaryDirectory() as scratch:
    obj = Path(scratch) / 'gravity.so'
    subprocess.run(['cc', '-O3', '-shared', '-fPIC', str(source), '-o', str(obj), '-lm'], check=True)
    lib = ctypes.CDLL(str(obj))
ptr = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS')
lib.advance.argtypes = [ptr, ptr, ptr, ptr, ptr, ctypes.c_int, ctypes.c_double]
lib.advance.restype = None

def evaluate(rows, stations, ep):
    """Return calculated minus observed tangent-plane offsets, in arcseconds."""
    utc = Time([float(r['mjd_utc']) for r in rows], scale='utc', format='mjd')
    t = np.ascontiguousarray(utc.tdb.mjd)
    if min(t.min(), ep) <= 43002 or max(t.max(), ep) >= 62996:
        raise ValueError('Outside interpolator grid')
    lon, x, y = np.array([stations[r['stn']] for r in rows]).T
    p = jpl(3, t) + eph[3, 399].compute(2400000.5, t).T / AU
    lon = np.radians(lon)
    terrestrial = np.column_stack([x*np.cos(lon), x*np.sin(lon), y]) * 6378.137 / AU
    rot = erfa.c2t06a(utc.tt.jd1, utc.tt.jd2, utc.ut1.jd1, utc.ut1.jd2, 0., 0.)
    p += np.einsum('nji,nj->ni', rot, terrestrial)
    a, d = np.radians(np.array([[float(r['ra_deg']), float(r['dec_deg'])] for r in rows])).T
    u = np.stack([np.cos(a)*np.cos(d), np.sin(a)*np.cos(d), np.sin(d)], -1)
    east = unit(np.cross([0., 0., 1.], u))
    basis = np.stack([east, np.cross(u, east)], -2)
    sun = jpl(10, t)

    def residuals(state, step=3.):
        out = np.tile(state, (len(t), 1)).astype(float)
        lib.advance(bodies, GM, np.full(len(t), float(ep)), t, out, len(t), step)
        dr = out[:, :3] - p
        acc = sun - out[:, :3]
        acc *= GM[0] / norm(acc)[:, None]**3
        lt = norm(dr) / C
        for _ in range(3):
            delta = dr - out[:, 3:]*lt[:, None] + .5*acc*lt[:, None]**2
            lt = norm(delta) / C
        return AS * np.einsum('...ij,...j->...i', basis, unit(delta) - u)
    return residuals

def solve(start, model, mask):
    def f(s):
        return model(s)[mask].ravel()
    def jac(s):
        h = np.array([1e-6]*3 + [5e-10]*3)
        return np.array([(f(s+w)-f(s-w))/(2*t) for w,t in zip(np.diag(h),h)]).T
    sol = least_squares(f, start, jac=jac, x_scale='jac', max_nfev=100,
                        ftol=1e-11, xtol=2e-13)
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.x


def run():
    design = json.loads((ROOT / 'design.json').read_text())
    with (ROOT / 'positions.csv').open() as stream:
        data = list(csv.DictReader(stream))
    for obj, spec in design['objects'].items():
        rows = [r for r in data if r['object'] == obj]
        keys = [(r['stn'], round(float(r['mjd_utc'])*86400)) for r in rows]
        if len(keys) != len(set(keys)):
            raise ValueError('Duplicate exposure')
        for test in spec['experiments']:
            fit, check = [np.array([r['subset'] in test[key] for r in rows])
                          for key in ('fit', 'test')]
            if (fit & check).any() or fit.sum() < 4:
                raise ValueError('Invalid experiment')
            ref = spec['external'] if test['frozen'] else spec
            model = evaluate(rows, design['stations'], ref['epoch_mjd_tdb'])
            seed = np.array(ref['barycentric_state'])
            state = seed if test['frozen'] else solve(seed, model, fit)
            err = model(state)
            if norm(err - model(state, 1.)).max() > .001:
                raise ArithmeticError('Step-size check failed')
            # Linearized prediction covariance for withheld coordinates in units
            # of equal assumed variance. Includes errors of the test data.
            z = None
            if check.any() and not test['frozen']:
                h = np.array([1e-6]*3 + [5e-10]*3)
                J = np.stack([(model(state+w)-model(state-w))/(2*d)
                              for w,d in zip(np.diag(h),h)], -1)
                A = J[fit].reshape(-1,6)
                B = J[check].reshape(-1,6)
                scale = np.linalg.norm(A, axis=0)
                T = (B/scale) @ np.linalg.pinv(A/scale)
                V = T @ T.T + np.eye(T.shape[0])
                y = err[check].ravel()
                z = float(np.sqrt(y @ np.linalg.solve(V, y) / y.size) / .25)
            for group, mask in [('fit',fit),('test',check)]:
                if mask.any():
                    yield obj, test['name'], group, np.array(rows)[mask], err[mask], state, z

if __name__ == '__main__':
    with (ROOT / 'residuals.csv').open() as stream:
        stored = {(r['experiment'], r['row']):r for r in csv.DictReader(stream)}
    for obj, test, group, rows, err, state, z in run():
        print(obj, test, group, len(rows), 'radial RMS and maximum (arcsec)',
              round(rms(err),5), round(norm(err).max(),5),
              'scaled prediction RMS', round(z,3) if group == 'test' and z is not None else '-')
        for row,(east,north) in zip(rows,err):
            r = stored.pop((test,row['row']))
            if (r['object'] != obj or r['role'] != group or
                max(abs(east-float(r['east_as'])),abs(north-float(r['north_as']))) > .003):
                raise ArithmeticError((obj,test,row['row']))
    if stored:
        raise ArithmeticError('Unexpected residuals')
