"""NGC 7250: F350LP series of red stars over 75 days in late 2013, and the confusion noise near two stars in 2023.

usage: python3 f350lp.py DATA_DIR      (run from this folder, after census.py; writes f350lp_red.csv and prints the noise)
"""
import csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from hstphot import Img, detect, register, forced, tan, untan

T0 = (334.5835550279823, 40.54672060869576); D = sys.argv[1]
LP = ['hst_12880_%s_wfc3_uvis_f350lp_ic13%s_drc.fits' % (v, v) for v in ('94', '95', '96', '97', '98', '99', '0a', '0b', '0c', '0d', '0e')]
ACS = ['hst_17079_%s_acs_wfc_f814w_jeyr%s_drc.fits' % (v, v) for v in ('23', '24', '25', '26')]
R = [r for r in csv.DictReader(open(os.path.join(H, 'sources.csv'))) if r['selected'] == 'early' and r['color']]
ra, dec, early, color = (np.array([float(r[k]) for r in R]) for k in ('ra', 'dec', 'early', 'color')); target = np.array([r['target'] == '1' for r in R])


def series(files, ra, dec, r):
    ref = Img(os.path.join(D, 'hst_12880_99_wfc3_uvis_f814w_ic1399_drc.fits')); d = detect(ref); b = np.argsort(-d[4])[50:8000]; ref = (d[0][b], d[1][b]); F, t = [], []
    for fn in files:
        im = Img(os.path.join(D, fn)); d = detect(im); b = np.argsort(-d[4])[:14000]; register(im, ref, (d[0][b], d[1][b]), T0)
        F.append(forced(im, ra, dec, r)[0] * 10 ** ((31.4 - im.zp) / 2.5)); t.append(im.mjd); del im
    return np.array(F), np.array(t)


F, t = series(LP, ra, dec, 0.12); med = np.nanmedian(F, 0); bright = med > 400
F = F / np.nanmedian(F[:, bright] / med[bright], 1)[:, None]; med = np.nanmedian(F, 0)
scatter = 1.4826 * np.nanmedian(abs(F - med), 0) / med                       # typical fractional scatter against flux
edges = [60, 100, 150, 250, 500, 1000, 3000]; mid = [np.sqrt(a * b) for a, b in zip(edges, edges[1:])]
typ = [np.nanmedian(scatter[(med > a) & (med < b)]) for a, b in zip(edges, edges[1:])]
err = np.interp(np.log(np.clip(med, 60, 3000)), np.log(mid), typ) * med
x = (t - t.mean()) / 37; A = np.c_[np.ones_like(x), x, x * x]; co = np.linalg.pinv(A) @ np.nan_to_num(F); g = np.linspace(x.min(), x.max(), 60); m = np.c_[np.ones_like(g), g, g * g] @ co
swing = (m.max(0) - m.min(0)) / med; c0 = np.nansum(((F - np.nanmean(F, 0)) / err) ** 2, 0); c2 = np.nansum(((F - A @ co) / err) ** 2, 0)
ok = (color > 1.8) & (med > 60) & np.isfinite(F).all(0)
with open(os.path.join(H, 'f350lp_red.csv'), 'w', newline='') as h:
    w = csv.writer(h, lineterminator='\n'); w.writerow(['ra', 'dec', 'target', 'color', 'f814w_2013', 'f350lp_median', 'quad_swing', 'dchi2', 'chi2_quad'] + ['mjd%.1f' % v for v in t])
    for j in np.where(ok)[0]:
        w.writerow(['%.6f' % ra[j], '%.6f' % dec[j], int(target[j]), '%.2f' % color[j], '%.0f' % early[j], '%.0f' % med[j], '%.3f' % swing[j], '%.1f' % (c0 - c2)[j], '%.1f' % c2[j]] + ['%.0f' % v for v in F[:, j]])
print('red stars', ok.sum(), ' smooth swing >= 20%%: %d' % (ok & (swing >= .2) & (c0 - c2 > 20) & (c2 < 30)).sum())

rng = np.random.default_rng(3)
for name, p in (('HSC 85058936', (334.583556, 40.546721)), ('star A', (334.578965, 40.542089))):
    q, th = np.sqrt(rng.uniform(.09, 4, 1500)), rng.uniform(0, 2 * np.pi, 1500); x0, y0 = tan(np.array([p[0]]), np.array([p[1]]), T0)
    a, b = untan(np.r_[x0, x0 + q * np.cos(th)], np.r_[y0, y0 + q * np.sin(th)], T0); f = np.nanmedian(series(ACS, a, b, 0.12)[0], 0); lo, mm, hi = np.nanpercentile(f[1:], [16, 50, 84])
    print('%s in 2023: %.1f nJy, 1500 positions 0.3-2 arcsec away: median %.1f, half the 16-84%% range %.1f' % (name, f[0], mm, (hi - lo) / 2))
