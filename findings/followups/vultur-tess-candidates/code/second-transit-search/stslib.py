"""Second-transit search library: load TESS light curves, detrend, box matched filter,
window function / period exclusion.  Public MAST products only."""
import numpy as np, re, os
from astropy.io import fits
from scipy.ndimage import median_filter

def load_lc(path, variant=None):
    """Return dict(time[BTJD], flux[normalised raw], author, sector, cadence_d, fluxcol)."""
    with fits.open(path) as h:
        d = h[1].data; hd0 = h[0].header; cols = [c.upper() for c in d.columns.names]
        name = os.path.basename(path)
        if "hlsp_qlp" in name:
            if variant == "DET":
                author = "QLP-DET"; fcol = "KSPSAP_FLUX" if "KSPSAP_FLUX" in cols else "DET_FLUX"
            else:
                author = "QLP-SAP"; fcol = "SAP_FLUX"
            t = d["TIME"]; f = d[fcol]; q = d["QUALITY"]
        elif "hlsp_tglc" in name:
            author = "TGLC"; fcol = "aperture_flux"; t = d["time"]; f = d[fcol]
            q = (d["TESS_flags"] != 0) | (d["TGLC_flags"] != 0)
        elif "hlsp_tess-spoc" in name:
            author = "TESS-SPOC"; fcol = "PDCSAP_FLUX"; t = d["TIME"]; f = d[fcol]; q = d["QUALITY"]
        elif "tesscut" in name:
            author = "TESSCUT"; fcol = "FLUX"; t = d["TIME"]; f = d["FLUX"]; q = d["QUALITY"]
        else:
            author = "SPOC"; fcol = "PDCSAP_FLUX"; t = d["TIME"]; f = d[fcol]; q = d["QUALITY"]
        t = np.array(t, float); f = np.array(f, float); q = np.array(q) != 0
        sector = hd0.get("SECTOR")
        if sector is None:
            m = re.search(r"s0*(\d+)", name); sector = int(m.group(1)) if m else -1
    ok = np.isfinite(t) & np.isfinite(f) & (~q) & (f > 0)
    t = t[ok]; f = f[ok]
    if len(t) < 50: return None
    o = np.argsort(t); t = t[o]; f = f[o]
    cad = np.median(np.diff(t))
    return dict(time=t, flux=f / np.median(f), author=author, sector=int(sector), cad=cad, fluxcol=fcol, path=path)

def segments(t, gap=0.5):
    b = np.where(np.diff(t) > gap)[0] + 1
    return np.split(np.arange(len(t)), b)

def detrend(t, f, win_d, cad):
    """Running-median detrend per continuous segment; sigma-clip upward outliers only."""
    out = np.full_like(f, np.nan)
    k = max(5, int(round(win_d / cad)) | 1)
    for s in segments(t):
        if len(s) < k // 2 + 3: continue
        tr = median_filter(f[s], size=min(k, (len(s) // 2) * 2 + 1), mode="nearest")
        out[s] = f[s] / tr
    r = out - 1; sig = 1.4826 * np.nanmedian(np.abs(r - np.nanmedian(r)))
    out[r > 5 * sig] = np.nan
    return out

def box_scan(t, y, dur_d, cad, step_frac=0.125, edge_d=None, minfrac=0.6):
    """Mean depth in a box of width dur at trial centres; returns tc, depth, n_in, valid.
    valid: enough in-box points, enough local baseline on both sides, and not near a segment edge."""
    g = np.isfinite(y); t = t[g]; y = y[g]
    if len(t) < 30: return None
    tc = np.arange(t[0], t[-1], dur_d * step_frac)
    cs = np.concatenate([[0], np.cumsum(1 - y)])
    lo = np.searchsorted(t, tc - dur_d / 2); hi = np.searchsorted(t, tc + dur_d / 2)
    n = hi - lo
    depth = np.where(n > 0, (cs[hi] - cs[lo]) / np.maximum(n, 1), np.nan)
    nexp = dur_d / cad
    # baseline points available within 1.5 dur either side
    l2 = np.searchsorted(t, tc - 2.0 * dur_d); h2 = np.searchsorted(t, tc + 2.0 * dur_d)
    nl = lo - l2; nr = h2 - hi
    edge = max(dur_d, 0.2) if edge_d is None else edge_d
    seg_edges = []
    for s in segments(t): seg_edges += [t[s[0]], t[s[-1]]]
    seg_edges = np.array(seg_edges)
    dist = np.min(np.abs(tc[:, None] - seg_edges[None, :]), axis=1)
    valid = (n >= minfrac * nexp) & (nl >= 0.5 * 1.5 * nexp) & (nr >= 0.5 * 1.5 * nexp) & (dist >= edge)
    return dict(tc=tc, depth=depth, n=n, valid=valid, dist_edge=dist)

def robust_sigma(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan

def peaks(tc, snr, depth, thr, sep):
    """Greedy local maxima of snr above thr, separated by >= sep."""
    idx = np.where(np.isfinite(snr) & (snr >= thr))[0]
    idx = idx[np.argsort(-snr[idx])]
    keep = []
    for i in idx:
        if all(abs(tc[i] - tc[j]) > sep for j in keep): keep.append(i)
    return sorted(keep)
