"""Recalculate the nominal orbit, forecast error and radial velocity tests for S14_437.

From a SkyDex checkout, run this file with the path of de440s.bsp as its
only argument. Uses the earlier Mifflin DE440s routines from this repository.
Python 3.11+, NumPy, SciPy, pyerfa, jplephem, astropy, astropy-iers-data,
a Linux C compiler and the DE440s file are required. No network operations.
The original image search and source selection are separate from these tests.
"""
import sys
import json
import csv
import runpy
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares

root = Path(__file__).resolve().parent
common = root.parents[1] / 'followups/decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py'
sys.argv = [str(common), sys.argv[1], str(root)]
tools = runpy.run_path(str(common))
norm, unit, rms = [tools[key] for key in ('norm', 'unit', 'rms')]
cfg = json.loads((root/'design.json').read_text())
with (root/'positions.csv').open() as stream:
    rows = list(csv.DictReader(stream))
model = tools['evaluate'](rows, cfg['stations'], cfg['epoch_mjd_tdb'])
sun = np.array(cfg['sun'])
state = np.array(cfg['state'])
forecast = np.array(cfg['forecast'])
cov = np.array(cfg['covariance_arcsec2'])
nominal = model(state, 1.)
pred = model(forecast, 1.)
print('Nominal radial RMS (arcsec)', rms(nominal))
print('28 August omitted, saved forecast miss (arcsec)', norm(pred[-1]))
print('Nominal heliocentric radius (au)', norm((state - sun)[:3]))
assert abs(rms(nominal)-0.04975) < 0.001
assert abs(norm(pred[-1])-0.307) < 0.002
assert norm(model(state, 3.)-nominal).max() < .001

# Resolve the velocity along a fixed axis taken from the example orbit.
# Fit the other two velocity components and all three position coordinates.
# Sun-relative vectors are in equatorial J2000 axes, with au and days as units.
pos, vel = (state-sun).reshape(2,3)
axis = unit(pos)
east = unit(np.cross([0,0,1], axis))
plane = np.array([east, np.cross(axis, east)])
seed = np.r_[pos, plane @ vel]
mu = tools['GM'][0]

def experiment(omitted):
    keep = np.ones(len(rows), dtype=bool)
    keep[omitted] = False
    mask = np.repeat(keep, 2)
    L = np.linalg.inv(np.linalg.cholesky(cov[mask][:,mask]))
    found = []
    for speed in np.arange(-4.5, 4.51, .25):
        def build(y):
            v = plane.T @ y[3:] + axis * speed * 86400 / tools['AU']
            return sun + np.r_[y[:3],v]
        def f(y):
            return L @ model(build(y), 1.)[keep].ravel()
        fit = least_squares(f, seed, x_scale='jac', max_nfev=45, xtol=1e-13, ftol=1e-10)
        if not fit.success:
            raise ArithmeticError(fit.message)
        y = build(fit.x)
        r,v = (y-sun).reshape(2,3)
        energy = .5*(v@v)-mu/norm(r)
        if energy >= 0:
            continue
        a = -.5*mu/energy
        err = model(y, 1.)
        miss = rms(err[~keep]) if omitted else 0.
        found.append([speed,norm(r),a,rms(err[keep]),miss,fit.fun@fit.fun])
    return np.asarray(found)

for name, drop in [('all',[]),('July 26',[0,1]),('July 27',[2,3]),
                   ('August 22',[4]),('August 28',[5])]:
    tab = experiment(drop)
    print(name, len(tab), 'bound trials')
    print('min and max for projected km/s, radius, a, fitted RMS, omitted RMS, chi2')
    print(np.stack([tab.min(0),tab.max(0)]).round(4))
    if drop:
        assert tab[:,4].max() < .36
    else:
        assert tab[:,1].min() > 40 and tab[:,1].max() < 41
