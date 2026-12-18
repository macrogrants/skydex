"""muse_1026flatpix shared library: single-frame per-pixel fractional
residuals for program 1026 (RULES.md frozen 2026-12-14T16:43Z).

Adapted from muse_1061flatpix/flatlib.py + muse_1026skyflat masks:
plane coefficients (a,bx,by) read-only from
work/muse_1026skyflat/frames_new.csv (G = data*SB units); primary
catalogue mask = UNION of all L4 source bboxes expanded by 2 px
(muse_1026skyflat Amendment A1 form, 2D difference array); bright
variant = primary UNION normal-radius discs for mag<19 sources only
(A1 bright form), SAME plane; two symmetric 5-sigma robust clipping
passes on f over primary-usable pixels (med/MAD from every-7th usable
value). Also returns e = err*SB/P (pipeline error fraction, same
plane). Range reads only; nothing retained."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io
sys.path.insert(0, "code/muse_1026flatpix")
import numpy as np, requests, pyarrow.parquet as pq, pandas as pd
import l3io

SB = 1e15 / 206264.806 ** 2
BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
PROG = 1026
ARCSEC_PER_PIX = 0.1092

_planes = None


def plane_lookup(exp, det, filt):
    global _planes
    if _planes is None:
        fr = pd.read_csv("work/muse_1026skyflat/frames_new.csv", dtype={"exp": str})
        _planes = {(str(r.exp), str(r.det), str(r.filt)): (
            float(r.plane_a_njy_as2), float(r.bx_njy_as2), float(r.by_njy_as2),
            str(r.status), str(r.badq)) for r in fr.itertuples()}
    return _planes[(str(exp), str(det), str(filt))]


def fetch_cat(ckey):
    try:
        sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
        return pq.read_table(io.BytesIO(l3io._par(ckey, 0, sz - 1)))
    except Exception:
        resp = _s.get(BUCKET + ckey, timeout=300)
        resp.raise_for_status()
        return pq.read_table(io.BytesIO(resp.content))


def _diff_mask(shape, x0, x1, y0, y1):
    H, W = shape
    keep = (x1 > x0) & (y1 > y0)
    x0, x1, y0, y1 = x0[keep], x1[keep], y0[keep], y1[keep]
    d = np.zeros((H + 1, W + 1), dtype=np.int32)
    np.add.at(d, (y0, x0), 1); np.add.at(d, (y1, x0), -1)
    np.add.at(d, (y0, x1), -1); np.add.at(d, (y1, x1), 1)
    return np.cumsum(np.cumsum(d, axis=0), axis=1)[:H, :W] > 0


def _catcol(cat, n):
    return cat.column(n).to_numpy() if n in cat.column_names else np.full(cat.num_rows, np.nan)


def _rects(cat, pad):
    cols = {n: _catcol(cat, n).astype(float)
            for n in ("bbox_xmin", "bbox_xmax", "bbox_ymin", "bbox_ymax")}
    fin = np.isfinite(cols["bbox_xmin"]) & np.isfinite(cols["bbox_xmax"]) & \
        np.isfinite(cols["bbox_ymin"]) & np.isfinite(cols["bbox_ymax"])
    H = W = 4088
    x0 = np.clip(cols["bbox_xmin"][fin].astype(int) - pad, 0, W)
    x1 = np.clip(cols["bbox_xmax"][fin].astype(int) + pad + 1, 0, W)
    y0 = np.clip(cols["bbox_ymin"][fin].astype(int) - pad, 0, H)
    y1 = np.clip(cols["bbox_ymax"][fin].astype(int) + pad + 1, 0, H)
    return x0, x1, y0, y1


def radius_arcsec(mag):
    if not np.isfinite(mag):
        return 0.8
    if mag < 17: return 20.0
    if mag < 18: return 12.0
    if mag < 19: return 8.0
    if mag < 20: return 5.0
    if mag < 21: return 3.0
    if mag < 22: return 2.0
    if mag < 24: return 1.2
    return 0.8


_DISCS = {}


def disc_template(rad_px):
    r = int(np.ceil(rad_px)); key = round(float(rad_px), 3)
    if key not in _DISCS:
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        _DISCS[key] = (xx ** 2 + yy ** 2) <= rad_px ** 2
    return _DISCS[key], r


def stamp_discs(shape, cat, sel):
    """Disc mask for the selected catalogue rows (bright variant)."""
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    if len(sel) == 0:
        return mask
    x = _catcol(cat, "x_psf").astype(float)[sel]
    y = _catcol(cat, "y_psf").astype(float)[sel]
    pf = _catcol(cat, "psf_flux").astype(float)[sel]
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    for i in range(len(sel)):
        if not (np.isfinite(x[i]) and np.isfinite(y[i])):
            continue
        rad = radius_arcsec(float(mag[i])) / ARCSEC_PER_PIX
        tmpl, r = disc_template(rad)
        cx, cy = int(round(x[i])), int(round(y[i]))
        y0, y1 = cy - r, cy + r + 1
        x0, x1 = cx - r, cx + r + 1
        sy0, sx0 = 0, 0
        sy1, sx1 = tmpl.shape
        if y0 < 0: sy0 = -y0; y0 = 0
        if x0 < 0: sx0 = -x0; x0 = 0
        if y1 > H: sy1 -= (y1 - H); y1 = H
        if x1 > W: sx1 -= (x1 - W); x1 = W
        if y1 > y0 and x1 > x0:
            mask[y0:y1, x0:x1] |= tmpl[sy0:sy1, sx0:sx1]
    return mask


def catalogue_masks(shape, cat):
    """(primary, bright): primary all bboxes pad2 (A1); bright adds
    mag<19 normal-radius discs (A1 bright form)."""
    H, W = shape
    x0, x1, y0, y1 = _rects(cat, 2)
    x1 = np.minimum(x1, W); y1 = np.minimum(y1, H)
    primary = _diff_mask(shape, x0, x1, y0, y1)
    pf = _catcol(cat, "psf_flux").astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mag = np.where(pf > 0, 31.4 - 2.5 * np.log10(np.where(pf > 0, pf, 1.0)), np.inf)
    sel = np.where(np.isfinite(mag) & (mag < 19))[0]
    bright = primary | stamp_discs(shape, cat, sel)
    return primary, bright


def stamp_mask(shape, cat, pad):
    """Reference rectangle-stamp union (pilot equivalence check only)."""
    H, W = shape
    mask = np.zeros(shape, dtype=bool)
    x0, x1, y0, y1 = _rects(cat, pad)
    for i in range(len(x0)):
        x1c = min(int(x1[i]), W); y1c = min(int(y1[i]), H)
        if x1c > x0[i] and y1c > y0[i]:
            mask[int(y0[i]):y1c, int(x0[i]):x1c] = True
    return mask


def f_clip(f, usable, passes=2, nsig=5.0):
    out = usable.copy()
    for _ in range(passes):
        if int(out.sum()) == 0:
            break
        vals = f[out][::7]
        med = float(np.median(vals)); mad = float(np.median(np.abs(vals - med)))
        sig = 1.4826 * mad
        if sig <= 0 or not np.isfinite(sig):
            break
        new = out & (f >= med - nsig * sig) & (f <= med + nsig * sig)
        if int(new.sum()) == int(out.sum()):
            out = new; break
        out = new
    return out


_U = _V = None


def frame_f(exp, det, filt, plant=None, want_err=True):
    """One detector-exposure -> (f, usableP, usableB, e, info).
    f = data*SB/P - 1 and e = err*SB/P with the frames_new plane P
    (float32). usableB = usableP outside the bright mask (same
    plane/clip). plant (optional): data multiplied by (1+plant)
    before masking/clipping/normalisation (planted rerun only)."""
    global _U, _V
    fl = str(filt).lower()
    key = f"roman/public/{PROG}/L2/{exp}_{det}_{fl}_cal.asdf"
    hdr = l3io.header(key)
    data = l3io.read_array(key, "data", hdr=hdr).astype(np.float32)
    if plant is not None:
        data = data * (1.0 + plant.astype(np.float32))
    dq = l3io.read_array(key, "dq", hdr=hdr)
    try:
        dq2 = l3io.read_array(key, "dq2", hdr=hdr)
    except Exception:
        dq2 = np.zeros_like(dq)
    err = l3io.read_array(key, "err", hdr=hdr).astype(np.float32) if want_err else None
    a, bx, by, status, badq = plane_lookup(exp, det, filt)
    if status != "OK" or (badq not in ("", "nan", "NaN")):
        raise ValueError(f"frames_new not OK: {exp} {det} {filt} {status} {badq}")
    if not (np.isfinite(a) and a > 0):
        raise ValueError(f"bad plane a={a} for {exp} {det} {fl}")
    ckey = f"roman/public/{PROG}/L4/{exp}_{det}_{fl}_cat.parquet"
    cat = fetch_cat(ckey)
    ncat = int(cat.num_rows)
    cmask, cmask_b = catalogue_masks(data.shape, cat)
    del cat
    base = np.isfinite(data) & (dq == 0) & (dq2 == 0)
    del dq, dq2
    usable0 = base & (~cmask)
    frac0 = float(usable0.sum()) / data.size
    H, W = data.shape
    if _U is None:
        _U = (np.arange(W, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
        _V = (np.arange(H, dtype=np.float32) - np.float32(2043.5)) / np.float32(2043.5)
    plane = (np.float32(a) + np.float32(bx) * _U[None, :] + np.float32(by) * _V[:, None]).astype(np.float32)
    f = (data * np.float32(SB)) / plane - np.float32(1.0)
    e = (err * np.float32(SB)) / plane if want_err else None
    del data, plane, base, cmask
    usableP = f_clip(f, usable0)
    del usable0
    usableB = usableP & (~cmask_b)
    del cmask_b
    info = dict(ncat=ncat, frac_usable0=frac0,
                fracP=float(usableP.sum()) / f.size,
                fracB=float(usableB.sum()) / f.size,
                plane_a=a, plane_bx=bx, plane_by=by)
    return f.astype(np.float32), usableP, usableB, e, info


def H8(M, V):
    """Frozen high-pass (muse_lmcflatpix H1): subtract aligned 8x8 block
    mean (block valid iff >=32/64 valid pixels). M float map, V validity.
    Returns (hp, valid_hp)."""
    H, W = M.shape
    X = np.where(V, M, 0.0).astype(np.float32)
    Xr = X.reshape(H // 8, 8, W // 8, 8); Vr = V.reshape(H // 8, 8, W // 8, 8)
    cnt = Vr.sum(axis=(1, 3)); s = Xr.sum(axis=(1, 3))
    bm = np.where(cnt >= 32, s / np.maximum(cnt, 1), np.nan).astype(np.float32)
    bmp = np.repeat(np.repeat(bm, 8, axis=0), 8, axis=1)
    hp = (M - bmp).astype(np.float32)
    vcnt = np.repeat(np.repeat(cnt, 8, axis=0), 8, axis=1)
    valid = V & (vcnt >= 32) & np.isfinite(bmp)
    return hp, valid


def cov_stats(a, b, mask):
    """cov, r, var_a, var_b, n over mask (population moments)."""
    if mask is None or int(mask.sum()) < 2:
        return (np.nan,) * 4 + (0,)
    av = a[mask].astype(np.float64); bv = b[mask].astype(np.float64)
    ok = np.isfinite(av) & np.isfinite(bv)
    av, bv = av[ok], bv[ok]
    n = len(av)
    if n < 2:
        return (np.nan,) * 4 + (0,)
    ac = av - av.mean(); bc = bv - bv.mean()
    va = float(ac @ ac / n); vb = float(bc @ bc / n); cov = float(ac @ bc / n)
    r = cov / np.sqrt(va * vb) if va > 0 and vb > 0 else np.nan
    return cov, r, va, vb, n


def pearson(a, b, mask):
    _, r, _, _, _ = cov_stats(a, b, mask)
    return r


def robust_med_sig(x, mask):
    v = x[mask].astype(np.float64)
    v = v[np.isfinite(v)]
    if len(v) < 2:
        return np.nan, np.nan
    med = float(np.median(v))
    sig = float(1.4826 * np.median(np.abs(v - med)))
    return med, sig


def rms_about_median(x, mask):
    if int(mask.sum()) < 2:
        return np.nan
    v = x[mask].astype(np.float64)
    v = v[np.isfinite(v)]
    if len(v) < 2:
        return np.nan
    med = np.median(v)
    return float(np.sqrt(np.mean((v - med) ** 2)))


def winsor_stats(x, mask):
    """(rms_raw_about_median, rms_winsorised, median, robust_sigma, n)
    with winsorisation at median +/- 5*robust_sigma (frozen)."""
    v = x[mask].astype(np.float64)
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return (np.nan,) * 4 + (0,)
    med = float(np.median(v))
    sig = float(1.4826 * np.median(np.abs(v - med)))
    rms_raw = float(np.sqrt(np.mean((v - med) ** 2)))
    if sig > 0 and np.isfinite(sig):
        vw = np.clip(v, med - 5 * sig, med + 5 * sig)
        rms_w = float(np.sqrt(np.mean((vw - med) ** 2)))
    else:
        rms_w = rms_raw
    return rms_raw, rms_w, med, sig, n
