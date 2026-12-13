#!/usr/bin/env python3
"""Forced pixel aperture photometry on Roman L3 sky-cell coadds and Program 1036 L2
dithered exposures via HTTP Range requests (zero bulky ASDF downloads), empirical
empty-aperture noise estimation, stacked blue-veto images, and 2D PSF-convolved
elliptical Sersic vs empirical-star PSF structural fitting.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import io
import json
import math
import pathlib
import re
import struct
import threading
import time
import asdf
import lz4.block
import numpy as np
import requests
from scipy.ndimage import shift as ndi_shift
from scipy.optimize import least_squares
from scipy.signal import fftconvolve

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"
CHAIN_DIR = WORK / "chain_cache"
RO_CHAIN_DIR = PROJECT_ROOT / "work" / "highz" / "chain"

BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}
SUB_BYTES = 4194304  # 4 MiB LZ4 sub-block
L3_NX = 5000
L3_ROWB = L3_NX * 4
RADII_L3_PX = (0.20 / 0.055, 0.40 / 0.055)  # (3.638661, 7.277322)

_TLS = threading.local()
_LIT_CACHE: dict[tuple[str, int], int] = {}
_L2_META_CACHE: dict[str, dict] = {}


def get_session() -> requests.Session:
    if not hasattr(_TLS, "sess"):
        s = requests.Session()
        s.headers.update(UA)
        _TLS.sess = s
    return _TLS.sess


def http_range(key: str, a: int, b: int, tries: int = 5) -> bytes:
    last_err = None
    sess = get_session()
    for t in range(tries):
        try:
            r = sess.get(BUCKET + key, headers={"Range": f"bytes={a}-{b}"}, timeout=120)
            if r.status_code in (200, 206) and len(r.content) == (b - a + 1):
                return r.content
            if r.status_code == 404:
                raise FileNotFoundError(key)
            last_err = IOError(f"HTTP {r.status_code} len={len(r.content)}")
        except FileNotFoundError:
            raise
        except Exception as exc:
            last_err = exc
        time.sleep(0.5 + t)
    raise RuntimeError(f"Range request failed on {key} [{a}-{b}]: {last_err}")


def l3_chain(key: str) -> tuple[list[list[int]], float, list[int]]:
    """Return (blocks=[[offset, comp_len], ...], nJy_per_pixel_per_MJysr, shape) for an L3 coadd."""
    stem = os.path.basename(key)[:-5]
    own_p = CHAIN_DIR / f"{stem}.json"
    ro_p = RO_CHAIN_DIR / f"{stem}.json"
    if own_p.exists():
        j = json.loads(own_p.read_text(encoding="utf-8"))
        return j["blocks"], float(j["scale"]), j["shape"]
    if ro_p.exists():
        j = json.loads(ro_p.read_text(encoding="utf-8"))
        return j["blocks"], float(j["scale"]), j["shape"]

    first = 700000
    h = http_range(key, 0, first - 1)
    i = h.find(b"\n...\n")
    while i < 0:
        first *= 3
        h = http_range(key, 0, first - 1)
        i = h.find(b"\n...\n")
    ytxt = h[: i + 5].decode("utf-8", "replace")
    m = re.search(r"\n  data: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", ytxt)
    if not m:
        raise RuntimeError(f"Cannot locate data ndarray in {key}")
    blk = m.group(1)
    src = int(re.search(r"source: (\d+)", blk).group(1))
    shape = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", blk).group(1).split(",")]
    ps_deg = float(re.search(r"\bpixel_scale: ([-+0-9.eE]+)", ytxt).group(1))
    scale = (ps_deg * math.pi / 180.0) ** 2 * 1e15

    if src == 0:
        off = i + 5
    else:
        sess = get_session()
        sz = int(sess.head(BUCKET + key, timeout=60).headers["Content-Length"])
        tail = http_range(key, sz - 4000, sz - 1)
        j_idx = tail.rfind(b"#ASDF BLOCK INDEX")
        off = [int(v) for v in re.findall(rb"^- (\d+)", tail[j_idx:], re.M)][src]

    hd = h[off : off + 6] if (off + 6 <= len(h)) else http_range(key, off, off + 5)
    assert hd[:4] == b"\xd3BLK"
    hs = struct.unpack(">H", hd[4:6])[0]
    bh = h[off + 6 : off + 6 + hs] if (off + 6 + hs <= len(h)) else http_range(key, off + 6, off + 6 + hs - 1)
    _, comp, _, used, dsize = struct.unpack(">I4sQQQ", bh[:32])
    assert comp.rstrip(b"\0") == b"lz4" and dsize == L3_NX * L3_NX * 4
    p = off + 6 + hs
    end = p + used
    blocks = []
    while p < end:
        raw4 = h[p : p + 4] if (p + 4 <= len(h)) else http_range(key, p, p + 3)
        n_b = struct.unpack(">I", raw4)[0]
        blocks.append([p + 4, n_b])
        p += 4 + n_b

    CHAIN_DIR.mkdir(parents=True, exist_ok=True)
    tmp_p = CHAIN_DIR / f"{stem}.{threading.get_ident()}.tmp"
    tmp_p.write_text(json.dumps({"blocks": blocks, "scale": scale, "shape": shape}), encoding="utf-8")
    tmp_p.replace(own_p)
    return blocks, scale, shape


def _lit_offset(key: str, blk: list[int], ulen: int) -> int:
    nlen = (ulen - 15) // 255 + 1
    if blk[1] != 4 + 1 + nlen + ulen:
        return -1
    h = http_range(key, blk[0], blk[0] + 4 + nlen)
    if struct.unpack("<I", h[:4])[0] != ulen or h[4] != 0xF0:
        return -1
    lb = np.frombuffer(h[5 : 5 + nlen], dtype=np.uint8)
    if not (lb[:-1] == 255).all() or 15 + int(lb.sum()) != ulen:
        return -1
    return 5 + nlen


def l3_read_rows(key: str, y0: int, y1: int) -> tuple[np.ndarray, int]:
    """Read rows y0..y1 inclusive of an L3 coadd in nJy/pixel."""
    blocks, scale, _ = l3_chain(key)
    y0 = max(0, int(y0))
    y1 = min(L3_NX - 1, int(y1))
    a = y0 * L3_ROWB
    e = (y1 + 1) * L3_ROWB
    parts = []
    for b in range(a // SUB_BYTES, (e - 1) // SUB_BYTES + 1):
        ulen = min(SUB_BYTES, L3_NX * L3_NX * 4 - b * SUB_BYTES)
        lo = max(a, b * SUB_BYTES) - b * SUB_BYTES
        hi = min(e, b * SUB_BYTES + ulen) - b * SUB_BYTES
        if (key, b) not in _LIT_CACHE:
            _LIT_CACHE[(key, b)] = _lit_offset(key, blocks[b], ulen)
        off = _LIT_CACHE[(key, b)]
        if off >= 0:
            parts.append(http_range(key, blocks[b][0] + off + lo, blocks[b][0] + off + hi - 1))
        else:
            raw = http_range(key, blocks[b][0], blocks[b][0] + blocks[b][1] - 1)
            parts.append(lz4.block.decompress(raw)[lo:hi])
    arr = np.frombuffer(b"".join(parts), dtype="<f4").reshape(y1 - y0 + 1, L3_NX)
    return arr * np.float32(scale), y0


def l3_cutout(key: str, x: float, y: float, half: int = 40) -> tuple[np.ndarray, int, int]:
    """Extract (2*half+1)^2 cutout in nJy/pixel centered on nearest integer pixel to (x, y)."""
    xi, yi = int(round(x)), int(round(y))
    arr, ya = l3_read_rows(key, yi - half, yi + half)
    out = np.full((2 * half + 1, 2 * half + 1), np.nan, dtype=np.float32)
    xa, xb = max(0, xi - half), min(L3_NX - 1, xi + half)
    out[ya - (yi - half) : ya - (yi - half) + arr.shape[0], xa - (xi - half) : xb - (xi - half) + 1] = arr[:, xa : xb + 1]
    return out, xi - half, yi - half


def apmask(r_px: float, fx: float, fy: float, n: int | None = None, osamp: int = 7) -> tuple[np.ndarray, int]:
    """Exact oversampled fractional circular aperture mask of radius r_px at sub-pixel offset (fx, fy)."""
    if n is None:
        n = int(math.ceil(r_px)) + 1
    g = (np.arange((2 * n + 1) * osamp) + 0.5) / osamp - 0.5 - n
    xx, yy = np.meshgrid(g - fx, g - fy)
    m = ((xx * xx + yy * yy) <= r_px * r_px).reshape(2 * n + 1, osamp, 2 * n + 1, osamp).mean(axis=(1, 3))
    return m, n


def strip_forced_measure(
    arr: np.ndarray,
    y0: int,
    x: float,
    y: float,
    radii_px: tuple[float, ...] = RADII_L3_PX,
    half_rows: int = 9,
    xhalf: int = 400,
    excl: float = 20.0,
) -> dict[float, tuple[float, float, int, float, float]]:
    """Measure local-background-subtracted aperture sums + empirical MAD error along the same rows."""
    xi, yi = int(round(x)), int(round(y))
    st = np.full((2 * half_rows + 1, arr.shape[1]), np.nan, dtype=np.float32)
    r_start = y0 - (yi - half_rows)
    st[r_start : r_start + arr.shape[0]] = arr
    cy = half_rows
    nx = arr.shape[1]
    out = {}
    for r in radii_px:
        m, n = apmask(r, x - xi, y - yi)
        if n > half_rows or xi - n < 0 or xi + n >= nx:
            out[r] = (float("nan"), float("nan"), 0, float("nan"), 0.0)
            continue
        q = st[cy - n : cy + n + 1, xi - n : xi + n + 1]
        valid = np.isfinite(q)
        fv = float((m * valid).sum() / m.sum())
        s = float(np.nansum(q * m)) if fv >= 0.90 else float("nan")

        m0, n0 = apmask(r, 0.0, 0.0)
        stp = 2 * n0 + 1
        g0 = xi - (min(xhalf, xi - n0) // stp) * stp
        gxs = np.arange(g0, min(nx - n0, xi + xhalf + 1), stp)
        gxs = gxs[np.abs(gxs - xi) >= excl]
        if len(gxs) == 0:
            out[r] = (float("nan"), float("nan"), 0, float("nan"), fv)
            continue
        idx = gxs[:, None] + np.arange(-n0, n0 + 1)[None, :]
        w = st[cy - n0 : cy + n0 + 1][:, idx]
        sums = np.einsum("yax,yx->a", np.nan_to_num(w), m0)
        good = np.isfinite(w).all(axis=(0, 2))
        sums = sums[good]
        if len(sums) < 20:
            out[r] = (float("nan"), float("nan"), int(len(sums)), float("nan"), fv)
            continue
        med = float(np.median(sums))
        sig = float(1.4826 * np.median(np.abs(sums - med)))
        out[r] = (s - med, sig, int(len(sums)), med, fv)
    return out


def cutout_forced_measure(
    cut: np.ndarray,
    cx: float,
    cy: float,
    radii_px: tuple[float, ...],
    excl: float = 12.0,
) -> dict[float, tuple[float, float, int, float, float]]:
    """Measure local-background-subtracted aperture sums + empirical MAD error on a 2D cutout."""
    ny, nx = cut.shape
    xi, yi = int(round(cx)), int(round(cy))
    out = {}
    for r in radii_px:
        m, n = apmask(r, cx - xi, cy - yi)
        if yi - n < 0 or xi - n < 0 or yi + n >= ny or xi + n >= nx:
            out[r] = (float("nan"), float("nan"), 0, float("nan"), 0.0)
            continue
        st = cut[yi - n : yi + n + 1, xi - n : xi + n + 1]
        valid = np.isfinite(st)
        fv = float((m * valid).sum() / m.sum())
        s = float(np.nansum(st * m)) if fv >= 0.90 else float("nan")

        m0, n0 = apmask(r, 0.0, 0.0)
        stp = max(3, n0 + 1)
        sums = []
        for gy in range(n0, ny - n0, stp):
            for gx in range(n0, nx - n0, stp):
                if (gx - cx) ** 2 + (gy - cy) ** 2 < excl ** 2:
                    continue
                q = cut[gy - n0 : gy + n0 + 1, gx - n0 : gx + n0 + 1]
                if np.isfinite(q).all():
                    sums.append(float((q * m0).sum()))
        if len(sums) < 20:
            out[r] = (float("nan"), float("nan"), len(sums), float("nan"), fv)
            continue
        arr_s = np.asarray(sums, dtype=float)
        med = float(np.median(arr_s))
        sig = float(1.4826 * np.median(np.abs(arr_s - med)))
        out[r] = (s - med, sig, len(sums), med, fv)
    return out


# ==============================================================================
# L2 Range-Request Reader for Program 1036 Merger & Per-Exposure Dither Checks
# ==============================================================================

def l2_meta(cal_key: str) -> dict:
    if cal_key in _L2_META_CACHE:
        return _L2_META_CACHE[cal_key]
    sess = get_session()
    r = sess.get(BUCKET + cal_key, headers={"Range": "bytes=-3500"}, timeout=120)
    r.raise_for_status()
    tail = r.content
    i = tail.find(b"#ASDF BLOCK INDEX")
    offs = [int(x) for x in re.findall(rb"\n- (\d+)", tail[i:])]
    head = http_range(cal_key, 0, min(offs[0] + 10, 450000)).decode("utf-8", "replace")
    src = {}
    for m in re.finditer(
        r"\n  (\w+): !core/ndarray-[\d.]+\n    source: (\d+)\n    datatype: (\w+)\n    byteorder: little\n    shape: \[([\d, ]+)\](?:\n    unit: ([^\n]+))?",
        head,
    ):
        src[m.group(1)] = {
            "blk": int(m.group(2)),
            "dt": m.group(3),
            "shape": [int(v) for v in m.group(4).split(",")],
            "unit": (m.group(5) or "").strip(),
        }
    # Extract photometry conversion to nJy/pixel
    m_pa = re.search(r"\bpixel_area: ([-+0-9.eE]+)", head)
    m_cm = re.search(r"\bconversion_megajanskys: ([-+0-9.eE]+)", head)
    pix_sr = float(m_pa.group(1)) if m_pa else ((0.11 / 3600.0) * math.pi / 180.0) ** 2
    conv_mjy = float(m_cm.group(1)) if m_cm else 1.0
    data_unit = src.get("data", {}).get("unit", "")
    # If data array is already in MJy/sr (standard Roman L2 calibrated science image after photom),
    # nJy/px = pix_sr * 1e15; if DN/s, multiply by conv_mjy
    if "MJy" in data_unit:
        njy_scale = pix_sr * 1e15
    else:
        njy_scale = conv_mjy * pix_sr * 1e15
    info = {"offs": offs, "src": src, "njy_scale": njy_scale, "data_unit": data_unit, "pix_sr": pix_sr, "conv_mjy": conv_mjy}
    _L2_META_CACHE[cal_key] = info
    if len(_L2_META_CACHE) > 250:
        _L2_META_CACHE.pop(next(iter(_L2_META_CACHE)))
    return info


def l2_cutout_njy(cal_key: str, x: float, y: float, half: int = 45) -> tuple[np.ndarray, np.ndarray] | None:
    """Return (data_cutout_nJy_per_px, dq_cutout_uint32) around L2 detector pixel (x, y)."""
    info = l2_meta(cal_key)
    offs, src = info["offs"], info["src"]
    H, W = src["data"]["shape"]
    ix, iy = int(round(x)), int(round(y))
    y0, y1 = max(0, iy - half), min(H - 1, iy + half)
    x0, x1 = max(0, ix - half), min(W - 1, ix + half)
    if y0 > y1 or x0 > x1:
        return None

    def _read_l2_arr(nm: str) -> np.ndarray:
        s_info = src[nm]
        dt = np.dtype(s_info["dt"]).newbyteorder("<")
        rowb = W * dt.itemsize
        c0 = (y0 * rowb) // SUB_BYTES
        c1 = ((y1 + 1) * rowb - 1) // SUB_BYTES
        off_blk = offs[s_info["blk"]]
        hs = struct.unpack(">H", http_range(cal_key, off_blk + 4, off_blk + 5))[0]
        pos = off_blk + 6 + hs
        buf = []
        for c in range(c1 + 1):
            nb = struct.unpack(">I", http_range(cal_key, pos, pos + 3))[0]
            if c >= c0:
                buf.append(lz4.block.decompress(http_range(cal_key, pos + 4, pos + 4 + nb - 1)))
            pos += 4 + nb
        a = c0 * SUB_BYTES
        raw_bytes = b"".join(buf)
        return np.frombuffer(raw_bytes[y0 * rowb - a : (y1 + 1) * rowb - a], dtype=dt).reshape(y1 - y0 + 1, W)[:, x0 : x1 + 1]

    d_rows = _read_l2_arr("data").astype(np.float32) * np.float32(info["njy_scale"])
    dq_rows = _read_l2_arr("dq").astype(np.uint32)

    d_cut = np.full((2 * half + 1, 2 * half + 1), np.nan, dtype=np.float32)
    dq_cut = np.full((2 * half + 1, 2 * half + 1), 0xFFFFFFFF, dtype=np.uint32)
    ry0, ry1 = y0 - (iy - half), y1 - (iy - half) + 1
    rx0, rx1 = x0 - (ix - half), x1 - (ix - half) + 1
    d_cut[ry0:ry1, rx0:rx1] = d_rows
    dq_cut[ry0:ry1, rx0:rx1] = dq_rows
    # Mask DO_NOT_USE (bit 0 = 1) or SATURATED (bit 1 = 2) pixels in science stamp
    bad_dq = (dq_cut & 0x3) != 0
    d_cut[bad_dq] = np.nan
    return d_cut, dq_cut


def wcs_sky2pix_newton(w, ra: float, dec: float) -> tuple[float, float]:
    x, y = 2044.0, 2044.0
    cd = math.cos(math.radians(dec))
    for _ in range(14):
        r0, d0 = w(x, y)
        r1, d1 = w(x + 1.0, y)
        r2, d2 = w(x, y + 1.0)
        A = np.array([[(r1 - r0) * cd, (r2 - r0) * cd], [d1 - d0, d2 - d0]], dtype=float)
        b = np.array([((ra - r0 + 180.0) % 360.0 - 180.0) * cd, dec - d0], dtype=float)
        dx, dy = np.linalg.solve(A, b)
        x += float(dx)
        y += float(dy)
        if abs(dx) + abs(dy) < 1e-4:
            break
    return x, y


# ==============================================================================
# 2D PSF-Convolved Elliptical Sersic vs Empirical Local-Star PSF Fitter
# ==============================================================================

def build_empirical_psf(star_stamps: list[np.ndarray], ksize: int = 21) -> np.ndarray:
    """Stack background-subtracted, sub-pixel centered clean reference star cutouts into a normalized PSF."""
    half_k = ksize // 2
    aligned = []
    for st in star_stamps:
        if st is None or st.shape[0] < ksize + 10:
            continue
        ny, nx = st.shape
        cy0, cx0 = ny // 2, nx // 2
        yy, xx = np.mgrid[0:ny, 0:nx]
        rr = np.hypot(xx - cx0, yy - cy0)
        sky_pix = st[(rr >= 16.0) & (rr <= 32.0) & np.isfinite(st)]
        if len(sky_pix) < 30:
            continue
        sky = float(np.median(sky_pix))
        sub = np.nan_to_num(st - sky, nan=0.0)
        core = np.clip(sub[cy0 - 3 : cy0 + 4, cx0 - 3 : cx0 + 4], 0.0, None)
        if core.sum() <= 0:
            continue
        gy, gx = np.mgrid[-3:4, -3:4]
        dy = float((core * gy).sum() / core.sum())
        dx = float((core * gx).sum() / core.sum())
        sh = ndi_shift(sub, (-dy, -dx), order=3, mode="nearest")
        ker = sh[cy0 - half_k : cy0 + half_k + 1, cx0 - half_k : cx0 + half_k + 1]
        ker = np.where(ker > -0.02 * ker.max(), ker, 0.0)
        s = float(ker.sum())
        if s > 0:
            aligned.append(ker / s)
    if not aligned:
        # Fallback analytical Moffat PSF matched to Roman WFI L3 FWHM ~ 0.135'' = 2.45 px
        g = np.arange(-half_k, half_k + 1, dtype=float)
        xx, yy = np.meshgrid(g, g)
        alpha = 2.2
        beta = 2.8
        ker = (1.0 + (xx * xx + yy * yy) / (alpha * alpha)) ** (-beta)
        return ker / ker.sum()
    med_psf = np.median(np.stack(aligned, axis=0), axis=0)
    med_psf = np.clip(med_psf, 0.0, None)
    return med_psf / float(med_psf.sum())


def _eval_sersic_stamp(
    fsize: int,
    dx: float,
    dy: float,
    re_a_px: float,
    n_ser: float,
    q: float,
    theta: float,
    psf_ker: np.ndarray,
    osamp: int = 5,
) -> np.ndarray:
    """Evaluate 2D oversampled elliptical Sersic profile convolved with psf_ker, normalized to unit flux."""
    half = fsize // 2
    g = np.arange(-half, half + 1, dtype=float)
    xx, yy = np.meshgrid(g - dx, g - dy)
    ct, st = math.cos(theta), math.sin(theta)

    u = ct * xx + st * yy
    v = -st * xx + ct * yy
    bn = 2.0 * n_ser - 1.0 / 3.0 + 4.0 / (405.0 * n_ser) + 46.0 / (25515.0 * n_ser * n_ser)

    rell = np.hypot(u, v / max(q, 0.15))
    img = np.exp(-bn * ((np.clip(rell, 1e-4, None) / max(re_a_px, 0.15)) ** (1.0 / n_ser) - 1.0))

    # Sub-pixel oversampling inside central 9x9 pixels where gradient is steep
    c0, c1 = half - 4, half + 5
    sub_offsets = (np.arange(osamp) + 0.5) / osamp - 0.5
    gx_s = (g[c0:c1, None] + sub_offsets[None, :]).ravel() - dx
    gy_s = (g[c0:c1, None] + sub_offsets[None, :]).ravel() - dy
    xxs, yys = np.meshgrid(gx_s, gy_s)
    us = ct * xxs + st * yys
    vs = -st * xxs + ct * yys
    rs = np.hypot(us, vs / max(q, 0.15))
    core_hi = np.exp(-bn * ((np.clip(rs, 1e-4, None) / max(re_a_px, 0.15)) ** (1.0 / n_ser) - 1.0))
    img[c0:c1, c0:c1] = core_hi.reshape(9, osamp, 9, osamp).mean(axis=(1, 3))

    conv = fftconvolve(img, psf_ker, mode="same")
    s = float(conv.sum())
    return conv / max(s, 1e-30)


def fit_sersic_vs_psf(cut81: np.ndarray, psf_ker: np.ndarray, pix_scale_arcsec: float = 0.055) -> dict:
    """Fit 2D point-source PSF vs PSF-convolved elliptical Sersic profile on central 31x31 px of cut81."""
    ny, nx = cut81.shape
    cy0, cx0 = ny // 2, nx // 2
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx0, yy - cy0)
    sky_pix = cut81[(rr >= 20.0) & (rr <= 38.0) & np.isfinite(cut81)]
    if len(sky_pix) < 40:
        return {"valid": False}
    sky0 = float(np.median(sky_pix))
    sig_sky = float(1.4826 * np.median(np.abs(sky_pix - sky0)))
    if not (np.isfinite(sig_sky) and sig_sky > 0):
        return {"valid": False}

    fsize = 31
    hf = fsize // 2
    stamp = cut81[cy0 - hf : cy0 + hf + 1, cx0 - hf : cx0 + hf + 1] - sky0
    valid = np.isfinite(stamp)
    if valid.mean() < 0.90:
        return {"valid": False}
    stamp_clean = np.nan_to_num(stamp, nan=0.0)
    # Include mild shot-noise term (~0.02 nJy equivalent per photon in typical Roman stack) so bright star cores are not over-penalized by sub-percent PSF mismatch
    err = np.sqrt(sig_sky ** 2 + (0.03 * np.clip(stamp_clean, 0.0, None)) ** 2 + 0.04 * np.clip(stamp_clean, 0.0, None))
    w_mask = np.where(valid, 1.0 / err, 0.0)
    ndof_base = int(valid.sum())

    # 1. Fit Point-Source PSF Model: (dx, dy, flux, bkg)
    f_init = max(float(stamp_clean[hf - 4 : hf + 5, hf - 4 : hf + 5].sum()), sig_sky * 5.0)
    pad_psf = np.zeros((fsize, fsize), dtype=float)
    kh = psf_ker.shape[0] // 2
    pad_psf[hf - kh : hf + kh + 1, hf - kh : hf + kh + 1] = psf_ker

    def _res_psf(p: np.ndarray) -> np.ndarray:
        dx, dy, flx, bkg = p
        mod = flx * ndi_shift(pad_psf, (dy, dx), order=3, mode="constant") + bkg
        return ((stamp_clean - mod) * w_mask).ravel()

    r_psf = least_squares(
        _res_psf,
        x0=[0.0, 0.0, f_init, 0.0],
        bounds=([-3.0, -3.0, 0.0, -3.0 * sig_sky], [3.0, 3.0, 50.0 * f_init + 1e5, 3.0 * sig_sky]),
        max_nfev=120,
    )
    chi2_psf = float(np.sum(r_psf.fun ** 2))

    # 2. Fit 2D PSF-Convolved Elliptical Sersic Model: (dx, dy, flux, re_a_px, n_ser, q, theta, bkg)
    def _res_ser(p: np.ndarray) -> np.ndarray:
        dx, dy, flx, re_a, n_s, q_s, th_s, bkg = p
        unit_mod = _eval_sersic_stamp(fsize, dx, dy, re_a, n_s, q_s, th_s, psf_ker)
        mod = flx * unit_mod + bkg
        return ((stamp_clean - mod) * w_mask).ravel()

    best_ser = None
    for re_init, n_init in ((3.5, 1.5), (6.0, 3.0)):
        res_s = least_squares(
            _res_ser,
            x0=[float(r_psf.x[0]), float(r_psf.x[1]), float(r_psf.x[2]) * 1.15, re_init, n_init, 0.75, 0.0, 0.0],
            bounds=(
                [-3.0, -3.0, 0.0, 0.30, 0.5, 0.20, -math.pi / 2.0, -3.0 * sig_sky],
                [3.0, 3.0, 80.0 * f_init + 1e5, 35.0, 6.0, 1.0, math.pi / 2.0, 3.0 * sig_sky],
            ),
            max_nfev=160,
        )
        c2 = float(np.sum(res_s.fun ** 2))
        if best_ser is None or c2 < best_ser[0]:
            best_ser = (c2, res_s.x)

    chi2_ser, p_s = best_ser
    re_a_px, n_ser, q_ser = float(p_s[3]), float(p_s[4]), float(p_s[5])
    re_circ_arcsec = re_a_px * math.sqrt(q_ser) * pix_scale_arcsec

    return {
        "valid": True,
        "ndof": ndof_base - 8,
        "chi2_psf": round(chi2_psf, 2),
        "chi2_sersic": round(chi2_ser, 2),
        "dchi2_psf_minus_sersic": round(max(0.0, chi2_psf - chi2_ser), 2),
        "r_eff_circ_arcsec": round(re_circ_arcsec, 4),
        "r_eff_maj_arcsec": round(re_a_px * pix_scale_arcsec, 4),
        "sersic_n": round(n_ser, 2),
        "axis_ratio_q": round(q_ser, 2),
        "flux_sersic_njy": round(float(p_s[2]), 2),
    }
