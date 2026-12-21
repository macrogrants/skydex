#!/usr/bin/env python3
"""Offline pure-stdlib verifier for tyche-2026-desi-southern-lrd-z045-080."""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    audit = json.loads((HERE / "audit_summary.json").read_text())
    with (HERE / "catalog.csv").open() as f:
        rows = list(csv.DictReader(f))

    lane = audit["zero_overlap_lane"]
    assert lane["catalogs_scanned"] == 18
    assert lane["total_spectra_scanned"] == 1340588
    assert lane["n_prior_art_collisions"] == 0
    assert audit["calibration_3c273"]["calibrated_ok"] is True
    assert len(rows) == 3

    lead = rows[0]
    assert lead["name"] == "DESI J143154.32+010935.7"
    assert lead["tier"] == "Primary_Thermal_Turnover_LRD"
    assert float(lead["beta_opt_fe"]) > 0.35
    assert float(lead["beta_uv"]) < -2.0
    assert float(lead["bb_fnu"]) > 1.8
    assert float(lead["joint_delta_bic_m2_minus_m1"]) > 60.0
    assert float(lead["joint_delta_bic_m3_minus_m1"]) > 95.0
    assert float(lead["unwise_w3_snr"]) < 3.0
    assert float(lead["local_star_psf_ratio"]) <= 1.25
    assert float(lead["wise_beam_nb_ratio"]) <= 0.20
    assert int(lead["n_xray_hits"]) == 0 and int(lead["n_radio_hits"]) == 0
    assert float(lead["log_lx_over_lbb_ul"]) < -0.9

    for r in rows[1:]:
        assert r["tier"] == "Warm_Dust_Transition_Analog"
        assert float(r["joint_delta_bic_m2_minus_m1"]) < 0.0
        assert float(r["unwise_w3_snr"]) >= 5.0
        assert int(r["n_xray_hits"]) == 0 and int(r["n_radio_hits"]) == 0
        assert float(r["log_lx_over_lbb_ul"]) < -1.2

    print("PASS: All zero-overlap, 3C 273 calibration, joint optical+W1/W2/W3 SED, PSF, and X-ray/radio assertions verified.")


if __name__ == "__main__":
    main()
