"""Shared pieces for the per-object sheets: north-up Roman cutouts, old-epoch Digitized Sky Survey cutouts, Gaia cones,
the latent-image (persistence) predecessor test, and WebP export.

DSS service: https://archive.stsci.edu/cgi-bin/dss_search (public; control: M13 centre on poss1_red returned plate E1069,
Palomar Schmidt, 1954-05-26).  Each request is logged in work/oldpapers/queries/QUERY_LOG.jsonl through oplib.fetch.
"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o
import romancut as rc
import numpy as np, pandas as pd

DSSDIR = os.path.join(o.W, "dss"); os.makedirs(DSSDIR, exist_ok=True)
SHEETS = os.path.join(o.W, "sheets"); os.makedirs(SHEETS, exist_ok=True)
FILT_ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]


def dss(ra, dec, size_arcmin=3.0, survey="poss1_red"):
    """Return (data, header) of a DSS cutout or (None, None).  survey: poss1_red, poss1_blue, poss2ukstu_red, poss2ukstu_blue, poss2ukstu_ir, quickv."""
    from astropy.io import fits
    tag = "dss_%s_%.5f_%+.5f_%.1f" % (survey, ra, dec, size_arcmin)
    p = os.path.join(DSSDIR, tag + ".fits")
    if not os.path.exists(p):
        import requests
        url = "https://archive.stsci.edu/cgi-bin/dss_search"
        par = dict(v=survey, r="%.6f" % ra, d="%.6f" % dec, e="J2000", h="%.2f" % size_arcmin, w="%.2f" % size_arcmin, f="fits", c="none", fov="NONE", v3="")
        try:
            r = requests.get(url, params=par, headers=o.UA, timeout=120)
            ok = r.status_code == 200 and r.content[:6] == b"SIMPLE"
            o._log(dict(t=o.utc(), url=url, params=par, status=r.status_code, bytes=len(r.content), tag=tag, ok=bool(ok)))
            if not ok:
                open(p + ".fail", "w").write("%s %d" % (r.status_code, len(r.content))); return None, None
            open(p, "wb").write(r.content)
        except Exception as e:
            o._log(dict(t=o.utc(), url=url, params=par, status="EXC %r" % e, tag=tag, ok=False)); return None, None
    h = fits.open(p)
    return h[0].data.astype(float), h[0].header


def dss_northup(ra, dec, half_arcsec, survey="poss1_red", scale=1.0):
    """DSS cutout resampled north-up, east-left on a grid of `scale` arcsec per pixel.  Returns (image, date string, plate label)."""
    from astropy.wcs import WCS
    d, h = dss(ra, dec, max(2.0, 2.4 * half_arcsec / 60.0), survey)
    if d is None: return None, "", ""
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); w = WCS(h, naxis=2)
    n = int(2 * half_arcsec / scale) + 1
    xs = (np.arange(n) - n // 2) * scale
    X, Y = np.meshgrid(-xs, xs)                      # east to the left
    r, de = o.tan_inverse(X.ravel(), Y.ravel(), ra, dec)
    px, py = w.all_world2pix(r, de, 0)
    ix = np.round(px).astype(int); iy = np.round(py).astype(int)
    ok = (ix >= 0) & (ix < d.shape[1]) & (iy >= 0) & (iy < d.shape[0])
    out = np.full(n * n, np.nan); out[ok] = d[iy[ok], ix[ok]]
    return out.reshape(n, n), str(h.get("DATE-OBS", ""))[:10], "%s %s" % (h.get("SURVEY", ""), h.get("PLTLABEL", ""))


def pick(ra, dec, filt=None, margin_px=None, half=60, programs=None, longest=True):
    """Covering detector-exposures (DataFrame) for a position, optionally one filter; sorted by exposure time (longest first) then start."""
    c = rc.covering(ra, dec, margin_px=(half + 8 if margin_px is None else margin_px), filters=[filt] if filt else None, programs=programs)
    if len(c) == 0: return c
    return c.sort_values(["exptime", "start"], ascending=[not longest, True]).reset_index(drop=True)


def roman_northup(prog, exp, det, filt, ra, dec, half_arcsec, scale=0.11, tag=None):
    """Roman L2 cutout resampled (nearest pixel) to north-up, east-left around (ra, dec).  Returns dict(img, dq, cut, sat_frac)."""
    half = int(np.ceil(half_arcsec / 0.11 * 1.45)) + 6
    c = rc.cutout(prog, exp, det, filt, ra, dec, half=half, tag=tag)
    if c is None: return None
    n = int(2 * half_arcsec / scale) + 1
    xs = (np.arange(n) - n // 2) * scale
    X, Y = np.meshgrid(-xs, xs)
    # local affine pixel -> tangent plane from a 5x5 grid of forward transforms, then inverted
    ny, nx = c["data"].shape
    gx, gy = np.meshgrid(np.linspace(0, nx - 1, 5), np.linspace(0, ny - 1, 5))
    r, d = rc.cut_radec(c, gx.ravel(), gy.ravel())
    tx, ty = o.tan_forward(np.asarray(r), np.asarray(d), ra, dec)
    fin = np.isfinite(tx) & np.isfinite(ty)
    if fin.sum() < 6: return None
    A = np.c_[tx[fin], ty[fin], np.ones(fin.sum())]
    cx, *_ = np.linalg.lstsq(A, gx.ravel()[fin], rcond=None); cy, *_ = np.linalg.lstsq(A, gy.ravel()[fin], rcond=None)
    px = cx[0] * X + cx[1] * Y + cx[2]; py = cy[0] * X + cy[1] * Y + cy[2]
    ix = np.round(px).astype(int); iy = np.round(py).astype(int)
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    img = np.full(X.shape, np.nan); img[ok] = c["data"][iy[ok], ix[ok]]
    dq = np.zeros(X.shape, np.uint32); dq[ok] = c["dq"][iy[ok], ix[ok]]
    return dict(img=img, dq=dq, cut=c, aff=(cx, cy), n=n, scale=scale)


def stretch(img, lo=20, hi=99.7, asinh=True):
    v = img[np.isfinite(img)]
    if v.size == 0: return np.zeros_like(img)
    a, b = np.percentile(v, lo), np.percentile(v, hi)
    if b <= a: b = a + 1e-6
    z = np.clip((img - a) / (b - a), 0, 1)
    if asinh: z = np.arcsinh(z * 10) / np.arcsinh(10)
    return np.nan_to_num(z)


def gaia_cone(ra, dec, radius_arcsec, tag, glim=None):
    q = ("SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,ruwe,ipd_frac_multi_peak "
         "FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))" % (ra, dec, radius_arcsec / 3600.0))
    if glim: q += " AND phot_g_mean_mag<%.2f" % glim
    g = o.gaia(q, "gaia_sheet_" + tag)
    for c in g.columns:
        if c != "source_id": g[c] = pd.to_numeric(g[c], errors="coerce")
    if len(g):
        x, y = o.tan_forward(g.ra.values, g.dec.values, ra, dec)
        g["r"] = np.hypot(x, y); g["pa"] = np.degrees(np.arctan2(x, y)) % 360; g["dx"] = x; g["dy"] = y
        g["pm"] = np.hypot(g.pmra, g.pmdec); g["pm_pa"] = np.degrees(np.arctan2(g.pmra, g.pmdec)) % 360
    return g.sort_values("r").reset_index(drop=True) if len(g) else g


def gaia_at(g, epoch):
    """Positions of Gaia DR3 rows (epoch 2016.0) propagated to `epoch` (Julian year); stars without proper motion stay put."""
    dt = epoch - 2016.0
    pmra = g.pmra.fillna(0).values; pmdec = g.pmdec.fillna(0).values
    de = g.dec.values + pmdec * dt / 3.6e6
    ra = g.ra.values + pmra * dt / 3.6e6 / np.cos(np.radians(g.dec.values))
    return ra, de


def year_of(start):
    from astropy.time import Time
    return float(Time(str(start).replace(" ", "T")[:23], format="isot", scale="utc").jyear)


def latent_check(prog, exp, det, filt, ra, dec, radius_px=6):
    """Predecessor-exposure test (AGENTS_COMMON.md, 2026-12-12 04:30 UTC): is there a star of about AB 17 or brighter (or saturated pixels) at
    the same detector pixel in the one or two exposures taken just before this one on the same detector?
    Returns a list of dicts for the up to two preceding exposures: exposure, filter, start, peak (DN/s), n_saturated, flagged."""
    w, _m = rc.wcs(prog, exp, det, filt); x, y = rc.sky2pix(w, ra, dec)
    E = pd.read_csv(os.path.join(o.AF, "exposures.csv"))
    E = E[E.exposure_type == "WFI_IMAGE"] if False else E
    col = ["start"]
    E = E.sort_values("start").reset_index(drop=True)
    ecol = "exp"
    i = E.index[E[ecol] == exp]
    if len(i) == 0: return [dict(error="exposure not in index")]
    i = int(i[0]); out = []
    for j in (i - 1, i - 2):
        if j < 0: continue
        r = E.iloc[j]
        fj = str(r["filt"]).lower(); pj = r["prog"]
        dt = (pd.Timestamp(E.iloc[i][col[0]]) - pd.Timestamp(r[col[0]])).total_seconds()
        rec = dict(exposure=r[ecol], filter=fj, start=str(r[col[0]]), seconds_before=dt)
        if dt > 3600 * 3:
            rec.update(flagged=False, note="more than 3 h earlier: not a predecessor"); out.append(rec); continue
        try:
            k = rc.key(pj, r[ecol], det, fj)
            px = rc.fetch_pixels(k, x, y, half=radius_px + 2)
            d = px["data"]; dq = px["dq"]; nsat = int(((dq & 2) > 0).sum())
            rec.update(peak=float(np.nanmax(d)), median=float(np.nanmedian(d)), n_saturated=nsat, flagged=bool(nsat > 0 or np.nanmax(d) - np.nanmedian(d) > 1500))
        except Exception as e:
            rec.update(flagged=None, note="could not read: %r" % (e,))
        out.append(rec)
    return out


def save_webp(fig_or_img, path, size=512, quality=80):
    """Save a matplotlib figure or a 2-D/3-D array as a WebP of at most `size` pixels on a side, shrinking quality until it is below 150 KB."""
    from PIL import Image
    if hasattr(fig_or_img, "savefig"):
        b = io.BytesIO(); fig_or_img.savefig(b, format="png", dpi=100); b.seek(0); im = Image.open(b).convert("RGB")
    else:
        a = np.asarray(fig_or_img); a = (255 * np.clip(a, 0, 1)).astype(np.uint8); im = Image.fromarray(a).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS)
    q = quality
    while True:
        im.save(path, "WEBP", quality=q)
        if os.path.getsize(path) <= 150000 or q <= 30: break
        q -= 10
    return os.path.getsize(path)
