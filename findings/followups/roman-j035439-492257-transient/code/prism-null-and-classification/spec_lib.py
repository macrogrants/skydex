"""Task 8 shared helpers: combine prism rate images, rectify a trace, model spectra with the CRDS prism sensitivity."""
import os, glob, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
W = "work/transients2/spec"
C = 2.99792458e8

def load_stack(names, det=None, mask=True):
    """median of rate images taken at the identical pointing (3 per visit) -> (median image, per-pixel robust sigma of the median, n).
    With det: subtract the CRDS dark slope and divide by the CRDS F158 imaging flat of that detector (mask/calib_wfiNN.npz, built from
    roman_wfi_dark_0632/0636 and roman_wfi_flat_0507/1149); mask=True sets to NaN the pixels flagged in >= 2 of 3 imaging L2 dq arrays of
    the detector, with flat outside 0.6-1.5, or with dark slope > 0.3 DN/s."""
    a = np.array([np.load("%s/rate/%s_rate.npz" % (W, n))["rate"] for n in names], dtype=np.float32)
    med = np.nanmedian(a, axis=0)
    if len(a) >= 3:
        sd = 1.4826 * np.nanmedian(np.abs(a - med), axis=0) * 1.2533 / np.sqrt(len(a))      # error of a median
    else:
        sd = np.full(med.shape, np.nan, np.float32)
    med = med.astype(np.float64); sd = sd.astype(np.float64)
    if det is not None:
        c = np.load("%s/mask/calib_wfi%02d.npz" % (W, det)); fl = np.where(np.isfinite(c["flat"]) & (c["flat"] > 0.2), c["flat"], 1.0); dk = np.nan_to_num(c["dark"], nan=0.0)
        med = (med - dk) / fl; sd = sd / fl
        if mask: med[c["bad"]] = np.nan
    return med, sd, len(a)

_sens = {}
def sensitivity(det):
    """CRDS roman_wfi_prism_absflux_0001: wavelength grid (nm; 195 samples, 2.0 nm/sample at 751 nm to 9.3 nm/sample at 1796 nm) and
    sensitivity in (DN/s)/(W m-2 nm-1).  The grid is used here as the per-pixel wavelength sampling ALONG the trace; that reading is
    tested on stars (trace length and profile shape) in spec_t03_cal.py."""
    if det not in _sens:
        import asdf
        af = asdf.open("%s/crds/roman_wfi_prism_absflux_0001.asdf" % W); p = af["roman"]["products"]["WFI%02d" % det]
        _sens[det] = (np.asarray(p["wavelength"], float), np.asarray(p["sensitivity"], float))
    return _sens[det]

PIVOT = dict(f062=620.0, f087=869.0, f106=1060.0, f129=1293.0, f158=1577.0, f184=1842.0)   # nm, approximate pivots
def flam_from_bands(fnu_njy, wl_nm):
    """F_lambda (W m-2 nm-1) on wl_nm from broad-band f_nu (dict filt -> nJy): log-log interpolation in f_nu between band pivots"""
    f = sorted((PIVOT[k], v) for k, v in fnu_njy.items() if k in PIVOT and np.isfinite(v) and v > 0)
    lw = np.log([a for a, b in f]); lf = np.log([b for a, b in f])
    fnu = np.exp(np.interp(np.log(wl_nm), lw, lf)) * 1e-35                 # W m-2 Hz-1
    return fnu * C / (wl_nm * 1e-9) ** 2 * 1e-9

def band_fluxes(prog, exp_by_filt, det, x, y, r=1.5):
    """catalogue psf fluxes (nJy) of the source nearest to detector pixel (x,y) in imaging exposures at the same pointing"""
    out = {}
    for f, e in exp_by_filt.items():
        fn = "work/transients/cat/%s/%s_%s.parquet" % (prog, e, f)
        if not os.path.exists(fn): continue
        c = pd.read_parquet(fn, columns=["det", "x_psf", "y_psf", "psf_flux", "kron_flux"]); c = c[c.det == det]
        c = c[np.isfinite(c.x_psf) & np.isfinite(c.y_psf)]
        d = np.hypot(c.x_psf.values - x, c.y_psf.values - y)
        if len(d) and d.min() < r:
            k = int(d.argmin()); pf = float(c.psf_flux.values[k]); kf = float(c.kron_flux.values[k])
            out[f] = pf if np.isfinite(pf) and pf > 0 else kf; out[f + "_kron"] = kf
    return out

_rc = {}
def rectify(img, x0, y0, tm, half=20, sig=None):
    """rectified 2-D spectrum for a source whose DIRECT position is (x0,y0).
    tm = trace model dict: wavelength sample i (0 = 751 nm) lies at y = y0 + tm['y_blue'] - tm['pitch']*i, x = x0 + tm['dx0'] + tm['dx1']*(y - y0)
    Returns array [195, 2*half+1] (rows = wavelength samples, columns = cross-dispersion offset in px), linear interpolation in both axes."""
    from scipy.ndimage import map_coordinates
    i = np.arange(195); yc = y0 + tm["y_blue"] - tm["pitch"] * i; xc = x0 + tm["dx0"] + tm["dx1"] * (yc - y0)
    off = np.arange(-half, half + 1)
    Y = np.repeat(yc[:, None], len(off), 1); X = xc[:, None] + off[None]
    if _rc.get("img") is not img: _rc.update(img=img, z=np.nan_to_num(img, nan=0.0), b=(~np.isfinite(img)).astype(np.float32))      # the cache holds the array itself, so identity is exact
    out = map_coordinates(_rc["z"], [Y, X], order=1, mode="constant", cval=np.nan)
    bad = map_coordinates(_rc["b"], [Y, X], order=1, mode="constant", cval=1.0) > 0.01
    out[bad] = np.nan
    if sig is not None:
        s = map_coordinates(np.nan_to_num(sig, nan=1e3), [Y, X], order=1, mode="constant", cval=np.nan); return out, s
    return out

def sky_sub(r2, inner=7, outer=20):
    """per wavelength sample: subtract the median of the side bands inner<|offset|<=outer (both sides)"""
    half = r2.shape[1] // 2; off = np.arange(-half, half + 1); m = (np.abs(off) > inner) & (np.abs(off) <= outer)
    b = np.nanmedian(r2[:, m], axis=1); return r2 - b[:, None], b
