#!/usr/bin/env python3
"""Deterministic offline verification of the bundled Roman x Gaia DR4 gravitational lens tables."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import pathlib
import sys
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    cf = pd.read_csv(HERE / "cut_flow_real_vs_ctrl.csv")
    emp = pd.read_csv(HERE / "deep_empirical_psf_fits.csv")
    head = pd.read_csv(HERE / "headline_candidates.csv")
    lat = pd.read_csv(HERE / "latent_check_summary.csv")

    real = cf[cf["sample"] == "REAL"].iloc[0]
    assert int(real["cut1_extragal_lens_ids"]) == 4308, "Unexpected Cut 1 count"
    assert int(real["cut2_unique_systems"]) == 1350, "Unexpected Cut 2 count"
    assert int(real["cut3_astrom_systems"]) == 659, "Unexpected Cut 3 count"
    assert int(real["cut4_survivor_systems"]) == 645, "Unexpected Cut 4 count"
    assert len(cf[cf["sample"].str.startswith("CTRL_")]) == 4, "Expected 4 displaced control sets"

    # Verify Tier-1 candidates have extended red lens galaxies (Re >= 0.35", dchi2 >= 2000)
    tier1 = ["DR4Gaia161817.586+552225.13", "DR4Gaia032326.933-370534.72", "DR4Gaia175015.227+641521.72"]
    for nm in tier1:
        r = head[head["name"] == nm].iloc[0]
        assert float(r["re_arcsec"]) >= 0.35, f"{nm} Re too small"
        assert float(r["dchi2"]) >= 2000.0, f"{nm} dchi2 too small"

    # Verify blind positive controls recovered
    for nm in ["SDSS J100201.50+020329.4", "DR4Gaia100043.128+020637.40"]:
        r = head[head["name"] == nm].iloc[0]
        assert float(r["re_arcsec"]) >= 0.40 and float(r["dchi2"]) >= 5000.0, f"Positive control {nm} failed"

    # Verify 0/3 stellar binary null controls have extended red galaxy (Re >= 0.35" and dchi2 >= 2000)
    stars = head[head["group"] == "STAR_NULL_CTRL"]
    assert len(stars) == 3, "Expected 3 stellar binary null controls"
    n_star_fp = int(((stars["re_arcsec"] >= 0.35) & (stars["dchi2"] >= 2000.0)).sum())
    assert n_star_fp == 0, f"Stellar null control false positive: {n_star_fp}"

    # Verify persistence check clear on all 4 novel candidates
    for cid in ["1429444899421944192", "4854553435330302592", "1440729913107696640", "2098049059754858240"]:
        lr = lat[lat["id"].astype(str) == cid]
        assert len(lr) == 1 and int(lr.iloc[0]["n_fail"]) == 0, f"Latent check failed for {cid}"

    print("OFFLINE VERIFY OK: Cut flow (REAL vs 4x CTRL), 3 Tier-1 + 1 Class-IV candidates, 2/2 blind controls, 0/3 stellar null FPs, and persistence audit all verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
