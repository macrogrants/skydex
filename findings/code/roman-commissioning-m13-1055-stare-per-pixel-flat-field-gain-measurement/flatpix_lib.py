"""muse_m13flatpix shared library: per-frame fractional maps, masking, high-pass.

Per frozen RULES.md (2026-12-14): SB convention and plane_from_grid copied
from muse_m13skyflat (their 02_measure.py / muse_skyflat M1); catalogue
masks are muse_m13skyflat Amendment A1 verbatim (bbox+1px all sources plus
1.0-arcsec discs for AB<19 primary; bright variant bbox AB<19 +6px plus
2.0-arcsec discs), bbox union via 2D difference array (pilot-proved equal
to rectangle stamping, 00_pilot.py). Planes refitted from the stored
skyflat grids G/Gb. Range reads only; nothing retained.

Note vs muse_bulgeflatpix flatpix_lib: fP and fB are computed independently
from V=data*SB here (fB=(V-planeGb)/ab); the bulge lib derives fB from fP
which double-subtracts a plane. No M13 statistic had been computed when
this was written; mechanics only."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, requests, pyarrow.parquet as pq
from scipy import ndimage
import l3io

SB = 1e15 / 206264.806 ** 2
ARCSEC_PER_PIX = 0.1092
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
GRIDS = "work/muse_m13skyflat/grids"  # read-only reuse (callers chdir to project root)
EDGES = list(range(0, 4088, 128)) + [4088]


def plane_from_grid(G):
    """Verbatim copy of muse_m13skyflat 02_measure.plane_from_grid."""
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
    try:
        sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
        return pq.read_table(io.BytesIO(l3io._par(ckey, 0, sz - 1)))
    except Exception:
        resp = _s.get(BUCKET + ckey, timeout=300)
        resp.raise_for_status()
        return pq.read_table(io.BytesIO(resp.content))


def _cat_cols(cat):
    def col(n, default=np.nan):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, default)
    x = col("x_psf").astype(float)
    y = col("y_psf").astype(float)
    pf = col("psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    return x, y, mag, col


def bbox_rects(cat, bright=False):
    """Rectangles [y0,y1)x[x0,x1) of the A1 bbox union (verbatim coords
    from muse_m13skyflat catalogue_mask)."""
    H = W = 4088
    _, _, mag, col = _cat_cols(cat)
    isbright = np.isfinite(mag) & (mag < 19)
    expand = np.where(isbright & bright, 6, 1).astype(int)
    xmin = col("bbox_xmin"); xmax = col("bbox_xmax")
    ymin = col("bbox_ymin"); ymax = col("bbox_ymax")
    okb = np.isfinite(xmin) & np.isfinite(xmax) & np.isfinite(ymin) & np.isfinite(ymax)
    x0 = np.clip(np.floor(xmin[okb]).astype(int) - expand[okb], 0, W)
    x1 = np.clip(np.ceil(xmax[okb]).astype(int) + expand[okb] + 1, 0, W)
    y0 = np.clip(np.floor(ymin[okb]).astype(int) - expand[okb], 0, H)
    y1 = np.clip(np.ceil(ymax[okb]).astype(int) + expand[okb] + 1, 0, H)
    good = (x1 > x0) & (y1 > y0)
    return y0[good], y1[good], x0[good], x1[good]


def bbox_union_diff(shape, y0, y1, x0, x1):
    H, W = shape
    diff = np.zeros((H + 1, W + 1), dtype=np.int32)
    np.add.at(diff, (y0, x0), 1)
    np.add.at(diff, (y1, x0), -1)
    np.add.at(diff, (y0, x1), -1)
    np.add.at(diff, (y1, x1), 1)
    return np.cumsum(np.cumsum(diff, axis=0), axis=1)[:H, :W] > 0


def bbox_union_stamp(shape, y0, y1, x0, x1):
    """Naive rectangle stamping (pilot equivalence reference only)."""
    m = np.zeros(shape, dtype=bool)
    for a, b, c, d in zip(y0, y1, x0, x1):
        m[a:b, c:d] = True
    return m


def catalogue_mask(shape, cat, bright=False):
    """Amendment A1 mask, verbatim semantics from muse_m13skyflat
    catalogue_mask: bbox union (expand 1px all; bright AB<19 expand 6px)
    PLUS discs for AB<19 only (1.0 arcsec primary, 2.0 arcsec bright)."""
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    if cat is None or cat.num_rows == 0:
        return mask
    y0, y1, x0, x1 = bbox_rects(cat, bright=bright)
    if len(x0):
        mask |= bbox_union_diff(shape, y0, y1, x0, x1)
    x, y, mag, _ = _cat_cols(cat)
    isbright = np.isfinite(mag) & (mag < 19)
    r_px = (2.0 if bright else 1.0) / ARCSEC_PER_PIX
    sel = isbright & np.isfinite(x) & np.isfinite(y)
    if sel.any():
        cen = np.zeros(shape, dtype=bool)
        xi = np.clip(np.round(x[sel]).astype(int), 0, W - 1)
        yi = np.clip(np.round(y[sel]).astype(int), 0, H - 1)
        cen[yi, xi] = True
        dist = ndimage.distance_transform_edt(~cen)
        mask |= dist <= float(r_px)
    return mask


def f_clip(f, usable, passes=2):
    """Two symmetric 5-sigma robust passes on f over usable pixels.
    Med/MAD from every-7th usable value in raster order (frozen mechanics
    subsample); threshold applied to all pixels."""
    out = usable.copy()
    for _ in range(passes):
        if int(out.sum()) == 0:
            break
        vals = f[out][::7]
        med = float(np.median(vals))
        mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = out & (f >= med - 5 * sig) & (f <= med + 5 * sig)
        if int(new.sum()) == int(out.sum()):
            out = new
            break
        out = new
    return out


def frame_f(exp, det, plant=None):
    """One F146 detector-exposure -> (fP, fB, usableP, usableB, info).

    Planes refitted from the stored muse_m13skyflat grids G/Gb for this
    frame. Planted rerun only: plant is added to both f maps after plane
    subtraction and before clipping (identical path otherwise)."""
    fl = "f146"
    key = f"roman/public/1055/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    gz = f"{GRIDS}/{exp}_{det}_{fl}.npz"
    g = np.load(gz)
    a, bx, by, nb = plane_from_grid(g["G"].astype(np.float64))
    ab, bxb, byb, nbb = plane_from_grid(g["Gb"].astype(np.float64))
    if not (np.isfinite(a) and a > 0 and np.isfinite(ab) and ab > 0):
        raise ValueError(f"bad plane a={a} ab={ab} for {exp} {det}")
    ckey = f"roman/public/1055/L4/{exp}_{det}_{fl}_cat.parquet"
    cat = fetch_cat(ckey)
    ncat = int(cat.num_rows)
    cmask = catalogue_mask(data.shape, cat, bright=False)
    cmask_b = catalogue_mask(data.shape, cat, bright=True)
    del cat
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    Hh, Ww = data.shape
    xs = (np.arange(Ww, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    ys = (np.arange(Hh, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    V = data * np.float32(SB)
    del data, dq, dq2
    plane = (np.float32(a) + np.float32(bx) * xs[None, :] + np.float32(by) * ys[:, None]).astype(np.float32)
    fP = (V - plane) / np.float32(a)
    del plane
    plane = (np.float32(ab) + np.float32(bxb) * xs[None, :] + np.float32(byb) * ys[:, None]).astype(np.float32)
    fB = (V - plane) / np.float32(ab)
    del plane, V
    if plant is not None:
        fP = fP + plant.astype(np.float32)
        fB = fB + plant.astype(np.float32)
    usableP = f_clip(fP, usable0)
    usableB = usableP & (~cmask_b)
    info = dict(ncat=ncat, frac_usable0=frac0,
                fracP=float(usableP.sum()) / fP.size,
                fracB=float(usableB.sum()) / fP.size,
                nblocks=nb, nblocks_bright=nbb, plane_a=a, plane_bx=bx, plane_by=by,
                plane_ab=ab)
    return fP, fB, usableP, usableB, info


def highpass128(M, valid, min_valid=4000):
    """H128(M) = M - own 128-px block medians (frozen operator).

    Blocks: edges 0,128,...,3968,4088 (last block 120 px wide/tall).
    Block valid iff >=min_valid valid pixels; pixels in invalid blocks
    are invalid in the returned map. Returns (H, valid_h) with H=nan
    where invalid."""
    H = np.full(M.shape, np.nan, dtype=np.float32)
    vh = np.zeros(M.shape, dtype=bool)
    for iy in range(32):
        ys, ye = EDGES[iy], EDGES[iy + 1]
        for ix in range(32):
            xs, xe = EDGES[ix], EDGES[ix + 1]
            blk_v = valid[ys:ye, xs:xe]
            if int(blk_v.sum()) < min_valid:
                continue
            med = float(np.median(M[ys:ye, xs:xe][blk_v]))
            H[ys:ye, xs:xe] = M[ys:ye, xs:xe] - np.float32(med)
            vh[ys:ye, xs:xe] = blk_v
    H[~vh] = np.nan
    return H, vh


def core_pixel_mask(exp_list, det):
    """Union of stored skyflat Core grids (32x32) over exp_list for det,
    expanded to pixels by block membership. Returns bool 4088x4088."""
    core32 = np.zeros((32, 32), dtype=bool)
    for exp in exp_list:
        g = np.load(f"{GRIDS}/{exp}_{det}_f146.npz")
        core32 |= g["Core"].astype(bool)
    pm = np.zeros((4088, 4088), dtype=bool)
    for iy in range(32):
        for ix in range(32):
            if core32[iy, ix]:
                pm[EDGES[iy]:EDGES[iy + 1], EDGES[ix]:EDGES[ix + 1]] = True
    return pm, int(core32.sum())
