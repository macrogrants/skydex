#!/usr/bin/env python3
"""Offline pure-stdlib verifier for the GWOSC O3a asymmetric high-q (2,2)+(3,3) BBH search."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

POISSON_90_CL = -math.log(0.10)  # 2.3025850929940455


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> int:
    here = Path(__file__).resolve().parent
    seg_path = here / "o3a_segments_summary.json"
    trig_path = here / "benchmarks_and_triggers.csv"
    vt_path = here / "vt_upper_limits.csv"
    exp_path = here / "modeling_experiment.json"

    seg = json.loads(seg_path.read_text(encoding="utf-8"))
    exp = json.loads(exp_path.read_text(encoding="utf-8"))

    # 1. Verify canonical SHA-256 seal of modeling_experiment.json
    declared_sha = exp["experiment_sha256"]
    core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    recomputed_sha = canonical_sha256(core)
    assert recomputed_sha == declared_sha, (
        f"modeling_experiment.json SHA-256 mismatch: {recomputed_sha} != {declared_sha}"
    )

    # 2. Verify O3a exposure, catalog exclusion, bank, and empirical background
    lt = seg["livetime"]
    assert lt["n_stretches"] == 2
    assert lt["n_coincident_chunks"] == 50
    assert lt["hl_cat1_clean_sec"] == 164913
    assert math.isclose(lt["hl_cat1_clean_hours"], 45.8092, abs_tol=1e-4)
    assert lt["hl_cat2_clean_sec"] == 164700
    assert math.isclose(lt["hl_cat2_clean_hours"], 45.75, abs_tol=1e-4)
    assert sum(st["hl_cat1_clean_sec"] for st in seg["stretches"]) == lt["hl_cat1_clean_sec"]
    assert sum(st["hl_cat2_clean_sec"] for st in seg["stretches"]) == lt["hl_cat2_clean_sec"]

    ce = seg["catalog_exclusions"]
    assert ce["n_o3a_catalogs"] == 10
    assert ce["total_unique_o3a_events"] == 77
    assert ce["events_in_staged_stretches"] == 5

    bank = seg["template_bank"]
    assert bank["total"] == 1080
    assert sum(bank["subbanks"].values()) == 1080

    bg = seg["search_and_background"]
    assert bg["n_time_slides"] == 400
    assert math.isclose(bg["bg_cat1_years"], 2.0903, abs_tol=1e-4)
    assert math.isclose(bg["rho_hm_rank_at_far_1yr"], 11.04, abs_tol=1e-3)
    assert bg["n_zero_lag_hl_total"] == 55
    assert bg["n_novel_far_lt_1yr"] == 0
    assert bg["gw190814_bulk_lv_rank"] > bg["gw190814_bulk_lv_bg_max_rank"]

    # 3. Verify benchmarks and top 10 novel triggers table
    with trig_path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by_id = {r["record_id"]: r for r in rows}
    benchmarks = [r for r in rows if r["category"] == "o3a_benchmark"]
    novels = [r for r in rows if r["category"] == "novel_trigger"]
    assert len(benchmarks) == 5
    assert len(novels) == 10

    gw190814 = by_id["GW190814"]
    assert gw190814["blind_recovered"] == "True"
    assert gw190814["passes_m3"] == "True"
    assert gw190814["forensic_verdict"] == "PASS_FORENSICS"
    assert float(gw190814["rho_hm_rank"]) > bg["rho_hm_rank_at_far_1yr"]
    assert math.isclose(float(gw190814["drho2_33_coh"]), 37.6825, abs_tol=0.01)
    assert math.isclose(float(gw190814["indep_drho2_33"]), 28.4226, abs_tol=0.01)

    gw190412 = by_id["GW190412"]
    assert gw190412["blind_recovered"] == "True"
    assert gw190412["forensic_verdict"] == "PASS_FORENSICS"

    gw190413a = by_id["GW190413_052954"]
    assert gw190413a["blind_recovered"] == "True"
    assert gw190413a["passes_m3"] == "True"

    # Zero novel triggers with FAR < 1 yr^-1; NOVEL_01 and NOVEL_02 glitch-vetoed
    for nr in novels:
        assert float(nr["far_cat1_yr"]) > 1.0
    assert by_id["NOVEL_01"]["passes_m3"] == "False"
    assert float(by_id["NOVEL_01"]["chi2_det_a"]) > 30.0
    assert by_id["NOVEL_02"]["passes_m3"] == "False"
    assert float(by_id["NOVEL_02"]["chi2_det_a"]) > 10000.0
    assert math.isclose(float(by_id["NOVEL_03"]["far_cat1_yr"]), 64.8229, abs_tol=0.05)
    assert math.isclose(float(by_id["NOVEL_03"]["p_astro_cat1"]), 0.1879, abs_tol=0.002)

    # 4. Verify modeling experiment controls, blind challenge, transfer, perturbations, leakage
    rc = exp["real_controls"]
    assert rc["negative_total"] == 50 and rc["negative_false_positives"] == 0
    assert rc["positive_total"] == 5 and rc["positive_wins"] == 3

    bc = exp["blind_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert bc["positive_total"] == 20 and bc["positive_wins"] == 14
    assert bc["negative_total"] == 20 and bc["negative_false_positives"] == 7
    assert math.isclose(bc["roc_auc"], 0.81, abs_tol=1e-4)

    lk = exp["leakage_check"]
    assert lk["folds_checked"] == 6
    assert lk["max_abs_prediction_delta"] == 0.0

    bt = exp["bidirectional_transfer"]
    assert math.isclose(bt["forward"]["held_out_hm_minus_22_dlogL"], 8.2584, abs_tol=1e-3)
    assert bt["forward"]["hypothesis_score"] > max(bt["forward"]["rivals"].values())
    assert bt["reverse"]["hypothesis_score"] > max(bt["reverse"]["rivals"].values())

    perts = exp["perturbations"]
    assert len(perts) == 7
    assert all(p["hypothesis_wins"] and not p["bound_hit"] for p in perts)

    # 5. Verify calibrated <VT>(m1, q) and R_90 = 2.302585 / <VT> across all 16 grid cells
    with vt_path.open("r", encoding="utf-8", newline="") as f:
        vt_rows = list(csv.DictReader(f))
    assert len(vt_rows) == 16
    tot_inj = sum(int(r["n_inj"]) for r in vt_rows)
    tot_rec_22 = sum(int(r["n_rec_22"]) for r in vt_rows)
    tot_rec_hm = sum(int(r["n_rec_hm"]) for r in vt_rows)
    assert tot_inj == 320 and tot_rec_22 == 134 and tot_rec_hm == 135

    r90_vals = []
    for r in vt_rows:
        vt_hm = float(r["vt_hm_gpc3_yr"])
        r90_str = r["r90_hm_gpc3_yr_inv"].strip()
        if vt_hm == 0.0:
            assert r90_str == ""
        else:
            r90_obs = float(r90_str)
            r90_exp = POISSON_90_CL / vt_hm
            assert math.isclose(r90_obs, r90_exp, rel_tol=1e-3), (
                f"R90 mismatch for m1={r['m1_src_msun']}, q={r['q']}: {r90_obs} vs {r90_exp}"
            )
            r90_vals.append(r90_obs)

    best_r90 = min(r90_vals)
    worst_r90 = max(r90_vals)
    assert math.isclose(best_r90, 129.8421, abs_tol=0.1)
    assert math.isclose(worst_r90, 31176.5484, abs_tol=1.0)

    print("GWOSC O3a High-q (2,2)+(3,3) Null Search Verification: PASS")
    print(f"  Exposure         : {lt['hl_cat1_clean_hours']:.4f} h CAT1 ({lt['hl_cat2_clean_hours']:.4f} h CAT2), 50 H1+L1 chunks, 2 stretches")
    print(f"  Excluded catalog : {ce['total_unique_o3a_events']} unique O3a events across {ce['n_o3a_catalogs']} catalogs (5 in stretches)")
    print(f"  Bank & background: {bank['total']} templates, {bg['n_time_slides']} slides ({bg['bg_cat1_years']:.4f} yr), FAR=1/yr at rho={bg['rho_hm_rank_at_far_1yr']:.2f}")
    print(f"  Blind recoveries : GW190814 (#1 bulk L1+V1 rho={bg['gw190814_bulk_lv_rank']:.2f}; 3-det rho={bg['gw190814_3det_rank']:.2f}, d_rho2_33={bg['gw190814_3det_drho2_33']:.2f} / indep {bg['gw190814_indep_drho2_33']:.2f}), GW190412, GW190413_052954")
    print(f"  Novel mergers    : {bg['n_novel_far_lt_1yr']} with FAR < 1/yr (55 zero-lag H1+L1 triggers; cleanest NOVEL_03 FAR=64.82/yr, p_astro=0.19)")
    print(f"  Controls & blind : 0/50 real glitch FP; blind 14/20 TP, 7/20 FP (max rho<=7.36), ROC-AUC={bc['roc_auc']:.3f}, leakage={lk['max_abs_prediction_delta']:.1f}")
    print(f"  VT & R90 bounds  : {tot_rec_hm}/{tot_inj} injections recovered (16 cells); R90 = {best_r90:.1f} to {worst_r90:.1f} Gpc^-3 yr^-1")
    print(f"  Sealed bundle    : modeling_experiment.json verified ({declared_sha[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
