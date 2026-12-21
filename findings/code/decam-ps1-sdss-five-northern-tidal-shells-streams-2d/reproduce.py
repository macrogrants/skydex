"""Offline pure-stdlib verifier for decam-ps1-sdss-five-northern-tidal-shells-streams-2d."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    bundle = json.loads((HERE / "northern_tidal_v2_bundle.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    csv_rows = list(csv.DictReader(open(HERE / "discoveries_summary.csv", encoding="utf-8")))

    # 1. Verify sealed modeling_experiment.json SHA-256
    rec_sha = exp["experiment_sha256"]
    comp_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert comp_sha == rec_sha, f"modeling_experiment SHA-256 mismatch: {comp_sha} != {rec_sha}"

    # 2. Verify CSV rows match frozen bundle discoveries exactly (table-to-data hygiene)
    discs = bundle["discoveries"]
    assert len(csv_rows) == 5 and len(discs) == 5, f"Expected 5 discoveries, got {len(csv_rows)}"
    cut = bundle["discovery_cut"]
    for row, d in zip(csv_rows, discs):
        assert row["host_name"] == d["host_name"]
        assert abs(float(row["ra_deg"]) - d["ra_deg"]) < 1e-4
        assert abs(float(row["dec_deg"]) - d["dec_deg"]) < 1e-4
        assert float(row["dec_deg"]) > 10.0, f"Disjoint Northern footprint violated: {row['dec_deg']}"
        assert float(row["ebv_sfd"]) < 0.06, f"Low-cirrus cut violated: {row['ebv_sfd']}"
        assert float(row["min_prior_skydex_sep_deg"]) >= 2.0
        assert float(row["bi_snr_gr"]) >= cut["bi_snr_min"]
        assert float(row["bi_dchi2_vs_best_rival"]) >= cut["bi_dchi2_riv_min"]
        assert float(row["snr_r_to_z"]) >= cut["z_snr_min"]
        assert float(row["leakage_max_diff"]) == 0.0
        # Multi-facility confirmation: either PS1 r+i >= 5.0 or SDSS r+i >= 5.0
        assert max(float(row["ps1_ri_snr"]), float(row["sdss_ri_snr"])) >= 5.0

    # 3. Verify real-sky controls & recompute Real ROC-AUC
    rc = bundle["real_controls"]
    pos_w = rc["well_contained_positives"]
    negs = rc["negatives_and_impostors"]
    real_fp_disc = sum(1 for x in negs if x["bi_snr"] >= cut["bi_snr_min"] and x["bi_dchi2_riv"] >= cut["bi_dchi2_riv_min"])
    assert real_fp_disc == 0, f"Expected 0 real FP at discovery cut, got {real_fp_disc}"
    real_auc = roc_auc([x["score"] for x in pos_w], [x["score"] for x in negs])
    assert abs(real_auc - exp["real_controls"]["rank_fraction"]) < 1e-3

    # 4. Recompute blinded independent-generator ROC-AUC & verify 0/22 decoy FP
    bc = bundle["blind_challenge"]
    items = bc["items"]
    b_pos = [x for x in items if x["is_positive"]]
    b_neg = [x for x in items if not x["is_positive"]]
    assert len(b_pos) == 22 and len(b_neg) == 22
    b_fp = sum(1 for x in b_neg if x["predicted_positive"])
    assert b_fp == 0, f"Expected 0 blinded decoy FP, got {b_fp}"
    b_auc = roc_auc([x["score"] for x in b_pos], [x["score"] for x in b_neg])
    assert abs(b_auc - bc["unblind_summary"]["roc_auc"]) < 1e-6

    print(f"VERIFIED 5 Northern/Equatorial tidal discoveries across {bundle['science_sample_screened']} isolated hosts:")
    for d in discs:
        print(
            f"  - {d['host_name']:11s} ({d['cross_id']:24s}) z={d['z_spec']:.4f} M_r={d['M_r_mag']:.1f} "
            f"R={d['r_feat_kpc']:4.1f} kpc mu_g0={d['mu_g0_mag_arcsec2']:.2f} "
            f"biSNR={d['bi_snr_gr']:.1f}s (+{d['bi_dchi2_vs_best_rival']:.1f}) "
            f"z={d['snr_r_to_z']:.1f}s PS1={d['ps1_ri_snr']:.1f}s SDSS={d['sdss_ri_snr']:.1f}s P={d['perturbations_passed']}"
        )
    print(f"Real-sky controls: {len(pos_w)} well-contained POS vs {len(negs)} NEG/impostors -> ROC-AUC={real_auc:.4f}, 0/{len(negs)} FP at discovery cut")
    print(f"Blinded N=44 challenge (SHA-256={bc['predictions_sha256'][:16]}...): ROC-AUC={b_auc:.4f}, 0/22 decoy FP")
    print(f"Modeling experiment SHA-256={rec_sha[:16]}... verified; leakage_max_diff=0.0 across 5/5 discoveries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
