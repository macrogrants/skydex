#!/usr/bin/env python3
"""Stage A3 & Stage B3 Mandatory Contaminant Killers on all Channel A and Channel B survivors:
  1. Member-exposure L2 lookup (_asn.json + _wcs.asdf) + Exposure-1 vs Exposure-2/3 dither
     flux consistency check + release-wide predecessor-exposure latent-image persistence test
     (`agy/common/latent_check_agy.py`) + bright-star diffraction spike / edge artefact test.
  2. Direct archival optical/NIR/mid-IR photometry & upper-limit retrieval:
     - Legacy Survey DR10 forced aperture photometry on g, r, i, z FITS cutouts (where covered)
     - Euclid Q1 / DR1 MER catalogue photometry (VIS I_E, NISP Y_E, J_E, H_E via IRSA TAP)
     - CatWISE2020 / unWISE / NEOWISE / Spitzer SEIP mid-IR photometry (via IRSA / VizieR)
  3. Quantitative Template SED chi-square comparison (`sed_lib.fit_sed_all_models`):
     high-z LBG vs low-z dusty/Balmer-break (A_V = 0..6) vs M/L/T/Y brown dwarfs (SpeX + ATMO2020)
     and quiescent z = 2.4..5.0 vs dusty starburst vs low-z / star.
  4. Full 56-Source Public Astronomical Data Registry cross-validation (`agy/common/crossval_registry.py`
     + `agy/common/skydex_agy.py` against all live Skydex entries including published T-dwarf lists).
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

from concurrent.futures import ThreadPoolExecutor
import glob
import io
import json
import math
import pathlib
import re
import sys
import threading
import time
import warnings
import asdf
from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
import pandas as pd
import requests

HERE = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT = pathlib.Path(os.environ.get("ROMAN_SKY_ROOT", str(HERE.parents[2])))
WORK = HERE.parent / "work"
COMMON_DIR = PROJECT_ROOT / "agy" / "common"
if str(COMMON_DIR) not in sys.path:
    sys.path.insert(0, str(COMMON_DIR))

import crossval_registry as CV
import latent_check_agy as LC
import skydex_agy as SK
import phot_sersic_lib as PL
import sed_lib as SL

warnings.simplefilter("ignore")

RULES = json.loads((WORK / "rules_config.json").read_text(encoding="utf-8"))
EE = json.loads((WORK / "ee_fractions.json").read_text(encoding="utf-8"))
ORDER = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
UA = {"User-Agent": "roman-agy-research/1.0"}


def check_cutout_spike_or_artefact(cid: str, red_filts: list[str]) -> tuple[bool, str]:
    """Automated pixel QA for bright-star diffraction spikes, bad-edge strips, or hot-pixel singletons."""
    cut_dir = WORK / "cutouts_raw" / "cands_full"
    import importlib.util
    spec = importlib.util.spec_from_file_location("fp", str(HERE / "05_forced_phot_and_sersic.py"))
    fp_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fp_mod)

    # Also check bluer bands for bright off-center linear diffraction spikes whose chromatic fringes sweep across the aperture at longer wavelengths
    check_fs = list(dict.fromkeys(list(red_filts) + ["f087", "f106", "f129", "f158"]))
    red_set = set(red_filts)
    for flt in check_fs:
        im = fp_mod.build_stacked_cutout(cut_dir, cid, flt)
        if im is None:
            continue
        ny, nx = im.shape
        cy, cx = ny // 2, nx // 2
        if flt in red_set:
            core15 = im[cy - 7 : cy + 8, cx - 7 : cx + 8]
            if np.isfinite(core15).mean() < 0.85:
                return False, f"edge_gap_{flt}"
        sky_pix = im[np.isfinite(im)]
        mad = float(1.4826 * np.median(np.abs(sky_pix - np.median(sky_pix))))
        if mad <= 0:
            continue
        if flt in red_set:
            core5 = np.clip(np.nan_to_num(im[cy - 2 : cy + 3, cx - 2 : cx + 3]), 0.0, None)
            if core5.sum() > 0 and (core5.max() / core5.sum()) > 0.78:
                return False, f"single_pix_artefact_{flt}"
        # 3. Check linear diffraction-spike ridge extending across radii 8..32 px with high directional anisotropy
        yy, xx = np.mgrid[0:ny, 0:nx]
        rr = np.hypot(xx - cx, yy - cy)
        ang = np.degrees(np.arctan2(yy - cy, xx - cx)) % 180.0
        ann = (rr >= 8.0) & (rr <= 32.0) & np.isfinite(im)
        wedge_meds = []
        for a0 in range(0, 180, 12):
            da = np.minimum(np.abs(ang - a0), 180.0 - np.abs(ang - a0))
            w_pix = im[ann & (da <= 6.5)]
            if len(w_pix) >= 12:
                wedge_meds.append(float(np.median(w_pix)))
        thr_w = 3.2 if flt in red_set else 4.2
        if wedge_meds and (max(wedge_meds) - np.median(wedge_meds)) > thr_w * mad:
            return False, f"diffraction_spike_ridge_{flt}"
    return True, "clean_cutout"


def extract_l2_exposures_and_dither_check(cands_df: pd.DataFrame, used_visits_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Locate member L2 exposures via _asn.json + _wcs.asdf, measure per-exposure L2 aperture fluxes
    to compare Exposure 1 vs Exposures 2 & 3 of dithered visits, and run `latent_check_agy.py`!
    """
    sess = requests.Session()
    sess.headers.update(UA)
    import importlib.util
    spec = importlib.util.spec_from_file_location("fp", str(HERE / "05_forced_phot_and_sersic.py"))
    fp_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fp_mod)

    wcs_mem_cache = {}
    wcs_lock = threading.Lock()
    wcs_disk_dir = WORK / "wcs_l2_vet"
    wcs_disk_dir.mkdir(parents=True, exist_ok=True)

    def _fetch_l2_wcs(sprog: str, stem: str):
        with wcs_lock:
            if stem in wcs_mem_cache:
                return wcs_mem_cache[stem]
        fn = f"{stem}_wcs.asdf"
        p_ro = PROJECT_ROOT / "data" / "index" / "wcs" / fn
        p_1036 = WORK / "wcs_1036" / fn
        p_loc = wcs_disk_dir / fn
        raw = None
        for cand_p in (p_ro, p_1036, p_loc):
            if cand_p.exists() and cand_p.stat().st_size > 100:
                raw = cand_p.read_bytes()
                break
        if raw is None:
            wcs_key = f"roman/public/{sprog}/L2/{fn}"
            for att in range(4):
                try:
                    rw = PL.get_session().get(PL.BUCKET + wcs_key, timeout=45)
                    if rw.status_code == 404:
                        with wcs_lock:
                            wcs_mem_cache[stem] = None
                        return None
                    if rw.status_code == 200 and len(rw.content) > 100:
                        raw = rw.content
                        tmp_w = p_loc.with_suffix(f".{threading.get_ident()}.tmp")
                        tmp_w.write_bytes(raw)
                        tmp_w.replace(p_loc)
                        break
                except Exception:
                    if hasattr(PL._TLS, "sess"):
                        delattr(PL._TLS, "sess")
                    time.sleep(0.4 + att)
        if raw is None:
            return None
        try:
            af = asdf.open(io.BytesIO(raw))
            w = af["roman"]["wcs_l2"]
        except Exception:
            w = None
        with wcs_lock:
            wcs_mem_cache[stem] = w
        return w

    p1036_phot_p = WORK / "phot" / "merged_1036_l2_phot.csv"
    p1036_df = pd.read_csv(p1036_phot_p) if (p1036_phot_p.exists() and p1036_phot_p.stat().st_size > 10) else pd.DataFrame()

    meta_by_prog = {p: fp_mod.load_prog_meta(p) for p in cands_df["prog"].astype(str).unique()}
    det_rows = []
    dither_rows = []

    for r in cands_df.itertuples():
        cid = str(r.cid)
        prog = str(r.prog)
        cell = str(r.cell)
        ra, dec = float(r.ra), float(r.dec)
        mg = meta_by_prog[prog]
        mg = mg[(mg["cell"] == cell) & mg["filt"].isin(["f129", "f146", "f158", "f184", "f213"])]
        if len(used_visits_df) > 0:
            uv = set(used_visits_df[used_visits_df["cid"] == cid]["visit"].astype(str).str.zfill(14))
            if uv:
                mg_u = mg[mg["visit"].isin(uv)]
                if len(mg_u) > 0:
                    mg = mg_u
        mg = mg.sort_values("exptime", ascending=False).groupby("filt").head(2)

        cand_exps = []
        for rm in mg.itertuples():
            asn_key = rm.key.replace("/L4/", "/L3/").replace("_cat.parquet", "_asn.json")
            members = []
            for att in range(4):
                try:
                    resp = PL.get_session().get(PL.BUCKET + asn_key, timeout=60)
                    if resp.status_code == 200:
                        members = sorted(m["expname"].replace("_cal.asdf", "") for m in resp.json()["products"][0]["members"])
                    break
                except Exception:
                    if hasattr(PL._TLS, "sess"):
                        delattr(PL._TLS, "sess")
                    time.sleep(0.4 + att)
            if not members:
                continue

            # Group by exposure ID (e.g. r01084..._0001, _0002, _0003) and keep ALL 18 detectors for up to 5 exposures (always including exp 1, 2, 3!)
            by_exp: dict[str, list[str]] = {}
            for st_m in members:
                m_re = re.match(r"(r\d{19}_\d{4})_wfi\d\d_f\d{3}", st_m)
                if m_re:
                    by_exp.setdefault(m_re.group(1), []).append(st_m)
            exp_keys = sorted(by_exp.keys())
            chosen_exps = exp_keys[:4] + ([exp_keys[-1]] if len(exp_keys) > 4 else [])
            stems_to_check = [st_m for ek in chosen_exps for st_m in by_exp[ek]]

            def _check_stem(stem: str):
                m_re = re.match(r"(r(\d{5})\d{14}_\d{4})_wfi(\d\d)_(f\d{3})", stem)
                if not m_re:
                    return None
                exp_id, sp_raw, det_s, flt_s = m_re.groups()
                sprog = str(int(sp_raw))
                w = _fetch_l2_wcs(sprog, stem)
                if w is None:
                    return None
                try:
                    xd, yd = PL.wcs_sky2pix_newton(w, ra, dec)
                except Exception:
                    return None
                if not (12.0 <= xd < 4076.0 and 12.0 <= yd < 4076.0):
                    return None
                exp_num = int(exp_id.split("_")[-1])
                flx_l2 = err_l2 = np.nan
                cal_key = f"roman/public/{sprog}/L2/{stem}_cal.asdf"
                try:
                    cut_res = PL.l2_cutout_njy(cal_key, xd, yd, half=28)
                    if cut_res is not None:
                        ph_l2 = PL.cutout_forced_measure(cut_res[0], 28.0 + (xd - round(xd)), 28.0 + (yd - round(yd)), (0.20 / 0.11,), excl=8.0)
                        f_raw, e_raw, _, _, fv = ph_l2[0.20 / 0.11]
                        if fv >= 0.85 and np.isfinite(f_raw) and e_raw > 0:
                            flx_l2 = float(f_raw) / float(EE[flt_s][1])
                            err_l2 = float(e_raw) / float(EE[flt_s][1])
                except Exception:
                    pass
                return {
                    "id": cid, "prog": sprog, "exp": exp_id, "exp_num": exp_num,
                    "det": int(det_s), "filt": flt_s, "x": round(xd, 2), "y": round(yd, 2),
                    "flux_nJy": round(flx_l2, 2) if np.isfinite(flx_l2) else np.nan,
                    "err_nJy": round(err_l2, 2) if np.isfinite(err_l2) else np.nan,
                }

            with ThreadPoolExecutor(max_workers=18) as ex_w:
                for hit_d in ex_w.map(_check_stem, stems_to_check):
                    if hit_d is not None:
                        cand_exps.append(hit_d)

        # Also include any Program 1036 L2 red-band detections (F146, F213) for 1084 candidates!
        if prog == "1084" and len(p1036_df) > 0 and "exps_1036" in p1036_df.columns:
            sub36 = p1036_df[(p1036_df["cid"] == cid) & p1036_df["filt"].isin(["f146", "f213"])]
            for r36 in sub36.itertuples():
                for tok in str(r36.exps_1036).split(";"):
                    m36 = re.match(r"(r\d{19}_(\d{4})):wfi(\d\d)@([0-9.]+),([0-9.]+)", tok.strip())
                    if m36:
                        cand_exps.append({
                            "id": cid, "prog": "1036", "exp": m36.group(1), "exp_num": int(m36.group(2)),
                            "det": int(m36.group(3)), "filt": str(r36.filt),
                            "x": round(float(m36.group(4)), 2), "y": round(float(m36.group(5)), 2),
                            "flux_nJy": np.nan, "err_nJy": np.nan,
                        })
        det_rows.extend(cand_exps)

        # Summarise distinct detector pixel positions & Exposure 1 vs Exposure >=2 consistency
        pos_u = []
        for m in cand_exps:
            if not any(p[0] == m["det"] and abs(p[1] - m["x"]) < 8.0 and abs(p[2] - m["y"]) < 8.0 for p in pos_u):
                pos_u.append((m["det"], m["x"], m["y"]))
        e1 = [m for m in cand_exps if m["exp_num"] == 1 and np.isfinite(m["flux_nJy"]) and np.isfinite(m["err_nJy"]) and m["err_nJy"] > 0]
        e23 = [m for m in cand_exps if m["exp_num"] >= 2 and np.isfinite(m["flux_nJy"]) and np.isfinite(m["err_nJy"]) and m["err_nJy"] > 0]
        if e1 and e23:
            w1 = np.array([1.0 / (m["err_nJy"] ** 2) for m in e1])
            f1 = float(sum(m["flux_nJy"] * w for m, w in zip(e1, w1)) / w1.sum())
            s1 = float(1.0 / math.sqrt(w1.sum()))
            w2 = np.array([1.0 / (m["err_nJy"] ** 2) for m in e23])
            f23 = float(sum(m["flux_nJy"] * w for m, w in zip(e23, w2)) / w2.sum())
            s23 = float(1.0 / math.sqrt(w2.sum()))
            diff_sig = (f23 - f1) / math.hypot(s1, s23)
            # Latent signature: absent in exp 1 (f1/s1 < 1.5) and bright in exp 2&3 (diff_sig > 3.0)
            exp1_ok = not ((f1 / s1 < 1.5) and (diff_sig > 2.8))
        else:
            f1 = f23 = diff_sig = np.nan
            exp1_ok = len(pos_u) >= 2

        dither_rows.append({
            "id": cid,
            "n_l2_exposures": len(cand_exps),
            "n_distinct_det_pos": len(pos_u),
            "n_detectors": len({m["det"] for m in cand_exps}),
            "f_exp1_nJy": round(f1, 2) if np.isfinite(f1) else np.nan,
            "f_exp23_nJy": round(f23, 2) if np.isfinite(f23) else np.nan,
            "dither_exp23_minus_1_sig": round(diff_sig, 2) if np.isfinite(diff_sig) else np.nan,
            "dither_exp1_consistent": bool(exp1_ok and len(pos_u) >= 2),
        })

    det_df = pd.DataFrame(det_rows)
    dith_df = pd.DataFrame(dither_rows)
    vet_dir = WORK / "vetting"
    vet_dir.mkdir(parents=True, exist_ok=True)
    det_df.to_csv(vet_dir / "l2_member_detections.csv", index=False)
    if len(det_df) > 0:
        pairs_df, lat_sum = LC.check_detections(det_df)
        pairs_df.to_csv(vet_dir / "latent_predecessor_pairs.csv", index=False)
        dith_df = dith_df.merge(lat_sum, on="id", how="left")
    else:
        dith_df["overall_verdict"] = "NO_EXPOSURES"
    dith_df.to_csv(vet_dir / "latent_and_dither_summary.csv", index=False)
    return det_df, dith_df


def fetch_legacy_dr10_optical_forced(ra: float, dec: float) -> dict[str, tuple[float, float]]:
    """Fetch Legacy Survey DR10 (or northern BASS+MzLS DR9 at Dec > +32 deg) multi-band FITS cutout
    (g, r, i, z; 0.262''/px, nanomaggies) and measure 0.8'' radius forced aperture photometry in nJy!
    """
    out = {}
    for layer in ("ls-dr10", "ls-dr9"):
        url = f"https://www.legacysurvey.org/viewer/fits-cutout?ra={ra:.6f}&dec={dec:.6f}&layer={layer}&pixscale=0.262&size=64"
        try:
            r = requests.get(url, headers=UA, timeout=25)
            if r.status_code != 200 or len(r.content) < 2880:
                continue
            with fits.open(io.BytesIO(r.content)) as hdul:
                hdr = hdul[0].header
                data = np.asarray(hdul[0].data, dtype=float)
                bands_s = str(hdr.get("BANDS", ""))
                if data.ndim == 2:
                    bands = [str(hdr.get("BAND", "r"))]
                    data = data[None, :, :]
                else:
                    bands = list(bands_s) if len(bands_s) == data.shape[0] else [str(hdr.get(f"BAND{i}", "")) for i in range(data.shape[0])]
                w = WCS(hdr).celestial
                cx, cy = w.world_to_pixel_values(ra, dec)
                rad_px = 0.80 / 0.262
                for ib, b in enumerate(bands):
                    if b not in ("g", "r", "i", "z") or f"DECam_{b}" in out:
                        continue
                    plane = data[ib] * 3631.0
                    if np.isfinite(plane).mean() < 0.5 or np.nanmax(np.abs(plane)) == 0:
                        continue
                    ph = PL.cutout_forced_measure(plane, float(cx), float(cy), (rad_px,), excl=7.0)
                    fl, er, _, _, fv = ph[rad_px]
                    if fv >= 0.85 and np.isfinite(fl) and np.isfinite(er) and er > 0:
                        out[f"DECam_{b}"] = (float(fl), float(er))
        except Exception:
            pass
        if out:
            break
    return out


def query_irsa_euclid_and_wise(ra: float, dec: float) -> dict:
    """Query IRSA TAP for Euclid Q1 MER photometry and CatWISE2020 / AllWISE / Spitzer SEIP mid-IR fluxes."""
    res: dict[str, tuple[float, float]] = {}
    rad_euc = 0.8 / 3600.0
    try:
        rows_e = CV.tap_adql_csv(
            CV.IRSA_TAP,
            f"SELECT TOP 3 ra, dec, flux_vis_2fwhm_aper, fluxerr_vis_2fwhm_aper, "
            f"flux_y_2fwhm_aper, fluxerr_y_2fwhm_aper, flux_j_2fwhm_aper, fluxerr_j_2fwhm_aper, "
            f"flux_h_2fwhm_aper, fluxerr_h_2fwhm_aper "
            f"FROM euclid_q1_mer_catalogue "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_euc:.6f}))=1",
            timeout=20,
        )
        if rows_e:
            r0 = rows_e[0]
            # Euclid MER fluxes are in microJansky (uJy) -> multiply by 1000 for nJy!
            for tag, fc, ec in (
                ("Euclid_VIS.vis", "flux_vis_2fwhm_aper", "fluxerr_vis_2fwhm_aper"),
                ("Euclid_NISP.Y", "flux_y_2fwhm_aper", "fluxerr_y_2fwhm_aper"),
                ("Euclid_NISP.J", "flux_j_2fwhm_aper", "fluxerr_j_2fwhm_aper"),
                ("Euclid_NISP.H", "flux_h_2fwhm_aper", "fluxerr_h_2fwhm_aper"),
            ):
                if r0.get(fc) and r0.get(ec):
                    fv, ev = float(r0[fc]) * 1000.0, float(r0[ec]) * 1000.0
                    if np.isfinite(fv) and np.isfinite(ev) and ev > 0:
                        res[tag] = (fv, ev)
    except Exception:
        pass

    # Spitzer SEIP (IRSA TAP slphotdr4) IRAC 3.6 & 4.5 um aperture fluxes (uJy -> *1000 for nJy!)
    rad_seip = 1.8 / 3600.0
    try:
        rows_sp = CV.tap_adql_csv(
            CV.IRSA_TAP,
            f"SELECT TOP 2 objid, ra, dec, i1_f_ap2, i1_df_ap2, i2_f_ap2, i2_df_ap2 "
            f"FROM slphotdr4 "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_seip:.6f}))=1",
            timeout=20,
        )
        if rows_sp:
            sp0 = rows_sp[0]
            for tag_sp, fc_sp, ec_sp in (
                ("Spitzer_IRAC.I1", "i1_f_ap2", "i1_df_ap2"),
                ("Spitzer_IRAC.I2", "i2_f_ap2", "i2_df_ap2"),
            ):
                if sp0.get(fc_sp) and sp0.get(ec_sp):
                    f_sp = float(sp0[fc_sp]) * 1000.0
                    e_sp = max(float(sp0[ec_sp]) * 1000.0, 0.08 * abs(f_sp))
                    if np.isfinite(f_sp) and np.isfinite(e_sp) and e_sp > 0:
                        res[tag_sp] = (f_sp, e_sp)
    except Exception:
        pass

    # CatWISE2020 (VizieR II/365/catwise) within 2.5''
    try:
        cw = CV.vizier_cone_tsv("II/365/catwise", ra, dec, radius_arcsec=2.5, max_rows=3, timeout=18)
        if cw:
            c0 = cw[0]
            # W1mproPM, W2mproPM are Vega mags: W1_AB = W1_Vega + 2.699, W2_AB = W2_Vega + 3.339
            for b_key, m_col, e_col, vega_to_ab in (
                ("WISE_WISE.W1", "W1mproPM", "e_W1mproPM", 2.699),
                ("WISE_WISE.W2", "W2mproPM", "e_W2mproPM", 3.339),
            ):
                mv_s = c0.get(m_col, "")
                ev_s = c0.get(e_col, "")
                if mv_s:
                    m_ab = float(mv_s) + vega_to_ab
                    e_m = float(ev_s) if ev_s else 0.15
                    fl_njy = 10.0 ** (-0.4 * (m_ab - 31.4))
                    er_njy = fl_njy * max(0.10, e_m / 1.0857)
                    res[b_key] = (fl_njy, er_njy)
    except Exception:
        pass
    return res


def main() -> None:
    vet_dir = WORK / "vetting"
    vet_dir.mkdir(parents=True, exist_ok=True)

    p_ca = WORK / "phot" / "chanA_survivors_with_morph.csv"
    p_cb = WORK / "phot" / "chanB_survivors_with_morph.csv"
    ca_df = pd.read_csv(p_ca, dtype={"prog": str}) if p_ca.exists() else pd.DataFrame()
    cb_df = pd.read_csv(p_cb, dtype={"prog": str}) if p_cb.exists() else pd.DataFrame()
    if len(cb_df) > 0 and "pass_sersic" in cb_df.columns:
        cb_df = cb_df[cb_df["pass_sersic"]].reset_index(drop=True)

    print(f"[07_vet_survivors] entering Stage A3/B3 with {len(ca_df)} Channel A and {len(cb_df)} Channel B candidates", flush=True)

    all_cands = pd.concat(
        [
            ca_df.assign(_chan="A")[["cid", "prog", "cell", "ra", "dec", "_chan"]] if len(ca_df) else pd.DataFrame(),
            cb_df.assign(_chan="B")[["cid", "prog", "cell", "ra", "dec", "_chan"]] if len(cb_df) else pd.DataFrame(),
        ],
        ignore_index=True,
    )
    if len(all_cands) == 0:
        pd.DataFrame(columns=["cid", "prog", "ra", "dec", "drop", "z_phot"]).to_csv(vet_dir / "chanA_final_candidates.csv", index=False)
        pd.DataFrame(columns=["cid", "prog", "ra", "dec", "z_quies"]).to_csv(vet_dir / "chanB_final_candidates.csv", index=False)
        print("Zero Stage A2/B2 survivors to vet.", flush=True)
        return

    # Deduplicate any overlapping 1009 vs 1093 candidates within 0.6'' (keeping deeper 1009 entry)
    def _dedup_1009_1093(df_in: pd.DataFrame) -> pd.DataFrame:
        if len(df_in) < 2 or not ({"1009", "1093"} <= set(df_in["prog"].astype(str))):
            return df_in
        d09 = df_in[df_in["prog"].astype(str) == "1009"]
        keep_mask = []
        for row_i in df_in.itertuples():
            if str(row_i.prog) == "1093":
                cd = math.cos(math.radians(float(row_i.dec)))
                sep = np.hypot((d09["ra"].to_numpy("f8") - float(row_i.ra)) * cd, d09["dec"].to_numpy("f8") - float(row_i.dec)) * 3600.0
                if (sep <= 0.60).any():
                    keep_mask.append(False)
                    continue
            keep_mask.append(True)
        return df_in[keep_mask].reset_index(drop=True)

    ca_df = _dedup_1009_1093(ca_df)
    cb_df = _dedup_1009_1093(cb_df)
    all_cands = pd.concat(
        [
            ca_df.assign(_chan="A")[["cid", "prog", "cell", "ra", "dec", "_chan"]] if len(ca_df) else pd.DataFrame(),
            cb_df.assign(_chan="B")[["cid", "prog", "cell", "ra", "dec", "_chan"]] if len(cb_df) else pd.DataFrame(),
        ],
        ignore_index=True,
    )

    # 1. L2 member exposure lookup, Exposure 1 vs Exposure 2/3 dither check, and release-wide latent_check_agy.py (reusing cached rows when present)!
    vis_files = sorted(glob.glob(str(WORK / "phot" / "cands_full_part*_visits.parquet")))
    used_vis = pd.concat([pd.read_parquet(f, columns=["cid", "visit"]) for f in vis_files if os.path.getsize(f) > 0], ignore_index=True) if vis_files else pd.DataFrame()
    dith_cache_p = vet_dir / "latent_and_dither_summary.csv"
    pairs_cache_p = vet_dir / "latent_predecessor_pairs.csv"
    if dith_cache_p.exists() and dith_cache_p.stat().st_size > 20:
        old_dith = pd.read_csv(dith_cache_p)
        done_l2_ids = set(old_dith["id"].astype(str))
        todo_l2 = all_cands[~all_cands["cid"].astype(str).isin(done_l2_ids)].reset_index(drop=True)
        if len(todo_l2) > 0:
            old_pairs = pd.read_csv(pairs_cache_p) if (pairs_cache_p.exists() and pairs_cache_p.stat().st_size > 20) else pd.DataFrame()
            _, new_dith = extract_l2_exposures_and_dither_check(todo_l2, used_vis)
            new_pairs = pd.read_csv(pairs_cache_p) if pairs_cache_p.exists() else pd.DataFrame()
            pd.concat([old_pairs, new_pairs], ignore_index=True).drop_duplicates(["id", "exp", "back"], keep="last").to_csv(pairs_cache_p, index=False)
            dith_lat_df = pd.concat([old_dith, new_dith], ignore_index=True).drop_duplicates("id", keep="last")
            dith_lat_df.to_csv(dith_cache_p, index=False)
        else:
            dith_lat_df = old_dith
    else:
        _, dith_lat_df = extract_l2_exposures_and_dither_check(all_cands, used_vis)
    dith_map = dith_lat_df.set_index("id").to_dict(orient="index")
    pairs_all_df = pd.read_csv(pairs_cache_p) if (pairs_cache_p.exists() and pairs_cache_p.stat().st_size > 20) else pd.DataFrame()
    valid_pairs_count: dict[str, int] = {}
    if len(pairs_all_df) > 0:
        vp = pairs_all_df[~pairs_all_df["pair_verdict"].astype(str).isin(["EXP_NOT_IN_TIMELINE"]) & ~pairs_all_df["pair_verdict"].astype(str).str.startswith("ERROR")]
        valid_pairs_count = vp.groupby("id").size().to_dict()

    # 2. Full 58-Source Public Archive Cross-Validation + Live Skydex Index Match (reusing cached rows when present)!
    cv_dir = vet_dir / "crossval_56sources"
    cv_sum_p = cv_dir / "crossval_summary.csv"
    cv_det_p = cv_dir / "crossval_details.csv"
    if cv_sum_p.exists() and cv_sum_p.stat().st_size > 20:
        old_cv = pd.read_csv(cv_sum_p)
        done_cv_ids = set(old_cv["id"].astype(str))
        todo_cv = all_cands[~all_cands["cid"].astype(str).isin(done_cv_ids)].reset_index(drop=True)
        if len(todo_cv) > 0:
            old_det = pd.read_csv(cv_det_p) if (cv_det_p.exists() and cv_det_p.stat().st_size > 20) else pd.DataFrame()
            pos_todo = [(str(r.cid), float(r.ra), float(r.dec), "2026-11-15T00:00:00") for r in todo_cv.itertuples()]
            new_cv = CV.crossval_positions(pos_todo, cv_dir, radius_arcsec=5.0, run_coverage_py=True)
            new_det = pd.read_csv(cv_det_p) if (cv_det_p.exists() and cv_det_p.stat().st_size > 20) else pd.DataFrame()
            pd.concat([old_det, new_det], ignore_index=True).drop_duplicates().to_csv(cv_det_p, index=False)
            cv_df = pd.concat([old_cv, new_cv], ignore_index=True).drop_duplicates("id", keep="last")
            cv_df.to_csv(cv_sum_p, index=False)
        else:
            cv_df = old_cv
    else:
        pos_list = [(str(r.cid), float(r.ra), float(r.dec), "2026-11-15T00:00:00") for r in all_cands.itertuples()]
        cv_df = CV.crossval_positions(pos_list, cv_dir, radius_arcsec=5.0, run_coverage_py=True)
    cv_map = cv_df.set_index("id").to_dict(orient="index")
    sk_matches = SK.cone_match_many([(str(r.cid), float(r.ra), float(r.dec)) for r in all_cands.itertuples()], radius_arcsec=15.0)
    sk_matches.to_csv(vet_dir / "skydex_live_matches_15arcsec.csv", index=False)

    # Prefetch Legacy DR10 forced optical cutouts + IRSA Euclid/CatWISE in parallel across all candidates
    def _prefetch_ext(row_c):
        return (
            str(row_c.cid),
            fetch_legacy_dr10_optical_forced(float(row_c.ra), float(row_c.dec)),
            query_irsa_euclid_and_wise(float(row_c.ra), float(row_c.dec)),
        )

    ext_opt_map: dict[str, dict] = {}
    ext_irsa_map: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=8) as ex_p:
        for cid_p, ols_p, irs_p in ex_p.map(_prefetch_ext, list(all_cands.itertuples())):
            ext_opt_map[cid_p] = ols_p
            ext_irsa_map[cid_p] = irs_p

    # Load stacked photometry (with 1036 merged if present)
    st_p = WORK / "phot" / "cands_full_with1036_stack.parquet"
    if not st_p.exists():
        st_p = WORK / "phot" / "cands_full_stack.parquet"
    S_all = pd.read_parquet(st_p)

    # 3. Vet Channel A candidates
    ca_rules = RULES["channel_A"]
    ca_vetted_rows = []
    for r in ca_df.itertuples():
        cid = str(r.cid)
        ra, dec = float(r.ra), float(r.dec)
        g = S_all[S_all["cid"] == cid]
        red_fs = [t.filt for t in g.itertuples() if ORDER.index(t.filt) > ORDER.index(str(r.drop)) and (t.f2 / t.e2) >= 5.0]
        cut_ok, cut_note = check_cutout_spike_or_artefact(cid, red_fs)

        dl_info = dith_map.get(cid, {})
        lat_v = str(dl_info.get("overall_verdict", ""))
        n_fail_l = int(dl_info.get("n_fail_exposures", 0) or 0) if pd.notna(dl_info.get("n_fail_exposures", 0)) else 0
        b8_val = dl_info.get("brightest_pred_ab_8px", np.nan)
        lat_clean_a = (n_fail_l == 0) and (
            lat_v.startswith("PASS")
            or (lat_v == "INCOMPLETE_CHECK" and valid_pairs_count.get(cid, 0) >= 4 and (pd.isna(b8_val) or float(b8_val) >= 18.5))
        )
        lat_ok = lat_clean_a and bool(dl_info.get("dither_exp1_consistent", False)) and int(dl_info.get("n_distinct_det_pos", 0) or 0) >= 2

        # Archival optical forced photometry (Legacy DR10) + Euclid + WISE
        opt_ls = ext_opt_map.get(cid, {})
        irsa_ex = ext_irsa_map.get(cid, {})
        opt_veto_fail = False
        opt_notes = []
        for bk, (fl, er) in opt_ls.items():
            sn_o = fl / er
            opt_notes.append(f"{bk}:{sn_o:.1f}s")
            if sn_o >= 2.5:
                opt_veto_fail = True
        if "Euclid_VIS.vis" in irsa_ex:
            v_sn = irsa_ex["Euclid_VIS.vis"][0] / irsa_ex["Euclid_VIS.vis"][1]
            opt_notes.append(f"Euclid_VIS:{v_sn:.1f}s")
            if v_sn >= 2.5:
                opt_veto_fail = True

        # Check Gaia DR4 / Pan-STARRS1 / DES / NSC / Legacy / GALEX optical/UV detections in 57-source crossval within 1.2''
        cvi = cv_map.get(cid, {})
        opt_cv_sources = (
            "gaia_dr4_source",
            "vizier_ps1_dr1",
            "noirlab_des_dr2",
            "noirlab_ls_dr10",
            "vizier_legacy_dr9",
            "noirlab_nsc_dr2",
            "mast_galex_ais",
        )
        det_cv_p = vet_dir / "crossval_56sources" / "crossval_details.csv"
        if det_cv_p.exists() and det_cv_p.stat().st_size > 10:
            det_cv = pd.read_csv(det_cv_p)
            for src_k in opt_cv_sources:
                if str(cvi.get(src_k, "none")).startswith("found"):
                    sub_g = det_cv[(det_cv["id"] == cid) & (det_cv["source"] == src_k)]
                    for pl_s in sub_g["payload"]:
                        try:
                            js = json.loads(pl_s)
                            if float(js.get("sep_arcsec", 99.0)) < 1.2:
                                opt_veto_fail = True
                                opt_notes.append(f"{src_k}_match")
                                break
                        except Exception:
                            pass

        # Full multi-band SED fit (Roman r=0.20'' EE-corrected + Legacy DECam + Euclid + WISE)
        sed_filts, sed_flx, sed_err = [], [], []
        for t in g.itertuples():
            ee2 = float(EE[t.filt][1])
            sed_filts.append(t.filt.upper())
            sed_flx.append(float(t.f2) / ee2)
            sed_err.append(float(t.e2) / ee2)
        for bk, (fl, er) in opt_ls.items():
            svo_map = {"DECam_g": "CTIO_DECam.g", "DECam_r": "CTIO_DECam.r", "DECam_i": "CTIO_DECam.i", "DECam_z": "CTIO_DECam.z"}
            if bk in svo_map:
                sed_filts.append(svo_map[bk])
                sed_flx.append(fl)
                sed_err.append(er)
        for bk, (fl, er) in irsa_ex.items():
            sed_filts.append(bk)
            sed_flx.append(fl)
            sed_err.append(er)

        sed = SL.fit_sed_all_models(sed_filts, np.array(sed_flx), np.array(sed_err))
        dof_a = max(1, len(sed_filts) - 2)
        sed_ok = (
            sed.get("valid", False)
            and sed.get("z_best", 0.0) >= ca_rules["sed_z_best_min"]
            and sed.get("p_z_gt8", 0.0) >= ca_rules["sed_p_z_gt8_min"]
            and sed.get("dchi2_low6_minus_hi8", 0.0) >= ca_rules["sed_dchi2_lowz_min"]
            and sed.get("dchi2_dwarf_minus_hi8", 0.0) >= ca_rules["sed_dchi2_dwarf_min"]
            and (sed.get("chi2_hi8", np.inf) / dof_a) <= 4.0
        )

        # Skydex T-dwarf / prior candidate check within 2.0''
        sk_near = sk_matches[(sk_matches["query"] == cid) & (sk_matches["sep_arcsec"] <= 2.0)] if len(sk_matches) else pd.DataFrame()
        sk_str = ";".join(f"{x.finding_id}({x.sep_arcsec}'')" for x in sk_near.itertuples()) if len(sk_near) else "none"

        pass_all = cut_ok and lat_ok and (not opt_veto_fail) and sed_ok
        d = r._asdict()
        d.update({
            "cutout_qa": cut_note,
            "latent_verdict": lat_v,
            "dither_exp1_ok": dl_info.get("dither_exp1_consistent", False),
            "n_distinct_det_pos": dl_info.get("n_distinct_det_pos", 0),
            "optical_archival_notes": ",".join(opt_notes) if opt_notes else "no_ground_opt_cov",
            "optical_veto_pass": not opt_veto_fail,
            "z_phot": sed.get("z_best", np.nan),
            "z16": sed.get("z16", np.nan),
            "z84": sed.get("z84", np.nan),
            "p_z_gt8": round(sed.get("p_z_gt8", 0.0), 4),
            "chi2_hi8": round(sed.get("chi2_hi8", np.nan), 2),
            "z_low6": sed.get("z_low6", np.nan),
            "chi2_low6_dusty": round(sed.get("chi2_low6_dusty", np.nan), 2),
            "dchi2_lowz": round(sed.get("dchi2_low6_minus_hi8", np.nan), 2),
            "dwarf_best": sed.get("dwarf_best", ""),
            "chi2_dwarf": round(sed.get("chi2_dwarf", np.nan), 2),
            "dchi2_dwarf": round(sed.get("dchi2_dwarf_minus_hi8", np.nan), 2),
            "skydex_match_2arcsec": sk_str,
            "pass_stageA3_all": pass_all,
        })
        ca_vetted_rows.append(d)

    df_ca_all = pd.DataFrame(ca_vetted_rows)
    df_ca_all.to_csv(vet_dir / "chanA_stageA3_audit.csv", index=False)
    df_ca_fin = df_ca_all[df_ca_all["pass_stageA3_all"]].reset_index(drop=True) if len(df_ca_all) else pd.DataFrame()
    df_ca_fin.to_csv(vet_dir / "chanA_final_candidates.csv", index=False)
    print(f"[Channel A Stage A3] {len(df_ca_fin)}/{len(df_ca_all)} survive all 3 contaminant killers!", flush=True)

    # 4. Vet Channel B candidates
    cb_rules = RULES["channel_B"]
    cb_vetted_rows = []
    for r in cb_df.itertuples():
        cid = str(r.cid)
        ra, dec = float(r.ra), float(r.dec)
        g = S_all[S_all["cid"] == cid]
        cut_ok, cut_note = check_cutout_spike_or_artefact(cid, ["f158", "f184"])

        dl_info = dith_map.get(cid, {})
        lat_v = str(dl_info.get("overall_verdict", ""))
        n_fail_b = int(dl_info.get("n_fail_exposures", 0) or 0) if pd.notna(dl_info.get("n_fail_exposures", 0)) else 0
        b8_b = dl_info.get("brightest_pred_ab_8px", np.nan)
        lat_clean_b = (n_fail_b == 0) and (
            lat_v.startswith("PASS")
            or (lat_v == "INCOMPLETE_CHECK" and valid_pairs_count.get(cid, 0) >= 4 and (pd.isna(b8_b) or float(b8_b) >= 18.5))
        )
        lat_ok = lat_clean_b and int(dl_info.get("n_distinct_det_pos", 0) or 0) >= 2

        opt_ls = ext_opt_map.get(cid, {})
        irsa_ex = ext_irsa_map.get(cid, {})
        cvi = cv_map.get(cid, {})

        # Radio / X-ray AGN veto
        radio_hit = any(
            str(cvi.get(k, "none")).startswith("found")
            for k in ("astron_lotss_dr2", "vizier_radio_vlass_first", "cov_chandra_csc", "cov_xmm_xsa", "cov_erosita_dr1")
        )

        # WISE mid-IR dusty-starburst / hot-AGN check
        wise_dusty_fail = False
        wise_note = "WISE_undetected"
        f_ref_red = float(getattr(r, "f4_f213", np.nan))
        if not (np.isfinite(f_ref_red) and f_ref_red > 0):
            f_ref_red = float(getattr(r, "f4_f184", 100.0))
        m_ref_red = 31.4 - 2.5 * math.log10(max(f_ref_red, 1e-3))

        mid1_key = "WISE_WISE.W1" if "WISE_WISE.W1" in irsa_ex else ("Spitzer_IRAC.I1" if "Spitzer_IRAC.I1" in irsa_ex else None)
        mid2_key = "WISE_WISE.W2" if "WISE_WISE.W2" in irsa_ex else ("Spitzer_IRAC.I2" if "Spitzer_IRAC.I2" in irsa_ex else None)
        if mid1_key is not None:
            w1_f, _ = irsa_ex[mid1_key]
            m_w1 = 31.4 - 2.5 * math.log10(max(w1_f, 1e-3))
            c_red_w1 = m_ref_red - m_w1
            wise_note = f"{mid1_key.split('.')[-1]}_AB={m_w1:.2f}(F_red-MIR1={c_red_w1:.2f})"
            if c_red_w1 > 2.20:
                wise_dusty_fail = True
            if mid2_key is not None:
                w2_f, _ = irsa_ex[mid2_key]
                m_w2 = 31.4 - 2.5 * math.log10(max(w2_f, 1e-3))
                if (m_w1 - m_w2) > 0.50:
                    wise_dusty_fail = True
                    wise_note += f",MIR1-MIR2={m_w1-m_w2:.2f}_AGN"

        # Multi-band SED fit (Roman r=0.40'' EE-corrected + Legacy DECam + Euclid + WISE/Spitzer or CatWISE 3-sigma limit!)
        sed_filts, sed_flx, sed_err = [], [], []
        for t in g.itertuples():
            ee4 = float(EE[t.filt][2])
            ee2 = float(EE[t.filt][1])
            fl = (float(t.f4) / ee4) if (np.isfinite(t.f4) and t.e4 > 0) else (float(t.f2) / ee2)
            er = (float(t.e4) / ee4) if (np.isfinite(t.f4) and t.e4 > 0) else (float(t.e2) / ee2)
            sed_filts.append(t.filt.upper())
            sed_flx.append(fl)
            sed_err.append(er)
        for bk, (fl, er) in opt_ls.items():
            svo_map = {"DECam_g": "CTIO_DECam.g", "DECam_r": "CTIO_DECam.r", "DECam_i": "CTIO_DECam.i", "DECam_z": "CTIO_DECam.z"}
            if bk in svo_map:
                sed_filts.append(svo_map[bk])
                sed_flx.append(fl)
                sed_err.append(er)
        for bk, (fl, er) in irsa_ex.items():
            sed_filts.append(bk)
            sed_flx.append(fl)
            sed_err.append(er)
        if mid1_key is None:
            sed_filts.extend(["WISE_WISE.W1", "WISE_WISE.W2"])
            sed_flx.extend([0.0, 0.0])
            sed_err.extend([5500.0, 8500.0])

        sed = SL.fit_sed_all_models(sed_filts, np.array(sed_flx), np.array(sed_err))
        zq = sed.get("z_quies", np.nan)
        c2_q = sed.get("chi2_quies", np.inf)
        c2_zlt2 = sed.get("chi2_zlt2", np.inf)
        c2_star = sed.get("chi2_star", np.inf)
        c2_dsf = sed.get("chi2_dusty_sf_at_zquies", np.inf)

        sed_ok = (
            sed.get("valid", False)
            and cb_rules["sed_z_quies_min"] <= zq <= cb_rules["sed_z_quies_max"]
            and (c2_zlt2 - c2_q) >= cb_rules["sed_dchi2_zlt2_min"]
            and (c2_star - c2_q) >= cb_rules["sed_dchi2_star_min"]
            and (c2_q <= c2_dsf + 2.0)
        )
        sk_near = sk_matches[(sk_matches["query"] == cid) & (sk_matches["sep_arcsec"] <= 2.0)] if len(sk_matches) else pd.DataFrame()
        sk_str = ";".join(f"{x.finding_id}({x.sep_arcsec}'')" for x in sk_near.itertuples()) if len(sk_near) else "none"

        pass_all = cut_ok and lat_ok and (not radio_hit) and (not wise_dusty_fail) and sed_ok
        d = r._asdict()
        d.update({
            "cutout_qa": cut_note,
            "latent_verdict": lat_v,
            "n_distinct_det_pos": dl_info.get("n_distinct_det_pos", 0),
            "wise_note": wise_note,
            "radio_xray_hit": radio_hit,
            "z_quies": zq,
            "z16": sed.get("z16", np.nan),
            "z84": sed.get("z84", np.nan),
            "chi2_quies": round(c2_q, 2),
            "dchi2_vs_zlt2": round(c2_zlt2 - c2_q, 2),
            "dchi2_vs_dusty_sf": round(c2_dsf - c2_q, 2),
            "dchi2_vs_star": round(c2_star - c2_q, 2),
            "skydex_match_2arcsec": sk_str,
            "pass_stageB3_all": pass_all,
        })
        cb_vetted_rows.append(d)

    df_cb_all = pd.DataFrame(cb_vetted_rows)
    df_cb_all.to_csv(vet_dir / "chanB_stageB3_audit.csv", index=False)
    df_cb_fin = df_cb_all[df_cb_all["pass_stageB3_all"]].reset_index(drop=True) if len(df_cb_all) else pd.DataFrame()
    df_cb_fin.to_csv(vet_dir / "chanB_final_candidates.csv", index=False)
    print(f"[Channel B Stage B3] {len(df_cb_fin)}/{len(df_cb_all)} survive all quiescent & archive vetoes!", flush=True)


if __name__ == "__main__":
    main()
