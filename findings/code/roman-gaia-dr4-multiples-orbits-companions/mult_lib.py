#!/usr/bin/env python3
"""Shared library for gaia_dr4_multiples_orbits:
- Single-threaded numeric environment enforcement
- Load-average gate (< 25.5)
- Exact spherical geometry & Roman WFI 18-detector footprint projection
- Zero-disk HTTP Range LZ4 cutout fetcher for Roman L2 _cal.asdf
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
import time
from typing import Any

import lz4.block
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

HERE = pathlib.Path(__file__).resolve().parent
MODULE_ROOT = HERE.parent
WORK_DIR = MODULE_ROOT / "work"
SKYDEX_DIR = MODULE_ROOT / "skydex"
PROJECT_ROOT = MODULE_ROOT.parent.parent

ROMAN_BUCKET = "https://stpubdata.s3.amazonaws.com/"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
GENERIC_UA = "roman-agy-crossval/1.0"
ARCSEC_PER_DEG = 3600.0
NX_DET = 4088
LZ4_CHUNK = 4 * 1024 * 1024
PX_SCALE_L2 = 0.110  # arcsec/px native WFI L2

WFI_GEOM_PATH = pathlib.Path("./external_inputs/wfi_geometry.json")
RP_PATH = pathlib.Path("./external_inputs/roman_pointings_all.parquet")


def get_loadavg_1m() -> float:
    with open("/proc/loadavg", "r", encoding="utf-8") as fh:
        return float(fh.read().split()[0])


def wait_for_load_gate(max_load: float = 25.5, poll_s: float = 15.0, label: str = "multiples") -> float:
    while True:
        ld = get_loadavg_1m()
        if ld < max_load:
            return ld
        print(f"[load-gate:{label}] load1m={ld:.2f} >= {max_load:.2f}; waiting {poll_s:.0f}s...", flush=True)
        time.sleep(poll_s)


def ang_sep_arcsec(ra1: Any, dec1: Any, ra2: Any, dec2: Any) -> Any:
    a1 = np.radians(np.asarray(ra1, float))
    d1 = np.radians(np.asarray(dec1, float))
    a2 = np.radians(np.asarray(ra2, float))
    d2 = np.radians(np.asarray(dec2, float))
    s = np.sin((d2 - d1) * 0.5) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) * 0.5) ** 2
    return np.degrees(2.0 * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))) * ARCSEC_PER_DEG


def pos_angle_deg(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Position angle (deg East of North) from (ra1, dec1) to (ra2, dec2)."""
    a1, d1, a2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    da = a2 - a1
    y = math.sin(da) * math.cos(d2)
    x = math.cos(d1) * math.sin(d2) - math.sin(d1) * math.cos(d2) * math.cos(da)
    return math.degrees(math.atan2(y, x)) % 360.0


assert abs(float(ang_sep_arcsec(10.0, 0.0, 10.0, 1.0)) - 3600.0) < 1e-4, "ang_sep_arcsec unit check failed"
assert abs(pos_angle_deg(10.0, 0.0, 10.0, 1.0) - 0.0) < 1e-3, "pos_angle_deg North check failed"
assert abs(pos_angle_deg(10.0, 0.0, 11.0, 0.0) - 90.0) < 1e-3, "pos_angle_deg East check failed"


def tan_project(ra: Any, dec: Any, ra0: float, dec0: float) -> tuple[np.ndarray, np.ndarray]:
    a = np.radians(np.asarray(ra, float))
    d = np.radians(np.asarray(dec, float))
    a0 = math.radians(float(ra0))
    d0 = math.radians(float(dec0))
    c = math.sin(d0) * np.sin(d) + math.cos(d0) * np.cos(d) * np.cos(a - a0)
    c = np.where(np.abs(c) < 1e-12, 1e-12, c)
    xi = np.degrees(np.cos(d) * np.sin(a - a0) / c) * ARCSEC_PER_DEG
    eta = np.degrees((math.cos(d0) * np.sin(d) - math.sin(d0) * np.cos(d) * np.cos(a - a0)) / c) * ARCSEC_PER_DEG
    return xi, eta


def to_uv(ra: Any, dec: Any, ra_ref: float, dec_ref: float, roll_ref: float) -> tuple[np.ndarray, np.ndarray]:
    xi, eta = tan_project(ra, dec, ra_ref, dec_ref)
    th = math.radians(float(roll_ref))
    c, s = math.cos(th), math.sin(th)
    return xi * c - eta * s, xi * s + eta * c


def inside_poly(u: Any, v: Any, poly: np.ndarray, margin: float = 0.0) -> np.ndarray:
    cen = poly.mean(axis=0)
    ok = np.ones(np.shape(u), dtype=bool)
    for i in range(len(poly)):
        a = poly[i]
        b = poly[(i + 1) % len(poly)]
        n = np.array([-(b[1] - a[1]), b[0] - a[0]], dtype=float)
        n /= max(float(np.hypot(n[0], n[1])), 1e-12)
        if float(np.dot(cen - a, n)) < 0.0:
            n = -n
        ok &= ((u - a[0]) * n[0] + (v - a[1]) * n[1]) >= margin
    return ok


def load_wfi_geom() -> dict[int, np.ndarray]:
    raw = json.loads(WFI_GEOM_PATH.read_text(encoding="utf-8"))
    if "detectors_uv_arcsec" in raw:
        raw = raw["detectors_uv_arcsec"]
    elif "detectors" in raw:
        raw = raw["detectors"]
    return {int(k): np.asarray(v, dtype=float) for k, v in raw.items()}


def ab_from_njy(flux_njy: float) -> float:
    if not (math.isfinite(flux_njy) and flux_njy > 0):
        return math.nan
    return 31.4 - 2.5 * math.log10(flux_njy)


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": GENERIC_UA})
    return s


def fetch_l4_cat(sess: requests.Session, prog: int, exp: str, det: int, filt: str, timeout: int = 45) -> pd.DataFrame | None:
    key = f"roman/public/{int(prog):04d}/L4/{exp}_wfi{int(det):02d}_{filt.lower()}_cat.parquet"
    url = ROMAN_BUCKET + key
    for att in range(3):
        try:
            r = sess.get(url, timeout=timeout)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return pq.read_table(io.BytesIO(r.content)).to_pandas()
        except Exception:
            if att == 2:
                return None
            time.sleep(1.2 * (att + 1))
    return None


def http_range_roman(sess: requests.Session, key: str, start: int | None = None, end: int | None = None, suffix: int | None = None) -> bytes:
    hdr = {"Range": f"bytes=-{suffix}"} if suffix else {"Range": f"bytes={start}-{end}"}
    last_err = None
    for att in range(5):
        try:
            r = sess.get(ROMAN_BUCKET + key.lstrip("/"), headers=hdr, timeout=60)
            if r.status_code in (200, 206):
                return r.content
            last_err = f"HTTP {r.status_code}"
        except Exception as exc:
            last_err = str(exc)
        time.sleep(1.2 * (att + 1))
    raise RuntimeError(f"Roman HTTP range failed on {key}: {last_err}")


def _asdf_block_hdr(sess: requests.Session, key: str, off: int) -> tuple[int, bytes, int, int]:
    b = http_range_roman(sess, key, off, off + 53)
    if b[:4] != b"\xd3BLK":
        raise RuntimeError(f"Bad ASDF block magic on {key} at {off}")
    hs = struct.unpack(">H", b[4:6])[0]
    _, comp, _, used, datasz = struct.unpack(">I4sQQQ", b[6:38])
    return off + 6 + hs, comp, used, datasz


def _read_lz4_chunks(sess: requests.Session, key: str, start: int, used: int, datasz: int, k0: int, k1: int) -> bytes:
    h0 = http_range_roman(sess, key, start, start + 7)
    L0 = struct.unpack(">I", h0[:4])[0]
    off = start + k0 * (4 + L0)
    ok = False
    if off + 8 <= start + used:
        hk = http_range_roman(sess, key, off, off + 7)
        Lk = struct.unpack(">I", hk[:4])[0]
        Uk = struct.unpack("<I", hk[4:8])[0]
        nlast = datasz - k0 * LZ4_CHUNK
        ok = (Uk == min(LZ4_CHUNK, nlast)) and (abs(int(Lk) - int(L0)) < 0.2 * L0)
    if not ok:
        off = start
        for _ in range(k0):
            Lk = struct.unpack(">I", http_range_roman(sess, key, off, off + 3))[0]
            off += 4 + Lk
    need = k1 - k0 + 1
    buf = http_range_roman(sess, key, off, min(off + need * (4 + int(1.06 * L0)) + 128, start + used - 1))
    out = []
    p = 0
    for _ in range(k0, k1 + 1):
        Lk = struct.unpack(">I", buf[p : p + 4])[0]
        if p + 4 + Lk > len(buf):
            buf += http_range_roman(sess, key, off + len(buf), off + p + 4 + Lk - 1)
        out.append(lz4.block.decompress(buf[p + 4 : p + 4 + Lk]))
        p += 4 + Lk
    return b"".join(out)


_L2_HDR_CACHE: dict[str, dict[str, Any]] = {}


def fetch_l2_cutout_range(
    sess: requests.Session, prog: int, exp: str, det: int, filt: str,
    xc: float, yc: float, half: int = 35, want_dq: bool = True
) -> dict[str, Any]:
    """Fetch calibrated L2 cutout (in nJy/px) + DQ via HTTP Range requests (zero 207 MB disk write)."""
    key = f"roman/public/{int(prog):04d}/L2/{exp}_wfi{int(det):02d}_{filt.lower()}_cal.asdf"
    meta = _L2_HDR_CACHE.get(key)
    if meta is None:
        head = http_range_roman(sess, key, 0, 130000)
        idx_blk = head.find(b"\xd3BLK")
        tail = None
        if idx_blk < 0:
            tail = http_range_roman(sess, key, suffix=4096)
            j0 = tail.find(b"#ASDF BLOCK INDEX")
            first = int(re.findall(rb"\n- (\d+)", tail[j0:])[0])
            head = http_range_roman(sess, key, 0, first + 3)
            idx_blk = first
        yaml_txt = head[:idx_blk].decode("utf-8", "replace")
        src_map: dict[str, int] = {}
        for m in re.finditer(r"\n  (\w+): !core/ndarray-[\d.]+\s*\n?\s*\{?([^\n]*(?:\n    [^\n]*){0,6})", yaml_txt):
            s = re.search(r"source: (\d+)", m.group(2))
            if s:
                src_map[m.group(1)] = int(s.group(1))
        conv_m = re.search(r"conversion_megajanskys: ([-\d.eE+]+)", yaml_txt)
        parea_m = re.search(r"pixel_area: ([-\d.eE+]+)", yaml_txt)
        njy_per_dn = (float(conv_m.group(1)) * float(parea_m.group(1)) * 1e15) if (conv_m and parea_m) else 1.0

        if tail is None:
            tail = http_range_roman(sess, key, suffix=4096)
        j = tail.find(b"#ASDF BLOCK INDEX")
        offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
        d_hdr = _asdf_block_hdr(sess, key, offs[src_map["data"]])
        dq_hdr = _asdf_block_hdr(sess, key, offs[src_map["dq"]]) if "dq" in src_map else None
        meta = {"njy_per_dn": njy_per_dn, "d_hdr": d_hdr, "dq_hdr": dq_hdr}
        if len(_L2_HDR_CACHE) > 96:
            _L2_HDR_CACHE.pop(next(iter(_L2_HDR_CACHE)))
        _L2_HDR_CACHE[key] = meta

    njy_per_dn = meta["njy_per_dn"]
    xi, yi = int(round(xc)), int(round(yc))
    y0, y1 = max(0, yi - half), min(NX_DET - 1, yi + half)
    x0, x1 = max(0, xi - half), min(NX_DET - 1, xi + half)
    cut = np.full((2 * half + 1, 2 * half + 1), np.nan, dtype=np.float32)

    start, comp, used, datasz = meta["d_hdr"]
    b0, b1 = y0 * NX_DET * 4, (y1 + 1) * NX_DET * 4
    if comp[:3] == b"lz4":
        k0, k1 = b0 // LZ4_CHUNK, (b1 - 1) // LZ4_CHUNK
        raw = _read_lz4_chunks(sess, key, start, used, datasz, k0, k1)
        arr = np.frombuffer(raw, "<f4", count=(b1 - b0) // 4, offset=b0 - k0 * LZ4_CHUNK).reshape(y1 - y0 + 1, NX_DET)
    else:
        arr = np.frombuffer(http_range_roman(sess, key, start + b0, start + b1 - 1), "<f4").reshape(y1 - y0 + 1, NX_DET)
    cut[y0 - (yi - half) : y1 - (yi - half) + 1, x0 - (xi - half) : x1 - (xi - half) + 1] = arr[:, x0 : x1 + 1] * njy_per_dn

    dcut = np.zeros((2 * half + 1, 2 * half + 1), dtype=np.uint32)
    if want_dq and meta["dq_hdr"] is not None:
        sd, cd, ud, dd = meta["dq_hdr"]
        if cd[:3] == b"lz4":
            kd0, kd1 = b0 // LZ4_CHUNK, (b1 - 1) // LZ4_CHUNK
            rawd = _read_lz4_chunks(sess, key, sd, ud, dd, kd0, kd1)
            arrd = np.frombuffer(rawd, "<u4", count=(b1 - b0) // 4, offset=b0 - kd0 * LZ4_CHUNK).reshape(y1 - y0 + 1, NX_DET)
        else:
            arrd = np.frombuffer(http_range_roman(sess, key, sd + b0, sd + b1 - 1), "<u4").reshape(y1 - y0 + 1, NX_DET)
        dcut[y0 - (yi - half) : y1 - (yi - half) + 1, x0 - (xi - half) : x1 - (xi - half) + 1] = arrd[:, x0 : x1 + 1]

    return {
        "data_njy": cut,
        "dq": dcut,
        "x0": xi - half,
        "y0": yi - half,
        "xc_sub": xc - (xi - half),
        "yc_sub": yc - (yi - half),
        "njy_per_dn": njy_per_dn,
        "s3_key": key,
    }
