"""Is the TESS clock right?  An eclipsing star 4 degrees from the target, ASASSN-V J140155.45-751333.7 (Gaia DR4 5790285036556643072, period 0.13153 d), measured in the same way.
Get the cut-outs first (2 to 7 MB each), for N = 38, 39, 65, 66, 93, 99, 100, 101 (sector 102 does not cover this star):
  curl -L -o clock_N.zip "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=210.48105&dec=-75.22602&y=5&x=5&units=px&sector=N"
Then:  uv run --with numpy,scipy,astropy python clock_test.py <folder with the zip files>
Steps: brightness = middle 3 x 3 pixels minus sky, slow changes removed with a sliding median (1 day); times moved to the barycentre for the star itself, middle of each exposure;
the light curve of sector 65 (20 waves) is slid along the others to see how early or late each comes; a straight line through these shifts is the correction to the period.
clock_gaia.csv: Gaia DR4 G brightness of the same star, days after BJD 2457850.5 (TDB), as an independent clock."""
import io, sys, zipfile, numpy as np, astropy.units as u
from astropy.coordinates import get_body_barycentric; from astropy.io import fits; from astropy.time import Time; from scipy.ndimage import median_filter
ra, de = np.radians((210.48105, -75.22602)); star = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]); SEC = (38, 39, 65, 66, 93, 99, 100, 101); H = 20
def load(s):
    z = zipfile.ZipFile(f'{sys.argv[1]}/clock_{s}.zip'); D = fits.open(io.BytesIO(z.read(z.namelist()[0])), memmap=False)[1].data; t = D['TIME'].astype(float) + 2457000; F = D['FLUX'].astype(float)
    ok = (D['QUALITY'] == 0) & np.isfinite(t) & (np.nansum(F, (1, 2)) != 0); F = F[ok]; geo = t[ok] - D['TIMECORR'][ok].astype(float); E = get_body_barycentric('earth', Time(geo, format='jd', scale='tdb')).xyz.to(u.au).value; t = geo + star @ E * 499.0047838 / 86400
    f = F[:, 1:4, 1:4].sum((1, 2)) - 9 * np.percentile(F, 10, axis=(1, 2)); return t - 2457850.5, f / median_filter(f, int(1 / np.median(np.diff(t))) | 1, mode='nearest') - 1
def waves(t, P, h): a = 2 * np.pi * np.outer(t / P, np.arange(1, h + 1)); return np.hstack([np.ones((len(t), 1)), np.cos(a), np.sin(a)])
def misfit(t, y, P, h): X = waves(t, P, h); return ((y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) ** 2).sum()
def late(t, y, P, c, span=600):
    """seconds by which the light curve comes late against the pattern c, and the error; level and size free"""
    d = np.arange(-span, span + 1, 10.); r = []
    for x in d: M = np.stack([np.ones(len(t)), waves(t - x / 86400, P, H)[:, 1:] @ c[1:]], 1); r.append(((y - M @ np.linalg.lstsq(M, y, rcond=None)[0]) ** 2).sum())
    r = np.array(r); i = min(max(r.argmin(), 1), len(r) - 2); p = np.polyfit(d[i - 1:i + 2], r[i - 1:i + 2], 2); return -p[1] / 2 / p[0], np.sqrt(r[i] / len(t) / p[0])
year = lambda d: 2000 + (d + 2457850.5 - 2451545) / 365.25; L = {s: load(s) for s in SEC}; P = .1315314; ps = P * (1 + np.linspace(-2e-4, 2e-4, 401)); P = ps[np.argmin([misfit(*L[65], p, 4) for p in ps])]
T, Y = (np.concatenate([L[s][k] for s in SEC if s < 99]) for k in (0, 1)); ps = np.arange(P * (1 - 1.2e-4), P * (1 + 1.2e-4), P * P / np.ptp(T) / 15); P = ps[np.argmin([misfit(T, Y, p, 6) for p in ps])]
c = np.linalg.lstsq(waves(L[65][0], P, H), L[65][1], rcond=None)[0]; tm = np.array([L[s][0].mean() for s in SEC]); d, e = np.array([late(*L[s], P, c) for s in SEC]).T
line = np.polyfit(tm, d, 1); print(f'TESS alone: one constant period {P * (1 + line[0] / 86400):.8f} d')
for s, t, x, y in zip(SEC, tm, d - np.polyval(line, tm), e): print(f'  sector {s} ({year(t):.2f}): eclipses {x:+.1f} +- {y:.1f} s late')
z = np.genfromtxt('clock_gaia.csv', delimiter=',', names=True); t, y = z['day'], z['flux'] / np.median(z['flux']) - 1; Pn = P * (1 + line[0] / 86400); c = np.linalg.lstsq(waves(L[65][0], Pn, H), L[65][1], rcond=None)[0]
g, ge = late(t, y, Pn, c, 900); o = np.array([late(*L[s], Pn, c)[0] for s in SEC]); print(f'Gaia, {len(t)} visits ({year(t.min()):.1f} to {year(t.max()):.1f}, middle {year(t.mean()):.1f}), against that period: eclipses {g - np.mean(o):+.0f} +- {ge:.0f} s late')
a = np.r_[t.mean(), tm[2:4]]; k = np.polyfit(np.r_[a[0], a[1:].mean()], np.r_[g, o[2:4].mean()], 1); print('one constant period through Gaia and the two sectors of 2023, carried on to 2026: eclipses', np.round(o[5:] - np.polyval(k, tm[5:]), 0), 's late (sectors 99, 100, 101)')
