"""Repeat the five orbit tests, then project the DECam-only orbit to March 2026.

Run from the SkyDex repository with de440s.bsp as the only argument.
The relative path below points to the shared integrator and fitting routines.
"""
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

base = Path(__file__).resolve().parent
shared = base.parents[2] / 'decam-etno-psdn01/code/rubin-rl00jyk-orbit-test/replay.py'
sys.argv = [str(shared), sys.argv[1], str(base)]
lib = runpy.run_path(str(shared), run_name='__main__')
cfg = json.loads((base / 'design.json').read_text())
spec = cfg['objects']['36a']
with (base / 'positions.csv').open() as stream:
    rows = list(csv.DictReader(stream))
ep = spec['epoch_mjd_tdb']
model = lib['evaluate'](rows, cfg['stations'], ep)
use = np.array([r['subset'] in ('archive', 'june_r') for r in rows])
target = np.array([r['subset'] == 'subaru' for r in rows])
assert use.sum() == 7 and target.sum() == 11
state = lib['solve'](np.array(spec['barycentric_state']), model, use)
without = lib['solve'](state, model, np.array([r['subset'] == 'archive' for r in rows]))
print('Earlier Subaru radial RMS without June (arcsec)', lib['rms'](model(without)[target]))

# Integrate the barycentric equatorial state, then rotate to J2000 ecliptic axes.
date = lib['Time']('2026-03-29T00:00:00', scale='utc')
result = state.copy()
gm = lib['GM']
lib['lib'].advance(lib['bodies'], gm, np.array([ep], dtype=float),
                   np.array([date.tdb.mjd]), result, 1, 1.)
ob = np.deg2rad(23.43929111111)
c, s = np.cos(ob), np.sin(ob)
r, v = result.reshape(2, 3) @ np.array([[1,0,0], [0,c,-s], [0,s,c]])
norm = np.linalg.norm
h = np.cross(r, v)
a = 1 / (2 / norm(r) - v @ v / gm.sum())
e = norm(np.cross(v, h) / gm.sum() - r / norm(r))
i = np.rad2deg(np.arccos(h[2] / norm(h)))
print('2026-03-29 00:00 UTC, barycentric a (au), e, i (deg), q (au)')
print(np.round([a, e, i, a*(1-e)], 7))
assert abs(a-39.40721) < .0001 and abs(i-14.79525) < .0001 and abs(e-.243282) < .00001
