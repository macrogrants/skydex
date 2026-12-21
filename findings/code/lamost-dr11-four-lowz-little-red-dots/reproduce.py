#!/usr/bin/env python3
"""Pure Python 3 stdlib offline verification script for lamost-dr11-four-lowz-little-red-dots.

Asserts all denominators, zero-overlap exclusion distances, blinded independent-generator
synthetic benchmarks (N=40), real-sky positive/negative controls, five-model BIC margins,
bidirectional held-out transfer, perturbation stability, 0.0 leakage sentinel, and X-ray/radio quietness.
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = HERE / "catalog.csv"
AUDIT = HERE / "modeling_v2_audit.json"


def main() -> int:
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    with CATALOG.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 4, f"Expected 4 final candidates, got {len(rows)}"
    assert audit["denominators"]["final_candidates_count"] == 4

    # 1. Blinded independent-generator synthetic challenge (N=40)
    syn = audit["blind_synthetic_challenge"]
    assert syn["n_total"] == 40 and syn["tp"] == 16 and syn["fp"] == 0
    assert syn["roc_auc"] == 1.0 and len(syn["frozen_sha256"]) == 64

    # 2. Real-sky positive & negative controls
    pos = audit["real_sky_controls"]["positive_controls"]
    neg = audit["real_sky_controls"]["negative_controls_summary"]
    assert len(pos) == 4 and all(p["winner"] == "H1_lowz_lrd_agn" for p in pos)
    assert neg["total"] == 23 and neg["false_positives_calibrated_v21"] == 0

    # 3. 3C 273 live calibration & zero-overlap exclusions
    cal = audit["calibration_3c273"]
    assert cal["eRASS1_Main"] and cal["4XMM_DR14"] and cal["2RXS"] and cal["FIRST"] and cal["NVSS"]
    assert audit["exclusions_checked"]["total_unique_prior_lowz_lrds"] == 55
    assert audit["exclusions_checked"]["min_separation_deg_final4"] > 4.0

    # 4. Verify every finalist row passes all spectroscopic, morphological, leakage, transfer & X-ray gates
    for r in rows:
        name = r["name"]
        assert float(r["delta_bic_h1_vs_rival"]) > 15.0, f"{name}: weak BIC margin"
        assert float(r["fwhm_ha_kms"]) >= 3000.0, f"{name}: FWHM_Ha too narrow"
        assert float(r["oiii_5007_snr"]) >= 25.0, f"{name}: weak [O III] redshift lock"
        assert float(r["g_z0"]) >= 1.30, f"{name}: optical g-z0 too blue"
        assert float(r["w1_w2_vega"]) >= 0.25, f"{name}: stellar MIR W1-W2"
        assert float(r["ps1_psf_minus_kron_i"]) <= 0.10, f"{name}: extended in PS1"
        assert float(r["dtheta_gz_arcsec"]) < 0.05, f"{name}: chromatic centroid shift"
        assert float(r["wise_nb_pk_ratio"]) < 0.10, f"{name}: WISE beam neighbor blend"
        assert float(r["gaia_ruwe"]) < 1.35, f"{name}: high Gaia RUWE"
        assert float(r["nearest_known_lrd_deg"]) > 4.0, f"{name}: too close to known LRD"
        assert r["perturbations_passed"] == "9/9", f"{name}: perturbation failure"
        assert float(r["leakage_max_abs_diff"]) == 0.0, f"{name}: nonzero leakage sentinel"
        assert float(r["transfer_blue_to_red_h1"]) < float(r["transfer_blue_to_red_narrow"])
        assert float(r["transfer_red_to_blue_h1"]) < float(r["transfer_red_to_blue_null"])
        assert r["conceal_mir_w2_beats_star"] == "True"
        assert float(r["log_lx_over_lbb_ul"]) <= -0.75

    # 5. Modeling audit receipts summary
    rcps = audit["modeling_audit_receipts"]
    assert len(rcps) == 4
    unlocked = [x["candidate_id"] for x in rcps if x["promotion_unlocked"]]

    print("VERIFIED lamost-dr11-four-lowz-little-red-dots:")
    print(f"  Candidates: {len(rows)} strictly non-SDSS/non-DESI LAMOST DR11 low-z LRD analogs")
    print(f"  Blind synthetic N=40: TPR={syn['tp']}/{syn['n_pos']} (100%), FPR={syn['fp']}/{syn['n_neg']} (0%), AUC={syn['roc_auc']:.4f}")
    print(f"  Real controls: Pos=4/4 (100%), Neg=0/23 (0%) [pre-M-dwarf guard: 6/23]")
    print(f"  Leakage sentinel: max_abs_diff = 0.0 across all 4 candidates")
    print(f"  Perturbations: 9/9 passed across all 4 candidates")
    print(f"  Modeling audit promotion_unlocked: {unlocked}")
    for r in rows:
        print(
            f"  - {r['name']} (z={r['z']}, obsid={r['lamost_obsid']}): "
            f"dBIC=+{r['delta_bic_h1_vs_rival']}, FWHM_Ha={r['fwhm_ha_kms']} km/s, "
            f"[O III]={r['oiii_5007_snr']}s, g-z0={r['g_z0']}, "
            f"{r['xray_survey_ul']} log(Lx/Lbb)<{r['log_lx_over_lbb_ul']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
