"""H-alpha velocity of Wolf 489 from three archive spectra: how much it depends on fit window, line shape and instrument.
   uv run --with numpy,scipy,astropy python wolf489_halpha.py FOLDER        (km/s, solar system barycentre)
FOLDER holds four ESO archive products, with ':' in the names replaced by '_':
  ADP.2018-03-13T11:18:30.967  X-shooter  099.D-0661(A)
  ADP.2021-08-23T15:16:58.679  UVES       167.D-0407(A)
  ADP.2020-09-11T06:09:16.797  UVES       165.H-0588(A)
  ADP.2022-01-12T12:15:31.618  ESPRESSO   108.22PK.002   van Maanen 2, which has no H-alpha: used as template for the water lines of our own air"""
import sys, numpy as np
from astropy.io import fits
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter1d
B, C, HA = sys.argv[1], 299792.458, 6562.80
def rd(f, bc=None):
    with fits.open(f'{B}/{f}.fits') as h:
        d = h[1].data; n = d.columns.names; w = np.array(d['WAVE_AIR' if 'WAVE_AIR' in n else 'WAVE'][0], float); y = np.array(d['FLUX' if 'FLUX' in n else 'FLUX_REDUCED'][0], float)
    w = w * 10 if w[0] < 1200 else w
    if bc is not None: w = w * (1 - bc / C)
    m = (w > 6480) & (w < 6650) & np.isfinite(y); return w[m], y[m]
tw, tf = rd('ADP.2022-01-12T12_15_31.618', -29.18); k0 = 2.5 / np.median(np.diff(tw)); tc = gaussian_filter1d(tf, k0)
for _ in range(3): k = tf / tc > .997; tc = np.interp(tw, tw[k], gaussian_filter1d(tf[k], k0))
tf = np.clip(tf / tc, .2, 1.01)
# file, correction to the barycentre (km/s), wavelength zero point from the oxygen lines of our air (km/s), resolution (angstrom)
S = [('ADP.2018-03-13T11_18_30.967', 24.68, -1.0, 1.3), ('ADP.2021-08-23T15_16_58.679', -24.70, -.84, .35), ('ADP.2020-09-11T06_09_16.797', -27.71, 1.63, .35)]
D = []
for f, bc, z, fw in S:
    w, y = rd(f); w = w * (1 - z / C); e = np.arange(6500, 6632, .2); i = np.digitize(w, e); q = [(j, y[i == j]) for j in range(1, len(e))]
    xb = np.array([(e[j - 1] + e[j]) / 2 for j, v in q if len(v)]); yb = np.array([np.median(v) for j, v in q if len(v)]); yb /= np.median(yb)
    D.append((xb * (1 + bc / C), yb, np.interp(xb, tw, gaussian_filter1d(tf, fw / 2.355 / np.median(np.diff(tw))))))
def run(win, shape, use):
    def sh(x, p):
        c = HA * (1 + p[0] / C); lor = 1 / (1 + ((x - c) / p[2]) ** 2)
        return np.exp(-.5 * ((x - c) / p[2]) ** 2) if shape == 'gauss' else lor if shape == 'lorentz' else (1 - abs(p[3])) * lor + abs(p[3]) * np.exp(-.5 * ((x - c) / (p[2] / 4)) ** 2)
    c0 = HA * (1 + 165 / C); Z = [tuple(a[np.abs(D[u][0] - c0) < win] for a in D[u]) for u in use]; sg = [1.4826 * np.median(np.abs(np.diff(y))) / 1.414 for x, y, t in Z]
    def res(p):
        R = []
        for (x, y, t), s in zip(Z, sg):
            v = (x - c0) / win; M = (1 - p[1] * sh(x, p))[:, None] * np.c_[np.ones_like(v), v, v ** 2, np.log(np.clip(t, .2, 1))]; R.append((y - M @ np.linalg.lstsq(M, y, rcond=None)[0]) / s)
        return np.concatenate(R)
    o = least_squares(res, [165., .08, 4., .3], loss='soft_l1', x_scale=[10, .02, 1, .2], bounds=([0, 0, .8, 0], [350, .5, 25, 1])); r = res(o.x)
    return o.x[0], (np.linalg.pinv(o.jac.T @ o.jac) * np.mean(r ** 2))[0, 0] ** .5
V = []
for name, use in (('all three', (0, 1, 2)), ('X-shooter', (0,)), ('UVES', (1, 2))):
    for shape in ('gauss', 'lorentz', 'both'):
        q = [run(win, shape, use) for win in (18, 28, 40)]; V += [v for v, e in q]; print(f'{name:10s} {shape:8s} ' + '   '.join(f'within {w} A: {v:.1f} +- {e:.1f}' for w, (v, e) in zip((18, 28, 40), q)))
print('range %.0f to %.0f km/s; published +183.4 +- 8.6 (single spectra 204.3 +- 17.1 and 176.2 +- 10.0, Napiwotzki et al. 2020)' % (min(V), max(V)))
