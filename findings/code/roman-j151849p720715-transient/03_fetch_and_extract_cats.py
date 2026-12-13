#!/usr/bin/env python3
"""Step 03: Fetch compact per-exposure L4 catalogs for untouched programs
(1013, 1016, and high-latitude extragalactic 1028 exposures) AND extract
direct L2 in-focus (IM_135_8) per-exposure source catalogs for September 2026
Pre-1084 Early PFAC programs (1035 and 1031) via streaming HTTP Range reads
(zero temporary _cal.asdf files retained on disk).

Modes:
  --mode l4 : Fetch 1013 (3 exps), 1016 (3 exps), and 1028 high-lat (43 exps)
  --mode l2 : Extract L2 IM_135_8 point/compact catalogs for 1035 (8 Sept exps)
              and 1031 (3 Sept exps), and cross-calibrate against 1084 L4 stars.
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

import argparse
import collections
import csv
import io
import json
import pathlib
import re
import struct
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor

import asdf
import lz4.block
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests
import yaml
from scipy.ndimage import gaussian_filter, maximum_filter, zoom
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import GENERIC_UA, KEYS_TSV, ROMAN_BUCKET_URL, wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
CAT_ROOT = WORK_DIR / "cat"
CAT_ROOT.mkdir(parents=True, exist_ok=True)

F64_COLS = ["ra", "dec", "ra_psf", "dec_psf"]
F32_COLS = [
    "x_psf", "y_psf", "segment_area", "fwhm", "nn_distance", "sharpness",
    "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
    "aper08_flux", "aper08_flux_err", "psf_flux", "psf_flux_err", "kron_flux",
]
OTHER_COLS = ["is_extended", "warning_flags", "image_flags", "psf_flags"]
ALL_L4_COLS = F64_COLS + F32_COLS + OTHER_COLS


def select_1028_highlat_exposures() -> list[str]:
    """Select all untouched high-latitude extragalactic imaging exposures of 1028:
      - F1A_229p72: all 3 Dec-04 F146 exps + 12 evenly spaced Oct-20/21 F129 exps
        across the full 14.1-hr 0.57 deg roll drift (out of 72 consecutive exps)
      - F1B_NEP_268p65: all 12 Nov-28/29 F146 exps
      - F1C_PFAC_1028: all 16 Oct-05..Nov-05 F146/F129 exps
    """
    v = pd.read_csv(WORK_DIR / "inventory" / "target_visit_headers.csv")
    s = v[(v["prog"] == 1028) & (v["dec_ref"] > 50.0) & (v["exposure_type"] == "WFI_IMAGE")].copy()
    s = s.drop_duplicates(subset=["exp"]).sort_values("mjd_mid").reset_index(drop=True)

    f1a_f129 = s[(s["ra_ref"].between(220, 240)) & (s["filt"].str.lower() == "f129")].sort_values("mjd_mid")
    idx12 = np.linspace(0, len(f1a_f129) - 1, 12).round().astype(int)
    chosen_f1a_f129 = f1a_f129.iloc[idx12]["exp"].tolist()

    others = s[~((s["ra_ref"].between(220, 240)) & (s["filt"].str.lower() == "f129"))]["exp"].tolist()
    chosen = sorted(set(chosen_f1a_f129 + others))
    (WORK_DIR / "inventory" / "selected_1028_highlat_exps.json").write_text(
        json.dumps({"n_selected": len(chosen), "exposures": chosen}, indent=2),
        encoding="utf-8",
    )
    return chosen


def fetch_bytes(session: requests.Session, key: str, retries: int = 5) -> bytes:
    url = ROMAN_BUCKET_URL + key.lstrip("/")
    last_err = None
    for a in range(1, retries + 1):
        try:
            r = session.get(url, timeout=180)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last_err = exc
            time.sleep(1.5 * a)
    raise RuntimeError(f"Failed GET {url}: {last_err}")


def fetch_l4_program(prog: str, allowed_exps: set[str] | None = None, sn_floor: float = 3.0) -> None:
    out_dir = CAT_ROOT / prog
    out_dir.mkdir(parents=True, exist_ok=True)

    groups: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    prefix = f"roman/public/{prog}/L4/r0{prog}"
    re_cat = re.compile(r"/(r\d{19}_\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet$")
    with open(KEYS_TSV, "r", encoding="utf-8") as fh:
        for ln in fh:
            if not ln.startswith(prefix):
                continue
            k = ln.split("\t", 1)[0]
            m = re_cat.search(k)
            if not m:
                continue
            exp, det_s, filt = m.groups()
            if allowed_exps is not None and exp not in allowed_exps:
                continue
            groups[(exp, filt)].append(k)

    print(f"[L4:{prog}] {len(groups)} exposures ({sum(len(v) for v in groups.values())} detector parquets)", flush=True)
    sess = requests.Session()
    sess.headers.update({"User-Agent": GENERIC_UA})

    for idx, ((exp, filt), keys) in enumerate(sorted(groups.items()), 1):
        dest = out_dir / f"{exp}_{filt}.parquet"
        foot_p = out_dir / f"{exp}_{filt}.foot.csv"
        if dest.exists() and foot_p.exists():
            continue
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=3) as pool:
            raw_list = list(pool.map(lambda k: (k, fetch_bytes(sess, k)), sorted(keys)))

        tabs = []
        foot_rows = []
        n_raw_tot = 0
        n_kept_tot = 0
        for k, raw in raw_list:
            det = int(k.split("_wfi")[1][:2])
            t_full = pq.read_table(io.BytesIO(raw), columns=ALL_L4_COLS)
            # Read schema metadata from footer (fast)
            pf = pq.ParquetFile(io.BytesIO(raw))
            raw_md = pf.schema_arrow.metadata or {}
            md = {a.decode(): b.decode() for a, b in raw_md.items() if a.startswith(b"roman.meta")}
            n_raw = t_full.num_rows
            n_raw_tot += n_raw

            # Filter pure noise peaks (< sn_floor in BOTH psf and aper02) to save 12x disk
            pf_f = t_full["psf_flux"].to_numpy()
            pf_e = t_full["psf_flux_err"].to_numpy()
            a2_f = t_full["aper02_flux"].to_numpy()
            a2_e = t_full["aper02_flux_err"].to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                keep = ((pf_f / pf_e) >= sn_floor) | ((a2_f / a2_e) >= sn_floor)
            keep_idx = np.flatnonzero(keep)
            n_kept_tot += len(keep_idx)
            t = t_full.take(pa.array(keep_idx))

            cols = {c: t[c].cast(pa.float64()) for c in F64_COLS}
            cols.update({c: t[c].cast(pa.float32()) for c in F32_COLS})
            cols.update({c: t[c] for c in OTHER_COLS})
            cols["det"] = pa.array(np.full(t.num_rows, det, np.int8))
            tabs.append(pa.table(cols))

            g = lambda n: md.get("roman.meta." + n, "")
            foot_rows.append((
                exp, det, filt,
                g("exposure.start_time"), g("exposure.end_time"),
                g("wcsinfo.s_region"), n_raw,
                g("exposure.effective_exposure_time"),
                g("pointing.ra_v1"), g("pointing.dec_v1"), g("pointing.pa_v3"),
                g("exposure.ma_table_name"),
            ))

        tmp_dest = out_dir / f"{exp}_{filt}.parquet.part"
        pq.write_table(pa.concat_tables(tabs), tmp_dest, compression="zstd", compression_level=7)
        tmp_dest.replace(dest)
        with open(foot_p, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(foot_rows)
        print(f"  [{prog} {idx}/{len(groups)}] {exp}_{filt}: kept {n_kept_tot}/{n_raw_tot} rows ({dest.stat().st_size/1e6:.2f} MB) in {time.time()-t0:.1f}s", flush=True)

    # Assemble footprints.csv
    all_foot = []
    for fp in sorted(out_dir.glob("*.foot.csv")):
        with open(fp, "r", encoding="utf-8") as fh:
            all_foot.extend(list(csv.reader(fh)))
    with open(out_dir / "footprints.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["exp", "det", "filt", "t0", "t1", "s_region", "nsrc", "exptime", "ra_v1", "dec_v1", "pa_v3", "ma_table"])
        w.writerows(all_foot)
    print(f"[L4:{prog}] Done -> {out_dir}/footprints.csv ({len(all_foot)} det-exposures)", flush=True)


# ==============================================================================
# PART B: Streaming L2 In-Focus (IM_135_8) Source Extractor for 1035 & 1031
# ==============================================================================

def _rng(sess: requests.Session, key: str, a: int, b: int, tries: int = 5) -> bytes:
    url = ROMAN_BUCKET_URL + key.lstrip("/")
    last_err = None
    for k in range(1, tries + 1):
        try:
            r = sess.get(url, headers={"Range": f"bytes={a}-{b}"}, timeout=180)
            r.raise_for_status()
            return r.content
        except Exception as exc:
            last_err = exc
            time.sleep(1.2 * k)
    raise RuntimeError(f"Range GET failed {key} [{a}-{b}]: {last_err}")


def _rng_par(sess: requests.Session, key: str, a: int, b: int, nchunk: int = 6) -> bytes:
    n = b - a + 1
    if n < 3_000_000 or nchunk <= 1:
        return _rng(sess, key, a, b)
    edges = [a + (n * i) // nchunk for i in range(nchunk + 1)]
    url = ROMAN_BUCKET_URL + key.lstrip("/")

    def _one(i: int) -> bytes:
        for att in range(1, 5):
            try:
                r = requests.get(url, headers={"User-Agent": GENERIC_UA, "Range": f"bytes={edges[i]}-{edges[i + 1] - 1}"}, timeout=180)
                r.raise_for_status()
                return r.content
            except Exception as exc:
                err = exc
                time.sleep(0.8 * att)
        raise RuntimeError(f"Chunk GET failed {key}: {err}")

    with ThreadPoolExecutor(max_workers=nchunk) as pool:
        parts = list(pool.map(_one, range(nchunk)))
    return b"".join(parts)


def _lz4_asdf(buf: bytes, usize: int) -> bytes:
    out = bytearray()
    i = 0
    while i < len(buf):
        n = struct.unpack(">I", buf[i:i + 4])[0]
        i += 4
        out += lz4.block.decompress(buf[i:i + n])
        i += n
    return bytes(out[:usize])


def stream_l2_cal_arrays(sess: requests.Session, key: str, names=("data", "dq", "err")) -> tuple[dict[str, np.ndarray], dict]:
    """Stream L2 _cal.asdf arrays into memory via HTTP Range requests (0 bytes written to disk)."""
    head = _rng(sess, key, 0, 300_000 - 1)
    i = head.find(b"\n...\n")
    if i < 0:
        head = _rng(sess, key, 0, 1_200_000 - 1)
        i = head.find(b"\n...\n")
    y = head[:i].decode("latin1")
    src, dt, shp = {}, {}, {}
    for nm in names:
        m = re.search(rf"\n  {nm}: !core/ndarray-1\.\d\.\d\n((?:    .*\n)+)", y)
        g_s = m.group(1)
        src[nm] = int(re.search(r"source: (\d+)", g_s).group(1))
        dt[nm] = re.search(r"datatype: (\w+)", g_s).group(1)
        shp[nm] = [int(v) for v in re.search(r"shape: \[([\d, ]+)\]", g_s).group(1).split(",")]
    cmj = float(re.search(r"conversion_megajanskys: ([-\d.eE+]+)", y).group(1))
    pxa = float(re.search(r"pixel_area: ([-\d.eE+]+)", y).group(1))
    meta = {
        "conversion_megajanskys": cmj,
        "pixel_area": pxa,
        "njy_per_pix": cmj * pxa * 1e15,
    }
    for k_, pat in (
        ("start", r"start_time: !time/time-1\.\d\.\d (\S+)"),
        ("end", r"end_time: !time/time-1\.\d\.\d (\S+)"),
        ("exptime", r"effective_exposure_time: ([-\d.eE+]+)"),
        ("ma_table", r"ma_table_name: (\S+)"),
    ):
        m = re.search(pat, y)
        meta[k_] = m.group(1) if m else ""

    size = int(sess.head(ROMAN_BUCKET_URL + key.lstrip("/"), timeout=60).headers["Content-Length"])
    tail = _rng(sess, key, size - 4096, size - 1)
    j = tail.rfind(b"#ASDF BLOCK INDEX")
    offs = yaml.safe_load(tail[j:].decode().split("\n", 2)[2])
    out = {}
    for nm in names:
        o = offs[src[nm]]
        h = _rng(sess, key, o, o + 53)
        hs = struct.unpack(">H", h[4:6])[0]
        _, comp, _, used, dsize = struct.unpack(">I4sQQQ", h[6:38])
        raw = _rng_par(sess, key, o + 6 + hs, o + 6 + hs + used - 1, nchunk=6)
        comp = comp.rstrip(b"\x00")
        if comp == b"lz4":
            raw = _lz4_asdf(raw, dsize)
        out[nm] = np.frombuffer(raw, dtype=np.dtype(dt[nm]).newbyteorder("<")).reshape(shp[nm])
    return out, meta


def _precompute_aperture_masks() -> dict[str, tuple[int, np.ndarray]]:
    """Precompute exact 5x5-subsampled circular aperture weight stamps around integer pixel center."""
    aps = {}
    # Roman pixel scale = 0.11 arcsec/px -> 0.20" = 1.818 px, 0.40" = 3.636 px, 0.80" = 7.273 px
    for name, r_px in [("02", 0.20 / 0.11), ("04", 0.40 / 0.11), ("08", 0.80 / 0.11)]:
        hw = int(np.ceil(r_px + 1.0))
        yy, xx = np.mgrid[-hw:hw + 1, -hw:hw + 1]
        sub = (np.arange(5) + 0.5) / 5.0 - 0.5
        w = np.zeros_like(xx, dtype=np.float32)
        for dy in sub:
            for dx in sub:
                w += ((xx + dx) ** 2 + (yy + dy) ** 2 <= r_px * r_px).astype(np.float32)
        w /= 25.0
        aps[name] = (hw, w)
    return aps


AP_MASKS = _precompute_aperture_masks()
# Empirical Roman WFI F158 encircled-energy aperture correction for r=0.20" (1.82 px) -> total PSF flux
APCORR_F158_02 = 1.52


def extract_sources_one_detector(
    sess: requests.Session,
    prog: str,
    exp: str,
    det: int,
    filt: str,
) -> tuple[pa.Table, tuple]:
    """Extract L4-compatible source catalog + footprint metadata for one L2 detector-exposure."""
    wcs_cache_dir = WORK_DIR / "wcs_cache" / prog
    wcs_cache_dir.mkdir(parents=True, exist_ok=True)
    wcs_p = wcs_cache_dir / f"{exp}_wfi{det:02d}_{filt}_wcs.asdf"
    if not wcs_p.exists():
        # Check global cache first
        g_wcs = PROJECT_ROOT / "data" / "index" / "wcs" / f"{exp}_wfi{det:02d}_{filt}_wcs.asdf"
        if g_wcs.exists():
            wcs_p = g_wcs
        else:
            raw_w = fetch_bytes(sess, f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_wcs.asdf")
            wcs_p.write_bytes(raw_w)

    with asdf.open(wcs_p, lazy_load=False) as wf:
        wmeta = wf["roman"]["meta"]
        wcs = wf["roman"]["wcs_l2"] if "wcs_l2" in wf["roman"] else wmeta["wcs"]
        s_region = str(wmeta["wcsinfo"]["s_region"])
        ra_v1 = str(wmeta["pointing"].get("ra_v1", ""))
        dec_v1 = str(wmeta["pointing"].get("dec_v1", ""))
        pa_v3 = str(wmeta["pointing"].get("pa_v3", ""))

    cal_key = f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
    arrs, cmeta = stream_l2_cal_arrays(sess, cal_key)
    scale = float(cmeta["njy_per_pix"])
    data = arrs["data"].astype(np.float32) * scale
    err = arrs["err"].astype(np.float32) * scale
    dq = arrs["dq"]
    del arrs

    bad = (~np.isfinite(data)) | (~np.isfinite(err)) | (err <= 0) | ((dq & 3) != 0)
    clean = np.where(bad, np.nan, data)

    # Fast 64x64 block-median background (4088 = 8 * 511; pad to 4096 = 64 * 64)
    H, W = data.shape
    pad_h, pad_w = 4096 - H, 4096 - W
    padded = np.pad(clean, ((0, pad_h), (0, pad_w)), mode="edge")
    blocks = np.nanmedian(padded.reshape(64, 64, 64, 64), axis=(1, 3)).astype(np.float32)
    blocks = np.where(np.isfinite(blocks), blocks, np.nanmedian(blocks))
    bkg = zoom(blocks, 64.0, order=1)[:H, :W]
    sub = np.where(bad, 0.0, data - bkg)

    med_err = float(np.nanmedian(err[~bad]))
    err_safe = np.where(bad, med_err * 20.0, np.maximum(err, med_err * 0.25))

    # Matched-filter PSF S/N map (sigma = 1.05 px for Roman WFI F158)
    sig_psf = 1.05
    # Normalization of Gaussian matched filter: sum(G^2) = 1 / (4 * pi * sigma^2)
    mf_num = gaussian_filter(sub / (err_safe ** 2), sigma=sig_psf, truncate=3.0)
    mf_den = np.sqrt(np.maximum(gaussian_filter(1.0 / (err_safe ** 2), sigma=sig_psf, truncate=3.0) / (4.0 * np.pi * sig_psf ** 2), 1e-12))
    # Easier exact matched-filter S/N: convolve sub with G and divide by sqrt(convolve(err^2, G^2))
    # Note: G^2 is Gaussian with sigma / sqrt(2) scaled by 1 / (4 * pi * sigma^2)
    num_g = gaussian_filter(sub, sigma=sig_psf, truncate=3.0)
    den_g = np.sqrt(np.maximum(gaussian_filter(err_safe ** 2, sigma=sig_psf / np.sqrt(2.0), truncate=3.0) / (4.0 * np.pi * sig_psf ** 2), 1e-12))
    mf_sn = num_g / den_g
    del mf_num, mf_den, num_g, den_g

    is_max = (mf_sn == maximum_filter(mf_sn, size=5)) & (mf_sn >= 4.2) & (~bad)
    # Enforce 10 px border so all r=0.80" (8 px) apertures stay inside array
    is_max[:10, :] = False
    is_max[-10:, :] = False
    is_max[:, :10] = False
    is_max[:, -10:] = False
    iy_arr, ix_arr = np.nonzero(is_max)
    # Fast vectorized pre-rejection of pure single-pixel cosmic-ray hits (central px > 82% of 3x3 positive sum -> sharpness > 1.27)
    if len(ix_arr):
        keep_cr = []
        for idx_p in range(len(ix_arr)):
            iy0, ix0 = int(iy_arr[idx_p]), int(ix_arr[idx_p])
            c3_0 = np.maximum(sub[iy0 - 1:iy0 + 2, ix0 - 1:ix0 + 2], 0.0)
            s3_0 = float(c3_0.sum())
            if s3_0 > 0 and (float(max(sub[iy0, ix0], 0.0)) / s3_0) <= 0.82:
                keep_cr.append(idx_p)
        keep_cr_a = np.array(keep_cr, dtype=np.int64)
        iy_arr = iy_arr[keep_cr_a]
        ix_arr = ix_arr[keep_cr_a]

    n = len(ix_arr)
    x_psf = np.empty(n, dtype=np.float32)
    y_psf = np.empty(n, dtype=np.float32)
    f02 = np.empty(n, dtype=np.float32)
    e02 = np.empty(n, dtype=np.float32)
    f04 = np.empty(n, dtype=np.float32)
    e04 = np.empty(n, dtype=np.float32)
    f08 = np.empty(n, dtype=np.float32)
    e08 = np.empty(n, dtype=np.float32)
    sharp = np.empty(n, dtype=np.float32)
    fwhm_a = np.empty(n, dtype=np.float32)
    img_fl = np.empty(n, dtype=np.int64)
    is_ext = np.zeros(n, dtype=bool)

    hw2, w2 = AP_MASKS["02"]
    hw4, w4 = AP_MASKS["04"]
    hw8, w8 = AP_MASKS["08"]
    yy3, xx3 = np.mgrid[-1:2, -1:2]
    yy9, xx9 = np.mgrid[-9:10, -9:10]
    ann_mask = (xx9 ** 2 + yy9 ** 2 >= 36) & (xx9 ** 2 + yy9 ** 2 <= 81)

    for k in range(n):
        ix, iy = int(ix_arr[k]), int(iy_arr[k])
        # Local sky refinement in r=6..9 px annulus
        patch9 = clean[iy - 9:iy + 10, ix - 9:ix + 10]
        ann_vals = patch9[ann_mask]
        fin_ann = ann_vals[np.isfinite(ann_vals)]
        dsky = float(np.percentile(fin_ann, 35) - bkg[iy, ix]) if len(fin_ann) >= 16 else 0.0

        c3 = np.maximum(sub[iy - 1:iy + 2, ix - 1:ix + 2] - dsky, 0.0)
        s3 = float(c3.sum())
        if s3 > 0:
            dx = float((c3 * xx3).sum() / s3)
            dy = float((c3 * yy3).sum() / s3)
            dx = max(-1.0, min(1.0, dx))
            dy = max(-1.0, min(1.0, dy))
        else:
            dx, dy = 0.0, 0.0
        x_psf[k] = ix + dx
        y_psf[k] = iy + dy

        # Sharpness proxy mapped onto L4 scale (~0.55 for stars, >1.15 for single-pixel hot spikes)
        # For a true Roman F158 PSF, central pixel / 3x3 sum ~ 0.36 -> 0.36 * 1.55 = 0.56;
        # for a single hot pixel, central pixel / 3x3 sum ~ 0.90 -> 0.90 * 1.55 = 1.40 (>1.15 veto!)
        f_pk = float(max(sub[iy, ix] - dsky, 0.0))
        sharp[k] = (f_pk / s3) * 1.55 if s3 > 0 else 1.50

        # Aperture sums
        p2 = sub[iy - hw2:iy + hw2 + 1, ix - hw2:ix + hw2 + 1] - dsky
        pe2 = err_safe[iy - hw2:iy + hw2 + 1, ix - hw2:ix + hw2 + 1]
        f02[k] = float((p2 * w2).sum())
        e02[k] = float(np.sqrt(((pe2 * w2) ** 2).sum()))

        p4 = sub[iy - hw4:iy + hw4 + 1, ix - hw4:ix + hw4 + 1] - dsky
        pe4 = err_safe[iy - hw4:iy + hw4 + 1, ix - hw4:ix + hw4 + 1]
        f04[k] = float((p4 * w4).sum())
        e04[k] = float(np.sqrt(((pe4 * w4) ** 2).sum()))

        p8 = sub[iy - hw8:iy + hw8 + 1, ix - hw8:ix + hw8 + 1] - dsky
        pe8 = err_safe[iy - hw8:iy + hw8 + 1, ix - hw8:ix + hw8 + 1]
        f08[k] = float((p8 * w8).sum())
        e08[k] = float(np.sqrt(((pe8 * w8) ** 2).sum()))

        # Extendedness & FWHM proxy from f04/f02 ratio (for point source f04/f02 ~ 1.28)
        ratio42 = (f04[k] / f02[k]) if f02[k] > 0 else 1.3
        fwhm_a[k] = float(np.clip(0.24 * (ratio42 / 1.28), 0.14, 2.50))
        is_ext[k] = bool(ratio42 > 1.55 and (f02[k] / max(e02[k], 1e-6)) > 8.0)

        # OR central 3x3 DQ flags
        img_fl[k] = int(np.bitwise_or.reduce(dq[iy - 1:iy + 2, ix - 1:ix + 2].ravel()))

    psf_f = f02 * np.float32(APCORR_F158_02)
    psf_e = e02 * np.float32(APCORR_F158_02)
    keep = ((psf_f / np.maximum(psf_e, 1e-6)) >= 3.5) & (f02 > 0)
    ki = np.flatnonzero(keep)

    if len(ki):
        ra_a, dec_a = wcs(x_psf[ki].astype(np.float64), y_psf[ki].astype(np.float64))
        ra_a = np.asarray(ra_a, dtype=np.float64)
        dec_a = np.asarray(dec_a, dtype=np.float64)
        # Nearest-neighbor distance in pixels
        if len(ki) > 1:
            d_nn, _ = cKDTree(np.c_[x_psf[ki], y_psf[ki]]).query(np.c_[x_psf[ki], y_psf[ki]], k=2)
            nn_dist = d_nn[:, 1].astype(np.float32)
        else:
            nn_dist = np.full(len(ki), 999.0, dtype=np.float32)
    else:
        ra_a = np.empty(0, dtype=np.float64)
        dec_a = np.empty(0, dtype=np.float64)
        nn_dist = np.empty(0, dtype=np.float32)

    m_cnt = len(ki)
    cols = {
        "ra": pa.array(ra_a, type=pa.float64()),
        "dec": pa.array(dec_a, type=pa.float64()),
        "ra_psf": pa.array(ra_a, type=pa.float64()),
        "dec_psf": pa.array(dec_a, type=pa.float64()),
        "x_psf": pa.array(x_psf[ki], type=pa.float32()),
        "y_psf": pa.array(y_psf[ki], type=pa.float32()),
        "segment_area": pa.array(np.full(m_cnt, 9.0, dtype=np.float32)),
        "fwhm": pa.array(fwhm_a[ki], type=pa.float32()),
        "nn_distance": pa.array(nn_dist, type=pa.float32()),
        "sharpness": pa.array(sharp[ki], type=pa.float32()),
        "aper02_flux": pa.array(f02[ki], type=pa.float32()),
        "aper02_flux_err": pa.array(e02[ki], type=pa.float32()),
        "aper04_flux": pa.array(f04[ki], type=pa.float32()),
        "aper04_flux_err": pa.array(e04[ki], type=pa.float32()),
        "aper08_flux": pa.array(f08[ki], type=pa.float32()),
        "aper08_flux_err": pa.array(e08[ki], type=pa.float32()),
        "psf_flux": pa.array(psf_f[ki], type=pa.float32()),
        "psf_flux_err": pa.array(psf_e[ki], type=pa.float32()),
        "kron_flux": pa.array(f08[ki], type=pa.float32()),
        "is_extended": pa.array(is_ext[ki]),
        "warning_flags": pa.array(np.zeros(m_cnt, dtype=np.int32)),
        "image_flags": pa.array(img_fl[ki], type=pa.int64()),
        "psf_flags": pa.array(np.zeros(m_cnt, dtype=np.int32)),
        "det": pa.array(np.full(m_cnt, det, dtype=np.int8)),
    }
    foot = (
        exp, det, filt,
        cmeta["start"], cmeta["end"],
        s_region, m_cnt,
        cmeta["exptime"],
        ra_v1, dec_v1, pa_v3,
        cmeta["ma_table"],
    )
    return pa.table(cols), foot


def extract_sept_wfsc_catalogs() -> None:
    """Extract September 2026 in-focus F158 catalogs for 1035 (Sept 14 & 21) and 1031 (Sept 23 & 29)."""
    e35 = pd.read_csv(PROJECT_ROOT / "data" / "index" / "exposures_1035.csv")
    e35_s14_all = e35[(e35["ma"] == "IM_135_8") & (e35["start"].str.startswith("2026-09-14")) & (e35["dither"] == "BOXGAP5_1")]["exp"].tolist()
    # 3 distinct BOXGAP5_1 dither positions on Sept 14 (including index 0 already extracted!)
    e35_s14 = [e35_s14_all[0], e35_s14_all[2], e35_s14_all[4]]
    e35_s21_all = e35[(e35["ma"] == "IM_135_8") & (e35["start"].str.startswith("2026-09-21"))].sort_values("mjd_mid")["exp"].tolist()
    e35_s21 = [e35_s21_all[0], e35_s21_all[-1]]

    e31 = pd.read_csv(PROJECT_ROOT / "data" / "index" / "exposures_1031.csv")
    e31_s23 = e31[(e31["ma"] == "IM_135_8") & (e31["start"].str.startswith("2026-09-23"))]["exp"].iloc[:1].tolist()
    e31_s29 = e31[(e31["ma"] == "IM_135_8") & (e31["start"].str.startswith("2026-09-29"))]["exp"].iloc[:1].tolist()

    plan = [("1035", e35_s14 + e35_s21), ("1031", e31_s23 + e31_s29)]
    sess = requests.Session()
    sess.headers.update({"User-Agent": GENERIC_UA})

    for prog, exps in plan:
        out_dir = CAT_ROOT / prog
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"[L2:{prog}] Extracting {len(exps)} September 2026 in-focus IM_135_8 F158 exposures...", flush=True)
        for idx, exp in enumerate(exps, 1):
            dest = out_dir / f"{exp}_f158.parquet"
            foot_p = out_dir / f"{exp}_f158.foot.csv"
            if dest.exists() and foot_p.exists():
                continue
            t0 = time.time()
            tabs = []
            foots = []
            for det in range(1, 19):
                tb, ft = extract_sources_one_detector(sess, prog, exp, det, "f158")
                tabs.append(tb)
                foots.append(ft)
            full_tb = pa.concat_tables(tabs)
            tmp_dest = out_dir / f"{exp}_f158.parquet.part"
            pq.write_table(full_tb, tmp_dest, compression="zstd", compression_level=7)
            tmp_dest.replace(dest)
            with open(foot_p, "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows(foots)
            print(f"  [L2:{prog} {idx}/{len(exps)}] {exp}_f158: {full_tb.num_rows} sources ({dest.stat().st_size/1e6:.2f} MB) in {time.time()-t0:.1f}s", flush=True)

        all_foot = []
        for fp in sorted(out_dir.glob("*.foot.csv")):
            with open(fp, "r", encoding="utf-8") as fh:
                all_foot.extend(list(csv.reader(fh)))
        with open(out_dir / "footprints.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["exp", "det", "filt", "t0", "t1", "s_region", "nsrc", "exptime", "ra_v1", "dec_v1", "pa_v3", "ma_table"])
            w.writerows(all_foot)
        print(f"[L2:{prog}] Done -> {out_dir}/footprints.csv ({len(all_foot)} det-exposures)", flush=True)

    # Cross-calibrate our L2 1035 photometry/astrometry against STScI 1084 L4 catalog!
    validate_l2_vs_1084_l4(e35_s14[0])


def validate_l2_vs_1084_l4(exp_1035: str) -> None:
    d35 = pd.read_parquet(CAT_ROOT / "1035" / f"{exp_1035}_f158.parquet")
    fp84 = pd.read_csv(PROJECT_ROOT / "work" / "transients" / "cat" / "1084" / "footprints.csv")
    e84 = fp84[fp84["filt"] == "f158"]["exp"].iloc[0]
    d84 = pd.read_parquet(PROJECT_ROOT / "work" / "transients" / "cat" / "1084" / f"{e84}_f158.parquet")

    s35 = d35[(~d35["is_extended"]) & (d35["aper02_flux"] > 1000) & (d35["aper02_flux"] < 50000) & ((d35["image_flags"] & 3) == 0)].copy()
    s84 = d84[(~d84["is_extended"]) & (d84["aper02_flux"] > 1000) & (d84["aper02_flux"] < 50000) & ((d84["image_flags"] & 3) == 0)].copy()

    c0 = np.cos(np.radians(73.08))
    xy35 = np.c_[s35["ra_psf"].values * c0 * 3600.0, s35["dec_psf"].values * 3600.0]
    xy84 = np.c_[s84["ra_psf"].values * c0 * 3600.0, s84["dec_psf"].values * 3600.0]
    dist, idx = cKDTree(xy84).query(xy35, k=1, distance_upper_bound=0.35)
    m = np.isfinite(dist)
    cal_report = {
        "exp_1035": exp_1035,
        "exp_1084": e84,
        "n_matched_stars": int(m.sum()),
        "median_sep_arcsec": round(float(np.median(dist[m])), 4) if m.sum() else None,
        "median_aper02_ratio_1035_over_1084": round(float(np.median(s35["aper02_flux"].values[m] / s84["aper02_flux"].values[idx[m]])), 4) if m.sum() else None,
        "median_aper04_ratio_1035_over_1084": round(float(np.median(s35["aper04_flux"].values[m] / s84["aper04_flux"].values[idx[m]])), 4) if m.sum() else None,
        "median_psf_ratio_1035_over_1084": round(float(np.median(s35["psf_flux"].values[m] / s84["psf_flux"].values[idx[m]])), 4) if m.sum() else None,
    }
    (WORK_DIR / "inventory" / "l2_1035_vs_l4_1084_calibration.json").write_text(json.dumps(cal_report, indent=2), encoding="utf-8")
    print("[L2 Calibration vs 1084 L4]:", json.dumps(cal_report), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["l4", "l2"], required=True)
    a = ap.parse_args()
    wait_for_load_gate(25.5, label=f"03_{a.mode}")
    if a.mode == "l4":
        fetch_l4_program("1013")
        fetch_l4_program("1016")
        exps_1028 = set(select_1028_highlat_exposures())
        fetch_l4_program("1028", allowed_exps=exps_1028, sn_floor=3.0)
    elif a.mode == "l2":
        extract_sept_wfsc_catalogs()


if __name__ == "__main__":
    main()
