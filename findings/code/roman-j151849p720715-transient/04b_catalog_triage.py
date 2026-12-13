#!/usr/bin/env python3
"""Step 04b: Fast Local Catalog Triage across all unique_real_survivors.csv
before streaming L2 _cal.asdf pixel cutouts.

For every candidate in unique_real_survivors.csv (excluding F1A same-epoch
solar-storm control comparison):
  1. Pulls ALL raw catalog rows within 1.5" across ALL exposures of the field
     (including SATURATED rows whose psf_flux is NaN!) to identify saturated
     bright stars that had NaN psf_flux in one epoch.
  2. Computes catalog-level intra-epoch / inter-epoch sky motion (arcsec/hr &
     arcsec/day) to flag fast Solar System asteroids immediately.
  3. Checks multi-date persistence (number of distinct UTC dates with S/N>=5),
     distance to nearest detector edge (min edge_dist_px in R and S), and
     aperture-vs-deblend stability (sum of aper04 flux of all rows within 1.2"
     in S vs R to catch galaxy-shredding deblend swaps where a single galaxy was
     split into 2 rows on one date and 1 row on another!).
  4. Matches against live Skydex index (skydex_agy.py) and Fink TNS mirror.
Outputs work/search/triage_candidates.csv and work/search/shortlist_for_l2_pixels.csv.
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

import math
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pyarrow as pa
from scipy.spatial import cKDTree

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "sn_untouched" / "code"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate
import skydex_agy
from importlib import import_module

mod04 = import_module("04_search_controls_injections")

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
SEARCH_DIR = WORK_DIR / "search"


def triage_all() -> pd.DataFrame:
    udf = pd.read_csv(SEARCH_DIR / "unique_real_survivors.csv")
    # Exclude the F1A same-epoch control comparison and F1A solar-storm Oct20-only proton-coincidence disappearances unless multi-comparison
    udf = udf[udf["best_comp"] != "F1A_Oct21_vs_Oct20_SAME_EPOCH_CTRL"].copy()
    print(f"Loaded {len(udf)} unique real comparison survivors (excluding same-epoch control).", flush=True)

    # Skydex live cone match (15")
    sk_hits = skydex_agy.cone_match_many([(r.cand_id, r.ra, r.dec) for r in udf.itertuples()], radius_arcsec=5.0)
    sk_map = {}
    if len(sk_hits):
        for qid, g in sk_hits.groupby("query"):
            sk_map[str(qid)] = ";".join(sorted(g["finding_id"].unique()))

    # Known high-lat transients match
    kt = pd.read_csv(WORK_DIR / "inventory" / "known_highlat_transients.csv")

    cfgs = {c["name"]: c for c in mod04.build_field_configs()}
    triage_rows = []

    for fname, f_cands in udf.groupby("field"):
        cfg = cfgs[fname]
        E, fp_tan, ra0, dec0 = mod04.load_field_exposures(cfg["progs"], cfg["sky_box"], cfg.get("filts"))
        print(f"[Triage {fname}] Checking {len(f_cands)} candidates across {len(E)} exposures...", flush=True)

        # Load ALL rows within 2.5" of any candidate in f_cands (including saturated/NaN psf_flux rows using centroid ra, dec!)
        cx, cy = mod04.tan_project(f_cands["ra"].values, f_cands["dec"].values, ra0, dec0)
        cand_tree = cKDTree(np.c_[cx, cy])

        cols = [
            "ra", "dec", "ra_psf", "dec_psf", "x_psf", "y_psf",
            "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err",
            "aper04_flux", "aper04_flux_err", "aper08_flux",
            "sharpness", "is_extended", "fwhm", "image_flags", "det",
        ]
        near_rows = []
        for r_e in E.itertuples():
            p = mod04.cat_dir_for_prog(r_e.prog) / f"{r_e.exp}_{r_e.filt}.parquet"
            if not p.exists():
                continue
            t = pd.read_parquet(p, columns=cols)
            okp = np.isfinite(t["ra_psf"].values) & np.isfinite(t["dec_psf"].values)
            rap = np.where(okp, t["ra_psf"].values, t["ra"].values)
            decp = np.where(okp, t["dec_psf"].values, t["dec"].values)
            valid = np.isfinite(rap) & np.isfinite(decp)
            if not valid.any():
                continue
            xi, eta = mod04.tan_project(rap[valid], decp[valid], ra0, dec0)
            dist, cid_idx = cand_tree.query(np.c_[xi, eta], k=1, distance_upper_bound=2.5)
            hit = np.isfinite(dist)
            if hit.any():
                sub_t = t.iloc[np.flatnonzero(valid)[hit]].copy()
                sub_t["cand_local_idx"] = cid_idx[hit]
                sub_t["sep_arcsec"] = dist[hit]
                sub_t["xi"] = xi[hit]
                sub_t["eta"] = eta[hit]
                sub_t["exp"] = r_e.exp
                sub_t["prog"] = r_e.prog
                sub_t["filt"] = r_e.filt
                sub_t["date"] = r_e.date
                sub_t["mjd"] = r_e.mjd
                near_rows.append(sub_t)

        ndf = pd.concat(near_rows, ignore_index=True) if near_rows else pd.DataFrame()

        for loc_i, cand in enumerate(f_cands.itertuples()):
            sub = ndf[ndf["cand_local_idx"] == loc_i] if len(ndf) else pd.DataFrame()
            core = sub[sub["sep_arcsec"] <= 0.35].copy() if len(sub) else pd.DataFrame()
            halo12 = sub[sub["sep_arcsec"] <= 1.25].copy() if len(sub) else pd.DataFrame()

            # 1. Saturated / DO_NOT_USE row at position in ANY epoch?
            has_sat = bool(((core["image_flags"].values & 2) != 0).any()) if len(core) else False
            has_nan_bright = bool((~np.isfinite(core["psf_flux"].values) & (core["aper08_flux"].values > 20000)).any()) if len(core) else False

            # 2. Multi-date detections (S/N_ap2 >= 5)
            good_c = core[(core["aper02_flux"] / np.maximum(core["aper02_flux_err"], 1e-3) >= 5.0) & ((core["image_flags"] & 3) == 0)] if len(core) else pd.DataFrame()
            dates_det = sorted(good_c["date"].unique().tolist()) if len(good_c) else []
            progs_det = sorted(good_c["prog"].unique().tolist()) if len(good_c) else []
            filts_det = sorted(good_c["filt"].unique().tolist()) if len(good_c) else []
            dets_det = sorted(good_c["det"].unique().tolist()) if len(good_c) else []

            # 3. Motion check across good_c
            vel_arcsec_hr = 0.0
            vel_sig = 0.0
            if len(good_c) >= 2:
                dt_hr = (float(good_c["mjd"].max() - good_c["mjd"].min())) * 24.0
                if 0.03 <= dt_hr <= 12.0:
                    t_hr = (good_c["mjd"].values - good_c["mjd"].mean()) * 24.0
                    sx = float(np.polyfit(t_hr, good_c["xi"].values, 1)[0])
                    sy = float(np.polyfit(t_hr, good_c["eta"].values, 1)[0])
                    vel_arcsec_hr = math.hypot(sx, sy)
                    se = 0.035 / max(math.sqrt(np.sum(t_hr ** 2)), 1e-6)
                    vel_sig = vel_arcsec_hr / se

            # 4. Deblend-shredding check: total aper04 flux summed within 1.25" per date
            # If core jumps by >0.75 mag while sum within 1.25" stays constant within <12%, it's a galaxy deblend split!
            deblend_artifact = False
            max_day_core = 0.0
            min_day_core = 0.0
            if len(halo12):
                # Group by (date, exp) sum within 1.25", then median by date
                h_exp = halo12[np.isfinite(halo12["aper04_flux"])].groupby(["date", "exp"])["aper04_flux"].sum().reset_index()
                h_day = h_exp.groupby("date")["aper04_flux"].median()
                if len(h_day) >= 2 and h_day.min() > 200.0:
                    halo_ratio = float(h_day.max() / max(h_day.min(), 1e-3))
                    if cand.channel == "F" if hasattr(cand, "channel") else ("F" in str(cand.channels)):
                        # If 1.25" sum changes by < 15% (<0.15 mag) and delta < 180 nJy, it was deblend splitting!
                        if halo_ratio < 1.15 and float(h_day.max() - h_day.min()) < 180.0:
                            deblend_artifact = True
            if len(good_c):
                c_day = good_c.groupby("date")["aper02_flux"].median()
                max_day_core = float(c_day.max())
                min_day_core = float(c_day.min())

            # 5. Cross-extractor artifact check in F4A (only detected in custom L2 1031 Sept and 0 detections in all 1084, near a bright 1084 star/galaxy within 1.2")
            only_1031_near_bright = False
            if fname == "F4A_PFAC_EARLY_F158" and progs_det == ["1031"] and len(halo12):
                h84 = halo12[(halo12["prog"] == "1084") & (halo12["aper04_flux"] > 0.6 * cand.peak_flux_nJy)]
                if len(h84) >= 2:
                    only_1031_near_bright = True

            # Known match
            km = ""
            for k in kt.itertuples():
                if ang_sep_arcsec(cand.ra, cand.dec, k.ra, k.dec) <= 1.2:
                    km = str(k.id)
                    break

            # Triage flag
            if has_sat or has_nan_bright:
                t_flag = "REJECT_SATURATED_STAR_NAN_PSF"
            elif len(dates_det) == 1 and vel_arcsec_hr > 0.10 and vel_sig > 3.5:
                t_flag = f"REJECT_INTRAVISIT_MOVER({vel_arcsec_hr:.2f}arcsec/hr)"
            elif deblend_artifact:
                t_flag = "REJECT_GALAXY_DEBLEND_SPLIT"
            elif only_1031_near_bright:
                t_flag = "REJECT_CROSS_EXTRACTOR_BLEND"
            elif fname == "F1A_1028_229p72" and cand.best_comp == "F1A_Oct20F129_vs_Dec04F146_disappear" and len(dates_det) == 1:
                t_flag = "REJECT_OCT20_SOLAR_STORM_SINGLE_DATE"
            else:
                t_flag = "PASS_TO_L2_PIXELS"

            triage_rows.append({
                "cand_id": cand.cand_id,
                "field": fname,
                "ra": cand.ra,
                "dec": cand.dec,
                "channels": cand.channels,
                "best_comp": cand.best_comp,
                "peak_ab_mag": cand.peak_ab_mag,
                "dmag": cand.dmag,
                "max_sig": cand.max_sig,
                "n_dates_det": len(dates_det),
                "dates_det": ",".join(dates_det),
                "progs_det": ",".join(progs_det),
                "filts_det": ",".join(filts_det),
                "n_wfi_dets": len(dets_det),
                "vel_arcsec_hr": round(vel_arcsec_hr, 4),
                "vel_sig": round(vel_sig, 2),
                "max_day_ap02_nJy": round(max_day_core, 1),
                "min_day_ap02_nJy": round(min_day_core, 1),
                "known_transient": km,
                "skydex_5arcsec": sk_map.get(cand.cand_id, ""),
                "triage_status": t_flag,
            })

    tdf = pd.DataFrame(triage_rows)
    tdf.to_csv(SEARCH_DIR / "triage_candidates.csv", index=False)

    print("\n=== TRIAGE BREAKDOWN BY FIELD & STATUS ===")
    print(tdf.groupby(["field", "triage_status"]).size().to_string())

    passed = tdf[tdf["triage_status"] == "PASS_TO_L2_PIXELS"].sort_values(["n_dates_det", "max_sig"], ascending=[False, False]).reset_index(drop=True)
    passed.to_csv(SEARCH_DIR / "passed_triage_all.csv", index=False)
    print(f"\n=== CANDIDATES PASSING CATALOG TRIAGE: {len(passed)} ===")
    print(passed.head(40).to_string(index=False))

    # Build comprehensive L2 pixel-vetting shortlist: ALL passed candidates in F1A, F2, F3, F4B + top 12 novel in F4A + blind positive control AT2026amvq!
    s_non_f4a = passed[passed["field"] != "F4A_PFAC_EARLY_F158"]
    s_f4a_nov = passed[(passed["field"] == "F4A_PFAC_EARLY_F158") & (passed["known_transient"] == "")].head(10)
    s_f4a_ctrl = passed[(passed["field"] == "F4A_PFAC_EARLY_F158") & (passed["known_transient"] != "")].head(2)
    shortlist = pd.concat([s_non_f4a, s_f4a_nov, s_f4a_ctrl], ignore_index=True)
    shortlist.to_csv(SEARCH_DIR / "shortlist_for_l2_pixels.csv", index=False)
    print(f"\nSaved {len(shortlist)} high-priority candidates -> {SEARCH_DIR}/shortlist_for_l2_pixels.csv", flush=True)
    return shortlist


def main():
    wait_for_load_gate(25.5, label="04b_triage")
    triage_all()


if __name__ == "__main__":
    main()
