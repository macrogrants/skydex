#!/usr/bin/env python3
"""Verify the light curve, transit epochs, and Gaia DR4 RV mass bounds for TIC 424431647.01.

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/tic-424431647-01/verify.py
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
FINDING_MD = REPO_ROOT / "findings" / "tic-424431647-01.md"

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
    chi2_1 = 0.0
    for r in rows:
        ph = ((r["bjd_tdb"] - t0_bjd) / period_d) % 1.0
        pred = gamma - k_hat * math.sin(2.0 * math.pi * ph)
        chi2_1 += ((r["rv_kms"] - pred) / max(r["rv_err_kms"], 0.1)) ** 2
    uwe = math.sqrt(chi2_1 / max(len(rows) - 2, 1))
    k_err_sc = k_err * max(1.0, uwe)
    k95 = bayes_k95_positive(k_hat, k_err)
    k95_sc = bayes_k95_positive(k_hat, k_err_sc)
    return {
        "n": len(rows),
        "gamma": gamma,
        "K": k_hat,
        "K_err": k_err,
        "K_err_sc": k_err_sc,
        "uwe": math.sqrt(chi2_0 / max(len(rows) - 1, 1)),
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
    summary = json.loads((CODE_DIR / "fit_and_fpp_summary.json").read_text(encoding="utf-8"))

    binned = []
    with (CODE_DIR / "binned_lightcurve.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            binned.append((
                float(r["hours_from_midtransit"]),
                float(r["flux_ppm"]),
                float(r["err_ppm"]),
                float(r["model_free_ppm"]),
                float(r["model_prior_ppm"]),
                int(r["n_points"]),
            ))

    model = []
    with (CODE_DIR / "model_curve.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            model.append((float(r["hours_from_midtransit"]), float(r["model_free_ppm"])))

    epochs = []
    with (CODE_DIR / "transit_epochs.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            epochs.append({
                "epoch_k": int(r["epoch_k"]),
                "sector": int(r["sector"]),
                "parity": r["parity"],
                "depth": float(r["pdcsap_core_depth_ppm"]),
                "err": float(r["pdcsap_core_err_ppm"]),
                "snr": float(r["pdcsap_core_snr"]),
            })

    rvs = []
    with (CODE_DIR / "epoch_rv.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rvs.append({
                "idx": int(r["idx"]),
                "bjd_tdb": float(r["bjd_tdb"]),
                "rv_valid": r["rv_valid"].lower() == "true",
                "rv_kms": float(r["rv_kms"]),
                "rv_err_kms": float(r["rv_err_kms"]),
                "expected_snr": float(r["expected_snr"]),
                "in_vari_range": r["in_vari_range"].lower() == "true",
            })

    # 1. Verify binned light curve and chi2
    assert len(binned) == summary["transit_fit"]["n_bins"] == 51
    total_pts = sum(r[5] for r in binned)
    assert total_pts == summary["transit_fit"]["n_points_in_bins"] == 816
    chi2_free = sum(((y - mf) / e) ** 2 for _, y, e, mf, _, _ in binned)
    chi2_prior = sum(((y - mp) / e) ** 2 for _, y, e, _, mp, _ in binned)
    assert abs(chi2_free - summary["transit_fit"]["free_density_profile"]["binned_chi2"]) < 0.05
    assert abs(chi2_prior - summary["transit_fit"]["circular_prior_profile"]["binned_chi2"]) < 0.05

    # 2. Verify frontmatter plot matches CSVs exactly
    md_data, md_model = extract_frontmatter_points(FINDING_MD)
    assert len(md_data) == len(binned), f"MD data points {len(md_data)} != CSV {len(binned)}"
    assert len(md_model) == len(model), f"MD model points {len(md_model)} != CSV {len(model)}"
    for i, (mp, cp) in enumerate(zip(md_data, binned)):
        assert len(mp) == 3 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp[:3])), f"Data mismatch at {i}"
    for i, (mp, cp) in enumerate(zip(md_model, model)):
        assert len(mp) == 2 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"Model mismatch at {i}"

    # 3. Verify all 8 individual transits and odd/even agreement
    assert len(epochs) == 8
    assert min(e["snr"] for e in epochs) > 11.2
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
    assert abs(oe_sig) < 0.6

    # 4. Verify Gaia DR4 phase-locked RV fits and 80 M_J EB exclusion
    P = summary["ephemeris"]["period_joint_tess_gaia_d"]
    T0_BJD = summary["ephemeris"]["t0_mid_joint_bjd_tdb"]
    M1 = summary["gaia_dr4_epoch_rv"]["m_star_flame_msun"]
    valid_90 = [r for r in rvs if r["rv_valid"]]
    snr3_73 = [r for r in valid_90 if r["expected_snr"] >= 3.0]
    clean_86 = [r for r in valid_90 if r["in_vari_range"]]
    assert len(rvs) == 91 and len(valid_90) == 90 and len(snr3_73) == 73 and len(clean_86) == 86

    f90 = fit_phase_locked_rv(valid_90, P, T0_BJD, M1)
    f73 = fit_phase_locked_rv(snr3_73, P, T0_BJD, M1)
    f86 = fit_phase_locked_rv(clean_86, P, T0_BJD, M1)
    k_eb80 = k_from_m2(80.0, M1, P)
    eb_excl_sig = (k_eb80 - f90["K"]) / f90["K_err"]

    assert abs(f90["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_90_valid"]["M2_95_bayes_flame_mj"]) < 0.05
    assert abs(f90["M2_95_sc"] - summary["gaia_dr4_epoch_rv"]["all_90_valid"]["M2_95_bayes_scaled_flame_mj"]) < 0.05
    assert abs(f73["M2_95"] - summary["gaia_dr4_epoch_rv"]["snr_ge_3_73"]["M2_95_bayes_flame128_mj"]) < 0.10
    assert abs(f86["M2_95"] - summary["gaia_dr4_epoch_rv"]["vari_range_86_clean"]["M2_95_bayes_flame128_mj"]) < 0.10
    assert eb_excl_sig > 11.5

    print(f"OK: {len(binned)} binned points ({total_pts} TESS-SPOC points) and {len(model)} model points match findings/tic-424431647-01.md")
    print(f"OK: binned chi2 = {chi2_free:.2f} (free-density) vs {chi2_prior:.2f} (circular prior) for {len(binned)} bins (dchi2 = {chi2_prior - chi2_free:.2f})")
    print(f"OK: 8/8 TESS-SPOC transits detected (11.2-13.4 sigma each); weighted core depth = {d_mean:.1f} +/- {d_err:.1f} ppm (odd-even {oe_sig:+.2f} sigma)")
    print(f"OK: Gaia DR4 RVs (90 valid unclipped): K = {f90['K']:+.3f} +/- {f90['K_err']:.3f} km/s -> M2 < {f90['M2_95']:.2f} M_J ({f90['M2_95_sc']:.2f} M_J UWE-scaled)")
    print(f"OK: Gaia DR4 RVs (73 SNR>=3 / 86 clean): M2 < {f73['M2_95']:.2f} / {f86['M2_95']:.2f} M_J; 80 M_J EB (K={k_eb80:.2f} km/s) ruled out at {eb_excl_sig:.1f} sigma")
    return 0


if __name__ == "__main__":
    sys.exit(main())
