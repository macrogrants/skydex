#!/usr/bin/env python3
"""Verify light curve, transit epochs, Gaia DR4 RVs, and Bayesian RV-weighted FPP for TIC 428565118.01.

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/tic-428565118-01/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

CODE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]
FINDING_MD = REPO_ROOT / "findings" / "tic-428565118-01.md"

GM_SUN = 1.3271244e20
GM_JUP = 1.26686534e17
MJ_IN_MSUN = GM_JUP / GM_SUN


def norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    lo, hi = -12.0, 12.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def bayes_k95_positive(k_hat: float, k_err: float) -> float:
    cdf0 = norm_cdf(-k_hat / k_err)
    return k_hat + k_err * norm_ppf(cdf0 + 0.95 * (1.0 - cdf0))


def k_from_m2(m2_mj: float, m1_msun: float, period_d: float) -> float:
    m2_msun = m2_mj * MJ_IN_MSUN
    p_s = period_d * 86400.0
    a_term = (2.0 * math.pi * GM_SUN / p_s) ** (1.0 / 3.0)
    return a_term * m2_msun / ((m1_msun + m2_msun) ** (2.0 / 3.0)) / 1000.0


def m2_from_k(k_kms: float, m1_msun: float, period_d: float) -> float:
    if k_kms <= 0.0:
        return 0.0
    lo, hi = 0.0, 5000.0
    while k_from_m2(hi, m1_msun, period_d) < k_kms:
        hi *= 2.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if k_from_m2(mid, m1_msun, period_d) < k_kms:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def fit_phase_locked_rv(rows: list[dict[str, float]], period_d: float, t0_bjd: float, m1_msun: float) -> dict[str, float]:
    s11 = s12 = s22 = b1 = b2 = 0.0
    sw = swy = 0.0
    for r in rows:
        ph = ((r["bjd_tdb"] - t0_bjd) / period_d) % 1.0
        x = -math.sin(2.0 * math.pi * ph)
        w = 1.0 / (max(r["rv_err_kms"], 0.1) ** 2)
        y = r["rv_kms"]
        s11 += w
        s12 += w * x
        s22 += w * x * x
        b1 += w * y
        b2 += w * x * y
        sw += w
        swy += w * y
    det = s11 * s22 - s12 * s12
    gamma = (s22 * b1 - s12 * b2) / det
    k_hat = (-s12 * b1 + s11 * b2) / det
    k_err = math.sqrt(s11 / det)
    gamma0 = swy / sw
    chi2_0 = sum(((r["rv_kms"] - gamma0) / max(r["rv_err_kms"], 0.1)) ** 2 for r in rows)
    uwe = math.sqrt(chi2_0 / max(len(rows) - 1, 1))
    k_err_sc = k_err * max(1.0, uwe)
    k95 = bayes_k95_positive(k_hat, k_err)
    k95_sc = bayes_k95_positive(k_hat, k_err_sc)
    return {
        "n": len(rows),
        "gamma": gamma,
        "K": k_hat,
        "K_err": k_err,
        "K_err_sc": k_err_sc,
        "uwe": uwe,
        "K95": k95,
        "K95_sc": k95_sc,
        "M2_95": m2_from_k(k95, m1_msun, period_d),
        "M2_95_sc": m2_from_k(k95_sc, m1_msun, period_d),
    }


def extract_frontmatter_points(md_path: pathlib.Path) -> tuple[list[list[float]], list[list[float]]]:
    txt = md_path.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    series_blocks = re.split(r"\n\s*-\s+label:", fm)[1:]
    parsed: list[list[list[float]]] = []
    for blk in series_blocks:
        pts: list[list[float]] = []
        for m in re.finditer(r"\n\s*-\s*\[([^\]]+)\]", blk):
            vals = [float(x.strip()) for x in m.group(1).split(",")]
            pts.append(vals)
        if pts:
            parsed.append(pts)
    if len(parsed) != 2:
        raise AssertionError(f"Expected 2 plot series in frontmatter, found {len(parsed)}")
    return parsed[0], parsed[1]


def main() -> int:
    summary = json.loads((CODE_DIR / "summary.json").read_text(encoding="utf-8"))

    binned = []
    with (CODE_DIR / "binned_lightcurve.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            binned.append((
                float(r["hours_from_midtransit"]),
                float(r["flux_ppm"]),
                float(r["err_ppm"]),
                float(r["model_prior_ppm"]),
                float(r["model_free_ppm"]),
                int(r["n_points"]),
            ))

    model = []
    with (CODE_DIR / "model_curve.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            model.append((float(r["hours_from_midtransit"]), float(r["model_prior_ppm"])))

    epochs = []
    with (CODE_DIR / "transit_epochs.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            epochs.append({
                "epoch_k": int(r["epoch_k"]),
                "sector": int(r["sector"]),
                "parity": r["parity"],
                "depth": float(r["sap_depth_ppm"]),
                "err": float(r["sap_err_ppm"]),
                "snr": float(r["sap_snr"]),
                "q32": int(r["n_momdump_q32"]),
            })

    rvs = []
    with (CODE_DIR / "epoch_rv.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rvs.append({
                "idx": int(r["idx"]),
                "bjd_tdb": float(r["bjd_tdb"]),
                "phase_joint": float(r["phase_joint"]),
                "rv_valid": r["rv_valid"].lower() == "true",
                "rv_kms": float(r["rv_kms"]),
                "rv_err_kms": float(r["rv_err_kms"]),
                "expected_snr": float(r["expected_snr"]),
            })

    # 1. Verify binned light curve and chi2
    assert len(binned) == summary["transit_fit"]["n_bins"] == 52
    total_pts = sum(r[5] for r in binned)
    assert total_pts == summary["transit_fit"]["n_points_in_bins"] == 1638
    chi2_prior = sum(((y - mp) / e) ** 2 for _, y, e, mp, _, _ in binned)
    chi2_free = sum(((y - mf) / e) ** 2 for _, y, e, _, mf, _ in binned)
    chi2_null = sum((y / e) ** 2 for _, y, e, _, _, _ in binned)
    assert abs(chi2_prior - summary["transit_fit"]["density_prior"]["binned_chi2"]) < 0.05
    assert abs(chi2_free - summary["transit_fit"]["free_density"]["binned_chi2"]) < 0.05
    assert abs(chi2_null - summary["transit_fit"]["binned_chi2_null"]) < 0.5

    # 2. Verify frontmatter plot matches CSVs identically
    md_data, md_model = extract_frontmatter_points(FINDING_MD)
    assert len(md_data) == len(binned), f"MD data points {len(md_data)} != CSV {len(binned)}"
    assert len(md_model) == len(model), f"MD model points {len(md_model)} != CSV {len(model)}"
    for i, (mp, cp) in enumerate(zip(md_data, binned)):
        assert len(mp) == 3 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp[:3])), f"Data mismatch at {i}"
    for i, (mp, cp) in enumerate(zip(md_model, model)):
        assert len(mp) == 2 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"Model mismatch at {i}"

    # 3. Verify all 7 S92 transits and odd-even agreement (+0.74 sigma)
    assert len(epochs) == 7
    assert min(e["snr"] for e in epochs) >= 7.8
    assert all(e["q32"] == 0 for e in epochs)
    w_tot = sum(1.0 / (e["err"] ** 2) for e in epochs)
    d_mean = sum(e["depth"] / (e["err"] ** 2) for e in epochs) / w_tot
    d_err = 1.0 / math.sqrt(w_tot)
    evens = [e for e in epochs if e["parity"] == "even"]
    odds = [e for e in epochs if e["parity"] == "odd"]
    we = sum(1.0 / (e["err"] ** 2) for e in evens)
    wo = sum(1.0 / (e["err"] ** 2) for e in odds)
    de = sum(e["depth"] / (e["err"] ** 2) for e in evens) / we
    do = sum(e["depth"] / (e["err"] ** 2) for e in odds) / wo
    oe_sig = (de - do) / math.hypot(1.0 / math.sqrt(we), 1.0 / math.sqrt(wo))
    assert abs(oe_sig - summary["transit_fit"]["odd_even_sigma"]) < 0.02

    # 4. Verify Gaia DR4 10 epoch RVs, conjunction clustering, M2_95, and Bayesian L(80 M_J)/L(0)
    P = summary["ephemeris"]["period_joint_d"]
    T0_BJD = summary["ephemeris"]["t0_mid_joint_bjd_tdb"]
    M1_FLAME = summary["stellar"]["m_star_flame_msun"]
    M1_TIC = summary["stellar"]["m_star_tic_msun"]

    valid_10 = [r for r in rvs if r["rv_valid"]]
    snr4_8 = [r for r in valid_10 if r["expected_snr"] >= 4.0]
    assert len(rvs) == 10 and len(valid_10) == 10 and len(snr4_8) == 8

    phases = sorted(((r["bjd_tdb"] - T0_BJD) / P) % 1.0 for r in valid_10)
    assert all((ph < 0.12) or (0.45 < ph < 0.62) for ph in phases), f"Unexpected quadrature phase: {phases}"

    f10_p_flame = fit_phase_locked_rv(valid_10, P, T0_BJD, M1_FLAME)
    f10_p_tic = fit_phase_locked_rv(valid_10, P, T0_BJD, M1_TIC)
    f10_2p_flame = fit_phase_locked_rv(valid_10, 2.0 * P, T0_BJD, M1_FLAME)
    f8_p_flame = fit_phase_locked_rv(snr4_8, P, T0_BJD, M1_FLAME)

    assert abs(f10_p_flame["K"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["K_kms"]) < 0.01
    assert abs(f10_p_flame["K_err"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["K_err_kms"]) < 0.01
    assert abs(f10_p_flame["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["M2_95_flame_mj"]) < 0.15
    assert abs(f10_p_flame["M2_95_sc"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["M2_95_uwe_flame_mj"]) < 0.15
    assert abs(f10_p_tic["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["M2_95_tic_mj"]) < 0.15
    assert abs(f10_p_tic["M2_95_sc"] - summary["gaia_dr4_epoch_rv"]["all_valid_P"]["M2_95_uwe_tic_mj"]) < 0.15
    assert abs(f10_2p_flame["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_valid_2P"]["M2_95_flame_mj"]) < 0.15
    assert abs(f10_2p_flame["M2_95_sc"] - summary["gaia_dr4_epoch_rv"]["all_valid_2P"]["M2_95_uwe_flame_mj"]) < 0.15
    assert abs(f8_p_flame["uwe"] - summary["gaia_dr4_epoch_rv"]["snr_ge_4_uwe"]) < 0.01

    # 5. Exact Bayesian RV-likelihood weighting of EB/PEB/DEB
    k80 = k_from_m2(80.0, M1_FLAME, P)
    L_unsc = math.exp(-0.5 * (((k80 - f10_p_flame["K"]) / f10_p_flame["K_err"]) ** 2 - (f10_p_flame["K"] / f10_p_flame["K_err"]) ** 2))
    L_uwe = math.exp(-0.5 * (((k80 - f10_p_flame["K"]) / f10_p_flame["K_err_sc"]) ** 2 - (f10_p_flame["K"] / f10_p_flame["K_err_sc"]) ** 2))
    assert 0.0063 <= L_unsc <= 0.0069, f"Unexpected L_unsc={L_unsc}"
    assert 0.0535 <= L_uwe <= 0.0565, f"Unexpected L_uwe={L_uwe}"

    tr = summary["triceratops_10x1m"]
    fpp_w_unsc = (tr["gaia_rv_wide_p_non_eb_fp"] + L_unsc * tr["gaia_rv_wide_p_eb_group"]) / (
        tr["gaia_rv_wide_p_planet"] + tr["gaia_rv_wide_p_non_eb_fp"] + L_unsc * tr["gaia_rv_wide_p_eb_group"]
    )
    fpp_w_uwe = (tr["gaia_rv_wide_p_non_eb_fp"] + L_uwe * tr["gaia_rv_wide_p_eb_group"]) / (
        tr["gaia_rv_wide_p_planet"] + tr["gaia_rv_wide_p_non_eb_fp"] + L_uwe * tr["gaia_rv_wide_p_eb_group"]
    )
    fpp_mk_unsc = (tr["gaia_rv_mk21_p_non_eb_fp"] + L_unsc * tr["gaia_rv_mk21_p_eb_group"]) / (
        tr["gaia_rv_mk21_p_planet"] + tr["gaia_rv_mk21_p_non_eb_fp"] + L_unsc * tr["gaia_rv_mk21_p_eb_group"]
    )
    fpp_mk_uwe = (tr["gaia_rv_mk21_p_non_eb_fp"] + L_uwe * tr["gaia_rv_mk21_p_eb_group"]) / (
        tr["gaia_rv_mk21_p_planet"] + tr["gaia_rv_mk21_p_non_eb_fp"] + L_uwe * tr["gaia_rv_mk21_p_eb_group"]
    )
    assert abs(fpp_w_unsc - tr["bayesian_rv_weighted_gaia_rv_wide_unscaled"]) < 0.0002
    assert abs(fpp_w_uwe - tr["bayesian_rv_weighted_gaia_rv_wide_uwe"]) < 0.0003
    assert abs(fpp_mk_unsc - tr["bayesian_rv_weighted_gaia_rv_mk21_unscaled"]) < 0.0002
    assert abs(fpp_mk_uwe - tr["bayesian_rv_weighted_gaia_rv_mk21_uwe"]) < 0.0003

    print(f"OK: {len(binned)} binned points ({total_pts} TESS S92 QLP SAP exposures) and {len(model)} model points match findings/tic-428565118-01.md")
    print(f"OK: binned chi2 = {chi2_prior:.2f} (density-prior) vs {chi2_free:.2f} (free-density) vs {chi2_null:.1f} (flat baseline)")
    print(f"OK: 7/7 S92 transits detected (7.8-12.2 sigma each, q32=0); weighted SAP depth = {d_mean:.1f} +/- {d_err:.1f} ppm (odd-even {oe_sig:+.2f} sigma)")
    print(f"OK: Gaia DR4 RVs (10/10 valid, all near conjunction, UWE={f10_p_flame['uwe']:.3f}, SNR>=4 UWE={f8_p_flame['uwe']:.3f}): "
          f"K(P)={f10_p_flame['K']:+.3f} +/- {f10_p_flame['K_err']:.3f} km/s -> M2_95={f10_p_flame['M2_95']:.1f}/{f10_p_flame['M2_95_sc']:.1f} M_J (FLAME), "
          f"{f10_p_tic['M2_95']:.1f}/{f10_p_tic['M2_95_sc']:.1f} M_J (TIC); 2P: {f10_2p_flame['M2_95']:.1f}/{f10_2p_flame['M2_95_sc']:.1f} M_J (FLAME)")
    print(f"OK: Bayesian RV-likelihood L(80 M_J)/L(0) = {L_unsc:.5f} (unscaled) / {L_uwe:.5f} (UWE-scaled) -> "
          f"gaia_rv wide FPP = {fpp_w_unsc:.4f} / {fpp_w_uwe:.4f}, <10 au MK21 FPP = {fpp_mk_unsc:.4f} / {fpp_mk_uwe:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
