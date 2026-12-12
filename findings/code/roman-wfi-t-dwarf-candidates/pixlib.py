"""Pixel-level tools: partial reads of Roman L2 cal images from the public bucket, local sky->pixel transforms from the
exposure catalogues, forced aperture photometry, cutouts.
read_cal follows the block-reading approach already used elsewhere in this project (code/dwarfgal/calio.py): YAML header, block
index at the end of the file, then only the binary blocks of the wanted arrays (lz4), fetched with HTTP range requests."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ucdlib import *
import re, struct, yaml
B = "https://stpubdata.s3.amazonaws.com/"
_s = None


def _sess():
    global _s
    if _s is None: _s = requests.Session(); _s.headers.update(UA)
    return _s


def _rng(key, a, b, tries=5):
    err = None
    for k in range(tries):
        try:
            r = _sess().get(B + key, headers={"Range": "bytes=%d-%d" % (a, b)}, timeout=300); r.raise_for_status(); return r.content
        except Exception as e:
            err = e; time.sleep(2 + 3 * k)
    raise err


def _rng_par(key, a, b, nconn=2, chunk=6_000_000):
    """the byte range a..b fetched over up to nconn connections (the bucket serves about 1 MB/s per connection here)"""
    if b - a + 1 <= chunk: return _rng(key, a, b)
    from concurrent.futures import ThreadPoolExecutor
    n = min(nconn, int(np.ceil((b - a + 1) / chunk))); cuts_ = np.linspace(a, b + 1, n + 1).astype(np.int64)

    def one(i):
        err = None
        for k in range(5):
            try:
                r = requests.get(B + key, headers={"Range": "bytes=%d-%d" % (cuts_[i], cuts_[i + 1] - 1), **UA}, timeout=300); r.raise_for_status(); return r.content
            except Exception as e:
                err = e; time.sleep(2 + 3 * k)
        raise err
    with ThreadPoolExecutor(n) as ex: parts = list(ex.map(one, range(n)))
    return b"".join(parts)


def _lz4_asdf(buf, usize):
    import lz4.block
    out = bytearray(); i = 0
    while i < len(buf):
        n = struct.unpack(">I", buf[i:i + 4])[0]; i += 4
        out += lz4.block.decompress(buf[i:i + n]); i += n
    return bytes(out[:usize])


def read_cal(key, names=("data", "err", "dq"), head_bytes=300000, cache_dir=None):
    """arrays (dict) and meta of one L2 cal image; with cache_dir the result is kept as a compressed npz (data, err, dq)."""
    if cache_dir:
        fn = cache_dir + "/" + os.path.basename(key).replace("_cal.asdf", ".npz")
        if os.path.exists(fn):
            z = np.load(fn, allow_pickle=False)
            return {k: z[k] for k in names}, dict(njy_per_pix=float(z["njy_per_pix"]), exptime=float(z["exptime"]), start=str(z["start"]))
    head = _rng(key, 0, head_bytes - 1)
    i = head.find(b"\n...\n")
    if i < 0: head = _rng(key, 0, 6 * head_bytes - 1); i = head.find(b"\n...\n")
    y = head[:i].decode("latin1")
    src = {}; dt = {}; shp = {}
    for nm in names:
        m = re.search(r"\n  %s: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)" % nm, y)
        g = m.group(1); src[nm] = int(re.search(r"source: (\d+)", g).group(1)); dt[nm] = re.search(r"datatype: (\w+)", g).group(1)
        shp[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g).group(1).split(",")]
    g = lambda pat: re.search(pat, y)
    meta = dict(njy_per_pix=float(g(r"conversion_megajanskys: ([-\d.eE+]+)").group(1)) * float(g(r"pixel_area: ([-\d.eE+]+)").group(1)) * 1e15)
    m = g(r"effective_exposure_time: ([-\d.eE+]+)"); meta["exptime"] = float(m.group(1)) if m else np.nan
    m = g(r"start_time: !time/time-1\.\d\.\d (\S+)"); meta["start"] = m.group(1) if m else ""
    size = int(_sess().head(B + key, timeout=60).headers["Content-Length"])
    tail = _rng(key, size - 4096, size - 1); j = tail.rfind(b"#ASDF BLOCK INDEX")
    if j < 0: raise RuntimeError("no block index in " + key)
    offs = yaml.safe_load(tail[j:].decode().split("\n", 2)[2])
    out = {}; nbytes = 0
    for nm in names:
        o = offs[src[nm]]; h = _rng(key, o, o + 53)
        assert h[:4] == b"\xd3BLK", "bad block magic"
        hs = struct.unpack(">H", h[4:6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        t0 = time.time(); raw = _rng_par(key, o + 6 + hs, o + 6 + hs + used - 1); nbytes += used
        comp = comp.rstrip(b"\x00")
        if comp == b"lz4": raw = _lz4_asdf(raw, dsize)
        elif comp == b"zlib":
            import zlib; raw = zlib.decompress(raw)
        elif comp != b"": raise RuntimeError("compression %r not handled" % comp)
        out[nm] = np.frombuffer(raw, dtype=np.dtype(dt[nm]).newbyteorder("<")).reshape(shp[nm])
    log_query("read_cal", B + key, ",".join(names), 200, nbytes, 0)
    if cache_dir:
        os.makedirs(cache_dir, exist_ok=True)
        np.savez_compressed(fn, njy_per_pix=meta["njy_per_pix"], exptime=meta["exptime"], start=meta["start"], **{k: out[k] for k in names})
    return out, meta


def read_cal_rows(key, rows, head_bytes=300000, names=("data", "dq")):
    """Like read_cal, but only the detector rows in `rows` (list of (y0, y1), inclusive) are fetched; everything else is NaN
    (data) or 0 (dq) and meta["have"] is a boolean array over rows. An lz4 ASDF block is a chain of independently compressed
    chunks, each preceded by its 4-byte compressed size; the chain is walked with 8-byte range requests (the first 4 bytes of
    a chunk are its uncompressed size), then only the chunks that hold the wanted rows are downloaded."""
    import lz4.block
    head = _rng(key, 0, head_bytes - 1); i = head.find(b"\n...\n")
    if i < 0: head = _rng(key, 0, 6 * head_bytes - 1); i = head.find(b"\n...\n")
    y = head[:i].decode("latin1"); g = lambda pat: re.search(pat, y)
    meta = dict(njy_per_pix=float(g(r"conversion_megajanskys: ([-\d.eE+]+)").group(1)) * float(g(r"pixel_area: ([-\d.eE+]+)").group(1)) * 1e15)
    size = int(_sess().head(B + key, timeout=60).headers["Content-Length"])
    tail = _rng(key, size - 4096, size - 1); j = tail.rfind(b"#ASDF BLOCK INDEX")
    if j < 0: raise RuntimeError("no block index in " + key)
    offs = yaml.safe_load(tail[j:].decode().split("\n", 2)[2]); out = {}; nbytes = 0; nreq = 0
    for nm in names:
        m = re.search(r"\n  %s: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)" % nm, y); gg = m.group(1)
        src = int(re.search(r"source: (\d+)", gg).group(1)); dt = np.dtype(re.search(r"datatype: (\w+)", gg).group(1)).newbyteorder("<")
        shp = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", gg).group(1).split(",")]
        o = offs[src]; h = _rng(key, o, o + 53); assert h[:4] == b"\xd3BLK", "bad block magic"
        hs = struct.unpack(">H", h[4:6])[0]; flags, comp, alloc, used, dsize = struct.unpack(">I4sQQQ", h[6:38]); comp = comp.rstrip(b"\x00")
        start = o + 6 + hs; rowb = shp[1] * dt.itemsize
        arr = np.full(shp, np.nan, np.float32) if nm == "data" else np.zeros(shp, dt)
        if comp != b"lz4" or used < 3_000_000:          # small or uncompressed block: take it whole
            raw = _rng_par(key, start, start + used - 1); nbytes += used
            if comp == b"lz4": raw = _lz4_asdf(raw, dsize)
            elif comp == b"zlib":
                import zlib; raw = zlib.decompress(raw)
            arr = np.frombuffer(raw, dtype=dt).reshape(shp).copy(); out[nm] = arr
            if nm == "data": meta["have"] = np.ones(shp[0], bool)
            continue
        want = sorted((max(0, a) * rowb, (min(shp[0] - 1, b_) + 1) * rowb) for a, b_ in rows)
        pos = start; uoff = 0; chunks = []          # (file offset of compressed chunk, compressed size, uncompressed offset, uncompressed size)
        last = max(w[1] for w in want)
        while pos < start + used and uoff < last:
            hh = _rng(key, pos, pos + 7); nreq += 1; n = struct.unpack(">I", hh[:4])[0]; us = struct.unpack("<I", hh[4:8])[0]
            chunks.append((pos + 4, n, uoff, us)); pos += 4 + n; uoff += us
        need = [c for c in chunks if any(c[2] < w1 and c[2] + c[3] > w0 for w0, w1 in want)]
        buf = np.zeros(dsize, np.uint8); got = np.zeros(dsize // rowb + 1, bool)
        # contiguous runs of needed chunks are fetched in one (parallel) request
        runs = []
        for c in need:
            if runs and runs[-1][-1][0] + runs[-1][-1][1] + 4 == c[0]: runs[-1].append(c)
            else: runs.append([c])
        for run in runs:
            a0 = run[0][0]; b0 = run[-1][0] + run[-1][1] - 1; raw = _rng_par(key, a0, b0); nbytes += len(raw)
            for c in run:
                d = lz4.block.decompress(raw[c[0] - a0:c[0] - a0 + c[1]]); buf[c[2]:c[2] + len(d)] = np.frombuffer(d, np.uint8)
                r0 = int(np.ceil(c[2] / rowb)); r1 = (c[2] + c[3]) // rowb; got[r0:r1] = True         # rows wholly inside this chunk
        full = np.frombuffer(buf.tobytes(), dtype=dt).reshape(shp)
        # rows split across two chunks are complete only if both chunks were fetched
        cov = np.zeros(dsize + 1, np.int8)
        for c in need: cov[c[2]] += 1; cov[c[2] + c[3]] -= 1
        covb = np.cumsum(cov)[:-1] > 0; have = covb.reshape(shp[0], rowb).all(axis=1)
        if nm == "data":
            arr[have] = full[have]; meta["have"] = have
        else:
            arr[have] = full[have]
        out[nm] = arr
    log_query("read_cal_rows", B + key, "%d chunk headers" % nreq, 200, nbytes, 0); meta["nbytes"] = nbytes
    return out, meta


def local_xy(cat, det, ra, dec, rmax=90.0, nmin=8):
    """Pixel position of (ra, dec) on detector det of one exposure from a local affine fit to that exposure's own catalogue
    (sources within rmax arcsec, S/N > 10). Returns x, y, n_used, rms_pix; NaN if fewer than nmin sources."""
    c = cat[(cat.det == det)]
    xi, eta = tan_project(c.ra_psf.values, c.dec_psf.values, ra, dec)
    m = (np.hypot(xi, eta) < rmax) & np.isfinite(c.x_psf.values) & np.isfinite(xi) & ((c.psf_flux / c.psf_flux_err).values > 10)
    if m.sum() < nmin:
        m = (np.hypot(xi, eta) < 2.5 * rmax) & np.isfinite(c.x_psf.values) & np.isfinite(xi) & ((c.psf_flux / c.psf_flux_err).values > 10)
        if m.sum() < nmin: return np.nan, np.nan, int(m.sum()), np.nan
    A = np.c_[np.ones(m.sum()), xi[m], eta[m]]; X = c.x_psf.values[m]; Y = c.y_psf.values[m]; sel = np.ones(m.sum(), bool)
    for _ in range(3):
        px = np.linalg.lstsq(A[sel], X[sel], rcond=None)[0]; py = np.linalg.lstsq(A[sel], Y[sel], rcond=None)[0]
        r = np.hypot(X - A @ px, Y - A @ py); s = max(1.4826 * np.median(r[sel]), 0.02)
        sel = r < 3 * s
        if sel.sum() < nmin: break
    return float(px[0]), float(py[0]), int(sel.sum()), float(np.sqrt(np.mean(r[sel] ** 2))), (px, py)


def tie_xy(u, v, X, Y, rmax=100.0, nmin=12):
    """Pixel position of the origin of the (u, v) tangent plane (arcsec, centred on the target at its master-catalogue
    position) from master-catalogue objects matched to this exposure's own catalogue rows: quadratic fit of pixel (X, Y)
    against (u, v) within rmax (the detector's distortion is not affine over 100 arcsec: an affine fit leaves 0.2-0.3 px),
    3-sigma clipped. Tying master positions directly to pixels removes the exposure's own WCS zero-point error.
    Returns x, y, n_used, rms_pix, (px, py) with the constant and linear terms; NaN if fewer than nmin pairs."""
    m = (np.hypot(u, v) < rmax) & np.isfinite(X) & np.isfinite(u)
    if m.sum() < nmin:
        m = (np.hypot(u, v) < 2 * rmax) & np.isfinite(X) & np.isfinite(u)
        if m.sum() < nmin: return np.nan, np.nan, int(m.sum()), np.nan, None
    u = u[m]; v = v[m]; X = X[m]; Y = Y[m]
    A = np.c_[np.ones(len(u)), u, v, u * u, u * v, v * v]; sel = np.ones(len(u), bool)
    for _ in range(4):
        px = np.linalg.lstsq(A[sel], X[sel], rcond=None)[0]; py = np.linalg.lstsq(A[sel], Y[sel], rcond=None)[0]
        r = np.hypot(X - A @ px, Y - A @ py); s_ = max(1.4826 * np.median(r[sel]), 0.02)
        new = r < 3 * s_
        if new.sum() < nmin or (new == sel).all(): break
        sel = new
    return float(px[0]), float(py[0]), int(sel.sum()), float(np.sqrt(np.mean(r[sel] ** 2))), (px[:3], py[:3])


def aper_sum(img, x, y, r, os_=7):
    """sum in a circular aperture of radius r (pixels) centred at (x, y) with sub-pixel sampling; (x, y) zero-based, pixel centres at integers"""
    x0 = int(np.floor(x - r - 1)); x1 = int(np.ceil(x + r + 1)); y0 = int(np.floor(y - r - 1)); y1 = int(np.ceil(y + r + 1))
    if x0 < 0 or y0 < 0 or x1 >= img.shape[1] or y1 >= img.shape[0]: return np.nan, 0.0
    sub = img[y0:y1 + 1, x0:x1 + 1]
    o = (np.arange(os_) + 0.5) / os_ - 0.5
    yy = (np.arange(y0, y1 + 1)[:, None] + o[None, :]).ravel(); xx = (np.arange(x0, x1 + 1)[:, None] + o[None, :]).ravel()
    wy = ((yy[:, None] - y) ** 2 + (xx[None, :] - x) ** 2 <= r * r).astype(float)
    wgt = wy.reshape(y1 - y0 + 1, os_, x1 - x0 + 1, os_).mean(axis=(1, 3))
    return float(np.nansum(sub * wgt) if np.isfinite(sub[wgt > 0]).all() else np.nan), float(wgt.sum())


def forced_aper(img, x, y, radii, ann=(22.0, 26.0)):
    """Forced aperture fluxes (image units x pixels) with a local annulus background (sigma-clipped median) and an empirical
    per-aperture noise from the annulus pixel scatter (MAD), scaled by sqrt(aperture area). Annulus radii in pixels
    (22-26 px = 2.4-2.9 arcsec, the catalogue's own annulus)."""
    h = int(ann[1] + 3); xi = int(round(x)); yi = int(round(y))
    if xi - h < 0 or yi - h < 0 or xi + h >= img.shape[1] or yi + h >= img.shape[0]: return None
    sub = img[yi - h:yi + h + 1, xi - h:xi + h + 1].astype(float)
    yy, xx = np.mgrid[0:sub.shape[0], 0:sub.shape[1]]; rr = np.hypot(xx - (x - xi + h), yy - (y - yi + h))
    a = sub[(rr >= ann[0]) & (rr < ann[1])]; a = a[np.isfinite(a)]
    if len(a) < 50: return None
    med = np.median(a); sig = mad_sigma(a)
    for _ in range(3):
        k = np.abs(a - med) < 3 * sig
        med = np.median(a[k]); sig = mad_sigma(a[k])
    out = dict(bkg=med, sig_pix=sig)
    for r in radii:
        s, area = aper_sum(sub - med, x - xi + h, y - yi + h, r)
        out["f%.1f" % r] = s; out["e%.1f" % r] = sig * np.sqrt(area) * np.sqrt(1 + area / max(k.sum(), 1))
    return out


def cutout(img, x, y, half):
    xi = int(round(x)); yi = int(round(y)); out = np.full((2 * half + 1, 2 * half + 1), np.nan, np.float32)
    y0 = max(yi - half, 0); y1 = min(yi + half + 1, img.shape[0]); x0 = max(xi - half, 0); x1 = min(xi + half + 1, img.shape[1])
    if y1 > y0 and x1 > x0: out[y0 - (yi - half):y1 - (yi - half), x0 - (xi - half):x1 - (xi - half)] = img[y0:y1, x0:x1]
    return out, (x - xi + half, y - yi + half)


def in_quad(poly, ra, dec, margin_arcsec=0.0):
    """points inside a convex quadrilateral footprint (4x2 array of ra, dec in deg) and at least margin from every edge"""
    ra = np.atleast_1d(ra); dec = np.atleast_1d(dec)
    c0 = poly.mean(0); xq, yq = tan_project(poly[:, 0], poly[:, 1], c0[0], c0[1]); xp, yp = tan_project(ra, dec, c0[0], c0[1])
    with np.errstate(invalid="ignore"):
        far = ~np.isfinite(xp) | (np.hypot(xp, yp) > 3600.0)
    d = np.full(len(ra), np.inf); sgn = 0
    area = 0.5 * np.sum(xq * np.roll(yq, -1) - np.roll(xq, -1) * yq); s = 1.0 if area > 0 else -1.0
    for k in range(4):
        x1, y1 = xq[k], yq[k]; x2, y2 = xq[(k + 1) % 4], yq[(k + 1) % 4]
        L = np.hypot(x2 - x1, y2 - y1)
        dist = s * ((x2 - x1) * (yp - y1) - (y2 - y1) * (xp - x1)) / L          # positive inside
        d = np.minimum(d, dist)
    d[far] = -np.inf
    return d >= margin_arcsec
