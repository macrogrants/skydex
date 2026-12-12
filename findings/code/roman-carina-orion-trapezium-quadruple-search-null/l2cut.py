"""Pixel cutouts from the calibrated (L2 `_cal.asdf`) images of Roman program 1059 by HTTP range requests, so that
the 207 MB files are not downloaded.  The block/chunk reading logic follows code/lmc/calcut.py of this project (another
agent's helper, copied and adapted here so this directory is self-contained).

Inputs : work/trapezium/l2_index_1059.csv, work/trapezium/images/l2wcs/*_wcs.asdf (gwcs of every detector-exposure),
         public bucket https://stpubdata.s3.amazonaws.com/roman/public/1059/L2/
Outputs: none (library).   Run: not run directly (see 11_pixel_checks.py).
"""
import os, sys, re, struct, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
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
_index = {}


def index(prog=1059):
    if prog not in _index:
        d = pd.read_csv(os.path.join(W, "l2_index_%s.csv" % prog))
        polys = []
        for s in d.s_region:
            v = [float(x) for x in s.replace("POLYGON ICRS", "").split()]
            polys.append(np.array(v).reshape(-1, 2))
        d["poly"] = polys
        _index[prog] = d
    return _index[prog]


def _inpoly(px, py, poly):
    n = len(poly); inside = False
    for a in range(n):
        x1, y1 = poly[a]; x2, y2 = poly[(a + 1) % n]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


_wcs_cache = {}


def detector_wcs(file):
    import asdf
    if file not in _wcs_cache:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            af = asdf.open(os.path.join(W, "images/l2wcs", file + "_wcs.asdf"))
            _wcs_cache[file] = af["roman"]["wcs_l2"]
    return _wcs_cache[file]


def covering(ra, dec, margin=60, prog=1059):
    """Detector-exposures whose footprint contains (ra, dec) with the pixel at least `margin` px from the detector edge.
    Returns DataFrame rows with added columns xdet, ydet."""
    d = index(prog)
    out = []
    for r in d.itertuples():
        P = r.poly
        X, Y = local_xy(P[:, 0], P[:, 1], ra, dec)
        if not _inpoly(0.0, 0.0, np.c_[X, Y]):
            continue
        w = detector_wcs(r.file)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            x, y = w.invert(ra, dec)
        if np.isfinite(x) and margin <= x <= NXD - 1 - margin and margin <= y <= NXD - 1 - margin:
            out.append(dict(file=r.file, key_cal=r.key_cal, filt=r.filt, det=r.det, start=r.start, exptime=r.exptime, xdet=float(x), ydet=float(y)))
    return pd.DataFrame(out)
