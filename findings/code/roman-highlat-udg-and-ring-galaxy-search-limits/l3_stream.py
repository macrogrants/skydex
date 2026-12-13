#!/usr/bin/env python3
"""Isolated HTTP Range streaming reader for Roman L3 sky-cell `_coadd.asdf` arrays.

Reads only the ASDF YAML header, block index, and requested binary block (`data`, `weight`, or `err`),
decompressing `lz4`/`zlib`/`bzp2` in single-threaded CPU context. Zero `.asdf` files are written to disk,
and lock slots live strictly inside `agy/gal_lsb_ring/work/locks/` (max 8 concurrent requests to the
Roman public S3 bucket across workers).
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

import bz2
import concurrent.futures
import contextlib
import fcntl
import io
import math
import pathlib
import random
import re
import struct
import time
import zlib

import lz4.block
import numpy as np
import requests
from astropy.wcs import WCS

BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = "roman-agy-research/1.0"
PIX_ARCSEC = 0.055
# 1 MJy/sr on a 0.055" pixel in nJy: 1e15 nJy/MJy * (0.055 / 206264.806247)^2 = 71.0505 nJy/px
MJYSR_TO_NJY_PER_PIX = 1e15 * (PIX_ARCSEC / 206264.806247) ** 2

LOCK_DIR = pathlib.Path("PROJECT_ROOT/agy/gal_lsb_ring/work/locks")
N_SLOTS = 8

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": UA})


@contextlib.contextmanager
def s3_slot():
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    while True:
        for i in random.sample(range(N_SLOTS), N_SLOTS):
            fh = open(LOCK_DIR / f"slot_{i}.lock", "w", encoding="utf-8")
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                fh.close()
                continue
            try:
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)
                fh.close()
            return
        time.sleep(0.03 + 0.06 * random.random())


def fetch_range(key: str, start: int, end: int, retries: int = 5) -> bytes:
    url = BUCKET + key.lstrip("/")
    for attempt in range(retries):
        try:
            with s3_slot():
                r = _SESSION.get(url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
            if r.status_code in (200, 206):
                return r.content
            if r.status_code == 404:
                raise FileNotFoundError(key)
        except FileNotFoundError:
            raise
        except Exception:
            if attempt == retries - 1:
                raise
        time.sleep(0.8 * (attempt + 1))
    raise IOError(f"Range fetch failed for {key} [{start}:{end}]")


def fetch_range_parallel(key: str, start: int, end: int, chunk: int = 8 << 20, n_threads: int = 4) -> bytes:
    if end - start + 1 <= chunk:
        return fetch_range(key, start, end)
    parts = [(s, min(s + chunk - 1, end)) for s in range(start, end + 1, chunk)]

    def _one(p: tuple[int, int]) -> bytes:
        url = BUCKET + key.lstrip("/")
        for attempt in range(5):
            try:
                with s3_slot():
                    r = requests.get(
                        url,
                        headers={"Range": f"bytes={p[0]}-{p[1]}", "User-Agent": UA},
                        timeout=120,
                    )
                if r.status_code in (200, 206) and len(r.content) == p[1] - p[0] + 1:
                    return r.content
            except Exception:
                pass
            time.sleep(0.8 * (attempt + 1))
        raise IOError(f"Parallel range chunk failed: {key} {p}")

    with concurrent.futures.ThreadPoolExecutor(max_workers=n_threads) as ex:
        return b"".join(ex.map(_one, parts))


def read_asdf_header(key: str, size_bytes: int | None = None, init_bytes: int = 350_000):
    first = init_bytes
    h = fetch_range(key, 0, first - 1)
    idx = h.find(b"\n...\n")
    while idx < 0:
        first *= 3
        h = fetch_range(key, 0, first - 1)
        idx = h.find(b"\n...\n")
    yaml_txt = h[: idx + 5].decode("utf-8", "replace")
    if size_bytes is None or size_bytes <= 0:
        with s3_slot():
            rh = _SESSION.head(BUCKET + key.lstrip("/"), timeout=45)
        size_bytes = int(rh.headers["Content-Length"])
    tail = fetch_range(key, max(0, size_bytes - 4096), size_bytes - 1)
    j = tail.rfind(b"#ASDF BLOCK INDEX")
    offs = [int(x) for x in re.findall(rb"^- (\d+)", tail[j:], re.M)] if j >= 0 else None
    if not offs:
        raise IOError(f"Missing ASDF block index in {key}")
    return yaml_txt, offs, size_bytes


def find_array_meta(yaml_txt: str, arr_name: str = "data"):
    m = re.search(rf"\n  {re.escape(arr_name)}: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", yaml_txt)
    if not m:
        return None
    blk = m.group(1)
    src = int(re.search(r"source: (\d+)", blk).group(1))
    shape = [int(x) for x in re.search(r"shape: \[([\d, ]+)\]", blk).group(1).split(",")]
    dt = re.search(r"datatype: (\w+)", blk).group(1)
    bo = re.search(r"byteorder: (\w+)", blk).group(1)
    return src, shape, dt, bo


def fetch_raw_block(key: str, arr_name: str = "data", size_bytes: int | None = None) -> dict:
    """Network-only fetch suitable for background I/O prefetch thread."""
    yaml_txt, offs, sz = read_asdf_header(key, size_bytes=size_bytes)
    meta = find_array_meta(yaml_txt, arr_name)
    if meta is None:
        raise KeyError(f"Array {arr_name} not found in {key}")
    src, shape, dt, bo = meta
    off = offs[src]
    hd = fetch_range(key, off, off + 63)
    if hd[:4] != b"\xd3BLK":
        raise IOError(f"Invalid ASDF block magic in {key} at {off}")
    hs = struct.unpack(">H", hd[4:6])[0]
    if 6 + 32 <= len(hd):
        bh = hd[6 : 6 + 32]
    else:
        bh = fetch_range(key, off + 6, off + 6 + hs - 1)[:32]
    _, comp, _, used, _ = struct.unpack(">I4sQQQ", bh)
    raw = fetch_range_parallel(key, off + 6 + hs, off + 6 + hs + used - 1)
    return {"raw": raw, "comp": comp.rstrip(b"\0"), "shape": shape, "dt": dt, "bo": bo}


def decode_raw_block(pkt: dict) -> np.ndarray:
    """CPU decompression + numpy buffer view (call from main single-threaded worker)."""
    comp = pkt["comp"]
    raw = pkt["raw"]
    if comp == b"":
        buf = raw
    elif comp == b"lz4":
        out = io.BytesIO()
        p = 0
        n_raw = len(raw)
        while p < n_raw:
            n = struct.unpack(">I", raw[p : p + 4])[0]
            p += 4
            out.write(lz4.block.decompress(raw[p : p + n]))
            p += n
        buf = out.getvalue()
    elif comp == b"zlib":
        buf = zlib.decompress(raw)
    elif comp == b"bzp2":
        buf = bz2.decompress(raw)
    else:
        raise IOError(f"Unsupported ASDF compression: {comp!r}")
    dtype = np.dtype(pkt["dt"]).newbyteorder("<" if pkt["bo"] == "little" else ">")
    return np.frombuffer(buf, dtype=dtype).reshape(pkt["shape"])


def read_l3_data(key: str, size_bytes: int | None = None) -> np.ndarray:
    return decode_raw_block(fetch_raw_block(key, "data", size_bytes=size_bytes))


def mjysr_to_ab_sb(mjysr: np.ndarray | float) -> np.ndarray | float:
    """Convert MJy/sr surface brightness to AB mag / arcsec^2."""
    # 1 sr = 4.25451703e10 arcsec^2; 1 AB zero-point = 3631 Jy = 3.631e-3 MJy
    return -2.5 * np.log10(np.maximum(mjysr, 1e-30) / (3.631e-3 * 4.25451703e10))


def ab_sb_to_mjysr(mu_ab: np.ndarray | float) -> np.ndarray | float:
    """Convert AB mag / arcsec^2 surface brightness to MJy/sr."""
    return (3.631e-3 * 4.25451703e10) * (10.0 ** (-0.4 * np.asarray(mu_ab)))


def cell_wcs(row_dict: dict, bin_factor: int = 1, crop_offset: int = 0) -> WCS:
    """Build exact TAN WCS for a current-scheme (`vparity = -1`) sky cell (optionally cropped & block-binned)."""
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.crval = [float(row_dict["ra_proj"]), float(row_dict["dec_proj"])]
    x0 = float(row_dict["x0"]) - crop_offset
    y0 = float(row_dict["y0"]) - crop_offset
    w.wcs.crpix = [(x0 + 0.5) / bin_factor + 0.5, (y0 + 0.5) / bin_factor + 0.5]
    s = float(row_dict["pixel_scale"]) * bin_factor
    w.wcs.cd = [[-s, 0.0], [0.0, s]]
    return w


def pix_to_world_tan(x: np.ndarray | float, y: np.ndarray | float, row_dict: dict):
    """Vectorized TAN sky-cell pixel (0-indexed full 5000x5000 frame) -> (RA, Dec) in deg."""
    ps = float(row_dict["pixel_scale"])
    xi = np.radians(-(np.asarray(x, dtype=float) - float(row_dict["x0"])) * ps)
    eta = np.radians((np.asarray(y, dtype=float) - float(row_dict["y0"])) * ps)
    a0 = math.radians(float(row_dict["ra_proj"]))
    d0 = math.radians(float(row_dict["dec_proj"]))
    den = math.cos(d0) - eta * math.sin(d0)
    ra = a0 + np.arctan2(xi, den)
    dec = np.arctan2((math.sin(d0) + eta * math.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360.0, np.degrees(dec)
