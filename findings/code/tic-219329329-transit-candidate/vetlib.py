"""Vetting helpers: TESScut pixel data, signal (difference) images, centroids, an independent aperture light curve."""
import io, zipfile, time, requests, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
PIX = 21.0
def sectors(ra, dec):
    r = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/sector?ra=%.6f&dec=%.6f&radius=0m" % (ra, dec), headers=UA, timeout=90)
    r.raise_for_status()
    return sorted(int(x["sector"]) for x in r.json()["results"])
def cutout(ra, dec, sector, size=13, tries=3):
    """Returns dict(t, cube[n,y,x] background-subtracted, bkg, x0, y0 target pixel position (0-based, from the cutout WCS), wcs)."""
    err = None
    for k in range(tries):
        try:
            r = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=%.6f&dec=%.6f&y=%d&x=%d&sector=%d" % (ra, dec, size, size, sector), headers=UA, timeout=600)
            if r.status_code == 200 and r.content[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(r.content))
                with fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h:
                    d = h[1].data
                    q = (d["QUALITY"] == 0) & np.isfinite(d["TIME"])
                    cube = np.asarray(d["FLUX"], float)[q]; t = np.asarray(d["TIME"], float)[q]
                    w = WCS(h[2].header)
                ok = np.isfinite(cube).all(axis=(1, 2)) & (np.abs(cube).sum(axis=(1, 2)) > 0)
                cube, t = cube[ok], t[ok]
                mean = np.median(cube, axis=0)
                dim = mean <= np.percentile(mean, 25)
                bkg = np.median(cube[:, dim], axis=1)
                cube = cube - bkg[:, None, None]
                x0, y0 = w.all_world2pix([[ra, dec]], 0)[0]
                return dict(t=t, cube=cube, bkg=bkg, x0=float(x0), y0=float(y0), wcs=w, sector=sector, nbytes=len(r.content))
            err = "http %s len %d" % (r.status_code, len(r.content))
        except Exception as e:
            err = repr(e)[:150]
        time.sleep(5 * (k + 1))
    raise RuntimeError("tesscut failed: " + str(err))
def gfit(img, x0, y0, half=3, maxshift=None):
    """2-D circular Gaussian fit in a (2*half+1)^2 box around (x0, y0). Returns x, y, sigma, amp (pixel coords, 0-based)."""
    xi, yi = int(round(x0)), int(round(y0))
    ys, xs = np.mgrid[max(yi - half, 0):min(yi + half + 1, img.shape[0]), max(xi - half, 0):min(xi + half + 1, img.shape[1])]
    z = img[ys, xs]
    j = np.unravel_index(np.argmax(z), z.shape)
    p0 = [z.max(), xs[j], ys[j], 0.8, 0.0]
    f = lambda p: (p[0] * np.exp(-((xs - p[1]) ** 2 + (ys - p[2]) ** 2) / (2 * p[3] ** 2)) + p[4] - z).ravel()
    lo = [0, xs.min() - 1, ys.min() - 1, 0.4, -np.inf]; hi = [np.inf, xs.max() + 1, ys.max() + 1, 2.5, np.inf]
    if maxshift is not None:
        lo[1], hi[1], lo[2], hi[2] = x0 - maxshift, x0 + maxshift, y0 - maxshift, y0 + maxshift
        p0[1], p0[2] = x0, y0; p0[0] = max(img[yi, xi], 1e-6)
    r = least_squares(f, p0, bounds=(lo, hi))
    return float(r.x[1]), float(r.x[2]), float(r.x[3]), float(r.x[0])
def ecl_image(t, cube, P, t0, dur, which=None):
    """Mean over events of (local out-of-eclipse mean - in-eclipse mean) per pixel. which: None, 'h1', 'h2' (halves of the event list)."""
    ep = np.round((t - t0) / P).astype(int); dt = t - (t0 + ep * P)
    intr = np.abs(dt) < 0.4 * dur
    oot = (np.abs(dt) > 0.75 * dur) & (np.abs(dt) < 2.25 * dur)
    evs = [e for e in np.unique(ep[intr]) if (intr & (ep == e)).sum() >= 5 and (oot & (ep == e) & (dt < 0)).sum() >= 5 and (oot & (ep == e) & (dt > 0)).sum() >= 5]
    if which == "h1": evs = evs[:len(evs) // 2] if len(evs) > 1 else []
    if which == "h2": evs = evs[len(evs) // 2:] if len(evs) > 1 else []
    if not evs: return None, 0
    ims = []; wts = []
    for e in evs:
        a = cube[oot & (ep == e)].mean(axis=0) - cube[intr & (ep == e)].mean(axis=0)
        ims.append(a); wts.append((intr & (ep == e)).sum())
    return np.average(ims, axis=0, weights=wts), len(evs)
def sin_image(t, cube, P, which=None):
    """Per-pixel amplitude of the sinusoid at period P, projected on the phase of the 3x3 centre aperture. Cubic trend per half removed."""
    gap = np.argmax(np.diff(t)); h = np.arange(len(t)) <= gap
    sel = np.ones(len(t), bool) if which is None else (h if which == "h1" else ~h)
    cols = [np.sin(2 * np.pi * t / P), np.cos(2 * np.pi * t / P)]
    for hh in (h, ~h):
        x = np.where(hh, (t - t[hh].mean()) / 7.0, 0.0)
        for k in range(4): cols.append(np.where(hh, x ** k, 0.0))
    A = np.array(cols).T[sel]
    Y = cube[sel].reshape(sel.sum(), -1)
    c = np.linalg.lstsq(A, Y, rcond=None)[0]
    s, co = c[0].reshape(cube.shape[1:]), c[1].reshape(cube.shape[1:])
    return s, co
def aperture_lc(c, r=1):
    xi, yi = int(round(c["x0"])), int(round(c["y0"]))
    f = c["cube"][:, yi - r:yi + r + 1, xi - r:xi + r + 1].sum(axis=(1, 2))
    return c["t"], f
def detrend(t, f, win_days=1.5):
    """Divide by a running median (window win_days); returns normalised flux."""
    dt = np.median(np.diff(t)); n = int(win_days / dt) | 1
    tr = median_filter(f, n, mode="nearest")
    return f / tr
