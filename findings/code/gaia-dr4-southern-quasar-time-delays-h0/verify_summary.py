#!/usr/bin/env python3
"""Standalone verification script for gaia-dr4-southern-quasar-time-delays-h0.

Reads the derived CSV/JSON tables bundled alongside this Skydex finding,
verifies consistency of the 5 first-ever Gaia DR4 Southern time delays,
the 2M1134-2103 3x3 quad delay covariance matrix, the HST PSF-subtracted
deflector & Einstein-ring fits, and the two-tier hierarchical H0 summary.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    manifest_path = HERE / "time_delay_cosmology_manifest.csv"
    hst_fits_path = HERE / "hst_deflector_fits.csv"
    ring_fits_path = HERE / "hst_einstein_ring_fits.csv"
    quad_cov_path = HERE / "quad_delay_covariances.json"
    h0_path = HERE / "hierarchical_h0_summary.json"

    with manifest_path.open(encoding="utf-8", newline="") as fh:
        manifest = list(csv.DictReader(fh))
    with hst_fits_path.open(encoding="utf-8", newline="") as fh:
        hst_fits = list(csv.DictReader(fh))
    with ring_fits_path.open(encoding="utf-8", newline="") as fh:
        ring_fits = list(csv.DictReader(fh))

    quad_cov = json.loads(quad_cov_path.read_text(encoding="utf-8"))
    h0_sum = json.loads(h0_path.read_text(encoding="utf-8"))

    active = [r for r in manifest if r["in_h0_hierarchy"].strip().lower() == "true"]
    assert len(manifest) == h0_sum["n_lenses_total"] == 18, f"Expected 18 manifest rows, got {len(manifest)}"
    assert len(active) == h0_sum["n_lenses_in_hierarchy"] == 6, f"Expected 6 active lenses, got {len(active)}"

    # Verify all 6 active lenses pass |dt|/sigma >= 3.0
    for row in active:
        dt = float(row["dt_ab_days"])
        err = float(row["dt_ab_err"])
        snr = abs(dt) / err
        assert snr >= 3.0, f"Active lens {row['known_label']} failed |dt|/sigma >= 3.0 ({snr:.2f})"

    # Verify 2M1134-2103 3x3 covariance matrix is symmetric positive-definite and rho_AB_AD ~ +0.74
    q = quad_cov["3541826024524572544"]
    cov = q["cov_days2"]
    rho_ab_ad = cov[0][2] / math.sqrt(cov[0][0] * cov[2][2])
    det_2x2 = cov[0][0] * cov[1][1] - cov[0][1] ** 2
    det_3x3 = (
        cov[0][0] * (cov[1][1] * cov[2][2] - cov[1][2] ** 2)
        - cov[0][1] * (cov[0][1] * cov[2][2] - cov[1][2] * cov[0][2])
        + cov[0][2] * (cov[0][1] * cov[1][2] - cov[1][1] * cov[0][2])
    )
    assert cov[0][0] > 0 and det_2x2 > 0 and det_3x3 > 0, "2M1134-2103 covariance is not SPD"
    assert abs(rho_ab_ad - 0.744) < 0.02, f"Unexpected rho_AB_AD: {rho_ab_ad:.3f}"

    # Verify HST Dossier #11 confirmation and J0504-2446 Einstein ring alignment
    d11 = next(r for r in hst_fits if "0557-2959" in r["label"])
    assert float(d11["calibrated_snr"]) > 25.0
    assert float(d11["r_A_arcsec"]) > float(d11["r_B_arcsec"])  # predicts dt_AB > 0

    j0504_light = next(r for r in hst_fits if r["label"] == "J0504-2446")
    j0504_ring = next(r for r in ring_fits if r["label"] == "J0504-2446")
    dpa = abs(float(j0504_ring["pa_mass_deg_eon"]) - float(j0504_light["pa_deg_eon"]))
    assert dpa < 3.0, f"J0504-2446 PA mismatch: {dpa:.1f} deg"

    tier2 = h0_sum["h0_epl_kappadr10_slacs_prior"]
    loo = h0_sum["v1_2_0_sensitivity"]["leave_one_out_no_j1335"]
    print(f"Manifest verified: {len(manifest)} total lenses, {len(active)} active Tier-2 lenses (all |dt|/sigma >= 3.0).")
    print(f"2M1134-2103 3x3 cov SPD verified: det={det_3x3:.2f} d^6, rho(AB,AD)={rho_ab_ad:+.3f}.")
    print(f"HST Dossier #11 verified: calibrated SNR={d11['calibrated_snr']}, r_A={d11['r_A_arcsec']}\" > r_B={d11['r_B_arcsec']}\".")
    print(f"HST J0504-2446 Einstein ring verified: RingSNR={j0504_ring['ring_snr']}, |PA_mass - PA_light|={dpa:.1f} deg.")
    print(f"Tier-2 H0 (N=6, SLACS prior): {tier2['median']:.1f} +{tier2['err_plus']:.1f}/-{tier2['err_minus']:.1f} km/s/Mpc.")
    print(f"Leave-one-out H0 (N=5, excl. SDSS J1335+0118): {loo['h0_median']:.1f} +{loo['err_plus']:.1f}/-{loo['err_minus']:.1f} km/s/Mpc ({loo['sigma_planck2018']} sigma Planck).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
