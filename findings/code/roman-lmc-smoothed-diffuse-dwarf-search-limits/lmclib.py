import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Shared library for muse_lmcsmooth. Provenance:
# - tile format / WCS reconstruction: code/muse_snr/02_build_maps.py + 03_search.py
# - background/detect/dedup logic: code/muse_smoothpfsc/sd_lib.py
#   (background, detect, dedup, ring_means, conn_radius), bin scale adapted
#   from 0.55 to 1.099 arcsec as frozen in work/muse_lmcsmooth/RULES.md.
# - catalogue: work/muse_lmcclusters/sample.parquet (read-only).
import warnings
warnings.simplefilter("ignore")
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

BIN_AS = 20 * 0.05495286556586298  # 1.099 arcsec (muse_snr 03_search.py)
PS = 0.05495286556586298
SB_FACTOR = 1.0 / PS ** 2  # nJy/native-pix -> nJy/arcsec2
SIGMAS = (1.5, 3.0, 6.0)
TH = [4, 5, 6, 7, 8, 10]
RA0, DEC0 = 80.5, -69.5
COSD = float(np.cos(np.deg2rad(DEC0)))

def loadgate():
    return float(open("/proc/loadavg").read().split()[0])

def make_wcs(d):
    from astropy.wcs import WCS
    w = WCS(naxis=2)
    w.wcs.cd = d["wcs_cd"]; w.wcs.crpix = d["wcs_crpix"]; w.wcs.crval = d["wcs_crval"]
    w.wcs.ctype = ["TAN", "TAN"]
    return w

def bin_world(w):
    yy, xx = np.mgrid[0:250, 0:250]
    ra, dec = w.pixel_to_world_values(xx * 20 + 10, yy * 20 + 10)
    return ra, dec

def tangent(ra, dec):
    return (np.asarray(ra, float) - RA0) * COSD * 3600.0, (np.asarray(dec, float) - DEC0) * 3600.0

def untangent(xi, eta):
    return RA0 + np.asarray(xi, float) / (COSD * 3600.0), DEC0 + np.asarray(eta, float) / 3600.0

_cat = None
def catalogue():
    """Read-only sample.parquet: xi,eta,mag for epoch-0 cut sources."""
    global _cat
    if _cat is None:
        import pandas as pd
        df = pd.read_parquet("work/muse_lmcclusters/sample.parquet", columns=["xi", "eta", "mag"])
        ra, dec = untangent(df.xi.values, df.eta.values)
        _cat = dict(xi=df.xi.values.astype(float), eta=df.eta.values.astype(float),
                    mag=df.mag.values.astype(float), ra=ra.astype(float), dec=dec.astype(float))
        _cat["tree"] = cKDTree(np.c_[_cat["xi"], _cat["eta"]])
    return _cat

def a4_radius(m):
    return np.select([m < 17, m < 18, m < 19, m < 20, m < 21, m < 22, m < 24],
                     [20.0, 12.0, 8.0, 5.0, 3.0, 2.0, 1.2], default=0.8)

def effective_radius(m):
    """Frozen adapted radius incl. +1 bin: mag<17:4.4, <18:4.1, <19:3.1, <20:2.35."""
    return np.minimum(0.25 * a4_radius(np.asarray(m, float)), 3.3) + BIN_AS

def catalogue_mask(w, ra_bin, dec_bin):
    cat = catalogue()
    xi_b, eta_b = tangent(ra_bin, dec_bin)
    cents = np.c_[xi_b.ravel(), eta_b.ravel()]
    tree = cKDTree(cents)
    clo, chi = float(xi_b.min()) - 10, float(xi_b.max()) + 10
    elo, ehi = float(eta_b.min()) - 10, float(eta_b.max()) + 10
    m = (cat["mag"] < 20.0) & (cat["xi"] >= clo) & (cat["xi"] <= chi) & (cat["eta"] >= elo) & (cat["eta"] <= ehi)
    idx = np.where(m)[0]
    mask = np.zeros(250 * 250, dtype=bool)
    n_used = 0
    for lo, hi in [(0, 17), (17, 18), (18, 19), (19, 20)]:
        sel = idx[(cat["mag"][idx] >= lo) & (cat["mag"][idx] < hi)]
        if sel.size == 0:
            continue
        r = float(effective_radius(np.array([lo + 0.01]))[0]) if lo < 19 else float(effective_radius(np.array([19.5]))[0])
        # exact per-group radius: use group lower-edge mag for <17/<18/<19, 19.5 for 19-20
        if lo == 0: r = float(effective_radius(np.array([16.0]))[0])
        elif lo == 17: r = float(effective_radius(np.array([17.5]))[0])
        elif lo == 18: r = float(effective_radius(np.array([18.5]))[0])
        balls = tree.query_ball_point(np.c_[cat["xi"][sel], cat["eta"][sel]], r)
        for b in balls:
            if b:
                mask[np.asarray(b, dtype=int)] = True
        n_used += int(sel.size)
    return mask.reshape(250, 250), n_used

def background(sb, w):
    usable = np.isfinite(sb) & (w >= 0.3)
    sbn = np.where(usable, sb, np.nan)
    gmed = float(np.nanmedian(sbn)) if usable.any() else 0.0
    core = sbn[:248, :248].reshape(62, 4, 62, 4)
    blk = np.nanmedian(core, axis=(1, 3))
    blk = np.where(np.isfinite(blk), blk, gmed)
    blk = ndimage.median_filter(blk, size=15, mode="nearest")
    yy = (np.arange(250) - 1.5) / 4.0
    Y, X = np.meshgrid(yy, yy, indexing="ij")
    bg = ndimage.map_coordinates(blk, [Y, X], order=1, mode="nearest")
    resid = np.where(usable, sb - bg, 0.0).astype(np.float32)
    resid_nan = np.where(usable, sb - bg, np.nan).astype(np.float32)
    return bg.astype(np.float32), resid, resid_nan

def detect(resid, w):
    kernels = {}
    peaks = []
    edge = np.zeros_like(w, bool); edge[:15, :] = edge[-15:, :] = True; edge[:, :15] = edge[:, -15:] = True
    for sig in SIGMAS:
        sp = sig / BIN_AS
        den = ndimage.gaussian_filter(w, sp, mode="constant")
        num = ndimage.gaussian_filter(resid * w, sp, mode="constant")
        sm = np.where(den > 0.05, num / np.maximum(den, 1e-12), 0.0)
        sel = (w >= 0.5) & (~edge)
        vals = sm[sel]
        med = np.median(vals); mad = np.median(np.abs(vals - med))
        sig_sn = 1.4826 * mad if mad > 0 else np.nan
        sn = sm / sig_sn if sig_sn and np.isfinite(sig_sn) else np.zeros_like(sm)
        fp = int(np.ceil(2 * sp)); fp += (fp % 2 == 0)
        mx = ndimage.maximum_filter(sn, size=fp, mode="nearest")
        ys, xs = np.where((sn >= mx) & (sn >= 4.0))
        for yv, xv in zip(ys, xs):
            peaks.append(dict(sigma=sig, x=float(xv), y=float(yv), sn=float(sn[yv, xv])))
        kernels[sig] = dict(sn=sn.astype(np.float32), sm=sm.astype(np.float32),
                            sigma_sn=float(sig_sn), den=den.astype(np.float32))
    return kernels, peaks

def dedup(peaks, thresh):
    cand = sorted([p for p in peaks if p["sn"] >= thresh], key=lambda p: -p["sn"])
    kept = []
    r2 = (10.0 / BIN_AS) ** 2
    for p in cand:
        if all((p["x"] - q["x"]) ** 2 + (p["y"] - q["y"]) ** 2 > r2 for q in kept):
            kept.append(p)
    return kept

def load_tile(path):
    d = np.load(path, allow_pickle=True)
    meta = dict(cell=str(d["cell"]), visit=str(d["visit"]), key=str(d["key"]),
                n_asn_members=int(d["n_asn_members"]), exptime=float(d["exptime"]),
                tfirst=str(d["tfirst"]), ra_c=float(d["ra_c"]), dec_c=float(d["dec_c"]),
                valid_frac_native=float(d["valid_frac_native"]), valid_frac_binned=float(d["valid_frac_binned"]))
    return d, meta

def build_tile(path):
    """Returns dict with sb, w, resid, resid_nan, bg, catmask, valid, wcs, meta, kernels, peaks."""
    d, meta = load_tile(path)
    data = np.array(d["data"], dtype=np.float64)
    valid = np.array(d["valid"], dtype=bool)
    wcs = make_wcs(d)
    ra_b, dec_b = bin_world(wcs)
    catmask, nsrc = catalogue_mask(wcs, ra_b, dec_b)
    usable = valid & (~catmask) & np.isfinite(data)
    sb = np.where(usable, data * SB_FACTOR, np.nan).astype(np.float32)
    w = usable.astype(np.float32)
    bg, resid, resid_nan = background(sb, w)
    return dict(meta=meta, data=data, valid=valid, catmask=catmask, nsrc_cat=int(nsrc),
                sb=sb, w=w, bg=bg, resid=resid, resid_nan=resid_nan, wcs=wcs,
                ra_bin=ra_b, dec_bin=dec_b)

def ring_means_window(resid_nan, x, y):
    xi, yi = int(round(x)), int(round(y))
    h = int(np.ceil(24 / BIN_AS)) + 1
    y0, y1 = max(0, yi - h), min(250, yi + h + 1)
    x0, x1 = max(0, xi - h), min(250, xi + h + 1)
    sub = resid_nan[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    r = np.hypot(xx - x, yy - y) * BIN_AS
    out = {}
    for name, lo, hi in (("r0_3", 0, 3), ("r3_6", 3, 6), ("r6_12", 6, 12), ("r12_24", 12, 24), ("r0_165", 0, 1.65)):
        m = (r >= lo) & (r < hi) & np.isfinite(sub)
        out[name] = float(np.mean(sub[m])) if m.sum() > 3 else np.nan
        out[name + "_n"] = int(m.sum())
    m12 = r < 12
    out["usable_frac12"] = float(np.isfinite(sub[m12]).mean()) if m12.sum() else np.nan
    return out

def near_sources(ra, dec, rad_as=30.0):
    cat = catalogue()
    xi, eta = tangent(np.array([ra]), np.array([dec]))
    idx = cat["tree"].query_ball_point(np.c_[xi, eta], rad_as)[0]
    out = []
    for j in idx:
        sep = float(np.hypot(cat["xi"][j] - xi[0], cat["eta"][j] - eta[0]))
        out.append((sep, float(cat["mag"][j]), float(cat["ra"][j]), float(cat["dec"][j])))
    out.sort()
    return out

def sector_gradient(resid_nan, x, y, src_ra, src_dec, wcs):
    """Mean residual in 3-6 arcsec sector toward source vs opposite."""
    sx, sy = wcs.world_to_pixel_values(src_ra, src_dec)
    sxb, syb = float(sx) / 20.0, float(sy) / 20.0
    sang = float(np.arctan2(syb - y, sxb - x))
    h = int(np.ceil(6 / BIN_AS)) + 1
    xi, yi = int(round(x)), int(round(y))
    y0, y1 = max(0, yi - h), min(250, yi + h + 1)
    x0, x1 = max(0, xi - h), min(250, xi + h + 1)
    sub = resid_nan[y0:y1, x0:x1]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    r = np.hypot(xx - x, yy - y) * BIN_AS
    ang = np.arctan2(yy - y, xx - x)
    ann = (r >= 3) & (r < 6) & np.isfinite(sub)
    if ann.sum() < 10:
        return np.nan, np.nan
    dang = np.abs((ang - sang + np.pi) % (2 * np.pi) - np.pi)
    mt = ann & (dang < np.pi / 4)
    mo = ann & (np.abs(dang - np.pi) < np.pi / 4)
    gt = float(np.mean(sub[mt])) if mt.sum() > 3 else np.nan
    go = float(np.mean(sub[mo])) if mo.sum() > 3 else np.nan
    return gt, go
