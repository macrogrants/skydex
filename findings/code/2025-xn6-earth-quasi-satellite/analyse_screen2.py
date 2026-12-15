"""Turning-point classifier over the whole screen. usage: analyse_screen2.py OUTDIR PREFIX"""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import *
outdir, prefix = sys.argv[1], sys.argv[2]
res = {}
for f in sorted(glob.glob(os.path.join(outdir, prefix + 'c??_f.npz'))):
    zf = dict(np.load(f)); zb = dict(np.load(f.replace('_f.npz', '_b.npz')))
    T = np.r_[zb['T'][::-1], zf['T'][1:]]
    for j, des in enumerate(zf['des']):
        phi = np.r_[zb['PHI'][::-1, j], zf['PHI'][1:, j]].astype(float)
        D = np.r_[zb['DIST'][::-1, j], zf['DIST'][1:, j]]
        eps, tps, us = qs_librations(T, phi)
        for e in eps:
            m = (T >= e['t_start']) & (T <= e['t_end'])
            e['dmin'] = float(D[m].min()); e['dmax'] = float(D[m].max())
            e['y0'] = 2000 + (e['t_start'] - 2451545.0) / 365.25; e['y1'] = 2000 + (e['t_end'] - 2451545.0) / 365.25
            e['n_cross'] = e['n_half'] + 1
            e['amp_deg'] = e['amp']
        res[str(des)] = dict(eps=eps)
json.dump(res, open(os.path.join(outdir, prefix + 'episodes2.json'), 'w'))
print('objects with QS:', sum(1 for r in res.values() if r['eps']), file=sys.stderr)
