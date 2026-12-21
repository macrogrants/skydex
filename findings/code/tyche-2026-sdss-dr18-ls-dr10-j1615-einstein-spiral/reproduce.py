#!/usr/bin/env python3
"""Pure-stdlib offline verifier for tyche-2026-sdss-dr18-ls-dr10-j1615-einstein-spiral (SDSS J161556.81+212808.0)."""
import csv
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

EXPECTED_SHA256 = {
    "candidate_evidence.json": "6c6adcd8410b94586595ac2c8355b1c4d601642b34fd9af55978c99351ecb5d5",
    "survey_benchmarks.json": "3ad462279362772b6704eaecd60b976928d2984c18ccae1631c200d995930d3e",
    "finalists_ledger.csv": "0fe854d05fbea75885ccb9bbe29f2dd694170f28260fcad0b8c137e60fdd7bcc",
}

def ang_diam_dist_mpc(z1, z2=None, H0=67.4, Om=0.315, Ol=0.685, n_steps=400):
    c_km = 299792.458
    za, zb = (0.0, z1) if z2 is None else (z1, z2)
    if zb <= za:
        return 0.0
    dz = (zb - za) / n_steps
    total = 0.0
    for i in range(n_steps + 1):
        z = za + i * dz
        w = 0.5 if (i == 0 or i == n_steps) else 1.0
        total += w / math.sqrt(Om * (1.0 + z) ** 3 + Ol)
    dc = (c_km / H0) * total * dz
    return dc / (1.0 + zb)

def einstein_mass_and_sigma(theta_e_arcsec, zd, zs):
    Dd = ang_diam_dist_mpc(zd)
    Ds = ang_diam_dist_mpc(zs)
    Dds = ang_diam_dist_mpc(zd, zs)
    rad = theta_e_arcsec / 206264.806247
    m_e = 5.2116e18 * (Dd * Ds / Dds) * (rad ** 2)
    sigma_sie = 299792.458 * math.sqrt(rad / (4.0 * math.pi * (Dds / Ds)))
    return m_e / 1e11, sigma_sie

def main():
    # 1. Verify SHA-256 integrity of frozen evidence files
    for fname, exp in EXPECTED_SHA256.items():
        fp = os.path.join(HERE, fname)
        assert os.path.exists(fp), f"Missing {fname}"
        got = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        assert got == exp, f"SHA-256 mismatch for {fname}: {got} != {exp}"

    ev = json.load(open(os.path.join(HERE, "candidate_evidence.json")))
    bm = json.load(open(os.path.join(HERE, "survey_benchmarks.json")))
    rows = list(csv.DictReader(open(os.path.join(HERE, "finalists_ledger.csv"))))

    # 2. Verify competing-model BIC & cross-band transfer
    mc = ev["model_comparison_2d_grz"]
    n_pix = mc["n_pixels_3band"]
    ln_n = math.log(n_pix)
    # k_H0=13, k_H1=24, k_H2=18, k_H3=21
    dbic_h0 = (mc["chi2_h1"] + 24 * ln_n) - (mc["chi2_h0"] + 13 * ln_n)
    dbic_h2 = (mc["chi2_h1"] + 24 * ln_n) - (mc["chi2_h2"] + 18 * ln_n)
    dbic_h3 = (mc["chi2_h1"] + 24 * ln_n) - (mc["chi2_h3"] + 21 * ln_n)
    assert abs(dbic_h0 - mc["dbic_h1_h0"]) < 0.05, f"dBIC H0 mismatch: {dbic_h0} vs {mc['dbic_h1_h0']}"
    assert abs(dbic_h2 - mc["dbic_h1_h2"]) < 0.05, f"dBIC H2 mismatch: {dbic_h2} vs {mc['dbic_h1_h2']}"
    assert abs(dbic_h3 - mc["dbic_h1_h3"]) < 0.05, f"dBIC H3 mismatch: {dbic_h3} vs {mc['dbic_h1_h3']}"
    assert mc["dbic_h1_h0"] < -500.0 and mc["dbic_h1_h2"] < -500.0 and mc["dbic_h1_h3"] < -200.0
    assert mc["dchi2_g_to_rz"] < -100.0 and mc["dchi2_rz_to_g"] < -100.0
    assert ev["arc_blue_contrast_h0_mag"] <= -0.35
    assert 0.40 < mc["q_lens"] < 0.98 and mc["gamma_ext"] < 0.20

    # 3. Verify 5/5 perturbation stability
    perts = ev["perturbations_5"]
    assert len(perts) == 5 and sum(1 for v in perts.values() if v["pass"]) == 5
    tes = [v["theta_e"] for v in perts.values()]
    assert (max(tes) - min(tes)) < 0.03, f"theta_E spread too large: {tes}"

    # 4. Recompute Planck-2018 flat-LCDM Einstein mass and sigma_SIE
    cosmo = ev["cosmology_einstein_mass"]
    m15, s15 = einstein_mass_and_sigma(mc["theta_e_arcsec"], ev["z_d"], 1.5)
    m20, s20 = einstein_mass_and_sigma(mc["theta_e_arcsec"], ev["z_d"], 2.0)
    assert abs(m15 - cosmo["M_E_zs15_1e11_Msun"]) < 0.02
    assert abs(s15 - cosmo["sigma_SIE_zs15_km_s"]) < 0.5
    assert abs(m20 - cosmo["M_E_zs20_1e11_Msun"]) < 0.02
    assert abs(s20 - cosmo["sigma_SIE_zs20_km_s"]) < 0.5

    # 5. Verify novelty & calibrated 58-control benchmark
    nov = ev["novelty_checks"]
    assert nov["lenscat_min_sep_arcsec"] > 1000.0
    assert nov["skydex_min_sep_arcsec"] > 1000.0
    assert nov["ned_lens_hits"] == 0 and nov["openalex_lens_hits"] == 0

    cal_b = bm["calibrated_58_control_benchmark"]
    assert cal_b["quiet_null_fpr"]["n_fp"] == 0 and cal_b["quiet_null_fpr"]["n_total"] == 20
    assert cal_b["real_lenscat_tpr"]["n_rec"] == 6 and cal_b["real_lenscat_tpr"]["n_total"] == 18
    assert cal_b["flagship_passes_gate"] is True

    # 6. Verify ledger counts
    gold = [r for r in rows if r["status"] == "GOLD_CANDIDATE"]
    vetoed = [r for r in rows if r["status"] == "VETOED"]
    assert len(gold) == 1 and len(vetoed) == 7

    print(f"PASS: {ev['name']} verified (theta_E={mc['theta_e_arcsec']:.3f} arcsec, dBIC_H0={mc['dbic_h1_h0']:.1f}, dBIC_H3={mc['dbic_h1_h3']:.1f}, 5/5 perturb, 0/20 FPR, 6/18 lenscat TPR, M_E(z_s=1.5)={m15:.2f}e11 Msun).")

if __name__ == "__main__":
    main()
