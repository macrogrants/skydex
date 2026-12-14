"""muse_1043flatpix shared per-frame library (frozen RULES.md).

Planes refitted from the stored muse_1043skyflat block grids
(G primary, Gb bright) by the identical plane_from_grid OLS.
Masks: difference-array union of catalogue bboxes pad2 (primary);
bright adds mag-discs (muse_1043skyflat radius table, x2 for mag<19).
Fractional residual f = (data*SB - plane)/a per variant.
Range reads only; nothing retained."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
sys.path.insert(0, "code/muse_1043flatpix")
import numpy as np, requests, pyarrow.parquet as pq
import l3io

SB = 1e15 / 206264.806 ** 2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
GRIDS = "work/muse_1043skyflat/grids"  # relative to project root (callers chdir there)
PROG = 1043


def plane_from_grid(G):
    """Verbatim copy of muse_1043skyflat 02_measure.plane_from_grid."""
    ys, xs = np.where(np.isfinite(G))
    vals = G[ys, xs]
    if len(vals) < 50:
        return (np.nan, np.nan, np.nan, 0)
    u = (xs * 128.0 + 64.0 - 2043.5) / 2043.5
    v = (ys * 128.0 + 64.0 - 2043.5) / 2043.5
    A = np.column_stack([np.ones_like(u), u, v])
    coef, *_ = np.linalg.lstsq(A, vals, rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2]), len(vals)


def fetch_cat(ckey):
    """Parallel ranged fetch of the whole L4 catalogue (network only)."""
    try:
        sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
        return pq.read_table(io.BytesIO(l3io._par(ckey, 0, sz - 1)))
    except Exception:
        resp = _s.get(BUCKET + ckey, timeout=300)
        resp.raise_for_status()
        return pq.read_table(io.BytesIO(resp.content))


def _diff_mask(shape, x0, x1, y0, y1):
    """Union mask of rectangles [y0,y1) x [x0,x1) via difference array."""
    H, W = shape
    keep = (x1 > x0) & (y1 > y0)
    x0, x1, y0, y1 = x0[keep], x1[keep], y0[keep], y1[keep]
    d = np.zeros((H + 1, W + 1), dtype=np.int32)
    np.add.at(d, (y0, x0), 1)
    np.add.at(d, (y1, x0), -1)
    np.add.at(d, (y0, x1), -1)
    np.add.at(d, (y1, x1), 1)
    m = np.cumsum(np.cumsum(d, axis=0), axis=1)[:H, :W]
    return m > 0


def _cat_cols(cat):
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    return {n: col(n).astype(float) for n in ("bbox_xmin", "bbox_xmax", "bbox_ymin", "bbox_ymax")}, mag, col


def bbox_mask_diff(shape, cat):
    """All bboxes pad2 via difference array (primary mask geometry)."""
    H, W = shape
    cols, mag, _ = _cat_cols(cat)
    fin = (np.isfinite(cols["bbox_xmin"]) & np.isfinite(cols["bbox_xmax"]) &
           np.isfinite(cols["bbox_ymin"]) & np.isfinite(cols["bbox_ymax"]))
    xmin, xmax = cols["bbox_xmin"][fin], cols["bbox_xmax"][fin]
    ymin, ymax = cols["bbox_ymin"][fin], cols["bbox_ymax"][fin]
    x0 = np.clip(xmin.astype(int) - 2, 0, None)
    x1 = np.clip(np.minimum(xmax.astype(int) + 3, W), None, None)
    y0 = np.clip(ymin.astype(int) - 2, 0, None)
    y1 = np.clip(np.minimum(ymax.astype(int) + 3, H), None, None)
    return _diff_mask(shape, x0, x1, y0, y1)


def bbox_mask_stamp(shape, cat):
    """Reference stamp loop (pilot equivalence proof only)."""
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    cols, mag, _ = _cat_cols(cat)
    xmin, xmax = cols["bbox_xmin"], cols["bbox_xmax"]
    ymin, ymax = cols["bbox_ymin"], cols["bbox_ymax"]
    for i in range(len(xmin)):
        if np.isfinite(xmin[i]) and np.isfinite(xmax[i]) and np.isfinite(ymin[i]) and np.isfinite(ymax[i]):
            x0 = max(0, int(xmin[i]) - 2); x1 = min(W, int(xmax[i]) + 3)
            y0 = max(0, int(ymin[i]) - 2); y1 = min(H, int(ymax[i]) + 3)
            if x1 > x0 and y1 > y0:
                mask[y0:y1, x0:x1] = True
    return mask


def radius_arcsec(mag):
    if not np.isfinite(mag):
        base = 0.8
    elif mag < 17:
        base = 20.0
    elif mag < 18:
        base = 12.0
    elif mag < 19:
        base = 8.0
    elif mag < 20:
        base = 5.0
    elif mag < 21:
        base = 3.0
    elif mag < 22:
        base = 2.0
    elif mag < 24:
        base = 1.2
    else:
        base = 0.8
    return base


_DISCS = {}


def disc_template(rad_px):
    r = int(np.ceil(rad_px))
    if r not in _DISCS:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        _DISCS[r] = (xx ** 2 + yy ** 2) <= rad_px ** 2
    return _DISCS[r], r


def bright_mask(shape, cat, primary):
    """Primary UNION mag<19 discs x2 (muse_1043skyflat bright variant)."""
    H, W = shape
    cols, mag, col = _cat_cols(cat)
    x = col("x_psf").astype(float)
    y = col("y_psf").astype(float)
    mask = primary.copy()
    sel = np.where(np.isfinite(x) & np.isfinite(y) & np.isfinite(mag) & (mag < 19))[0]
    for i in sel:
        # Amendment B1: undoubled radii, identical to the mask used to
        # build the stored Gb grids (muse_1043skyflat code passes
        # bright=False for the disc radius); see RULES.md.
        rad = radius_arcsec(float(mag[i])) / ARCSEC_PER_PIX
        tmpl, r = disc_template(rad)
        cx, cy = int(round(x[i])), int(round(y[i]))
        y0, y1 = cy - r, cy + r + 1
        x0, x1 = cx - r, cx + r + 1
        sy0, sx0 = 0, 0
        sy1, sx1 = tmpl.shape
        if y0 < 0:
            sy0 = -y0; y0 = 0
        if x0 < 0:
            sx0 = -x0; x0 = 0
        if y1 > H:
            sy1 -= (y1 - H); y1 = H
        if x1 > W:
            sx1 -= (x1 - W); x1 = W
        if y1 > y0 and x1 > x0:
            mask[y0:y1, x0:x1] |= tmpl[sy0:sy1, sx0:sx1]
    return mask


def f_clip(f, usable, passes=2, sigma=5.0):
    """Symmetric robust clipping passes on f over usable pixels."""
    out = usable.copy()
    for _ in range(passes):
        if int(out.sum()) == 0:
            break
        vals = f[out]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = out & (f >= med - sigma * sig) & (f <= med + sigma * sig)
        if int(new.sum()) == int(out.sum()):
            out = new
            break
        out = new
    return out


def _frac_map(data, a, bx, by):
    H, W = data.shape
    xs = (np.arange(W, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    ys = (np.arange(H, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    f = data * np.float32(SB)
    plane = (np.float32(a) + np.float32(bx) * xs[None, :] + np.float32(by) * ys[:, None]).astype(np.float32)
    f -= plane
    del plane
    f /= np.float32(a)
    return f


def fetch_frame(exp, det, filt):
    fl = filt.lower()
    key = f"roman/public/{PROG}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    ckey = f"roman/public/{PROG}/L4/{exp}_{det}_{fl}_cat.parquet"
    cat = fetch_cat(ckey)
    return data, dq, dq2, cat


def frame_f(exp, det, filt, plant=None):
    """One detector-exposure -> (fP, fB, usableP, usableB, info) or raise.
    Plant (planted rerun only) is added to both f maps before clipping
    (identical masks/clipping path otherwise)."""
    fl = filt.lower()
    data, dq, dq2, cat = fetch_frame(exp, det, filt)
    ncat = int(cat.num_rows)
    gz = f"{GRIDS}/{exp}_{det}_{fl}.npz"
    g = np.load(gz)
    a, bx, by, nb = plane_from_grid(g["G"].astype(np.float64))
    ab, bxb, byb, nbb = plane_from_grid(g["Gb"].astype(np.float64))
    if not (np.isfinite(a) and a > 0 and np.isfinite(ab) and ab > 0):
        raise ValueError(f"bad plane a={a} ab={ab} for {exp} {det} {fl}")
    cmask = bbox_mask_diff(data.shape, cat)
    cmask_b = bright_mask(data.shape, cat, cmask)
    del cat
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    fP = _frac_map(data, a, bx, by)
    fB = _frac_map(data, ab, bxb, byb)
    del data, dq, dq2
    if plant is not None:
        fP = fP + plant.astype(np.float32)
        fB = fB + plant.astype(np.float32)
    usableP = f_clip(fP, usable0)
    usableB = f_clip(fB, base & (~cmask_b))
    info = dict(ncat=ncat, frac_usable0=frac0,
                fracP=float(usableP.sum()) / fP.size,
                fracB=float(usableB.sum()) / fB.size,
                nblocks=nb, nblocks_bright=nbb, plane_a=a, plane_bx=bx, plane_by=by,
                plane_ab=ab, plane_bxb=bxb, plane_byb=byb)
    return fP, fB, usableP, usableB, info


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
