"""Pixel access to Roman L2 cal images by HTTP range requests (no full 206 MB download).

A cal.asdf stores each array as an lz4 block made of independently compressed 4 MiB chunks
([4-byte big-endian chunk length][lz4 block with 4-byte little-endian raw size]...).  cutout() reads the block index
at the end of the file, hops over the chunk headers (8 bytes each) and downloads only the chunks holding the wanted
rows: about 4-8 MB for the science array instead of the whole file.  The gwcs comes from the 51 kB _wcs.asdf.
Anonymous public bucket, generic client name, read only."""
import os, re, struct, io, numpy as np, requests, lz4.block
B = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session(); _s.headers["User-Agent"] = "astro-catalog-client/1.0"
CH = 1 << 22
_meta = {}


def _rng(key, a, b, tries=5):
    for k in range(tries):
        try:
            r = _s.get(B + key, headers={"Range": f"bytes={a}-{b}"}, timeout=120)
            if r.status_code in (200, 206):
                return r.content
        except Exception:
            pass
    raise IOError(f"range read failed: {key} {a}-{b}")


def meta(key):
    """Block offsets and the block number of each top-level array."""
    if key in _meta:
        return _meta[key]
    r = _s.get(B + key, headers={"Range": "bytes=-3000"}, timeout=120); r.raise_for_status()
    tail = r.content; i = tail.find(b"#ASDF BLOCK INDEX")
    offs = [int(x) for x in re.findall(rb"\n- (\d+)", tail[i:])]
    head = _rng(key, 0, min(offs[0] + 10, 400000)).decode("utf8", "replace")
    src = {m.group(1): (int(m.group(2)), m.group(3), [int(v) for v in m.group(4).split(",")])
           for m in re.finditer(r"\n  (\w+): !core/ndarray-[\d.]+\n    source: (\d+)\n    datatype: (\w+)\n    byteorder: little\n    shape: \[([\d, ]+)\]", head)}
    _meta[key] = (offs, src)
    if len(_meta) > 400:
        _meta.pop(next(iter(_meta)))
    return _meta[key]


def read_rows(key, name, y0, y1):
    """Rows y0..y1 (inclusive) of the 2-D array `name`."""
    offs, src = meta(key); blk, dt, shape = src[name]
    dt = np.dtype(dt); W = shape[1]; rowb = W * dt.itemsize
    c0 = (y0 * rowb) // CH; c1 = ((y1 + 1) * rowb - 1) // CH
    pos = offs[blk] + 6 + struct.unpack(">H", _rng(key, offs[blk] + 4, offs[blk] + 5))[0]
    buf = b""
    for c in range(c1 + 1):
        n = struct.unpack(">I", _rng(key, pos, pos + 3))[0]
        if c >= c0:
            buf += lz4.block.decompress(_rng(key, pos + 4, pos + 4 + n - 1))
        pos += 4 + n
    a = c0 * CH
    out = np.frombuffer(buf[y0 * rowb - a:(y1 + 1) * rowb - a], dtype=dt).reshape(y1 - y0 + 1, W)
    return out


def cutout(key, x, y, half=40, names=("data", "dq")):
    """Stamp of half-size `half` around pixel (x, y) (0-based, x = column).  Missing area is NaN / 0xFFFFFFFF."""
    offs, src = meta(key); H, W = src["data"][2]
    ix, iy = int(round(x)), int(round(y))
    y0, y1, x0, x1 = max(iy - half, 0), min(iy + half, H - 1), max(ix - half, 0), min(ix + half, W - 1)
    out = {"org": (ix - half, iy - half)}
    if y0 > y1 or x0 > x1:
        return None
    for nm in names:
        rows = read_rows(key, nm, y0, y1)[:, x0:x1 + 1]
        if nm.startswith("dq"):
            s = np.full((2 * half + 1, 2 * half + 1), 0xFFFFFFFF, np.uint32)
        else:
            s = np.full((2 * half + 1, 2 * half + 1), np.nan, np.float32)
        s[y0 - (iy - half):y1 - (iy - half) + 1, x0 - (ix - half):x1 - (ix - half) + 1] = rows
        out[nm] = s
    return out


_wcs = {}


def wcs(key_cal, cache_dir=None):
    """gwcs of an exposure from its _wcs.asdf (kept on disk if cache_dir is given: 51 kB each)."""
    import asdf
    k = key_cal.replace("_cal.asdf", "_wcs.asdf")
    if k in _wcs:
        return _wcs[k]
    p = os.path.join(cache_dir, os.path.basename(k)) if cache_dir else None
    if p and os.path.exists(p):
        raw = open(p, "rb").read()
    else:
        r = _s.get(B + k, timeout=120); r.raise_for_status(); raw = r.content
        if p:
            os.makedirs(cache_dir, exist_ok=True); open(p, "wb").write(raw)
    af = asdf.open(io.BytesIO(raw)); w = af["roman"]["wcs_l2"]
    _wcs[k] = w
    if len(_wcs) > 300:
        _wcs.pop(next(iter(_wcs)))
    return w


def sky2pix(w, ra, dec):
    x, y = w.invert(np.atleast_1d(ra), np.atleast_1d(dec))
    return np.asarray(x, float), np.asarray(y, float)
