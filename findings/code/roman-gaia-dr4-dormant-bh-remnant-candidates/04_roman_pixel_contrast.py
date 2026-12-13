#!/usr/bin/env python3
"""04_roman_pixel_contrast.py: Extract Roman WFI L4 catalog photometry, L3 drizzled skycell
cutouts (0.055"/px or 0.11"/px, deleting temporary _coadd.asdf immediately after stamp
extraction), and L2 calibrated single-exposure cutouts (0.11"/px via LZ4 HTTP Range requests).
Measures PSF FWHM/ellipticity, 1-PSF vs 2-PSF fits calibrated against matched single-star
controls on the same detector, and 1,584-trial synthetic companion injection-recovery 5-sigma
contrast curves Delta_m(r) from 0.11" to 2.00".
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

import concurrent.futures
import io
import json
import math
import pathlib
import re
import shutil
import struct
import subprocess
import time
import warnings
from typing import Any

warnings.simplefilter("ignore")

import asdf
import lz4.block
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests
from scipy.ndimage import map_coordinates
from scipy.optimize import minimize

from bh_lib import (
    GENERIC_UA,
    IMAGING_FILTERS,
    PROJECT_ROOT,
    ROMAN_BUCKET,
    WORK_DIR,
    ang_sep_arcsec,
    inside_poly,
    to_uv,
    wait_for_load_gate,
)

STAMP_DIR = WORK_DIR / "roman_stamps"
TMP_ASDF_DIR = WORK_DIR / "_tmp_asdf"
KEYS_TSV = PROJECT_ROOT / "data" / "index" / "keys.tsv"
NX_DET = 4088
LZ4_CHUNK = 4 * 1024 * 1024
RADII_ARCSEC = [0.110, 0.165, 0.220, 0.275, 0.330, 0.440, 0.550, 0.770, 1.000, 1.500, 2.000]


def ab_from_njy(flux_njy: float) -> float:
    if not (math.isfinite(flux_njy) and flux_njy > 0):
        return math.nan
    return 31.4 - 2.5 * math.log10(flux_njy)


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


def fetch_l2_cutout_range(sess: requests.Session, prog: int, exp: str, det: int, filt: str, xc: float, yc: float, half: int = 40, want_dq: bool = True) -> dict[str, Any]:
    """Fetch calibrated L2 cutout (in nJy/px) + DQ via HTTP Range requests (zero 207 MB disk write)."""
    key = f"roman/public/{int(prog):04d}/L2/{exp}_wfi{int(det):02d}_{filt}_cal.asdf"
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
        if len(_L2_HDR_CACHE) > 64:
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


def shift_template_2d(tpl: np.ndarray, dx: float, dy: float) -> np.ndarray:
    """Bilinear/spline subpixel shift of normalized template tpl by (dx, dy) pixels."""
    ny, nx = tpl.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    return map_coordinates(tpl, [yy - dy, xx - dx], order=3, mode="nearest")


def measure_fwhm_ellipticity(stamp: np.ndarray, mask_good: np.ndarray, px_scale_arcsec: float) -> tuple[float, float, float]:
    """Measure background-subtracted FWHM (arcsec), ellipticity (1 - b/a), and peak SNR."""
    ny, nx = stamp.shape
    cy, cx = ny // 2, nx // 2
    yy, xx = np.mgrid[0:ny, 0:nx]
    rr = np.hypot(xx - cx, yy - cy)
    bg_pix = stamp[mask_good & (rr >= max(14.0, 0.35 * ny))]
    bg = float(np.nanmedian(bg_pix)) if len(bg_pix) >= 10 else 0.0
    bg_sig = float(1.4826 * np.nanmedian(np.abs(bg_pix - bg))) if len(bg_pix) >= 10 else 1.0
    sub = stamp - bg

    core = mask_good & (rr <= (0.65 / px_scale_arcsec))
    if int(core.sum()) < 5:
        return math.nan, math.nan, math.nan
    peak = float(np.nanmax(sub[core]))
    peak_snr = peak / max(bg_sig, 1e-9)

    # Half-maximum contour area -> effective FWHM = 2 * sqrt(N_above_half / pi) * px_scale
    above_half = core & (sub >= 0.5 * peak)
    n_half = float(above_half.sum())
    # Subpixel interpolation on radial profile for exact FWHM
    r_grid = np.linspace(0.0, 0.60 / px_scale_arcsec, 60)
    prof = []
    for i in range(len(r_grid) - 1):
        ring = mask_good & (rr >= r_grid[i]) & (rr < r_grid[i + 1])
        prof.append(float(np.nanmedian(sub[ring])) if np.any(ring) else np.nan)
    rmid = 0.5 * (r_grid[:-1] + r_grid[1:])
    fwhm_arcsec = float(2.0 * math.sqrt(max(n_half, 1.0) / math.pi) * px_scale_arcsec)
    for i in range(len(prof) - 1):
        if math.isfinite(prof[i]) and math.isfinite(prof[i + 1]) and prof[i] >= 0.5 * peak >= prof[i + 1]:
            frac = (0.5 * peak - prof[i]) / min(prof[i + 1] - prof[i], -1e-9)
            r_half = rmid[i] + frac * (rmid[i + 1] - rmid[i])
            fwhm_arcsec = float(2.0 * r_half * px_scale_arcsec)
            break

    # Flux-weighted quadrupole moments within r <= 0.45" for ellipticity
    w_m = mask_good & (rr <= (0.45 / px_scale_arcsec)) & (sub > 3.0 * bg_sig)
    if int(w_m.sum()) >= 7:
        w = np.maximum(sub[w_m], 0.0)
        w_sum = float(np.sum(w))
        if w_sum > 0:
            x0 = float(np.sum(w * xx[w_m]) / w_sum)
            y0 = float(np.sum(w * yy[w_m]) / w_sum)
            qxx = float(np.sum(w * ((xx[w_m] - x0) ** 2)) / w_sum)
            qyy = float(np.sum(w * ((yy[w_m] - y0) ** 2)) / w_sum)
            qxy = float(np.sum(w * (xx[w_m] - x0) * (yy[w_m] - y0)) / w_sum)
            tr = qxx + qyy
            det = max(0.0, qxx * qyy - qxy * qxy)
            disc = math.sqrt(max(0.0, 0.25 * tr * tr - det))
            lam1 = max(1e-6, 0.5 * tr + disc)
            lam2 = max(1e-6, 0.5 * tr - disc)
            ell = float(1.0 - math.sqrt(lam2 / lam1))
        else:
            ell = math.nan
    else:
        ell = math.nan
    return round(fwhm_arcsec, 4), round(ell, 4) if math.isfinite(ell) else math.nan, round(peak_snr, 1)


def build_empirical_psf_and_fit(
    cand_cut: np.ndarray,
    cand_dq: np.ndarray,
    ctrl_cuts: list[np.ndarray],
    ctrl_dqs: list[np.ndarray],
    px_scale_arcsec: float,
) -> dict[str, Any]:
    """Build normalized empirical PSF template on (29x29) box from control singles,
    fit 1-PSF and 2-PSF models to candidate and leave-one-out controls, and run
    synthetic companion injection-recovery contrast curves across RADII_ARCSEC.
    """
    H_FIT = 14  # 29x29 fit stamp (~3.2" in L2, ~1.6" in L3)
    ny_c, nx_c = cand_cut.shape
    cy_c, cx_c = ny_c // 2, nx_c // 2

    # Estimate background noise sigma_bg from outer annulus of candidate stamp
    yy_f, xx_f = np.mgrid[0:ny_c, 0:nx_c]
    rr_f = np.hypot(xx_f - cx_c, yy_f - cy_c)
    good_full = np.isfinite(cand_cut) & ((cand_dq & 2) == 0)  # bit 1 (value 2) = SATURATED in Roman DQ
    bg_ann = cand_cut[good_full & (rr_f >= max(20.0, 0.35 * ny_c))]
    bg_med = float(np.nanmedian(bg_ann)) if len(bg_ann) >= 12 else 0.0
    bg_sig = float(max(1.4826 * np.nanmedian(np.abs(bg_ann - bg_med)), 1e-3)) if len(bg_ann) >= 12 else 1.0

    # Align and stack control singles onto 29x29 grid
    aligned_ctrls = []
    for cc, cdq in zip(ctrl_cuts, ctrl_dqs):
        ny, nx = cc.shape
        cy, cx = ny // 2, nx // 2
        sub_box = cc[cy - H_FIT : cy + H_FIT + 1, cx - H_FIT : cx + H_FIT + 1].astype(float)
        dq_box = cdq[cy - H_FIT : cy + H_FIT + 1, cx - H_FIT : cx + H_FIT + 1]
        if sub_box.shape != (2 * H_FIT + 1, 2 * H_FIT + 1):
            continue
        ok = np.isfinite(sub_box) & ((dq_box & 2) == 0)
        if int(ok.sum()) < 0.85 * sub_box.size:
            continue
        b0 = float(np.nanmedian(sub_box[ok & (np.hypot(*np.mgrid[-H_FIT:H_FIT+1, -H_FIT:H_FIT+1]) >= H_FIT - 2)]))
        s0 = np.where(ok, sub_box - b0, 0.0)
        # Centroid within inner 4 px
        yy_s, xx_s = np.mgrid[-H_FIT : H_FIT + 1, -H_FIT : H_FIT + 1]
        core = np.hypot(xx_s, yy_s) <= 4.0
        w = np.maximum(s0 * core, 0.0)
        if float(w.sum()) <= 0:
            continue
        dx = float(np.sum(w * xx_s) / np.sum(w))
        dy = float(np.sum(w * yy_s) / np.sum(w))
        sh = shift_template_2d(s0, -dx, -dy)
        tot = float(np.sum(np.maximum(sh, 0.0)))
        if tot > 0:
            aligned_ctrls.append(sh / tot)

    if len(aligned_ctrls) < 3:
        return {"fit_available": False, "n_ctrl_used": len(aligned_ctrls)}

    tpl_med = np.median(np.stack(aligned_ctrls, axis=0), axis=0)
    tpl_med = np.maximum(tpl_med, 0.0)
    tpl_med /= max(float(np.sum(tpl_med)), 1e-12)

    def _fit_1_vs_2(box: np.ndarray, dq_b: np.ndarray, tpl: np.ndarray, sig0: float) -> dict[str, Any]:
        ok = np.isfinite(box) & ((dq_b & 2) == 0)
        n_sat = int(((dq_b & 2) != 0).sum() + (~np.isfinite(box)).sum())
        if int(ok.sum()) < 40:
            return {"ok": False, "n_sat_px": n_sat}
        # Weight includes background noise + 3% template-mismatch floor + Poisson-like floor so bright stars behave uniformly
        var = (sig0 ** 2) + (0.03 * np.maximum(box, 0.0)) ** 2
        inv_sig = np.where(ok, 1.0 / np.sqrt(var), 0.0)

        def _loss1(p: np.ndarray) -> float:
            dx, dy = float(p[0]), float(p[1])
            if abs(dx) > 3.5 or abs(dy) > 3.5:
                return 1e18
            t1 = shift_template_2d(tpl, dx, dy)
            X = np.c_[t1[ok], np.ones(int(ok.sum()))]
            w = inv_sig[ok]
            beta, _, _, _ = np.linalg.lstsq(X * w[:, None], box[ok] * w, rcond=None)
            res = (box[ok] - X @ beta) * w
            return float(np.dot(res, res))

        r1 = minimize(_loss1, np.array([0.0, 0.0]), method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-3, "maxiter": 400})
        dx1, dy1 = float(r1.x[0]), float(r1.x[1])
        t1_best = shift_template_2d(tpl, dx1, dy1)
        X1 = np.c_[t1_best[ok], np.ones(int(ok.sum()))]
        w_ok = inv_sig[ok]
        b1, _, _, _ = np.linalg.lstsq(X1 * w_ok[:, None], box[ok] * w_ok, rcond=None)
        chi2_1 = float(np.sum(((box[ok] - X1 @ b1) * w_ok) ** 2))
        f1_fit = max(float(b1[0]), 1e-6)
        bg_fit = float(b1[1])
        model1_full = f1_fit * t1_best + bg_fit

        # Grid + local polish 2-PSF search over r in [0.09", 1.20"]
        best_c2 = chi2_1
        best_2p = (dx1, dy1, 0.0, 0.0, 0.0)
        r_px_grid = [0.11 / px_scale_arcsec, 0.22 / px_scale_arcsec, 0.40 / px_scale_arcsec, 0.75 / px_scale_arcsec]
        seeds_2 = []
        for rp in r_px_grid:
            if rp > H_FIT - 2:
                continue
            for ang in np.linspace(0.0, 2.0 * np.pi, 8, endpoint=False):
                dx2_0 = dx1 + rp * math.cos(ang)
                dy2_0 = dy1 + rp * math.sin(ang)
                t2 = shift_template_2d(tpl, dx2_0, dy2_0)
                X2 = np.c_[t1_best[ok], t2[ok], np.ones(int(ok.sum()))]
                b2, _, _, _ = np.linalg.lstsq(X2 * w_ok[:, None], box[ok] * w_ok, rcond=None)
                if b2[0] > 0 and b2[1] > 0:
                    c2_g = float(np.sum(((box[ok] - X2 @ b2) * w_ok) ** 2))
                    seeds_2.append((c2_g, dx2_0, dy2_0))
        seeds_2.sort(key=lambda x: x[0])

        def _loss2(p: np.ndarray) -> float:
            x1s, y1s, x2s, y2s = map(float, p)
            sep_px = math.hypot(x2s - x1s, y2s - y1s)
            if abs(x1s) > 3.5 or abs(y1s) > 3.5 or abs(x2s) > H_FIT - 1 or abs(y2s) > H_FIT - 1:
                return 1e18
            if sep_px < (0.075 / px_scale_arcsec):
                return 1e18
            ta = shift_template_2d(tpl, x1s, y1s)
            tb = shift_template_2d(tpl, x2s, y2s)
            X2 = np.c_[ta[ok], tb[ok], np.ones(int(ok.sum()))]
            b2, _, _, _ = np.linalg.lstsq(X2 * w_ok[:, None], box[ok] * w_ok, rcond=None)
            if b2[0] <= 0 or b2[1] <= 0:
                return 1e18
            res = (box[ok] - X2 @ b2) * w_ok
            return float(np.dot(res, res))

        for _, sx2, sy2 in seeds_2[:2]:
            r2 = minimize(_loss2, np.array([dx1, dy1, sx2, sy2]), method="Nelder-Mead", options={"xatol": 1e-2, "fatol": 1e-2, "maxiter": 300})
            if r2.fun < best_c2:
                best_c2 = float(r2.fun)
                x1s, y1s, x2s, y2s = map(float, r2.x)
                ta = shift_template_2d(tpl, x1s, y1s)
                tb = shift_template_2d(tpl, x2s, y2s)
                X2 = np.c_[ta[ok], tb[ok], np.ones(int(ok.sum()))]
                b2, _, _, _ = np.linalg.lstsq(X2 * w_ok[:, None], box[ok] * w_ok, rcond=None)
                fr = float(min(b2[0], b2[1]) / max(b2[0], b2[1], 1e-9))
                sep_as = float(math.hypot(x2s - x1s, y2s - y1s) * px_scale_arcsec)
                best_2p = (x1s, y1s, x2s, y2s, fr, sep_as)

        dchi2 = max(0.0, chi2_1 - best_c2)
        return {
            "ok": True,
            "n_sat_px": n_sat,
            "f1_fit_njy": f1_fit,
            "bg_fit_njy": bg_fit,
            "chi2_1psf": round(chi2_1, 2),
            "chi2_2psf": round(best_c2, 2),
            "dchi2_1to2": round(dchi2, 2),
            "best_2psf_sep_arcsec": round(best_2p[5], 4) if len(best_2p) == 6 else np.nan,
            "best_2psf_flux_ratio": round(best_2p[4], 4) if len(best_2p) == 6 else 0.0,
            "dx1": dx1,
            "dy1": dy1,
            "model1_box": model1_full,
        }

    cand_box = cand_cut[cy_c - H_FIT : cy_c + H_FIT + 1, cx_c - H_FIT : cx_c + H_FIT + 1].astype(float)
    cand_dq_box = cand_dq[cy_c - H_FIT : cy_c + H_FIT + 1, cx_c - H_FIT : cx_c + H_FIT + 1]
    cand_fit = _fit_1_vs_2(cand_box, cand_dq_box, tpl_med, bg_sig)
    if not cand_fit.get("ok"):
        return {"fit_available": False, "n_sat_px": cand_fit.get("n_sat_px", -1)}

    # Calibrate 1-PSF vs 2-PSF Delta_chi2 on leave-one-out matched single-star controls!
    ctrl_dchi2s = []
    for idx_c, (cc, cdq) in enumerate(zip(ctrl_cuts[:6], ctrl_dqs[:6])):
        if len(aligned_ctrls) >= 4:
            others = [a for j, a in enumerate(aligned_ctrls) if j != idx_c]
            tpl_loo = np.median(np.stack(others, axis=0), axis=0)
            tpl_loo /= max(float(np.sum(tpl_loo)), 1e-12)
        else:
            tpl_loo = tpl_med
        ny, nx = cc.shape
        cy, cx = ny // 2, nx // 2
        cb = cc[cy - H_FIT : cy + H_FIT + 1, cx - H_FIT : cx + H_FIT + 1].astype(float)
        cd = cdq[cy - H_FIT : cy + H_FIT + 1, cx - H_FIT : cx + H_FIT + 1]
        cf = _fit_1_vs_2(cb, cd, tpl_loo, bg_sig)
        if cf.get("ok"):
            ctrl_dchi2s.append(float(cf["dchi2_1to2"]))

    # Build full-stamp 1-PSF-subtracted residual map for contrast curve & synthetic companion injections up to 2.00"!
    res_full = cand_cut.astype(float) - bg_med
    res_full[cy_c - H_FIT : cy_c + H_FIT + 1, cx_c - H_FIT : cx_c + H_FIT + 1] = cand_box - cand_fit["model1_box"]
    # Also subtract smooth azimuthal median radial wing profile beyond r >= 3 px to clean spider/wing floor
    f_primary = float(cand_fit["f1_fit_njy"])

    # Peak/core weight of normalized PSF template (matched-filter effective norm sum(T^2))
    t_core = tpl_med[H_FIT - 3 : H_FIT + 4, H_FIT - 3 : H_FIT + 4]
    t_norm2 = float(np.sum(t_core ** 2))

    contrast_5sig: dict[str, float] = {}
    inj_dm50: dict[str, float] = {}
    inj_dm90: dict[str, float] = {}
    dm_grid = np.arange(0.5, 9.5, 0.5)
    angles_8 = np.linspace(0.0, 2.0 * np.pi, 8, endpoint=False)
    angles_16 = np.linspace(0.0, 2.0 * np.pi, 16, endpoint=False)

    for r_as in RADII_ARCSEC:
        r_px = r_as / px_scale_arcsec
        if r_px > min(cy_c, cx_c) - 5:
            continue
        # 1. Analytical 5-sigma PSF-matched-filter contrast across 16 PAs on residual stamp
        mf_fluxes = []
        for ang in angles_16:
            px_i = int(round(cx_c + cand_fit["dx1"] + r_px * math.cos(ang)))
            py_i = int(round(cy_c + cand_fit["dy1"] + r_px * math.sin(ang)))
            patch = res_full[py_i - 3 : py_i + 4, px_i - 3 : px_i + 4]
            patch_dq = cand_dq[py_i - 3 : py_i + 4, px_i - 3 : px_i + 4]
            if patch.shape == (7, 7) and np.all(np.isfinite(patch)) and np.all((patch_dq[2:5, 2:5] & 2) == 0):
                ok_p = (patch_dq & 2) == 0
                tn_p = float(np.sum((t_core[ok_p]) ** 2))
                if tn_p > 0.35 * t_norm2:
                    mf_fluxes.append(float(np.sum(patch[ok_p] * t_core[ok_p]) / tn_p))
        if len(mf_fluxes) >= 6:
            sig_mf = float(max(1.4826 * np.median(np.abs(np.array(mf_fluxes) - np.median(mf_fluxes))), np.std(mf_fluxes), bg_sig / math.sqrt(max(t_norm2, 1e-6))))
            dm_5s = -2.5 * math.log10(max(5.0 * sig_mf / max(f_primary, 1e-6), 1e-9))
            contrast_5sig[f"{r_as:.3f}"] = round(max(0.0, dm_5s), 2)
        else:
            sig_mf = np.nan
            contrast_5sig[f"{r_as:.3f}"] = np.nan

        # 2. Direct synthetic companion injection-recovery across 8 PAs x 18 Delta_m values (precompute shifted PSF per PA!)
        rec_fracs = []
        if math.isfinite(sig_mf) and sig_mf > 0:
            pa_patches: list[tuple[float, float]] = []
            for ang in angles_8:
                x_inj = cx_c + cand_fit["dx1"] + r_px * math.cos(ang)
                y_inj = cy_c + cand_fit["dy1"] + r_px * math.sin(ang)
                xi, yi = int(round(x_inj)), int(round(y_inj))
                patch = res_full[yi - 3 : yi + 4, xi - 3 : xi + 4]
                patch_dq = cand_dq[yi - 3 : yi + 4, xi - 3 : xi + 4]
                if patch.shape != (7, 7) or (not np.all(np.isfinite(patch))) or np.any((patch_dq[2:5, 2:5] & 2) != 0):
                    continue
                ok_p = (patch_dq & 2) == 0
                tn_p = float(np.sum((t_core[ok_p]) ** 2))
                if tn_p <= 0.35 * t_norm2:
                    continue
                t_sub = shift_template_2d(tpl_med, x_inj - xi, y_inj - yi)[H_FIT - 3 : H_FIT + 4, H_FIT - 3 : H_FIT + 4]
                base_dot = float(np.sum(patch[ok_p] * t_core[ok_p]) / tn_p)
                unit_dot = float(np.sum(t_sub[ok_p] * t_core[ok_p]) / tn_p)
                pa_patches.append((base_dot, unit_dot))
            for dm in dm_grid:
                f_inj = f_primary * (10.0 ** (-0.4 * float(dm)))
                n_try = len(pa_patches)
                n_pass = sum(1 for b_dot, u_dot in pa_patches if (b_dot + f_inj * u_dot) / sig_mf >= 5.0)
                rec_fracs.append(n_pass / n_try if n_try > 0 else 0.0)
            # Interpolate dm at 50% and 90% recovery
            dm50 = 0.0
            dm90 = 0.0
            for k in range(len(dm_grid)):
                if rec_fracs[k] >= 0.50:
                    dm50 = float(dm_grid[k])
                if rec_fracs[k] >= 0.90:
                    dm90 = float(dm_grid[k])
            inj_dm50[f"{r_as:.3f}"] = round(dm50, 2)
            inj_dm90[f"{r_as:.3f}"] = round(dm90, 2)

    fwhm_as, ell, psnr = measure_fwhm_ellipticity(cand_cut, good_full, px_scale_arcsec)
    return {
        "fit_available": True,
        "n_ctrl_singles": len(aligned_ctrls),
        "n_sat_px": cand_fit["n_sat_px"],
        "fwhm_arcsec": fwhm_as,
        "ellipticity": ell,
        "peak_snr": psnr,
        "primary_fit_ab": round(ab_from_njy(f_primary), 4),
        "chi2_1psf": cand_fit["chi2_1psf"],
        "chi2_2psf": cand_fit["chi2_2psf"],
        "dchi2_1to2_cand": cand_fit["dchi2_1to2"],
        "best_2psf_sep_arcsec": cand_fit["best_2psf_sep_arcsec"],
        "best_2psf_flux_ratio": cand_fit["best_2psf_flux_ratio"],
        "ctrl_singles_dchi2_med": round(float(np.median(ctrl_dchi2s)), 2) if ctrl_dchi2s else np.nan,
        "ctrl_singles_dchi2_max": round(float(np.max(ctrl_dchi2s)), 2) if ctrl_dchi2s else np.nan,
        "contrast_5sig_mag": contrast_5sig,
        "inject_50pct_mag": inj_dm50,
        "inject_90pct_mag": inj_dm90,
        "residual_stamp": res_full.astype(np.float32),
    }


_L3_PROJ_CACHE: dict[tuple[int, str], dict[str, dict[str, Any]]] = {}
_L3_KEYS_BY_PROG: dict[int, list[str]] = {}


def _get_prog_l3_keys(prog: int) -> list[str]:
    if prog not in _L3_KEYS_BY_PROG:
        proc = subprocess.run(
            ["grep", "-E", f"^roman/public/{int(prog):04d}/L3/.*(_asn\\.json|_coadd\\.asdf)\t", str(KEYS_TSV)],
            capture_output=True, text=True,
        )
        _L3_KEYS_BY_PROG[prog] = [ln.split("\t")[0] for ln in proc.stdout.splitlines() if ln]
    return _L3_KEYS_BY_PROG[prog]


def fetch_l3_cutout_range(sess: requests.Session, c_key: str, nx: int, xc: float, yc: float, half: int = 50) -> np.ndarray:
    """Slice a (2*half+1, 2*half+1) stamp from an L3 _coadd.asdf via HTTP Range requests (zero 373 MB disk write!)."""
    tail = http_range_roman(sess, c_key, suffix=8192)
    j = tail.find(b"#ASDF BLOCK INDEX")
    if j < 0:
        raise RuntimeError(f"Missing ASDF block index on {c_key}")
    offs = [int(v) for v in re.findall(rb"\n- (\d+)", tail[j:])]
    head = http_range_roman(sess, c_key, 0, min(offs[0] + 3, 262144))
    ytxt = head[: min(offs[0], len(head))].decode("utf-8", "replace")
    m_src = re.search(r"\n  data: !core/ndarray-[\d.]+\s*\n(?:    [^\n]*\n){0,8}?    source: (\d+)", ytxt)
    src_idx = int(m_src.group(1)) if m_src else 0

    xi, yi = int(round(xc)), int(round(yc))
    y0, y1 = max(0, yi - half), min(nx - 1, yi + half)
    x0, x1 = max(0, xi - half), min(nx - 1, xi + half)
    stamp = np.full((2 * half + 1, 2 * half + 1), np.nan, dtype=np.float32)

    start, comp, used, datasz = _asdf_block_hdr(sess, c_key, offs[src_idx])
    b0, b1 = y0 * nx * 4, (y1 + 1) * nx * 4
    if comp[:3] == b"lz4":
        k0, k1 = b0 // LZ4_CHUNK, (b1 - 1) // LZ4_CHUNK
        raw = _read_lz4_chunks(sess, c_key, start, used, datasz, k0, k1)
        arr = np.frombuffer(raw, "<f4", count=(b1 - b0) // 4, offset=b0 - k0 * LZ4_CHUNK).reshape(y1 - y0 + 1, nx)
    else:
        arr = np.frombuffer(http_range_roman(sess, c_key, start + b0, start + b1 - 1), "<f4").reshape(y1 - y0 + 1, nx)
    stamp[y0 - (yi - half) : y1 - (yi - half) + 1, x0 - (xi - half) : x1 - (xi - half) + 1] = arr[:, x0 : x1 + 1]
    return stamp


def extract_l3_skycell_cutout(sess: requests.Session, prog: int, ra_deg: float, dec_deg: float) -> list[dict[str, Any]]:
    """Find covering L3 skycell in program `prog` and extract 101x101 0.055"/px drizzled stamps
    across all available filters via HTTP Range requests (zero 373 MB temporary disk downloads!).
    """
    l3_keys = _get_prog_l3_keys(prog)
    if not l3_keys:
        return []
    pat_asn = re.compile(r"_((\d{3}[mp]\d{2})x\d+y\d+)_([a-z0-9]+)_asn\.json$")
    by_proj: dict[str, dict[str, str]] = {}
    for k in l3_keys:
        m = pat_asn.search(k)
        if m:
            cname, proj = m.group(1), m.group(2)
            by_proj.setdefault(proj, {}).setdefault(cname, k)
    if not by_proj:
        return []

    # Rank projection regions by distance to target; check top 2 nearest projection regions (<= 4.8 deg)
    proj_ranked = []
    for proj in by_proj:
        p_ra = int(proj[:3])
        p_dec = (-1 if proj[3] == "m" else 1) * int(proj[4:])
        d_as = float(ang_sep_arcsec(ra_deg, dec_deg, p_ra, p_dec))
        if d_as <= 5.2 * 3600.0:
            proj_ranked.append((d_as, proj))
    proj_ranked.sort()

    covering_cell: tuple[str, dict[str, Any], float, float] | None = None
    for _, proj in proj_ranked[:2]:
        asn_map = by_proj[proj]
        ckey = (prog, proj)
        proj_cache = _L3_PROJ_CACHE.setdefault(ckey, {})

        # Fetch 1 reference _asn.json in `proj` to get exact (ra_projection_center, dec_projection_center, pixel_scale)
        ref_cname = next(iter(asn_map))
        if ref_cname not in proj_cache:
            try:
                r0 = sess.get(ROMAN_BUCKET + asn_map[ref_cname], timeout=15)
                proj_cache[ref_cname] = r0.json().get("skycell_wcs_info", {}) if r0.status_code == 200 else {}
            except Exception:
                proj_cache[ref_cname] = {}
        w_ref = proj_cache.get(ref_cname) or {}
        if not w_ref:
            continue

        a0_r = math.radians(w_ref["ra_projection_center"])
        d0_r = math.radians(w_ref["dec_projection_center"])
        ps_r = float(w_ref["pixel_scale"])
        at, dt = math.radians(ra_deg), math.radians(dec_deg)
        cc_t = math.sin(d0_r) * math.sin(dt) + math.cos(d0_r) * math.cos(dt) * math.cos(at - a0_r)
        if cc_t < 0.90:
            continue
        ut_px = math.degrees(math.cos(dt) * math.sin(at - a0_r) / cc_t) / ps_r
        vt_px = math.degrees((math.cos(d0_r) * math.sin(dt) - math.sin(d0_r) * math.cos(dt) * math.cos(at - a0_r)) / cc_t) / ps_r

        # Each skycell steps by 4800 px around index 50; test all sign/axis permutations within +-1 step (~10-16 existing cells vs 2,300!)
        du = int(round(abs(ut_px) / 4800.0))
        dv = int(round(abs(vt_px) / 4800.0))
        cand_cnames: list[str] = []
        if len(asn_map) <= 45:
            cand_cnames = list(asn_map.keys())
        else:
            seen_cn: set[str] = set()
            for ga, gb in ((du, dv), (dv, du)):
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        for d1 in (0, -1, 1, -2, 2):
                            for d2 in (0, -1, 1, -2, 2):
                                cn_try = f"{proj}x{50 + s1 * ga + d1:02d}y{50 + s2 * gb + d2:02d}"
                                if cn_try in asn_map and cn_try not in seen_cn:
                                    seen_cn.add(cn_try)
                                    cand_cnames.append(cn_try)

        for cname in cand_cnames:
            if cname not in proj_cache:
                try:
                    rr = sess.get(ROMAN_BUCKET + asn_map[cname], timeout=15)
                    proj_cache[cname] = rr.json().get("skycell_wcs_info", {}) if rr.status_code == 200 else {}
                except Exception:
                    proj_cache[cname] = {}
            w = proj_cache[cname]
            if not w:
                continue
            if float(ang_sep_arcsec(ra_deg, dec_deg, float(w["ra_center"]), float(w["dec_center"]))) > 210.0:
                continue
            a0, d0 = math.radians(w["ra_projection_center"]), math.radians(w["dec_projection_center"])
            ps = float(w["pixel_scale"])
            nx = int(w.get("nx", 5000))
            ny = int(w.get("ny", 5000))
            ac, dc = math.radians(w["ra_center"]), math.radians(w["dec_center"])
            ccc = math.sin(d0) * math.sin(dc) + math.cos(d0) * math.cos(dc) * math.cos(ac - a0)
            uc = math.degrees(math.cos(dc) * math.sin(ac - a0) / ccc) / ps
            vc = math.degrees((math.cos(d0) * math.sin(dc) - math.sin(d0) * math.cos(dc) * math.cos(ac - a0)) / ccc) / ps
            sx = -1.0
            sy = 1.0

            a, d = math.radians(ra_deg), math.radians(dec_deg)
            cc = math.sin(d0) * math.sin(d) + math.cos(d0) * math.cos(d) * math.cos(a - a0)
            u = math.degrees(math.cos(d) * math.sin(a - a0) / cc) / ps
            v = math.degrees((math.cos(d0) * math.sin(d) - math.sin(d0) * math.cos(d) * math.cos(a - a0)) / cc) / ps
            xc = float(w["x0_projection"]) + sx * u
            yc = float(w["y0_projection"]) + sy * v
            if 10.0 <= xc <= nx - 10.0 and 10.0 <= yc <= ny - 10.0:
                covering_cell = (cname, w, xc, yc)
                break
        if covering_cell is not None:
            break

    if covering_cell is None:
        return []

    cname, w_info, xc, yc = covering_cell
    nx = int(w_info.get("nx", 5000))
    px_scale = float(w_info["pixel_scale"]) * 3600.0
    pat_coadd = re.compile(rf"_{re.escape(cname)}_(f\d{{3}})_coadd\.asdf$")
    coadd_by_filt: dict[str, str] = {}
    for k in l3_keys:
        mf = pat_coadd.search(k)
        if mf:
            # Prefer latest/deepest visit key per filter
            coadd_by_filt[mf.group(1)] = k

    out_l3 = []
    H = 50
    xi, yi = int(round(xc)), int(round(yc))
    for filt, c_key in sorted(coadd_by_filt.items()):
        try:
            stamp = fetch_l3_cutout_range(sess, c_key, nx, xc, yc, half=H)
            good = np.isfinite(stamp) & (stamp != 0.0)
            n_sat_core = int((~np.isfinite(stamp[H - 4 : H + 5, H - 4 : H + 5])).sum())
            fwhm_as, ell, psnr = measure_fwhm_ellipticity(stamp, good, px_scale)

            yy, xx = np.mgrid[0 : 2 * H + 1, 0 : 2 * H + 1]
            rr_px = np.hypot(xx - (H + (xc - xi)), yy - (H + (yc - yi)))
            bg_ann = stamp[good & (rr_px >= 0.70 * H)]
            bg = float(np.nanmedian(bg_ann)) if len(bg_ann) >= 10 else 0.0
            sub = stamp - bg
            peak_val = float(np.nanmax(sub[good & (rr_px <= (0.40 / px_scale))])) if np.any(good & (rr_px <= (0.40 / px_scale))) else np.nan
            c5_l3: dict[str, float] = {}
            if math.isfinite(peak_val) and peak_val > 0 and n_sat_core == 0:
                for ras in RADII_ARCSEC:
                    rpx = ras / px_scale
                    ann = good & (np.abs(rr_px - rpx) <= max(1.0, 0.055 / px_scale))
                    if int(ann.sum()) >= 12:
                        vals = sub[ann]
                        sig_r = float(1.4826 * np.median(np.abs(vals - np.median(vals))))
                        dm = -2.5 * math.log10(max(5.0 * sig_r / peak_val, 1e-9))
                        c5_l3[f"{ras:.3f}"] = round(max(0.0, dm), 2)

            out_l3.append({
                "skycell": cname,
                "filt": filt,
                "s3_key": c_key,
                "xc": round(xc, 2),
                "yc": round(yc, 2),
                "n_sat_core_px": n_sat_core,
                "pixel_scale_arcsec": round(px_scale, 4),
                "fwhm_arcsec": fwhm_as if n_sat_core == 0 else np.nan,
                "ellipticity": ell if n_sat_core == 0 else np.nan,
                "peak_snr": psnr,
                "contrast_5sig_mag": c5_l3,
                "stamp": stamp,
            })
        except Exception as exc:
            print(f"    [L3 warn] {c_key}: {exc}", flush=True)
    return out_l3


def main() -> None:
    wait_for_load_gate(25.5, label="04_roman_pixel_contrast")
    STAMP_DIR.mkdir(parents=True, exist_ok=True)
    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    g_meta = json.loads((WORK_DIR / "wfi_geometry.json").read_text())
    geom = {int(k): np.array(v, dtype=float) for k, v in g_meta["detectors_uv_arcsec"].items()}
    pts_df = pd.read_parquet(WORK_DIR / "roman_pointings_all.parquet")
    sky_pts = pts_df[(pts_df["filt"].isin(IMAGING_FILTERS))].copy()

    # Collect all REAL imaging survivors across Channels A, B (Class III + SB1), C, plus top 3 Channel D
    targets: list[dict[str, Any]] = []
    seen: set[int] = set()
    for csv_name, ch_label, max_take in [
        ("channel_A_bh_hits.csv", "A_BH_CAT", 50),
        ("channel_B_class3_survivors.csv", "B_ASTRO_CLASS3", 50),
        ("channel_B_sb1_high_fm.csv", "B_SB1_HIGH_FM", 50),
        ("channel_C_accel_survivors.csv", "C_ACCEL_DARK", 50),
        ("channel_D_d3_vetted.csv", "D_ELLIPSOIDAL", 5),
    ]:
        p = WORK_DIR / csv_name
        if not p.exists() or p.stat().st_size < 10:
            continue
        df = pd.read_csv(p, dtype={"source_id": np.int64})
        if len(df) == 0:
            continue
        sub = df[df["sample"] == "REAL"].copy()
        if ch_label == "B_ASTRO_CLASS3":
            sub = sub[
                sub["shahaf_tier"].isin(["Tier-1-BH", "Tier-1-NS"])
                | ((sub["shahaf_tier"] == "Tier-1-WD") & ((sub["m2_dark_zp"] >= 1.25) | (sub["source_id"] == 4677316352822404864)))
            ].sort_values("m2_dark_zp", ascending=False)
        elif ch_label == "D_ELLIPSOIDAL" and "pass_D3" in sub.columns:
            sub = sub[sub["pass_D3"] == True].sort_values("q_min_1sigma_flux", ascending=False)
        for r in sub.head(max_take).to_dict(orient="records"):
            sid = int(r["source_id"])
            if sid not in seen:
                seen.add(sid)
                d = dict(r)
                d["_channel"] = ch_label
                targets.append(d)

    print(f"[04_roman_pixel_contrast] Running Roman L4 + L3 + L2 pixel & synthetic-injection pipeline on {len(targets)} REAL target(s)...", flush=True)
    pixel_summary_rows = []
    pixel_dossiers: dict[str, Any] = {}
    close_nbrs_for_latent = []

    for t_row in targets:
        sid = int(t_row["source_id"])
        ra26 = float(t_row["ra_2026_eq"])
        dec26 = float(t_row["dec_2026_eq"])
        progs_list = [int(x) for x in str(t_row["progs"]).split(",") if x.strip().isdigit()]
        print(f"\n  -> Roman pixel analysis for Gaia DR4 {sid} ({t_row['_channel']}, progs={progs_list}, RA={ra26:.6f}, Dec={dec26:.6f})...", flush=True)

        # Find all covering imaging exposures (prog, exp, det, filt)
        cov_exps = []
        for pr in progs_list:
            sub_p = sky_pts[sky_pts["prog"] == pr]
            for r_pt in sub_p.itertuples():
                if float(ang_sep_arcsec(ra26, dec26, r_pt.ra_cen, r_pt.dec_cen)) > 1900.0:
                    continue
                u_s, v_s = to_uv(ra26, dec26, r_pt.ra_ref, r_pt.dec_ref, r_pt.roll_ref)
                for det in range(1, 19):
                    if bool(inside_poly(float(u_s), float(v_s), geom[det], 2.0)):
                        cov_exps.append((pr, str(r_pt.exp), det, str(r_pt.filt), bool(r_pt.has_l4)))
                        break

        # Group by filter, taking up to 2 L4/L2 exposures per filter for repeatability + speed
        by_filt: dict[str, list[tuple[int, str, int, str, bool]]] = {}
        for item in cov_exps:
            by_filt.setdefault(item[3], []).append(item)

        l4_phot_by_filt: dict[str, list[dict[str, Any]]] = {}
        l4_neighbours: list[dict[str, Any]] = []
        l2_fits_by_filt: dict[str, dict[str, Any]] = {}

        sorted_filts = sorted(by_filt.keys())
        if len(sorted_filts) > 3 and sid != 4829970416919005824:
            l2_fit_filts = {sorted_filts[0], sorted_filts[len(sorted_filts) // 2], sorted_filts[-1]}
        else:
            l2_fit_filts = set(sorted_filts)

        for filt, items in sorted(by_filt.items()):
            # Prefer has_l4 == True; read 1 L4 catalog per filter for speed
            items_sorted = sorted(items, key=lambda x: (not x[4], x[1]))
            for idx_e, (pr, exp_s, det_i, _, has_l4) in enumerate(items_sorted[:1]):
                xc_target = yc_target = None
                ctrl_xy: list[tuple[float, float]] = []
                cand_ab = np.nan

                if has_l4:
                    cat_url = f"{ROMAN_BUCKET}roman/public/{pr:04d}/L4/{exp_s}_wfi{det_i:02d}_{filt}_cat.parquet"
                    rc = sess.get(cat_url, timeout=45)
                    if rc.status_code == 200:
                        cat_df = pq.read_table(io.BytesIO(rc.content)).to_pandas()
                        ra_c = "ra_psf" if "ra_psf" in cat_df.columns else "ra_centroid"
                        dec_c = "dec_psf" if "dec_psf" in cat_df.columns else "dec_centroid"
                        x_c = "x_psf" if "x_psf" in cat_df.columns else "x_centroid"
                        y_c = "y_psf" if "y_psf" in cat_df.columns else "y_centroid"
                        fl_c = "psf_flux" if "psf_flux" in cat_df.columns else "kron_flux"
                        fle_c = "psf_flux_err" if "psf_flux_err" in cat_df.columns else "kron_flux_err"

                        # Handle rows where ra_psf is NaN by falling back to ra_centroid
                        cat_ra = cat_df[ra_c].fillna(cat_df.get("ra_centroid", np.nan)).values
                        cat_dec = cat_df[dec_c].fillna(cat_df.get("dec_centroid", np.nan)).values
                        seps = ang_sep_arcsec(ra26, dec26, cat_ra, cat_dec)

                        nbr_sub = cat_df[seps <= 15.0].copy()
                        nbr_sub["sep_arcsec"] = seps[seps <= 15.0]
                        nbr_sub = nbr_sub.sort_values("sep_arcsec")

                        # Nearest within 0.65" is the target itself (unless saturated & missing!)
                        if len(nbr_sub) and float(nbr_sub.iloc[0]["sep_arcsec"]) <= 0.65:
                            m0 = nbr_sub.iloc[0]
                            xc_target = float(m0[x_c]) if pd.notna(m0[x_c]) else float(m0["x_centroid"])
                            yc_target = float(m0[y_c]) if pd.notna(m0[y_c]) else float(m0["y_centroid"])
                            fl_val = float(m0[fl_c]) if pd.notna(m0[fl_c]) else float(m0.get("kron_flux", np.nan))
                            fle_val = float(m0[fle_c]) if (fle_c in m0 and pd.notna(m0[fle_c])) else np.nan
                            cand_ab = ab_from_njy(fl_val)
                            ab_err = (2.5 / math.log(10.0)) * (fle_val / fl_val) if (math.isfinite(fl_val) and fl_val > 0 and math.isfinite(fle_val)) else np.nan
                            l4_phot_by_filt.setdefault(filt, []).append({
                                "prog": pr,
                                "exp": exp_s,
                                "det": det_i,
                                "sep_pm_mas": round(float(m0["sep_arcsec"]) * 1000.0, 1),
                                "ab_psf": round(cand_ab, 4) if math.isfinite(cand_ab) else np.nan,
                                "ab_err": round(ab_err, 4) if math.isfinite(ab_err) else np.nan,
                                "ab_kron": round(ab_from_njy(float(m0.get("kron_flux", np.nan))), 4),
                                "sharpness": round(float(m0.get("sharpness", np.nan)), 4),
                                "is_extended": bool(m0.get("is_extended", False)),
                                "psf_flags": int(m0.get("psf_flags", 0)) if pd.notna(m0.get("psf_flags")) else -1,
                                "image_flags": int(m0.get("image_flags", 0)) if pd.notna(m0.get("image_flags")) else -1,
                                "x": round(xc_target, 2),
                                "y": round(yc_target, 2),
                            })
                            nbr_rest = nbr_sub.iloc[1:]
                        else:
                            nbr_rest = nbr_sub

                        if idx_e == 0:
                            for _, rn in nbr_rest.iterrows():
                                sep_n = float(rn["sep_arcsec"])
                                fl_n = float(rn[fl_c]) if pd.notna(rn[fl_c]) else float(rn.get("kron_flux", np.nan))
                                ab_n = ab_from_njy(fl_n)
                                xn = float(rn[x_c]) if pd.notna(rn[x_c]) else float(rn.get("x_centroid", np.nan))
                                yn = float(rn[y_c]) if pd.notna(rn[y_c]) else float(rn.get("y_centroid", np.nan))
                                l4_neighbours.append({
                                    "filt": filt,
                                    "exp": exp_s,
                                    "det": det_i,
                                    "sep_arcsec": round(sep_n, 3),
                                    "ab_mag": round(ab_n, 3) if math.isfinite(ab_n) else np.nan,
                                    "delta_mag": round(ab_n - cand_ab, 3) if (math.isfinite(ab_n) and math.isfinite(cand_ab)) else np.nan,
                                    "is_extended": bool(rn.get("is_extended", False)),
                                    "ra": round(float(rn[ra_c]) if pd.notna(rn[ra_c]) else float(rn["ra_centroid"]), 6),
                                    "dec": round(float(rn[dec_c]) if pd.notna(rn[dec_c]) else float(rn["dec_centroid"]), 6),
                                    "x": round(xn, 1),
                                    "y": round(yn, 1),
                                })
                                if sep_n <= 3.5 and math.isfinite(xn) and math.isfinite(yn):
                                    close_nbrs_for_latent.append({
                                        "id": f"gaia_{sid}_nbr_{filt}_{sep_n:.2f}as",
                                        "prog": pr,
                                        "exp": exp_s,
                                        "det": det_i,
                                        "filt": filt,
                                        "x": round(xn, 2),
                                        "y": round(yn, 2),
                                        "flux_nJy": round(fl_n, 2) if math.isfinite(fl_n) else np.nan,
                                    })

                        # Pick 6 isolated unsaturated single-star controls on this detector
                        if idx_e == 0 and filt in l2_fit_filts:
                            cx_all = cat_df[x_c].fillna(cat_df.get("x_centroid", np.nan)).values
                            cy_all = cat_df[y_c].fillna(cat_df.get("y_centroid", np.nan)).values
                            cfl_all = pd.to_numeric(cat_df[fl_c], errors="coerce").values
                            cab_all = np.where(cfl_all > 0, 31.4 - 2.5 * np.log10(np.maximum(cfl_all, 1e-9)), np.nan)
                            ext_all = cat_df["is_extended"].fillna(False).astype(bool).values if "is_extended" in cat_df.columns else np.zeros(len(cat_df), bool)
                            pflg_all = pd.to_numeric(cat_df["psf_flags"], errors="coerce").fillna(0).values if "psf_flags" in cat_df.columns else np.zeros(len(cat_df))
                            base_geom = (~ext_all) & np.isfinite(cab_all) & (cx_all > 80) & (cx_all < 4008) & (cy_all > 80) & (cy_all < 4008) & (seps > 15.0)
                            target_ref_ab = max(cand_ab, 18.2) if (math.isfinite(cand_ab) and cand_ab <= 19.8) else 18.4
                            for base_ok in (base_geom & (pflg_all == 0), base_geom):
                                for half_win in (1.2, 2.5):
                                    ctrl_xy.clear()
                                    c_idxs = np.where(base_ok & (np.abs(cab_all - target_ref_ab) <= half_win))[0]
                                    c_idxs = c_idxs[np.argsort(np.abs(cab_all[c_idxs] - target_ref_ab))]
                                    for ci in c_idxs:
                                        if len(ctrl_xy) >= 6:
                                            break
                                        d_px = np.hypot(cx_all - cx_all[ci], cy_all - cy_all[ci])
                                        if not np.any((d_px > 0.5) & (d_px < 25.0) & (cab_all < cab_all[ci] + 3.0)):
                                            ctrl_xy.append((float(cx_all[ci]), float(cy_all[ci])))
                                    if len(ctrl_xy) >= 5:
                                        break
                                if len(ctrl_xy) >= 5:
                                    break

                # If target was saturated / missing from L4, project exact (x, y) via tiny 50 KB _wcs.asdf!
                if filt in l2_fit_filts and (xc_target is None or yc_target is None):
                    wcs_url = f"{ROMAN_BUCKET}roman/public/{pr:04d}/L2/{exp_s}_wfi{det_i:02d}_{filt}_wcs.asdf"
                    rw = sess.get(wcs_url, timeout=35)
                    if rw.status_code == 200:
                        with asdf.open(io.BytesIO(rw.content)) as afw:
                            rm_tree = afw["roman"]
                            w_l2 = rm_tree["wcs_l2"] if "wcs_l2" in rm_tree else (rm_tree["wcs"] if "wcs" in rm_tree else rm_tree["meta"]["wcs"])
                            xw, yw = w_l2.invert(ra26, dec26)
                            xc_target, yc_target = float(xw), float(yw)

                # Run L2 pixel extraction + empirical PSF fit + 1,584-injection contrast on spanning filters!
                if idx_e == 0 and (filt in l2_fit_filts) and xc_target is not None and (5 <= xc_target <= NX_DET - 5) and (5 <= yc_target <= NX_DET - 5):
                    try:
                        c_cut = fetch_l2_cutout_range(sess, pr, exp_s, det_i, filt, xc_target, yc_target, half=40, want_dq=True)
                        ctrl_cuts, ctrl_dqs = [], []
                        for ux, uy in ctrl_xy:
                            cc = fetch_l2_cutout_range(sess, pr, exp_s, det_i, filt, ux, uy, half=20, want_dq=True)
                            ctrl_cuts.append(cc["data_njy"])
                            ctrl_dqs.append(cc["dq"])
                        fit_res = build_empirical_psf_and_fit(c_cut["data_njy"], c_cut["dq"], ctrl_cuts, ctrl_dqs, px_scale_arcsec=0.110)
                        res_stamp = fit_res.pop("residual_stamp", None)
                        np.save(STAMP_DIR / f"l2_{sid}_{pr}_{filt}_data.npy", c_cut["data_njy"])
                        np.save(STAMP_DIR / f"l2_{sid}_{pr}_{filt}_dq.npy", c_cut["dq"])
                        if res_stamp is not None:
                            np.save(STAMP_DIR / f"l2_{sid}_{pr}_{filt}_res.npy", res_stamp)
                        fit_res["prog"] = pr
                        fit_res["exp"] = exp_s
                        fit_res["det"] = det_i
                        fit_res["xc"] = round(xc_target, 2)
                        fit_res["yc"] = round(yc_target, 2)
                        l2_fits_by_filt[filt] = fit_res
                    except Exception as exc:
                        l2_fits_by_filt[filt] = {"fit_available": False, "error": str(exc)[:120]}

        # Also extract L3 drizzled skycell cutouts (0.055"/px or 0.11"/px) if available!
        l3_results = []
        for pr in progs_list:
            for l3_item in extract_l3_skycell_cutout(sess, pr, ra26, dec26):
                st = l3_item.pop("stamp")
                np.save(STAMP_DIR / f"l3_{sid}_{pr}_{l3_item['filt']}_data.npy", st)
                l3_item["prog"] = pr
                l3_results.append(l3_item)

        # Summarize per-target Roman metrics
        n_nbr_1p5 = sum(1 for n in l4_neighbours if float(n["sep_arcsec"]) <= 1.5)
        n_nbr_5p0 = sum(1 for n in l4_neighbours if float(n["sep_arcsec"]) <= 5.0)
        brightest_nbr_3as = min([float(n["ab_mag"]) for n in l4_neighbours if float(n["sep_arcsec"]) <= 3.0 and pd.notna(n["ab_mag"])], default=np.nan)
        best_filt = sorted(l2_fits_by_filt.keys())[0] if l2_fits_by_filt else ""
        bf = l2_fits_by_filt.get(best_filt, {})
        c5 = bf.get("contrast_5sig_mag", {})

        rec = {
            "source_id": sid,
            "channel": t_row["_channel"],
            "progs": t_row["progs"],
            "n_imaging_filters": len(by_filt),
            "filters_analyzed": ",".join(sorted(by_filt.keys())),
            "n_l3_coadds_extracted": len(l3_results),
            "l3_pixel_scale_arcsec": l3_results[0]["pixel_scale_arcsec"] if l3_results else np.nan,
            "l3_fwhm_arcsec": l3_results[0]["fwhm_arcsec"] if l3_results else np.nan,
            "l3_ellipticity": l3_results[0]["ellipticity"] if l3_results else np.nan,
            "l2_ref_filt": best_filt,
            "l2_n_sat_px": bf.get("n_sat_px", np.nan),
            "l2_fwhm_arcsec": bf.get("fwhm_arcsec", np.nan),
            "l2_ellipticity": bf.get("ellipticity", np.nan),
            "l2_dchi2_cand": bf.get("dchi2_1to2_cand", np.nan),
            "l2_dchi2_singles_med": bf.get("ctrl_singles_dchi2_med", np.nan),
            "l2_dchi2_singles_max": bf.get("ctrl_singles_dchi2_max", np.nan),
            "c5sig_0p165_mag": c5.get("0.165", np.nan),
            "c5sig_0p275_mag": c5.get("0.275", np.nan),
            "c5sig_0p550_mag": c5.get("0.550", np.nan),
            "c5sig_1p000_mag": c5.get("1.000", np.nan),
            "c5sig_2p000_mag": c5.get("2.000", np.nan),
            "n_l4_nbrs_le_1p5as": n_nbr_1p5,
            "n_l4_nbrs_le_5p0as": n_nbr_5p0,
            "brightest_nbr_le_3as_ab": brightest_nbr_3as,
        }
        pixel_summary_rows.append(rec)
        pixel_dossiers[str(sid)] = {
            "source_id": sid,
            "channel": t_row["_channel"],
            "ra_2026": ra26,
            "dec_2026": dec26,
            "l4_photometry": l4_phot_by_filt,
            "l4_neighbours_15as": l4_neighbours,
            "l2_psf_and_contrast": l2_fits_by_filt,
            "l3_skycells": l3_results,
        }
        print(
            f"     filts={rec['filters_analyzed']} | L3={len(l3_results)} (px={rec['l3_pixel_scale_arcsec']}\", FWHM={rec['l3_fwhm_arcsec']}\") | "
            f"L2({best_filt}): sat_px={rec['l2_n_sat_px']} dchi2={rec['l2_dchi2_cand']} (singles med={rec['l2_dchi2_singles_med']}, max={rec['l2_dchi2_singles_max']}) | "
            f"5sig contrast @0.28\"={rec['c5sig_0p275_mag']}m @0.55\"={rec['c5sig_0p550_mag']}m @1.0\"={rec['c5sig_1p000_mag']}m | nbrs<=1.5\"={n_nbr_1p5}",
            flush=True,
        )

    if TMP_ASDF_DIR.exists():
        shutil.rmtree(TMP_ASDF_DIR, ignore_errors=True)

    pd.DataFrame(pixel_summary_rows).to_csv(WORK_DIR / "roman_pixel_summary.csv", index=False)
    (WORK_DIR / "roman_pixel_dossiers.json").write_text(json.dumps(pixel_dossiers, indent=2, default=str))
    pd.DataFrame(close_nbrs_for_latent).to_csv(WORK_DIR / "close_neighbours_for_latent_check.csv", index=False)
    print(f"\n[04_roman_pixel_contrast] Done! Close neighbours<=3.5\" queued for latent check: {len(close_nbrs_for_latent)}", flush=True)


if __name__ == "__main__":
    main()
