"""TESS cut-outs -> tess_flux.csv (OGLE-SMC-CEP-2046) and tess_flux_comparison.csv (five steady Cepheids nearby): brightness sector by sector, in one-hour bins.
The cut-outs (15x15 pixels, about 6 to 25 MB each, not attached) come from MAST, one request at a time:
  https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=RA&dec=DEC&y=15&x=15&units=px&sector=N     (N = 1 27 28 67 68 94 95; unzip into <folder>/c<number>_s<N>/)
In every image a point source of fixed shape and place plus a constant is fitted to the 5x5 pixels around the star.
usage: python tess_extract.py <folder> [width of the point source in pixels, default 0.75]"""
import csv, glob, os, sys
from math import erf
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
HERE = os.path.dirname(os.path.abspath(__file__)); SIG = float(sys.argv[2]) if len(sys.argv) > 2 else .75; out = []
def shape(cx, cy, n, s=SIG):
    g = lambda c: np.array([.5*(erf((i+.5-c)/s/2**.5)-erf((i-.5-c)/s/2**.5)) for i in range(n)]); return np.outer(g(cy), g(cx))
for r in csv.DictReader(open(HERE+'/tess_stars.csv')):
    for sec in (1, 27, 28, 67, 68, 94, 95):
        fn = glob.glob(f"{sys.argv[1]}/c{r['number']}_s{sec}/*.fits")
        if not fn: print('missing', r['number'], sec); continue
        with fits.open(fn[0]) as h:
            d = h[1].data; t = np.array(d['TIME'], float); F = np.array(d['FLUX'], float); q = (d['QUALITY'] == 0) & np.isfinite(t) & np.isfinite(F).all((1, 2)); w = WCS(h[2].header)
        t, F = t[q], F[q]; cx, cy = [float(v) for v in w.all_world2pix(float(r['ra']), float(r['dec']), 0)]; ix, iy = int(round(cx)), int(round(cy)); yy, xx = np.mgrid[:F.shape[1], :F.shape[2]]
        bg = np.median(F[:, np.hypot(xx-cx, yy-cy) > 3.5], 1); box = F[:, iy-2:iy+3, ix-2:ix+3].reshape(len(t), -1); A = np.c_[shape(cx-ix+2, cy-iy+2, 5).ravel(), np.ones(25)]
        f = (box @ np.linalg.pinv(A).T)[:, 0]; k = np.floor(t*24).astype(int); n = 0
        for u in np.unique(k):
            m = k == u; m = m & (abs(bg-np.median(bg)) < 8*1.48*np.median(abs(bg-np.median(bg)))+20)
            if m.any(): out.append((r['number'], sec, f'{t[m].mean():.3f}', f'{f[m].mean():.1f}', f'{bg[m].mean():.0f}')); n += 1
        print(r['number'], sec, len(t), 'images', n, 'bins', 'place', round(cx, 2), round(cy, 2), flush=True)
for name, keep in (('tess_flux.csv', True), ('tess_flux_comparison.csv', False)):
    with open(f'{HERE}/{name}', 'w', newline='') as f: csv.writer(f, lineterminator='\n').writerows([('star', 'sector', 'btjd', 'flux', 'background')]+[r for r in out if (r[0] == '2046') == keep])
