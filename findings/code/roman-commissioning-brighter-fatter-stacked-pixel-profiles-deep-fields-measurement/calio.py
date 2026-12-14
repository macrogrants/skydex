"""HTTP range reads of selected arrays of a Roman L2 *_cal.asdf from the public
bucket (adapted from the range-read method used by the halo profile agents;
nothing touches disk). arr, meta = read_cal(key, names=("data","dq"));
arr["data"] * meta["njy_per_pix"] = nJy per pixel."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import re, struct, numpy as np, requests, yaml
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "muse-bfpixelstacksdeep/1.0"}
_s = None
def _sess():
    global _s
    if _s is None: _s = requests.Session(); _s.headers.update(UA)
    return _s
def _rng(key, a, b, tries=5):
    for k in range(tries):
        try:
            r = _sess().get(B + key, headers={"Range": "bytes=%d-%d" % (a, b)}, timeout=300); r.raise_for_status(); return r.content
        except Exception as e:
            err = e
    raise err
def _rng_par(key, a, b, nchunk=4):
    n = b - a + 1
    if n < 4_000_000 or nchunk <= 1: return _rng(key, a, b)
    from concurrent.futures import ThreadPoolExecutor
    edges = [a + (n * i) // nchunk for i in range(nchunk + 1)]
    def one(i):
        r = requests.get(B + key, headers=dict(UA, Range="bytes=%d-%d" % (edges[i], edges[i + 1] - 1)), timeout=300); r.raise_for_status(); return r.content
    def safe(i):
        for k in range(5):
            try: return one(i)
            except Exception as e: err = e
        raise err
    with ThreadPoolExecutor(nchunk) as pool: parts = list(pool.map(safe, range(nchunk)))
    return b"".join(parts)
def _lz4_asdf(buf, usize):
    import lz4.block
    out = bytearray(); i = 0
    while i < len(buf):
        n = struct.unpack(">I", buf[i:i + 4])[0]; i += 4
        out += lz4.block.decompress(buf[i:i + n]); i += n
    return bytes(out[:usize])
def read_cal(key, names=("data", "dq"), head_bytes=300000, nchunk=4):
    head = _rng(key, 0, head_bytes - 1)
    i = head.find(b"\n...\n")
    if i < 0: head = _rng(key, 0, 4 * head_bytes - 1); i = head.find(b"\n...\n")
    y = head[:i].decode("latin1")
    src = {}; dt = {}; shp = {}
    for nm in names:
        m = re.search(r"\n  %s: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)" % nm, y)
        g = m.group(1); src[nm] = int(re.search(r"source: (\d+)", g).group(1)); dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
        shp[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
    g = lambda pat: re.search(pat, y)
    meta = dict(conversion_megajanskys=float(g(r"conversion_megajanskys: ([-\d.eE+]+)").group(1)), pixel_area=float(g(r"pixel_area: ([-\d.eE+]+)").group(1)))
    meta["njy_per_pix"] = meta["conversion_megajanskys"] * meta["pixel_area"] * 1e15
    for k_, pat in (("start", r"start_time: !time/time-1\.\d\.\d (\S+)"), ("end", r"end_time: !time/time-1\.\d\.\d (\S+)"), ("exptime", r"effective_exposure_time: ([-\d.eE+]+)"),
                    ("detector", r"detector: (WFI\d\d)"), ("element", r"optical_element: (\w+)")):
        m = g(pat); meta[k_] = m.group(1) if m else None
    size = int(_sess().head(B + key, timeout=60).headers["Content-Length"])
    tail = _rng(key, size - 4096, size - 1); j = tail.rfind(b"#ASDF BLOCK INDEX")
    offs = yaml.safe_load(tail[j:].decode().split("\n", 2)[2]) if j >= 0 else None
    if offs is None: raise RuntimeError("no block index in " + key)
    out = {}
    for nm in names:
        o = offs[src[nm]]; h = _rng(key, o, o + 53)
        assert h[:4] == b"\xd3BLK", "bad block magic"
        hs = struct.unpack(">H", h[4:6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        raw = _rng_par(key, o + 6 + hs, o + 6 + hs + used - 1, nchunk)
        comp = comp.rstrip(b"\x00")
        if comp == b"lz4": raw = _lz4_asdf(raw, dsize)
        elif comp == b"zlib":
            import zlib; raw = zlib.decompress(raw)
        elif comp == b"": pass
        else: raise RuntimeError("compression %r not handled" % comp)
        out[nm] = np.frombuffer(raw, dtype=np.dtype(dt[nm]).newbyteorder("<")).reshape(shp[nm])
    return out, meta
