"""muse_bulgeflatpix shared library: per-frame f maps and masking.

Per frozen RULES.md (2026-12-14): SB convention and plane_from_grid
copied verbatim from muse_bulgeskyflat (their 02_measure.py /
muse_skyflat M1); catalogue masks are Amendment C1 (bbox pad2 all
sources) and C1b (mag<19 bbox pad8 union), implemented with a 2D
difference array whose union is pilot-proved identical to rectangle
stamping (00_pilot.py). Range reads only; nothing retained."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
sys.path.insert(0, "code/muse_bulgeflatpix")
import numpy as np, requests, pyarrow.parquet as pq
import l3io

SB = 1e15 / 206264.806 ** 2
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
GRIDS = "work/muse_bulgeskyflat/grids"  # relative to project root (callers chdir there)


def plane_from_grid(G):
    """Verbatim copy of muse_bulgeskyflat 02_measure.plane_from_grid."""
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
    """Parallel ranged fetch of the whole L4 catalogue (network only),
    same mechanics as muse_bulgeskyflat Amendment C1b."""
    try:
        sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
        return pq.read_table(io.BytesIO(l3io._par(ckey, 0, sz - 1)))
    except Exception:
        resp = _s.get(BUCKET + ckey, timeout=300)
        resp.raise_for_status()
        return pq.read_table(io.BytesIO(resp.content))


def _diff_mask(shape, x0, x1, y0, y1):
    """Union mask of rectangles [y0,y1) x [x0,x1) via difference array.
    Coordinates already clipped to [0,W]/[0,H]; empty rects dropped."""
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


def _rects(cat, pad, sel=None):
    def col(n):
        return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)
    if sel is not None:
        cols = {}
        for n in ("bbox_xmin", "bbox_xmax", "bbox_ymin", "bbox_ymax"):
            cols[n] = col(n)[sel].astype(float)
    else:
        cols = {n: col(n).astype(float) for n in ("bbox_xmin", "bbox_xmax", "bbox_ymin", "bbox_ymax")}
    fin = np.isfinite(cols["bbox_xmin"]) & np.isfinite(cols["bbox_xmax"]) & \
        np.isfinite(cols["bbox_ymin"]) & np.isfinite(cols["bbox_ymax"])
    xmin, xmax = cols["bbox_xmin"][fin], cols["bbox_xmax"][fin]
    ymin, ymax = cols["bbox_ymin"][fin], cols["bbox_ymax"][fin]
    # int() truncation toward zero in the stamp loop; bbox coords are
    # >= -pad in practice, and pilot proves equality on a real frame.
    x0 = np.clip(xmin.astype(int) - pad, 0, None)
    x1 = np.clip(xmax.astype(int) + pad + 1, None, None)
    y0 = np.clip(ymin.astype(int) - pad, 0, None)
    y1 = np.clip(ymax.astype(int) + pad + 1, None, None)
    return x0, x1, y0, y1


def catalogue_masks(shape, cat):
    """(primary, bright) masks per Amendments C1/C1b geometry.
    Primary: all bboxes pad2. Bright: primary + mag<19 bboxes pad8."""
    H, W = shape
    x0, x1, y0, y1 = _rects(cat, 2)
    x1 = np.minimum(x1, W)
    y1 = np.minimum(y1, H)
    primary = _diff_mask(shape, x0, x1, y0, y1)
    pf = cat.column("psf_flux").to_numpy().astype(float) if "psf_flux" in cat.column_names \
        else np.full(cat.num_rows, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    sel = np.where(np.isfinite(mag) & (mag < 19))[0]
    bx0, bx1, by0, by1 = _rects(cat, 8, sel=sel)
    bx1 = np.minimum(bx1, W)
    by1 = np.minimum(by1, H)
    bright = primary | _diff_mask(shape, bx0, bx1, by0, by1)
    return primary, bright


def f_clip(f, usable, passes=2):
    """Two symmetric 5-sigma robust passes on f over usable pixels.
    Med/MAD from every-7th usable value in raster order (frozen
    mechanics subsample); threshold applied to all pixels."""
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


def frame_f(exp, det, filt, plant=None):
    """One detector-exposure -> (fP, fB, usableP, usableB, info) or raise.
    fP/fB use the G/Gb-refitted planes respectively (RULES). Planted
    rerun only: plant is added to both f maps after masking (identical
    masks/clipping path otherwise)."""
    fl = filt.lower()
    key = f"roman/public/1054/L2/{exp}_{det}_{fl}_cal.asdf"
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
        raise ValueError(f"bad plane a={a} ab={ab} for {exp} {det} {fl}")
    ckey = f"roman/public/1054/L4/{exp}_{det}_{fl}_cat.parquet"
    cat = fetch_cat(ckey)
    ncat = int(cat.num_rows)
    cmask, cmask_b = catalogue_masks(data.shape, cat)
    del cat
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    H, W = data.shape
    xs = (np.arange(W, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    ys = (np.arange(H, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    # f maps in float32; primary plane from G, bright plane from Gb.
    fP = data
    fP *= np.float32(SB)
    plane = (np.float32(a) + np.float32(bx) * xs[None, :] + np.float32(by) * ys[:, None]).astype(np.float32)
    fP -= plane
    del plane
    fP /= np.float32(a)
    fB = fP * np.float32(a)  # back to V, then apply bright plane
    plane = (np.float32(ab) + np.float32(bxb) * xs[None, :] + np.float32(byb) * ys[:, None]).astype(np.float32)
    fB -= plane
    del plane
    fB /= np.float32(ab)
    if plant is not None:
        fP = fP + plant.astype(np.float32)
        fB = fB + plant.astype(np.float32)
    usableP = f_clip(fP, usable0)
    usableB = usableP & (~cmask_b)
    info = dict(ncat=ncat, frac_usable0=frac0,
                fracP=float(usableP.sum()) / data.size,
                fracB=float(usableB.sum()) / data.size,
                nblocks=nb, nblocks_bright=nbb, plane_a=a, plane_ab=ab)
    return fP, fB, usableP, usableB, info
