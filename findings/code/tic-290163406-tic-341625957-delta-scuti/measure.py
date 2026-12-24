"""Frequency and amplitude in sectors 62, 63, 88, 89 and 90 (mean and standard error over sectors).
Run in the folder that holds stars.csv; downloads any missing cutouts."""
import csv, os
import numpy as np
import ana
from fetch import one
F0 = {'290163406': 15.183, '341625957': 23.313}   # sector 89 peaks from ana.py
if __name__ == '__main__':
    os.makedirs('lc', exist_ok=True)
    pos = {r['tic']: (float(r['ra']), float(r['dec'])) for r in csv.DictReader(open('stars.csv'))}
    for tic, f0 in F0.items():
        v = []
        for s in (62, 63, 88, 89, 90):
            one((tic, *pos[tic], s))
            t, m, _ = ana.lc(tic, s)
            f, a = ana.spec(t, m, f0 - .05, f0 + .05, 200)
            v.append((f[a.argmax()], a.max()))
        v = np.array(v); e = v.std(0, ddof=1) / len(v) ** .5
        print(tic, 'f = %.4f +- %.4f c/d, A = %.2f +- %.2f ppt' % (v[:, 0].mean(), e[0], v[:, 1].mean(), e[1]))
