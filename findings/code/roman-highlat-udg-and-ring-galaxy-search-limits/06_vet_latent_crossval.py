#!/usr/bin/env python3
"""Step 06: Multi-Band Full-Visit Verification, Predecessor-Exposure Persistence (`latent_check_agy.py`),
Legacy Survey DR10 Calibrated FITS Photometry, and 56-Source Public Archive Cross-Validation.

Operates on surviving Channel A UDG/LSB candidates (`work/channel_a/*/survivors_A1_A6.csv`) and
Channel B Collisional/Hoag Ring Galaxy candidates (`work/channel_b/ring_survivors_B1_B4.csv`).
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
import sys
import time
import warnings

import asdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.wcs import WCS
from PIL import Image
from scipy import ndimage as ndi

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import ang_sep_arcsec, ROMAN_BUCKET_URL, wait_for_load_gate
import crossval_registry as cvr
import latent_check_agy as lca
import skydex_agy
import l3_stream as l3s
import importlib
s03 = importlib.import_module("03_stream_cells")

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
VET_DIR = WORK_DIR / "vetting"
VET_SHEETS = VET_DIR / "sheets"
VET_CUTS = VET_DIR / "cutouts"
VET_DIR.mkdir(parents=True, exist_ok=True)
VET_SHEETS.mkdir(parents=True, exist_ok=True)
VET_CUTS.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "roman-agy-research/1.0"}
PIX = 0.055
PIVOT_UM = {
    "f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293,
    "f146": 1.464, "f158": 1.577, "f184": 1.842, "f213": 2.125,
}


_ASN_CACHE: dict[str, list[tuple[str, int]]] = {}
_WCS_BYTES_CACHE: dict[str, bytes] = {}


def resolve_candidate_exposures(
    cid: str, prog: int, ra: float, dec: float, cell_coadds: pd.DataFrame
) -> list[dict]:
    """Read constituent detector exposures from _asn.json and map (ra, dec) -> (exp, det, x_det, y_det)
    using lightweight 51 KB L2 `_wcs.asdf` headers (cached + 4-thread HTTP I/O)."""
    sess = requests.Session()
    sess.headers.update(HEADERS)
    seen_members: set[tuple[str, int, str]] = set()

    top_coadds = cell_coadds.sort_values("size_bytes", ascending=False).groupby("filt").head(3)
    unique_asns = top_coadds[["asn_key", "filt"]].drop_duplicates()

    def _fetch_asn(asn_key: str) -> list[tuple[str, int]]:
        if asn_key in _ASN_CACHE:
            return _ASN_CACHE[asn_key]
        url = ROMAN_BUCKET_URL + asn_key.lstrip("/")
        out_m = []
        try:
            j = sess.get(url, timeout=25).json()
            for m in j.get("products", [{}])[0].get("members", []):
                ename = str(m.get("expname", ""))
                mt = re.match(r"^(r\d+_\d+)_wfi(\d{2})_([a-z0-9]+)_cal\.asdf$", ename)
                if mt:
                    out_m.append((mt.group(1), int(mt.group(2))))
        except Exception:
            pass
        _ASN_CACHE[asn_key] = out_m
        return out_m

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(_fetch_asn, str(r.asn_key)): str(r.filt) for r in unique_asns.itertuples()}
        for fut, flt in futs.items():
            for exp_id, det_num in fut.result():
                seen_members.add((exp_id, det_num, flt))

    def _fetch_wcs_bytes(exp_id: str, det_num: int, filt_w: str) -> bytes | None:
        key = f"{prog:04d}/{exp_id}_wfi{det_num:02d}_{filt_w}"
        if key in _WCS_BYTES_CACHE:
            return _WCS_BYTES_CACHE[key]
        wcs_url = f"{ROMAN_BUCKET_URL}roman/public/{prog:04d}/L2/{exp_id}_wfi{det_num:02d}_{filt_w}_wcs.asdf"
        try:
            resp = sess.get(wcs_url, timeout=25)
            if resp.status_code == 200:
                _WCS_BYTES_CACHE[key] = resp.content
                return resp.content
        except Exception:
            pass
        return None

    sorted_mem = sorted(seen_members)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        wbytes_list = list(ex.map(lambda t: _fetch_wcs_bytes(t[0], t[1], t[2]), sorted_mem))

    det_rows = []
    for (exp_id, det_num, filt), wb in zip(sorted_mem, wbytes_list):
        if not wb:
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with asdf.open(io.BytesIO(wb)) as af:
                    gw = af.tree["roman"]["wcs_l2"]
                    xd, yd = gw.world_to_pixel_values(float(ra), float(dec))
                    xd_f, yd_f = float(xd), float(yd)
                    t_start = str(af.tree["roman"]["meta"]["exposure"].get("start_time", ""))
            if 0.0 <= xd_f < 4088.0 and 0.0 <= yd_f < 4088.0:
                det_rows.append({
                    "id": cid,
                    "prog": prog,
                    "exp": exp_id,
                    "det": det_num,
                    "filt": filt,
                    "x": round(xd_f, 2),
                    "y": round(yd_f, 2),
                    "start_time": t_start,
                })
        except Exception:
            continue
    return det_rows


def measure_legacy_dr10_ellipse(
    ra: float, dec: float, re_as: float, q: float, pa_deg: float
) -> tuple[dict, np.ndarray | None]:
    """Fetch Legacy Survey DR10 calibrated FITS cutout (g, r, z nanomaggies) & RGB jpg,
    and measure aperture photometry in the 2 * r_eff ellipse with sky annulus [3 r_eff, 5 r_eff]."""
    half_as = float(np.clip(6.0 * re_as, 24.0, 60.0))
    ps = 0.262
    sz = min(256, max(64, int(round(2.0 * half_as / ps))))
    out_phot = {
        "ls_covered": False,
        "ls_g_ab": np.nan, "ls_g_err": np.nan, "ls_g_snr": np.nan, "ls_g_uJy": np.nan,
        "ls_r_ab": np.nan, "ls_r_err": np.nan, "ls_r_snr": np.nan, "ls_r_uJy": np.nan,
        "ls_z_ab": np.nan, "ls_z_err": np.nan, "ls_z_snr": np.nan, "ls_z_uJy": np.nan,
    }
    rgb_arr = None
    try:
        rj = requests.get(
            "https://www.legacysurvey.org/viewer/cutout.jpg",
            params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "layer": "ls-dr10", "pixscale": f"{ps:.4f}", "size": str(sz)},
            headers=HEADERS, timeout=35,
        )
        if rj.status_code == 200 and len(rj.content) > 800:
            rgb_arr = np.asarray(Image.open(io.BytesIO(rj.content)))
    except Exception:
        pass

    try:
        rf = requests.get(
            "https://www.legacysurvey.org/viewer/fits-cutout",
            params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "layer": "ls-dr10", "pixscale": f"{ps:.4f}", "size": str(sz), "bands": "grz"},
            headers=HEADERS, timeout=45,
        )
        if rf.status_code != 200 or len(rf.content) < 2880:
            return out_phot, rgb_arr
        with fits.open(io.BytesIO(rf.content)) as hdul:
            cube = hdul[0].data  # shape (n_bands, ny, nx) or (ny, nx)
            hdr = hdul[0].header
            bands_str = "".join(str(hdr.get(f"BAND{i}", "")) for i in range(3)) or "grz"
            w = WCS(hdr).celestial
        if cube is None:
            return out_phot, rgb_arr
        if cube.ndim == 2:
            cube = cube[None, ...]
        xc, yc = w.all_world2pix([[ra, dec]], 0)[0]
        ny, nx = cube.shape[1], cube.shape[2]
        yy, xx = np.mgrid[0:ny, 0:nx].astype(np.float64)
        pa = math.radians(pa_deg)
        c, s = math.cos(pa), math.sin(pa)
        # Note Legacy cutout x increases East-to-West (-RA)
        dx = -(xx - xc) * ps
        dy = (yy - yc) * ps
        rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / max(q, 0.25))

        for bi, bch in enumerate(bands_str[: cube.shape[0]]):
            im = cube[bi].astype(np.float64)
            if not np.isfinite(im).any() or float(np.nanstd(im)) == 0.0:
                continue
            out_phot["ls_covered"] = True
            # Mask >4 sigma compact contaminants outside 0.8 * re_as
            med0 = float(np.nanmedian(im))
            sig0 = float(1.4826 * np.nanmedian(np.abs(im - med0))) + 1e-12
            clean = np.where((rell > 0.8 * re_as) & (im - med0 > 4.0 * sig0), np.nan, im)

            ap = (rell <= 2.0 * re_as) & np.isfinite(clean)
            sky = (rell >= 3.0 * re_as) & (rell <= 5.0 * re_as) & np.isfinite(clean)
            if ap.sum() < 6 or sky.sum() < 15:
                continue
            sky_med = float(np.median(clean[sky]))
            sky_mad = float(1.4826 * np.median(np.abs(clean[sky] - sky_med)))
            area_full_px = math.pi * ((2.0 * re_as / ps) ** 2) * q
            fl_nmgy = float(np.mean(clean[ap] - sky_med)) * area_full_px
            # Equal-area sky box scatter estimate
            err_nmgy = sky_mad * math.sqrt(area_full_px * (1.0 + area_full_px / max(sky.sum(), 10)))
            # 1 nanomaggy = 3.631 uJy (since AB=22.5 -> 3631e6 * 10^(-22.5/2.5) = 3.631 uJy)
            fl_ujy = fl_nmgy * 3.631
            err_ujy = max(err_nmgy * 3.631, 0.05 * abs(fl_ujy))
            snr = fl_ujy / max(err_ujy, 1e-6)
            ab = 23.90 - 2.5 * math.log10(fl_ujy) if fl_ujy > 0 else np.nan
            out_phot[f"ls_{bch}_uJy"] = round(fl_ujy, 3)
            out_phot[f"ls_{bch}_err"] = round(2.5 / math.log(10.0) / snr, 3) if snr > 1.5 else np.nan
            out_phot[f"ls_{bch}_snr"] = round(snr, 2)
            out_phot[f"ls_{bch}_ab"] = round(ab, 3) if np.isfinite(ab) else np.nan
    except Exception:
        pass
    return out_phot, rgb_arr


def measure_udg_all_roman_bands(
    cand: pd.Series, cell_coadds: pd.DataFrame
) -> tuple[dict[str, np.ndarray], list[dict]]:
    """Stream all available Roman filters (stacking up to 4 visits/filter) around an uncatalogued UDG candidate,
    returning 0.22"/px cutouts and aperture-matched 2 * r_eff photometry."""
    ra = float(cand["fit_ra"]) if np.isfinite(cand["fit_ra"]) else float(cand["ra"])
    dec = float(cand["fit_dec"]) if np.isfinite(cand["fit_dec"]) else float(cand["dec"])
    re_as = float(cand["re_as"])
    q = float(cand["q"])
    pa_deg = float(cand["pa_deg"])
    half_as = float(np.clip(6.0 * re_as, 25.0, 55.0))
    hw_full = int(round(half_as / PIX))

    wrow = cell_coadds.iloc[0].to_dict()
    w_full = l3s.cell_wcs(wrow, bin_factor=1, crop_offset=0)
    xc, yc = w_full.all_world2pix([[ra, dec]], 0)[0]
    xi, yi = int(round(float(xc))), int(round(float(yc)))

    filts = sorted(cell_coadds["filt"].unique(), key=lambda f: PIVOT_UM.get(f, 9.9))
    det_f = "f158" if "f158" in filts else filts[0]

    # Prefetch top up-to-4 visits per filter concurrently (3 I/O threads)
    to_stream = []
    for f in filts:
        sub = cell_coadds[cell_coadds["filt"] == f]
        big = sub[sub["size_bytes"] >= 2_000_000]
        sel = (big if len(big) else sub).sort_values("size_bytes", ascending=False).head(4)
        for rr in sel.itertuples():
            to_stream.append((str(rr.coadd_key), int(rr.size_bytes)))
    ex_io = concurrent.futures.ThreadPoolExecutor(max_workers=3)
    prefetched = {k: ex_io.submit(l3s.fetch_raw_block, k, "data", sz) for k, sz in to_stream}

    # Build joint compact mask on det_f first
    st_det, _, nv_det, _ = s03.stack_cell_filter(cell_coadds[cell_coadds["filt"] == det_f], prefetched, max_vis=4)
    if st_det is not None:
        m_full, _ = s03.compact_mask_fast(st_det)
    else:
        m_full = None

    cutouts_022: dict[str, np.ndarray] = {}
    phot_rows: list[dict] = []
    MJYSR_AS2_TO_UJY = 1e12 / 4.25451703e10
    hz = 165  # 18.15" x 18.15" full-res 0.055"/px central zoom!

    for f in filts:
        if f == det_f and st_det is not None:
            st = st_det
            nv = nv_det
        else:
            st, _, nv, _ = s03.stack_cell_filter(cell_coadds[cell_coadds["filt"] == f], prefetched, max_vis=4)
        if st is None:
            continue

        pad = np.full((2 * hw_full, 2 * hw_full), np.nan, dtype=np.float32)
        pmask = np.ones((2 * hw_full, 2 * hw_full), dtype=bool)
        x1, x2 = xi - hw_full, xi + hw_full
        y1, y2 = yi - hw_full, yi + hw_full
        sx1, sx2 = max(0, x1), min(st.shape[1], x2)
        sy1, sy2 = max(0, y1), min(st.shape[0], y2)
        if sx2 > sx1 and sy2 > sy1:
            pad[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = st[sy1:sy2, sx1:sx2]
            if m_full is not None:
                pmask[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = m_full[sy1:sy2, sx1:sx2] | (~np.isfinite(st[sy1:sy2, sx1:sx2]))
            else:
                pmask[sy1 - y1 : sy2 - y1, sx1 - x1 : sx2 - x1] = ~np.isfinite(st[sy1:sy2, sx1:sx2])
        if f != det_f:
            del st

        # 4x4 block average (0.22"/px) for wide display + full-res 0.055"/px central 18"x18" zoom for det & blue bands
        n4 = (2 * hw_full) // 4
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            u4 = np.nanmean(pad[: n4 * 4, : n4 * 4].reshape(n4, 4, n4, 4), axis=(1, 3))
        cutouts_022[f] = u4.astype(np.float32)
        if f == det_f or f == filts[0]:
            ztag = "zoom055_det" if f == det_f else "zoom055_blue"
            if hw_full >= hz:
                cutouts_022[ztag] = pad[hw_full - hz : hw_full + hz, hw_full - hz : hw_full + hz].astype(np.float32)

        # Unmasked photometry in 2*r_eff ellipse with [3*r_eff, 5*r_eff] sky annulus
        yy, xx = np.mgrid[0 : 2 * hw_full, 0 : 2 * hw_full].astype(np.float32)
        pa = math.radians(pa_deg)
        c, s = math.cos(pa), math.sin(pa)
        dx = (xx - hw_full) * PIX
        dy = (yy - hw_full) * PIX
        rell = np.hypot(dx * c + dy * s, (-dx * s + dy * c) / max(q, 0.25))
        unm = (~pmask) & np.isfinite(pad)

        ap = (rell <= 2.0 * re_as) & unm
        sky = (rell >= 3.0 * re_as) & (rell <= 5.0 * re_as) & unm
        if ap.sum() < 50 or sky.sum() < 100:
            continue
        sky_med = float(np.median(pad[sky]))
        # Measure scatter across 16 azimuthal/radial sky sectors of equal area to handle correlated sky!
        th_sky = np.arctan2(dy[sky], dx[sky]) % (2.0 * math.pi)
        sec16 = np.clip((th_sky / (2.0 * math.pi) * 16.0).astype(int), 0, 15)
        sec_meds = [float(np.median(pad[sky][sec16 == k])) for k in range(16) if (sec16 == k).sum() >= 15]
        err_sky_mjysr = float(1.4826 * np.median(np.abs(np.array(sec_meds) - np.median(sec_meds)))) / math.sqrt(max(len(sec_meds) / 4.0, 1.0)) if len(sec_meds) >= 6 else 1e-4

        mean_ap = float(np.mean(pad[ap]) - sky_med)
        area_as2 = math.pi * ((2.0 * re_as) ** 2) * q
        fl_ujy = mean_ap * area_as2 * MJYSR_AS2_TO_UJY
        err_ujy = max(err_sky_mjysr * area_as2 * MJYSR_AS2_TO_UJY, 0.05 * abs(fl_ujy))
        snr = fl_ujy / max(err_ujy, 1e-6)
        ab = 23.90 - 2.5 * math.log10(fl_ujy) if fl_ujy > 0 else np.nan
        ab_err = round(2.5 / math.log(10.0) / snr, 3) if snr > 1.5 else np.nan
        phot_rows.append({
            "filt": f,
            "pivot_um": PIVOT_UM.get(f, np.nan),
            "nvis_stacked": nv,
            "flux_2re_uJy": round(fl_ujy, 3),
            "err_2re_uJy": round(err_ujy, 3),
            "snr_2re": round(snr, 2),
            "ab_2re": round(ab, 3) if np.isfinite(ab) else np.nan,
            "ab_err_2re": ab_err,
        })

    ex_io.shutdown(wait=False)
    if st_det is not None:
        del st_det, m_full
    return cutouts_022, phot_rows


def main() -> None:
    wait_for_load_gate(25.5, label="06_vet_latent_crossval")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")

    # 1. Gather uncatalogued Channel A UDG survivors
    udg_files = sorted((WORK_DIR / "channel_a").glob("*/survivors_A1_A6.csv"))
    udg_parts = [pd.read_csv(f) for f in udg_files if f.stat().st_size > 20]
    udg_all = pd.concat(udg_parts, ignore_index=True) if udg_parts else pd.DataFrame()
    if len(udg_all):
        udg_all["local_known_match"] = udg_all["local_known_match"].fillna("")
        udg_uncat = udg_all[udg_all["local_known_match"] == ""].copy()
        udg_uncat = udg_uncat.sort_values("snr", ascending=False).reset_index(drop=True)
    else:
        udg_uncat = pd.DataFrame()

    # Check Skydex index on all uncatalogued UDG candidates
    if len(udg_uncat):
        q_udg = [
            (str(r.id), float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra), float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec))
            for r in udg_uncat.itertuples()
        ]
        sm_udg = skydex_agy.cone_match_many(q_udg, radius_arcsec=30.0)
        matched_ids = set(sm_udg["query"].unique()) if len(sm_udg) else set()
        udg_uncat["skydex_30as"] = [
            "; ".join(f"{x.finding_id}@{x.sep_arcsec}as" for x in sm_udg[sm_udg["query"] == str(r.id)].itertuples())
            if str(r.id) in matched_ids else ""
            for r in udg_uncat.itertuples()
        ]
        udg_uncat.to_csv(VET_DIR / "udg_uncat_all.csv", index=False)
        udg_novel = udg_uncat[udg_uncat["skydex_30as"] == ""].head(40).copy()
    else:
        udg_novel = pd.DataFrame()

    # 2. Gather Channel B Ring Galaxy survivors (non-Skydex-lens)
    ring_p = WORK_DIR / "channel_b" / "ring_survivors_B1_B4.csv"
    ring_df = pd.read_csv(ring_p) if ring_p.exists() and ring_p.stat().st_size > 20 else pd.DataFrame()
    if len(ring_df):
        ring_cand = ring_df[ring_df["phys_class"] != "KNOWN_SKYDEX_LENS"].head(40).copy()
    else:
        ring_cand = pd.DataFrame()

    print(f"[06_vet] Channel A total={len(udg_all)}, uncat={len(udg_uncat)}, novel_to_vet={len(udg_novel)} | Channel B rings_to_vet={len(ring_cand)}", flush=True)

    # 3. Full multi-band Roman + Legacy DR10 + detector exposure mapping for UDG novel candidates
    all_det_exposures = []
    crossval_targets = []
    udg_vet_rows = []
    udg_all_phot = []

    for r in udg_novel.itertuples():
        cid = str(r.id)
        ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
        dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
        ftag = cid.split("_r_")[0]
        sub_f = coadds[coadds["field_tag"] == ftag].copy()
        sub_f["sep"] = [ang_sep_arcsec(ra, dec, float(x.ra_center), float(x.dec_center)) for x in sub_f.itertuples()]
        nearest_cell = str(sub_f.sort_values("sep").iloc[0]["cell"])
        cell_rows = sub_f[sub_f["cell"] == nearest_cell]
        prog = int(cell_rows["prog"].iloc[0])

        cuts022, rphot = measure_udg_all_roman_bands(pd.Series(r._asdict()), cell_rows)
        ls_phot, ls_rgb = measure_legacy_dr10_ellipse(ra, dec, float(r.re_as), float(r.q), float(r.pa_deg))
        np.savez_compressed(VET_CUTS / f"{cid}_multiband.npz", **cuts022, ls_rgb=(ls_rgb if ls_rgb is not None else np.empty((0,))))

        for pr_row in rphot:
            udg_all_phot.append(dict(id=cid, field_tag=ftag, ra=ra, dec=dec, **pr_row))

        exp_rows = resolve_candidate_exposures(cid, prog, ra, dec, cell_rows)
        all_det_exposures.extend(exp_rows)
        n_exps = len({x["exp"] for x in exp_rows})
        n_dets = len({x["det"] for x in exp_rows})
        t_obs = sorted([x["start_time"] for x in exp_rows if x["start_time"]])[0] if exp_rows else "2026-11-15T00:00:00"
        crossval_targets.append((cid, ra, dec, t_obs[:19]))

        # Render vetting sheet (only actual filter keys, plus full-res 0.055"/px det zoom + Legacy DR10 + SED)
        filts = [k for k in cuts022.keys() if not k.startswith("zoom055")]
        has_zoom = "zoom055_det" in cuts022
        n_p = len(filts) + (1 if has_zoom else 0) + 2
        fig, axes = plt.subplots(1, n_p, figsize=(2.9 * n_p, 3.3))
        half_as = float(np.clip(6.0 * float(r.re_as), 25.0, 55.0))
        for idx_f, f in enumerate(filts):
            im = cuts022[f]
            fin = im[np.isfinite(im)]
            med = float(np.median(fin)) if fin.size else 0.0
            mad = float(1.4826 * np.median(np.abs(fin - med))) + 1e-9 if fin.size else 1.0
            disp = np.arcsinh(np.clip((im - med) / mad, -2.0, 22.0) / 3.0)
            axes[idx_f].imshow(disp, origin="lower", cmap="gray", extent=(half_as, -half_as, -half_as, half_as))
            axes[idx_f].set_title(f"Roman {f.upper()} (0.22\")", fontsize=8)
            axes[idx_f].set_xticks([]); axes[idx_f].set_yticks([])

        off_ax = len(filts)
        if has_zoom:
            zm = ndi.gaussian_filter(np.nan_to_num(cuts022["zoom055_det"], nan=0.0), 1.1)
            finz = zm[np.isfinite(zm)]
            medz = float(np.median(finz)) if finz.size else 0.0
            madz = float(1.4826 * np.median(np.abs(finz - medz))) + 1e-9 if finz.size else 1.0
            hz_as = 165 * PIX
            axes[off_ax].imshow(np.arcsinh(np.clip((zm - medz) / madz, -2.0, 20.0) / 2.5), origin="lower", cmap="magma", extent=(hz_as, -hz_as, -hz_as, hz_as))
            axes[off_ax].set_title("Zoom 0.055\" (18\")", fontsize=8)
            axes[off_ax].set_xticks([]); axes[off_ax].set_yticks([])
            off_ax += 1

        ax_ls = axes[off_ax]
        if ls_rgb is not None:
            ax_ls.imshow(ls_rgb, extent=(half_as, -half_as, -half_as, half_as))
            ax_ls.set_title(f"Legacy DR10 (r S/N={ls_phot['ls_r_snr']})", fontsize=8)
        else:
            ax_ls.text(0.5, 0.5, "No Legacy DR10", ha="center", va="center", transform=ax_ls.transAxes)
            ax_ls.set_title("Legacy DR10", fontsize=8)
        ax_ls.set_xticks([]); ax_ls.set_yticks([])

        ax_s = axes[off_ax + 1]
        pdf = pd.DataFrame(rphot)
        if len(pdf):
            m_pos = pdf["flux_2re_uJy"] > 0
            ax_s.errorbar(pdf.loc[m_pos, "pivot_um"], pdf.loc[m_pos, "flux_2re_uJy"], yerr=pdf.loc[m_pos, "err_2re_uJy"], fmt="o-", color="#2563eb", label="Roman")
        for bch, w_um in (("g", 0.48), ("r", 0.64), ("z", 0.92)):
            if np.isfinite(ls_phot.get(f"ls_{bch}_uJy", np.nan)) and ls_phot[f"ls_{bch}_uJy"] > 0:
                eu = abs(ls_phot[f"ls_{bch}_uJy"]) / max(ls_phot[f"ls_{bch}_snr"], 0.5)
                ax_s.errorbar([w_um], [ls_phot[f"ls_{bch}_uJy"]], yerr=[eu], fmt="s", color="#16a34a")
        ax_s.set_xlabel("µm", fontsize=8); ax_s.set_ylabel("µJy (2 Re)", fontsize=8); ax_s.set_title("SED", fontsize=8.5)

        fig.suptitle(
            f"{cid} RA={ra:.5f} Dec={dec:+.5f} | Re={r.re_as:.2f}\" <mu>e={r.mu_eff_mean:.2f} n={r.n_sersic:.2f} q={r.q:.2f} | "
            f"{len(rphot)} bands, {n_dets} dets, {n_exps} exps",
            fontsize=9,
        )
        plt.tight_layout()
        plt.savefig(VET_SHEETS / f"{cid}.png", dpi=110)
        plt.close(fig)

        vrec = dict(r._asdict())
        vrec.pop("Index", None)
        vrec["n_roman_bands_full"] = len(rphot)
        vrec["n_exposures"] = n_exps
        vrec["n_detectors"] = n_dets
        vrec.update(ls_phot)
        udg_vet_rows.append(vrec)

    # 4. Also resolve exposures & add Channel B ring candidates to latent_check + 56-source crossval!
    for r in ring_cand.itertuples():
        cid = str(r.ring_id)
        ra, dec = float(r.ra), float(r.dec)
        ftag, cell = str(r.field_tag), str(r.cell)
        cell_rows = coadds[(coadds["field_tag"] == ftag) & (coadds["cell"] == cell)]
        prog = int(r.prog)
        exp_rows = resolve_candidate_exposures(cid, prog, ra, dec, cell_rows)
        all_det_exposures.extend(exp_rows)
        t_obs = sorted([x["start_time"] for x in exp_rows if x["start_time"]])[0] if exp_rows else "2026-11-15T00:00:00"
        crossval_targets.append((cid, ra, dec, t_obs[:19]))

    if udg_vet_rows:
        pd.DataFrame(udg_vet_rows).to_csv(VET_DIR / "udg_vetted_candidates.csv", index=False)
    if udg_all_phot:
        pd.DataFrame(udg_all_phot).to_csv(VET_DIR / "udg_multiband_photometry.csv", index=False)

    # 5. Run Predecessor-Exposure Persistence Checker (`latent_check_agy.py`)
    if all_det_exposures:
        exp_df = pd.DataFrame(all_det_exposures)
        exp_df.to_csv(VET_DIR / "candidate_exposures.csv", index=False)
        pairs_df, lat_sum_df = lca.check_detections(exp_df)
        pairs_df.to_csv(VET_DIR / "latent_report_pairs.csv", index=False)
        lat_sum_df.to_csv(VET_DIR / "latent_report_summary.csv", index=False)
        print("\n=== PREDECESSOR-EXPOSURE LATENT CHECK SUMMARY ===", flush=True)
        print(lat_sum_df.to_string(index=False), flush=True)

    # 6. Run 56-Source Public Astronomical Archive Cross-Validator (`crossval_registry.py`)
    if crossval_targets:
        cv_df = cvr.crossval_positions(crossval_targets, VET_DIR / "crossval", radius_arcsec=10.0, run_coverage_py=True)
        print(f"\n[06_vet] 56-source cross-validation complete for {len(cv_df)} candidates -> {VET_DIR / 'crossval' / 'crossval_summary.csv'}", flush=True)


if __name__ == "__main__":
    main()
