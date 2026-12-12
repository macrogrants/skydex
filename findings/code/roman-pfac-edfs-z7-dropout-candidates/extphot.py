"""External photometry at a position, by forced apertures on public survey cutouts (read-only requests, generic client name).
  Legacy Surveys DR10 (DECam g r i z) or DR9-north (BASS g r, MzLS z) coadd cutouts from the Legacy Surveys viewer, nanomaggies/pixel
  unWISE NEO7 W1/W2 coadd cutouts from the same service (Vega nanomaggies; converted to AB with the offsets given in the service's
  documentation constants below, which are the standard WISE values quoted on the unWISE/Legacy Surveys pages: W1 +2.699, W2 +3.339)
Aperture radius 1.0 arcsec (optical) / 4 arcsec (WISE); error = robust scatter of the same aperture on a grid over the cutout.
Returns fluxes in nJy with the aperture NOT corrected to total for the optical bands unless a point-source correction is requested
(seeing-dependent; a measured S/N < 2 is what matters for the veto)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, time, numpy as np, requests
from astropy.io import fits
S = requests.Session(); S.headers["User-Agent"] = "python-requests"
NMGY = 3631.0   # nJy per nanomaggy (AB zero point 22.5: 3631 Jy * 1e-9 = 3.631 uJy)
def _get(url, tries=4):
    for t in range(tries):
        try:
            r = S.get(url, timeout=90)
            if r.status_code == 200 and r.content[:6] == b"SIMPLE": return r.content
        except Exception: pass
        time.sleep(1 + 2 * t)
    return None
def _ap(img, r_px, excl):
    n = img.shape[0]; c = (n - 1) / 2.0; yy, xx = np.mgrid[:n, :n]
    def s(cx, cy):
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r_px ** 2; v = img[m]
        return v.sum() if np.isfinite(v).all() else np.nan
    f = s(c, c); step = max(2, int(round(2 * r_px + 1))); sums = []
    for gy in np.arange(r_px + 1, n - r_px - 1, step):
        for gx in np.arange(r_px + 1, n - r_px - 1, step):
            if (gx - c) ** 2 + (gy - c) ** 2 < excl ** 2: continue
            v = s(gx, gy)
            if np.isfinite(v): sums.append(v)
    if len(sums) < 20 or not np.isfinite(f): return np.nan, np.nan, len(sums)
    sums = np.array(sums); med = np.median(sums); sig = 1.4826 * np.median(np.abs(sums - med))
    return f - med, sig, len(sums)
def legacy(ra, dec, size=120, r_arcsec=1.0):
    """dict band -> (flux nJy in the aperture, sigma, layer); DR10 south where it has data, else DR9 north"""
    out = {}
    for layer, bands in (("ls-dr10", "griz"), ("ls-dr9-north", "grz")):
        raw = _get("https://www.legacysurvey.org/viewer/fits-cutout?ra=%.6f&dec=%.6f&layer=%s&pixscale=0.262&bands=%s&size=%d" % (ra, dec, layer, bands, size))
        if raw is None: continue
        with fits.open(io.BytesIO(raw)) as h: cube = np.asarray(h[0].data, float)
        if cube.ndim == 2: cube = cube[None]
        for b, img in zip(bands, cube):
            if not np.isfinite(img).any() or np.nanstd(img) == 0: continue
            f, s, n = _ap(img, r_arcsec / 0.262, excl=3 * r_arcsec / 0.262 + 4)
            if np.isfinite(f) and s > 0 and (b not in out): out[b] = (f * NMGY, s * NMGY, layer)
        if len(out) >= 3: break
    return out
def unwise(ra, dec, size=48):
    out = {}
    raw = _get("https://www.legacysurvey.org/viewer/fits-cutout?ra=%.6f&dec=%.6f&layer=unwise-neo7&pixscale=2.75&bands=12&size=%d" % (ra, dec, size))
    if raw is None: return out
    with fits.open(io.BytesIO(raw)) as h: cube = np.asarray(h[0].data, float)
    for b, img, off in zip(("W1", "W2"), cube, (2.699, 3.339)):
        f, s, n = _ap(img, 4.0 / 2.75, excl=6)
        if np.isfinite(f) and s > 0: out[b] = (f * NMGY * 10 ** (-0.4 * off), s * NMGY * 10 ** (-0.4 * off), "unwise-neo7")
    return out
