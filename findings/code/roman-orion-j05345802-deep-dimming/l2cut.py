"""Pixel cutouts from calibrated Roman L2 images by HTTP range requests (no full download), and forced aperture
photometry on them.  The ASDF block/chunk reader is copied from code/trapezium/l2cut.py (itself adapted from
code/lmc/calcut.py) so that this directory is self-contained.  Sky -> pixel uses the polynomial fitted to each
exposure's own L4 catalogue by 03_master.py (median residual about 0.02 px).
Library; used by 08_pixels.py.
"""
import os, sys, re, struct, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import requests, lz4.block
import pandas as pd

BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "astro-research-script/1.0"}
NXD = 4088
CHUNK = 4 * 1024 * 1024
_s = requests.Session(); _s.headers.update(UA)
DQ = dict(DO_NOT_USE=1, SATURATED=2, JUMP_DET=4, DROPOUT=8, PERSISTENCE=32, AD_FLOOR=64, OUTLIER=128, DEAD=1024, HOT=2048,
          NONLINEAR=65536, NO_SAT_CHECK=2097152, OTHER_BAD_PIXEL=1073741824)


def http_range(key, start=None, end=None, suffix=None, retries=6, timeout=120):
    hdr = {"Range": "bytes=-%d" % suffix} if suffix else {"Range": "bytes=%d-%d" % (start, end)}
    last = None
    for a in range(retries):
        try:
            r = _s.get(BUCKET + key, headers=hdr, timeout=timeout)
            if r.status_code not in (200, 206):
                raise IOError("HTTP %s for %s" % (r.status_code, key))
            return r.content
        except Exception as e:
            last = e; time.sleep(1.5 * (a + 1))
    raise last


def _block_header(key, off):
    b = http_range(key, off, off + 53)
    assert b[:4] == b"\xd3BLK", "bad block magic"
    hs = struct.unpack(">H", b[4:6])[0]
    flags, comp, alloc, used, datasz = struct.unpack(">I4sQQQ", b[6:38])
    return off + 6 + hs, comp, used, datasz


def _read_chunks(key, start, used, datasz, k0, k1):
    h = http_range(key, start, start + 7)
    L0 = struct.unpack(">I", h[:4])[0]
    off = start + k0 * (4 + L0)
    ok = False
    if off + 8 <= start + used:
        h = http_range(key, off, off + 7)
        L = struct.unpack(">I", h[:4])[0]; U = struct.unpack("<I", h[4:8])[0]
        nlast = datasz - k0 * CHUNK
        ok = (U == min(CHUNK, nlast)) and (abs(int(L) - int(L0)) < 0.2 * L0)
    if not ok:                                   # walk the chunk chain from the start
        off = start
        for k in range(k0):
            L = struct.unpack(">I", http_range(key, off, off + 3))[0]
            off += 4 + L
    out = []
    need = (k1 - k0 + 1)
    buf = http_range(key, off, min(off + need * (4 + int(1.05 * L0)) + 64, start + used - 1))
    p = 0
    for k in range(k0, k1 + 1):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        if p + 4 + L > len(buf):
            buf += http_range(key, off + len(buf), off + p + 4 + L - 1)
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L]))
        p += 4 + L
    return b"".join(out)


def _read_block_all(key, off):
    start, comp, used, datasz = _block_header(key, off)
    buf = http_range(key, start, start + used - 1)
    if comp[:3] != b"lz4":
        return buf
    out = []; p = 0
    while p < len(buf):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L])); p += 4 + L
    return b"".join(out)


def fetch_cutout(key, xc, yc, half=40, want_dq=True):
    """Cutout of the calibrated image centred on integer detector pixel (xc, yc) (0-indexed, x = column).
    Returns dict(data (2h+1,2h+1) float32 in DN/s, dq uint32, x0, y0, mjy_sr_per_dn_s, pixel_area_sr).  Off-detector = NaN."""
    head = http_range(key, 0, 120000)
    i = head.find(b"\xd3BLK")
    tail = None
    if i < 0:
        tail = http_range(key, suffix=4096)
        j0 = tail.find(b"#ASDF BLOCK INDEX"); first = int(re.findall(rb"\n- (\d+)", tail[j0:])[0])
        head = http_range(key, 0, first + 3); i = first
    yaml = head[:i].decode("utf8", "replace")
    src = {}
    for m in re.finditer(r"\n  (\w+): !core/ndarray-[\d.]+\s*\n?\s*\{?([^\n]*(?:\n    [^\n]*){0,6})", yaml):
        s = re.search(r"source: (\d+)", m.group(2))
        if s: src[m.group(1)] = int(s.group(1))
    conv = float(re.search(r"conversion_megajanskys: ([-\d.eE+]+)", yaml).group(1))
    parea = float(re.search(r"pixel_area: ([-\d.eE+]+)", yaml).group(1))
    if tail is None: tail = http_range(key, suffix=4096)
    j = tail.find(b"#ASDF BLOCK INDEX")
    offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
    xc, yc = int(round(xc)), int(round(yc))
    y0, y1 = max(0, yc - half), min(NXD - 1, yc + half)
    x0, x1 = max(0, xc - half), min(NXD - 1, xc + half)
    out = dict(x0=xc - half, y0=yc - half, mjy_sr_per_dn_s=conv, pixel_area_sr=parea)
    cut = np.full((2 * half + 1, 2 * half + 1), np.nan, "f4")
    start, comp, used, datasz = _block_header(key, offs[src["data"]])
    b0, b1 = y0 * NXD * 4, (y1 + 1) * NXD * 4
    if comp[:3] == b"lz4":
        k0, k1 = b0 // CHUNK, (b1 - 1) // CHUNK
        raw = _read_chunks(key, start, used, datasz, k0, k1)
        arr = np.frombuffer(raw, "<f4", count=(b1 - b0) // 4, offset=b0 - k0 * CHUNK).reshape(y1 - y0 + 1, NXD)
    else:
        arr = np.frombuffer(http_range(key, start + b0, start + b1 - 1), "<f4").reshape(y1 - y0 + 1, NXD)
    cut[y0 - (yc - half):y1 - (yc - half) + 1, x0 - (xc - half):x1 - (xc - half) + 1] = arr[:, x0:x1 + 1]
    out["data"] = cut
    if want_dq:
        dq = np.frombuffer(_read_block_all(key, offs[src["dq"]]), "<u4").reshape(NXD, NXD)
        dcut = np.zeros((2 * half + 1, 2 * half + 1), "u4")
        dcut[y0 - (yc - half):y1 - (yc - half) + 1, x0 - (xc - half):x1 - (xc - half) + 1] = dq[y0:y1 + 1, x0:x1 + 1]
        out["dq"] = dcut
    return out




# ----------------------------------------------------------------------------- which exposures cover a position
_z = {}


def wcsfit(field):
    if field not in _z:
        _z[field] = np.load(os.path.join(W, "master", field + "_wcsfit.npz"), allow_pickle=True)
    return _z[field]


def sky2pix(field, k, ra, dec):
    z = wcsfit(field); rc, dc = z["rc"][k], z["dc"][k]
    u = (np.atleast_1d(ra) - rc) * np.cos(np.radians(dc)) * 20.0; v = (np.atleast_1d(dec) - dc) * 20.0
    A = np.stack([u ** a * v ** b for a in range(4) for b in range(4 - a)], axis=1)
    return A @ z["cx"][k], A @ z["cy"][k]


def covering(field, ra, dec, margin=12):
    """Detector-exposures containing (ra, dec): list of dict(k, file, filt, mjd, x, y, key)."""
    z = wcsfit(field); prog = FIELDS[field]["prog"]; out = []
    near = np.flatnonzero((np.abs(z["dc"] - dec) < 0.12) & (np.abs((z["rc"] - ra) * np.cos(np.radians(dec))) < 0.12))
    for k in near:
        x, y = sky2pix(field, k, ra, dec)
        if margin < x[0] < NXD - 1 - margin and margin < y[0] < NXD - 1 - margin:
            fn = str(z["fname"][k])
            out.append(dict(k=int(k), file=fn, filt=str(z["filt"][k]), mjd=float(z["mjd"][k]), x=float(x[0]), y=float(y[0]),
                            key="roman/public/%d/L2/%s_cal.asdf" % (prog, fn)))
    return out


def aper_phot(img, x, y, r, rin, rout, dq=None):
    """Aperture sum (image units) at pixel (x, y) [cutout coordinates], radius r, sky = median in the annulus rin..rout.
    Returns flux, sky per pixel, sky rms, number of flagged (DO_NOT_USE or SATURATED) pixels in the aperture."""
    yy, xx = np.indices(img.shape); rr = np.hypot(xx - x, yy - y)
    ann = (rr >= rin) & (rr < rout) & np.isfinite(img)
    if ann.sum() < 10: return np.nan, np.nan, np.nan, -1
    v = img[ann]; med = np.median(v); mad = 1.4826 * np.median(np.abs(v - med))
    v = v[np.abs(v - med) < 3 * mad + 1e-9]; sky = np.median(v); srms = np.std(v)
    # 5x5 subsampling for the aperture edge
    sub = 5; off = (np.arange(sub) + 0.5) / sub - 0.5
    frac = np.zeros(img.shape)
    for dy in off:
        for dx in off:
            frac += (np.hypot(xx + dx - x, yy + dy - y) <= r)
    frac /= sub * sub
    a = frac > 0
    flux = float(np.nansum((img[a] - sky) * frac[a]))
    nbad = int(((dq[a] & 3) > 0).sum()) if dq is not None else 0
    return flux, float(sky), float(srms), nbad
