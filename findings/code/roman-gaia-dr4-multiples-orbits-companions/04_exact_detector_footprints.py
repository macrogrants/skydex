#!/usr/bin/env python3
"""Step 4: Map all 656 unique Gaia DR4 dynamical hosts (epoch-propagated to Roman 2026.x)
onto exact Roman WFI 18-detector footprints across all 12,830 WFI_IMAGE exposures.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import pathlib
import numpy as np
import pandas as pd

import sys
sys.path.insert(0, "./code")
from mult_lib import (
    WORK_DIR, RP_PATH, load_wfi_geom, to_uv, inside_poly, ang_sep_arcsec
)


def main():
    geom = load_wfi_geom()
    rp = pd.read_parquet(RP_PATH)
    rp_img = rp[
        (rp["exposure_type"].astype(str).str.upper() == "WFI_IMAGE")
        & rp["has_l4"].astype(bool)
        & rp["has_l2"].astype(bool)
    ].dropna(subset=["ra_ref", "dec_ref", "roll_ref", "ra_cen", "dec_cen"]).reset_index(drop=True)

    hosts = pd.read_csv(WORK_DIR / "master_hosts_656.csv")
    print(f"Checking exact 18-detector footprints for {len(hosts)} hosts across {len(rp_img)} L2+L4 exposures...")

    # Pre-extract arrays
    h_sid = hosts["source_id"].values
    h_ra = hosts["ra_2026p75"].values
    h_dec = hosts["dec_2026p75"].values

    hits = []
    for r in rp_img.itertuples(index=False):
        # Quick bounding check (0.45 deg from pointing center)
        d_deg = np.hypot((h_ra - r.ra_cen) * np.cos(np.radians(r.dec_cen)), h_dec - r.dec_cen)
        cand_idx = np.where(d_deg <= 0.48)[0]
        if len(cand_idx) == 0:
            continue
        u, v = to_uv(h_ra[cand_idx], h_dec[cand_idx], r.ra_ref, r.dec_ref, r.roll_ref)
        for det, poly in geom.items():
            ok = inside_poly(u, v, poly, margin=2.0)  # >= 2 arcsec (~18 px) from chip edge
            if np.any(ok):
                for loc_i in np.where(ok)[0]:
                    hi = int(cand_idx[loc_i])
                    hits.append({
                        "source_id": int(h_sid[hi]),
                        "prog": int(r.prog),
                        "visit": str(r.visit),
                        "exp": str(r.exp),
                        "det": int(det),
                        "filt": str(r.filt).lower(),
                        "start": str(r.start),
                        "exptime": float(r.exptime),
                        "roll_ref": float(r.roll_ref),
                    })

    cov = pd.DataFrame(hits)
    print(f"Total exact (host, exp, det) intersections: {len(cov)}")
    cov.to_parquet(WORK_DIR / "host_detector_exposures.parquet", index=False)

    # Summarize per host
    if len(cov):
        g = cov.groupby("source_id").agg(
            n_det_exps=("exp", "nunique"),
            n_det_filts=("filt", "nunique"),
            det_filts=("filt", lambda s: ",".join(sorted(set(s)))),
            det_progs=("prog", lambda s: ",".join(str(x) for x in sorted(set(s)))),
        ).reset_index()
        hosts_cov = hosts.merge(g, on="source_id", how="inner")
    else:
        hosts_cov = pd.DataFrame()

    hosts_cov.to_csv(WORK_DIR / "hosts_on_detectors.csv", index=False)
    print(f"\n=== EXACT DETECTOR-COVERED HOSTS ===")
    print(f"Total unique hosts on active WFI detectors (margin >= 2\"): {len(hosts_cov)}")
    ge2 = hosts_cov[hosts_cov["n_det_exps"] >= 2]
    print(f"With >= 2 exposures: {len(ge2)}")
    print(f"  Novel discovery pool (not in nss_resolved_pair): {(~ge2['in_nss_resolved_pair']).sum()}")
    print(f"  Blind positive controls (in nss_resolved_pair) : {ge2['in_nss_resolved_pair'].sum()}")
    print(f"  resolved_pair_orbit covered                    : {ge2['catalogs'].str.contains('resolved_pair_orbit').sum()}")
    print(f"  nss_multiple_orbits covered                    : {ge2['catalogs'].str.contains('nss_multiple_orbits').sum()}")
    print(f"  nss_acceleration_astro (plx>5) covered         : {ge2['catalogs'].str.contains('nss_acceleration_astro').sum()}")
    print(f"  Multi-filter (>=2 filters) covered             : {(ge2['n_det_filts'] >= 2).sum()}")
    print(f"  Nearby (< 100 pc, plx > 10) covered            : {(ge2['parallax'] > 10).sum()}")
    print(f"  Unsaturated/mildly sat (G > 13.0) covered      : {(ge2['phot_g_mean_mag'] > 13.0).sum()}")
    print("\nPrograms covering >=2-exposure hosts:")
    print(pd.Series(",".join(ge2["det_progs"].astype(str)).split(",")).value_counts().head(15).to_string())


if __name__ == "__main__":
    main()
