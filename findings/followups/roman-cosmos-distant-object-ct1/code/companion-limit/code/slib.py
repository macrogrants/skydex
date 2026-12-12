"""Helpers for the satellite/companion search: partial (HTTP range) reads of Roman L2 cal files.
The L2 `data` array (float32, 4088x4088) is stored as an lz4 ASDF block made of independent 4 MiB chunks, so a band of rows can be
read with a few range requests (about 4 MB per 256 rows) instead of the whole 207 MB file. Nothing identifying is sent; plain GETs.
Units returned: nJy per pixel (data * conversion_megajanskys * pixel_area * 1e15)."""
import io, os, re, struct, json, time, warnings, numpy as np, requests
warnings.simplefilter("ignore")
import lz4.block, asdf
B = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "python-requests"}
_s = requests.Session(); _s.headers.update(UA)
NX = 4088; CH = 1 << 22

def _get(url, a, b):
    for attempt in range(6):
        try:
            r = _s.get(url, headers={"Range": "bytes=%d-%d" % (a, b)}, timeout=300); r.raise_for_status(); return r.content
        except Exception as e:
            if attempt == 5: raise
            time.sleep(2 + 3 * attempt)

def open_cal(prog, name, hdrcache=None):
    """name like r0104903003001001002_0003_wfi03_f062. Returns dict with url, tree text, block offsets, array->block map, scale, wcs."""
    url = B + "roman/public/%s/L2/%s_cal.asdf" % (prog, name)
    if hdrcache and os.path.exists(hdrcache):
        return json.load(open(hdrcache)) | {"url": url}
    h = _s.head(url, timeout=120); h.raise_for_status(); n = int(h.headers["Content-Length"])
    tail = _get(url, n - 2048, n - 1); i = tail.rfind(b"#ASDF BLOCK INDEX"); offs = [int(x) for x in re.findall(rb"\n- (\d+)", tail[i:])]
    tree = _get(url, 0, offs[0] - 1).decode("latin1")
    src = {m.group(1): int(m.group(2)) for m in re.finditer(r"\n  (\w+): !core/ndarray-1\.\d\.\d\n    source: (\d+)", tree)}
    f = lambda k: float(re.search(r"photometry: \{[^}]*?%s: ([-+0-9.eE]+)" % k, tree, re.S).group(1))
    d = dict(n=n, offs=offs, src=src, tree_len=offs[0], scale=f("conversion_megajanskys") * f("pixel_area") * 1e15)
    if hdrcache: json.dump(d, open(hdrcache, "w"))
    return d | {"url": url}

def _chunks(c, blk):
    """offsets (within file) and compressed sizes of the lz4 chunks of block index blk (walks the 4-byte chunk headers)"""
    o = c["offs"][blk]; hd = _get(c["url"], o, o + 53); hs = struct.unpack(">H", hd[4:6])[0]; flags, comp, alloc, used, dsz = struct.unpack(">I4sQQQ", hd[6:38])
    assert comp[:3] == b"lz4"; p = o + 6 + hs; end = p + used; out = []
    first = _get(c["url"], p, p + 3); c0 = struct.unpack(">I", first)[0]; nchunk = int(np.ceil(dsz / CH))
    # incompressible float data: all full chunks have the same size; verify by reading the header at the guessed position, else walk
    guess = [p + k * (c0 + 4) for k in range(nchunk)]; ok = True
    if nchunk > 2:
        k = nchunk - 2; h2 = _get(c["url"], guess[k], guess[k] + 7); ok = struct.unpack(">I", h2[:4])[0] == c0 and struct.unpack("<I", h2[4:8])[0] == CH
    if ok:
        sizes = [c0] * (nchunk - 1) + [end - guess[-1] - 4]; return list(zip(guess, sizes)), dsz
    q = p
    while q < end:
        sz = struct.unpack(">I", _get(c["url"], q, q + 3))[0]; out.append((q, sz)); q += 4 + sz
    return out, dsz

def read_rows(c, key, ya, yb, dtype=np.float32):
    """rows [ya, yb) of array `key` (full width)."""
    blk = c["src"][key]; ck = c.setdefault("_ck", {})
    if key not in ck: ck[key] = _chunks(c, blk)
    chunks, dsz = ck[key]; isz = np.dtype(dtype).itemsize; b0 = ya * NX * isz; b1 = yb * NX * isz; k0 = b0 // CH; k1 = (b1 - 1) // CH
    a = chunks[k0][0]; b = chunks[k1][0] + 4 + chunks[k1][1] - 1; raw = _get(c["url"], a, b); buf = b""; p = 0
    for k in range(k0, k1 + 1):
        sz = struct.unpack(">I", raw[p:p + 4])[0]; buf += lz4.block.decompress(raw[p + 4:p + 4 + sz]); p += 4 + sz
    off = b0 - k0 * CH
    return np.frombuffer(buf[off:off + (yb - ya) * NX * isz], dtype=dtype).reshape(yb - ya, NX).copy()

def read_block(c, key, dtype, shape):
    blk = c["src"][key]; o = c["offs"][blk]; e = c["offs"][blk + 1] if blk + 1 < len(c["offs"]) else c["n"]
    raw = _get(c["url"], o, e - 1); hs = struct.unpack(">H", raw[4:6])[0]; flags, comp, alloc, used, dsz = struct.unpack(">I4sQQQ", raw[6:38]); p = 6 + hs; end = p + used; buf = []
    while p < end:
        sz = struct.unpack(">I", raw[p:p + 4])[0]; buf.append(lz4.block.decompress(raw[p + 4:p + 4 + sz])); p += 4 + sz
    return np.frombuffer(b"".join(buf), dtype=dtype).reshape(shape)

def get_wcs(prog, name, cachedir):
    """gwcs object from the small _wcs.asdf file (cached on disk)"""
    f = "%s/%s_wcs.asdf" % (cachedir, name)
    if not os.path.exists(f):
        os.makedirs(cachedir, exist_ok=True); r = _s.get(B + "roman/public/%s/L2/%s_wcs.asdf" % (prog, name), timeout=120); r.raise_for_status(); open(f, "wb").write(r.content)
    af = asdf.open(f); return af, af["roman"]["wcs_l2"]

def read_sparse(c, key, rowranges, dtype=np.float32):
    """full-size array (NaN outside) holding every lz4 chunk that overlaps any of the [ya, yb) row ranges; each chunk fetched once"""
    blk = c["src"][key]; chunks, dsz = _chunks(c, blk); isz = np.dtype(dtype).itemsize; need = set()
    for ya, yb in rowranges:
        ya = max(int(ya), 0); yb = min(int(yb), NX)
        if yb > ya: need |= set(range((ya * NX * isz) // CH, ((yb * NX * isz) - 1) // CH + 1))
    flat = np.full(NX * NX, np.nan, dtype=dtype); nb = 0
    for k in sorted(need):
        raw = _get(c["url"], chunks[k][0], chunks[k][0] + 4 + chunks[k][1] - 1); nb += len(raw); buf = lz4.block.decompress(raw[4:4 + struct.unpack(">I", raw[:4])[0]])
        a = np.frombuffer(buf, dtype=np.uint8); i0 = k * CH; fb = flat.view(np.uint8); fb[i0:i0 + len(a)] = a
    return flat.reshape(NX, NX), nb
