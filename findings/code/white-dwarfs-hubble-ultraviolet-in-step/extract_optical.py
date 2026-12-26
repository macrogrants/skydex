"""Optical light curves -> optical_wdj0412.csv, optical_j1529.csv, optical_gd356.csv. Usage: python extract_optical.py <SNAD json, WDJ0412> <SNAD json, J1529> <SNAD json, GD 356> <Gaia csv of J1529 (t, g_mag, g_flux_over_error)> <output folder>
ZTF: public light curves from the SNAD viewer (its times are already corrected to the Sun; here only UTC -> TDB). Gaia DR4 epoch photometry: barycentric, TCB -> TDB.
Magnitudes are relative to the median of each light curve (ZTF: field, detector and filter separately)."""
import csv, json, os, sys
import numpy as np
from astropy.time import Time
a, b, d, gaia, out = sys.argv[1:6]
def ztf(path):
    rows = []
    for oid, v in json.load(open(path)).items():
        if len(v['lc']) < 15: continue
        t = Time([p['mjd'] for p in v['lc']], format='mjd', scale='utc').tdb.mjd; m = np.array([p['mag'] for p in v['lc']]); e = [p['magerr'] for p in v['lc']]
        rows += [(v['meta']['filter'], oid, f'{x:.6f}', f'{y:.4f}', f'{z:.4f}') for x, y, z in zip(t, m-np.median(m), e)]
    return rows
head = [('band', 'light_curve', 'mjd_tdb', 'mag_minus_median', 'error')]
with open(os.path.join(out, 'optical_wdj0412.csv'), 'w', newline='') as o: csv.writer(o).writerows(head+ztf(a))
with open(os.path.join(out, 'optical_gd356.csv'), 'w', newline='') as o: csv.writer(o).writerows(head+ztf(d))
g = np.genfromtxt(gaia, delimiter=',', names=True); jd = g['t']+2455197.5 if g['t'].max() < 1e5 else g['t']; tdb = jd-1.550519768e-8*(jd-2443144.5003725)-2400000.5
gr = [('G', 'gaia', f'{x:.6f}', f'{y:.4f}', f'{1.0857/z:.4f}') for x, y, z in zip(tdb, g['g_mag']-np.nanmedian(g['g_mag']), g['g_flux_over_error']) if np.isfinite(y) and z > 0]
with open(os.path.join(out, 'optical_j1529.csv'), 'w', newline='') as o: csv.writer(o).writerows(head+gr+ztf(b))
print(len(gr), 'Gaia points')
