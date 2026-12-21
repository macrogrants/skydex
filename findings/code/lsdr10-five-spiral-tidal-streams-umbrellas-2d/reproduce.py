"""Offline pure-stdlib verifier for lsdr10-five-spiral-tidal-streams-umbrellas-2d.

Uses Python 3 standard library only (zero third-party dependencies).
Verifies:
  1. Sealed modeling_experiment.json cryptographic integrity, bidirectional transfer,
     zero-leakage sentinel, concealment, and 7-sweep perturbations for ESO 305-025.
  2. All five spiral tidal discoveries in targets_summary.csv, recomputing distance
     modulus, physical radius, Bell et al. (2003) progenitor stellar mass, and Delta BIC.
  3. Real-sky benchmark ROC-AUC (10 known spiral streams vs 11 negative controls) and
     frozen N=30 blind synthetic challenge metrics + simulation-vs-real gap.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
M_R_SUN_AB = 4.65  # Willmer (2018) r-band AB solar absolute magnitude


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
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))
    bc = json.loads((HERE / "blind_and_controls.json").read_text(encoding="utf-8"))
    with (HERE / "targets_summary.csv").open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    # 1. Verify sealed modeling_experiment.json SHA-256 and gates
    rec_sha = exp["experiment_sha256"]
    comp_sha = canonical_sha256({k: v for k, v in exp.items() if k != "experiment_sha256"})
    assert comp_sha == rec_sha, f"modeling_experiment SHA-256 mismatch: {comp_sha} != {rec_sha}"
    assert exp["leakage_check"]["max_abs_param_diff"] == 0.0
    assert exp["leakage_check"]["max_abs_prediction_delta"] == 0.0

    bt = exp["bidirectional_transfer"]
    fwd_best_riv = min(bt["forward"]["rivals"].values())
    rev_best_riv = min(bt["reverse"]["rivals"].values())
    fwd_margin = fwd_best_riv - bt["forward"]["hypothesis_score"]
    rev_margin = rev_best_riv - bt["reverse"]["hypothesis_score"]
    assert fwd_margin > 0.0 and rev_margin > 0.0, "M3 must beat all rivals in both directions"
    assert all(p["hypothesis_wins"] and not p["bound_hit"] for p in exp["perturbations"])

    # 2. Verify all 5 discoveries in targets_summary.csv & recompute Bell+03 progenitor masses
    assert len(rows) == 5, f"Expected 5 discoveries, got {len(rows)}"
    expected_hosts = ["ESO 305-025", "NGC 4023", "ESO 343-024", "NGC 2987", "UGC 04861"]
    assert [r["host_name"] for r in rows] == expected_hosts

    recomputed_rows = []
    for r in rows:
        d_mpc = float(r["d_mpc"])
        ebv = float(r["ebv_sfd"])
        abs_b = abs(float(r["gal_b_deg"]))
        r_arcsec = float(r["r_stream_arcsec"])
        r_kpc = float(r["r_stream_kpc"])
        r_over_r26 = float(r["r_ell_over_r26"])
        m_r = float(r["m_r_stream"])
        M_r = float(r["M_r_stream"])
        gr0 = float(r["g_minus_r_0"])
        log_m_tab = float(r["log_mstar_prog"])
        snr_g2r = float(r["snr_g_to_r"])
        snr_r2g = float(r["snr_r_to_g"])
        bi_snr = float(r["bi_snr_gr"])
        dbic_r = float(r["dbic_m3_vs_m0_r"])
        dbic_g = float(r["dbic_m3_vs_m0_g"])
        sf_snr = float(r["best_second_facility_snr"])

        assert ebv < 0.06, f"E(B-V) >= 0.06 for {r['host_name']}"
        assert abs_b > 30.0, f"|b| <= 30 deg for {r['host_name']}"
        assert r_over_r26 > 1.0, f"M3 not outside R26 for {r['host_name']}"
        assert float(r["leakage_max_diff"]) == 0.0
        assert r["nominal_bound_hit"] == "False"
        assert abs(bi_snr - min(snr_g2r, snr_r2g)) < 0.02
        assert dbic_r > 25.0 and dbic_g > 25.0
        assert sf_snr >= 4.0

        # Recompute distance modulus, physical radius, and Bell et al. (2003) progenitor mass
        dm = 5.0 * math.log10(d_mpc) + 25.0
        M_r_calc = m_r - dm
        assert abs(M_r_calc - M_r) < 0.015, f"M_r mismatch for {r['host_name']}: {M_r_calc} vs {M_r}"
        r_kpc_calc = r_arcsec * d_mpc * 1000.0 / 206264.8
        assert abs(r_kpc_calc - r_kpc) < 0.05, f"R_kpc mismatch for {r['host_name']}"

        gr_ml = max(0.15, min(1.05, gr0))
        log_ml_r = -0.306 + 1.097 * gr_ml
        L_r_sun = 10.0 ** (-0.4 * (M_r_calc - M_R_SUN_AB))
        log_m_calc = math.log10(L_r_sun * (10.0 ** log_ml_r))
        assert abs(log_m_calc - log_m_tab) < 0.01, (
            f"Bell+03 log M_* mismatch for {r['host_name']}: {log_m_calc:.3f} vs {log_m_tab:.3f}"
        )
        recomputed_rows.append((r["host_name"], r["morphtype"], d_mpc, r_kpc_calc, float(r["mu_r_mean"]), gr0, log_m_calc, bi_snr, min(dbic_r, dbic_g), sf_snr))

    # Cross-check ESO 305-025 bidirectional transfer margins against targets_summary.csv
    eso_row = rows[0]
    assert abs(fwd_margin - float(eso_row["dbic_oos_g_to_r_vs_best_rival"])) < 0.02
    assert abs(rev_margin - float(eso_row["dbic_oos_r_to_g_vs_best_rival"])) < 0.02

    # 3. Recompute real-sky benchmark ROC-AUC (10 known streams vs 11 real negative controls)
    rb_items = bc["real_sky_benchmarks"]["items"]
    rb_pos = [x for x in rb_items if x["is_positive"]]
    rb_neg = [x for x in rb_items if not x["is_positive"]]
    assert len(rb_pos) == 10 and len(rb_neg) == 11
    rb_tp = sum(1 for x in rb_pos if x["detected"])
    rb_fp = sum(1 for x in rb_neg if x["detected"])
    assert rb_tp == 6 and rb_fp == 0
    rb_auc = roc_auc([x["score"] for x in rb_pos], [x["score"] for x in rb_neg])
    assert abs(rb_auc - bc["real_sky_benchmarks"]["summary"]["real_sky_roc_auc"]) < 1e-4
    assert abs(rb_auc - exp["real_controls"]["rank_fraction"]) < 1e-4

    # 4. Recompute blind synthetic challenge metrics & sim-vs-real gap (N=30)
    bl = bc["blind_synthetic_challenge"]
    bl_items = bl["items"]
    bl_pos = [x for x in bl_items if x["is_positive"]]
    bl_neg = [x for x in bl_items if not x["is_positive"]]
    assert len(bl_pos) == 15 and len(bl_neg) == 15
    bl_tp = sum(1 for x in bl_pos if x["predicted_positive"])
    bl_fp = sum(1 for x in bl_neg if x["predicted_positive"])
    assert bl_tp == 1 and bl_fp == 1
    bl_auc = roc_auc([x["score"] for x in bl_pos], [x["score"] for x in bl_neg])
    assert abs(bl_auc - bl["unblind_summary"]["roc_auc"]) < 1e-4
    assert abs(bl_auc - exp["blind_challenge"]["roc_auc"]) < 1e-4

    # Check impostor breakdown: 0/4 cirrus, 0/4 spiral warps, 0/3 bg groups, 1/4 PSF ghost
    by_cls = {}
    for x in bl_neg:
        by_cls.setdefault(x["class"], []).append(x["predicted_positive"])
    assert sum(by_cls["impostor_real_cirrus"]) == 0 and len(by_cls["impostor_real_cirrus"]) == 4
    assert sum(by_cls["impostor_outer_spiral_warp"]) == 0 and len(by_cls["impostor_outer_spiral_warp"]) == 4
    assert sum(by_cls["impostor_bg_galaxy_group"]) == 0 and len(by_cls["impostor_bg_galaxy_group"]) == 3
    assert sum(by_cls["impostor_psf_ghost_halo"]) == 1 and len(by_cls["impostor_psf_ghost_halo"]) == 4

    tpr_gap = (bl_tp / len(bl_pos)) - (rb_tp / len(rb_pos))
    fpr_gap = (rb_fp / len(rb_neg)) - (bl_fp / len(bl_neg))
    assert abs(tpr_gap - bl["unblind_summary"]["simulation_vs_real_gap"]["tpr_gap"]) < 1e-6
    assert abs(fpr_gap - bl["unblind_summary"]["simulation_vs_real_gap"]["fpr_gap"]) < 1e-6

    print(f"VERIFIED 5 uncatalogued LS-DR10 spiral tidal discoveries (from {bc['sample_funnel']['harvested_and_modeled_spirals']} modeled isolated spirals):")
    for host, morph, d, rkpc, mur, gr0, lm, bisnr, dbic, sfsnr in recomputed_rows:
        print(
            f"  - {host:11s} ({morph:3s}, d={d:4.1f} Mpc) R={rkpc:4.1f} kpc mu_r={mur:5.2f} "
            f"(g-r)0={gr0:4.2f} logM*_prog={lm:4.2f} biSNR={bisnr:5.2f} min_dBIC={dbic:5.1f} 2ndFac={sfsnr:4.2f}s"
        )
    print(f"ESO 305-025 sealed experiment verified (SHA-256={rec_sha[:16]}...): g->r margin=+{fwd_margin:.2f}, r->g margin=+{rev_margin:.2f}, leakage=0.0, 7/7 perts")
    print(f"Real-sky benchmarks (N=21): TP={rb_tp}/10, FP={rb_fp}/11, ROC-AUC={rb_auc:.4f}")
    print(f"Blind synthetic challenge (N=30): TP={bl_tp}/15, FP={bl_fp}/15 (0/4 cirrus, 0/4 warps, 0/3 bg groups, 1/4 PSF ghost), ROC-AUC={bl_auc:.4f}, tpr_gap={tpr_gap:+.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
