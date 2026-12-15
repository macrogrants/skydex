"""Quasi-satellite phases of each clone.
usage: analyse_clones.py OUTDIR TAG [LIMIT_DEG]   (TAG e.g. 2025XN6 or 2025XN6_ml)
A QS phase is a maximal interval with |phi| < LIMIT (default 60 deg, smoothed over 1 yr) in which phi turns
back at least once on each side of 0 (turning points of opposite sign, from qs_librations)."""
import sys, os, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qslib import *
outdir, tag = sys.argv[1], sys.argv[2]
LIM = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
yr = lambda jd: 2000 + (jd - 2451545.0) / 365.25
NOW = 2461389.5  # 2026-12-15
out = {}
for f in sorted(glob.glob(os.path.join(outdir, f'cl_{tag}_c?_f.npz'))):
    zf = dict(np.load(f)); fb = f.replace('_f.npz', '_b.npz')
    zb = dict(np.load(fb)) if os.path.exists(fb) else {k: v[:1] for k, v in zf.items()}
    T = np.r_[zb['T'][::-1], zf['T'][1:]]
    for j, ci in enumerate(zf['idx']):
        phi = np.r_[zb['PHI'][::-1, j], zf['PHI'][1:, j]].astype(float)
        A = np.r_[zb['A'][::-1, j], zf['A'][1:, j]]; D = np.r_[zb['DIST'][::-1, j], zf['DIST'][1:, j]]
        eps, tps, us = qs_librations(T, phi)
        w = np.abs(wrap(us)) < np.radians(LIM)
        # maximal runs of w
        edges = np.flatnonzero(np.diff(np.r_[0, w.astype(int), 0]))
        phases = []
        for s, e in zip(edges[::2], edges[1::2]):
            t0, t1 = T[s], T[e - 1]
            tp_in = [tp for tp in tps if t0 <= tp[0] <= t1]
            signs = {np.sign(wrap(np.array(tp[1]))) for tp in tp_in}
            if len(signs) == 2:
                m = slice(s, e)
                phases.append(dict(y0=yr(t0), y1=yr(t1), open0=bool(s == 0), open1=bool(e == len(T)), n_turn=len(tp_in),
                                   turns=[(round(yr(tp[0]), 1), round(float(np.degrees(wrap(np.array(tp[1])))), 1)) for tp in tp_in],
                                   amin=float(A[m].min()), amax=float(A[m].max()), dmin=float(D[m].min()), dmax=float(D[m].max())))
        k = np.argmin(abs(T - NOW))
        out[int(ci)] = dict(phases=phases, phi_now=float(np.degrees(wrap(us[k]))), a_now=float(A[k]))
json.dump(out, open(os.path.join(outdir, f'phases_{tag}_{int(LIM)}.json'), 'w'))
n = len(out)
now = [c for c, r in out.items() if any(p['y0'] <= yr(NOW) <= p['y1'] for p in r['phases'])]
anyp = [c for c, r in out.items() if r['phases']]
print(f'{tag}: {n} clones; QS phase (|phi|<{LIM:.0f}, turns both sides) containing 2026-12-15: {len(now)}; any QS phase 1799-2401: {len(anyp)}')
if now:
    st = np.array([[p['y0'], p['y1'], p['n_turn']] for c in now for p in out[c]['phases'] if p['y0'] <= yr(NOW) <= p['y1']])
    for q in (0, 5, 50, 95, 100):
        print(f'  pct {q:3d}: start {np.percentile(st[:,0], q):7.1f}  end {np.percentile(st[:,1], q):7.1f}  turns {np.percentile(st[:,2], q):.0f}')
if 0 in out:
    print('nominal:', json.dumps(out[0]['phases'], indent=None)[:1500], 'phi_now', out[0]['phi_now'], 'a_now', out[0]['a_now'])
