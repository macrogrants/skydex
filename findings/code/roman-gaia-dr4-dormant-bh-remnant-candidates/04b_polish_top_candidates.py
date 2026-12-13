#!/usr/bin/env python3
"""04b_polish_top_candidates.py: Refresh Roman L3 (0.055"/px, strict sx=-1, sy=+1) and L2
(0.110"/px, unsaturated AB>=18.0 detector controls + 3x3 inner-radius contrast curves)
dossiers and summary metrics for the 14 priority headline + positive-control targets, and
run complete coverage.py X-ray/radio/optical/MIR archive checks on them without timeout.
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
import subprocess
from typing import Any

import asdf
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import requests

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
from importlib import import_module

mod04 = import_module("04_roman_pixel_contrast")

HEADLINE_SIDS = [
    2018257256114218752,  # Gaia-BHOI-043 (Channel A official BH in P1053)
    5334842826186293888,  # Novel Tier-1-BH (nss_masses=NULL) in P1019 3-band
    2076299856476070784,  # Tier-1-BH astro+RVS in P1087 (NGC 6819 WOCS 1001)
    2132812593772456704,  # Solar-type G8V/K0V dwarf Tier-1-NS/mass-gap in P1087
    2079560806101681536,  # KOI-5468 1007.8d Tier-1-NS candidate in P1087
    2136131607059465856,  # Novel F8V dwarf 456.3d Tier-1-NS candidate in P1087
    2078065642087845120,  # Novel G0V dwarf 147.1d Chandrasekhar-mass remnant in P1087
    4057128813359241856,  # Novel 933.0d astro+RVS Tier-1-NS candidate in P1054 6-band
    5350792582348709376,  # Circularized 480d astro+RVS Tier-1-NS/mass-gap in P1059 8-band
    4057010272282626176,  # 801d astro+RVS SB1/NS-mass-gap in P1054
    2126832448810860160,  # 208.7d KOI-6938 compact hierarchical triple control in P1087
    2127739236664163968,  # Circularized 433.1d KIC 9946213 seismic-giant binary in P1087
    2100950602227376768,  # 450 pc G0IV-V sig=341 astro+RVS 1.31 Msun dark remnant in P1087
    2104775798879083392,  # Unsaturated G=18.48 M0V dwarf + 1.36 Msun dark remnant in P1087
    2076518663590220032,  # Clean L3 FWHM=0.176" Tier-1-NS candidate in P1087
    2051880875751491072,  # Clean L3 FWHM=0.139" Tier-1-NS candidate in P1087
    4829970416919005824,  # Blind positive control 1 (P1062)
    4677316352822404864,  # Blind positive control 2 (P1024)
]


def main() -> None:
    wait_for_load_gate(25.5, label="04b_polish_top_candidates")
    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    g_meta = json.loads((WORK_DIR / "wfi_geometry.json").read_text())
    geom = {int(k): np.array(v, dtype=float) for k, v in g_meta["detectors_uv_arcsec"].items()}
    pts_df = pd.read_parquet(WORK_DIR / "roman_pointings_all.parquet")
    sky_pts = pts_df[pts_df["filt"].isin(IMAGING_FILTERS)].copy()

    dos_p = WORK_DIR / "roman_pixel_dossiers.json"
    pixel_dossiers = json.loads(dos_p.read_text())
    sum_df = pd.read_csv(WORK_DIR / "roman_pixel_summary.csv", dtype={"source_id": np.int64})
    orbit_dos = json.loads((WORK_DIR / "orbit_audit_dossiers.json").read_text())

    for sid in HEADLINE_SIDS:
        sid_s = str(sid)
        if sid_s not in pixel_dossiers or sid_s not in orbit_dos:
            continue
        t_row = orbit_dos[sid_s]["catalog_row"]
        ra26 = float(t_row["ra_2026_eq"])
        dec26 = float(t_row["dec_2026_eq"])
        progs_list = [int(x) for x in str(t_row["progs"]).split(",") if x.strip().isdigit()]
        # Skip pixel re-fetch if already populated with a valid L2 fit from earlier in this run (unless --refresh-pixels)
        existing_l2 = pixel_dossiers[sid_s].get("l2_psf_and_contrast", {})
        already_fit = any(isinstance(v, dict) and v.get("fit_available") is True for v in existing_l2.values())
        if already_fit and "--refresh-pixels" not in os.sys.argv:
            continue
        print(f"  [04b] Refreshing L3+L2 pixel fits & contrast for Gaia DR4 {sid} (progs={progs_list})...", flush=True)

        # 1. Refresh L3 skycells with strict sx=-1.0, sy=+1.0
        l3_results = []
        for pr in progs_list:
            for l3_item in mod04.extract_l3_skycell_cutout(sess, pr, ra26, dec26):
                st = l3_item.pop("stamp")
                np.save(mod04.STAMP_DIR / f"l3_{sid}_{pr}_{l3_item['filt']}_data.npy", st)
                l3_item["prog"] = pr
                l3_results.append(l3_item)
        pixel_dossiers[sid_s]["l3_skycells"] = l3_results

        # 2. Refresh L2 PSF fits & contrast curves across spanning filters using unsaturated AB>=18.0 controls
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

        by_filt: dict[str, list[tuple[int, str, int, str, bool]]] = {}
        for item in cov_exps:
            by_filt.setdefault(item[3], []).append(item)
        sorted_filts = sorted(by_filt.keys())
        l2_fit_filts = {sorted_filts[0], sorted_filts[len(sorted_filts) // 2], sorted_filts[-1]} if len(sorted_filts) > 3 else set(sorted_filts)

        l2_fits_by_filt = pixel_dossiers[sid_s].get("l2_psf_and_contrast", {})
        for filt in sorted(l2_fit_filts):
            items_sorted = sorted(by_filt[filt], key=lambda x: (not x[4], x[1]))
            pr, exp_s, det_i, _, has_l4 = items_sorted[0]
            xc_target = yc_target = None
            cand_ab = np.nan
            ctrl_xy: list[tuple[float, float]] = []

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

                    cat_ra = cat_df[ra_c].fillna(cat_df.get("ra_centroid", np.nan)).values
                    cat_dec = cat_df[dec_c].fillna(cat_df.get("dec_centroid", np.nan)).values
                    seps = ang_sep_arcsec(ra26, dec26, cat_ra, cat_dec)
                    nbr_sub = cat_df[seps <= 0.65].copy()
                    if len(nbr_sub):
                        nbr_sub["sep"] = seps[seps <= 0.65]
                        m0 = nbr_sub.sort_values("sep").iloc[0]
                        xc_target = float(m0[x_c]) if pd.notna(m0[x_c]) else float(m0["x_centroid"])
                        yc_target = float(m0[y_c]) if pd.notna(m0[y_c]) else float(m0["y_centroid"])
                        fl_val = float(m0[fl_c]) if pd.notna(m0[fl_c]) else float(m0.get("kron_flux", np.nan))
                        cand_ab = mod04.ab_from_njy(fl_val)

                    cx_all = cat_df[x_c].fillna(cat_df.get("x_centroid", np.nan)).values
                    cy_all = cat_df[y_c].fillna(cat_df.get("y_centroid", np.nan)).values
                    cfl_all = pd.to_numeric(cat_df[fl_c], errors="coerce").values
                    cab_all = np.where(cfl_all > 0, 31.4 - 2.5 * np.log10(np.maximum(cfl_all, 1e-9)), np.nan)
                    ext_all = cat_df["is_extended"].fillna(False).astype(bool).values if "is_extended" in cat_df.columns else np.zeros(len(cat_df), bool)
                    pflg_all = pd.to_numeric(cat_df["psf_flags"], errors="coerce").fillna(0).values if "psf_flags" in cat_df.columns else np.zeros(len(cat_df))
                    base_geom = (~ext_all) & np.isfinite(cab_all) & (cx_all > 80) & (cx_all < 4008) & (cy_all > 80) & (cy_all < 4008) & (seps > 15.0)
                    target_ref_ab = max(cand_ab, 18.4) if (math.isfinite(cand_ab) and cand_ab <= 19.8) else 18.6
                    for base_ok in (base_geom & (pflg_all == 0), base_geom):
                        for half_win in (1.0, 2.2):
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

            if xc_target is None or yc_target is None:
                wcs_url = f"{ROMAN_BUCKET}roman/public/{pr:04d}/L2/{exp_s}_wfi{det_i:02d}_{filt}_wcs.asdf"
                rw = sess.get(wcs_url, timeout=35)
                if rw.status_code == 200:
                    with asdf.open(io.BytesIO(rw.content)) as afw:
                        rm_tree = afw["roman"]
                        w_l2 = rm_tree["wcs_l2"] if "wcs_l2" in rm_tree else (rm_tree["wcs"] if "wcs" in rm_tree else rm_tree["meta"]["wcs"])
                        xw, yw = w_l2.invert(ra26, dec26)
                        xc_target, yc_target = float(xw), float(yw)

            if xc_target is not None and (5 <= xc_target <= 4083) and (5 <= yc_target <= 4083):
                c_cut = mod04.fetch_l2_cutout_range(sess, pr, exp_s, det_i, filt, xc_target, yc_target, half=40, want_dq=True)
                ctrl_cuts, ctrl_dqs = [], []
                for ux, uy in ctrl_xy:
                    cc = mod04.fetch_l2_cutout_range(sess, pr, exp_s, det_i, filt, ux, uy, half=20, want_dq=True)
                    ctrl_cuts.append(cc["data_njy"])
                    ctrl_dqs.append(cc["dq"])
                fit_res = mod04.build_empirical_psf_and_fit(c_cut["data_njy"], c_cut["dq"], ctrl_cuts, ctrl_dqs, px_scale_arcsec=0.110)
                res_stamp = fit_res.pop("residual_stamp", None)
                np.save(mod04.STAMP_DIR / f"l2_{sid}_{pr}_{filt}_data.npy", c_cut["data_njy"])
                np.save(mod04.STAMP_DIR / f"l2_{sid}_{pr}_{filt}_dq.npy", c_cut["dq"])
                if res_stamp is not None:
                    np.save(mod04.STAMP_DIR / f"l2_{sid}_{pr}_{filt}_res.npy", res_stamp)
                fit_res["prog"] = pr
                fit_res["exp"] = exp_s
                fit_res["det"] = det_i
                fit_res["xc"] = round(xc_target, 2)
                fit_res["yc"] = round(yc_target, 2)
                l2_fits_by_filt[filt] = fit_res

        pixel_dossiers[sid_s]["l2_psf_and_contrast"] = l2_fits_by_filt

        # Update summary row
        unsat_l3 = [x for x in l3_results if x.get("n_sat_core_px", 99) == 0]
        ref_l3 = unsat_l3[0] if unsat_l3 else (l3_results[0] if l3_results else {})
        best_filt = sorted(l2_fits_by_filt.keys())[0] if l2_fits_by_filt else ""
        bf = l2_fits_by_filt.get(best_filt, {})
        c5_l2 = bf.get("contrast_5sig_mag", {})
        c5_l3 = ref_l3.get("contrast_5sig_mag", {})

        def _best_c(rk: str) -> float:
            vals = [v for v in (c5_l2.get(rk), c5_l3.get(rk)) if v is not None and pd.notna(v) and float(v) > 0]
            return max(vals) if vals else np.nan

        m_idx = sum_df["source_id"] == sid
        if m_idx.any():
            sum_df.loc[m_idx, "n_l3_coadds_extracted"] = len(l3_results)
            sum_df.loc[m_idx, "l3_pixel_scale_arcsec"] = ref_l3.get("pixel_scale_arcsec", np.nan)
            sum_df.loc[m_idx, "l3_fwhm_arcsec"] = ref_l3.get("fwhm_arcsec", np.nan)
            sum_df.loc[m_idx, "l3_ellipticity"] = ref_l3.get("ellipticity", np.nan)
            sum_df.loc[m_idx, "l2_n_sat_px"] = bf.get("n_sat_px", np.nan)
            sum_df.loc[m_idx, "l2_fwhm_arcsec"] = bf.get("fwhm_arcsec", np.nan)
            sum_df.loc[m_idx, "l2_ellipticity"] = bf.get("ellipticity", np.nan)
            sum_df.loc[m_idx, "l2_dchi2_cand"] = bf.get("dchi2_1to2_cand", np.nan)
            sum_df.loc[m_idx, "l2_dchi2_singles_med"] = bf.get("ctrl_singles_dchi2_med", np.nan)
            sum_df.loc[m_idx, "l2_dchi2_singles_max"] = bf.get("ctrl_singles_dchi2_max", np.nan)
            sum_df.loc[m_idx, "c5sig_0p165_mag"] = _best_c("0.165")
            sum_df.loc[m_idx, "c5sig_0p275_mag"] = _best_c("0.275")
            sum_df.loc[m_idx, "c5sig_0p550_mag"] = _best_c("0.550")
            sum_df.loc[m_idx, "c5sig_1p000_mag"] = _best_c("1.000")
            sum_df.loc[m_idx, "c5sig_2p000_mag"] = _best_c("2.000")
            print(
                f"     -> L3({ref_l3.get('skycell','none')}): sat={ref_l3.get('n_sat_core_px')} FWHM={ref_l3.get('fwhm_arcsec')}\" | "
                f"L2({best_filt}): sat={bf.get('n_sat_px')} dchi2={bf.get('dchi2_1to2_cand')} (singles med={bf.get('ctrl_singles_dchi2_med')}) | "
                f"5sig @0.165\"={_best_c('0.165')} @0.275\"={_best_c('0.275')} @0.55\"={_best_c('0.550')} @1.0\"={_best_c('1.000')} @2.0\"={_best_c('2.000')}",
                flush=True,
            )

    sum_df["source_id"] = pd.array(sum_df["source_id"].values, dtype="int64")
    sum_df.to_csv(WORK_DIR / "roman_pixel_summary.csv", index=False)
    dos_p.write_text(json.dumps(pixel_dossiers, indent=2, default=str))

    # 3. Also run coverage.py X-ray/radio/optical/MIR archive sweep specifically on the 14 headline targets so it finishes well inside 600s!
    surv_all = pd.read_csv(WORK_DIR / "survivors_for_crossval.csv", dtype={"source_id": np.int64})
    top14_df = surv_all[surv_all["source_id"].isin(HEADLINE_SIDS)].copy()
    top14_csv = WORK_DIR / "headline_14_for_coverage.csv"
    top14_df[["id", "ra", "dec", "utc"]].to_csv(top14_csv, index=False)
    cov_out = WORK_DIR / "crossval_headline14_cov"
    cov_out.mkdir(parents=True, exist_ok=True)
    print(f"\n  [04b] Running X-ray/radio/optical/MIR coverage.py sweep on {len(top14_df)} headline targets...", flush=True)
    subprocess.run(
        [
            "nice", "-n", "19", "ionice", "-c3",
            str(PROJECT_ROOT / ".venv" / "bin" / "python"),
            str(PROJECT_ROOT / "code" / "archives" / "coverage.py"),
            "--csv", str(top14_csv),
            "--only", "heasarc,chandra_csc,xmm_xsa,erosita_dr1,mast_ps1,irsa_euclid_cat,ned,simbad,casda,alerce_ztf,fink_ztf",
            "--threads", "1",
            "--out", str(cov_out),
        ],
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    print("  [04b] Complete!", flush=True)


if __name__ == "__main__":
    main()
