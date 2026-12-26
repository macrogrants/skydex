"""Is the dip at 4100-4320 A a fault of the SDSS exposure? Its depth in every blue star of the same exposure.
Needs the spectra of field 101033, MJD 60123 (SDSS DR20, v6_2_1, daily/lite): uv run --with numpy,astropy python check_neighbours.py <folder>
Writes neighbours.csv: catalogue number, BP-RP, signal-to-noise per pixel, depth (negative = dip) and error."""
import glob, sys, numpy as np
from astropy.io import fits
OWN = {'27021598875195748': 'WDJ2043+0705', '27021598875197578': 'WDJ2044+0713'}; WIN = (4100, 4320); edges = np.arange(3800., 9216., 15.); C = (edges[1:] + edges[:-1]) / 2; out = []
for f in sorted(glob.glob(sys.argv[1] + '/spec-101033-60123-*.fits')):
    with fits.open(f) as h:
        t = h[2].data; col = float(t['BP_MAG'][0]) - float(t['RP_MAG'][0]); sn = float(t['SN_MEDIAN_ALL'][0])
        if not (col < .45 and sn > 2): continue
        d = h[1].data; w = 10 ** d['LOGLAM'].astype(float); v = d['IVAR'].astype(float); y = np.nan_to_num(d['FLUX'].astype(float))
    for a, b in ((5567, 5589), (5885, 5901), (6296, 6305), (6359, 6369), (6862, 6925), (7592, 7695)): v[(w > a) & (w < b)] = 0
    k = np.digitize(w, edges) - 1; ok = (k >= 0) & (k < len(C)); s = np.bincount(k[ok], v[ok], len(C)); y = np.bincount(k[ok], (v * y)[ok], len(C)) / np.where(s > 0, s, 1)
    ok = (s > 0) & (C > 3830) & (C < 9000); win = (C > WIN[0]) & (C < WIN[1]); V = np.polynomial.chebyshev.chebvander((C - 6415) / 2585, 5); r = np.sqrt(s); g = ok & ~win
    m = V @ np.linalg.lstsq(V[g] * r[g, None], (y * r)[g], rcond=None)[0]; chi = np.sum(((y - m) * r)[g] ** 2) / (g.sum() - 6); q = (r * m) ** 2; k = ok & win
    n = f.split('-')[-1][:-5]; out.append((OWN.get(n, ''), n, col, sn, np.sum((y / m - 1)[k] * q[k]) / q[k].sum(), np.sqrt(max(chi, 1) / q[k].sum())))
out.sort(key=lambda x: x[4])
with open('neighbours.csv', 'w') as o:
    o.write('star,catalogid,bp_rp,sn,depth,err\n'); [o.write('%s,%s,%.2f,%.1f,%.3f,%.3f\n' % x) for x in out]
oth = np.array([x[4] for x in out if not x[0]]); print(*['%s %.3f +- %.3f' % (x[0], x[4], x[5]) for x in out if x[0]], '| %d other blue stars: lowest %.3f, median %.3f, %d below zero' % (len(oth), oth.min(), np.median(oth), (oth < 0).sum()))
