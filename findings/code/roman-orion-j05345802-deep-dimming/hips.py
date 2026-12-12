"""Archival image cut-outs through the CDS hips2fits service (alasky), and forced photometry on them calibrated with
the survey's own catalogue stars inside the cut-out.  Library.  Every request is logged in the query log.
HiPS used: CDS/P/2MASS/{J,H,K}; wfau.roe.ac.uk/P/VISTA/VHS/{Y,J,H,K}; wfau.roe.ac.uk/P/UKIDSS/GCS/{Z,Y,J,H,K1,K2};
CDS/P/VISTA/VVV/DR4/{Z,Y,J,H}; CDS/P/unWISE/{W1,W2}; CDS/P/PanSTARRS/DR1/{z,y}; CDS/P/DECaPS/DR2/{z,Y}; CDS/P/SPITZER/IRAC{1..4}.
"""
import os, sys, io, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import requests, vz
from astropy.io import fits

URL = "https://alasky.cds.unistra.fr/hips-image-services/hips2fits"
CACHE = os.path.join(W, "hips"); os.makedirs(CACHE, exist_ok=True)
_s = requests.Session(); _s.headers.update(UA)
HIPS = {
    ("tmass", "J"): "CDS/P/2MASS/J", ("tmass", "H"): "CDS/P/2MASS/H", ("tmass", "K"): "CDS/P/2MASS/K",
    ("vhs", "Y"): "wfau.roe.ac.uk/P/VISTA/VHS/Y", ("vhs", "J"): "wfau.roe.ac.uk/P/VISTA/VHS/J", ("vhs", "H"): "wfau.roe.ac.uk/P/VISTA/VHS/H", ("vhs", "K"): "wfau.roe.ac.uk/P/VISTA/VHS/K",
    ("gcs", "Z"): "wfau.roe.ac.uk/P/UKIDSS/GCS/Z", ("gcs", "Y"): "wfau.roe.ac.uk/P/UKIDSS/GCS/Y", ("gcs", "J"): "wfau.roe.ac.uk/P/UKIDSS/GCS/J",
    ("gcs", "H"): "wfau.roe.ac.uk/P/UKIDSS/GCS/H", ("gcs", "K"): "wfau.roe.ac.uk/P/UKIDSS/GCS/K1", ("gcs", "K2"): "wfau.roe.ac.uk/P/UKIDSS/GCS/K2",
    ("vvv", "Z"): "CDS/P/VISTA/VVV/DR4/Z", ("vvv", "Y"): "CDS/P/VISTA/VVV/DR4/Y", ("vvv", "J"): "CDS/P/VISTA/VVV/DR4/J", ("vvv", "H"): "CDS/P/VISTA/VVV/DR4/H/Disk",
    ("unwise", "W1"): "CDS/P/unWISE/W1", ("unwise", "W2"): "CDS/P/unWISE/W2",
    ("ps1", "z"): "CDS/P/PanSTARRS/DR1/z", ("ps1", "y"): "CDS/P/PanSTARRS/DR1/y", ("ps1", "i"): "CDS/P/PanSTARRS/DR1/i",
    ("decaps", "z"): "CDS/P/DECaPS/DR2/z", ("decaps", "Y"): "CDS/P/DECaPS/DR2/Y", ("decaps", "i"): "CDS/P/DECaPS/DR2/i",
    ("irac", "1"): "CDS/P/SPITZER/IRAC1", ("irac", "2"): "CDS/P/SPITZER/IRAC2", ("irac", "3"): "CDS/P/SPITZER/IRAC3", ("irac", "4"): "CDS/P/SPITZER/IRAC4",
}
PIX = dict(tmass=1.0, vhs=0.2, gcs=0.2, vvv=0.2, unwise=1.375, ps1=0.25, decaps=0.26, irac=0.6)


def cutout(survey, band, ra, dec, size_arcsec=60.0, tag=None):
    """FITS cut-out (north up, east left, TAN) as a 2-D array, or None.  Cached on disk."""
    pix = PIX[survey]; n = int(round(size_arcsec / pix))
    name = "%s_%s_%.5f_%+.5f_%d.fits" % (survey, band, ra, dec, int(size_arcsec))
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        params = dict(hips=HIPS[(survey, band)], ra=ra, dec=dec, fov=size_arcsec / 3600.0, width=n, height=n, format="fits", projection="TAN")
        ok = False
        for a in range(3):
            try:
                r = _s.get(URL, params=params, timeout=90)
                if r.status_code == 200 and r.content[:6] == b"SIMPLE":
                    open(p, "wb").write(r.content); ok = True; break
                err = "HTTP %d %s" % (r.status_code, r.text[:80])
            except Exception as e:
                err = str(e)[:120]
            time.sleep(2 * (a + 1))
        vz.log(dict(tag="hips_%s_%s" % (survey, band), url=URL, hips=HIPS[(survey, band)], ra=round(ra, 5), dec=round(dec, 5), ok=ok, **({} if ok else {"error": err})))
        if not ok: return None
    try:
        d = fits.getdata(p).astype(float)
    except Exception:
        return None
    if d.ndim == 3: d = d[0]
    if not np.isfinite(d).any() or np.nanstd(d) == 0: return None
    return d


def xy_of(ra, dec, ra0, dec0, n, pix):
    """Pixel coordinates (0-based) in a TAN cut-out centred on (ra0, dec0), north up, east left."""
    x = (n - 1) / 2.0 - (np.asarray(ra) - ra0) * np.cos(np.radians(dec0)) * 3600.0 / pix
    y = (n - 1) / 2.0 + (np.asarray(dec) - dec0) * 3600.0 / pix
    return x, y


def aper(img, x, y, r, rin, rout):
    """Aperture sum minus the annulus median, and the 1-sigma noise of the sum (from the annulus MAD); local stamp only."""
    h = int(np.ceil(rout)) + 2; xi, yi = int(round(x)), int(round(y))
    y0, y1, x0, x1 = max(0, yi - h), min(img.shape[0], yi + h + 1), max(0, xi - h), min(img.shape[1], xi + h + 1)
    st = img[y0:y1, x0:x1]
    if st.size == 0: return np.nan, np.nan
    yy, xx = np.indices(st.shape); rr = np.hypot(xx + x0 - x, yy + y0 - y)
    ann = (rr >= rin) & (rr < rout) & np.isfinite(st); ap = (rr <= r) & np.isfinite(st)
    if ann.sum() < 10 or ap.sum() < 3: return np.nan, np.nan
    v = st[ann]; med = np.median(v); mad = 1.4826 * np.median(np.abs(v - med)) + 1e-12
    return float((st[ap] - med).sum()), float(mad * np.sqrt(ap.sum()))


def forced(survey, band, ra, dec, cat_ra, cat_dec, cat_mag, rap_arcsec, size_arcsec=90.0):
    """Forced aperture magnitude at (ra, dec) on the survey image, zero point from catalogue stars in the cut-out.
    Returns dict(mag, snr, lim3 (3-sigma limit), nzp, zp_rms) or dict(error=...)."""
    img = cutout(survey, band, ra, dec, size_arcsec)
    if img is None: return dict(error="no image")
    pix = PIX[survey]; n = img.shape[0]; r = rap_arcsec / pix
    cx, cy = xy_of(cat_ra, cat_dec, ra, dec, n, pix)
    zs = []
    for x, y, m in zip(cx, cy, cat_mag):
        if not (3 * r < x < n - 3 * r and 3 * r < y < n - 3 * r) or not np.isfinite(m): continue
        if np.hypot(x - (n - 1) / 2, y - (n - 1) / 2) < 3 * r: continue           # not the target itself
        f, s = aper(img, x, y, r, 2 * r, 3 * r)
        if np.isfinite(f) and f > 10 * s: zs.append(m + 2.5 * np.log10(f))
    if len(zs) < 3: return dict(error="fewer than 3 calibration stars", nzp=len(zs))
    zp = float(np.median(zs)); zr = float(1.4826 * np.median(np.abs(np.array(zs) - zp)))
    f, s = aper(img, (n - 1) / 2.0, (n - 1) / 2.0, r, 2 * r, 3 * r)
    if not np.isfinite(f): return dict(error="aperture off image")
    # empirical aperture noise (resampled pixels are correlated): robust scatter of the same aperture at 300 random places
    rng = np.random.default_rng(12345); fr = []
    for x, y in zip(rng.uniform(3 * r, n - 3 * r, 300), rng.uniform(3 * r, n - 3 * r, 300)):
        ff, _ = aper(img, x, y, r, 2 * r, 3 * r)
        if np.isfinite(ff): fr.append(ff)
    if len(fr) >= 50:
        fr = np.array(fr); s = max(s, float(1.4826 * np.median(np.abs(fr - np.median(fr)))))
    out = dict(nzp=len(zs), zp_rms=zr, snr=float(f / s), lim3=float(zp - 2.5 * np.log10(3 * s)))
    out["mag"] = float(zp - 2.5 * np.log10(f)) if f > 0 else np.nan
    return out
