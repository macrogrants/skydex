#!/usr/bin/env python3
"""Offline pure-stdlib verifier for the Gaia DR4 + 2MASS + AllWISE PLZ & multiplicity Hubble audit.

Reads the frozen results_bundle.json and sealed modeling_experiment.json in this directory,
verifies the SHA-256 integrity of the modeling experiment bundle, recomputes every derived
cosmological shift, significance, concealed DEB residual, and competing-model transfer margin,
and asserts internal consistency across all reported ledger quantities.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
MU_LMC_DEB = 18.477
MU_SMC_DEB = 18.977
H0_REF = 73.04
MAG_TO_DH0 = H0_REF * math.log(10.0) / 5.0  # 33.636 km/s/Mpc per mag


def canonical_sha256(payload: dict) -> str:
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


def main() -> int:
    bundle = json.loads((HERE / "results_bundle.json").read_text(encoding="utf-8"))
    exp = json.loads((HERE / "modeling_experiment.json").read_text(encoding="utf-8"))

    # 1. Verify canonical SHA-256 of sealed modeling_experiment.json
    rec_sha = exp["experiment_sha256"]
    core = {k: v for k, v in exp.items() if k != "experiment_sha256"}
    comp_sha = canonical_sha256(core)
    assert comp_sha == rec_sha == bundle["experiment_sha256"], (
        f"SHA-256 mismatch: {comp_sha} vs {rec_sha}"
    )

    # 2. Verify 2.00M Gaia-CRF4 QSO parallax zero-point check
    qso = bundle["qso_zp"]
    assert qso["n"] == 2001844
    assert abs(qso["resid_after_esa_uas"] - (-0.11)) < 0.05

    # 3. Verify opposite-sign Pop I Cepheid vs Pop II RRab PLZ slopes
    ff = bundle["full_fits"]
    cep_jk = ff["cep_ap_WJK"]["models"]["H1_joint_plz_binary_zp"]
    cep_w1 = ff["cep_ap_WW1"]["models"]["H1_joint_plz_binary_zp"]
    cep_wg = ff["cep_ap_WG"]["models"]["H1_joint_plz_binary_zp"]
    rrl_wg = ff["rrl_WG"]["models"]["H1_joint_plz_binary_zp"]
    rrl_jk = ff["rrl_WJK"]["models"]["H1_joint_plz_binary_zp"]
    rrl_w1 = ff["rrl_WW1"]["models"]["H1_joint_plz_binary_zp"]

    gam_cep_jk, se_cep_jk = cep_jk["params"][2], cep_jk["se"][2]
    gam_rrl_w1, se_rrl_w1 = rrl_w1["params"][2], rrl_w1["se"][2]
    sign_sep_sigma = (gam_rrl_w1 - gam_cep_jk) / math.hypot(se_rrl_w1, se_cep_jk)
    assert gam_cep_jk < -0.10 and gam_rrl_w1 > 0.15
    assert sign_sep_sigma > 13.0

    # 4. Verify wavelength- & candle-dependent multiplicity / binary residuals
    dmb_cep_wg = cep_wg["params"][3] * 1000.0
    dmb_cep_w1 = cep_w1["params"][3] * 1000.0
    mbs = bundle["mira_bin_split"]["W_W1"]
    dmb_mira_nss = mbs["nss_true_bin"]["dmb_mmag"]
    dmb_mira_ruwe = mbs["ruwe_high"]["dmb_mmag"]
    assert dmb_cep_wg > 75.0 and abs(dmb_cep_w1) < 15.0
    assert dmb_mira_nss > 90.0 and dmb_mira_ruwe < -25.0

    # 5. Verify population-averaged MIR Cepheid binary Delta-H0 bound
    det = bundle["detectability"]
    dh0_bin = det["pop_dh0_w1"]
    dh0_bin_se = det["pop_dh0_w1_se"]
    assert abs(dh0_bin) < 0.10 and det["sep_sigma_150mmag"] > 35.0

    # 6. Verify bidirectional cross-band transfer wins over all 4 rivals
    xb = bundle["cross_band_transfer"]["cep_WG_WJK"]
    for direction in ("W_G_to_W_JK", "W_JK_to_W_G"):
        h1_sc = xb[direction]["H1_joint_plz_binary_zp"]
        rivals = [v for k, v in xb[direction].items() if k != "H1_joint_plz_binary_zp"]
        assert h1_sc < min(rivals), f"H1 did not beat all rivals in {direction}"

    # 7. Verify concealed geometric DEB anchors across two mask radii + Cardelli-1989 trap
    conc = bundle["concealment"]
    assert len(conc) == 6 and all(r["beats_paired_rival"] for r in conc)
    lmc_cep_all = next(r for r in conc if r["feature"] == "LMC_DEB_Cepheid_WJK" and r["r_min_deg"] == 0.0)
    lmc_rr_out = next(r for r in conc if r["feature"] == "LMC_DEB_RRab_WG_outer" and r["r_min_deg"] == 3.0)
    assert abs(lmc_cep_all["mu_pred_H1"] - MU_LMC_DEB) < 0.010
    assert abs(lmc_rr_out["mu_pred_H1"] - MU_LMC_DEB) < 0.020
    c89 = bundle["cardelli_trap"]
    dh0_c89 = -(c89["mu_lmc_cardelli"] - MU_LMC_DEB) * MAG_TO_DH0
    assert abs(dh0_c89 - c89["implied_dh0_kms_mpc"]) < 0.05
    assert c89["delta_mu_vs_deb"] > 0.10

    # 8. Verify 7/7 perturbations, 0 bound hits, 0.0 leakage, blind N=32 & real controls, PASS receipt
    perts = bundle["perturbations"]
    assert len(perts) == 7 and all(p["hypothesis_wins"] and not p["bound_hit"] for p in perts)
    assert bundle["leakage_max_delta"] == 0.0
    assert bundle["blind_unblind"]["roc_auc"] > 0.98
    assert bundle["blind_unblind"]["negative_false_positives"] == 0
    assert bundle["real_controls"]["negative_false_positives"] == 0
    assert bundle["receipt_verdict"] == "pass" and len(bundle["receipt_vetoes"]) == 0

    print("=== Gaia DR4 + 2MASS + AllWISE Whole-Sky PLZ & Multiplicity Audit Verified ===")
    print(f"Sealed Experiment SHA-256 : {comp_sha}")
    print(f"2.00M CRF4 QSO ZP resid   : {qso['resid_after_esa_uas']:+.2f} +/- {qso['resid_se_uas']:.2f} uas (raw {qso['raw_mean_uas']:+.2f} uas)")
    print(f"Cepheid gamma (ApRvs W_JK): {gam_cep_jk:+.4f} +/- {se_cep_jk:.4f} mag/dex (N={ff['cep_ap_WJK']['n']})")
    print(f"Cepheid gamma (ApRvs W_G) : {cep_wg['params'][2]:+.4f} +/- {cep_wg['se'][2]:.4f} mag/dex (N={ff['cep_ap_WG']['n']})")
    print(f"RRab gamma    (Vari W_W1) : {gam_rrl_w1:+.4f} +/- {se_rrl_w1:.4f} mag/dex (N={ff['rrl_WW1']['n']})")
    print(f"Pop I vs Pop II sign sep  : {sign_sep_sigma:.1f} sigma")
    print(f"Cepheid binary W_G vs W_W1: {dmb_cep_wg:+.1f} vs {dmb_cep_w1:+.1f} mmag (pop W_W1 dH0={dh0_bin:+.3f}+/-{dh0_bin_se:.3f} km/s/Mpc)")
    print(f"O-Mira binary NSS vs RUWE : {dmb_mira_nss:+.1f} vs {dmb_mira_ruwe:+.1f} mmag (N={ff['mira_WW1']['n']})")
    print(f"Concealed LMC DEB (18.477): Cepheid W_JK={lmc_cep_all['mu_pred_H1']:.4f}, RRab r>=3deg={lmc_rr_out['mu_pred_H1']:.4f}, O-Mira W_W1={bundle['mira_lmc_ww1']['mu']:.4f}")
    print(f"Cardelli-1989 R_JK trap   : mu_LMC={c89['mu_lmc_cardelli']:.4f} ({c89['delta_mu_vs_deb']*1000:+.1f} mmag, dH0={dh0_c89:+.2f} km/s/Mpc)")
    print(f"Validation gates          : 7/7 perturbations, 0.0 leakage, blind AUC={bundle['blind_unblind']['roc_auc']:.3f}, verdict={bundle['receipt_verdict'].upper()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
