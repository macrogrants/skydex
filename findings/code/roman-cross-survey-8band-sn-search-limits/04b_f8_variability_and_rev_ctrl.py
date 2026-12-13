#!/usr/bin/env python3
"""04b_f8_variability_and_rev_ctrl.py:
  1. Check 13.5-day internal Roman 8-band variability (1093 on 2026-10-15 vs 1009 on 2026-10-28..31)
     for all 168 Stage-2 survivors in F8_1009_1093_1052_Her (especially dust-obscured Track IR candidates!).
  2. Audit Reverse-Control A (ctrlA_reverse_survivors.parquet) FADED_GE_2MAG objects to distinguish genuine
     historical 2014-2023 transients captured in Legacy DR10 from Tractor deblending differences.
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import math
import pathlib
import sys
import numpy as np
import pandas as pd

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"


def main():
    wait_for_load_gate(25.5, label="04b_f8_and_rev")
    s2 = pd.read_parquet(WORK_DIR / "stage2_survivors_post_dither_latent.parquet")
    f8_s2 = s2[s2["field"] == "F8_1009_1093_1052_Her"].copy()
    print(f"F8_Her Stage-2 survivors: {len(f8_s2)}", flush=True)

    df_f8 = pd.read_parquet(
        WORK_DIR / "roman_l4_near_targets.parquet",
        columns=["field", "prog", "filt", "ra_best", "dec_best", "psf_flux", "psf_flux_err"],
    )
    df_f8 = df_f8[df_f8["field"] == "F8_1009_1093_1052_Her"].copy()
    ra_a = df_f8["ra_best"].to_numpy(float)
    dec_a = df_f8["dec_best"].to_numpy(float)
    pr_a = df_f8["prog"].astype(str).to_numpy()
    fl_a = df_f8["filt"].astype(str).to_numpy()
    flx_a = df_f8["psf_flux"].to_numpy(float)
    err_a = df_f8["psf_flux_err"].to_numpy(float)

    var_rows = []
    for _, r in f8_s2.iterrows():
        ra0, dec0 = float(r["ra"]), float(r["dec"])
        cos0 = math.cos(math.radians(dec0))
        m = np.hypot((ra_a - ra0) * cos0, dec_a - dec0) * 3600.0 <= 0.25
        if not np.any(m):
            continue
        sub_pr = pr_a[m]
        sub_fl = fl_a[m]
        sub_flx = flx_a[m]
        sub_err = err_a[m]

        best_dm = 0.0
        best_sig = 0.0
        n_both = 0
        details = []
        for fl in ("f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"):
            m93 = (sub_pr == "1093") & (sub_fl == fl)
            m09 = (sub_pr == "1009") & (sub_fl == fl)
            if np.any(m93) and np.any(m09):
                n_both += 1
                f93, e93 = float(np.median(sub_flx[m93])), float(np.median(sub_err[m93]))
                f09, e09 = float(np.median(sub_flx[m09])), float(np.median(sub_err[m09]))
                dm = -2.5 * math.log10(max(f09, 1.0) / max(f93, 1.0))
                sig = abs(f09 - f93) / math.hypot(e09, math.hypot(e93, 0.03 * 0.5 * (f09 + f93)))
                details.append(f"{fl}:dm={dm:+.2f}({sig:.1f}s)")
                if sig > best_sig:
                    best_sig = sig
                    best_dm = dm
        if n_both > 0:
            var_rows.append({
                "cand_id": r["cand_id"],
                "ra": r["ra"],
                "dec": r["dec"],
                "host_sep_as": r["host_sep_as"],
                "pass_Track_O": r["pass_Track_O"],
                "pass_Track_IR": r["pass_Track_IR"],
                "n_bands_1093_and_1009": n_both,
                "max_var_dm": round(best_dm, 3),
                "max_var_snr": round(best_sig, 2),
                "band_deltas": "; ".join(details),
            })

    df_var = pd.DataFrame(var_rows)
    df_var.to_csv(WORK_DIR / "f8_1093_vs_1009_variability.csv", index=False)
    print(f"F8 survivors observed in BOTH 1093 (Oct 15) and 1009 (Oct 28-31): {len(df_var)}")
    if len(df_var):
        print("  Distribution of max |1093 - 1009| variability significance:")
        print("    >= 4.0 sigma & |dm| >= 0.20 mag:", int(((df_var["max_var_snr"] >= 4.0) & (df_var["max_var_dm"].abs() >= 0.20)).sum()))
        print(df_var.sort_values("max_var_snr", ascending=False).head(10).to_string(index=False), flush=True)

    # 2. Reverse-Control A summary
    rev = pd.read_parquet(WORK_DIR / "ctrlA_reverse_survivors.parquet")
    print(f"\nReverse-Control A total={len(rev)} | FADED_GE_2MAG={int((rev['rev_status']=='FADED_GE_2MAG').sum())} | UNDETECTED_IN_ROMAN={int((rev['rev_status']=='UNDETECTED_IN_ROMAN').sum())}")
    faded = rev[rev["rev_status"] == "FADED_GE_2MAG"].sort_values("faded_dmag", ascending=False)
    if len(faded):
        print("Top 10 FADED_GE_2MAG Reverse-Control A archival PSF sources (pre-2023 Legacy PSF -> faded in 2026 Roman):")
        cols = ["field", "ls_uid", "ra", "dec", "mag_g", "mag_r", "mag_z", "mjd_min", "mjd_max", "host_sep_as", "roman_min_mag", "faded_dmag"]
        print(faded[[c for c in cols if c in faded.columns]].head(10).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
