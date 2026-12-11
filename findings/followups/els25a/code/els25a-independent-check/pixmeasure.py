"""Pixel measurement helpers, vendored from Sam Shapley's Interstellar Architect (discovery/measure.py and ephem.py),

so this follow-up runs on its own: frame loading and resampling, the calibrated matched filter, Legacy Surveys DR10

masking, and the pre-registered forced measurement (T >= 5 and p <= 0.01 confirms)."""

from __future__ import annotations

import subprocess, warnings

from pathlib import Path

import numpy as np



UA = "astro-review-check/0.1"

PIX, HALF = 0.263, 570

FAINTER = 0.5



def tangent_offsets(ra, dec, ra0, dec0):
    """Gnomonic offsets (arcsec) of ra,dec from ra0,dec0."""
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    cosc = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / cosc
    eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / cosc
    return np.degrees(xi) * 3600, np.degrees(eta) * 3600


def tangent_to_radec(xi, eta, ra0, dec0):
    xi, eta = np.radians(np.asarray(xi) / 3600), np.radians(np.asarray(eta) / 3600)
    ra0, dec0 = np.radians(ra0), np.radians(dec0)
    den = np.cos(dec0) - eta * np.sin(dec0)
    ra = ra0 + np.arctan2(xi, den)
    dec = np.arctan2((np.sin(dec0) + eta * np.cos(dec0)) * np.cos(ra - ra0), den)
    return np.degrees(ra) % 360, np.degrees(dec)


def load_frame(fr, frames_dir):
    """One frame, background-subtracted and resampled on the grid centred on its predicted position (north up, east left)."""
    from astropy.io import fits
    from astropy.wcs import WCS
    from scipy.ndimage import map_coordinates, median_filter, zoom

    f = Path(frames_dir) / fr["image"]
    if not f.exists():
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with fits.open(f) as hh:
            h = hh[1]
            d = np.array(h.data, np.float32)
            hd = dict(hh[0].header)
            hd.update(dict(h.header))
            w = WCS(h.header)
        ny, nx = d.shape
        m = np.array([[np.median(d[a:a + 64, b:b + 64]) for b in range(0, nx - 63, 64)] for a in range(0, ny - 63, 64)], np.float32)
        bg = zoom(median_filter(m, 3), 64, order=1)
        d = d[:bg.shape[0], :bg.shape[1]] - bg
        g = np.arange(-HALF, HALF + 1) * PIX
        E, N = np.meshgrid(-g, g)
        r, dd = tangent_to_radec(E.ravel(), N.ravel(), fr["ra"], fr["dec"])
        x, y = w.all_world2pix(r, dd, 0)
    ok = ((x > 2) & (y > 2) & (x < d.shape[1] - 3) & (y < d.shape[0] - 3)).reshape(E.shape)
    s = map_coordinates(d, [np.clip(y, 0, d.shape[0] - 1), np.clip(x, 0, d.shape[1] - 1)], order=1, mode="nearest").reshape(E.shape)
    sd = 1.4826 * np.median(np.abs(d[::5, ::5] - np.median(d[::5, ::5])))
    fw = float(hd.get("FWHM", 4.5))
    fw = fw if 2.5 < fw < 10 else 4.5
    zp = hd.get("MAGZERO")                       # whole-exposure zero point; MAGZPT is per second and is not used
    return dict(img=np.where(ok, s, 0).astype(np.float32), ok=ok, sd=float(sd), fw=fw, zp=float(zp) if zp else None,
                t=float(hd.get("EXPTIME", fr["exptime"])), ccd=int(hd.get("CCDNUM", -1)))


def catalogue(group, cache_dir):
    """Legacy Survey DR10 sources around a group's predicted positions, with the mask radius of each."""
    from astropy.table import Table

    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / f"{group['night']}_{group['filt']}.fits"
    ra0 = float(np.mean([x["ra"] for x in group["frames"]]))
    de0 = float(np.mean([x["dec"] for x in group["frames"]]))
    h = 190 / 3600
    hr = h / np.cos(np.radians(de0))
    if not f.exists():
        url = f"https://www.legacysurvey.org/viewer/ls-dr10/cat.fits?ralo={ra0 - hr:.5f}&rahi={ra0 + hr:.5f}&declo={de0 - h:.5f}&dechi={de0 + h:.5f}"
        subprocess.run(["curl", "-s", "-S", "-f", "-m", "180", "-A", UA, "-o", str(f), url], check=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t = Table.read(f)
    fl = np.nanmax(np.array([np.asarray(t[f"flux_{b}"], float) for b in "griz"]), axis=0)
    m = np.where(fl > 0, 22.5 - 2.5 * np.log10(np.maximum(fl, 1e-9)), 99.0)
    keep = m < 25.5
    extended = np.array([str(x).strip() for x in t["type"]]) != "PSF"
    rad = np.select([m < 15, m < 17, m < 19, m < 21], [25.0, 12.0, 6.0, 3.5], 2.0) + np.where(extended, np.nan_to_num(np.asarray(t["shape_r"], float)), 0)
    return dict(ra=np.asarray(t["ra"], float)[keep], dec=np.asarray(t["dec"], float)[keep], mag=m[keep], rad=rad[keep],
                nobs=np.array([np.asarray(t[f"nobs_{b}"], int) for b in "griz"]).sum(0)[keep])


def mask_for(cat, fr):
    """Mask of catalogue sources on one frame's grid (True = masked)."""
    e, n = tangent_offsets(cat["ra"], cat["dec"], fr["ra"], fr["dec"])
    side = 2 * HALF + 1
    M = np.zeros((side, side), bool)
    Y, X = np.mgrid[0:side, 0:side]
    for ee, nn, r in zip(e, n, cat["rad"]):
        cx, cy, k = HALF - ee / PIX, HALF + nn / PIX, int(r / PIX) + 2
        y0, y1, x0, x1 = int(max(0, cy - k)), int(min(side, cy + k + 1)), int(max(0, cx - k)), int(min(side, cx + k + 1))
        if y0 >= y1 or x0 >= x1:
            continue
        M[y0:y1, x0:x1] |= np.hypot(Y[y0:y1, x0:x1] - cy, X[y0:y1, x0:x1] - cx) <= r / PIX
    return M


def maps(F, add=None):
    """Calibrated matched filter: num = sum c psi, den = sum c^2 phi, flux in units of 10^(-0.4 mag)."""
    from scipy.ndimage import gaussian_filter

    num = den = 0
    for k, f in enumerate(F):
        s, c = f["fw"] / 2.3548, 10 ** (0.4 * f["zp"])
        im = f["img"] if add is None else f["img"] + add[k]
        num = num + c * gaussian_filter(np.where(f["ok"], im, 0) / f["sd"] ** 2, s)
        den = den + c * c * gaussian_filter(f["ok"].astype(np.float32) / f["sd"] ** 2, s / np.sqrt(2)) / (4 * np.pi * s * s)
    return num, den


def measure_group(g, frames_dir, cat_dir, expected_mag=None, n_null=1000, n_inject=30):
    """Measure one group. Returns (row, stamp) where stamp is (S map, mask) around the prediction, or None."""
    from scipy.ndimage import binary_erosion, convolve, maximum_filter

    F, used = [], []
    for fr in g["frames"]:
        x = load_frame(fr, frames_dir)
        if x is not None:
            F.append(x)
            used.append(fr)
    R = 3 * g["pred_sd_arcsec"] + 1.0
    row = dict(night=g["night"], filt=g["filt"], frames_planned=g["n"], frames=len(F), total_s=float(sum(f["t"] for f in F)),
               pred_sd=g["pred_sd_arcsec"], R_arcsec=R)
    if not F or any(f["zp"] is None for f in F) or R > 10:
        row["verdict"] = "not tested: " + ("no frames" if not F else "position too uncertain" if R > 10 else "no zero point")
        return row, None
    num, den = maps(F)
    cov = np.all([f["ok"] for f in F], axis=0)
    S_raw = np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), 0)
    rp = int(np.ceil(R / PIX))
    yy, xx = np.mgrid[-rp:rp + 1, -rp:rp + 1]
    disc = np.hypot(yy, xx) <= R / PIX
    cat = catalogue(g, cat_dir)
    M = np.any([mask_for(cat, fr) for fr in used], axis=0)        # a fixed source in any frame's tracked grid
    free = convolve((~M).astype(np.float32), disc.astype(np.float32) / disc.sum(), mode="constant") >= 0.5
    S = np.where(M, -np.inf, S_raw)
    Tm = maximum_filter(S, footprint=disc)
    good = binary_erosion(cov, structure=disc, border_value=0) & free
    e0, n0 = tangent_offsets(cat["ra"], cat["dec"], used[0]["ra"], used[0]["dec"])
    dcat = np.hypot(e0, n0)
    row.update(catalogue_sources_in_field=int(len(dcat)), masked_fraction_of_field=float(M.mean()),
               catalogue_within_R=[dict(sep=round(float(d), 2), mag=round(float(m), 2), nobs=int(n)) for d, m, n in zip(dcat, cat["mag"], cat["nobs"]) if d <= R + 2])
    if cov[HALF, HALF] and not free[HALF, HALF]:
        row["verdict"] = "not tested: crowded"
        return row, None
    if not good[HALF, HALF]:
        row["verdict"] = "not tested: predicted position not fully covered"
        return row, None
    Y, X = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1]
    far = np.hypot(Y, X) * PIX >= 2 * R
    rng = np.random.default_rng(g["night"])
    pool = np.flatnonzero(good & far)
    if len(pool) < n_null:
        row["verdict"] = "not tested: too little clear sky for a null"
        return row, None
    nul = Tm.ravel()[rng.choice(pool, n_null, replace=False)]
    T = float(Tm[HALF, HALF])
    p = float((1 + (nul >= T).sum()) / (n_null + 1))
    w = S[HALF - rp:HALF + rp + 1, HALF - rp:HALF + rp + 1]
    py, px = np.unravel_index(np.argmax(np.where(disc, w, -np.inf)), w.shape)
    pk = (HALF - rp + py, HALF - rp + px)
    flux = float(num[pk] / den[pk])
    per = []
    for f in F:
        a, b = maps([f])
        per.append(round(float(a[pk] / np.sqrt(b[pk])), 2))
    q99 = float(np.percentile(nul, 99))
    power, rec, mag_inj = None, None, None
    if expected_mag is not None:
        mag_inj = float(expected_mag) + FAINTER
        inj = rng.choice(pool, n_inject, replace=False)
        add = [np.zeros_like(f["img"]) for f in F]
        for k, f in enumerate(F):
            s, fl = f["fw"] / 2.3548, 10 ** (-0.4 * (mag_inj - f["zp"]))
            for i in inj:
                cy, cx = divmod(int(i), 2 * HALF + 1)
                if cy < 13 or cx < 13 or cy > 2 * HALF - 13 or cx > 2 * HALF - 13:
                    continue
                a, b = np.mgrid[cy - 12:cy + 13, cx - 12:cx + 13]
                add[k][cy - 12:cy + 13, cx - 12:cx + 13] += fl * np.exp(-((a - cy) ** 2 + (b - cx) ** 2) / (2 * s * s)) / (2 * np.pi * s * s)
        n2, d2 = maps(F, add)
        T2 = maximum_filter(np.where(M, -np.inf, np.where(d2 > 0, n2 / np.sqrt(np.maximum(d2, 1e-30)), 0)), footprint=disc).ravel()[inj]
        rec = int(((T2 >= 5) & (T2 > q99)).sum())
        power = bool(rec >= 0.8 * n_inject)
    confirms = T >= 5 and p <= 0.01
    row.update(per_frame_S_at_peak=per, mag_err=float(2.5 / np.log(10) / max(T, 1e-3)), T=T, p=p, null_median=float(np.median(nul)), null_99=q99,
               peak_offset_arcsec=[float(-(pk[1] - HALF) * PIX), float((pk[0] - HALF) * PIX)],
               mag_measured=float(-2.5 * np.log10(flux)) if flux > 0 else None,
               mag_5sigma_point=float(-2.5 * np.log10(5 / np.sqrt(den[HALF, HALF]))),
               mag_injected=mag_inj, injections_recovered=rec, has_power=power, ccd=F[0]["ccd"],
               seeing_arcsec=[round(f["fw"] * PIX, 2) for f in F],
               verdict="confirms" if confirms else ("contradicts" if power else "no information"))
    sl = slice(HALF - 40, HALF + 41)
    return row, (S_raw[sl, sl].copy(), M[sl, sl].copy())
