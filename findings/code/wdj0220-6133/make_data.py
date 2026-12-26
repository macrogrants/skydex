"""Makes the three data files from public spectra. Not needed to run measure.py.
usage: make_data.py STAR_DIR HOT_CARBON_DIR FIGURE.pdf
STAR_DIR: the two SDSS DR20 files spec-109519-60227-63050395800223152.fits and spec-109519-60229-63050395800223152.fits
HOT_CARBON_DIR: SDSS files spec-PLATE-MJD-FIBER.fits of the five comparison stars below
FIGURE.pdf: 6156_spectrum.pdf from the arXiv source of El-Badry et al. 2023 (arXiv:2306.03914, CC BY 4.0); its curves are read as drawn"""
import sys, numpy as np, pymupdf
from astropy.io import fits
from scipy.interpolate import LSQUnivariateSpline
from scipy.ndimage import gaussian_filter1d as smooth
HOT = {'J0818+0102': '2077-53846-0575', 'J1104+2035': '2488-54149-0149', 'J1337-0026': '0299-51671-0305', 'J2302+0045': '4207-55475-0912', 'J2348-0942': '7166-56602-0536'}
LG = np.arange(np.log10(3440), np.log10(7310), 1e-4)

def read(f, e=1):
    d = fits.open(f)[e].data; q = {n.lower(): n for n in d.names}; y = d[q['flux']].astype(float); i = d[q['ivar']].astype(float); ok = np.isfinite(y) & np.isfinite(i) & (i > 0)
    return 10**d[q['loglam']].astype(float), np.where(ok, y, 0), np.where(ok, i, 0)

def table(name, cols, lo, hi):              # flux and error of several spectra on their common pixel grid (steps of 0.0001 in log10 wavelength)
    k = [np.round(np.log10(w)*1e4).astype(int) for w, y, i in cols]; g = np.arange(int(np.log10(lo)*1e4), int(np.log10(hi)*1e4)); T = np.full((len(g), 2*len(cols)), np.nan)
    for j, (a, (w, y, i)) in enumerate(zip(k, cols)):
        m = (a >= g[0]) & (a <= g[-1]) & (i > 0); T[a[m] - g[0], 2*j] = y[m]; T[a[m] - g[0], 2*j + 1] = i[m]**-.5
    head = 'wavelength_vac_A,' + ','.join(f'flux_{n},err_{n}' for n in name)
    with open('spectrum.csv' if len(cols) == 2 else 'exposures.csv', 'w') as f:
        f.write(head + '\n'); [f.write('%.2f,' % 10**(x/1e4) + ','.join('' if np.isnan(v) else '%.2f' % v for v in r) + '\n') for x, r in zip(g, T)]

def depth(w, y, i, lo=3700, hi=7400, step=200):   # 1 - flux/continuum of a comparison star; continuum: spline that ignores dips
    m = (w > lo) & (w < hi) & (i > 0)
    for a, b in ((5570, 5590), (5885, 5900), (6295, 6305)): m &= ~((w > a) & (w < b))
    k = np.arange(lo + step, hi - step/2, step); g = m.copy()
    for _ in range(6): s = LSQUnivariateSpline(w[g], y[g], k, w=np.sqrt(i[g])); r = (y - s(w))*np.sqrt(i); g = m & (r > -1.5) & (r < 3)
    c = s(w); d = np.where(m, 1 - y/c, 0); W = np.where(m, i*c**2, 0); return np.interp(LG, np.log10(w), smooth(d*W, 2)/np.maximum(smooth(W, 2), 1e-9), left=0, right=0)

def survivor(page, k):                      # curve number k of the figure -> wavelength, normalised flux -> depth below a running upper envelope
    q = np.array([p for i in page.get_drawings()[k]['items'] if i[0] == 'l' for p in ((i[1].x, i[1].y), (i[2].x, i[2].y))]); x = 3500 + (q[:, 0] - 76.95)/78.57*500; y = 1 - (q[:, 1] - 95.3)/81.8*.5
    x, j = np.unique(np.round(x, 3), return_inverse=True); y = np.bincount(j, y)/np.bincount(j); g = (y > .25) & (y < 1.4); W = 10**LG; f = np.interp(W, x[g], y[g]); a = np.arange(3450, 7300, 60)
    c = smooth(np.array([np.percentile(f[np.abs(W - v) < 120], 75) for v in a]), 1.5); return smooth(1 - f/np.interp(W, a, c), 1)

if __name__ == '__main__':
    F = [f'{sys.argv[1]}/spec-109519-{n}-63050395800223152.fits' for n in (60227, 60229)]
    table(('60227', '60229'), [read(f) for f in F], 3700, 9200); table(('60227a', '60227b', '60229a', '60229b'), [read(f, e) for f in F for e in (5, 6)], 3750, 7350)
    pg = pymupdf.open(sys.argv[3])[0]; T = {'J1235-3752_observed': survivor(pg, 28), 'J1235-3752_model': survivor(pg, 29)}; T.update({n: depth(*read(f'{sys.argv[2]}/spec-{f}.fits')) for n, f in HOT.items()})
    with open('comparison.csv', 'w') as f:
        f.write('wavelength_vac_A,' + ','.join(T) + '\n'); [f.write('%.2f,' % 10**x + ','.join('%.3f' % v for v in r) + '\n') for x, r in zip(LG, np.array(list(T.values())).T)]
