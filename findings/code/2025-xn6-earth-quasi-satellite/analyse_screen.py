"""Merge screen chunks and list QS episodes per object.
usage: analyse_screen.py OUTDIR PREFIX(scr_ or scr_ml_) > table"""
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
        A = np.r_[zb['A'][::-1, j], zf['A'][1:, j]]
        D = np.r_[zb['DIST'][::-1, j], zf['DIST'][1:, j]]
        eps, ev, us = classify(T, phi)
        for e in eps:
            m = (T >= e['t_start']) & (T <= e['t_end'])
            e['dmin'] = float(D[m].min()); e['dmax'] = float(D[m].max())
            e['y0'] = 2000 + (e['t_start'] - 2451545.0) / 365.25; e['y1'] = 2000 + (e['t_end'] - 2451545.0) / 365.25
        res[str(des)] = dict(eps=eps, a_now=float(A[np.argmin(abs(T - JD0))]))
json.dump(res, open(os.path.join(outdir, prefix + 'episodes.json'), 'w'))
n = 0
for des, r in res.items():
    for e in r['eps']:
        n += 1
        print(f"{des:12s} {e['y0']:7.1f} {e['y1']:7.1f} ncross={e['n_cross']:3d} amp={e['amp_deg']:5.1f} d={e['dmin']:.3f}-{e['dmax']:.3f}")
print('objects with QS:', sum(1 for r in res.values() if r['eps']), 'episodes', n, file=sys.stderr)
