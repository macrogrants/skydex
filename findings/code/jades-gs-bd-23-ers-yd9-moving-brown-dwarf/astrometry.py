"""Relative astrometry between two epochs (JWST NIRCam L3 mosaics, or HST WFC3/IR drz files), v3.1.

Frame: compact field sources around the target (mostly galaxies, assumed fixed).
Positions: Gaussian-windowed centroids (window sigma = PSF FWHM / 2.355; at least 0.85 px on coarse
0.128" HST pixels), the same method for the target and the references.
Target search: within one PSF FWHM of a start position by default; a wider radius only when the caller
passes a start position from an independent catalogue (see SEARCH_ARCSEC).
Flux noise: measured empirically from random blank-sky apertures (captures drizzle-correlated noise).
Transform: 6-parameter affine fit of epoch-B minus epoch-A sky offsets vs position, sigma-clipped,
using references with SNR >= 15 in both epochs.
Error model per source and epoch: sqrt((FWHM / (2.355 * SNR))^2 + sys^2), with sys solved so that the
reference residual chi^2 / dof = 1 (search capped at SYS_CAP_ARCSEC), then scaled by the scatter of
faint (SNR 5-15) field sources left out of the fit (fallback 1.79 when fewer than 20 exist).
Analytic errors understate faint-source tails: use reproduce.injection_null for any claim.
"""
from __future__ import annotations
import json, math, sys, warnings
import numpy as np
import s3fs
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from astropy.stats import sigma_clipped_stats
from scipy.ndimage import binary_dilation, gaussian_filter
from photutils.detection import DAOStarFinder

warnings.simplefilter('ignore', FITSFixedWarning)
warnings.simplefilter('ignore', RuntimeWarning)
warnings.filterwarnings('ignore', module='photutils')
FS = s3fs.S3FileSystem(anon=True)
FWHM_ARCSEC = {'F090W': 0.033, 'F115W': 0.040, 'F150W': 0.050, 'F200W': 0.066, 'F277W': 0.092, 'F356W': 0.116,
               'F250M': 0.085, 'F300M': 0.100, 'F335M': 0.111, 'F360M': 0.118, 'F410M': 0.137, 'F430M': 0.144,
               'F444W': 0.145, 'F460M': 0.155, 'F480M': 0.162,
               # HST WFC3/IR (keys prefixed HST- to keep them apart from the JWST bands)
               'HST-F098M': 0.125, 'HST-F105W': 0.130, 'HST-F125W': 0.136, 'HST-F140W': 0.142, 'HST-F160W': 0.151}
# v3: coarse-pixel images (scale > 0.1", i.e. HST WFC3/IR at 0.128") get a centroid window sigma of at
# least 0.85 px and an aperture radius of at least 1.5 px; JWST images (0.031-0.063") are unchanged.
COARSE_SCALE_ARCSEC = 0.1
# v3: the systematic-floor search cap was 0.05" in v1/v2; cross-instrument (HST->JWST) ties need more.
# The output flags when the solved floor sits at the cap.
SYS_CAP_ARCSEC = 0.3
# Target search radius. Default (None) = one PSF FWHM around the expected position: safe against locking
# onto a neighbour or noise peak, but blind to sources that moved more than ~1 FWHM between epochs.
# A wider radius (e.g. 0.35") finds fast movers but can lock onto a neighbour at low SNR (seen on
# JADES-GS-z14-0 in a shallow epoch: a false 121 mas/yr). Use a wider radius only with a start position
# from an independent catalogue, and report robustness over start positions and radii.
SEARCH_ARCSEC = None
# Blank-aperture noise sampling uses a per-call RNG seeded from the cutout geometry, so every number is
# deterministic and independent of call order (v3.1; v1-v3 used one global RNG).
RNG_BASE_SEED = 20261214


def s3_path(obs_id: str) -> str:
    prog = obs_id.split('-')[0]
    obs = obs_id.split('-')[1].split('_')[0]
    return f'stpubdata/jwst/public/{prog}/L3/t/{obs}/{obs_id}_i2d.fits'


def _open(obs_id):
    """JWST L3 obs_id -> cloud bucket; a path ending in .fits -> local file (HST drz)."""
    if obs_id.endswith('.fits'):
        return open(obs_id, 'rb')
    return FS.open(s3_path(obs_id), 'rb', block_size=2**21)


def cutout(obs_id: str, ra: float, dec: float, size_arcsec: float):
    with _open(obs_id) as fh:
        with fits.open(fh, lazy_load_hdus=True) as hdul:
            h = hdul['SCI'].header
            w = WCS(h)
            scale = abs(w.proj_plane_pixel_scales()[0].to_value('deg')) * 3600
            x, y = w.world_to_pixel_values(ra, dec)
            half = int(size_arcsec / scale / 2)
            ny, nx = h['NAXIS2'], h['NAXIS1']
            x0, x1 = max(0, int(x) - half), min(nx, int(x) + half)
            y0, y1 = max(0, int(y) - half), min(ny, int(y) + half)
            if x1 - x0 < 50 or y1 - y0 < 50:
                raise ValueError(f'{obs_id}: target outside or at edge of mosaic')
            sci = np.array(hdul['SCI'].section[y0:y1, x0:x1], dtype=float)
            ph = hdul[0].header
            mjd = ph.get('MJD-AVG') or ph.get('EXPMID')
            if mjd is None and ph.get('EXPSTART') is not None and ph.get('EXPEND') is not None:
                mjd = (ph['EXPSTART'] + ph['EXPEND']) / 2  # HST: midpoint of the visit
    if mjd is None:
        raise ValueError(f'{obs_id}: no MJD-AVG/EXPMID/EXPSTART+EXPEND in primary header')
    return sci, w[y0:y1, x0:x1], scale, float(mjd)


def windowed_centroid(img, x, y, sig_pix, n_iter=30):
    r = int(math.ceil(4 * sig_pix))
    for _ in range(n_iter):
        ix, iy = int(round(x)), int(round(y))
        if ix - r < 0 or iy - r < 0 or ix + r + 1 > img.shape[1] or iy + r + 1 > img.shape[0]:
            return None
        yy, xx = np.mgrid[iy - r:iy + r + 1, ix - r:ix + r + 1]
        st = img[iy - r:iy + r + 1, ix - r:ix + r + 1]
        wgt = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig_pix ** 2))
        s = (wgt * st).sum()
        if s <= 0:
            return None
        nx_, ny_ = x + 2 * (wgt * st * (xx - x)).sum() / s, y + 2 * (wgt * st * (yy - y)).sum() / s
        if math.hypot(nx_ - x, ny_ - y) < 1e-4:
            return nx_, ny_
        x, y = nx_, ny_
    return x, y


def measure(sci, wcs, scale, fwhm_arcsec, ra_t, dec_t, nsig=4.0):
    good = np.isfinite(sci) & (sci != 0)
    if good.mean() < 0.5:
        raise ValueError('cutout mostly empty')
    _, med, std = sigma_clipped_stats(sci[good], sigma=3)
    img = np.where(good, sci - med, 0.0)
    fwhm_pix = fwhm_arcsec / scale
    sig_pix = fwhm_pix / 2.355
    rap = fwhm_pix  # aperture radius in pixels
    if scale > COARSE_SCALE_ARCSEC:
        sig_pix, rap = max(sig_pix, 0.85), max(rap, 1.5)
    # empirical aperture noise from blank sky
    mask = binary_dilation(img > 2 * std, iterations=int(math.ceil(2 * fwhm_pix))) | ~good
    yy, xx = np.mgrid[-int(rap) - 1:int(rap) + 2, -int(rap) - 1:int(rap) + 2]
    disk = (xx ** 2 + yy ** 2) <= rap ** 2
    sums = []
    rng = np.random.default_rng([RNG_BASE_SEED, img.shape[0], img.shape[1], int(round(abs(ra_t) * 1e5)), int(round(abs(dec_t) * 1e5))])
    for _ in range(4000):
        cx, cy = rng.integers(int(rap) + 2, img.shape[1] - int(rap) - 2), rng.integers(int(rap) + 2, img.shape[0] - int(rap) - 2)
        sl = (slice(cy - int(rap) - 1, cy + int(rap) + 2), slice(cx - int(rap) - 1, cx + int(rap) + 2))
        if mask[sl][disk].any():
            continue
        sums.append(img[sl][disk].sum())
        if len(sums) >= 300:
            break
    if len(sums) < 50:
        raise ValueError(f'only {len(sums)} blank apertures')
    ap_noise = float(sigma_clipped_stats(np.array(sums), sigma=3)[2])
    tbl = DAOStarFinder(fwhm=fwhm_pix, threshold=nsig * std, sharpness_range=(0.2, 1.0),
                        roundness_range=(-0.6, 0.6), exclude_border=True)(img)
    xt, yt = wcs.world_to_pixel_values(ra_t, dec_t)
    pos = [] if tbl is None else [(float(r['x_centroid']), float(r['y_centroid'])) for r in tbl]
    out = []
    for i, (x, y) in enumerate(pos):
        c = windowed_centroid(img, x, y, sig_pix)
        if c is None or math.hypot(c[0] - x, c[1] - y) > fwhm_pix:
            continue
        cx, cy = c
        ix, iy = int(round(cx)), int(round(cy))
        sl = (slice(iy - int(rap) - 1, iy + int(rap) + 2), slice(ix - int(rap) - 1, ix + int(rap) + 2))
        if img[sl].shape != disk.shape:
            continue
        f = float(img[sl][disk].sum())
        snr = f / ap_noise
        if snr <= 3:
            continue
        sky = wcs.pixel_to_world_values(cx, cy)
        out.append(dict(ra=float(sky[0]), dec=float(sky[1]), snr=snr, sig_stat=fwhm_arcsec / (2.355 * snr),
                        is_target=False))
    return out, dict(img=img, wcs=wcs, sig_pix=sig_pix, fwhm_pix=fwhm_pix, rap=rap, disk=disk, ap_noise=ap_noise, fwhm_arcsec=fwhm_arcsec)


def find_peak(img, x, y, r_pix, sig_pix):
    sm = gaussian_filter(img, sig_pix)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = (xx - x) ** 2 + (yy - y) ** 2 <= r_pix ** 2
    if not m.any():
        return None
    k = np.argmax(np.where(m, sm, -np.inf))
    return float(xx.flat[k]), float(yy.flat[k])


def measure_at(ctx, ra, dec, search_arcsec=None):
    if search_arcsec is None:
        search_arcsec = SEARCH_ARCSEC if SEARCH_ARCSEC is not None else ctx['fwhm_arcsec']
    x, y = ctx['wcs'].world_to_pixel_values(ra, dec)
    x, y = float(x), float(y)
    r_pix = search_arcsec / (ctx['fwhm_arcsec'] / ctx['fwhm_pix'])
    pk = find_peak(ctx['img'], x, y, r_pix, ctx['sig_pix'])
    if pk is None:
        return None
    c = windowed_centroid(ctx['img'], pk[0], pk[1], ctx['sig_pix'])
    if c is None or math.hypot(c[0] - x, c[1] - y) > r_pix:
        return None
    rap, disk, img = ctx['rap'], ctx['disk'], ctx['img']
    ix, iy = int(round(c[0])), int(round(c[1]))
    sl = (slice(iy - int(rap) - 1, iy + int(rap) + 2), slice(ix - int(rap) - 1, ix + int(rap) + 2))
    if img[sl].shape != disk.shape:
        return None
    snr = float(img[sl][disk].sum()) / ctx['ap_noise']
    if snr <= 3:
        return None
    sky = ctx['wcs'].pixel_to_world_values(*c)
    return dict(ra=float(sky[0]), dec=float(sky[1]), snr=snr, sig_stat=ctx['fwhm_arcsec'] / (2.355 * snr), is_target=True,
                offset_from_expected_arcsec=math.hypot(c[0] - x, c[1] - y) * ctx['fwhm_arcsec'] / ctx['fwhm_pix'],
                search_arcsec=search_arcsec)


def tangent(s, ra0, dec0):
    return np.array([(s['ra'] - ra0) * math.cos(math.radians(dec0)) * 3600, (s['dec'] - dec0) * 3600])


def proper_motion(ra_t, dec_t, obs_a, obs_b, filt, size_arcsec=80.0, tol_arcsec=0.25, filt_b=None,
                  start_a=None, start_b=None, search_arcsec=None):
    # start_a / start_b: (ra, dec) to start the target search in each epoch (default: catalog position in A,
    # reference-transform prediction in B). Use positions from independent catalogs, not from this measurement.
    # filt_b: epoch-B filter when it differs (near-twin bands only, e.g. F356W -> F360M)
    fw = FWHM_ARCSEC[filt]
    fw_b = FWHM_ARCSEC[filt_b or filt]
    for size in (size_arcsec, size_arcsec / 2):  # shrink once if the cutout runs off the mosaic
        try:
            A = cutout(obs_a, ra_t, dec_t, size)
            B = cutout(obs_b, ra_t, dec_t, size)
            sa, ctx_a = measure(*A[:3], fw, ra_t, dec_t)
            sb, ctx_b = measure(*B[:3], fw_b, ra_t, dec_t)
            break
        except ValueError as e:
            if 'mostly empty' not in str(e) or size != size_arcsec:
                raise
    dt_yr = (B[3] - A[3]) / 365.25
    ta = measure_at(ctx_a, *(start_a or (ra_t, dec_t)), search_arcsec=search_arcsec)
    if ta is None:
        raise ValueError('target not measured in epoch A (SNR <= 3 or centroid did not converge)')
    fa = [s for s in sa if not s['is_target']]
    fb = [s for s in sb if not s['is_target']]
    pb = np.array([tangent(s, ra_t, dec_t) for s in fb])
    pairs = []  # (sA, sB, pA, pB)
    for s in fa:
        p = tangent(s, ra_t, dec_t)
        if np.hypot(*p) < 0.5:
            continue
        d = np.hypot(*(pb - p).T)
        k = int(np.argmin(d))
        if d[k] < tol_arcsec:
            pairs.append((s, fb[k], p, pb[k]))
    refs = [r for r in pairs if r[0]['snr'] >= 15 and r[1]['snr'] >= 15]
    val = [r for r in pairs if 5 <= min(r[0]['snr'], r[1]['snr']) < 15]
    if len(refs) < 8:
        raise ValueError(f'only {len(refs)} reference sources')
    P = np.array([r[2] for r in refs]); D = np.array([r[3] - r[2] for r in refs])
    S2 = np.array([r[0]['sig_stat'] ** 2 + r[1]['sig_stat'] ** 2 for r in refs])
    X = np.column_stack([np.ones(len(P)), P[:, 0], P[:, 1]])
    keep = np.ones(len(P), bool); sys2 = 0.0
    for _ in range(10):
        W = np.sqrt(S2 + 2 * sys2)
        Xw = X[keep] / W[keep, None]
        cx = np.linalg.lstsq(Xw, D[keep, 0] / W[keep], rcond=None)[0]
        cy = np.linalg.lstsq(Xw, D[keep, 1] / W[keep], rcond=None)[0]
        res = D - np.column_stack([X @ cx, X @ cy])
        dof = max(1, 2 * keep.sum() - 6)
        lo, hi = 0.0, SYS_CAP_ARCSEC ** 2  # per-epoch systematic floor, solved so chi2/dof = 1
        for _b in range(60):
            mid = (lo + hi) / 2
            chi2 = (res[keep] ** 2 / (S2[keep, None] + 2 * mid)).sum() / dof
            lo, hi = (mid, hi) if chi2 > 1 else (lo, mid)
        sys2 = hi
        new = np.hypot(*res.T) / np.sqrt(S2 + 2 * sys2) < 3.5
        if (new == keep).all():
            break
        keep = new
    W = np.sqrt(S2 + 2 * sys2)
    Xw = X[keep] / W[keep, None]
    cov = np.linalg.inv(Xw.T @ Xw)
    def predict(p):
        xv = np.array([1.0, p[0], p[1]])
        return np.array([xv @ cx, xv @ cy]), float(xv @ cov @ xv)
    # target in B: measured at the position predicted by the reference transform
    pt = tangent(ta, ra_t, dec_t)
    off, var_fit = predict(pt)
    q = pt + off
    ra_p = ra_t + q[0] / 3600 / math.cos(math.radians(dec_t)); dec_p = dec_t + q[1] / 3600
    tb = measure_at(ctx_b, *(start_b or (ra_p, dec_p)), search_arcsec=search_arcsec)
    if tb is None:
        raise ValueError('target not measured in epoch B at predicted position (SNR <= 3 or no convergence)')
    qt = tangent(tb, ra_t, dec_t)
    shift = (qt - pt) - off
    # validation: faint matched field sources not used in the fit
    chis, val_resid = [], []
    for sA, sB, p, qv in val:
        o, vf = predict(p)
        sg = math.sqrt(sA['sig_stat'] ** 2 + sB['sig_stat'] ** 2 + 2 * sys2 + vf)
        chis.extend(list((qv - p - o) / sg))
    for sA, sB, p, qv in pairs:  # every matched non-reference field source, for a precision estimate
        if sA['snr'] >= 15 and sB['snr'] >= 15:  # reference sources (same rule as refs above)
            continue
        o, _ = predict(p)
        d = (qv - p - o) * 1000
        val_resid.append([round(float(d[0]), 2), round(float(d[1]), 2), round(min(sA['snr'], sB['snr']), 1)])
    chis = np.array(chis)
    if len(chis) >= 40:
        faint_scale = float(1.4826 * np.median(np.abs(chis - np.median(chis))))
    else:
        faint_scale = float('nan')
    # fallback when too few faint validation sources: the largest scale measured on the
    # JADES-GS-z14-0 control fields (1.79, F444W), flagged in the output
    scale_source = 'measured' if faint_scale == faint_scale else 'fallback_control_1.79'
    scale = max(1.0, faint_scale) if faint_scale == faint_scale else 1.79
    sig = math.sqrt(ta['sig_stat'] ** 2 + tb['sig_stat'] ** 2 + 2 * sys2 + var_fit) * scale
    mu = shift * 1000 / dt_yr
    mu_err = sig * 1000 / dt_yr
    return dict(obs_a=obs_a, obs_b=obs_b, filt=filt, filt_b=filt_b or filt, dt_yr=round(dt_yr, 3), n_ref=int(keep.sum()), n_ref_all=len(refs),
                n_val=len(chis) // 2, faint_err_scale=round(faint_scale, 2), err_scale_used=scale, err_scale_source=scale_source, sys_floor_mas=round(math.sqrt(sys2) * 1000, 2), sys_floor_at_cap=bool(math.sqrt(sys2) > 0.99 * SYS_CAP_ARCSEC),
                snr_a=round(ta['snr'], 1), snr_b=round(tb['snr'], 1),
                mu_E_masyr=round(float(mu[0]), 2), mu_N_masyr=round(float(mu[1]), 2), err_axis_masyr=round(mu_err, 2),
                mu_tot_masyr=round(float(np.hypot(*mu)), 2), mu_tot_signif=round(float(np.hypot(*mu)) / mu_err, 2),
                ref_resid_rms_mas=round(float(np.sqrt((res[keep] ** 2).mean()) * 1000), 2),
                shift_E_mas=round(float(shift[0]) * 1000, 2), shift_N_mas=round(float(shift[1]) * 1000, 2), shift_err_mas=round(sig * 1000, 2),
                n_detections_within_0p7_of_target_A=int(sum(1 for x in sa if math.hypot(*tangent(x, ta['ra'], ta['dec'])) < 0.7)),
                target_offset_from_catalog_A_arcsec=round(ta['offset_from_expected_arcsec'], 3),
                target_offset_from_prediction_B_arcsec=round(tb['offset_from_expected_arcsec'], 3),
                search_arcsec_A=round(ta['search_arcsec'], 3), search_arcsec_B=round(tb['search_arcsec'], 3),
                mjd_a=round(A[3], 3), mjd_b=round(B[3], 3),
                target_A=[ta['ra'], ta['dec']], target_B=[tb['ra'], tb['dec']],
                frame_offset_at_target_mas=[round(float(off[0]) * 1000, 2), round(float(off[1]) * 1000, 2)],
                err_components_mas=dict(target_a=round(ta['sig_stat'] * 1000, 3), target_b=round(tb['sig_stat'] * 1000, 3),
                                        sys_floor_per_epoch=round(math.sqrt(sys2) * 1000, 3), fit=round(math.sqrt(var_fit) * 1000, 3),
                                        note='per axis, before the faint-source scale; total = scale * sqrt(a^2 + b^2 + 2 floor^2 + fit^2)'),
                matched_field_residuals_mas=val_resid, match_tol_arcsec=tol_arcsec)


if __name__ == '__main__':
    ra, dec, a, b, f = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
    print(json.dumps(proper_motion(ra, dec, a, b, f), indent=1))
