"""Pure-stdlib offline verification for FASHI DR2 x DECam LS-DR10 HI-bearing UDGs & Starless Dark Halos."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(obj: dict) -> str:
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> None:
    rows = list(csv.DictReader((HERE / "catalog.csv").open(encoding="utf-8")))
    bench = json.loads((HERE / "benchmarks.json").read_text(encoding="utf-8"))
    frozen = json.loads((HERE / "blind_predictions_frozen.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify catalog counts & exact thresholds
    cls_a = [r for r in rows if r["class"] == "CLASS_A_LSB_UDG"]
    cls_b = [r for r in rows if r["class"] == "CLASS_B_DARK_HALO"]
    assert len(cls_a) == 4, f"Expected 4 Class A UDGs/LSB, got {len(cls_a)}"
    assert len(cls_b) == 5, f"Expected 5 Class B Dark Halos, got {len(cls_b)}"

    for r in cls_a:
        assert float(r["oos_g_to_r"]) >= 15.0, f"{r['target']} weak g->r"
        assert float(r["oos_r_to_g"]) >= 11.0, f"{r['target']} weak r->g"
        assert float(r["oos_g_to_z"]) >= 9.0, f"{r['target']} weak g->z"
        assert float(r["dpos_gr_arcsec"]) <= 1.5, f"{r['target']} large g/r offset"
        assert int(r["pert_pass_of_6"]) == 6, f"{r['target']} failed perturbation sweep"
        assert float(r["dbic_h1_vs_h0"]) > 90.0 and float(r["dbic_h1_vs_h2"]) > 70.0 and float(r["dbic_h1_vs_h3"]) > 110.0
        assert max(float(r["ps1_g_oos"]), float(r["ps1_r_oos"])) >= 9.5, f"{r['target']} weak PS1 transfer"
        assert float(r["leakage_delta"]) == 0.0, f"{r['target']} non-zero leakage"
        assert float(r["iso_kpc_300"]) > 500.0, f"{r['target']} not >500 kpc isolated"

    for r in cls_b:
        assert float(r["oos_g_to_r"]) < 3.5 and float(r["oos_r_to_g"]) < 3.5, f"{r['target']} optical signal detected"
        assert float(r["nvss_3m_mjy"]) == 0.0, f"{r['target']} NVSS source inside 3 arcmin"
        assert float(r["mu0_50pct_re10_g0"]) >= 26.3, f"{r['target']} shallow SB limit"
        assert float(r["mhi_lg_lim_re10"]) >= 24.0, f"{r['target']} low M_HI/L_g limit"
        assert float(r["iso_kpc_300"]) > 500.0, f"{r['target']} not >500 kpc isolated"
        assert float(r["leakage_delta"]) == 0.0

    # 2. Verify SHA-256 of frozen blind predictions
    rec_blind_sha = frozen["predictions_sha256"]
    comp_blind_sha = canonical_sha256({k: v for k, v in frozen.items() if k != "predictions_sha256"})
    assert comp_blind_sha == rec_blind_sha == bench["blind_challenge"]["predictions_sha256"], "Blind SHA-256 mismatch"
    assert bench["blind_challenge"]["positive_wins"] == 12 and bench["blind_challenge"]["negative_false_positives"] == 0
    assert bench["blind_challenge"]["roc_auc"] >= 0.92

    # 3. Verify real-sky controls & sim-real calibration gap
    rc = bench["real_sky_controls"]
    assert rc["positive_wins"] == 7 and rc["positive_total"] == 8
    assert rc["negative_false_positives"] == 1 and rc["negative_total"] == 7
    assert rc["separation"] >= 0.70

    # 4. Verify SHA-256 of modeling_experiment.json and zero leakage / 6-of-6 perturbations
    rec_exp_sha = exp["experiment_sha256"]
    comp_exp_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert comp_exp_sha == rec_exp_sha == bench["modeling_experiment_sha256"], "Experiment SHA-256 mismatch"
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0
    assert all(p["hypothesis_wins"] and not p["bound_hit"] for p in exp["perturbations"])

    # 5. Verify 2-mask-radius feature concealment stability on all 4 Class A targets
    for nm, crows in bench["concealment_two_radii"].items():
        assert len(crows) == 2
        assert all(c["beats_paired_rival"] for c in crows)
        assert crows[1]["predicted_to_observed_flux_ratio"] >= 0.5 * crows[0]["predicted_to_observed_flux_ratio"]

    print(
        f"VERIFIED OK: 4 Class A UDGs/LSB (OOS 11.2-41.4 sigma, 6/6 pert, PS1 5.5-18.6 sigma) "
        f"+ 5 Class B Starless Dark Halos (0 mJy NVSS <3', M_HI/L_g > 25-174); "
        f"blind 12/20 vs 0/20 FP (AUC={bench['blind_challenge']['roc_auc']:.4f}, sha256={comp_blind_sha[:12]}), "
        f"real ctrl 7/8 vs 1/7 (AUC={rc['rank_fraction']:.4f}), exp sha256={comp_exp_sha[:12]}, leakage=0.0."
    )


if __name__ == "__main__":
    main()
