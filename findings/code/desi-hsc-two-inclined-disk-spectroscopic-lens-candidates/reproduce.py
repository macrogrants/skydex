#!/usr/bin/env python3
"""Offline pure-stdlib verifier for DESI DR1 x HSC-DR3 inclined-disk strong-lens candidates.

Uses Python 3 standard library only (zero third-party dependencies).
Verifies:
  1. Sealed modeling-experiment/v1 canonical SHA-256 receipts & zero data leakage.
  2. Multi-exposure DESI cframe spectroscopic redshifts, line ratios, velocity locks,
     pairwise exposure flux consistency (sigma_diff), and killed CR glitches.
  3. Flat-LambdaCDM SIS Einstein radii theta_E(sigma, z_l, z_s) and enclosed masses M(<theta_E).
  4. Unblinded N=30 synthetic challenge vs N=71 real-sky control TPR/FPR/AUC & sim-vs-real gap.
  5. Prior-art clearance (min_sep >= 140.96") and 20-candidate adversarial veto ledger.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Cosmology (Planck 2018 flat LambdaCDM) & physical constants
H0 = 67.4
OM = 0.315
OL = 1.0 - OM
C_KMS = 299792.458
G_SI = 6.67430e-11
MSUN_KG = 1.98847e30
MPC_M = 3.0856775814913673e22
ARCSEC_PER_RAD = 206264.80624709636


def canonical_sha256(obj: dict) -> str:
    body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def comoving_dist_mpc(z: float, n_steps: int = 2000) -> float:
    """Simpson-rule comoving distance in flat LambdaCDM (Mpc)."""
    if z <= 0.0:
        return 0.0
    if n_steps % 2 == 1:
        n_steps += 1
    h = z / n_steps
    acc = 0.0
    for i in range(n_steps + 1):
        zi = i * h
        ez = math.sqrt(OM * (1.0 + zi) ** 3 + OL)
        w = 1.0 if (i == 0 or i == n_steps) else (4.0 if i % 2 == 1 else 2.0)
        acc += w / ez
    return (C_KMS / H0) * (h / 3.0) * acc


def lensing_geometry(z_l: float, z_s: float) -> dict[str, float]:
    chi_l = comoving_dist_mpc(z_l)
    chi_s = comoving_dist_mpc(z_s)
    d_l = chi_l / (1.0 + z_l)
    d_s = chi_s / (1.0 + z_s)
    d_ls = (chi_s - chi_l) / (1.0 + z_s)
    return {"D_l_Mpc": d_l, "D_s_Mpc": d_s, "D_ls_Mpc": d_ls, "D_ls_over_D_s": d_ls / d_s}


def sis_theta_e_arcsec(sigma_kms: float, d_ls_over_d_s: float) -> float:
    rad = 4.0 * math.pi * (sigma_kms / C_KMS) ** 2 * d_ls_over_d_s
    return rad * ARCSEC_PER_RAD


def einstein_mass_msun(theta_e_as: float, geom: dict[str, float]) -> float:
    th_rad = theta_e_as / ARCSEC_PER_RAD
    c_ms = C_KMS * 1000.0
    d_eff_m = (geom["D_l_Mpc"] * geom["D_s_Mpc"] / geom["D_ls_Mpc"]) * MPC_M
    m_kg = (c_ms ** 2 / (4.0 * G_SI)) * d_eff_m * (th_rad ** 2)
    return m_kg / MSUN_KG


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def verify_sealed_experiment(path: Path) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    rec_sha = doc["experiment_sha256"]
    core = {k: v for k, v in doc.items() if k != "experiment_sha256"}
    comp_sha = canonical_sha256(core)
    assert comp_sha == rec_sha, f"SHA-256 mismatch in {path.name}"
    assert doc["schema"] == "modeling-experiment/v1"
    assert doc["leakage_check"]["max_abs_prediction_delta"] == 0.0
    return doc


def main() -> None:
    print("=== DESI DR1 x HSC-DR3 Inclined-Disk Lens Candidates: Offline Verification ===")

    # 1. Verify sealed modeling experiments & leakage invariance
    exp144 = verify_sealed_experiment(HERE / "modeling_experiment.json")
    exp139 = verify_sealed_experiment(HERE / "modeling_experiment_j139.json")
    print(f"[OK] Sealed modeling experiments verified (leakage=0.0): {exp144['candidate_id']}, {exp139['candidate_id']}")

    # 2. Load frozen tables
    with (HERE / "candidates.csv").open("r", encoding="utf-8") as fh:
        cands = list(csv.DictReader(fh))
    assert len(cands) == 2, f"Expected 2 promoted open leads, found {len(cands)}"
    spec = json.loads((HERE / "spectro_forensics.json").read_text(encoding="utf-8"))
    bench = json.loads((HERE / "benchmarks_and_vetoes.json").read_text(encoding="utf-8"))
    rest = spec["vacuum_rest_wavelengths_A"]

    # 3. Spectroscopic line redshifts, ratios, velocity consistency, and 3-exposure sigma_diff
    print("\n--- Spectroscopic Multi-Exposure Verification ---")
    for name in ("DESI J144.1007-00.2651", "DESI J139.2836+00.0423"):
        rec = spec["promoted_open_leads"][name]
        assert len(rec["exposures"]) == 3, f"{name}: expected 3 cframe exposures"
        max_sd_all = 0.0
        z_estimates = []
        for lname, ldata in rec["lines"].items():
            exps = ldata["exposures"]
            assert len(exps) == 3, f"{name} {lname}: expected 3 covered exposures"
            pair_sds = []
            for i in range(len(exps)):
                for j in range(i + 1, len(exps)):
                    f1, e1 = exps[i]["flux_1e17"], exps[i]["flux_err_1e17"]
                    f2, e2 = exps[j]["flux_1e17"], exps[j]["flux_err_1e17"]
                    sd = abs(f1 - f2) / math.hypot(e1, e2)
                    pair_sds.append(sd)
            line_max_sd = max(pair_sds)
            max_sd_all = max(max_sd_all, line_max_sd)
            assert abs(line_max_sd - ldata["max_pair_sigma_diff"]) < 0.03
            if ldata.get("fit_lam_obs_A") is not None:
                lam_rest = rest["OII_mean"] if lname == "OII" else rest[lname]
                z_estimates.append((lname, ldata["fit_lam_obs_A"] / lam_rest - 1.0))

        # Verify velocity consistency across fitted lines
        z_vals = [zv for _, zv in z_estimates]
        dv_span = C_KMS * (max(z_vals) - min(z_vals)) / (1.0 + rec["z_bg_refined"])
        assert dv_span < 35.0, f"{name}: excessive velocity spread {dv_span:.1f} km/s"
        assert max_sd_all <= 2.05, f"{name}: exposure mismatch {max_sd_all:.2f} sigma"

        # Verify physical line ratios
        if "OII_3729_over_3727" in rec["line_ratios"]:
            oii_r = rec["line_ratios"]["OII_3729_over_3727"]
            assert 0.35 <= oii_r <= 1.50, f"Unphysical [OII] ratio {oii_r}"
        if "OIII_5008_over_4960" in rec["line_ratios"]:
            oiii_r = rec["line_ratios"]["OIII_5008_over_4960"]
            assert abs(oiii_r - 2.98) <= 1.5 * rec["line_ratios"]["OIII_5008_over_4960_err"]

        z_str = ", ".join(f"{ln}={zv:.5f}" for ln, zv in z_estimates)
        print(
            f"[OK] {name}: z_l={rec['z_lens']:.5f} -> z_bg={rec['z_bg_refined']:.5f} "
            f"(3 exp; {z_str}; dv_span={dv_span:.1f} km/s; max exp sigma_diff={max_sd_all:.2f}s; "
            f"comb~{rec['combined_snr_approx']}s)"
        )

    # Verify killed CH1 cosmic-ray glitches
    k023 = spec["killed_spectroscopic_glitches"]["DESI J023.8135+00.8291"]["oii_line"]["exposures"]
    sd_023 = abs(k023[0]["flux_1e17"] - k023[1]["flux_1e17"]) / math.hypot(
        k023[0]["flux_err_1e17"], k023[1]["flux_err_1e17"]
    )
    assert sd_023 > 13.0, f"Expected >13 sigma mismatch on J023.8135, got {sd_023:.2f}"
    k342 = spec["killed_spectroscopic_glitches"]["DESI J342.0093+00.9112"]["nii_line"]
    assert k342["fit_fwhm_kms"] < 45.0 and len(k342["exposures"]) == 1
    print(f"[OK] Killed CH1 CR glitches verified: J023.8135 exp diff={sd_023:.2f}s; J342.0093 1-exp FWHM={k342['fit_fwhm_kms']} km/s")

    # 4. Flat-LambdaCDM lensing geometry & Einstein mass predictions
    print("\n--- Flat-LambdaCDM Lensing Geometry (H0=67.4, Om=0.315) ---")
    for row in cands:
        nm = row["desiname"]
        z_l = float(row["z_lens"])
        z_s = float(row["z_bg"])
        g = lensing_geometry(z_l, z_s)
        th_200 = sis_theta_e_arcsec(200.0, g["D_ls_over_D_s"])
        th_220 = sis_theta_e_arcsec(220.0, g["D_ls_over_D_s"])
        th_275 = sis_theta_e_arcsec(275.0, g["D_ls_over_D_s"])
        m_200 = math.log10(einstein_mass_msun(th_200, g))
        m_220 = math.log10(einstein_mass_msun(th_220, g))
        assert abs(th_200 - float(row["pred_theta_E_sigma200_arcsec"])) < 0.015
        assert abs(th_220 - float(row["pred_theta_E_sigma220_arcsec"])) < 0.015
        assert abs(th_275 - float(row["pred_theta_E_sigma275_arcsec"])) < 0.02
        print(
            f"[OK] {nm}: D_ls/D_s={g['D_ls_over_D_s']:.4f} | "
            f"theta_E(200/220/275 km/s) = {th_200:.3f}\" / {th_220:.3f}\" / {th_275:.3f}\" | "
            f"log10(M_E/Msun)={m_200:.2f}-{m_220:.2f}"
        )

    # 5. Blind synthetic challenge & real-sky control calibration
    print("\n--- Blind Challenge & Real-Sky Control Calibration ---")
    bc = bench["blind_challenge"]
    assert bc["frozen_before_unblinding"] is True
    assert len(bc["truth_key_sha256"]) == 64 and len(bc["predictions_canonical_sha256"]) == 64
    b_pos = [e for e in bc["entries"] if e["is_positive"]]
    b_neg = [e for e in bc["entries"] if not e["is_positive"]]
    b_tp = sum(1 for e in b_pos if e["predicted_positive"])
    b_fp = sum(1 for e in b_neg if e["predicted_positive"])
    b_tpr = b_tp / len(b_pos)
    b_fpr = b_fp / len(b_neg)
    b_auc = compute_roc_auc([e["score"] for e in b_pos], [e["score"] for e in b_neg])
    b_bidir_tp = sum(1 for e in b_pos if e["bidir_transfer_pass"] and e["winning_model"] == "M3")
    b_bidir_fp = sum(1 for e in b_neg if e["bidir_transfer_pass"] and e["winning_model"] == "M3")
    assert b_tp == 5 and b_fp == 2 and abs(b_auc - 0.7067) < 0.001
    assert b_bidir_tp == 2 and b_bidir_fp == 0

    rc = bench["real_sky_controls"]
    r_hsc_pos = [e for e in rc["entries"] if e["control_group"] == "real_positive" and e["survey"] == "HSC-DR3"]
    r_ls_pos = [e for e in rc["entries"] if e["control_group"] == "real_positive" and e["survey"] == "LS-DR10"]
    r_neg = [e for e in rc["entries"] if e["control_group"] == "real_impostor"]
    r_hsc_tp = sum(1 for e in r_hsc_pos if e["predicted_positive"])
    r_ls_tp = sum(1 for e in r_ls_pos if e["predicted_positive"])
    r_fp = sum(1 for e in r_neg if e["predicted_positive"])
    r_hsc_tpr = r_hsc_tp / len(r_hsc_pos)
    r_hsc_auc = compute_roc_auc([e["score"] for e in r_hsc_pos], [e["score"] for e in r_neg])
    r_ls_auc = compute_roc_auc([e["score"] for e in r_ls_pos], [e["score"] for e in r_neg])
    sim_real_gap = b_tpr - r_hsc_tpr
    assert len(r_hsc_pos) == 14 and r_hsc_tp == 3
    assert len(r_ls_pos) == 15 and r_ls_tp == 0
    assert len(r_neg) == 42 and r_fp == 0
    assert abs(r_hsc_auc - 0.6556) < 0.001
    print(
        f"[OK] Blind (N=30): TPR={b_tp}/{len(b_pos)} ({b_tpr*100:.1f}%), "
        f"FPR={b_fp}/{len(b_neg)} ({b_fpr*100:.1f}%), AUC={b_auc:.4f} "
        f"(bidir+M3: {b_bidir_tp}/15 TP, {b_bidir_fp}/15 FP)"
    )
    print(
        f"[OK] Real Controls (N=71): HSC TPR={r_hsc_tp}/{len(r_hsc_pos)} ({r_hsc_tpr*100:.1f}%), "
        f"Impostor FPR={r_fp}/{len(r_neg)} (0.0%), HSC AUC={r_hsc_auc:.4f}, "
        f"LS-DR10 SWELLS={r_ls_tp}/{len(r_ls_pos)} (AUC={r_ls_auc:.4f}) | "
        f"Sim-Real TPR gap={sim_real_gap*100:+.1f} pp"
    )

    # 6. Prior art, leakage, and killed-candidate ledger
    pa = bench["prior_art_audit"]
    assert pa["all_22_excluded_within_30arcsec"] == 0 and pa["all_22_min_sep_arcsec"] >= 140.96
    assert bench["leakage_invariance"]["all_finalists_max_delta"] == 0.0
    killed = bench["killed_candidates"]
    n_ch2_killed = sum(1 for k in killed if k["channel"] == "CH2_HSC_MORPH")
    n_ch1_killed = sum(1 for k in killed if k["channel"] == "CH1_SPEC")
    assert len(killed) == 20 and n_ch2_killed == 18 and n_ch1_killed == 2
    print(
        f"[OK] Prior art cleared (0 matches in {pa['total_ledger_rows']:,} rows; min_sep={pa['all_22_min_sep_arcsec']:.2f}\"); "
        f"leakage=0.0; veto ledger={len(killed)} killed ({n_ch2_killed}/18 CH2 morph, {n_ch1_killed}/4 CH1 spec)."
    )
    print("\nALL CHECKS PASSED (EXIT 0).")


if __name__ == "__main__":
    main()
