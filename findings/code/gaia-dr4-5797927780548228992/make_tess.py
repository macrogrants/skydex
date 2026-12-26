"""Makes tess_s*.csv from TESS image cut-outs.  Get the cut-outs first (27 MB each), for N = 65, 99, 100, 101, 102:
  curl -L -o faint_N.zip "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=217.95414&dec=-71.56299&y=11&x=11&units=px&sector=N"
Then:  uv run --with numpy,astropy python make_tess.py <folder with the zip files>
Steps: background = plane through the faint pixels; brightness = pixels weighted by a round star image (1.8 pixels wide at half height, chosen beforehand) at the catalogue position;
slow changes removed with a sliding straight line (0.3 days); wild points beyond 4.5 sigma dropped; times moved to the barycentre for the star itself, middle of each exposure."""
import io, sys, zipfile, numpy as np, astropy.units as u
from astropy.coordinates import get_body_barycentric; from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
ra, de = 217.9541461171857, -71.56299200487445; a, d = np.radians((ra, de)); star = np.array([np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)])
def slow(t, v, h=.15):
    """value at every time of a straight line fitted to the points within h days"""
    lo, hi = np.searchsorted(t, t - h), np.searchsorted(t, t + h, 'right'); x = t - t[0]; S = lambda q: (lambda c: c[hi] - c[lo])(np.r_[0, np.cumsum(q)]); n, sx, sy, sxx, sxy = S(np.ones(len(t))), S(x), S(v), S(x * x), S(x * v)
    den = n * sxx - sx ** 2; k = np.where(den > 1e-9, (n * sxy - sx * sy) / np.where(den == 0, 1, den), 0); return (sy - k * sx) / n + k * x
for s in (65, 99, 100, 101, 102):
    z = zipfile.ZipFile(f'{sys.argv[1]}/faint_{s}.zip'); h = fits.open(io.BytesIO(z.read(z.namelist()[0])), memmap=False); D = h[1].data; px, py = map(float, WCS(h[2].header).all_world2pix(ra, de, 0)); t = D['TIME'].astype(float) + 2457000; F = D['FLUX'].astype(float)
    ok = (D['QUALITY'] == 0) & np.isfinite(t) & (np.nansum(F, (1, 2)) != 0); t, tc, F = t[ok], D['TIMECORR'][ok].astype(float), F[ok]; geo = t - tc; E = get_body_barycentric('earth', Time(geo, format='jd', scale='tdb')).xyz.to(u.au).value; t = geo + star @ E * 499.0047838 / 86400
    Y, X = np.mgrid[:F.shape[1], :F.shape[2]]; m = np.median(F, 0); q = m < np.percentile(m, 35); bg = np.linalg.lstsq(np.c_[np.ones(q.sum()), X[q] - px, Y[q] - py], F[:, q].T, rcond=None)[0][0]
    g = np.exp(-.5 * ((X - px) ** 2 + (Y - py) ** 2) / (1.8 / 2.355) ** 2); g[g < .05] = 0; v = ((F - bg[:, None, None]) * g).sum((1, 2)) / (g * g).sum() * g.sum(); k = np.ones(len(v), bool)
    for _ in range(4): r = v.copy(); r[k] -= slow(t[k], v[k]); k &= abs(r) < 4.5 * 1.4826 * np.median(abs(r[k]))
    np.savetxt(f'tess_s{s}.csv', np.c_[t[k] - 2457850.5, v[k] - slow(t[k], v[k])], fmt=('%.6f', '%.2f'), delimiter=',', header='day,flux', comments=''); print(s, k.sum(), 'images kept of', len(k))
