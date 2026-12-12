"""Pixel cutouts from Roman L2 calibrated images (`_cal.asdf`) at a sky position, by HTTP range requests, for any program.

The block/chunk reader follows code/lmc/calcut.py and code/trapezium/l2cut.py (other agents' helpers, copied here so that
this directory is self-contained).  The per-detector WCS comes from the small `_wcs.asdf` companion file (cached).

Inputs : public bucket https://stpubdata.s3.amazonaws.com/roman/public/<prog>/L2/ ; footprint index of oplib.py
Outputs: work/oldpapers/wcs/*.asdf (cache), work/oldpapers/cut/*.npz (cache of cutouts)
Run    : not run directly.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, struct, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o
import numpy as np, pandas as pd
import requests, lz4.block

NXD = 4088
CHUNK = 4 * 1024 * 1024
_s = requests.Session(); _s.headers.update(o.UA)
WDIR = os.path.join(o.W, "wcs"); CDIR = os.path.join(o.W, "cut")
os.makedirs(WDIR, exist_ok=True); os.makedirs(CDIR, exist_ok=True)
DQ = dict(DO_NOT_USE=1, SATURATED=2, JUMP_DET=4, DROPOUT=8, PERSISTENCE=32, AD_FLOOR=64, OUTLIER=128, DEAD=1024, HOT=2048,
          NONLINEAR=65536, NO_SAT_CHECK=2097152, OTHER_BAD_PIXEL=1073741824)


def key(prog, exp, det, filt, kind="cal"):
    return "roman/public/%s/L2/%s_wfi%02d_%s_%s.asdf" % (prog, exp, int(det), filt, kind)


def http_range(k, start=None, end=None, suffix=None, retries=6, timeout=120):
    hdr = {"Range": "bytes=-%d" % suffix} if suffix else {"Range": "bytes=%d-%d" % (start, end)}
    last = None
    for a in range(retries):
        try:
            r = _s.get(o.BUCKET + k, headers=hdr, timeout=timeout)
            if r.status_code not in (200, 206):
                raise IOError("HTTP %s for %s" % (r.status_code, k))
            return r.content
        except Exception as e:
            last = e; time.sleep(1.5 * (a + 1))
    raise last


def _block_header(k, off):
    b = http_range(k, off, off + 53)
    assert b[:4] == b"\xd3BLK", "bad block magic"
    hs = struct.unpack(">H", b[4:6])[0]
    flags, comp, alloc, used, datasz = struct.unpack(">I4sQQQ", b[6:38])
    return off + 6 + hs, comp, used, datasz


def _read_chunks(k, start, used, datasz, k0, k1):
    h = http_range(k, start, start + 7)
    L0 = struct.unpack(">I", h[:4])[0]
    off = start + k0 * (4 + L0)
    ok = False
    if off + 8 <= start + used:
        h = http_range(k, off, off + 7)
        L = struct.unpack(">I", h[:4])[0]; U = struct.unpack("<I", h[4:8])[0]
        nlast = datasz - k0 * CHUNK
        ok = (U == min(CHUNK, nlast)) and (abs(int(L) - int(L0)) < 0.2 * L0)
    if not ok:
        off = start
        for kk in range(k0):
            L = struct.unpack(">I", http_range(k, off, off + 3))[0]
            off += 4 + L
    out = []
    need = (k1 - k0 + 1)
    buf = http_range(k, off, min(off + need * (4 + int(1.05 * L0)) + 64, start + used - 1))
    p = 0
    for kk in range(k0, k1 + 1):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        if p + 4 + L > len(buf):
            buf += http_range(k, off + len(buf), off + p + 4 + L - 1)
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L]))
        p += 4 + L
    return b"".join(out)


def _read_block_all(k, off):
    start, comp, used, datasz = _block_header(k, off)
    buf = http_range(k, start, start + used - 1)
    if comp[:3] != b"lz4":
        return buf
    out = []; p = 0
    while p < len(buf):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L])); p += 4 + L
    return b"".join(out)


def fetch_pixels(k, xc, yc, half=40, want_dq=True, want_err=False):
    """Cutout of the calibrated image centred on integer detector pixel (xc, yc), 0-indexed, x = column.  DN/s; off-detector NaN."""
    head = http_range(k, 0, 120000)
    i = head.find(b"\xd3BLK"); tail = None
    if i < 0:
        tail = http_range(k, suffix=4096)
        j0 = tail.find(b"#ASDF BLOCK INDEX"); first = int(re.findall(rb"\n- (\d+)", tail[j0:])[0])
        head = http_range(k, 0, first + 3); i = first
    yaml = head[:i].decode("utf8", "replace")
    src = {}
    for m in re.finditer(r"\n  (\w+): !core/ndarray-[\d.]+\s*\n?\s*\{?([^\n]*(?:\n    [^\n]*){0,6})", yaml):
        s = re.search(r"source: (\d+)", m.group(2))
        if s: src[m.group(1)] = int(s.group(1))
    conv = float(re.search(r"conversion_megajanskys: ([-\d.eE+]+)", yaml).group(1))
    parea = float(re.search(r"pixel_area: ([-\d.eE+]+)", yaml).group(1))
    if tail is None: tail = http_range(k, suffix=4096)
    j = tail.find(b"#ASDF BLOCK INDEX")
    offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
    xc, yc = int(round(xc)), int(round(yc))
    y0, y1 = max(0, yc - half), min(NXD - 1, yc + half)
    x0, x1 = max(0, xc - half), min(NXD - 1, xc + half)
    out = dict(x0=xc - half, y0=yc - half, mjy_sr_per_dn_s=conv, pixel_area_sr=parea)

    def plane(name, dtype="<f4", size=4):
        cut = np.full((2 * half + 1, 2 * half + 1), np.nan, "f4")
        start, comp, used, datasz = _block_header(k, offs[src[name]])
        b0, b1 = y0 * NXD * size, (y1 + 1) * NXD * size
        if comp[:3] == b"lz4":
            k0, k1 = b0 // CHUNK, (b1 - 1) // CHUNK
            raw = _read_chunks(k, start, used, datasz, k0, k1)
            arr = np.frombuffer(raw, dtype, count=(b1 - b0) // size, offset=b0 - k0 * CHUNK).reshape(y1 - y0 + 1, NXD)
        else:
            arr = np.frombuffer(http_range(k, start + b0, start + b1 - 1), dtype).reshape(y1 - y0 + 1, NXD)
        cut[y0 - (yc - half):y1 - (yc - half) + 1, x0 - (xc - half):x1 - (xc - half) + 1] = arr[:, x0:x1 + 1]
        return cut
    out["data"] = plane("data")
    if want_err and "err" in src:
        out["err"] = plane("err")
    if want_dq:
        dq = np.frombuffer(_read_block_all(k, offs[src["dq"]]), "<u4").reshape(NXD, NXD)
        dcut = np.zeros((2 * half + 1, 2 * half + 1), "u4")
        dcut[y0 - (yc - half):y1 - (yc - half) + 1, x0 - (xc - half):x1 - (xc - half) + 1] = dq[y0:y1 + 1, x0:x1 + 1]
        out["dq"] = dcut
    return out


_wcs = {}


def wcs(prog, exp, det, filt):
    """gwcs of one detector-exposure (pixel 0-indexed x, y -> ra, dec) and the exposure meta dict."""
    name = "%s_wfi%02d_%s_wcs.asdf" % (exp, int(det), filt)
    if name not in _wcs:
        import asdf
        p = os.path.join(WDIR, name)
        if not os.path.exists(p):
            r = _s.get(o.BUCKET + key(prog, exp, det, filt, "wcs"), timeout=120); r.raise_for_status()
            open(p, "wb").write(r.content)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            af = asdf.open(p)
            _wcs[name] = (af["roman"]["wcs_l2"], dict(start=str(af["roman"]["meta"]["exposure"]["start_time"]), exptime=float(af["roman"]["meta"]["exposure"]["exposure_time"])))
    return _wcs[name]


def sky2pix(w, ra, dec):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x, y = w.invert(ra, dec)
    return float(x), float(y)


def pix2sky(w, x, y):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r, d = w(np.asarray(x, float), np.asarray(y, float))
    return r, d


def covering(ra, dec, margin_px=30, filters=None, programs=None):
    """Detector-exposures that hold (ra, dec) at least margin_px inside the detector; exact pixel from the real WCS."""
    e = o.footprint().exposures(ra, dec, margin=0.0)
    if filters is not None: e = e[e.filt.isin(filters)]
    if programs is not None: e = e[e.prog.isin(programs)]
    out = []
    for r in e.itertuples():
        try:
            w, m = wcs(r.prog, r.exp, r.det, r.filt)
        except Exception as ex:
            continue
        x, y = sky2pix(w, ra, dec)
        if np.isfinite(x) and margin_px <= x <= NXD - 1 - margin_px and margin_px <= y <= NXD - 1 - margin_px:
            out.append(dict(prog=r.prog, exp=r.exp, det=int(r.det), filt=r.filt, start=r.start, exptime=r.exptime, x=x, y=y))
    return pd.DataFrame(out)


def cutout(prog, exp, det, filt, ra, dec, half=40, want_dq=True, cache=True, tag=None):
    """dict(data [DN/s], dq, x0, y0, xc, yc (float pixel of the position inside the cutout), scale factors, wcs, start, exptime, njy_per_dn_s)."""
    w, m = wcs(prog, exp, det, filt)
    x, y = sky2pix(w, ra, dec)
    f = os.path.join(CDIR, "%s_wfi%02d_%s_%.5f_%+.5f_%d.npz" % (exp, int(det), filt, ra, dec, half))
    if cache and os.path.exists(f):
        z = np.load(f); c = {k: z[k] for k in z.files}
        for k in ("x0", "y0", "mjy_sr_per_dn_s", "pixel_area_sr"): c[k] = float(c[k])
    else:
        c = fetch_pixels(key(prog, exp, det, filt), x, y, half=half, want_dq=want_dq)
        if cache:
            np.savez_compressed(f, **c)
    c["xc"] = x - c["x0"]; c["yc"] = y - c["y0"]; c["wcs"] = w; c["start"] = m["start"]; c["exptime"] = m["exptime"]
    c["njy_per_dn_s"] = c["mjy_sr_per_dn_s"] * 1e6 * c["pixel_area_sr"] * 1e9        # MJy/sr * sr -> MJy; -> nJy
    c["prog"] = prog; c["exp"] = exp; c["det"] = int(det); c["filt"] = filt
    return c


def cut_radec(c, xpix, ypix):
    """Sky position of cutout pixel coordinates."""
    return pix2sky(c["wcs"], np.asarray(xpix) + c["x0"], np.asarray(ypix) + c["y0"])


def cut_xy(c, ra, dec):
    x, y = sky2pix(c["wcs"], ra, dec)
    return x - c["x0"], y - c["y0"]


def centroid(c, x, y, box=5, iters=6):
    """Iterative windowed centroid (Gaussian weight, sigma 1.2 px) near cutout pixel (x, y); returns x, y, peak, background, saturated flag."""
    img = c["data"]; n = img.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    r = np.hypot(xx - x, yy - y)
    ann = img[(r > 8) & (r < 14) & np.isfinite(img)]
    bkg = float(np.median(ann)) if len(ann) else 0.0
    for _ in range(iters):
        wgt = np.exp(-0.5 * ((xx - x) ** 2 + (yy - y) ** 2) / 1.2 ** 2) * (np.hypot(xx - x, yy - y) <= box)
        v = np.where(np.isfinite(img), img - bkg, 0.0) * wgt
        s = v.sum()
        if not s > 0: break
        x, y = float((v * xx).sum() / s), float((v * yy).sum() / s)
    xi, yi = int(round(x)), int(round(y))
    sat = False
    if "dq" in c and 0 <= xi < n and 0 <= yi < n:
        sub = c["dq"][max(0, yi - 2):yi + 3, max(0, xi - 2):xi + 3]
        sat = bool(((sub & DQ["SATURATED"]) > 0).any())
    pk = float(img[yi, xi] - bkg) if (0 <= xi < n and 0 <= yi < n and np.isfinite(img[yi, xi])) else np.nan
    return x, y, pk, bkg, sat


def aper(c, x, y, r=3.0, r1=8.0, r2=14.0):
    """Aperture flux (nJy) in radius r px with a median annulus background; returns flux, error estimate, AB magnitude."""
    img = c["data"]; n = img.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot(xx - x, yy - y)
    ann = img[(rr > r1) & (rr < r2) & np.isfinite(img)]
    if len(ann) < 20: return np.nan, np.nan, np.nan
    b = np.median(ann); sig = 1.4826 * np.median(np.abs(ann - b))
    m = (rr <= r) & np.isfinite(img)
    f = (img[m] - b).sum() * c["njy_per_dn_s"]; e = sig * np.sqrt(m.sum()) * c["njy_per_dn_s"]
    return float(f), float(e), float(31.4 - 2.5 * np.log10(f)) if f > 0 else np.nan
