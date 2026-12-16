"""Predictions from the fits in ./work/fit_nz546.json: (1) the 2026 alert from Rubin 2025 + DECam (no alert);
(2) X05 positions at given TAI MJDs from the joint fit (for checking other Rubin visits).
Usage: python3 findings/code/2025-nz546/predict_check.py [mjd_tai ...]"""
import sys, json, numpy as np
import nbfit
from astropy.time import Time
F = json.load(open('./work/fit_nz546.json'))
A = json.load(open('findings/code/2025-nz546/rubin_alert_170631102050336863.json'))[0]
def pred(fit, mjds, n=1000):
    x = np.array(F[fit]['state']); cov = np.array(F[fit]['cov'])
    rows = [dict(t=Time(m, format='mjd', scale='tai').utc.isot, ra=0, dec=0, sra=1, sdec=1, stn='X05', src='x') for m in mjds]
    o = nbfit.Obs(rows); rng = np.random.default_rng(4); C = np.vstack([x, rng.multivariate_normal(x, cov, n)])
    return nbfit.predict(C, F[fit]['jd0'], o.jd_tdb, o.R), rows
(ra, de, _), _ = pred('rubin+decam', [A['r:midpointMjdTai']])
dra = ((np.radians(A['r:ra']) - ra[:, 0] + np.pi) % (2 * np.pi) - np.pi) * np.cos(np.radians(A['r:dec'])) / nbfit.ARC; dde = (np.radians(A['r:dec']) - de[:, 0]) / nbfit.ARC
cc = np.cov(np.vstack([dra[1:], dde[1:]])); v = np.array([dra[0], dde[0]])
print(f'2026 alert vs Rubin 2025 + DECam orbit (alert not used): offset {np.hypot(*v):.2f}" ({v[0]:+.2f}, {v[1]:+.2f}); 1-sigma axes {np.sqrt(np.linalg.eigvalsh(cc))[::-1]}"; Mahalanobis {np.sqrt(v @ np.linalg.inv(cc) @ v):.2f}')
if len(sys.argv) > 1:
    (ra, de, _), rows = pred('rubin+decam+alert', [float(m) for m in sys.argv[1:]])
    for j, r in enumerate(rows):
        sd = np.hypot(((ra[1:, j] - ra[0, j]) * np.cos(de[0, j])).std(), de[1:, j].std()) / nbfit.ARC
        print(f'{r["t"]} UTC  X05: RA {np.degrees(ra[0, j]):.6f}  Dec {np.degrees(de[0, j]):.6f}  (1-sigma {sd:.2f}")')
