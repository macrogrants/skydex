import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Pixel cutouts via HTTP range requests from L2 _cal.asdf (no full download).
# Adapted from code/trapezium/l2cut.py fetch_cutout (project helper, pattern after code/lmc/calcut.py).
import re, struct, time
import requests, lz4.block
import numpy as np
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "sky-gaiadr4eclipticspec/1.0"}
NXD = 4088
CHUNK = 4 * 1024 * 1024
_s = requests.Session(); _s.headers.update(UA)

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
    if not ok:
        off = start
        for k in range(k0):
            L = struct.unpack(">I", http_range(key, off, off + 3))[0]
            off += 4 + L
    out = []; need = (k1 - k0 + 1)
    buf = http_range(key, off, min(off + need * (4 + int(1.05 * L0)) + 64, start + used - 1))
    p = 0
    for k in range(k0, k1 + 1):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        if p + 4 + L > len(buf):
            buf += http_range(key, off + len(buf), off + p + 4 + L - 1)
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L])); p += 4 + L
    return b"".join(out)

def _read_block_all(key, off):
    start, comp, used, datasz = _block_header(key, off)
    buf = http_range(key, start, start + used - 1)
    if comp[:3] != b"lz4": return buf
    out = []; p = 0
    while p < len(buf):
        L = struct.unpack(">I", buf[p:p + 4])[0]
        out.append(lz4.block.decompress(buf[p + 4:p + 4 + L])); p += 4 + L
    return b"".join(out)

def fetch_cutout(key, xc, yc, half=40, want_dq=False):
    head = http_range(key, 0, 120000)
    i = head.find(b"\xd3BLK"); tail = None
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
    return out
