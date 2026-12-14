"""muse_kepflatpix shared per-frame library (RULES.md frozen estimator).

L2 range reads + L4 catalogue in memory only. Mask/plane/clip are the
muse_kepskyflat Amendment-K1 estimator, copied read-only in spirit:
K1 disc table, bbox union for AB<22, bright discs x1.5 for AB<19,
two-pass 5-sigma clip by default, 128-px block median plane.
Adds the per-pixel fractional residual f = (data*SB - plane_model)/a.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
sys.path.insert(0, "code/muse_kepflatpix")
import numpy as np, requests, pyarrow.parquet as pq
import l3io

SB = 1e15 / 206264.806 ** 2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"


def radius_arcsec(mag, bright=False):
    # K1 Kepler disc table (muse_kepskyflat Amendment K1)
    if not np.isfinite(mag):
        base = 0.4
    elif mag < 17:
        base = 8.0
    elif mag < 18:
        base = 5.0
    elif mag < 19:
        base = 3.0
    elif mag < 20:
        base = 2.0
    elif mag < 21:
        base = 1.2
    elif mag < 22:
        base = 0.8
    elif mag < 24:
        base = 0.5
    else:
        base = 0.4
    if bright and np.isfinite(mag) and mag < 19:
        base *= 1.5
    return base


def catalogue_mask(shape, cat, bright=False):
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask

    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)

    x = col("x_psf").astype(float)
    y = col("y_psf").astype(float)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    xmin = col("bbox_xmin").astype(float); xmax = col("bbox_xmax").astype(float)
    ymin = col("bbox_ymin").astype(float); ymax = col("bbox_ymax").astype(float)
    for i in range(len(x)):
        if (not np.isfinite(mag[i]) or mag[i] < 22) and np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(W, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i]), bright) / ARCSEC_PER_PIX
        x0 = max(0, int(np.floor(x[i] - rad))); x1 = min(W, int(np.ceil(x[i] + rad)) + 1)
        y0 = max(0, int(np.floor(y[i] - rad))); y1 = min(H, int(np.ceil(y[i] + rad)) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        dx = np.arange(x0, x1, dtype=np.float32) - np.float32(x[i])
        dy = np.arange(y0, y1, dtype=np.float32) - np.float32(y[i])
        mask[y0:y1, x0:x1] |= (dy[:, None] ** 2 + dx[None, :] ** 2) <= np.float32(rad * rad)
    return mask


def clipped(data, usable0, passes=2, sigma=5.0):
    usable = usable0.copy()
    for _ in range(passes):
        if int(usable.sum()) == 0:
            break
        vals = data[usable]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = usable & (data >= med - sigma * sig) & (data <= med + sigma * sig)
        if int(new.sum()) == int(usable.sum()):
            usable = new
            break
        usable = new
    return usable


def block_grid(data, usable, block=128, min_px=1000, min_frac=0.20):
    H, W = data.shape
    ey = list(range(0, H, block)) + [H]
    ex = list(range(0, W, block)) + [W]
    G = np.full((len(ey) - 1, len(ex) - 1), np.nan)
    C = np.zeros_like(G, dtype=int)
    for iy in range(len(ey) - 1):
        for ix in range(len(ex) - 1):
            ys, ye, xs, xe = ey[iy], ey[iy + 1], ex[ix], ex[ix + 1]
            u = usable[ys:ye, xs:xe]
            cnt = int(u.sum())
            C[iy, ix] = cnt
            if cnt >= min_px and cnt >= min_frac * u.size:
                G[iy, ix] = float(np.median(data[ys:ye, xs:xe][u]))
    return G, C, ey, ex


def plane_from_grid(G, ey=None, ex=None):
    ys, xs = np.where(np.isfinite(G))
    vals = G[ys, xs]
    if len(vals) < 50:
        return (np.nan, np.nan, np.nan, 0)
    if ey is None:  # kepskyflat 128-px convention (block index centres)
        u = (xs * 128.0 + 64.0 - 2043.5) / 2043.5
        v = (ys * 128.0 + 64.0 - 2043.5) / 2043.5
    else:
        cy = 0.5 * (G.shape[0] * (ey[1] - ey[0]) - 1) if False else None
        # generic: block centres in pixel coords, detector centre from edges
        H = ey[-1]; W = ex[-1]
        xc = 0.5 * (np.asarray(ex[:-1]) + np.asarray(ex[1:]) - 1)
        yc = 0.5 * (np.asarray(ey[:-1]) + np.asarray(ey[1:]) - 1)
        u = (xc[xs] - (W - 1) / 2.0) / ((W - 1) / 2.0)
        v = (yc[ys] - (H - 1) / 2.0) / ((H - 1) / 2.0)
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2]), len(vals)


def fractional(data, plane):
    a, bx, by = plane[0], plane[1], plane[2]
    H, W = data.shape
    u = (np.arange(W, dtype=np.float64) - (W - 1) / 2.0) / ((W - 1) / 2.0)
    v = (np.arange(H, dtype=np.float64) - (H - 1) / 2.0) / ((H - 1) / 2.0)
    model = a + bx * u[None, :] + by * v[:, None]
    f = (data.astype(np.float64) * SB - model) / a
    return f.astype(np.float32)


def fetch_frame(exp, det, prog=1087, filt="F146"):
    fl = filt.lower()
    key = f"roman/public/{prog}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    meta = l3io.meta_bits(hdr[0])
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    ckey = f"roman/public/{prog}/L4/{exp}_{det}_{fl}_cat.parquet"
    resp = _s.get(BUCKET + ckey, timeout=180)
    resp.raise_for_status()
    cat = pq.read_table(io.BytesIO(resp.content))
    return data, dq, dq2, cat, meta


def measure_frame(exp, det, prog=1087, filt="F146", clip_passes=2, clip_sigma=5.0,
                  plane_block=128, want_bright=True):
    """One detector-exposure: returns dict with f (float32), usable,
    usable_b (or None), block grid G (SB units), counts C, plane, frac0,
    nblocks, conv, shape. Plane from primary-mask block medians."""
    data, dq, dq2, cat, meta = fetch_frame(exp, det, prog, filt)
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask(data.shape, cat, bright=False)
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    usable = clipped(data, usable0, passes=clip_passes, sigma=clip_sigma)
    Gcal, C, ey, ex = block_grid(data.astype(np.float64), usable, block=plane_block)
    G = Gcal * SB
    if plane_block == 128:
        plane = plane_from_grid(G)  # kepskyflat convention
    else:
        plane = plane_from_grid(G, ey, ex)
    f = fractional(data, plane)
    usable_b = None
    if want_bright:
        del cat
        # bright mask needs the catalogue again: refetch is avoided by
        # rebuilding from a fresh fetch only when requested here.
        # (measure_frame fetches cat once; see note below)
        usable_b = None
    conv = float(meta.get("conversion_megajanskys", np.nan))
    return dict(f=f, usable=usable, usable_b=usable_b, G=G, C=C, plane=plane,
                frac0=frac0, nblocks=int(plane[3]), conv=conv, shape=data.shape,
                ncat=int(cat.num_rows) if cat is not None else 0)


def measure_frame_full(exp, det, prog=1087, filt="F146"):
    """Primary + bright usable masks from ONE catalogue fetch."""
    data, dq, dq2, cat, meta = fetch_frame(exp, det, prog, filt)
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    cmask = catalogue_mask(data.shape, cat, bright=False)
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    usable = clipped(data, usable0, passes=2, sigma=5.0)
    Gcal, C, ey, ex = block_grid(data.astype(np.float64), usable, block=128)
    G = Gcal * SB
    plane = plane_from_grid(G)
    f = fractional(data, plane)
    cmask_b = catalogue_mask(data.shape, cat, bright=True)
    usable_b = clipped(data, base & (~cmask_b), passes=2, sigma=5.0)
    conv = float(meta.get("conversion_megajanskys", np.nan))
    return dict(f=f, usable=usable, usable_b=usable_b, G=G, C=C, plane=plane,
                frac0=frac0, nblocks=int(plane[3]), conv=conv, shape=data.shape,
                ncat=int(cat.num_rows))


def highpass(mean_map, valid, block=128, min_valid=8000):
    """Subtract own block medians. Returns (H, valid_hp)."""
    Hh, Ww = mean_map.shape
    ey = list(range(0, Hh, block)) + [Hh]
    ex = list(range(0, Ww, block)) + [Ww]
    H = np.full(mean_map.shape, np.nan, dtype=np.float32)
    vhp = np.zeros(mean_map.shape, dtype=bool)
    for iy in range(len(ey) - 1):
        for ix in range(len(ex) - 1):
            ys, ye, xs, xe = ey[iy], ey[iy + 1], ex[ix], ex[ix + 1]
            v = valid[ys:ye, xs:xe]
            if int(v.sum()) >= min_valid:
                vals = mean_map[ys:ye, xs:xe][v]
                med = float(np.median(vals))
                H[ys:ye, xs:xe] = (mean_map[ys:ye, xs:xe] - med).astype(np.float32)
                vhp[ys:ye, xs:xe] = v
    return H, vhp


def pearson(a, b):
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    m = np.isfinite(a) & np.isfinite(b)
    if int(m.sum()) < 10:
        return np.nan
    x = a[m] - a[m].mean(); y = b[m] - b[m].mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d > 0 else np.nan


def clip_bounds(H, valid, nsig=5.0):
    vals = H[valid & np.isfinite(H)].astype(np.float64)
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    s = 1.4826 * mad
    return med - nsig * s, med + nsig * s, med, s


def apply_clip(H, lo, hi):
    return np.clip(H, lo, hi)
