"""Drift of an asteroid across the scan (mas/s) from its orbit: Gaia DR4's own state vector, carried to the date of the transit as an ellipse around the Sun.
usage: python orbit_drift.py [transits.csv gaia_state.csv orbits.csv]     (default: the attached test, every tenth transit of sample.csv)
transits.csv needs number, transit_id, epoch, ra, dec, position_angle_scan; gaia_state.csv the columns x_gaia ... vz_gaia as x ... vz; orbits.csv the state vectors (AU, AU/day).
If transits.csv already has a column drift, the two are compared; the result is printed or, with a fourth argument, written to that file."""
import sys
import numpy as np, pandas as pd

A = sys.argv[1:4] if len(sys.argv) > 3 else ['sample.csv', 'gaia_state.csv', 'orbits.csv']
t = pd.read_csv(A[0]).merge(pd.read_csv(A[1]), on='transit_id').merge(pd.read_csv(A[2]), on='number', suffixes=('', '0'))
MU, MAS_S = 0.01720209895 ** 2, 206264806.247 / 86400                  # the Sun's pull (AU^3/day^2); radians per day to mas/s
norm = lambda a: np.linalg.norm(a, axis=1)[:, None]
r0, v0 = t[['x0', 'y0', 'z0']].values, t[['vx0', 'vy0', 'vz0']].values
h = np.cross(r0, v0); ecc = np.cross(v0, h) / MU - r0 / norm(r0); e = norm(ecc)
a = 1 / (2 / norm(r0) - (v0 ** 2).sum(1)[:, None] / MU); n = np.sqrt(MU / a ** 3)
p = ecc / e; q = np.cross(h / norm(h), p); b = a * np.sqrt(1 - e * e)      # axes of the ellipse
E0 = np.arctan2((r0 * q).sum(1)[:, None] / b, (r0 * p).sum(1)[:, None] / a + e)
M = E0 - e * np.sin(E0) + n * (t.epoch - t.epoch_state_vector).values[:, None]
E = M + e * np.sin(M)
for _ in range(30): E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
r = p * a * (np.cos(E) - e) + q * b * np.sin(E)
v = (-p * a * np.sin(E) + q * b * np.cos(E)) * n / (1 - e * np.cos(E))
w = (v - t[['vx', 'vy', 'vz']].values) / norm(r - t[['x', 'y', 'z']].values) * MAS_S          # speed seen from Gaia
ra, de, psi = (np.radians(t[k].values) for k in ('ra', 'dec', 'position_angle_scan'))
east = -np.sin(ra) * w[:, 0] + np.cos(ra) * w[:, 1]
north = -np.sin(de) * np.cos(ra) * w[:, 0] - np.sin(de) * np.sin(ra) * w[:, 1] + np.cos(de) * w[:, 2]
t['drift_from_orbit'] = -np.cos(psi) * east + np.sin(psi) * north
if 'drift' in t:
    x = t.drift_from_orbit - t.drift
    print(f'{len(t)} transits of {t.number.nunique()} asteroids: difference from the column drift, median {x.median():.3f}, 98% within {x.abs().quantile(.98):.3f}, largest {x.abs().max():.3f} mas/s')
o = t[['number', 'transit_id', 'drift_from_orbit']]
if len(sys.argv) > 4: o.to_csv(sys.argv[4], index=False)
else: print(o.head(8).to_string(index=False))
