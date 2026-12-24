"""Shared helpers: load HAP mosaics, register epochs on common stars, forced aperture photometry."""
import warnings
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.stats import sigma_clipped_stats
from photutils.detection import DAOStarFinder
from photutils.aperture import CircularAperture, CircularAnnulus, ApertureStats, aperture_photometry
from scipy.spatial import cKDTree

warnings.filterwarnings('ignore')


class Img:
    def __init__(self, fn):
        with fits.open(fn) as h:
            self.sci = h['SCI'].data.astype('f4')
            self.wht = h['WHT'].data.astype('f4')
            hd = h['SCI'].header.copy(); p = h[0].header
            g = lambda k: hd[k] if k in hd else p[k]
            self.wcs = WCS(hd)
            self.zp = -2.5 * np.log10(g('PHOTFLAM')) - 5 * np.log10(g('PHOTPLAM')) - 2.408
            self.exp = p.get('EXPTIME', hd.get('EXPTIME'))
            self.date = p.get('DATE-OBS', hd.get('DATE-OBS'))
            self.mjd = p.get('EXPSTART', hd.get('EXPSTART'))
            self.filt = [p.get(k) for k in ('FILTER', 'FILTER1', 'FILTER2')]
        self.scale = np.sqrt(abs(np.linalg.det(self.wcs.pixel_scale_matrix))) * 3600
        self.bad = ~np.isfinite(self.sci) | (self.wht <= 0)
        self.sci[self.bad] = 0
        self.aff = None  # sky-offset correction, set by register()

    def pix(self, ra, dec):
        """Pixel position of (ra, dec) given in the reference frame."""
        if self.aff is not None:
            x, y = tan(ra, dec, self.t0)
            A = np.c_[x, y, np.ones_like(x)]
            dx, dy = A @ self.aff[0], A @ self.aff[1]
            ra, dec = untan(x + dx, y + dy, self.t0)
        return self.wcs.all_world2pix(np.atleast_1d(ra), np.atleast_1d(dec), 0)

    def on(self, ra, dec, pad=12):
        x, y = self.pix(ra, dec)
        ny, nx = self.sci.shape
        ok = np.isfinite(x) & (x > pad) & (y > pad) & (x < nx - pad) & (y < ny - pad)
        xi, yi = np.where(ok, x, 0).round().astype(int), np.where(ok, y, 0).round().astype(int)
        for ox, oy in ((0, 0), (pad, 0), (-pad, 0), (0, pad), (0, -pad)):
            ok &= ~self.bad[np.clip(yi + oy, 0, ny - 1), np.clip(xi + ox, 0, nx - 1)]
        return ok


def tan(ra, dec, t0):
    return (np.asarray(ra) - t0[0]) * np.cos(np.radians(t0[1])) * 3600, (np.asarray(dec) - t0[1]) * 3600


def untan(x, y, t0):
    return t0[0] + x / 3600 / np.cos(np.radians(t0[1])), t0[1] + y / 3600


def detect(im, nsig=6, fwhm_as=0.10, box=None):
    """DAOFIND on a mosaic. Returns ra, dec, x, y, peak."""
    from photutils.background import Background2D, MedianBackground
    cov = im.bad
    b = Background2D(np.where(cov, np.nan, im.sci), 40, filter_size=3, coverage_mask=cov, exclude_percentile=60,
                     bkg_estimator=MedianBackground())
    d = im.sci - b.background.astype('f4'); d[cov] = 0
    rms = np.median(b.background_rms[~cov])
    t = DAOStarFinder(threshold=nsig * rms, fwhm=fwhm_as / im.scale, sharplo=0.3, sharphi=1.1, roundlo=-0.8, roundhi=0.8)(d, mask=cov)
    xn = 'x_centroid' if 'x_centroid' in t.colnames else 'xcentroid'
    yn = xn.replace('x', 'y', 1)
    x, y = np.array(t[xn]), np.array(t[yn])
    ra, dec = im.wcs.all_pix2world(x, y, 0)
    return ra, dec, x, y, np.array(t['peak'])


def register(im, ref_radec, det, t0, tol=0.5, nbright=3000):
    """Affine sky correction so that ref positions land on the same stars in im. Returns (n, rms arcsec)."""
    im.t0 = t0
    rx, ry = tan(*ref_radec, t0)
    dx_, dy_ = tan(det[0], det[1], t0)
    # coarse shift by histogram of pair offsets
    T = cKDTree(np.c_[dx_, dy_]); pr = T.query_ball_point(np.c_[rx, ry], 1.5)
    off = np.concatenate([np.c_[dx_[p] - rx[i], dy_[p] - ry[i]] for i, p in enumerate(pr) if len(p)])
    H, xe, ye = np.histogram2d(off[:, 0], off[:, 1], bins=75, range=[[-1.5, 1.5]] * 2)
    i, j = np.unravel_index(H.argmax(), H.shape)
    sx, sy = (xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2
    ax = np.array([0, 0, sx]); ay = np.array([0, 0, sy])
    for t in (0.12, 0.08, 0.05, 0.04):
        A = np.c_[rx, ry, np.ones_like(rx)]
        d, k = T.query(np.c_[rx + A @ ax, ry + A @ ay])
        m = d < t
        ax = np.linalg.lstsq(A[m], dx_[k[m]] - rx[m], rcond=None)[0]
        ay = np.linalg.lstsq(A[m], dy_[k[m]] - ry[m], rcond=None)[0]
    im.aff = (ax, ay)
    A = np.c_[rx, ry, np.ones_like(rx)]
    d, k = T.query(np.c_[rx + A @ ax, ry + A @ ay]); m = d < 0.04
    return int(m.sum()), float(np.sqrt(np.mean(d[m] ** 2))), (sx, sy)


def forced(im, ra, dec, r_as=0.10, ann=(0.35, 0.60)):
    """Aperture flux (image units) with local sigma-clipped-median sky, at reference-frame positions."""
    x, y = im.pix(ra, dec)
    good = im.on(ra, dec, pad=int(np.ceil(ann[1] / im.scale)) + 1)
    out = np.full(len(x), np.nan); err = out.copy(); sky = out.copy()
    p = np.c_[x, y][good]
    ap = CircularAperture(p, r_as / im.scale)
    an = CircularAnnulus(p, ann[0] / im.scale, ann[1] / im.scale)
    from astropy.stats import SigmaClip
    st = ApertureStats(im.sci, an, sigma_clip=SigmaClip(3, maxiters=5))
    s = aperture_photometry(im.sci, ap, method='exact')['aperture_sum']
    out[good] = np.asarray(s) - np.asarray(st.median) * ap.area
    err[good] = np.asarray(st.std) * np.sqrt(ap.area)
    sky[good] = np.asarray(st.median)
    return out, err, sky
