"""Fetch the ZTF light curve of one star from the public SNAD mirror and write it in the format of the attached files.

usage: python get_ztf.py <RA deg> <Dec deg> out.csv        (needs numpy and astropy; one star at a time please)
SNAD's times are already heliocentric UTC. We add 69.184 s (UTC to TDB) and the step from the Sun to the barycentre.
Kept: ZTF objects with at least 20 points whose median lies within 0.3 mag of the best covered object of that band; points within 6 sigma."""
import sys, json, csv, urllib.request
import numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
import astropy.units as u

ra, de = float(sys.argv[1]), float(sys.argv[2]); mad = lambda x: 1.4826*np.median(abs(x-np.median(x)))
url = f'https://db.ztf.snad.space/api/v3/data/latest/circle/full/json?ra={ra}&dec={de}&radius_arcsec=3'
J = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'generic-astro-client/1.0'}), timeout=60)); a, d = np.radians([ra, de]); n = np.array([np.cos(d)*np.cos(a), np.cos(d)*np.sin(a), np.sin(d)]); out = []; k = 0
for band in ('zg', 'zr', 'zi'):
    q = [v for v in J.values() if v['meta']['filter'] == band and len(v['lc']) >= 20]
    if not q: continue
    ref = np.median([p['mag'] for p in max(q, key=lambda v: len(v['lc']))['lc']])
    for v in q:
        x = np.array([(p['mjd'], p['mag'], p['magerr']) for p in v['lc']])
        if abs(np.median(x[:, 1])-ref) > .3: continue
        t = x[:, 0]+69.184/86400; sun = get_body_barycentric('sun', Time(t, format='mjd', scale='tdb'), ephemeris='builtin').xyz.to_value(u.au).T; t = t+sun@n*499.004784/86400
        for p, m, e in zip(t, x[:, 1], x[:, 2]):
            if abs(m-np.median(x[:, 1])) < 6*mad(x[:, 1]): out.append((f'{p-59499.5:.6f}', f'{m:.3f}', f'{e:.3f}', band[1], k))
        k += 1
out.sort(key=lambda x: float(x[0]))
with open(sys.argv[3], 'w', newline='') as f: w = csv.writer(f); w.writerow(('time', 'mag', 'err', 'band', 'set')); w.writerows(out)
print(len(out), 'points in', k, 'sets')
