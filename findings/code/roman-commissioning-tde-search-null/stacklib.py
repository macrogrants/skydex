"""North-up stacks and difference images from per-exposure stamps (used for candidates, controls and injections alike).
A 'frame' is a dict: img (2-D, nJy/pixel, sky included), bad (bool mask), cx, cy (target position in stamp pixel coordinates),
A (2x2 matrix d(x,y)/d(xi,eta), pixels per arcsec; xi east, eta north).
Output grid: G x G pixels of S arcsec, north up, east left, target at the central pixel."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import least_squares

def grid(G=41, S=0.055):
    c = G // 2; jj, ii = np.meshgrid(np.arange(G), np.arange(G)); xi = -(jj - c) * S; eta = (ii - c) * S
    return xi, eta          # display with origin='lower': north up, east left

def sky_of(img, bad, cx, cy, rin, rout):
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]; r = np.hypot(xx - cx, yy - cy); m = (r >= rin) & (r <= rout) & ~bad
    v = img[m]
    for _ in range(3):
        if len(v) < 10: break
        med = np.median(v); s = 1.4826 * np.median(np.abs(v - med)); v = v[np.abs(v - med) <= 3 * s + 1e-12]
    return (float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))) if len(v) else (np.nan, np.nan)

def resample(fr, G=41, S=0.055, rin=9.1, rout=12.7, shift=(0.0, 0.0)):
    """one frame onto the output grid (bilinear), sky from the ring rin..rout px subtracted; shift = (dxi, deta) arcsec added to the target position"""
    xi, eta = grid(G, S); A = fr["A"]; img = fr["img"].astype(float); bad = fr["bad"]
    sky, rms = sky_of(img, bad, fr["cx"], fr["cy"], rin, rout)
    x = fr["cx"] + A[0, 0] * (xi + shift[0]) + A[0, 1] * (eta + shift[1]); y = fr["cy"] + A[1, 0] * (xi + shift[0]) + A[1, 1] * (eta + shift[1])
    v = np.where(bad, np.nan, img - sky)
    out = ndi.map_coordinates(v, [y, x], order=1, mode="constant", cval=np.nan)
    # surface brightness per OUTPUT pixel: input pixel area = 1/|det A| arcsec^2
    return out * (S * S) * abs(np.linalg.det(A)), rms * (S * S) * abs(np.linalg.det(A))

def stack(frames, G=41, S=0.055, **kw):
    if not frames: return None, 0
    cube = np.array([resample(f, G, S, **kw)[0] for f in frames])
    with np.errstate(all="ignore"):
        n = np.isfinite(cube).sum(0); out = np.nanmedian(cube, 0) if len(frames) >= 3 else np.nanmean(cube, 0)
    return out, n

def gauss2d_fit(im, x0=None, y0=None, rfit=5.0, sig0=1.2, fix_sigma=None):
    """circular Gaussian + constant fitted to pixels within rfit of (x0, y0) (default: image centre). Returns dict x, y, flux, sigma, ok."""
    G = im.shape[0]; c = G // 2
    if x0 is None: x0, y0 = c, c
    yy, xx = np.mgrid[0:G, 0:G]; m = (np.hypot(xx - x0, yy - y0) <= rfit) & np.isfinite(im)
    if m.sum() < 12: return dict(ok=False)
    v = im[m]; X = xx[m]; Y = yy[m]
    def model(p):
        s = fix_sigma if fix_sigma else p[4]
        return p[0] * np.exp(-((X - p[1]) ** 2 + (Y - p[2]) ** 2) / (2 * s * s)) + p[3]
    p0 = [float(np.nanmax(v)), x0, y0, 0.0] + ([] if fix_sigma else [sig0])
    lo = [-np.inf, x0 - rfit, y0 - rfit, -np.inf] + ([] if fix_sigma else [0.5]); hi = [np.inf, x0 + rfit, y0 + rfit, np.inf] + ([] if fix_sigma else [4.0])
    try: r = least_squares(lambda p: model(p) - v, p0, bounds=(lo, hi))
    except Exception: return dict(ok=False)
    s = fix_sigma if fix_sigma else r.x[4]
    return dict(ok=bool(r.success), amp=r.x[0], x=r.x[1], y=r.x[2], bkg=r.x[3], sigma=s, flux=2 * np.pi * s * s * r.x[0], rms=float(np.std(r.fun)))

def centroid(im, x0=None, y0=None, r=4.0, iters=5):
    """iterated first-moment centroid within radius r (px) on a positive image"""
    G = im.shape[0]; c = G // 2
    if x0 is None: x0, y0 = float(c), float(c)
    yy, xx = np.mgrid[0:G, 0:G]
    for _ in range(iters):
        m = (np.hypot(xx - x0, yy - y0) <= r) & np.isfinite(im); w = np.clip(im[m], 0, None)
        if w.sum() <= 0: return np.nan, np.nan
        x0 = float((w * xx[m]).sum() / w.sum()); y0 = float((w * yy[m]).sum() / w.sum())
    return x0, y0

def pix2off(x, y, G=41, S=0.055):
    """output-grid pixel -> (east, north) offset in arcsec from the target position"""
    c = G // 2; return -(x - c) * S, (y - c) * S
