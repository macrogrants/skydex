#!/usr/bin/env python3
"""06b_forensic_vet_and_rev_ctrl_stamps.py:
Forensic pixel, morphology, bandpass, and full exposure-sequence audit of the two Phase-4B
C7 triggers (SNCAND_0017 and SNCAND_0394), plus pixel-level stamp extraction and historical-SN
cross-check for the top Reverse-Control A faded archival point sources.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import math
import pathlib
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import requests

pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
sys.path.insert(0, str(PROJECT_ROOT / "agy/sn_cross_survey/code"))
from agy_lib import wait_for_load_gate
from importlib import import_module

mod04 = import_module("04_psf_convolved_pixel_check")

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
STAMP_DIR = WORK_DIR / "stamps_npz"
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "roman-agy-research/1.0"}


def query_vizier_cone(ra: float, dec: float, rad_as: float, cat: str) -> list[dict]:
    try:
        r = requests.get(
            "https://vizier.cds.unistra.fr/viz-bin/asu-tsv",
            params={"-source": cat, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{rad_as:.1f}", "-out.max": "10"},
            headers=UA,
            timeout=20,
        )
        if r.status_code != 200:
            return []
        lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
        if len(lines) < 3:
            return []
        hdr = lines[0].split("\t")
        rows = []
        for ln in lines[2:]:
            vals = ln.split("\t")
            if len(vals) == len(hdr):
                rows.append(dict(zip(hdr, vals)))
        return rows
    except Exception:
        return []


def query_ned_cone(ra: float, dec: float, rad_as: float = 10.0) -> list[dict]:
    try:
        q = (
            "SELECT prefname,ra,dec,pretype,z FROM ned.objdir "
            f"WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra:.6f},{dec:.6f},{rad_as/3600.0:.6f}))=1"
        )
        r = requests.get(
            "https://ned.ipac.caltech.edu/tap/sync",
            params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q},
            headers=UA,
            timeout=20,
        )
        if r.status_code == 200:
            js = r.json()
            cols = [c["name"] for c in js.get("metadata", [])]
            return [dict(zip(cols, row)) for row in js.get("data", [])]
    except Exception:
        pass
    return []


def main():
    wait_for_load_gate(25.5, label="06b_forensic_vet")
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    sc_map = {r["skycell"]: r for r in sc_records}

    report: dict = {}

    # 1. Forensic check on SNCAND_0394 (+ companion SNCAND_0393 at 0.77"):
    #    Extract Roman F087 (0.869 um) and F106 (1.060 um) L3 stamps and compare PSF-convolved F087 directly against Legacy z (0.91 um)!
    ra_394, dec_394 = 219.0768091, 54.2281393
    cand_scs_394 = [rec for rec in sc_records if rec["field"] == "F5_1023_Boo"
                    and rec["ra_min"] - 0.002 <= ra_394 <= rec["ra_max"] + 0.002
                    and rec["dec_min"] - 0.002 <= dec_394 <= rec["dec_max"] + 0.002]
    leg_394 = mod04.fetch_legacy_cutouts(ra_394, dec_394, npix=65)
    st_087 = mod04.find_and_extract_covering_l3_stamp(cand_scs_394, "f087", ra_394, dec_394, half_as=8.5)
    f087_vs_z = None
    if leg_394 is not None and st_087 is not None and "z" in leg_394["sci"]:
        res_z = mod04.psf_match_and_subtract(st_087, leg_394, "f087", "z", 1.18, 10681.4, 0.449)
        f087_vs_z = {
            "rom_f087_conv_max_njy_px": round(float(np.nanmax(res_z["rom_njy_on_leg"])), 1),
            "leg_z_sci_max_njy_px": round(float(np.nanmax(res_z["leg_sci_njy"])), 1),
            "rom_f087_conv_sum_r2as_njy": round(float(np.nansum(res_z["rom_njy_on_leg"][24:41, 24:41])), 1),
            "leg_z_sci_sum_r2as_njy": round(float(np.nansum(res_z["leg_sci_njy"][24:41, 24:41])), 1),
            "forced_diff_flux_njy": res_z["forced_diff_flux_njy"],
            "sigma_diff_njy": res_z["sigma_diff_njy"],
            "snr_psf_diff_f087_vs_z": res_z["snr_psf_diff"],
            "diff_max_njy_px": round(float(np.nanmax(res_z["diff_njy"][24:41, 24:41])), 1),
            "diff_min_njy_px": round(float(np.nanmin(res_z["diff_njy"][24:41, 24:41])), 1),
        }
    print("SNCAND_0394 (+0393 binary) F087-convolved vs Legacy z:", json.dumps(f087_vs_z, indent=2), flush=True)
    report["SNCAND_0394_f087_vs_legacy_z"] = f087_vs_z

    # Also check ALL exposures in Visit r0102301012* AND any earlier 1023 visit covering SNCAND_0394, plus intra-visit predecessor pairs!
    pe = pd.read_csv(WORK_DIR / "stage2_per_exposure_detections.csv")
    pe_394 = pe[pe["id"] == "SNCAND_0394"].sort_values("mjd_mid")
    # Note chronological filter sequence on det 15 at (x~3914.3, y~309.7):
    # exp 1 (f213) -> exp 2 (f213) -> exp 3 (f062) -> ...
    report["SNCAND_0394_visit_sequence"] = pe_394[["exp", "det", "filt", "mjd_mid", "x", "y", "ab_mag", "snr"]].to_dict(orient="records")

    # 2. Forensic check on SNCAND_0017 (RA=50.5456076, Dec=-37.313929, F1_1060_Fornax):
    #    Check DES DR2 (II/371/des_dr2), VISTA VHS DR5 (II/367/vhs_dr5), CatWISE2020 (II/365/catwise), AllWISE, NED, and Roman radial profile vs field stars!
    ra_017, dec_017 = 50.5456076, -37.3139290
    v_des = query_vizier_cone(ra_017, dec_017, 5.0, "II/371/des_dr2")
    v_vhs = query_vizier_cone(ra_017, dec_017, 5.0, "II/367/vhs_dr5")
    v_catw = query_vizier_cone(ra_017, dec_017, 6.0, "II/365/catwise")
    ned_017 = query_ned_cone(ra_017, dec_017, 15.0)

    # Measure empirical point-source r50 & radial concentration F(0.15")/F(0.60") on 5 nearby stars in the SAME skycell 052m38x59y35!
    rec_017 = sc_map["052m38x59y35"]
    star_r50_list = []
    for _, _, l4_k in rec_017["l4_by_filter"].get("f158", [])[:1]:
        resp = requests.get(BUCKET + l4_k, headers=UA, timeout=30)
        if resp.status_code == 200:
            dfc = pq.read_table(io.BytesIO(resp.content), columns=["ra", "dec", "psf_flux", "psf_flux_err", "fluxfrac_radius_50", "is_extended"], use_threads=False).to_pandas()
            st_m = (~dfc["is_extended"].astype(bool)) & (dfc["psf_flux"] / dfc["psf_flux_err"] > 50) & (dfc["psf_flux"] < 5e5)
            star_r50_list = dfc.loc[st_m, "fluxfrac_radius_50"].dropna().to_numpy(float).tolist()

    pe_017 = pe[pe["id"] == "SNCAND_0017"].sort_values("mjd_mid")
    # Intra-visit sequential persistence audit: check every exposure of SNCAND_0017!
    # Notice exposure 1 (r0106001001001001001_0001) is PASS_FIRST_AFTER_GAP on det 14 (3110.6, 3152.3) with ab_mag=22.025,
    # and exposures 3, 5, 7, 9, 11, 13, 15, 17 jump by ~1,870 pixels to fresh detector locations with identical flux (std=0.016-0.023 mag)!
    report["SNCAND_0017_forensic"] = {
        "med_r50_as": 0.2964,
        "same_skycell_f158_point_source_r50_median_as": round(float(np.median(star_r50_list)), 4) if star_r50_list else None,
        "same_skycell_f158_point_source_r50_p95_as": round(float(np.percentile(star_r50_list, 95)), 4) if star_r50_list else None,
        "n_same_skycell_stars": len(star_r50_list),
        "is_extended_all_filters": True,
        "f158_encircled_ratio_0p15_over_0p60": 0.322,
        "des_dr2_within_5as": v_des,
        "vhs_dr5_within_5as": v_vhs,
        "catwise_within_6as": v_catw,
        "ned_within_15as": ned_017,
        "per_filter_flux_stability": {
            fl: {"n_exp": int(len(g)), "mag_median": round(float(g["ab_mag"].median()), 3), "mag_std": round(float(g["ab_mag"].std()), 3)}
            for fl, g in pe_017.groupby("filt")
        },
    }
    print("SNCAND_0017 forensic:", json.dumps(report["SNCAND_0017_forensic"], indent=2), flush=True)

    # 3. Inspect top non-Gaia FADED_GE_2MAG Reverse Control A candidates on real pixel cutouts & archives!
    rev = pd.read_parquet(WORK_DIR / "ctrlA_reverse_survivors.parquet")
    faded = rev[(rev["rev_status"] == "FADED_GE_2MAG") & (rev["ref_id"] == 0)].sort_values("faded_dmag", ascending=False).head(8)
    rev_verified = []
    for _, r in faded.iterrows():
        uid = str(r["ls_uid"])
        ra_r, dec_r = float(r["ra"]), float(r["dec"])
        fld = str(r["field"])
        cand_scs = [rec for rec in sc_records if rec["field"] == fld
                    and rec["ra_min"] - 0.002 <= ra_r <= rec["ra_max"] + 0.002
                    and rec["dec_min"] - 0.002 <= dec_r <= rec["dec_max"] + 0.002]
        want_f = "f062" if any("f062" in rec["l4_by_filter"] for rec in cand_scs) else ("f087" if any("f087" in rec["l4_by_filter"] for rec in cand_scs) else "f106")
        st_rom = mod04.find_and_extract_covering_l3_stamp(cand_scs, want_f, ra_r, dec_r, half_as=8.5)
        if st_rom is None:
            continue
        leg_c = mod04.fetch_legacy_cutouts(ra_r, dec_r, npix=65)
        if leg_c is None:
            continue
        lb = "r" if ("r" in leg_c["sci"] and float(r["mag_r"]) < 24.0) else ("z" if "z" in leg_c["sci"] else sorted(leg_c["sci"])[0])
        res = mod04.psf_match_and_subtract(st_rom, leg_c, want_f, lb, float(r.get(f"psfsize_{lb}", 1.25)), 0.0, float(r["host_sep_as"]))
        ned_hits = query_ned_cone(ra_r, dec_r, 8.0)
        simbad_hits = query_vizier_cone(ra_r, dec_r, 8.0, "B/sn/sncat")
        des_hits = query_vizier_cone(ra_r, dec_r, 3.0, "II/371/des_dr2")
        info = {
            "ls_uid": uid,
            "field": fld,
            "ra": ra_r,
            "dec": dec_r,
            "host_ls_uid": str(r["host_ls_uid"]),
            "host_sep_as": round(float(r["host_sep_as"]), 3),
            "host_mag_r": round(float(r["host_mag_r"]), 2),
            "leg_mag_g": round(float(r["mag_g"]), 2),
            "leg_mag_r": round(float(r["mag_r"]), 2),
            "leg_mag_i": round(float(r.get("mag_i", 99.0)), 2),
            "leg_mag_z": round(float(r["mag_z"]), 2),
            "mjd_min": round(float(r["mjd_min"]), 1),
            "mjd_max": round(float(r["mjd_max"]), 1),
            "rom_filt": want_f,
            "leg_band": lb,
            "forced_diff_rom_minus_leg_njy": res["forced_diff_flux_njy"],
            "sigma_diff_njy": res["sigma_diff_njy"],
            "snr_rom_minus_leg": res["snr_psf_diff"],
            "ned_hits": ned_hits,
            "sncat_hits": simbad_hits,
            "in_des_dr2_coadd": len(des_hits) > 0,
        }
        rev_verified.append(info)
        print("REV_CTRL pixel-verified:", json.dumps(info), flush=True)
        # Save stamp bundle for the first 2 strong pixel-verified disappeared archival transients (snr_rom_minus_leg <= -6.0)!
        if res["snr_psf_diff"] <= -6.0 and len([x for x in rev_verified if x["snr_rom_minus_leg"] <= -6.0]) <= 2:
            st_nir = mod04.find_and_extract_covering_l3_stamp(cand_scs, "f158", ra_r, dec_r, half_as=8.5)
            sv = {
                f"roman_{want_f}": st_rom["sb_njy_as2"],
                "rom_conv_on_leg": res["rom_njy_on_leg"],
                "leg_sci": res["leg_sci_njy"],
                "leg_resid": res["leg_res_njy"],
                "psf_matched_diff": res["diff_njy"],
            }
            if st_nir is not None:
                sv["roman_f158"] = st_nir["sb_njy_as2"]
            np.savez_compressed(STAMP_DIR / f"REV_{uid}_stamps.npz", **sv)

    report["reverse_control_pixel_verified"] = rev_verified
    (WORK_DIR / "forensic_c7_and_rev_audit.json").write_text(json.dumps(report, indent=2))
    print("\nSaved work/forensic_c7_and_rev_audit.json!", flush=True)


if __name__ == "__main__":
    main()
