"""Forced photometry of the inspected stars in the JWST and older Hubble mosaics.

usage: python3 extra_epochs.py n3621|n7250 DATA_DIR      (run from this folder, after census.py; prints a table)
JWST fluxes are nJy inside the stated aperture. WFPC2 fluxes are scaled to the 2003 ACS aperture flux on red stars nearby.
"""
import csv, os, sys
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from photutils.background import Background2D, MedianBackground
from photutils.detection import DAOStarFinder
from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from hstphot import Img, forced, tan

rd = lambda f: list(csv.DictReader(open(os.path.join(H, f))))
SET = {'n3621': ((169.553735, -32.828286), [('jw05398-c1127_t000_nircam_clear-f115w_i2d.fits', .045, .08), ('jw05398-c1127_t000_nircam_clear-f200w_i2d.fits', .07, .10),
                 ('jw05398-c1127_t000_nircam_clear-f444w_i2d.fits', .15, .16), ('hst_8584_11_wfpc2_pc_f814w_u66w11_drz.fits', .13, .14),
                 ('hst_5397_0q_wfpc2_pc_f814w_u2780q_drz.fits', .13, .14), ('hst_5397_0r_wfpc2_pc_f814w_u2780r_drz.fits', .13, .14)]),
       'n7250': ((334.5835550279823, 40.54672060869576), [('jw01995-o014_t014_nircam_clear-f115w_i2d.fits', .05, .08), ('jw01995-o014_t014_nircam_clear-f444w_i2d.fits', .15, .16)])}


def load(fn):
    if not os.path.basename(fn).startswith('jw'):
        im = Img(fn); im.njy = 10 ** ((31.4 - im.zp) / 2.5); return im
    im = Img.__new__(Img)
    with fits.open(fn) as h:
        im.sci = h['SCI'].data.astype('f4'); im.wht = h['WHT'].data.astype('f4'); hd = h['SCI'].header; im.date = h[0].header.get('DATE-OBS')
    im.wcs = WCS(hd); im.scale = np.sqrt(abs(np.linalg.det(im.wcs.pixel_scale_matrix))) * 3600; im.bad = ~np.isfinite(im.sci) | (im.wht <= 0)
    im.sci[im.bad] = 0; im.njy = hd['PIXAR_SR'] * 1e15; im.exp = 1.; im.aff = None
    return im


def shift_to(im, ra, dec, fwhm, t0, centre, half=20.):
    """Match stars within 20 arcsec of centre and store the median sky offset. Returns the number matched and their median distance."""
    x0, y0 = im.wcs.all_world2pix([centre[0]], [centre[1]], 0); h = int(half / im.scale); ny, nx = im.sci.shape
    ya, yb, xa, xb = max(0, int(y0[0]) - h), min(ny, int(y0[0]) + h), max(0, int(x0[0]) - h), min(nx, int(x0[0]) + h)
    c, bad = im.sci[ya:yb, xa:xb], im.bad[ya:yb, xa:xb]
    bk = Background2D(c, max(12, int(2 / im.scale)), filter_size=3, exclude_percentile=70, bkg_estimator=MedianBackground(), coverage_mask=bad)
    d = c - bk.background; d[bad] = 0; t = DAOStarFinder(threshold=6 * np.median(bk.background_rms[~bad]), fwhm=fwhm / im.scale)(d)
    xn = 'x_centroid' if 'x_centroid' in t.colnames else 'xcentroid'
    r, q = im.wcs.all_pix2world(np.array(t[xn]) + xa, np.array(t[xn.replace('x', 'y', 1)]) + ya, 0); X = np.c_[tan(r, q, t0)]; Y = np.c_[tan(ra, dec, t0)]
    T = cKDTree(X); off = np.concatenate([X[p] - Y[i] for i, p in enumerate(T.query_ball_point(Y, 1.5)) if p])
    hh, xe, ye = np.histogram2d(off[:, 0], off[:, 1], bins=50, range=[[-1.5, 1.5]] * 2); i, j = np.unravel_index(hh.argmax(), hh.shape); s = np.array([xe[i] + .03, ye[j] + .03])
    for tol in (.2, .12, .08, .06):
        dd, k = T.query(Y + s); m = dd < tol; s = s + np.median(X[k[m]] - Y[m] - s, axis=0)
    dd, k = T.query(Y + s); m = dd < .06; im.t0 = t0; im.aff = (np.array([0, 0, s[0]]), np.array([0, 0, s[1]]))
    return int(m.sum()), float(np.median(dd[m]))


if __name__ == '__main__':
    t0, files = SET[sys.argv[1]]; S = rd('sources.csv'); V = [r for r in rd('inspected.csv') if r['verdict'] in ('variable', 'target')]
    f = lambda k, rows: np.array([float(r[k]) for r in rows]); steady = [r for r in S if .7 < float(r['late']) / max(float(r['early']), 1) < 1.4]
    ra, dec, early = f('ra', steady), f('dec', steady), f('early', steady); red = np.array([r['color'] != '' and float(r['color']) > 1.5 for r in steady])
    print('id,date,image,aperture_arcsec,flux_nJy,sky_err_nJy,matched,median_offset_arcsec')
    for fn, fwhm, ap in files:
        im = load(os.path.join(sys.argv[2], fn)); im.t0 = t0; norm = 1.
        for r in V:
            p = (float(r['ra']), float(r['dec']))
            if not im.on(np.array([p[0]]), np.array([p[1]]), 6)[0]:
                continue
            n, d = shift_to(im, ra, dec, fwhm, t0, p)
            if fn.startswith('hst'):
                q = forced(im, ra[red], dec[red], ap)[0] * im.njy / early[red]; norm = np.nanmedian(q[(q > .5) & (q < 1.6)])
            a, e, _ = forced(im, np.array([p[0]]), np.array([p[1]]), ap); print('%s,%s,%s,%.2f,%.0f,%.0f,%d,%.3f' % (r['id'], im.date, fn[:-5], ap, a[0] * im.njy / norm, e[0] * im.njy / norm, n, d), flush=True)
            im.aff = None
