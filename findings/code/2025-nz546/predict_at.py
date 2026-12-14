import sys, json, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import nbfit
from astropy.time import Time
packed, fitname = sys.argv[1], sys.argv[2]
F = json.load(open(f'./work/fit_{packed}.json'))[fitname]
x = np.array(F['state']); cov = np.array(F['cov'])
rng = np.random.default_rng(3); C = np.vstack([x, rng.multivariate_normal(x, cov, 500)])
for arg in sys.argv[3:]:
    mjd_tai, ra0, de0, stn = arg.split(',')
    t = Time(float(mjd_tai), format='mjd', scale='tai').utc
    o = nbfit.Obs([dict(t=t.isot, ra=float(ra0), dec=float(de0), sra=.1, sdec=.1, stn=stn, src='x')])
    ra, dec, d = nbfit.predict(C, F['jd0'], o.jd_tdb, o.R)
    dra = ((np.radians(float(ra0)) - ra[:, 0] + np.pi) % (2*np.pi) - np.pi) * np.cos(np.radians(float(de0))) / nbfit.ARC
    dde = (np.radians(float(de0)) - dec[:, 0]) / nbfit.ARC
    cc = np.cov(np.vstack([dra[1:], dde[1:]]))
    v = np.array([dra[0], dde[0]])
    md = np.sqrt(v @ np.linalg.inv(cc) @ v)
    print(f'{t.isot} {stn}: pred RA {np.degrees(ra[0,0]):.6f} Dec {np.degrees(dec[0,0]):.6f} dist {d[0,0]:.3f} au | obs-pred {dra[0]:+.2f}" {dde[0]:+.2f}" | clone sd {dra[1:].std():.2f}" {dde[1:].std():.2f}" | Mahalanobis {md:.2f}')
