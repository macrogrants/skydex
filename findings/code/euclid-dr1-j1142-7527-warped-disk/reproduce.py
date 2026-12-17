#!/usr/bin/env python3
"""
Zero-dependency summary verifier for Euclid DR1 1755049177754606951 (EUCL J114201.18+752738.5).

Verifies the archived 16-target Lane 5A audit ledger (`audit_5a_raw.json`) and deterministic
FITS-level verification receipt (`verification_receipt.json`). For full raw-FITS pixel-level
reproduction (< 5 s, numpy+scipy only), see `verify.py` in the pinned companion repository:
  https://github.com/jrobert1430-cyber/euclid-dr1-warped-disk-audit/tree/c2bd39c
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    audit = json.loads((HERE / "audit_5a_raw.json").read_text())
    receipt = json.loads((HERE / "verification_receipt.json").read_text())

    targets = audit["targets"]
    survivors = [t for t in targets if str(t["object_id"]) == "1755049177754606951"]
    assert len(targets) == 16, f"Expected 16 gated targets, got {len(targets)}"
    assert len(survivors) == 1, "Expected sole survivor 1755049177754606951"
    assert receipt["ALL_CONTROLS_PASSED"] is True, f"Controls failed: {receipt['controls']}"

    morph = receipt["euclid_vis_morphology"]
    w20 = receipt["ridge_warp_analysis"]["spacing_0p20arcsec_psf_indep"]
    w30 = receipt["ridge_warp_analysis"]["spacing_0p30arcsec_psf_indep"]
    wnc = receipt["ridge_warp_analysis"]["clump_excluded_minus1p0_to_plus0p5"]
    ls = receipt["legacy_surveys_dr9"]
    sed = receipt["sed_7band_bandpass_fit"]

    summary = {
        "object_id": receipt["target_id"],
        "ra_deg": receipt["ra_deg"],
        "dec_deg": receipt["dec_deg"],
        "gated_targets_killed": f"{receipt['lane5a_audit']['n_killed']}/{receipt['lane5a_audit']['n_gated_targets']}",
        "vis_fwhm_arcsec": [morph["maj_fwhm_arcsec"], morph["min_fwhm_arcsec"]],
        "pa_astro_deg_e_of_n": morph["pa_astro_deg_e_of_n"],
        "u_warp_0p20": {
            "a2_arcsec_inv": w20["u_type_a2_arcsec_inv"],
            "F": w20["f_stat_u"],
            "p": w20["p_val_u"],
            "delta_bic": w20["delta_bic_u_minus_lin"],
        },
        "u_warp_0p30": {
            "a2_arcsec_inv": w30["u_type_a2_arcsec_inv"],
            "F": w30["f_stat_u"],
            "p": w30["p_val_u"],
            "delta_bic": w30["delta_bic_u_minus_lin"],
        },
        "u_warp_clump_excluded_p": wnc["p_val_u"],
        "ls_dr9_paired_rz_emp_snr": ls["joint_rz_paired_empirical_snr"],
        "ls_dr9_centroid_sep_arcsec": ls["total_sep_arcsec"],
        "sed_z_phot": sed["dusty_balmer_z_best"],
        "sed_z_90pct": sed["z_90pct_range"],
        "sed_chi2_balmer_vs_powerlaw": [sed["dusty_balmer_chi2"], sed["powerlaw_chi2"]],
        "all_controls_passed": receipt["ALL_CONTROLS_PASSED"],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
