"""Task 8 (T03): reduce a Roman Level-1 prism exposure (uncal, raw up-the-ramp reads; only product available for the
program-1062 prism exposures, served by MAST, not in the public bucket) to a count-rate image.
usage: spec_uncal_rate.py <name without _uncal.asdf> [...]     e.g. r0106202001001004002_0001_wfi01_prism
The 2 GB file is streamed from MAST (anonymous download API) straight into memory, never written to disk.
Reduction (deliberately simple; no CRDS dark, linearity or flat is applied, which is stated in the report):
  1. reference-pixel correction per read: for each of the 32 amplifier channels (128 columns) the mean of the 4+4 reference rows
     (top and bottom, odd and even columns separately) is subtracted; then per row the smoothed (+-8 rows) mean of the 4+4 reference columns.
  2. jump (cosmic-ray) repair: read-to-read differences; a difference deviating from the pixel's median difference by more than
     6 x 1.4826 MAD (floor 30 DN) is replaced by the median difference.
  3. slope: uniform-weight least-squares line through the repaired ramp (reads are equally spaced: SP_DIAGNOSTIC, 5.14 s) -> DN/s.
  Saturation: a pixel whose raw value exceeds 60000 DN in any read keeps only the reads before that (flagged in 'nsat').
Output: work/transients2/spec/rate/<name>_rate.npz  (rate float32 [4088x4088 science pixels, DN/s], ngood int8 = reads used,
        njump int8, plus the header fields needed later).  Raw data are not kept."""
import sys, os, re, struct, time, numpy as np, requests, lz4.block
O = "work/transients2/spec/rate"; os.makedirs(O, exist_ok=True)
UA = {"User-Agent": "python-requests"}
MAST = "https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:ROMAN/product/%s_uncal.asdf"

def stream_uncal(name):
    """returns (yaml header text, data uint16 [nread,4096,4096])"""
    for attempt in range(4):
        try:
            r = requests.get(MAST % name, headers=UA, stream=True, timeout=600); r.raise_for_status()
            it = r.iter_content(1 << 22); buf = bytearray()
            def need(n):
                while len(buf) < n:
                    buf.extend(next(it))
            need(400000); i = buf.find(b"\n...\n"); y = bytes(buf[:i]).decode("latin1")
            m = re.search(r"\n  data: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", y); g = m.group(1)
            assert int(re.search(r"source: (\d+)", g).group(1)) == 0 and "uint16" in g
            shp = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
            j = buf.find(b"\xd3BLK", i); need(j + 54)
            hs = struct.unpack(">H", buf[j + 4:j + 6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", buf[j + 6:j + 38])
            assert comp.rstrip(b"\x00") == b"lz4" and dsize == shp[0] * shp[1] * shp[2] * 2
            del buf[:j + 6 + hs]
            out = np.empty(dsize, np.uint8); pos = 0; got = 0; t0 = time.time()
            while got < used:
                need(4); n = struct.unpack(">I", buf[:4])[0]; need(4 + n)
                d = lz4.block.decompress(bytes(buf[4:4 + n])); out[pos:pos + len(d)] = np.frombuffer(d, np.uint8); pos += len(d)
                del buf[:4 + n]; got += 4 + n
            r.close()
            assert pos == dsize
            print("  %s: %.0f MB in %.0f s" % (name, used / 1e6, time.time() - t0), flush=True)
            return y, out.view("<u2").reshape(shp)
        except Exception as e:
            print("  retry", name, repr(e)[:200], flush=True); err = e; time.sleep(5)
    raise err

def refpix(c):
    """c: float32 [nread, 4096, 4096] in place"""
    nr = c.shape[0]
    for a in range(32):
        s = slice(a * 128, (a + 1) * 128)
        for par in (0, 1):
            cols = np.arange(a * 128 + par, (a + 1) * 128, 2)
            ref = np.concatenate([c[:, :4, cols], c[:, -4:, cols]], axis=1).reshape(nr, -1)
            c[:, :, cols] -= np.median(ref, axis=1)[:, None, None]
    side = np.concatenate([c[:, :, :4], c[:, :, -4:]], axis=2).mean(axis=2)          # [nread, 4096]
    k = np.ones(17) / 17.0
    for i in range(nr): c[i] -= np.convolve(np.pad(side[i], 8, mode="edge"), k, mode="valid")[:, None]

def reduce(name):
    dest = "%s/%s_rate.npz" % (O, name)
    if os.path.exists(dest): print("exists", dest); return
    y, raw = stream_uncal(name)
    g = lambda pat, cast=float: (cast(re.search(pat, y).group(1)) if re.search(pat, y) else None)
    ft = g(r"frame_time: ([-\d.eE+]+)"); nread = raw.shape[0]
    rp = re.search(r"read_pattern:((?:\n    - .*|\n      .*| \[.*)+)", y)
    meta = dict(frame_time=ft, start=g(r"exposure:(?:.|\n)*?start_time: !time/time-1\.\d\.\d (\S+)", str), ra_ref=g(r"ra_ref: ([-\d.eE+]+)"), dec_ref=g(r"dec_ref: ([-\d.eE+]+)"),
                roll_ref=g(r"roll_ref: ([-\d.eE+]+)"), v2_ref=g(r"v2_ref: ([-\d.eE+]+)"), v3_ref=g(r"v3_ref: ([-\d.eE+]+)"), s_region=g(r"s_region: (POLYGON[^,}\n]+)", str),
                detector=g(r"detector: (WFI\d\d)", str), element=g(r"optical_element: (\w+)", str), ma_table=g(r"ma_table_name: (\S+)", str),
                read_pattern=(rp.group(0)[:400] if rp else ""), nread=nread)
    t0 = time.time()
    rate = np.zeros((4096, 4096), np.float32); ngood = np.zeros((4096, 4096), np.int8); njump = np.zeros((4096, 4096), np.int8)
    c = raw.astype(np.float32); sat = raw > 60000; del raw
    refpix(c)
    kk = np.arange(nread, dtype=np.float32)
    for r0 in range(0, 4096, 256):
        blk = c[:, r0:r0 + 256, :]; sb = sat[:, r0:r0 + 256, :]
        d = np.diff(blk, axis=0)                                            # [nread-1, 256, 4096]
        firstsat = np.where(sb.any(axis=0), sb.argmax(axis=0), nread)       # first saturated read index
        med = np.median(d, axis=0); mad = 1.4826 * np.median(np.abs(d - med), axis=0)
        thr = np.maximum(6 * mad, 30.0); jump = np.abs(d - med) > thr
        d = np.where(jump, med, d)
        ramp = np.concatenate([np.zeros((1,) + d.shape[1:], np.float32), np.cumsum(d, axis=0)], axis=0)
        w = (kk[:, None, None] < firstsat[None]).astype(np.float32); n = w.sum(axis=0)
        km = (w * kk[:, None, None]).sum(axis=0) / np.maximum(n, 1); dk = (kk[:, None, None] - km[None]) * w
        den = (dk * dk).sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"): sl = (dk * ramp).sum(axis=0) / den
        rate[r0:r0 + 256] = np.where(n >= 3, sl / ft, np.nan); ngood[r0:r0 + 256] = n.astype(np.int8); njump[r0:r0 + 256] = jump.sum(axis=0).clip(0, 127).astype(np.int8)
    np.savez_compressed(dest, rate=rate[4:-4, 4:-4], ngood=ngood[4:-4, 4:-4], njump=njump[4:-4, 4:-4], meta=np.array([repr(meta)]))
    print("  reduced %s in %.0f s; median rate %.3f DN/s; meta %s" % (name, time.time() - t0, np.nanmedian(rate[4:-4:7, 4:-4:7]), {k: v for k, v in meta.items() if k not in ("s_region", "read_pattern")}), flush=True)

if __name__ == "__main__":
    for n in sys.argv[1:]: reduce(n)
