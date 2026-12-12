"""Task 8: self-contained HTTP-range reader for chosen arrays of a Roman L2 *_cal.asdf, tolerant of DISPERSED cal files.
The parent's calio.read_cal fails on prism/grism cals because their photometry keywords are null (no flux conversion: the data
stay in DN/s; flat_field, source_catalog and tweakreg are SKIPPED for dispersed exposures) and the header is in YAML flow style.
Here those keywords are optional; pointing keywords are returned as well.  Arrays present in a dispersed cal:
data, dq, dq2, err, var_poisson, chisq, dumo (+ reference-pixel arrays).
    arr, meta = read_cal(key, names=("data", "dq", "err"))
Self-test against a full asdf read: python spec_calio.py <key> --full"""
import io, re, struct, sys, numpy as np, requests, yaml
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}
_s = None
def _sess():
    global _s
    if _s is None: _s = requests.Session(); _s.headers.update(UA)
    return _s
def _rng(key, a, b, tries=5):
    for k in range(tries):
        try:
            r = _sess().get(B + key, headers={"Range": "bytes=%d-%d" % (a, b)}, timeout=600); r.raise_for_status(); return r.content
        except Exception as e:
            err = e
    raise err
def _lz4_asdf(buf, usize):
    import lz4.block
    out = bytearray(); i = 0
    while i < len(buf):
        n = struct.unpack(">I", buf[i:i + 4])[0]; i += 4
        out += lz4.block.decompress(buf[i:i + n]); i += n
    return bytes(out[:usize])
def read_cal(key, names=("data", "dq", "err"), head_bytes=300000):
    head = _rng(key, 0, head_bytes - 1); i = head.find(b"\n...\n")
    if i < 0: head = _rng(key, 0, 4 * head_bytes - 1); i = head.find(b"\n...\n")
    y = head[:i].decode("latin1"); src = {}; dt = {}; shp = {}
    for nm in names:
        g = re.search(r"\n  %s: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)" % nm, y).group(1)
        src[nm] = int(re.search(r"source: (\d+)", g).group(1)); dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
        shp[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
    def val(pat, cast=str):
        m = re.search(pat, y)
        try: return cast(m.group(1))
        except Exception: return None
    meta = dict(conversion_megajanskys=val(r"conversion_megajanskys: ([-\d.eE+]+)", float), pixel_area=val(r"pixel_area: ([-\d.eE+]+)", float),
                start=val(r"start_time: !time/time-1\.\d\.\d (\S+)"), exptime=val(r"effective_exposure_time: ([-\d.eE+]+)", float), detector=val(r"detector: (WFI\d\d)"),
                element=val(r"optical_element: (\w+)"), ra_ref=val(r"ra_ref: ([-\d.eE+]+)", float), dec_ref=val(r"dec_ref: ([-\d.eE+]+)", float), roll_ref=val(r"roll_ref: ([-\d.eE+]+)", float),
                ma_table=val(r"ma_table_name: (\w+)"))
    meta["njy_per_pix"] = meta["conversion_megajanskys"] * meta["pixel_area"] * 1e15 if meta["conversion_megajanskys"] and meta["pixel_area"] else None   # None for dispersed (DN/s)
    size = int(_sess().head(B + key, timeout=60).headers["Content-Length"])
    tail = _rng(key, size - 4096, size - 1); j = tail.rfind(b"#ASDF BLOCK INDEX"); offs = yaml.safe_load(tail[j:].decode().split("\n", 2)[2])
    out = {}
    for nm in names:
        o = offs[src[nm]]; h = _rng(key, o, o + 53); assert h[:4] == b"\xd3BLK"
        hs = struct.unpack(">H", h[4:6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        raw = _rng(key, o + 6 + hs, o + 6 + hs + used - 1); comp = comp.rstrip(b"\x00")
        if comp == b"lz4": raw = _lz4_asdf(raw, dsize)
        elif comp == b"zlib":
            import zlib; raw = zlib.decompress(raw)
        elif comp != b"": raise RuntimeError("compression %r not handled" % comp)
        out[nm] = np.frombuffer(raw, dtype=np.dtype(dt[nm]).newbyteorder("<")).reshape(shp[nm])
    return out, meta
if __name__ == "__main__":
    import time, asdf
    key = sys.argv[1]; t = time.time(); a, m = read_cal(key); print("partial read %.1f s" % (time.time() - t), {k: (v.shape, str(v.dtype)) for k, v in a.items()}, m)
    print("data median %.4f DN/s ; dq nonzero fraction %.4f" % (np.nanmedian(a["data"][::7, ::7]), np.mean(a["dq"][::7, ::7] > 0)))
    if "--full" in sys.argv:
        full = requests.get(B + key, headers=UA, timeout=900).content
        with asdf.open(io.BytesIO(full)) as af:
            for k in a: print(k, "identical to full read:", bool(np.array_equal(np.asarray(af["roman"][k]), a[k], equal_nan=True)))
