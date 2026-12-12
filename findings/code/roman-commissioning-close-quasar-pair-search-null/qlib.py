"""Shared helpers for the close quasar-pair search (Roman commissioning release).
Paths are relative to the project root. Nothing here writes outside work/qsopair/."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, re, struct, threading, time
import numpy as np
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
WORK = os.path.join(ROOT, "work", "qsopair")
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "python-requests"}
NX = 4088
CHUNK = 4 * 1024 * 1024
_tls = threading.local()


def session():
    s = getattr(_tls, "s", None)
    if s is None:
        s = requests.Session(); s.headers.update(UA); _tls.s = s
    return s


def http_range(key, start=None, end=None, suffix=None, retries=6, timeout=120):
    hdr = {"Range": "bytes=-%d" % suffix} if suffix else {"Range": "bytes=%d-%d" % (start, end)}
    last = None
    for a in range(retries):
        try:
            r = session().get(BUCKET + key, headers=hdr, timeout=timeout)
            if r.status_code not in (200, 206):
                raise IOError("HTTP %d for %s" % (r.status_code, key))
            return r.content
        except Exception as e:
            last = e; time.sleep(1.5 * (a + 1))
    raise last


def http_get(key, retries=6, timeout=300):
    last = None
    for a in range(retries):
        try:
            r = session().get(BUCKET + key, timeout=timeout)
            if r.status_code != 200:
                raise IOError("HTTP %d for %s" % (r.status_code, key))
            return r.content
        except Exception as e:
            last = e; time.sleep(1.5 * (a + 1))
    raise last


# ---------------------------------------------------------------- spherical helpers
def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def radec(v):
    v = np.asarray(v)
    return np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360.0, np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1)))


def sep_arcsec(ra1, dec1, ra2, dec2):
    a, b = unit(ra1, dec1), unit(ra2, dec2)
    return np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(a - b, axis=-1) / 2, 0, 1))) * 3600.0


def attitude(ra, dec, roll):
    """Orthonormal frame at (ra, dec): x = pointing, y,z = tangent axes rotated by roll (deg, E of N)."""
    r, d, p = np.radians(ra), np.radians(dec), np.radians(roll)
    x = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
    east = np.array([-np.sin(r), np.cos(r), 0.0])
    north = np.array([-np.sin(d) * np.cos(r), -np.sin(d) * np.sin(r), np.cos(d)])
    y = np.cos(p) * north + np.sin(p) * east
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)          # columns


def tan_offsets(ra, dec, ra0, dec0):
    """Tangent-plane offsets (arcsec; +x east, +y north) of (ra, dec) from (ra0, dec0)."""
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / c
    eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / c
    return np.degrees(xi) * 3600.0, np.degrees(eta) * 3600.0


def in_poly(x, y, px, py):
    """Point-in-convex-or-simple-polygon test (ray casting) for scalars/arrays x, y."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    inside = np.zeros(x.shape, bool)
    n = len(px); j = n - 1
    for i in range(n):
        cond = ((py[i] > y) != (py[j] > y)) & (x < (px[j] - px[i]) * (y - py[i]) / (py[j] - py[i] + 1e-300) + px[i])
        inside ^= cond; j = i
    return inside


# ---------------------------------------------------------------- remote L2 strips
def _block_header(key, off):
    b = http_range(key, off, off + 53)
    assert b[:4] == b"\xd3BLK", "bad block magic"
    hs = struct.unpack(">H", b[4:6])[0]
    flags, comp, alloc, used, datasz = struct.unpack(">I4sQQQ", b[6:38])
    return off + 6 + hs, comp.rstrip(b"\x00"), used, datasz


class CalFile:
    """Lazy reader of one remote L2 cal.asdf: header, block index, and row strips of data/err/dq through
    HTTP range requests (the arrays are lz4-compressed in 4 MiB chunks; only the chunks holding the wanted
    rows are transferred)."""

    def __init__(self, key):
        self.key = key
        head = http_range(key, 0, 200000)
        i = head.find(b"\xd3BLK")
        self.tail = http_range(key, suffix=4096)
        j = self.tail.find(b"#ASDF BLOCK INDEX")
        self.offs = [int(v) for v in re.findall(rb"\n- (\d+)", self.tail[j:])]
        if i < 0:
            head = http_range(key, 0, self.offs[0] + 3); i = self.offs[0]
        y = head[:i].decode("utf8", "replace")
        self.yaml = y
        self.src = {}; self.dt = {}; self.shape = {}
        for nm in ("data", "dq", "err", "var_poisson", "var_rnoise"):
            m = re.search(r"\n  %s: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)" % nm, y)
            if not m:
                continue
            g = m.group(1)
            self.src[nm] = int(re.search(r"source: (\d+)", g).group(1))
            self.dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
            self.shape[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
        g = lambda pat: re.search(pat, y)
        self.conv = float(g(r"conversion_megajanskys: ([-\d.eE+]+)").group(1))
        self.parea = float(g(r"pixel_area: ([-\d.eE+]+)").group(1))
        self.njy_per_dn = self.conv * self.parea * 1e15
        m = g(r"start_time: !time/time-1\.\d\.\d ['\"]?([\dT:.\-]+)"); self.start = m.group(1) if m else None
        m = g(r"effective_exposure_time: ([-\d.eE+]+)"); self.exptime = float(m.group(1)) if m else np.nan
        m = g(r"epsf: (\S+)"); self.epsf = m.group(1) if m else None
        self._hdr = {}; self._chain = {}

    def _block(self, nm):
        if nm not in self._hdr:
            self._hdr[nm] = _block_header(self.key, self.offs[self.src[nm]])
        return self._hdr[nm]

    def _walk(self, nm, kmax):
        """Make sure the byte offsets and compressed lengths of chunks 0..kmax of block nm are known."""
        start, comp, used, datasz = self._block(nm)
        ch = self._chain.setdefault(nm, {0: start}); lens = self._chain.setdefault(nm + "_len", {})
        k = max(ch)
        while k <= kmax:
            if k not in lens:
                lens[k] = struct.unpack(">I", http_range(self.key, ch[k], ch[k] + 3))[0]
            ch[k + 1] = ch[k] + 4 + lens[k]; k += 1
        return ch, lens

    def chunks(self, nm, ks, threads=4):
        """Fetch and decompress chunks ks of an lz4 block (cached)."""
        import lz4.block
        from concurrent.futures import ThreadPoolExecutor
        cache = self._chain.setdefault(nm + "_cache", {})
        ks = [k for k in sorted(set(ks)) if k not in cache]
        if not ks:
            return cache
        ch, lens = self._walk(nm, max(ks))

        def one(k):
            body = http_range(self.key, ch[k] + 4, ch[k] + 4 + lens[k] - 1)
            return k, lz4.block.decompress(body)
        if len(ks) > 1 and threads > 1:
            with ThreadPoolExecutor(min(threads, len(ks))) as ex:
                for k, raw in ex.map(one, ks):
                    cache[k] = raw
        else:
            for k in ks:
                cache[k] = one(k)[1]
        return cache

    def rows(self, nm, y0, y1):
        """Rows y0..y1 inclusive of array nm, as a (y1-y0+1, NX) array (chunks fetched on demand and cached)."""
        start, comp, used, datasz = self._block(nm)
        dt = np.dtype(self.dt[nm]).newbyteorder("<"); isz = dt.itemsize
        ny, nx = self.shape[nm]
        y0 = max(0, y0); y1 = min(ny - 1, y1)
        b0, b1 = y0 * nx * isz, (y1 + 1) * nx * isz
        if comp != b"lz4":
            raw = http_range(self.key, start + b0, start + b1 - 1)
            return np.frombuffer(raw, dt).reshape(y1 - y0 + 1, nx)
        k0, k1 = b0 // CHUNK, (b1 - 1) // CHUNK
        cache = self.chunks(nm, range(k0, k1 + 1))
        raw = b"".join(cache[k] for k in range(k0, k1 + 1))
        return np.frombuffer(raw, dt, count=(b1 - b0) // isz, offset=b0 - k0 * CHUNK).reshape(y1 - y0 + 1, nx)

    def drop_cache(self):
        for k in list(self._chain):
            if k.endswith("_cache"):
                self._chain[k] = {}

    def strip(self, y0, y1, names=("data", "err", "dq")):
        return {nm: self.rows(nm, y0, y1) for nm in names if nm in self.src}
