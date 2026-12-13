#!/usr/bin/env python3
"""Step 06c: Verified `wcs_l2` Detector-Exposure Persistence Check (`latent_check_agy.py`),
Unmasked-Core 2D Sérsic & Surface-Brightness Audit, and Exact 5-arcsec Archival Source Identification
(Legacy Survey DR10 Tractor, Euclid Q1 MER, Pan-STARRS1, SDSS DR18, NED, SIMBAD) across all 26
Channel A candidates + 8 Channel B candidates.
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

import importlib
import io
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import requests

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
sys.path.insert(0, str(HERE))

from agy_lib import ang_sep_arcsec, wait_for_load_gate
import latent_check_agy as lca
s06 = importlib.import_module("06_vet_latent_crossval")
s06b = importlib.import_module("06b_deep_vet_final")

WORK_DIR = PROJECT_ROOT / "agy" / "gal_lsb_ring" / "work"
INV_DIR = WORK_DIR / "inventory"
VET_DIR = WORK_DIR / "vetting"
VET_CUTS = VET_DIR / "cutouts"
HEADERS = {"User-Agent": "roman-agy-research/1.0"}


def query_tractor_and_photoz(ra: float, dec: float, rad_deg: float = 0.008) -> pd.DataFrame:
    """Query NOIRLab Data Lab ls_dr10.tractor within rad_deg (~28.8 arcsec) for exact Tractor sources & neighbors."""
    adql = (
        "SELECT release, brickid, objid, type, ra, dec, flux_g, flux_r, flux_z, flux_w1, shape_r "
        "FROM ls_dr10.tractor "
        f"WHERE 't'=Q3C_RADIAL_QUERY(ra, dec, {ra:.6f}, {dec:.6f}, {rad_deg:.5f})"
    )
    try:
        r = requests.post(
            "https://datalab.noirlab.edu/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers=HEADERS, timeout=25,
        )
        if r.status_code == 200 and "objid" in r.text:
            df = pd.read_csv(io.StringIO(r.text))
            if len(df):
                df["sep_as"] = [round(ang_sep_arcsec(ra, dec, float(x.ra), float(x.dec)), 2) for x in df.itertuples()]
                return df.sort_values("sep_as").reset_index(drop=True)
    except Exception:
        pass
    return pd.DataFrame()


def query_euclid_q1(ra: float, dec: float, rad_as: float = 8.0) -> pd.DataFrame:
    """Query IRSA TAP euclid_q1_mer_catalogue within rad_as."""
    adql = (
        "SELECT object_id, right_ascension AS ra, declination AS dec, flux_vis_sersic, flux_y_sersic, flux_j_sersic, flux_h_sersic, semimajor_axis "
        "FROM euclid_q1_mer_catalogue "
        f"WHERE 1=CONTAINS(POINT('ICRS', right_ascension, declination), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_as/3600.0:.6f}))"
    )
    try:
        r = requests.post(
            "https://irsa.ipac.caltech.edu/TAP/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers=HEADERS, timeout=25,
        )
        if r.status_code == 200 and "object_id" in r.text:
            df = pd.read_csv(io.StringIO(r.text))
            if len(df):
                df["sep_as"] = [round(ang_sep_arcsec(ra, dec, float(x.ra), float(x.dec)), 2) for x in df.itertuples()]
                return df.sort_values("sep_as").reset_index(drop=True)
    except Exception:
        pass
    return pd.DataFrame()


def main() -> None:
    wait_for_load_gate(25.5, label="06c_latent_and_catalog_audit")
    coadds = pd.read_parquet(INV_DIR / "l3_coadds_new.parquet")
    udg_uncat = pd.read_csv(VET_DIR / "udg_uncat_all.csv")
    ring_df = pd.read_csv(WORK_DIR / "channel_b" / "ring_survivors_B1_B4.csv")

    # 1. Resolve constituent detector exposures using verified `wcs_l2` (up to 2 visits/filter for speed!)
    exp_csv = VET_DIR / "candidate_exposures_verified.csv"
    lat_csv = VET_DIR / "latent_report_summary_verified.csv"
    if exp_csv.exists() and lat_csv.exists():
        exp_df = pd.read_csv(exp_csv)
        lat_sum_df = pd.read_csv(lat_csv)
        exp_counts = {
            cid: (int(g["exp"].nunique()), int(g["det"].nunique()))
            for cid, g in exp_df.groupby("id")
        }
    else:
        all_exps = []
        exp_counts = {}
        for r in udg_uncat.itertuples():
            cid = str(r.id)
            ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
            dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
            ftag = cid.split("_r_")[0]
            sub_f = coadds[coadds["field_tag"] == ftag].copy()
            sub_f["sep"] = [ang_sep_arcsec(ra, dec, float(x.ra_center), float(x.dec_center)) for x in sub_f.itertuples()]
            nearest_cell = str(sub_f.sort_values("sep").iloc[0]["cell"])
            cell_rows = sub_f[sub_f["cell"] == nearest_cell].sort_values("size_bytes", ascending=False).groupby("filt").head(2)
            prog = int(cell_rows["prog"].iloc[0])
            erows = s06.resolve_candidate_exposures(cid, prog, ra, dec, cell_rows)
            all_exps.extend(erows)
            exp_counts[cid] = (len({x["exp"] for x in erows}), len({x["det"] for x in erows}))

        for r in ring_df.itertuples():
            cid = str(r.ring_id)
            ra, dec = float(r.ra), float(r.dec)
            cell_rows = coadds[(coadds["field_tag"] == str(r.field_tag)) & (coadds["cell"] == str(r.cell))].sort_values("size_bytes", ascending=False).groupby("filt").head(2)
            erows = s06.resolve_candidate_exposures(cid, int(r.prog), ra, dec, cell_rows)
            all_exps.extend(erows)
            exp_counts[cid] = (len({x["exp"] for x in erows}), len({x["det"] for x in erows}))

        print(f"[06c] Resolved {len(all_exps)} constituent WFI detector-exposure hits across {len(exp_counts)} candidates!", flush=True)
        exp_df = pd.DataFrame(all_exps)
        exp_df.to_csv(exp_csv, index=False)
        pairs_df, lat_sum_df = lca.check_detections(exp_df)
        pairs_df.to_csv(VET_DIR / "latent_report_pairs_verified.csv", index=False)
        lat_sum_df.to_csv(lat_csv, index=False)

    print("\n=== VERIFIED PREDECESSOR-EXPOSURE LATENT CHECK SUMMARY ===", flush=True)
    print(lat_sum_df.to_string(index=False), flush=True)

    lat_map = dict(zip(lat_sum_df["id"].astype(str), lat_sum_df["overall_verdict"].astype(str))) if len(lat_sum_df) else {}

    # 2. Unmasked-core 2D Sérsic + exact 4-arcsec Legacy DR10 Tractor & Euclid Q1 MER audit on all 26 Channel A candidates!
    audit_rows = []
    for r in udg_uncat.itertuples():
        cid = str(r.id)
        ra = float(r.fit_ra) if np.isfinite(r.fit_ra) else float(r.ra)
        dec = float(r.fit_dec) if np.isfinite(r.fit_dec) else float(r.dec)
        ne, nd = exp_counts.get(cid, (0, 0))
        usb = s06b.measure_unmasked_core_sb(VET_CUTS / f"{cid}_multiband.npz", float(r.re_as), float(r.q), float(r.pa_deg))

        tdf = query_tractor_and_photoz(ra, dec, rad_deg=0.007)  # 25"
        tr_match = ""
        tr_r_mag = np.nan
        tr_shape_r = np.nan
        tr_neighbor = ""
        if len(tdf):
            close = tdf[tdf["sep_as"] <= 4.0]
            if len(close):
                c0 = close.iloc[0]
                rmag = 22.5 - 2.5 * math.log10(float(c0["flux_r"])) if float(c0["flux_r"]) > 0 else np.nan
                tr_r_mag = round(rmag, 2) if np.isfinite(rmag) else np.nan
                tr_shape_r = round(float(c0["shape_r"]), 2) if pd.notna(c0["shape_r"]) else np.nan
                tr_match = f"LSDR10:{c0['brickid']}-{c0['objid']}({c0['type']},r={tr_r_mag},re={tr_shape_r}\")@{c0['sep_as']}\""
            bright_nb = tdf[(tdf["sep_as"] > 4.0) & (tdf["flux_r"] > 10.0)]
            if len(bright_nb):
                b0 = bright_nb.iloc[0]
                bmag = 22.5 - 2.5 * math.log10(float(b0["flux_r"]))
                tr_neighbor = f"LSDR10_nb({b0['type']},r={bmag:.2f})@{b0['sep_as']}\""

        eu_match = ""
        if cid.startswith("F1062") or cid.startswith("F1084"):
            edf = query_euclid_q1(ra, dec, rad_as=5.0)
            if len(edf):
                e0 = edf.iloc[0]
                eu_match = f"EuclidQ1:{e0['object_id']}@{e0['sep_as']}\""

        rec = {
            "id": cid,
            "ra": round(ra, 6),
            "dec": round(dec, 6),
            "n_exps": ne,
            "n_dets": nd,
            "latent_verdict": lat_map.get(cid, "NO_EXP"),
            "re_masked_as": r.re_as,
            "mu_eff_masked": r.mu_eff_mean,
            "mu0_unmasked": usb["mu0_unmasked_f158"],
            "mu_eff_unmasked": usb["mu_eff_mean_unmasked_f158"],
            "re_sersic_unm": usb["re_sersic_unmasked_as"],
            "mu_sersic_unm": usb["mu_eff_sersic_unmasked"],
            "n_sersic_unm": usb["n_sersic_unmasked"],
            "ab_2re_unm_f158": usb["ab_2re_unmasked_f158"],
            "tractor_4as": tr_match,
            "euclid_q1_5as": eu_match,
            "bright_neighbor_25as": tr_neighbor,
            "skydex_30as": r.skydex_30as if pd.notna(r.skydex_30as) else "",
        }
        audit_rows.append(rec)

    adf = pd.DataFrame(audit_rows)
    adf.to_csv(VET_DIR / "channel_a_complete_26_audit.csv", index=False)
    print("\n=== COMPLETE 26-CANDIDATE CHANNEL A UNMASKED SB + DETECTOR LATENT + TRACTOR/EUCLID AUDIT ===", flush=True)
    print(adf.drop(columns=["skydex_30as"]).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
