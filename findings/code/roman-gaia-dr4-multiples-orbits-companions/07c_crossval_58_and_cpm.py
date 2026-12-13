#!/usr/bin/env python3
"""Step 7c: Run 58-source crossval_registry.py, Legacy Surveys DR10 / HST / Euclid / 2MASS
archival epoch CPM checks on the top 6 surviving Gaia-unresolved companion candidates,
and complete the 8-band Roman SED + persistence check for GDR4 4764601083393501696.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import json
import math
import pathlib
import subprocess
import numpy as np
import pandas as pd
import requests

import sys
sys.path.insert(0, "./code")
sys.path.insert(0, "./common")
from mult_lib import WORK_DIR, GENERIC_UA, ang_sep_arcsec, make_session, wait_for_load_gate
from latent_check_agy import check_detections as run_latent_check

import importlib.util
spec = importlib.util.spec_from_file_location("vet7b", "./code/07b_deep_vet_top_candidates.py")
vet7b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vet7b)

DEEP_DIR = WORK_DIR / "deep_vet"


def query_legacy_dr10(ra: float, dec: float, radius_arcsec: float = 4.0) -> pd.DataFrame:
    """Query NOIRLab Astro Data Lab Legacy Surveys DR10 tractor table via TAP."""
    url = "https://datalab.noirlab.edu/tap/sync"
    r_deg = radius_arcsec / 3600.0
    adql = (
        f"SELECT TOP 10 ls_id, ra, dec, type, mag_g, mag_r, mag_i, mag_z, mag_w1, mag_w2, "
        f"mjd_min, mjd_max, pmra, pmdec FROM ls_dr10.tractor "
        f"WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, {r_deg:.6f})"
    )
    try:
        r = requests.post(
            url,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            headers={"User-Agent": GENERIC_UA},
            timeout=35,
        )
        if r.status_code != 200 or not r.text.strip():
            return pd.DataFrame()
        return pd.read_csv(io.StringIO(r.text))
    except Exception:
        return pd.DataFrame()


def main():
    wait_for_load_gate(25.5, label="crossval58")
    dossiers = json.loads((DEEP_DIR / "top12_dossiers.json").read_text(encoding="utf-8"))
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv").set_index("source_id")
    cov = pd.read_parquet(WORK_DIR / "host_detector_exposures.parquet")
    stB_c = pd.read_csv(WORK_DIR / "stageB_gaia_unresolved_candidates.csv")

    # Add 4764601083393501696 (8-band Roman host!)
    sid_extra = 4764601083393501696
    sub_e = stB_c[stB_c["source_id"] == sid_extra].head(1)
    if len(sub_e) and not any(d["source_id"] == sid_extra for d in dossiers):
        r = sub_e.iloc[0]
        hm = hosts.loc[sid_extra]
        sess = make_session()
        print(f"Running 8-band Roman forced photometry + persistence on GDR4 {sid_extra}...")
        sed, lrows = vet7b.measure_forced_multiband(sess, sid_extra, float(r["comp_ra"]), float(r["comp_dec"]), cov, hosts)
        print("  8-band SED:", sed)
        lat_verdict = "NOT_CHECKED"
        if lrows:
            p_df, s_df = run_latent_check(pd.DataFrame(lrows))
            print("  Persistence:", s_df.to_dict(orient="records"))
            lat_verdict = str(s_df["overall_verdict"].iloc[0])
        dossiers.append({
            "source_id": sid_extra, "origin": "StageB_PSF",
            "comp_ra": float(r["comp_ra"]), "comp_dec": float(r["comp_dec"]),
            "sep_arcsec": float(r["sep_arcsec"]), "pa_deg": float(r["pa_deg"]),
            "p_chance": float(r["p_chance"]), "snr_disc": float(r["snr_med"]),
            "comp_ab_disc": float(r["comp_ab"]), "filt_disc": str(r["filt"]),
            "host_ra_2026": round(float(hm["ra_2026p75"]), 6),
            "host_dec_2026": round(float(hm["dec_2026p75"]), 6),
            "host_g": round(float(hm["phot_g_mean_mag"]), 2),
            "host_bp_rp": round(float(hm["bp_rp"]), 2) if math.isfinite(hm["bp_rp"]) else None,
            "parallax": round(float(hm["parallax"]), 3),
            "dist_pc": round(float(hm["dist_pc"]), 1),
            "pmra": round(float(hm["pmra"]), 2),
            "pmdec": round(float(hm["pmdec"]), 2),
            "pm_tot": round(float(hm["pm_tot"]), 1),
            "accel_tot": round(float(hm["accel_tot"]), 3),
            "significance": round(float(hm["significance"]), 1),
            "catalogs": str(hm["catalogs"]),
            "solution_type": str(hm["solution_type"]),
            "roman_sed": sed,
            "persistence_verdict": lat_verdict,
        })

    # Select our 6 clean finalists for Legacy DR10 CPM + 58-source crossval_registry
    finalist_sids = [
        1075587083685415680,
        2126561870169807744,
        2052057313011944960,
        6857813318482913024,
        1621426677673444992,
        4764601083393501696,
    ]
    finalists = [d for d in dossiers if d["source_id"] in finalist_sids]

    print("\n=== LEGACY SURVEYS DR10 ARCHIVAL EPOCH & MORPHOLOGY CHECK ===")
    for d in finalists:
        sid = d["source_id"]
        ls = query_legacy_dr10(d["comp_ra"], d["comp_dec"], radius_arcsec=4.0)
        d["legacy_dr10_matches"] = []
        if len(ls):
            seps_c = ang_sep_arcsec(d["comp_ra"], d["comp_dec"], ls["ra"].values, ls["dec"].values)
            seps_h = ang_sep_arcsec(d["host_ra_2026"], d["host_dec_2026"], ls["ra"].values, ls["dec"].values)
            ls["sep_to_comp_2026"] = np.round(seps_c, 3)
            ls["sep_to_host_2026"] = np.round(seps_h, 3)
            # Also compute separation to back-propagated companion at Legacy epoch (~2018)
            dt_ls = 2026.75 - 2018.5
            cosd = math.cos(math.radians(d["comp_dec"]))
            ra_cpm_ls = d["comp_ra"] - (d["pmra"] * dt_ls / 3600000.0) / cosd
            dec_cpm_ls = d["comp_dec"] - (d["pmdec"] * dt_ls / 3600000.0)
            ls["sep_to_comp_cpm2018"] = np.round(ang_sep_arcsec(ra_cpm_ls, dec_cpm_ls, ls["ra"].values, ls["dec"].values), 3)
            non_host = ls[ls["sep_to_host_2026"] > 0.8].sort_values("sep_to_comp_2026")
            print(f"\nGDR4 {sid} (pm={d['pm_tot']} mas/yr, sep={d['sep_arcsec']}\"): Legacy DR10 non-host matches = {len(non_host)}")
            if len(non_host):
                print(non_host[["ra", "dec", "type", "mag_g", "mag_r", "mag_z", "mag_w1", "sep_to_comp_2026", "sep_to_comp_cpm2018"]].head(3).to_string(index=False))
                d["legacy_dr10_matches"] = non_host.head(3).to_dict(orient="records")
        else:
            print(f"\nGDR4 {sid}: Legacy DR10 = 0 matches (outside footprint or faint)")

    # Run 58-source crossval_registry.py on the 6 finalists
    print("\n=== RUNNING 58-SOURCE CROSSVAL REGISTRY (agy/common/crossval_registry.py) ===")
    cv_in = pd.DataFrame([
        {"id": f"GDR4_{d['source_id']}", "ra": d["comp_ra"], "dec": d["comp_dec"]}
        for d in finalists
    ])
    cv_csv = DEEP_DIR / "finalists_crossval_in.csv"
    cv_out = DEEP_DIR / "finalists_crossval_out"
    cv_in.to_csv(cv_csv, index=False)
    proc = subprocess.run(
        ["python3", "./common/crossval_registry.py",
         "batch", "--csv", str(cv_csv), "--out-dir", str(cv_out), "--radius", "5.0"],
        capture_output=True, text=True, timeout=240
    )
    print(proc.stdout[-1500:] if len(proc.stdout) > 1500 else proc.stdout)
    if proc.returncode != 0:
        print("crossval stderr:", proc.stderr[-500:])

    with open(DEEP_DIR / "finalists_6_dossiers.json", "w", encoding="utf-8") as fh:
        json.dump(finalists, fh, indent=2)
    print("\nSaved work/deep_vet/finalists_6_dossiers.json")


if __name__ == "__main__":
    main()
