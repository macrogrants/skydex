"""Run in a clean working directory with Python 3, numpy, scipy, pandas, astropy and curl.
Downloads NASA K2 PDCSAP and MIT QLP light curves from MAST. Add --verify for
the pixel, benchmark and shuffle tests (about 190 MB extra, requires matplotlib).
The fit refines the K2 ephemeris. Sector 42 blind period recovery runs separately."""
import sys, subprocess, json
from pathlib import Path
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import least_squares

def fetch(path, url):
    if not Path(path).exists():
        subprocess.run(['curl', '-fsSL', '--retry', '2', url, '-o', path + '.part'], check=True)
        Path(path + '.part').rename(path)
fetch('k2.fits', 'https://archive.stsci.edu/missions/k2/lightcurves/c8/220300000/04000/ktwo220304223-c08_llc.fits')
for i in [42, 43, 70]:
    fetch(f't{i}.fits', f'https://archive.stsci.edu/hlsps/qlp/s00{i}/0000/0003/9972/3316/hlsp_qlp_tess_ffi_s00{i}-0000000399723316_tess_v01_llc.fits')
a = fits.open('k2.fits')
print(a[0].header['OBJECT'], a[0].header['RA_OBJ'])
x = a[1].data
ok = (x['SAP_QUALITY'] == 0) & np.isfinite(x['PDCSAP_FLUX'])
t = x['TIME'][ok]
y = x['PDCSAP_FLUX'][ok]
y = y / np.median(y) - 1
sets = {'K2': (t, y)}
for i in [42, 43, 70]:
    a = fits.open(f't{i}.fits')
    z = a[1].data
    f = z['DET_FLUX' if i == 70 else 'KSPSAP_FLUX']
    j = (z['QUALITY'] == 0) & np.isfinite(f)
    sets[str(i)] = (z['TIME'][j] + 2167, f[j] / np.median(f[j]) - 1)
E = 2598.5512
P = 3.23693
rows = []
for name, (u, w) in sets.items():
    for k in range(round((min(u) - E) * 2 / P), round((max(u) - E) * 2 / P) + 1):
        d = u - E - k * P / 2
        j = abs(d) < 0.16
        if min(sum((d > 0.065) & j), sum((d < -0.065) & j), sum((d < 0) & (d > -0.04)), sum((d > 0) & (d < 0.04))) < 1:
            continue

        def res(q):
            b, m, dep, t0, sig = q
            return b + m * d[j] - dep * np.exp(-0.5 * ((d[j] - t0) / sig) ** 2) - w[j]
        b, m, dep, t0, sig = least_squares(res, [0, 0, 0.005 if k % 2 else 0.027, 0, 0.026], loss='soft_l1', f_scale=0.0006).x
        rows.append([name, k / 2, E + 2454833 + k * P / 2 + t0, dep, sig, t0 * 1440])
df = pd.DataFrame(rows, columns=['source', 'cycle', 'BJD_TDB', 'depth', 'sigma_days', 'residual_minutes'])
prim = df[df.cycle % 1 == 0]
print(df.groupby(['source', df.cycle % 1]).agg({'depth': ['size', 'median', 'min', 'max'], 'residual_minutes': ['median', 'std']}))

def fitline(x):
    return np.polyfit(x.cycle, x.BJD_TDB - 2454833, 1)
p, e = fitline(prim)
rng = np.random.default_rng(42)
bs = np.array([fitline(prim.iloc[rng.integers(len(prim), size=len(prim))]) for _ in range(1500)])
print('period, epoch, scatter', p, e, bs.std(0))
df['residual_minutes'] = (df.BJD_TDB - 2454833 - e - df.cycle * p) * 1440
df.to_csv('timings.csv', index=False)
series = []
for label, names in [('K2 C8', ['K2']), ('TESS 42, 43, 70', ['42', '43', '70'])]:
    points = []
    phase, flux = np.concatenate([np.array([((sets[k][0] - e) / p + 0.2) % 1 - 0.2, sets[k][1]]) for k in names], axis=1)
    for a in np.arange(-0.2, 0.8, 0.005):
        sel = (phase >= a) & (phase < a + 0.005)
        if sel.any():
            points.append([round(float(a + 0.0025), 4), round(float(100 * np.median(flux[sel])), 4)])
    series.append(dict(label=label, points=points))
Path('series.json').write_text(json.dumps(series))
if '--verify' in sys.argv:
    subprocess.run([sys.executable, str(Path(__file__).with_name('verify.py'))], check=True)
