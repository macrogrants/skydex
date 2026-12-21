"""Recheck the S/2023 U 1 identifications with DE440s and the supplied covariance.
Run python3 replay.py de440s.bsp path/to/data inside a SkyDex checkout.
This uses the gravity integrator in mifflin-decam-subaru-links and modifies the
earlier rubin-rl00jyk-orbit-test code for a planetary satellite. See notes.txt.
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
source = Path(__file__).resolve().parents[2] / 'code/mifflin-decam-subaru-links/gravity.c'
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

    def residuals(state, step=1.):
        y = np.tile(state, (len(t),1)).astype(float)
        lib.advance(bodies, GM, np.full(len(t),float(ep)), t, y, len(t), step)
        lt = norm(y[:,:3] - p)/C
        for j in range(3):
            retarded = y.copy()
            lib.advance(bodies, GM, t, t-lt, retarded, len(t), step)
            v = retarded[:,:3] - p
            lt = norm(v)/C
        return AS*np.einsum('...ij,...j->...i', basis, unit(v) - u)
    return residuals

def replay():
    cfg = json.loads((ROOT/'design.json').read_text())
    with (ROOT/'positions.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 20
    model = evaluate(rows, cfg['stations'], cfg['epoch_mjd_tdb'])
    V = np.eye(40)*.30**2
    V[:6,:6] = cfg['nightly_covariance_arcsec2']
    np.linalg.cholesky(V)
    start = np.array(cfg['barycentric_state'])
    for label, omit in cfg['omit_rows'].items():
        use = np.array([int(r['row']) not in omit for r in rows])
        mask = np.repeat(use,2)
        W = np.linalg.inv(np.linalg.cholesky(V[mask][:,mask]))
        def fun(x):
            return W @ model(x)[use].ravel()
        h = np.array([2.e-8]*3+[2.e-11]*3)
        def jac(x):
            return np.stack([(fun(x+w)-fun(x-w))/(2*d)
                             for w,d in zip(np.diag(h),h)],1)
        fit = least_squares(fun, start, jac=jac, x_scale='jac',
                            max_nfev=40, ftol=1.e-9, xtol=2.e-13)
        if not fit.success:
            raise ArithmeticError(fit.message)
        err = model(fit.x)
        diff = norm(err - model(fit.x, .5)).max()
        if diff > .001:
            raise ArithmeticError('Integration step check failed')
        yield label, err, use, 2.*fit.cost, diff, fit.x

if __name__ == '__main__':
    with (ROOT/'residuals.csv').open() as f:
        ref = {(r['experiment'],int(r['row'])):r for r in csv.DictReader(f)}
    for label, err, use, chi2, diff, state in replay():
        print(label, 'chi2', round(chi2,5), 'dof', 2*use.sum()-6,
              '2008 radial offsets in arcsec', norm(err[:3]).round(5),
              'later radial RMS', round(rms(err[3:]),5),
              'step test', round(diff,7))
        for i,(e,n) in enumerate(err):
            row = ref.pop((label,i+1))
            if (row['role'] != ('fit' if use[i] else 'test') or
                max(abs(e-float(row['east_as'])),abs(n-float(row['north_as']))) > .003):
                raise ArithmeticError((label,i+1))
    if ref:
        raise ArithmeticError('Unexpected rows')
