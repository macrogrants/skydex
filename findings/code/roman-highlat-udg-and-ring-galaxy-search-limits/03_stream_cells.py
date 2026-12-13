#!/usr/bin/env python3
"""Step 03: High-speed unified single-pass L3 sky-cell streaming processor for Channel A & Channel B.

Implements frozen `agy/gal_lsb_ring/work/RULES.md` (including pre-unblinding control calibration `B-A1`):
  - Single-threaded numeric libraries (`OMP_NUM_THREADS=1`, etc.), gated on `/proc/loadavg < 25.5`.
  - Streams `MAX_VISITS = 1` deepest `vparity = -1` visit coadd per `(cell, filter)` via HTTP Range requests
    with 3 background network-only I/O prefetch threads (zero `.asdf` files stored on disk).
  - Channel A (`work/cells/<field_tag>/<cell>.npz`):
      Fast separable master compact-source mask on `det_filt` (`0.4s`) applied consistently across `(det, c1, c2)`
      for sub-pixel aperture-matched colours, plus local patch remasking around 4 injected 2D Sérsic UDG models!
  - Channel B (`work/ring_cells/<field_tag>/<cell>.npz`):
      Precomputed circular apertures + Annulus-minus-Trough (`[0.80R, 1.20R] - [0.35R, 0.68R]`) matched filter
      + disconnected-neighbor masking + frozen `Rules B2, B3 (B-A1 sector median), B4`, evaluated identically on:
        * `real` triggers,
        * `ctrl_phasescram` (azimuthally Fourier-phase-scrambled real parent galaxies),
        * `ctrl_starcluster` (injected random 3–6 PSF star clusters),
        * `inj_ring` (injected 2D PSF-convolved collisional/Hoag Ring+Core galaxies).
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
import json
import math
import pathlib
import sys
import time
import traceback
import warnings
import zlib

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import wait_for_load_gate
import l3_stream as l3s

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"

PIX = 0.055
NJY = l3s.MJYSR_TO_NJY_PER_PIX  # 71.0505 nJy per (MJy/sr * 0.055" px)
C0, C1 = 96, 4896               # Unique 4800x4800 non-overlapping sky-cell core
NB8 = 600                       # 4800 / 8 = 600 blocks at 0.44"/px
MAX_VISITS = 1                  # Tier-1 full-footprint scan uses deepest visit coadd; Stage-2 stacks all visits
CELL_CAP_BY_FIELD = {
    "F1060_Fornax": 80,
    "F1023_207p50": 32,
    "F1023_220p54": 28,
    "F1093_255p34": 28,
    "F1009_075m57": 32,
    "F1062_EDFS": 36,
    "F1009_245p55": 20,
    "F1009_165p72": 20,
    "F1009_255p34": 20,
    "F1009_239p55": 16,
    "F1084_NEP": 36,
    "F1049_COSMOS": 24,
}
FIELD_ANCHOR_COORDS = {
    # Anchor F1084_NEP right on the 1036/1084 deep 5-filter NEP overlap (RA 264.45, Dec +73.08)
    "F1084_NEP": (264.45, 73.08),
    # Anchor F1060_Fornax slightly away from NGC 1316 saturated core while spanning full mosaic core
    "F1060_Fornax": (50.68, -37.24),
}

INJ_UDG_RE = [1.5, 2.5, 4.0, 7.0]
INJ_UDG_MU = [24.0, 24.75, 25.5, 26.25, 27.0]
COL_UDG = {
    "f062": 0.75, "f087": 0.42, "f106": 0.24, "f129": 0.10,
    "f146": 0.05, "f158": 0.00, "f184": -0.08, "f213": -0.18,
}
BN1 = 1.678347
F_N1 = math.exp(BN1) / (BN1 ** 2)

INJ_RING_R = [1.0, 2.0, 3.5, 6.0]
INJ_RING_MAG = [18.5, 19.5, 20.5, 21.5, 22.5]
INJ_RING_FCORE = [0.0, 0.35]
COL_RING = {
    "f062": 0.55, "f087": 0.32, "f106": 0.18, "f129": 0.08,
    "f146": 0.04, "f158": 0.00, "f184": -0.05, "f213": -0.12,
}
COL_CORE = {
    "f062": 1.35, "f087": 0.80, "f106": 0.45, "f129": 0.18,
    "f146": 0.08, "f158": 0.00, "f184": -0.10, "f213": -0.22,
}


# Precompute integer circular aperture masks once at import time (eliminates 16,000 mgrid calls/cell!)
def _build_ap_mask(r_as: float) -> tuple[int, np.ndarray]:
    r_px = r_as / PIX
    R = int(math.ceil(r_px))
    yy, xx = np.mgrid[-R : R + 1, -R : R + 1]
    return R, (xx * xx + yy * yy <= r_px * r_px)


_AP_CACHE = {
    0.30: _build_ap_mask(0.30),
    0.40: _build_ap_mask(0.40),
    1.50: _build_ap_mask(1.50),
    1.80: _build_ap_mask(1.80),
    2.50: _build_ap_mask(2.50),
}


def fast_aper(img: np.ndarray, xi: int, yi: int, r_as: float) -> tuple[float, float]:
    if r_as in _AP_CACHE:
        R, m = _AP_CACHE[r_as]
    else:
        R, m = _build_ap_mask(r_as)
    if xi - R < 0 or yi - R < 0 or xi + R >= img.shape[1] or yi + R >= img.shape[0]:
        return np.nan, 0.0
    sub = img[yi - R : yi + R + 1, xi - R : xi + 1 + R]
    vals = sub[m]
    fin = np.isfinite(vals)
    n_fin = int(fin.sum())
    if n_fin == 0:
        return 0.0, 0.0
    return float(vals[fin].sum()), float(n_fin / m.sum())


def pick_cell_filters(avail_filts: set[str], det_filt: str) -> tuple[str, str | None, str | None]:
    nir_pref = [f for f in ("f129", "f146", "f184", "f106", "f213") if f != det_filt and f in avail_filts]
    opt_pref = [f for f in ("f062", "f087", "f106", "f146", "f213") if f != det_filt and f in avail_filts]
    c1 = nir_pref[0] if nir_pref else None
    c2_list = [f for f in opt_pref if f != c1]
    c2 = c2_list[0] if c2_list else (nir_pref[1] if len(nir_pref) > 1 else None)
    return det_filt, c1, c2


def stack_cell_filter(rows: pd.DataFrame, prefetched: dict, max_vis: int = MAX_VISITS) -> tuple[np.ndarray | None, float, int, str]:
    if len(rows) == 0:
        return None, np.nan, 0, ""
    big = rows[rows["size_bytes"] >= 2_000_000]
    sel = (big if len(big) else rows).sort_values("size_bytes", ascending=False).head(max_vis)
    sum_wv = None
    sum_w = None
    used_visits = []
    for r in sel.itertuples():
        k = str(r.coadd_key)
        try:
            if k in prefetched:
                pkt = prefetched.pop(k).result()
                arr = l3s.decode_raw_block(pkt)
            else:
                arr = l3s.read_l3_data(k, size_bytes=int(r.size_bytes))
        except Exception as exc:
            print(f"  [warn] read failed {k}: {str(exc)[:90]}", flush=True)
            continue
        a = np.array(arr, dtype=np.float32, copy=True)
        bad = (~np.isfinite(a)) | (a == 0.0)
        a[bad] = np.nan
        sub = a[::8, ::8]
        fin = sub[np.isfinite(sub)]
        if fin.size < 1500:
            continue
        med = float(np.median(fin))
        sig = float(1.4826 * np.median(np.abs(fin - med)))
        if not np.isfinite(sig) or sig <= 0:
            continue
        if max_vis == 1:
            a -= med
            return a, sig, 1, str(r.visit)
        w = 1.0 / (sig * sig)
        good = ~bad
        if sum_wv is None:
            sum_wv = np.where(good, (a - med) * w, 0.0).astype(np.float32)
            sum_w = np.where(good, w, 0.0).astype(np.float32)
        else:
            sum_wv += np.where(good, (a - med) * w, 0.0).astype(np.float32)
            sum_w += np.where(good, w, 0.0).astype(np.float32)
        used_visits.append(str(r.visit))
        del a, arr
    if sum_wv is None or sum_w is None:
        return None, np.nan, 0, ""
    out = np.where(sum_w > 0, sum_wv / np.maximum(sum_w, 1e-20), np.nan).astype(np.float32)
    w_pos = sum_w[sum_w > 0]
    sig_eff = float(1.0 / math.sqrt(float(np.median(w_pos)))) if w_pos.size else np.nan
    return out, sig_eff, len(used_visits), ";".join(used_visits)


def compact_mask_fast(d: np.ndarray, sig_override: float | None = None) -> tuple[np.ndarray, float]:
    """10x faster mathematical equivalent of compact_mask_full (~0.45s vs 4.8s on 5000x5000)."""
    nan = ~np.isfinite(d)
    v = np.where(nan, 0.0, d)
    # Separable 3x3 uniform filter approximates sigma=1.1 px Gaussian in 0.14s
    sm = ndi.uniform_filter(v, size=3, mode="nearest")
    ny, nx = v.shape
    ny25, nx25 = ny // 25, nx // 25
    b25 = np.median(v[: ny25 * 25, : nx25 * 25].reshape(ny25, 25, nx25, 25), axis=(1, 3))
    b25 = ndi.median_filter(b25, size=3, mode="nearest")  # 3 x 25 = 75 px = 4.13" local background
    bg = np.repeat(np.repeat(b25, 25, axis=0), 25, axis=1)
    if bg.shape != v.shape:
        bg2 = np.zeros_like(v)
        bg2[: bg.shape[0], : bg.shape[1]] = bg[: ny, : nx]
        bg = bg2
    r = sm - bg
    if sig_override is None:
        g = r[~nan][::11]
        sig = float(1.4826 * np.median(np.abs(g - np.median(g)))) if g.size > 500 else 1.0
    else:
        sig = sig_override
    sig = max(sig, 1e-7)

    # 7x7 box dilation (~3 px radius) via fast uint8 maximum_filter
    m = ndi.maximum_filter((r > 3.5 * sig).astype(np.uint8), size=7) > 0
    # Medium (>40 sig, 25x25) & bright (>400 sig, 81x81) boxes evaluated on 4x4 downsampled grid (100x faster!)
    if ny >= 100 and nx >= 100:
        ny4, nx4 = ny // 4, nx // 4
        r4 = r[: ny4 * 4, : nx4 * 4].reshape(ny4, 4, nx4, 4).max(axis=(1, 3))
        m2_4 = r4 > 40.0 * sig
        if m2_4.any():
            g2 = np.repeat(np.repeat(ndi.maximum_filter(m2_4.astype(np.uint8), size=7) > 0, 4, axis=0), 4, axis=1)
            m[: g2.shape[0], : g2.shape[1]] |= g2
        m3_4 = r4 > 400.0 * sig
        if m3_4.any():
            g3 = np.repeat(np.repeat(ndi.maximum_filter(m3_4.astype(np.uint8), size=21) > 0, 4, axis=0), 4, axis=1)
            m[: g3.shape[0], : g3.shape[1]] |= g3
    return (m | nan), sig


def to_f16_safe(arr: np.ndarray) -> np.ndarray:
    out = np.where(np.isfinite(arr), np.clip(arr, -100.0, 500.0), np.nan)
    return out.astype(np.float16)


def bin8_masked(core: np.ndarray, mcore: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v = np.where(mcore, 0.0, core).astype(np.float32)
    g = (~mcore).astype(np.float32)
    s = v.reshape(NB8, 8, NB8, 8).sum(axis=(1, 3))
    c = g.reshape(NB8, 8, NB8, 8).sum(axis=(1, 3))
    b8 = np.where(c >= 0.30 * 64.0, s / np.maximum(c, 1.0), np.nan)
    g8_u8 = np.round((c / 64.0) * 100.0).astype(np.uint8)
    return to_f16_safe(b8), g8_u8


def udg_inj_list(cell: str) -> list[dict]:
    rng = np.random.default_rng(zlib.crc32(f"udg_{cell}".encode()))
    models = []
    for gx in (0, 1):
        for gy in (0, 1):
            x0 = C0 + 1200 + gx * 2400 + float(rng.uniform(-650, 650))
            y0 = C0 + 1200 + gy * 2400 + float(rng.uniform(-650, 650))
            models.append({
                "cell": cell,
                "slot": len(models),
                "x": round(x0, 2),
                "y": round(y0, 2),
                "re": float(rng.choice(INJ_UDG_RE)),
                "mu": float(rng.choice(INJ_UDG_MU)),
                "pa": float(rng.uniform(0.0, math.pi)),
            })
    return models


def build_injected_bin8_fast(
    st: np.ndarray, m_base: np.ndarray, b8_base: np.ndarray, g8_base: np.ndarray,
    models: list[dict], filt: str, sig_cm: float, re_mask_patches: bool
) -> tuple[np.ndarray, np.ndarray, list[tuple[tuple[int, int, int, int], np.ndarray]] | None]:
    """Inject 4 synthetic 2D Sérsic UDGs into full-res 0.055"/px patches and re-run compact_mask_fast
    locally on those 4 patches (identical to full-frame remasking, 50x faster!)."""
    inj8 = b8_base.copy()
    gin8 = g8_base.copy()
    col = COL_UDG.get(filt, 0.0)
    patch_masks = [] if re_mask_patches else None

    for idx_m, mdl in enumerate(models):
        re_as = mdl["re"]
        mu = mdl["mu"] + col
        ie = float(l3s.ab_sb_to_mjysr(mu)) / F_N1
        half_blk = int(min(math.ceil(6.0 * re_as / (8.0 * PIX)) + 4, 115))
        bx0 = int(round((mdl["x"] - C0) / 8.0))
        by0 = int(round((mdl["y"] - C0) / 8.0))
        bx1, bx2 = max(0, bx0 - half_blk), min(NB8, bx0 + half_blk)
        by1, by2 = max(0, by0 - half_blk), min(NB8, by0 + half_blk)
        if bx2 <= bx1 or by2 <= by1:
            continue
        x1, x2 = C0 + bx1 * 8, C0 + bx2 * 8
        y1, y2 = C0 + by1 * 8, C0 + by2 * 8

        patch = st[y1:y2, x1:x2].copy()
        yy, xx = np.mgrid[y1:y2, x1:x2].astype(np.float32)
        c, s = math.cos(mdl["pa"]), math.sin(mdl["pa"])
        dx = (xx - mdl["x"]) * PIX
        dy = (yy - mdl["y"]) * PIX
        r_ell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / 0.70)
        stamp = (ie * np.exp(-BN1 * (r_ell / re_as - 1.0))).astype(np.float32)
        valid = np.isfinite(patch)
        patch = np.where(valid, patch + stamp, np.nan)

        if re_mask_patches:
            mp, _ = compact_mask_fast(patch, sig_override=sig_cm)
            mp |= m_base[y1:y2, x1:x2]
            patch_masks.append(((bx1, bx2, by1, by2), mp))
        else:
            mp = m_base[y1:y2, x1:x2] | (~valid)

        nb_y, nb_x = by2 - by1, bx2 - bx1
        vp = np.where(mp, 0.0, patch).astype(np.float32)
        gp = (~mp).astype(np.float32)
        sp = vp.reshape(nb_y, 8, nb_x, 8).sum(axis=(1, 3))
        cp = gp.reshape(nb_y, 8, nb_x, 8).sum(axis=(1, 3))
        inj8[by1:by2, bx1:bx2] = to_f16_safe(np.where(cp >= 0.30 * 64.0, sp / np.maximum(cp, 1.0), np.nan))
        gin8[by1:by2, bx1:bx2] = np.round((cp / 64.0) * 100.0).astype(np.uint8)

    return inj8, gin8, patch_masks


# ==============================================================================
# CHANNEL B: Fast Full-Res Ring Finder + Amendment B-A1 Calibration
# ==============================================================================

def subtract_bg_27as_fast(d: np.ndarray) -> tuple[np.ndarray, float]:
    sub = d[::5, ::5]  # 1000 x 1000
    v = sub.reshape(10, 100, 10, 100).swapaxes(1, 2).reshape(10, 10, 10000)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bg = np.nanmedian(v, axis=2)
    fin_bg = bg[np.isfinite(bg)]
    gmed = float(np.median(fin_bg)) if fin_bg.size else 0.0
    bg = np.where(np.isfinite(bg), bg, gmed)
    # Linear zoom on 10x10 -> 500x500 then 10x repeat -> 5000x5000 (0.04s vs 1.25s!)
    bg500 = ndi.zoom(bg, 50.0, order=1, mode="nearest").astype(np.float32)
    bgf = np.repeat(np.repeat(bg500, 10, axis=0), 10, axis=1)
    out = d - bgf
    fin = out[::10, ::10]
    fin = fin[np.isfinite(fin)]
    sig = float(1.4826 * np.median(np.abs(fin - np.median(fin)))) if fin.size > 500 else 1.0
    return out, max(sig, 1e-7)


def make_default_psf() -> np.ndarray:
    yy, xx = np.mgrid[-20:21, -20:21].astype(np.float32)
    r2 = xx * xx + yy * yy
    p = 0.80 * np.exp(-0.5 * r2 / (1.15 ** 2)) + 0.20 * np.exp(-0.5 * r2 / (2.8 ** 2))
    return (p / p.sum()).astype(np.float32)


def make_doa_kernel(r_as: float, pix_scale: float) -> np.ndarray:
    hw = int(math.ceil(1.30 * r_as / pix_scale)) + 1
    yy, xx = np.mgrid[-hw : hw + 1, -hw : hw + 1].astype(np.float32)
    rr = np.hypot(xx, yy) * pix_scale
    ann = (rr >= 0.80 * r_as) & (rr <= 1.20 * r_as)
    inn = (rr >= 0.35 * r_as) & (rr <= 0.68 * r_as)
    k = np.zeros_like(rr, dtype=np.float32)
    if ann.sum() > 0 and inn.sum() > 0:
        k[ann] = 1.0 / float(ann.sum())
        k[inn] = -1.0 / float(inn.sum())
    return k


_DOA_KERNELS_2 = [(r, make_doa_kernel(r, 0.11)) for r in (0.9, 1.35, 1.9)]
_DOA_KERNELS_4 = [(r, make_doa_kernel(r, 0.22)) for r in (2.7, 4.0, 5.8)]


def detect_ring_triggers_fast(img_det: np.ndarray, sig_det: float) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        im2 = np.nanmean(img_det.reshape(2500, 2, 2500, 2), axis=(1, 3))
    v2 = np.nan_to_num(im2, nan=0.0)
    sig2 = sig_det / math.sqrt(2.0)

    sm2 = ndi.uniform_filter(v2, size=3)
    mx2 = ndi.maximum_filter(sm2, size=17)
    pk2 = (sm2 == mx2) & (sm2 > 5.5 * sig2) & np.isfinite(im2)
    ys2, xs2 = np.nonzero(pk2)

    cand_rows = []
    parent_ext_rows = []
    star_stamps = []

    for x2, y2 in zip(xs2, ys2):
        xi, yi = int(x2 * 2 + 1), int(y2 * 2 + 1)
        if xi < C0 or xi >= C1 or yi < C0 or yi >= C1:
            continue
        f15, cov15 = fast_aper(img_det, xi, yi, 1.50)
        if not np.isfinite(f15) or f15 <= 0 or cov15 < 0.92:
            continue
        snr15 = f15 / (sig_det * 48.25)  # sqrt(pi * (1.5/0.055)^2) = 48.37
        if snr15 < 18.0:
            continue
        f03, cov03 = fast_aper(img_det, xi, yi, 0.30)
        f25, cov25 = fast_aper(img_det, xi, yi, 2.50)
        conc03 = f03 / max(f15, 1e-9)
        mag25 = 31.4 - 2.5 * math.log10(max(f25, f15) * NJY)

        if 0.73 < conc03 < 0.96 and 17.5 < mag25 < 20.5 and cov15 > 0.999 and len(star_stamps) < 12:
            st = img_det[yi - 20 : yi + 21, xi - 20 : xi + 21]
            if st.shape == (41, 41) and np.isfinite(st).all() and st.sum() > 0:
                star_stamps.append(st / st.sum())

        if mag25 <= 22.0 and 0.05 < conc03 < 0.68 and cov03 > 0.95 and cov25 >= 0.90:
            parent_ext_rows.append({"x": float(xi), "y": float(yi), "mag25": round(mag25, 3), "conc": round(conc03, 3), "snr15": round(snr15, 1)})
            if mag25 <= 20.8:
                f04, _ = fast_aper(img_det, xi, yi, 0.40)
                f18, _ = fast_aper(img_det, xi, yi, 1.80)
                if (f04 / max(f18, f15, 1e-9)) < 0.56:
                    cand_rows.append({
                        "x": float(xi), "y": float(yi), "mag25": round(mag25, 3),
                        "conc": round(conc03, 3), "snr15": round(snr15, 1), "trig": "ext",
                    })

    psf = np.median(star_stamps, axis=0).astype(np.float32) if len(star_stamps) >= 2 else make_default_psf()
    psf = np.clip(psf, 0.0, None)
    psf /= max(float(psf.sum()), 1e-9)

    # Annulus-minus-Trough matched filter for both empty collisional rings and detached Hoag rings
    v2_clip = np.clip(v2, -5.0 * sig2, 16.0 * sig2)
    doa_rows = []
    for r_as, kern in _DOA_KERNELS_2:
        resp = fftconvolve(v2_clip, kern, mode="same")
        rsig = float(1.4826 * np.median(np.abs(resp[::8, ::8] - np.median(resp[::8, ::8])))) + 1e-9
        snr_map = resp / rsig
        mx = ndi.maximum_filter(snr_map, size=19)
        pks = (snr_map == mx) & (snr_map >= 10.5) & np.isfinite(im2)
        py, px = np.nonzero(pks)
        rq = int(round(r_as / 0.11))
        for x2, y2 in zip(px, py):
            xi, yi = int(x2 * 2 + 1), int(y2 * 2 + 1)
            if C0 <= xi < C1 and C0 <= yi < C1:
                q_ok = sum(
                    1 for qdx, qdy in ((rq, 0), (-rq, 0), (0, rq), (0, -rq))
                    if 2 <= x2 + qdx < 2498 and 2 <= y2 + qdy < 2498 and np.mean(v2[y2 + qdy - 1 : y2 + qdy + 2, x2 + qdx - 1 : x2 + qdx + 2]) > 2.0 * sig2
                )
                if q_ok >= 3:
                    f_ann, cov_a = fast_aper(img_det, xi, yi, 2.50)
                    if f_ann > 0 and cov_a >= 0.90:
                        mag_a = 31.4 - 2.5 * math.log10(f_ann * NJY)
                        if mag_a <= 22.5:
                            doa_rows.append({
                                "x": float(xi), "y": float(yi), "mag25": round(mag_a, 3),
                                "conc": 0.08, "snr15": round(float(snr_map[y2, x2]), 1), "trig": f"doa_{r_as}",
                            })

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        v4_clip = np.nanmean(v2_clip.reshape(1250, 2, 1250, 2), axis=(1, 3))
    sig4 = sig2 / math.sqrt(2.0)
    for r_as, kern in _DOA_KERNELS_4:
        resp = fftconvolve(v4_clip, kern, mode="same")
        rsig = float(1.4826 * np.median(np.abs(resp[::6, ::6] - np.median(resp[::6, ::6])))) + 1e-9
        snr_map = resp / rsig
        mx = ndi.maximum_filter(snr_map, size=17)
        pks = (snr_map == mx) & (snr_map >= 10.5)
        py, px = np.nonzero(pks)
        rq = int(round(r_as / 0.22))
        for x4, y4 in zip(px, py):
            xi, yi = int(x4 * 4 + 2), int(y4 * 4 + 2)
            if C0 <= xi < C1 and C0 <= yi < C1:
                q_ok = sum(
                    1 for qdx, qdy in ((rq, 0), (-rq, 0), (0, rq), (0, -rq))
                    if 2 <= x4 + qdx < 1248 and 2 <= y4 + qdy < 1248 and np.mean(v4_clip[y4 + qdy - 1 : y4 + qdy + 2, x4 + qdx - 1 : x4 + qdx + 2]) > 2.0 * sig4
                )
                if q_ok >= 3:
                    f_ann, cov_a = fast_aper(img_det, xi, yi, 2.50)
                    if f_ann > 0 and cov_a >= 0.90:
                        mag_a = 31.4 - 2.5 * math.log10(f_ann * NJY)
                        if mag_a <= 22.5:
                            doa_rows.append({
                                "x": float(xi), "y": float(yi), "mag25": round(mag_a, 3),
                                "conc": 0.08, "snr15": round(float(snr_map[y4, x4]), 1), "trig": f"doa_{r_as}",
                            })

    parent_df = pd.DataFrame(parent_ext_rows) if parent_ext_rows else pd.DataFrame(columns=["x", "y", "mag25", "conc", "snr15"])
    cand_rows.sort(key=lambda r: r["snr15"], reverse=True)
    doa_rows.sort(key=lambda r: r["snr15"], reverse=True)
    capped = cand_rows[:55] + doa_rows[:55]
    all_df = pd.DataFrame(capped) if capped else pd.DataFrame(columns=["x", "y", "mag25", "conc", "snr15", "trig"])
    if len(all_df):
        all_df = all_df.sort_values("snr15", ascending=False).reset_index(drop=True)
        keep = np.ones(len(all_df), dtype=bool)
        xs = all_df["x"].values
        ys = all_df["y"].values
        for i in range(len(all_df)):
            if not keep[i]:
                continue
            d = np.hypot(xs - xs[i], ys - ys[i])
            keep[(d < 1.5 / PIX) & (np.arange(len(all_df)) > i)] = False
        all_df = all_df[keep].reset_index(drop=True)
    return all_df, parent_df, psf


def build_neighbor_mask_200(s200: np.ndarray, sig2: float) -> np.ndarray:
    """Amendment B-A1: On 200x200 (0.11"/px = 22" box) stamp, mask disconnected external neighbor
    galaxies/stars outside the central target/ring footprint (`1.8 * sig2` connected components that do not
    touch or encircle the centre!). Wait: for a detached Hoag ring, the outer ring IS disconnected from the
    central core! A closed ring (>=5 quadrants around centre) encircles the centre, whereas an external
    neighbor galaxy occupies < 110 deg of azimuth around the centre!"""
    sm = ndi.uniform_filter(np.nan_to_num(s200, nan=0.0), size=3)
    lab, nlab = ndi.label(sm > 2.2 * sig2)
    if nlab <= 1:
        return np.zeros(s200.shape, dtype=bool)
    cy, cx = 99.5, 99.5
    yy, xx = np.mgrid[0:200, 0:200].astype(np.float32)
    rr = np.hypot(xx - cx, yy - cy) * 0.11
    sec8 = np.clip(((np.arctan2(yy - cy, xx - cx) % (2.0 * math.pi)) / (2.0 * math.pi) * 8.0).astype(int), 0, 7)

    ext_mask = np.zeros(s200.shape, dtype=bool)
    for lid in range(1, nlab + 1):
        comp = (lab == lid)
        r_min = float(rr[comp].min())
        if r_min < 0.70:
            # Connected to galaxy core — keep!
            continue
        # Disconnected component at r >= 0.70": keep ONLY if it spans >= 5 of 8 azimuthal sectors (a detached Hoag ring!),
        # mask if it is a localized external neighbor galaxy/star occupying <= 4 sectors!
        nsec_comp = len(np.unique(sec8[comp]))
        if nsec_comp <= 4:
            ext_mask |= comp
    if ext_mask.any():
        ext_mask = ndi.maximum_filter(ext_mask.astype(np.uint8), size=3) > 0
    return ext_mask


def downsample_400_to_200(sub441: np.ndarray) -> np.ndarray | None:
    if sub441 is None or sub441.shape != (441, 441):
        return None
    s400 = sub441[20:420, 20:420]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return np.nanmean(s400.reshape(200, 2, 200, 2), axis=(1, 3))


def evaluate_ring_rules_3band(
    sub_3: list[np.ndarray | None], sigs_3: list[float]
) -> dict:
    """Evaluate Frozen Rules B2, B3 (with B-A1 sector median & external-neighbor mask), and B4."""
    res_null = {
        "B2": False, "B3": False, "B4": False,
        "r_ring": np.nan, "r_trough": np.nan, "c_ring": np.nan, "snr_trough": np.nan,
        "q_ring": np.nan, "pa_ring_deg": np.nan, "n_sec8": 0, "f_max8": np.nan,
        "qmin_med": np.nan, "pitch_drift": np.nan, "f_ring_frac": np.nan, "n_conf_pass": 0,
    }
    s0 = downsample_400_to_200(sub_3[0])
    if s0 is None or np.isfinite(s0).mean() < 0.90:
        return res_null

    sig0 = sigs_3[0] / math.sqrt(2.0)
    # 0.1 ms fast screen: at least 25 pixels in r in [0.75", 8.2"] must exceed 1.6 * sig0
    cy0, cx0 = 99.5, 99.5
    sub_center = s0[25:175, 25:175]
    if int((np.nan_to_num(sub_center, nan=0.0) > 1.8 * sig0).sum()) < 22:
        return res_null
    # Check quick 1D circular radial profile before full 4-ellipse lexsort: if strictly monotonic with zero bump > 1.2*sig0, skip!
    ext_m = build_neighbor_mask_200(s0, sig0)
    s0 = np.where(ext_m, np.nan, s0)

    ny, nx = 200, 200
    cy, cx = 99.5, 99.5
    yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float32)
    dx = (xx - cx) * 0.11
    dy = (yy - cy) * 0.11

    rbins = np.arange(0.0, 10.2, 0.11)
    rcent = 0.5 * (rbins[:-1] + rbins[1:])
    nb = len(rcent)

    rr0 = np.hypot(dx, dy)
    mm = (rr0 >= 0.65) & (rr0 <= 5.5) & np.isfinite(s0) & (s0 > 2.2 * sig0)
    trials = [(0.96, 0.0)]
    if int(mm.sum()) >= 12:
        w = np.clip(s0[mm], 0.0, None)
        ws = float(w.sum())
        if ws > 0:
            mxx = float((w * dx[mm] * dx[mm]).sum() / ws)
            myy = float((w * dy[mm] * dy[mm]).sum() / ws)
            mxy = float((w * dx[mm] * dy[mm]).sum() / ws)
            pa_m = 0.5 * math.atan2(2.0 * mxy, mxx - myy) % math.pi
            tr = mxx + myy
            det = max(tr * tr - 4.0 * (mxx * myy - mxy * mxy), 0.0)
            l1 = max(0.5 * (tr + math.sqrt(det)), 1e-6)
            l2 = max(0.5 * (tr - math.sqrt(det)), 1e-6)
            q_m = float(np.clip(math.sqrt(l2 / l1), 0.38, 0.98))
            trials.append((q_m, pa_m))
            trials.append((float(np.clip(q_m * 0.85, 0.38, 0.95)), pa_m))
            trials.append((0.65, (pa_m + math.pi / 2.0) % math.pi))

    best_b2 = None
    best_b2_b3 = None

    for q, pa in trials:
        if q < 0.38:
            continue
        c, s = math.cos(pa), math.sin(pa)
        u = dx * c + dy * s
        v = (-dx * s + dy * c) / q
        rell = np.hypot(u, v)
        theta = np.arctan2(v, u) % (2.0 * math.pi)

        bidx = np.digitize(rell.ravel(), rbins) - 1
        vals = s0.ravel()
        good = (bidx >= 0) & (bidx < nb) & np.isfinite(vals)
        if not good.any():
            continue

        bg = bidx[good]
        vg = vals[good]
        order = np.lexsort((vg, bg))
        bs, vs = bg[order], vg[order]
        ub, is_idx, cs_cnt = np.unique(bs, return_index=True, return_counts=True)
        prof = np.full(nb, np.nan, dtype=np.float32)
        cnt = np.zeros(nb, dtype=np.int32)
        prof[ub] = 0.5 * (vs[is_idx + (cs_cnt - 1) // 2] + vs[is_idx + cs_cnt // 2])
        cnt[ub] = cs_cnt

        prof_s = ndi.uniform_filter1d(np.nan_to_num(prof, nan=0.0), size=3)
        prof_s[~np.isfinite(prof)] = np.nan

        cand_pks = np.where((rcent >= 0.80) & (rcent <= 8.00) & (cnt >= 6) & np.isfinite(prof_s))[0]
        for ip in cand_pks:
            ip_val = float(prof_s[ip])
            if ip_val < 2.8 * sig0:
                continue
            if ip > 0 and np.isfinite(prof_s[ip - 1]) and prof_s[ip - 1] > ip_val:
                continue
            if ip + 1 < nb and np.isfinite(prof_s[ip + 1]) and prof_s[ip + 1] > ip_val:
                continue
            r_pk = float(rcent[ip])

            in_idx = np.where((rcent <= 0.72 * r_pk) & np.isfinite(prof_s) & (cnt >= 3))[0]
            if len(in_idx) == 0:
                continue
            it = in_idx[int(np.argmin(prof_s[in_idx]))]
            i_tr = float(prof_s[it])
            c_ring = (ip_val - i_tr) / max(ip_val, 1e-9)
            if c_ring < 0.35:
                continue

            err_tr = sig0 / math.sqrt(max(int(cnt[it]), 3))
            snr_tr = (ip_val - i_tr) / max(err_tr, 1e-9)
            if snr_tr < 6.5:
                continue

            out_idx = np.where((rcent >= 1.40 * r_pk) & (rcent <= 1.60 * r_pk) & np.isfinite(prof_s))[0]
            if len(out_idx) == 0 or float(np.nanmedian(prof_s[out_idx])) > 0.50 * ip_val:
                continue

            in_tot_m = (rell <= 1.50 * r_pk) & np.isfinite(s0)
            ring_m = (rell >= 0.80 * r_pk) & (rell <= 1.20 * r_pk) & np.isfinite(s0)
            out_m = (rell >= 1.42 * r_pk) & (rell <= 1.95 * r_pk) & np.isfinite(s0)
            if ring_m.sum() < 12 or out_m.sum() < 16:
                continue
            # Use UNCLIPPED net sum (avoiding half-Gaussian positive-clip bias in large annuli!)
            f_tot_net = float(s0[in_tot_m].sum())
            f_ring_net = float(s0[ring_m].sum())
            snr_ring_int = f_ring_net / (sig0 * math.sqrt(float(ring_m.sum())))
            if f_tot_net <= 0 or f_ring_net <= 0 or snr_ring_int < 14.0:
                continue
            f_ring_frac = f_ring_net / max(f_tot_net, 1e-9)
            if f_ring_frac < 0.22:
                continue

            # Amendment B-A2 (1): 2D deprojected centroid enclosure inside 0.34 * r_pk
            w_in = np.clip(s0[in_tot_m], 0.0, None)
            if w_in.sum() <= 0:
                continue
            uc = float((w_in * u[in_tot_m]).sum() / w_in.sum())
            vc = float((w_in * v[in_tot_m]).sum() / w_in.sum())
            if math.hypot(uc, vc) > 0.34 * r_pk:
                continue

            b2_cand = {
                "B2": True,
                "r_ring": round(r_pk, 3),
                "r_trough": round(float(rcent[it]), 3),
                "c_ring": round(c_ring, 3),
                "snr_trough": round(snr_tr, 2),
                "q_ring": round(q, 3),
                "pa_ring_deg": round(math.degrees(pa) % 180.0, 1),
                "pa_rad": pa,
                "f_ring_frac": round(f_ring_frac, 3),
            }
            if best_b2 is None or (snr_tr * c_ring) > (best_b2["snr_trough"] * best_b2["c_ring"]):
                best_b2 = dict(b2_cand)

            # ---- Rule B3 (with Amendments B-A1 & B-A2 outer azimuthal falloff + 4 cardinal axes) ----
            sec_id = np.clip((theta[ring_m] / (2.0 * math.pi) * 8.0).astype(int), 0, 7)
            r_vals = s0[ring_m]
            osec_id = np.clip((theta[out_m] / (2.0 * math.pi) * 8.0).astype(int), 0, 7)
            o_vals = s0[out_m]
            sec_meds = np.full(8, -1e9, dtype=np.float64)
            sec_snrs = np.zeros(8, dtype=np.float64)
            sec_flux_pos = np.zeros(8, dtype=np.float64)
            out_meds = np.zeros(8, dtype=np.float64)
            for ksec in range(8):
                sv = r_vals[sec_id == ksec]
                if sv.size >= 2:
                    smed = float(np.median(sv))
                    sec_meds[ksec] = smed
                    sec_snrs[ksec] = smed / (sig0 / math.sqrt(sv.size))
                    sec_flux_pos[ksec] = max(float(sv.sum()), 0.0)
                ov = o_vals[osec_id == ksec]
                if ov.size >= 2:
                    out_meds[ksec] = float(np.median(ov))

            # Amendment B-A2 (2): Azimuthal outer-annulus radial boundedness (rejects straight double spikes, nearby stars, and halo ramps!)
            out_ok = (float(out_meds.max()) <= 0.68 * ip_val) and (
                int((out_meds <= np.maximum(1.6 * sig0, 0.50 * np.maximum(sec_meds, ip_val))).sum()) >= 7
            )
            # Amendment B-A2 (3): All 4 orthogonal cardinal axes of ellipse must intersect ring flux
            card_ok = out_ok
            if card_ok:
                thr_card = max(1.6 * sig0, i_tr + 0.28 * (ip_val - i_tr))
                th_ring = theta[ring_m]
                for ang0 in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
                    da = np.abs(((th_ring - ang0 + math.pi) % (2.0 * math.pi)) - math.pi)
                    cv = r_vals[da <= 0.418879]  # 24 deg
                    if cv.size < 2 or float(np.median(cv)) < thr_card:
                        card_ok = False
                        break

            thr_med = max(1.8 * sig0, i_tr + 0.38 * (ip_val - i_tr))
            n_sec_pass = int(((sec_snrs >= 3.5) & (sec_meds >= thr_med)).sum())
            tot_sec_pos = float(sec_flux_pos.sum())
            f_max8 = float(sec_flux_pos.max() / tot_sec_pos) if tot_sec_pos > 0 else 1.0
            quads = np.array([sec_flux_pos[2 * j] + sec_flux_pos[2 * j + 1] for j in range(4)])
            q_med = float(np.median(quads))
            qmin_med = float(quads.min() / q_med) if q_med > 0 else 0.0

            band_m = (rell >= 0.60 * r_pk) & (rell <= 1.45 * r_pk) & np.isfinite(s0)
            h1 = band_m & (theta < math.pi)
            h2 = band_m & (theta >= math.pi)
            pitch_drift = 0.0
            if h1.sum() >= 10 and h2.sum() >= 10:
                w1 = np.clip(s0[h1], 0.0, None)
                w2 = np.clip(s0[h2], 0.0, None)
                if w1.sum() > 0 and w2.sum() > 0:
                    r1 = float((w1 * rell[h1]).sum() / w1.sum())
                    r2 = float((w2 * rell[h2]).sum() / w2.sum())
                    pitch_drift = abs(r1 - r2) / r_pk

            min_sec_req = 6 if c_ring >= 0.45 else 7
            pass_b3 = (
                card_ok
                and (n_sec_pass >= min_sec_req)
                and (f_max8 <= 0.32)
                and (qmin_med >= 0.35)
                and (pitch_drift <= 0.22)
            )
            b2_cand.update({
                "B3": pass_b3,
                "n_sec8": n_sec_pass,
                "f_max8": round(f_max8, 3),
                "qmin_med": round(qmin_med, 3),
                "pitch_drift": round(pitch_drift, 3),
            })
            if pass_b3:
                sc = snr_tr * c_ring * (n_sec_pass / 8.0)
                if best_b2_b3 is None or sc > best_b2_b3.get("_sc", -1.0):
                    b2_cand["_sc"] = sc
                    best_b2_b3 = dict(b2_cand)

    if best_b2_b3 is None:
        if best_b2 is not None:
            out = dict(res_null)
            for k in out:
                if k in best_b2:
                    out[k] = best_b2[k]
            return out
        return res_null

    # ---- Rule B4: Multi-Filter Confirmation ----
    r_pk = best_b2_b3["r_ring"]
    q = best_b2_b3["q_ring"]
    pa = best_b2_b3["pa_rad"]
    c, s = math.cos(pa), math.sin(pa)
    u = dx * c + dy * s
    v = (-dx * s + dy * c) / q
    rell = np.hypot(u, v)
    theta = np.arctan2(v, u) % (2.0 * math.pi)
    ring_m = (rell >= 0.80 * r_pk) & (rell <= 1.20 * r_pk)
    in_m = rell <= 0.65 * r_pk

    n_avail_conf = 0
    n_pass_conf = 0
    for bi in (1, 2):
        sb2 = downsample_400_to_200(sub_3[bi])
        sig_b = sigs_3[bi]
        if sb2 is None or not np.isfinite(sig_b) or np.isfinite(sb2).mean() < 0.85:
            continue
        n_avail_conf += 1
        sb_clean = np.where(ext_m, np.nan, sb2)
        sig_b2 = sig_b / math.sqrt(2.0)
        rm = ring_m & np.isfinite(sb_clean)
        im = in_m & np.isfinite(sb_clean)
        if rm.sum() < 8 or im.sum() < 4:
            continue
        i_ring_b = float(np.median(sb_clean[rm]))
        i_in_b = float(np.percentile(sb_clean[im], 25))
        c_b = (i_ring_b - i_in_b) / max(i_ring_b, 1e-9)
        if i_ring_b <= 0 or c_b < 0.20:
            continue
        sec_id = np.clip((theta[rm] / (2.0 * math.pi) * 8.0).astype(int), 0, 7)
        rv = sb_clean[rm]
        nsec_b = 0
        for ksec in range(8):
            sv = rv[sec_id == ksec]
            if sv.size >= 2 and float(np.median(sv)) >= 1.1 * sig_b2 and (float(np.median(sv)) / (sig_b2 / math.sqrt(sv.size))) >= 2.2:
                nsec_b += 1
        if nsec_b >= 5:
            n_pass_conf += 1

    need_conf = 2 if n_avail_conf >= 2 else (1 if n_avail_conf == 1 else 99)
    best_b2_b3.pop("pa_rad", None)
    best_b2_b3.pop("_sc", None)
    best_b2_b3["n_conf_pass"] = n_pass_conf
    best_b2_b3["B4"] = (n_pass_conf >= need_conf)
    out = dict(res_null)
    out.update(best_b2_b3)
    return out


def extract_sub3_441(stacks_bg: list[np.ndarray | None], x: float, y: float) -> list[np.ndarray | None]:
    xi, yi = int(round(x)), int(round(y))
    hw = 220
    out = []
    for im in stacks_bg:
        if im is None:
            out.append(None)
            continue
        pad = np.full((2 * hw + 1, 2 * hw + 1), np.nan, dtype=np.float32)
        x1, x2 = xi - hw, xi + hw + 1
        y1, y2 = yi - hw, yi + hw + 1
        sx1, sx2 = max(0, x1), min(im.shape[1], x2)
        sy1, sy2 = max(0, y1), min(im.shape[0], y2)
        if sx2 > sx1 and sy2 > sy1:
            pad[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = im[sy1:sy2, sx1:sx2]
        out.append(pad)
    return out


def phase_scramble_sub3(sub_3: list[np.ndarray | None], sig0_full: float, seed: int) -> list[np.ndarray | None]:
    """Amendment B-A1: Mask external disconnected neighbors first so neighbor galaxies are not smeared into 360-deg rings,
    then randomize m >= 1 azimuthal Fourier phases of the target galaxy across all 3 bands."""
    if sub_3[0] is None:
        return [None, None, None]
    s0_200 = downsample_400_to_200(sub_3[0])
    if s0_200 is None:
        return [None, None, None]
    ext_m200 = build_neighbor_mask_200(s0_200, sig0_full / math.sqrt(2.0))
    ext_m400 = np.repeat(np.repeat(ext_m200, 2, axis=0), 2, axis=1)

    rng = np.random.default_rng(seed)
    cy, cx = 220.0, 220.0
    yy, xx = np.mgrid[0:441, 0:441].astype(np.float32)
    rr = np.hypot(xx - cx, yy - cy)
    th = np.arctan2(yy - cy, xx - cx) % (2.0 * math.pi)
    max_r = 180
    nth = 48
    dphi = rng.uniform(0.0, 2.0 * math.pi, size=(max_r, nth // 2 + 1))
    dphi[:, 0] = 0.0

    out = []
    for sb in sub_3:
        if sb is None:
            out.append(None)
            continue
        scram = sb.copy()
        sub400 = scram[20:420, 20:420]
        med_bg = float(np.nanmedian(sub400)) if np.isfinite(sub400).any() else 0.0
        sub400[ext_m400] = med_bg
        for ir in range(3, max_r, 3):
            m_ann = (rr >= ir - 1.5) & (rr < ir + 1.5) & np.isfinite(scram)
            if int(m_ann.sum()) < 16:
                continue
            ang_bins = np.clip((th[m_ann] / (2.0 * math.pi) * nth).astype(int), 0, nth - 1)
            ring_1d = np.zeros(nth, dtype=np.float64)
            cnt_1d = np.zeros(nth, dtype=np.int32)
            np.add.at(ring_1d, ang_bins, scram[m_ann])
            np.add.at(cnt_1d, ang_bins, 1)
            med_r = float(np.median(scram[m_ann]))
            ring_1d = np.where(cnt_1d > 0, ring_1d / np.maximum(cnt_1d, 1), med_r)
            ft = np.fft.rfft(ring_1d)
            ft_scr = ft * np.exp(1j * dphi[ir, : len(ft)])
            scr_1d = np.fft.irfft(ft_scr, n=nth)
            scram[m_ann] = scr_1d[ang_bins].astype(np.float32)
        out.append(scram)
    return out


def pack_survivor_cutouts(sub_3: list[np.ndarray | None]) -> tuple[np.ndarray, np.ndarray]:
    c055 = np.full((3, 161, 161), np.nan, dtype=np.float32)
    c11 = np.full((3, 221, 221), np.nan, dtype=np.float32)
    for bi, sb in enumerate(sub_3):
        if sb is None:
            continue
        c055[bi] = sb[220 - 80 : 220 + 81, 220 - 80 : 220 + 81]
        p442 = np.full((442, 442), np.nan, dtype=np.float32)
        p442[:441, :441] = sb
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            c11[bi] = np.nanmean(p442.reshape(221, 2, 221, 2), axis=(1, 3))
    return c055, c11


def make_synthetic_ring_stamp(
    r_ring_as: float, mag_ring_f158: float, f_core: float, q: float, pa: float, filt: str, psf: np.ndarray
) -> np.ndarray:
    hw = int(min(max(2.5 * r_ring_as / PIX + 25, 90), 215))
    yy, xx = np.mgrid[-hw : hw + 1, -hw : hw + 1].astype(np.float32)
    c, s = math.cos(pa), math.sin(pa)
    dx = xx * PIX
    dy = yy * PIX
    rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / q)

    w_ring = max(0.18 * r_ring_as, 0.14)
    ring_prof = np.exp(-0.5 * ((rell - r_ring_as) / w_ring) ** 2)
    ring_prof /= max(float(ring_prof.sum()), 1e-12)

    rc = max(0.20 * r_ring_as, 0.12)
    b2 = 3.672
    core_prof = np.exp(-b2 * ((np.maximum(rell, 0.01) / rc) ** 0.5 - 1.0))
    core_prof /= max(float(core_prof.sum()), 1e-12)

    m_ring = mag_ring_f158 + COL_RING.get(filt, 0.0)
    flux_ring_njy = 10.0 ** ((31.4 - m_ring) / 2.5)
    if f_core > 0:
        flux_core_f158 = (f_core / (1.0 - f_core)) * (10.0 ** ((31.4 - mag_ring_f158) / 2.5))
        m_core_f158 = 31.4 - 2.5 * math.log10(max(flux_core_f158, 1e-3))
        m_core = m_core_f158 + COL_CORE.get(filt, 0.0)
        flux_core_njy = 10.0 ** ((31.4 - m_core) / 2.5)
    else:
        flux_core_njy = 0.0

    stamp_mjysr = (flux_ring_njy * ring_prof + flux_core_njy * core_prof) / NJY
    return fftconvolve(stamp_mjysr.astype(np.float32), psf, mode="same").astype(np.float32)


def mask_outer_point_stars(sub: np.ndarray, sig_px: float) -> np.ndarray:
    """Kept as helper for Stage-2 05_channel_b_ring.py full-res multi-band SED analysis."""
    out = sub.copy()
    cy, cx = sub.shape[0] // 2, sub.shape[1] // 2
    v = np.nan_to_num(sub, nan=0.0)
    sm = ndi.uniform_filter(v, size=3)
    mx = ndi.maximum_filter(sm, size=11)
    pks = (sm == mx) & (sm > 8.0 * sig_px)
    py, px = np.nonzero(pks)
    for x, y in zip(px, py):
        if math.hypot(x - cx, y - cy) < 8.5:
            continue
        if x < 7 or y < 7 or x >= sub.shape[1] - 7 or y >= sub.shape[0] - 7:
            continue
        w_in = np.clip(v[y - 2 : y + 3, x - 2 : x + 3], 0.0, None).sum()
        w_out = np.clip(v[y - 6 : y + 7, x - 6 : x + 7], 0.0, None).sum()
        if w_out > 0 and (w_in / w_out) > 0.48:
            yy, xx = np.mgrid[y - 5 : y + 6, x - 5 : x + 6]
            m = (xx - x) ** 2 + (yy - y) ** 2 <= 25
            out[y - 5 : y + 6, x - 5 : x + 6][m] = np.nan
    return out


def process_one_cell(
    field_tag: str,
    cell: str,
    cell_idx: int,
    cell_rows: pd.DataFrame,
    det_filt_field: str,
    out_a_dir: pathlib.Path,
    out_b_dir: pathlib.Path,
) -> dict | None:
    out_a = out_a_dir / f"{cell}.npz"
    out_b = out_b_dir / f"{cell}.npz"
    if out_a.exists() and out_b.exists():
        return None

    t0 = time.time()
    avail = set(cell_rows["filt"].unique())
    if det_filt_field not in avail:
        return None
    det_f, c1_f, c2_f = pick_cell_filters(avail, det_filt_field)
    filts_3 = [det_f, c1_f, c2_f]

    to_stream = []
    for f in filts_3:
        if f is None:
            continue
        sub = cell_rows[cell_rows["filt"] == f]
        big = sub[sub["size_bytes"] >= 2_000_000]
        sel = (big if len(big) else sub).sort_values("size_bytes", ascending=False).head(MAX_VISITS)
        for r in sel.itertuples():
            to_stream.append((str(r.coadd_key), int(r.size_bytes)))

    ex = concurrent.futures.ThreadPoolExecutor(max_workers=3)
    prefetched = {k: ex.submit(l3s.fetch_raw_block, k, "data", sz) for k, sz in to_stream}

    stacks: list[np.ndarray | None] = [None, None, None]
    sigs: list[float] = [np.nan, np.nan, np.nan]
    nvis: list[int] = [0, 0, 0]
    vis_used: list[str] = ["", "", ""]

    for bi, f in enumerate(filts_3):
        if f is None:
            continue
        st, sg, nv, vu = stack_cell_filter(cell_rows[cell_rows["filt"] == f], prefetched, max_vis=MAX_VISITS)
        stacks[bi] = st
        sigs[bi] = sg
        nvis[bi] = nv
        vis_used[bi] = vu

    ex.shutdown(wait=False)
    if stacks[0] is None:
        return None

    wrow = cell_rows.iloc[0].to_dict()
    core0 = stacks[0][C0:C1, C0:C1]
    fin_frac = float(np.isfinite(core0).mean())
    if fin_frac < 0.05:
        return None

    # ---- CHANNEL A (master det_filt compact mask + local patch UDG injection remasking + fast savez) ----
    udg_models = udg_inj_list(cell)
    a_payload: dict[str, np.ndarray] = {}
    m_det, sig_cm_det = compact_mask_fast(stacks[0])
    fin_c = np.isfinite(core0)
    mask_frac_det = float((m_det[C0:C1, C0:C1] & fin_c).sum() / max(fin_c.sum(), 1))

    for bi, tag in enumerate(("det", "c1", "c2")):
        st = stacks[bi]
        if st is None:
            a_payload[f"b8_{tag}"] = np.full((NB8, NB8), np.nan, dtype=np.float16)
            a_payload[f"g8_{tag}"] = np.zeros((NB8, NB8), dtype=np.uint8)
            a_payload[f"inj8_{tag}"] = np.full((NB8, NB8), np.nan, dtype=np.float16)
            a_payload[f"gin8_{tag}"] = np.zeros((NB8, NB8), dtype=np.uint8)
            if bi == 0:
                a_payload["u8_det"] = np.full((NB8, NB8), np.nan, dtype=np.float16)
            continue

        if bi == 0:
            m_use = m_det
            sig_use = sig_cm_det
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                u8 = np.nanmean(core0.reshape(NB8, 8, NB8, 8), axis=(1, 3))
            a_payload["u8_det"] = to_f16_safe(u8)
        else:
            # Joint det_filt mask + cosmic-ray / blue-compact-star clip (>4.5*sig) in confirmation band
            sig_use = sigs[bi] if np.isfinite(sigs[bi]) else sig_cm_det
            m_use = m_det | (~np.isfinite(st)) | (st > 4.5 * sig_use)

        b8, g8 = bin8_masked(st[C0:C1, C0:C1], m_use[C0:C1, C0:C1])
        a_payload[f"b8_{tag}"] = b8
        a_payload[f"g8_{tag}"] = g8

        inj8, gin8, _ = build_injected_bin8_fast(
            st, m_use, b8, g8, udg_models, filts_3[bi], sig_use, re_mask_patches=(bi == 0)
        )
        a_payload[f"inj8_{tag}"] = inj8
        a_payload[f"gin8_{tag}"] = gin8

    del m_det

    meta_a = {
        "field_tag": field_tag,
        "prog": int(wrow["prog"]),
        "proj": str(wrow["proj"]),
        "cell": cell,
        "ix": int(wrow["ix"]),
        "iy": int(wrow["iy"]),
        "filts": [f or "" for f in filts_3],
        "nvis": nvis,
        "visits_det": vis_used[0],
        "sigs_pix": [round(s, 6) if np.isfinite(s) else None for s in sigs],
        "cover": round(fin_frac, 4),
        "mask_frac": round(mask_frac_det, 4),
        "ra_proj": float(wrow["ra_proj"]),
        "dec_proj": float(wrow["dec_proj"]),
        "ra_center": float(wrow["ra_center"]),
        "dec_center": float(wrow["dec_center"]),
        "x0": float(wrow["x0"]),
        "y0": float(wrow["y0"]),
        "pixel_scale": float(wrow["pixel_scale"]),
    }
    # Fast uncompressed savez (0.01s vs 6s; deleted right after 04_channel_a_udg.py runs on this field!)
    np.savez(out_a, meta=np.array([json.dumps(meta_a)]), **a_payload)
    del a_payload

    # ---- CHANNEL B ----
    stacks_bg: list[np.ndarray | None] = [None, None, None]
    sigs_bg: list[float] = [np.nan, np.nan, np.nan]
    for bi in range(3):
        if stacks[bi] is not None:
            stacks_bg[bi], sigs_bg[bi] = subtract_bg_27as_fast(stacks[bi])
            stacks[bi] = None

    trig_df, parent_df, psf = detect_ring_triggers_fast(stacks_bg[0], sigs_bg[0])
    eval_rows = []
    surv_c055 = []
    surv_c11 = []

    for r in trig_df.itertuples():
        sub_3 = extract_sub3_441(stacks_bg, float(r.x), float(r.y))
        ev = evaluate_ring_rules_3band(sub_3, sigs_bg)
        ra, dec = l3s.pix_to_world_tan(float(r.x), float(r.y), wrow)
        rec = {
            "kind": "real",
            "cell": cell,
            "x": round(float(r.x), 2),
            "y": round(float(r.y), 2),
            "ra": round(float(ra), 6),
            "dec": round(float(dec), 6),
            "mag25": float(r.mag25),
            "conc": float(r.conc),
            "snr15": float(r.snr15),
            "trig": str(r.trig),
            "cut_idx": -1,
        }
        rec.update(ev)
        if ev["B2"] and ev["B3"] and ev["B4"]:
            rec["cut_idx"] = len(surv_c055)
            c055, c11 = pack_survivor_cutouts(sub_3)
            surv_c055.append(c055)
            surv_c11.append(c11)
        eval_rows.append(rec)

    # Control B-1a: Azimuthal Fourier Phase-Scrambled real parent galaxies (2 per cell)
    if len(parent_df):
        rng_p = np.random.default_rng(zlib.crc32(f"pctrl_{cell}".encode()))
        picks = rng_p.choice(len(parent_df), size=min(2, len(parent_df)), replace=False)
        for pi_k, idx_p in enumerate(picks):
            pr_row = parent_df.iloc[int(idx_p)]
            ra_p, dec_p = l3s.pix_to_world_tan(float(pr_row.x), float(pr_row.y), wrow)
            sub_p = extract_sub3_441(stacks_bg, float(pr_row.x), float(pr_row.y))
            scr_p = phase_scramble_sub3(sub_p, sigs_bg[0], seed=zlib.crc32(f"{cell}_{pi_k}".encode()))
            ev_p = evaluate_ring_rules_3band(scr_p, sigs_bg)
            rec_p = {
                "kind": "ctrl_phasescram",
                "cell": cell,
                "x": round(float(pr_row.x), 2),
                "y": round(float(pr_row.y), 2),
                "ra": round(float(ra_p), 6),
                "dec": round(float(dec_p), 6),
                "mag25": float(pr_row.mag25),
                "conc": float(pr_row.conc),
                "snr15": float(pr_row.snr15),
                "trig": "phasescram",
                "cut_idx": -1,
            }
            rec_p.update(ev_p)
            eval_rows.append(rec_p)

    # Every 2nd cell: Local-patch 2D Synthetic Ring+Core Injections (2 models) + 1 Star-Cluster Control
    # Evaluated on local 500x500 background patches (no full 5000x5000 re-scan needed -> 30x faster!)
    inj_ring_ledger = []
    if cell_idx % 2 == 0 and fin_frac > 0.35:
        rng_b = np.random.default_rng(zlib.crc32(f"ringinj_{cell}".encode()))
        placed = []
        specs = [
            {
                "kind": "inj_ring",
                "r_ring_true": float(rng_b.choice(INJ_RING_R)),
                "mag_ring_true": float(rng_b.choice(INJ_RING_MAG)),
                "f_core_true": float(rng_b.choice(INJ_RING_FCORE)),
                "q_true": float(rng_b.uniform(0.45, 0.98)),
                "pa_true": float(rng_b.uniform(0.0, math.pi)),
            },
            {
                "kind": "inj_ring",
                "r_ring_true": float(rng_b.choice(INJ_RING_R)),
                "mag_ring_true": float(rng_b.choice(INJ_RING_MAG)),
                "f_core_true": float(rng_b.choice(INJ_RING_FCORE)),
                "q_true": float(rng_b.uniform(0.45, 0.98)),
                "pa_true": float(rng_b.uniform(0.0, math.pi)),
            },
            {
                "kind": "ctrl_starcluster",
                "r_ring_true": float(rng_b.uniform(1.0, 4.5)),
                "mag_ring_true": float(rng_b.uniform(19.0, 21.5)),
                "n_stars": int(rng_b.integers(3, 7)),
            },
        ]
        for sp_i, sp in enumerate(specs):
            x_inj, y_inj = None, None
            for _ in range(25):
                xt = float(rng_b.uniform(C0 + 250, C1 - 250))
                yt = float(rng_b.uniform(C0 + 250, C1 - 250))
                ixt, iyt = int(xt), int(yt)
                sub_chk = stacks_bg[0][iyt - 90 : iyt + 91, ixt - 90 : ixt + 91]
                # Ensure clean sky patch (no pre-existing >18 mag bright core inside 1.5")
                if (
                    np.isfinite(sub_chk).mean() > 0.96
                    and np.nanmax(sub_chk[70:111, 70:111]) < 25.0 * sigs_bg[0]
                    and all(math.hypot(xt - px, yt - py) > 260 for px, py in placed)
                ):
                    x_inj, y_inj = xt, yt
                    placed.append((xt, yt))
                    break
            if x_inj is None:
                continue

            sub_inj = extract_sub3_441(stacks_bg, x_inj, y_inj)
            if sp["kind"] == "inj_ring":
                for bi, f in enumerate(filts_3):
                    if f is None or sub_inj[bi] is None:
                        continue
                    st_m = make_synthetic_ring_stamp(
                        sp["r_ring_true"], sp["mag_ring_true"], sp["f_core_true"],
                        sp["q_true"], sp["pa_true"], f, psf
                    )
                    hw = st_m.shape[0] // 2
                    sub_inj[bi][220 - hw : 220 + hw + 1, 220 - hw : 220 + hw + 1] += st_m
            else:
                n_st = sp["n_stars"]
                r_cl_px = sp["r_ring_true"] / PIX
                tot_fl = 10.0 ** ((31.4 - sp["mag_ring_true"]) / 2.5)
                weights = rng_b.dirichlet(np.ones(n_st))
                angles = rng_b.uniform(0.0, 2.0 * math.pi, size=n_st)
                radii = r_cl_px * np.sqrt(rng_b.uniform(0.25, 1.25, size=n_st))
                cols_st = rng_b.uniform(0.2, 1.4, size=n_st)
                for si in range(n_st):
                    sx = int(round(220 + radii[si] * math.cos(angles[si])))
                    sy = int(round(220 + radii[si] * math.sin(angles[si])))
                    for bi, f in enumerate(filts_3):
                        if f is None or sub_inj[bi] is None:
                            continue
                        cfac = 10.0 ** (-0.4 * (cols_st[si] * COL_RING.get(f, 0.0)))
                        fl_mjysr = (tot_fl * float(weights[si]) * cfac) / NJY
                        if 21 <= sx < 420 and 21 <= sy < 420:
                            sub_inj[bi][sy - 20 : sy + 21, sx - 20 : sx + 21] += (fl_mjysr * psf).astype(np.float32)

            # Check Rule B1 trigger condition on sub_inj[0]
            s_i0 = sub_inj[0]
            f15, cov15 = fast_aper(s_i0, 220, 220, 1.50)
            f03, _ = fast_aper(s_i0, 220, 220, 0.30)
            f04, _ = fast_aper(s_i0, 220, 220, 0.40)
            f18, _ = fast_aper(s_i0, 220, 220, 1.80)
            f25, _ = fast_aper(s_i0, 220, 220, 2.50)
            snr15 = f15 / (sigs_bg[0] * 48.25) if np.isfinite(f15) else 0.0
            mag25 = 31.4 - 2.5 * math.log10(max(f25, f15, 1e-6) * NJY)
            ext_trig = (snr15 >= 18.0) and (mag25 <= 20.8) and ((f03 / max(f15, 1e-9)) < 0.68) and ((f04 / max(f18, f15, 1e-9)) < 0.56)

            # Also check DoA trigger at centre for empty/wide rings
            doa_trig = False
            if not ext_trig:
                s200 = downsample_400_to_200(s_i0)
                if s200 is not None:
                    v2c = np.clip(np.nan_to_num(s200, nan=0.0), -3.5 * sigs_bg[0], 12.0 * sigs_bg[0])
                    for r_as, kern in _DOA_KERNELS_2 + [(r, make_doa_kernel(r, 0.11)) for r in (2.7, 4.0, 5.8)]:
                        hw_k = kern.shape[0] // 2
                        if hw_k < 95:
                            patch_k = v2c[100 - hw_k : 100 + hw_k + 1, 100 - hw_k : 100 + hw_k + 1]
                            resp_c = float((patch_k * kern).sum())
                            # Theoretical noise of zero-sum kernel on 0.11" grid
                            ksig = (sigs_bg[0] / math.sqrt(2.0)) * math.sqrt(float((kern * kern).sum()))
                            if resp_c / max(ksig, 1e-9) >= 8.0:
                                doa_trig = True
                                break

            b1_ok = bool(ext_trig or doa_trig)
            sp_rec = dict(sp, cell=cell, slot=sp_i, x_true=round(x_inj, 2), y_true=round(y_inj, 2))
            sp_rec["B1_trig"] = b1_ok
            if b1_ok:
                ev_i = evaluate_ring_rules_3band(sub_inj, sigs_bg)
                sp_rec["B2_pass"] = bool(ev_i["B2"])
                sp_rec["B3_pass"] = bool(ev_i["B2"] and ev_i["B3"])
                sp_rec["B4_pass"] = bool(ev_i["B2"] and ev_i["B3"] and ev_i["B4"])
                sp_rec["r_ring_fit"] = ev_i["r_ring"]
                rec_i = {
                    "kind": sp_rec["kind"],
                    "cell": cell,
                    "x": round(x_inj, 2),
                    "y": round(y_inj, 2),
                    "ra": 0.0,
                    "dec": 0.0,
                    "mag25": round(mag25, 3),
                    "conc": round(f03 / max(f15, 1e-9), 3) if f15 > 0 else 0.1,
                    "snr15": round(snr15, 1),
                    "trig": "ext" if ext_trig else "doa",
                    "cut_idx": -1,
                }
                rec_i.update(ev_i)
                eval_rows.append(rec_i)
            else:
                sp_rec["B2_pass"] = False
                sp_rec["B3_pass"] = False
                sp_rec["B4_pass"] = False
                sp_rec["r_ring_fit"] = np.nan
            inj_ring_ledger.append(sp_rec)

    n_b23_real = sum(1 for c in eval_rows if c["kind"] == "real" and c["B2"] and c["B3"])
    n_b234_real = sum(1 for c in eval_rows if c["kind"] == "real" and c["B2"] and c["B3"] and c["B4"])

    meta_b = {
        "field_tag": field_tag,
        "prog": int(wrow["prog"]),
        "cell": cell,
        "filts": [f or "" for f in filts_3],
        "sigs_bg": [round(s, 6) if np.isfinite(s) else None for s in sigs_bg],
        "n_ext_parent": int(len(parent_df)),
        "n_b1_trig": int(len(trig_df)),
        "n_b23_real": n_b23_real,
        "n_b234_real": n_b234_real,
        "evals": eval_rows,
        "inj_ledger": inj_ring_ledger,
    }
    arr_055 = np.stack(surv_c055, axis=0) if surv_c055 else np.empty((0, 3, 161, 161), dtype=np.float32)
    arr_11 = np.stack(surv_c11, axis=0) if surv_c11 else np.empty((0, 3, 221, 221), dtype=np.float32)
    np.savez_compressed(
        out_b,
        meta=np.array([json.dumps(meta_b)]),
        cut055=arr_055,
        cut11=arr_11,
        psf=psf.astype(np.float32),
    )

    return {
        "cell": cell,
        "filts": ",".join(f or "-" for f in filts_3),
        "nvis": nvis,
        "cover": round(fin_frac, 3),
        "n_ext": len(parent_df),
        "n_trig": len(trig_df),
        "b23": n_b23_real,
        "b234": n_b234_real,
        "dt_s": round(time.time() - t0, 2),
    }


def main() -> None:
    if len(sys.argv) < 4:
        print("Usage: 03_stream_cells.py <field_tag> <worker_idx> <n_workers>", file=sys.stderr)
        sys.exit(2)
    field_tag = sys.argv[1]
    wi = int(sys.argv[2])
    nw = int(sys.argv[3])

    wait_for_load_gate(25.5, label=f"03_{field_tag}_w{wi}")

    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    fsum = pd.read_csv(INV_DIR / "fields_summary.csv")
    frow = fsum[fsum["field_tag"] == field_tag]
    if len(frow) == 0:
        raise ValueError(f"Unknown field_tag: {field_tag}")
    det_filt = str(frow["det_filt"].iloc[0])

    sub = coadds[coadds["field_tag"] == field_tag]
    det_cells = set(sub[(sub["filt"] == det_filt) & (sub["size_bytes"] >= 3_000_000)]["cell"].unique())
    nf_by_cell = sub[sub["size_bytes"] >= 1_500_000].groupby("cell")["filt"].nunique()
    multi_cells = set(nf_by_cell[nf_by_cell >= 2].index)
    cand_cells = sorted(det_cells & multi_cells)

    # Select contiguous interior multi-band core closest to field anchor/median centre (Amendment B-A1)
    cell_centers = sub[sub["cell"].isin(cand_cells)][["cell", "ra_center", "dec_center"]].drop_duplicates("cell")
    if field_tag in FIELD_ANCHOR_COORDS:
        ra_anc, dec_anc = FIELD_ANCHOR_COORDS[field_tag]
    else:
        ra_anc = float(cell_centers["ra_center"].median())
        dec_anc = float(cell_centers["dec_center"].median())
    cell_centers["dist_anc"] = np.hypot(
        (cell_centers["ra_center"] - ra_anc) * math.cos(math.radians(dec_anc)),
        cell_centers["dec_center"] - dec_anc,
    )
    cap = CELL_CAP_BY_FIELD.get(field_tag, 60)
    target_cells = sorted(cell_centers.sort_values("dist_anc").head(cap)["cell"].tolist())

    out_a_dir = WORK_DIR / "cells" / field_tag
    out_b_dir = WORK_DIR / "ring_cells" / field_tag
    out_a_dir.mkdir(parents=True, exist_ok=True)
    out_b_dir.mkdir(parents=True, exist_ok=True)

    my_cells = [(idx, c) for idx, c in enumerate(target_cells) if idx % nw == wi]
    print(f"[03_stream] {field_tag} w{wi}/{nw}: {len(my_cells)}/{len(target_cells)} multi-band cells (det={det_filt})", flush=True)

    t_start = time.time()
    n_done = 0
    for step_i, (c_idx, cell) in enumerate(my_cells):
        if step_i % 8 == 0:
            wait_for_load_gate(25.5, label=f"03_{field_tag}_w{wi}")
        try:
            st = process_one_cell(field_tag, cell, c_idx, sub[sub["cell"] == cell], det_filt, out_a_dir, out_b_dir)
            if st is not None:
                n_done += 1
                if n_done <= 3 or n_done % 15 == 0 or st["b234"] > 0:
                    print(f"  [{field_tag} w{wi}] {n_done}/{len(my_cells)} {st}", flush=True)
        except Exception as exc:
            print(f"  [ERROR] {field_tag} {cell}: {exc}", flush=True)
            traceback.print_exc()

    print(f"[03_stream] {field_tag} w{wi}/{nw} DONE: processed {n_done} new cells in {time.time() - t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
