"""Shared TESS routines: pixel cutout -> light curve -> period search -> tests.

The rules implemented here are the ones in PROTOCOL.md. The same functions
are used for targets, known variables and comparison stars.
"""
import math

import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from astropy.wcs import WCS

F_MIN, F_MAX, F_STEP = 0.2, 12.0, 0.002           # cycles per day
FREQ = np.arange(F_MIN, F_MAX + F_STEP / 2, F_STEP)
BIN_S = 600.0                                      # bin faster data to 10 minutes
N_SHUFFLE = 200
PIX_ARCSEC = 21.0


def load_cutout(path):
    """Read one TESSCut file. Returns None if the position is not on live pixels."""
    with fits.open(path, memmap=False) as h:
        tab = h[1].data
        time, flux, ferr, qual = tab["TIME"], tab["FLUX"], tab["FLUX_ERR"], tab["QUALITY"]
        wcs = WCS(h[2].header)
        sector = int(h[0].header["SECTOR"])
        hd = h[1].header
        # detector column/row of each cutout pixel; science pixels are columns 45-2092, rows 1-2048
        # (1CRV4P / 2CRV4P give the detector column / row of the first cutout pixel)
        col = hd["1CRV4P"] + np.arange(flux.shape[2]) + (1 - hd.get("1CRP4P", 1))
        row = hd["2CRV4P"] + np.arange(flux.shape[1]) + (1 - hd.get("2CRP4P", 1))
        on_chip = np.outer((row >= 1) & (row <= 2048), (col >= 45) & (col <= 2092))
    n = flux.shape[0]
    finite = np.isfinite(flux)
    live = (finite.mean(axis=0) > 0.5) & on_chip      # pixels that exist on the detector
    if live.sum() < 0.5 * live.size:
        return None
    good = (qual == 0) & np.isfinite(time) & finite[:, live].all(axis=1)
    time, flux, ferr = time[good].astype(float), flux[good].astype(float), ferr[good].astype(float)
    if len(time) < 100:
        return None
    flux[:, ~live] = 0.0
    ferr[:, ~live] = 0.0
    med = np.median(flux, axis=0)
    cy, cx = med.shape[0] // 2, med.shape[1] // 2
    core = flux[:, cy - 1:cy + 2, cx - 1:cx + 2]
    if not live[cy - 1:cy + 2, cx - 1:cx + 2].all() or np.all(core == 0) or np.std(core[:, 1, 1]) == 0:
        return None                                # e.g. the cutout fell on a detector gap
    cadence = float(np.median(np.diff(time)) * 86400)
    return {"time": time, "flux": flux, "ferr": ferr, "wcs": wcs, "sector": sector, "live": live,
            "cadence_s": cadence, "n_good": int(good.sum()), "n_all": int(n)}


def subtract_background(cut):
    """Fit a plane per frame to the faintest quarter of the pixels and subtract it."""
    flux = cut["flux"]
    ny, nx = flux.shape[1:]
    med = np.median(flux, axis=0)
    live = cut["live"]
    sky = (med <= np.percentile(med[live], 25)) & live
    yy, xx = np.mgrid[0:ny, 0:nx]
    design = np.column_stack([np.ones(sky.sum()), xx[sky] - nx / 2, yy[sky] - ny / 2])
    coef = np.linalg.pinv(design) @ flux[:, sky].T              # (3, n_time)
    full = np.column_stack([np.ones(ny * nx), xx.ravel() - nx / 2, yy.ravel() - ny / 2])
    bkg = (full @ coef).T.reshape(flux.shape)
    cut["sub"] = (flux - bkg).astype(np.float32)
    cut["ferr"] = cut["ferr"].astype(np.float32)
    del cut["flux"]                                   # keep memory low: only the subtracted stack is used
    return cut


def pixel_of(cut, ra, dec):
    x, y = cut["wcs"].all_world2pix([[ra, dec]], 0)[0]
    return float(x), float(y)


def segments(time, gap=1.0):
    edges = np.where(np.diff(time) > gap)[0] + 1
    return np.split(np.arange(len(time)), edges)


def poly_trend(time, y, deg=3):
    """Cubic polynomial per segment, one pass of 3-sigma clipping. Returns the trend."""
    trend = np.full(len(y), np.nan)
    for idx in segments(time):
        if len(idx) < 30:
            continue
        t = (time[idx] - time[idx].mean()) / max(np.ptp(time[idx]), 1e-6)
        keep = np.ones(len(idx), bool)
        for _ in range(2):
            c = np.polyfit(t[keep], y[idx][keep], deg)
            res = y[idx] - np.polyval(c, t)
            s = 1.4826 * np.median(np.abs(res - np.median(res))) + 1e-12
            keep = np.abs(res) < 3 * s
        trend[idx] = np.polyval(c, t)
    return trend


def aperture_lc(cut, x, y):
    """3x3 aperture light curve at a pixel position -> relative flux, binned to 10 min."""
    ix, iy = int(round(x)), int(round(y))
    ny, nx = cut["sub"].shape[1:]
    if not (1 <= ix < nx - 1 and 1 <= iy < ny - 1) or not cut["live"][iy - 1:iy + 2, ix - 1:ix + 2].all():
        return None
    raw = cut["sub"][:, iy - 1:iy + 2, ix - 1:ix + 2].sum(axis=(1, 2))
    err = np.sqrt((cut["ferr"][:, iy - 1:iy + 2, ix - 1:ix + 2] ** 2).sum(axis=(1, 2)))
    time = cut["time"]
    level = np.median(raw)
    if not np.isfinite(level) or level <= 0:
        return None
    trend = poly_trend(time, raw)
    ok = np.isfinite(trend)
    rel = (raw[ok] - trend[ok]) / level
    rerr, t = err[ok] / level, time[ok]
    s = 1.4826 * np.median(np.abs(rel - np.median(rel))) + 1e-12
    keep = np.abs(rel - np.median(rel)) < 5 * s
    t, rel, rerr = t[keep], rel[keep], rerr[keep]
    if cut["cadence_s"] < BIN_S - 10:
        t, rel, rerr = bin_series(t, rel, rerr, BIN_S / 86400)
    if len(t) < 100:
        return None
    return {"t": t, "y": rel - rel.mean(), "e": rerr, "sector": cut["sector"],
            "level_e_per_s": float(level), "span_d": float(np.ptp(t))}


def bin_series(t, y, e, width):
    k = np.floor((t - t[0]) / width).astype(np.int64)
    uniq, inv, cnt = np.unique(k, return_inverse=True, return_counts=True)
    tb = np.bincount(inv, t) / cnt
    yb = np.bincount(inv, y) / cnt
    eb = np.sqrt(np.bincount(inv, e ** 2)) / cnt
    return tb, yb, eb


def mean_power(lcs, shuffle_rng=None):
    """Lomb-Scargle power per sector on the common grid, averaged over sectors."""
    tot = np.zeros(len(FREQ))
    for lc in lcs:
        y = lc["y"] if shuffle_rng is None else shuffle_rng.permutation(lc["y"])
        ls = LombScargle(lc["t"], y, fit_mean=True, center_data=True)
        tot += ls.power(FREQ, method="fast", assume_regular_frequency=True)
    return tot / len(lcs)


def peak_of(power):
    i = int(np.argmax(power))
    f = FREQ[i]
    if 0 < i < len(power) - 1:                       # parabolic refinement of the peak
        a, b, c = power[i - 1], power[i], power[i + 1]
        d = a - 2 * b + c
        if d < 0:
            f += 0.5 * (a - c) / d * F_STEP
    return float(f), float(power[i])


def shuffle_null(lcs, seed=1):
    rng = np.random.default_rng(seed)
    return np.array([mean_power(lcs, rng).max() for _ in range(N_SHUFFLE)])


def tolerance(lcs):
    return 0.5 / float(np.median([lc["span_d"] for lc in lcs]))


def freq_match(f_peak, period, tol):
    """Which multiple (1 or 2) of the orbital frequency the peak sits on, or None."""
    for k in (2, 1):
        if abs(f_peak - k / period) <= tol:
            return k
    return None


def match_test(lcs, period, seed=1, null=None):
    """Full PROTOCOL.md match test. Returns a dict with every number used."""
    power = mean_power(lcs)
    f_peak, p_peak = peak_of(power)
    tol = tolerance(lcs)
    in_band = 0.083 <= period <= 5.0
    k = freq_match(f_peak, period, tol) if in_band else None
    out = {"tess_peak_freq_c_per_d": f_peak, "tess_peak_period_d": 1 / f_peak, "peak_power": p_peak,
           "tolerance_c_per_d": tol, "catalogue_period_d": period, "in_band": in_band,
           "harmonic_matched": k, "n_sectors": len(lcs)}
    if k is not None or null is not None:            # the shuffle test only matters if (1) holds
        null = shuffle_null(lcs, seed) if null is None else null
        out["shuffle_max_power"] = float(null.max())
        out["shuffle_p"] = float((np.sum(null >= p_peak) + 1) / (len(null) + 1))
        out["beats_all_shuffles"] = bool(p_peak > null.max())
    out["match"] = bool(k is not None and out.get("beats_all_shuffles", False))
    return out, power


def harmonic_fit(lc, freq, t_ref, nharm=3):
    """Least-squares fit of the first harmonics of one frequency to one sector."""
    ph = 2 * np.pi * freq * (lc["t"] - t_ref)
    cols = [np.ones(len(ph))]
    for k in range(1, nharm + 1):
        cols += [np.cos(k * ph), np.sin(k * ph)]
    a = np.column_stack(cols)
    coef, *_ = np.linalg.lstsq(a, lc["y"], rcond=None)
    res = lc["y"] - a @ coef
    sigma = res.std(ddof=len(coef))
    cov = np.linalg.inv(a.T @ a) * sigma ** 2
    return coef, np.sqrt(np.diag(cov)), float(sigma)


def target_fraction(stars, target_id, xs, ys, sigma_pix=0.8):
    """Share of the 3x3 aperture's light that comes from the star at (x0, y0).

    Model: every Gaia star brighter than G = 19 is a round Gaussian (sigma 0.8
    pixel, close to the TESS point-spread function) with flux from its G_RP
    magnitude. A rough estimate; used only to turn a measured amplitude into
    an inferred one.
    """
    j = next(i for i, s in enumerate(stars) if s["source_id"] == target_id)
    ix, iy = int(round(xs[j])), int(round(ys[j]))

    def inside(x, y):
        fx = 0.5 * (math.erf((ix + 1.5 - x) / (sigma_pix * math.sqrt(2))) - math.erf((ix - 1.5 - x) / (sigma_pix * math.sqrt(2))))
        fy = 0.5 * (math.erf((iy + 1.5 - y) / (sigma_pix * math.sqrt(2))) - math.erf((iy - 1.5 - y) / (sigma_pix * math.sqrt(2))))
        return fx * fy

    tot = own = 0.0
    for i, (s, x, y) in enumerate(zip(stars, xs, ys)):
        mag = s["rp"] if s.get("rp") is not None else s["g"] - 0.6
        f = 10 ** (-0.4 * mag) * inside(x, y)
        tot += f
        if i == j:
            own = f
    return own / tot if tot > 0 else float("nan")


def variability_image(cut, x, y, freq, half=5):
    """Amplitude of a sine at `freq` in every pixel near (x, y), in e-/s.

    The amplitude is projected on the phase of the 3x3 aperture signal, so a
    pixel that varies in step with the aperture is positive. Returns the map,
    its centroid (pixel coordinates in the cutout) and the peak pixel.
    """
    ix, iy = int(round(x)), int(round(y))
    ny, nx = cut["sub"].shape[1:]
    x0, x1, y0, y1 = max(ix - half, 0), min(ix + half + 1, nx), max(iy - half, 0), min(iy + half + 1, ny)
    t = cut["time"]
    ph = 2 * np.pi * freq * (t - t[0])
    stack = cut["sub"][:, y0:y1, x0:x1].reshape(len(t), -1)
    trend = np.column_stack([poly_trend(t, stack[:, j]) for j in range(stack.shape[1])])
    ok = np.isfinite(trend).all(axis=1)
    resid = stack[ok] - trend[ok]
    a = np.column_stack([np.ones(ok.sum()), np.cos(ph[ok]), np.sin(ph[ok])])
    coef = np.linalg.pinv(a) @ resid                              # (3, n_pix)
    shape = (y1 - y0, x1 - x0)
    ca, sa = coef[1].reshape(shape), coef[2].reshape(shape)
    # reference phase: the 3x3 aperture around the target
    ay, ax = iy - y0, ix - x0
    ra_, rb_ = ca[ay - 1:ay + 2, ax - 1:ax + 2].sum(), sa[ay - 1:ay + 2, ax - 1:ax + 2].sum()
    norm = math.hypot(ra_, rb_) + 1e-12
    proj = (ca * ra_ + sa * rb_) / norm
    # the peak is chosen on signal-to-noise, so a bright neighbour's larger absolute noise cannot win
    noise = (resid - a @ coef).std(axis=0).reshape(shape) * math.sqrt(2.0 / ok.sum()) + 1e-12
    snr = proj / noise
    py, px = np.unravel_index(int(np.argmax(snr)), snr.shape)
    wy0, wy1, wx0, wx1 = max(py - 1, 0), min(py + 2, shape[0]), max(px - 1, 0), min(px + 2, shape[1])
    w = np.clip(proj[wy0:wy1, wx0:wx1], 0, None)
    gy, gx = np.mgrid[wy0:wy1, wx0:wx1]
    cx = float((w * gx).sum() / w.sum()) + x0
    cy = float((w * gy).sum() / w.sum()) + y0
    return {"map": proj, "origin_xy": (x0, y0), "centroid_xy": (cx, cy),
            "peak_pixel_xy": (int(px + x0), int(py + y0)), "peak_snr": float(snr[py, px]),
            "aperture_amp_e_per_s": float(norm)}


def chunks_of(cut, n=4):
    """Split one cutout into n consecutive time chunks (for a scatter estimate)."""
    idx = np.array_split(np.arange(len(cut["time"])), n)
    out = []
    for i in idx:
        c = dict(cut)
        c["time"], c["sub"], c["ferr"] = cut["time"][i], cut["sub"][i], cut["ferr"][i]
        out.append(c)
    return out
