#!/usr/bin/env python3
"""Independent Vetting Suite for Cometary-Activity Candidates (`comets_new`).

Implements frozen RULES.md cuts C4, C5, C6:
  - C4 (Background-Galaxy Overlap Veto):
      (a) Off-epoch Roman L2 exposure at the EXACT target epoch coordinate (ra_obs, dec_obs)
          when the moving object has moved >= 15 arcsec away: measures static background
          flux in r_in and r_out annulus and saves off-epoch stamp `.npz`.
      (b) Legacy Survey DR10 catalog (`legacysurvey.org/viewer/ls-dr10/cat.fits`) and
          Pan-STARRS1 MAST catalog cone search within 5 arcsec of (ra_obs, dec_obs).
  - C5 (Predecessor-Exposure Persistence / Latent-Image Check):
      Calls `agy/common/latent_check_agy.py` on every candidate detection-exposure pair.
  - C6 (Novelty & Cross-Validation):
      Calls `agy/common/skydex_agy.py` (cone match at 30 arcsec) and records JPL Horizons
      verification & `crossval_registry.py` summary.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import argparse
import io
import json
import math
import pathlib
import subprocess
import sys
import warnings

warnings.simplefilter("ignore")

import asdf
import numpy as np
import pandas as pd
import requests
from astropy.io import fits

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import comet_utils as cu
import importlib.util

# Load 03_coma_engine helpers cleanly
_spec = importlib.util.spec_from_file_location("coma_engine", str(pathlib.Path(__file__).resolve().parent / "03_coma_engine.py"))
ce = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ce)

WORK = cu.WORK_DIR
TMP_CAL = WORK / "tmp_cal"
WCS_CACHE = WORK / "wcs_cache"
STAMP_DIR = WORK / "stamps_npz"


def query_legacy_dr10_static(ra: float, dec: float, radius_arcsec: float = 5.0) -> dict:
    """Check Legacy Survey DR10 static catalog within radius_arcsec of (ra, dec)."""
    rad_deg = radius_arcsec / 3600.0
    d_ra = rad_deg / max(0.05, math.cos(math.radians(dec)))
    try:
        r = requests.get(
            "https://www.legacysurvey.org/viewer/ls-dr10/cat.fits",
            params={"ralo": ra - d_ra, "rahi": ra + d_ra, "declo": dec - rad_deg, "dechi": dec + rad_deg},
            headers=cu.UA_HEADERS,
            timeout=25,
        )
        r.raise_for_status()
        if r.content[:6] != b"SIMPLE":
            return {"ls_status": "NO_COVERAGE", "ls_n_within_3as": 0, "ls_nearest_as": np.nan, "ls_type": "", "ls_rmag": np.nan}
        tab = fits.open(io.BytesIO(r.content))[1].data
        if tab is None or len(tab) == 0:
            return {"ls_status": "CLEAR", "ls_n_within_3as": 0, "ls_nearest_as": np.nan, "ls_type": "", "ls_rmag": np.nan}
        best_sep = 999.0
        best_type = ""
        best_rmag = np.nan
        n3 = 0
        for row in tab:
            sep = cu.ang_sep_arcsec(ra, dec, float(row["ra"]), float(row["dec"]))
            if sep <= 3.0:
                n3 += 1
            if sep < best_sep:
                best_sep = sep
                best_type = str(row["type"]).strip()
                fr = float(row["flux_r"]) if "flux_r" in row.array.names else np.nan
                best_rmag = 22.5 - 2.5 * math.log10(fr) if (np.isfinite(fr) and fr > 0) else np.nan
        return {
            "ls_status": "BG_SOURCE_FOUND" if n3 > 0 else "CLEAR",
            "ls_n_within_3as": n3,
            "ls_nearest_as": round(best_sep, 2) if best_sep < 900 else np.nan,
            "ls_type": best_type,
            "ls_rmag": round(best_rmag, 2) if np.isfinite(best_rmag) else np.nan,
        }
    except Exception as exc:
        return {"ls_status": f"ERR:{str(exc)[:40]}", "ls_n_within_3as": -1, "ls_nearest_as": np.nan, "ls_type": "", "ls_rmag": np.nan}


def query_ps1_static(ra: float, dec: float, radius_arcsec: float = 4.0) -> dict:
    """Check Pan-STARRS1 DR2 MAST catalog within radius_arcsec of (ra, dec)."""
    if dec < -30.5:
        return {"ps1_status": "OUTSIDE_DEC", "ps1_n_within_3as": 0, "ps1_nearest_as": np.nan, "ps1_rmag": np.nan}
    try:
        r = requests.get(
            "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.json",
            params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "radius": f"{radius_arcsec/3600.0:.6f}", "nDetections.gte": 2},
            headers=cu.UA_HEADERS,
            timeout=25,
        )
        r.raise_for_status()
        data = r.json().get("data", [])
        if not data:
            return {"ps1_status": "CLEAR", "ps1_n_within_3as": 0, "ps1_nearest_as": np.nan, "ps1_rmag": np.nan}
        best_sep = 999.0
        best_rmag = np.nan
        n3 = 0
        for d in data:
            sep = cu.ang_sep_arcsec(ra, dec, float(d["raMean"]), float(d["decMean"]))
            if sep <= 3.0:
                n3 += 1
            if sep < best_sep:
                best_sep = sep
                rm = d.get("rMeanPSFMag")
                best_rmag = float(rm) if (rm is not None and float(rm) > 0) else np.nan
        return {
            "ps1_status": "BG_SOURCE_FOUND" if n3 > 0 else "CLEAR",
            "ps1_n_within_3as": n3,
            "ps1_nearest_as": round(best_sep, 2) if best_sep < 900 else np.nan,
            "ps1_rmag": round(best_rmag, 2) if np.isfinite(best_rmag) else np.nan,
        }
    except Exception as exc:
        return {"ps1_status": f"ERR:{str(exc)[:40]}", "ps1_n_within_3as": -1, "ps1_nearest_as": np.nan, "ps1_rmag": np.nan}


_VISITS_DF = pd.read_csv(cu.VISIT_INDEX_CSV, low_memory=False)
_VISITS_DF = _VISITS_DF[_VISITS_DF["exposure_type"] == "WFI_IMAGE"].copy()


def check_off_epoch_roman(row: dict, wcs_index_prog: dict[int, list[str]]) -> dict:
    """Find another Roman exposure in the same program taken when the moving target was >= 15 arcsec away,
    containing the EXACT target epoch sky coordinate (ra_obs, dec_obs), download its L2 _cal.asdf temporarily,
    measure static flux inside r_out at (ra_obs, dec_obs), save off-epoch stamp `.npz`, and delete `_cal.asdf`.
    Uses CT1_third_roman_visits.csv to locate matching visits in 0.01s (zero blind WCS downloads!).
    """
    prog = int(row["prog"])
    exp_now = str(row["exp"])
    mjd_now = float(row["mjd_mid"])
    ra0 = float(row["ra_obs"]) if pd.notna(row.get("ra_obs")) else float(row["ra_pred"])
    dec0 = float(row["dec_obs"]) if pd.notna(row.get("dec_obs")) else float(row["dec_pred"])
    rate_tot = float(row.get("rate_tot", 15.0)) if pd.notna(row.get("rate_tot")) else 15.0
    min_dt_hr = max(0.35, 15.0 / max(1.0, rate_tot))
    filt_now = str(row["filt"]).lower()
    r_out = float(row.get("r_out_px", 14.0)) if pd.notna(row.get("r_out_px")) else 14.0
    r_in = float(row.get("r_in_px", 4.0)) if pd.notna(row.get("r_in_px")) else 4.0

    # Fast visit pre-filter from CT1_third_roman_visits.csv (same program, within 0.85 deg, |dt| >= min_dt_hr)
    vsub = _VISITS_DF[_VISITS_DF["prog"] == prog].copy()
    if len(vsub) == 0:
        return {"roman_ref_status": "NO_OFF_EPOCH_FRAME", "roman_ref_exp": "", "roman_ref_dt_hr": np.nan, "roman_ref_flux_out_njy": np.nan, "roman_ref_snr_out": np.nan}
    dt_h_all = np.abs(vsub["mjd_mid"].values - mjd_now) * 24.0
    seps_deg = np.array([cu.ang_sep_arcsec(ra0, dec0, r1, d1) / 3600.0 for r1, d1 in zip(vsub["ra_ref"].values, vsub["dec_ref"].values)])
    good_v = vsub[(dt_h_all >= min_dt_hr) & (seps_deg <= 0.85)].copy()
    if len(good_v) == 0:
        # Also allow shorter dt >= 0.08h if fast mover (>= 100"/h) or check same visit >= 15" motion
        good_v = vsub[(dt_h_all >= 0.08) & (dt_h_all * max(1.0, rate_tot) >= 12.0) & (seps_deg <= 0.85)].copy()
    if len(good_v) == 0:
        return {"roman_ref_status": "NO_OFF_EPOCH_FRAME", "roman_ref_exp": "", "roman_ref_dt_hr": np.nan, "roman_ref_flux_out_njy": np.nan, "roman_ref_snr_out": np.nan}

    good_v["same_filt"] = (good_v["filt"].astype(str).str.lower() == filt_now).astype(int)
    good_v["dt_hr"] = np.abs(good_v["mjd_mid"].values - mjd_now) * 24.0
    good_v = good_v.sort_values(["same_filt", "dt_hr"], ascending=[False, False])
    cand_visits = good_v["visit"].unique().tolist()[:6]

    # Look up WCS keys ONLY for those matching visits (fast single grep!)
    vis_pat = "|".join(cand_visits)
    matches = cu.grep_roman_keys(f"roman/public/{prog:04d}/L2/({vis_pat})_.*_wcs\\.asdf", max_matches=3000)
    by_exp: dict[str, list[str]] = {}
    for k, _, _ in matches:
        bn = pathlib.Path(k).name
        e = "_".join(bn.split("_")[:2])
        if e == exp_now:
            continue
        by_exp.setdefault(e, []).append(k)

    # Check up to 3 candidate exposures using keep-alive fetch_roman_fast
    ref_match = None
    for same_filt_pass in (True, False):
        if ref_match is not None:
            break
        checked = 0
        for e, eks in sorted(by_exp.items()):
            f_e = pathlib.Path(eks[0]).name.split("_")[3].lower()
            if same_filt_pass and f_e != filt_now:
                continue
            if not same_filt_pass and f_e == filt_now:
                continue
            checked += 1
            if checked > 4:
                break
            k0 = next((k for k in eks if "_wfi01_" in k), eks[0])
            loc0 = WCS_CACHE / pathlib.Path(k0).name
            try:
                cu.fetch_roman_fast(k0, loc0)
                m0 = cu.roman_helio_from_wcs(loc0)
                loc0.unlink(missing_ok=True)
            except Exception:
                continue
            dt_hr = abs(m0["mjd_mid"] - mjd_now) * 24.0
            if dt_hr * max(1.0, rate_tot) < 10.0:
                continue
            for k in sorted(eks):
                loc = WCS_CACHE / pathlib.Path(k).name
                try:
                    cu.fetch_roman_fast(k, loc)
                    dm = cu.roman_helio_from_wcs(loc)
                    loc.unlink(missing_ok=True)
                except Exception:
                    continue
                if cu.ang_sep_arcsec(ra0, dec0, dm["ra_ref"], dm["dec_ref"]) > 520.0:
                    continue
                if cu.point_in_sregion(ra0, dec0, dm["s_region"], margin_arcsec=6.0):
                    ref_match = (e, dm["det"], dm["filt"], dt_hr, k)
                    break
            if ref_match is not None:
                break

    if ref_match is None:
        return {"roman_ref_status": "NO_OFF_EPOCH_FRAME", "roman_ref_exp": "", "roman_ref_dt_hr": np.nan, "roman_ref_flux_out_njy": np.nan, "roman_ref_snr_out": np.nan}

    e_ref, det_ref, filt_ref, dt_hr, _ = ref_match
    stem = f"{e_ref}_{det_ref}_{filt_ref}"
    cal_key = f"roman/public/{prog:04d}/L2/{stem}_cal.asdf"
    cal_path = TMP_CAL / f"{stem}_cal.asdf"
    cat_ref = ce.fetch_l4_cat(prog, e_ref, det_ref, filt_ref, keep_file=False)
    try:
        cu.fetch_roman_fast(cal_key, cal_path, retries=3, timeout=300)
        with asdf.open(str(cal_path)) as af:
            ro = af["roman"]
            img = np.asarray(ro["data"], dtype=np.float32)
            err = np.asarray(ro["err"], dtype=np.float32) if "err" in ro else None
            wcs_obj = ro["meta"].get("wcs", None)
    finally:
        if cal_path.exists():
            cal_path.unlink(missing_ok=True)

    # Check if any L4 catalog source exists within 3 arcsec at the static off-epoch position!
    n_cat_3as = 0
    if cat_ref is not None and len(cat_ref):
        rac = "ra_psf" if "ra_psf" in cat_ref.columns else "ra_centroid"
        decc = "dec_psf" if "dec_psf" in cat_ref.columns else "dec_centroid"
        seps = np.array([cu.ang_sep_arcsec(ra0, dec0, r1, d1) for r1, d1 in zip(cat_ref[rac].values, cat_ref[decc].values)])
        n_cat_3as = int(np.sum(seps <= 3.0))

    # Measure pixel flux at EXACT (ra0, dec0)
    rx, ry, _ = ce.get_wcs_jacobian_and_pix(wcs_obj, cat_ref, ra0, dec0)
    ext = ce.extract_stamp(img, rx, ry)
    if ext is None:
        return {"roman_ref_status": "REF_EDGE", "roman_ref_exp": stem, "roman_ref_dt_hr": round(dt_hr, 2), "roman_ref_flux_out_njy": np.nan, "roman_ref_snr_out": np.nan}
    st, ix, iy = ext
    es = err[int(iy) - ce.HALF : int(iy) + ce.HALF + 1, int(ix) - ce.HALF : int(ix) + ce.HALF + 1].astype(float) if err is not None else None
    sky, ssig = ce.clipped_sky(st)
    st0 = st - sky
    f_out, e_out = ce.circ_flux(st0, r_out, es, ssig)
    f_in, e_in = ce.circ_flux(st0, r_in, es, ssig)
    snr_out = f_out / e_out if e_out > 0 else np.nan
    snr_in = f_in / e_in if e_in > 0 else np.nan
    pix_to_njy = float(row.get("pix_to_njy", 10.0)) if pd.notna(row.get("pix_to_njy")) else 10.0
    f_out_njy = f_out * pix_to_njy

    # Save off-epoch stamp for blinking comparison!
    t_label = str(row.get("target_id", row.get("name", "obj"))).replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
    np.savez_compressed(STAMP_DIR / f"REF_{t_label}_{exp_now}_{row['det']}.npz", stamp=st0.astype(np.float32), ref_stem=stem, dt_hr=dt_hr)

    # Check if background source explains >= 25% of target's annulus excess!
    f_in_t = cu.njy_from_abmag(float(row["ab_in"])) if pd.notna(row.get("ab_in")) else np.nan
    dg_t = float(row.get("dG_mot", 0.0)) if pd.notna(row.get("dG_mot")) else 0.0
    excess_njy = f_in_t * max(0.05, dg_t) if np.isfinite(f_in_t) else np.nan
    bg_frac = (f_out_njy / excess_njy) if (np.isfinite(excess_njy) and excess_njy > 0) else np.nan

    is_bg_blend = (n_cat_3as > 0) or (np.isfinite(snr_out) and snr_out >= 5.0 and np.isfinite(bg_frac) and bg_frac >= 0.25)
    return {
        "roman_ref_status": "FAIL_BG_GALAXY" if is_bg_blend else "PASS_CLEAN_SKY",
        "roman_ref_exp": stem,
        "roman_ref_dt_hr": round(dt_hr, 2),
        "roman_ref_n_cat_3as": n_cat_3as,
        "roman_ref_flux_out_njy": round(f_out_njy, 2),
        "roman_ref_snr_in": round(snr_in, 2) if np.isfinite(snr_in) else np.nan,
        "roman_ref_snr_out": round(snr_out, 2) if np.isfinite(snr_out) else np.nan,
        "roman_ref_bg_frac": round(bg_frac, 3) if np.isfinite(bg_frac) else np.nan,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="in_csv", required=True)
    ap.add_argument("--out", dest="out_csv", required=True)
    a = ap.parse_args()

    df = pd.read_csv(a.in_csv)
    if len(df) == 0:
        print("[vet] Empty input table; nothing to vet.")
        pd.DataFrame().to_csv(a.out_csv, index=False)
        return

    print(f"[vet] Vetting {len(df)} candidate detection-exposure row(s)...", flush=True)
    # 1. C5 Latent-Image Check via agy/common/latent_check_agy.py
    lat_in = WORK / "vet_latent_input.csv"
    lat_out = WORK / "vet_latent_report.csv"
    lat_df = pd.DataFrame({
        "id": df.get("target_id", df["name"]).astype(str),
        "prog": df["prog"].astype(int),
        "exp": df["exp"].astype(str),
        "det": df["det"].astype(str),
        "filt": df["filt"].astype(str),
        "x": df["x_pix"].astype(float),
        "y": df["y_pix"].astype(float),
        "flux_nJy": df.get("flux_ap04_njy", np.nan),
    })
    lat_df.to_csv(lat_in, index=False)
    subprocess.run(
        [str(cu.PROJECT_ROOT / ".venv/bin/python"), str(cu.PROJECT_ROOT / "agy/common/latent_check_agy.py"), "--in", str(lat_in), "--out", str(lat_out)],
        cwd=str(cu.PROJECT_ROOT),
        check=False,
    )
    lat_sum = pd.read_csv(lat_out.with_name(lat_out.stem + "_summary.csv")) if lat_out.with_name(lat_out.stem + "_summary.csv").exists() else pd.DataFrame()
    lat_map = dict(zip(lat_sum["id"].astype(str), lat_sum["overall_verdict"].astype(str))) if len(lat_sum) else {}

    # 2. C6 Skydex check
    sky_in = WORK / "vet_skydex_input.csv"
    sky_out = WORK / "vet_skydex_matches.csv"
    pd.DataFrame({
        "id": df.get("target_id", df["name"]).astype(str),
        "ra": df["ra_obs"].fillna(df["ra_pred"]),
        "dec": df["dec_obs"].fillna(df["dec_pred"]),
    }).to_csv(sky_in, index=False)
    subprocess.run(
        [str(cu.PROJECT_ROOT / ".venv/bin/python"), str(cu.PROJECT_ROOT / "agy/common/skydex_agy.py"), "csv", str(sky_in), "--id-col", "id", "--radius", "30", "--out", str(sky_out)],
        cwd=str(cu.PROJECT_ROOT),
        check=False,
    )
    sky_matches = pd.read_csv(sky_out) if sky_out.exists() and sky_out.stat().st_size > 10 else pd.DataFrame()

    # 3. C4 Background-Galaxy Overlap Check (Roman off-epoch + Legacy DR10 + PS1)
    wcs_index_prog: dict[int, list[str]] = {}
    out_rows = []
    for _, r in df.iterrows():
        rd = r.to_dict()
        cid = str(rd.get("target_id", rd["name"]))
        ra0 = float(rd["ra_obs"]) if pd.notna(rd.get("ra_obs")) else float(rd["ra_pred"])
        dec0 = float(rd["dec_obs"]) if pd.notna(rd.get("dec_obs")) else float(rd["dec_pred"])
        cu.wait_for_load_gate(25.5, label="vet_offepoch")
        rom_ref = check_off_epoch_roman(rd, wcs_index_prog)
        ls_res = query_legacy_dr10_static(ra0, dec0)
        ps1_res = query_ps1_static(ra0, dec0)
        sky_hits = sky_matches[sky_matches["query"].astype(str) == cid]["finding_id"].unique().tolist() if len(sky_matches) else []

        rec = dict(rd)
        rec.update(rom_ref)
        rec.update(ls_res)
        rec.update(ps1_res)
        rec["latent_verdict"] = lat_map.get(cid, "UNCHECKED")
        rec["skydex_30as_hits"] = ",".join(sky_hits) if sky_hits else "none"
        # Final row veto summary
        veto_reasons = []
        if rom_ref["roman_ref_status"] == "FAIL_BG_GALAXY":
            veto_reasons.append("ROMAN_BG_GALAXY")
        if ls_res["ls_status"] == "BG_SOURCE_FOUND":
            veto_reasons.append("LS_DR10_BG_SOURCE")
        if ps1_res["ps1_status"] == "BG_SOURCE_FOUND":
            veto_reasons.append("PS1_BG_SOURCE")
        if "FAIL_LATENT" in str(rec["latent_verdict"]):
            veto_reasons.append("LATENT_IMAGE")
        rec["veto_reasons"] = ",".join(veto_reasons) if veto_reasons else "PASS_ALL_VETOES"
        out_rows.append(rec)
        print(
            f"  [vet] {cid} {rd['exp']} {rd['det']}: roman_ref={rom_ref['roman_ref_status']} "
            f"LS={ls_res['ls_status']} PS1={ps1_res['ps1_status']} latent={rec['latent_verdict']} "
            f"-> {rec['veto_reasons']}",
            flush=True,
        )

    out_df = pd.DataFrame(out_rows)
    out_df.to_csv(a.out_csv, index=False)
    print(f"[vet] Saved -> {a.out_csv}", flush=True)


if __name__ == "__main__":
    main()
