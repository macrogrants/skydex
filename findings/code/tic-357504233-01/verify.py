#!/usr/bin/env python3
"""Verify the light curve, transit epochs, and Gaia DR4 RV mass bounds for TIC 357504233.01.

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/tic-357504233-01/verify.py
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
FINDING_MD = REPO_ROOT / "findings" / "tic-357504233-01.md"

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
    k95 = bayes_k95_positive(k_hat, k_err)
    return {
        "n": len(rows),
        "gamma": gamma,
        "K": k_hat,
        "K_err": k_err,
        "uwe": uwe,
        "K95": k95,
        "M2_95": m2_from_k(k95, m1_msun, period_d),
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
                float(r["model_ppm"]),
                int(r["n_points"]),
            ))

    model = []
    with (CODE_DIR / "model_curve.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            model.append((float(r["hours_from_midtransit"]), float(r["model_ppm"])))

    epochs = []
    with (CODE_DIR / "transit_epochs.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            epochs.append({
                "epoch": int(r["epoch"]),
                "sector": int(r["sector"]),
                "parity": r["parity"],
                "pdc_dep": float(r["pdcsap_depth_ppm"]),
                "pdc_err": float(r["pdcsap_err_ppm"]),
                "sap_dep": float(r["sap_depth_ppm"]),
                "sap_err": float(r["sap_err_ppm"]),
            })

    rvs = []
    with (CODE_DIR / "epoch_rv.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            rvs.append({
                "idx": int(r["idx"]),
                "bjd_tdb": float(r["bjd_tdb"]),
                "rv_valid": r["rv_valid"].lower() == "true",
                "outlier_status": int(r["outlier_status"]),
                "rv_kms": float(r["rv_kms"]),
                "rv_err_kms": float(r["rv_err_kms"]),
                "n_ccd_valid": int(r["n_ccd_valid"]),
                "in_vari_sel": r["in_vari_sel"].lower() == "true",
            })

    # 1. Verify binned light curve and chi2
    assert len(binned) == summary["ephemeris_and_fit"]["n_bins"] == 26
    total_pts = sum(r[4] for r in binned)
    assert total_pts == summary["ephemeris_and_fit"]["n_points_in_bins"] == 622
    chi2 = sum(((y - m) / e) ** 2 for _, y, e, m, _ in binned)
    assert abs(chi2 - summary["ephemeris_and_fit"]["binned_chi2"]) < 0.05

    # 2. Verify frontmatter plot matches CSVs exactly
    md_data, md_model = extract_frontmatter_points(FINDING_MD)
    assert len(md_data) == len(binned), f"MD data points {len(md_data)} != CSV {len(binned)}"
    assert len(md_model) == len(model), f"MD model points {len(md_model)} != CSV {len(model)}"
    for i, (mp, cp) in enumerate(zip(md_data, binned)):
        assert len(mp) == 3 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp[:3])), f"Data mismatch at {i}"
    for i, (mp, cp) in enumerate(zip(md_model, model)):
        assert len(mp) == 2 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"Model mismatch at {i}"

    # 3. Verify all 8 covered transits in PDCSAP and SAP
    assert len(epochs) == 8
    assert all(e["pdc_dep"] > 4500.0 and e["sap_dep"] > 4200.0 for e in epochs)
    w_pdc = sum(1.0 / (e["pdc_err"] ** 2) for e in epochs)
    d_pdc = sum(e["pdc_dep"] / (e["pdc_err"] ** 2) for e in epochs) / w_pdc
    e_pdc = 1.0 / math.sqrt(w_pdc)
    w_sap = sum(1.0 / (e["sap_err"] ** 2) for e in epochs)
    d_sap = sum(e["sap_dep"] / (e["sap_err"] ** 2) for e in epochs) / w_sap
    e_sap = 1.0 / math.sqrt(w_sap)
    assert d_pdc / e_pdc > 25.0 and d_sap / e_sap > 23.0

    # 4. Verify Gaia DR4 phase-locked RV fits and 80 M_J EB exclusion
    P = summary["ephemeris_and_fit"]["period_d"][0]
    T0_BJD = summary["ephemeris_and_fit"]["t0_first_btjd"][0] + 2457000.0
    M1 = summary["gaia_dr4_epoch_rv"]["m_star_flame_msun"]
    valid_46 = [r for r in rvs if r["rv_valid"]]
    clean_42 = [r for r in rvs if r["in_vari_sel"]]
    ccd3_39 = [r for r in valid_46 if r["n_ccd_valid"] == 3 and r["outlier_status"] == 0]
    assert len(rvs) == 47 and len(valid_46) == 46 and len(clean_42) == 42 and len(ccd3_39) == 39

    f46 = fit_phase_locked_rv(valid_46, P, T0_BJD, M1)
    f42 = fit_phase_locked_rv(clean_42, P, T0_BJD, M1)
    f39 = fit_phase_locked_rv(ccd3_39, P, T0_BJD, M1)
    k_eb80 = k_from_m2(80.0, M1, P)
    eb_excl_46 = (k_eb80 - f46["K"]) / f46["K_err"]
    eb_excl_42 = (k_eb80 - f42["K"]) / f42["K_err"]

    assert abs(f46["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_46_valid"]["M2_95_trunc_flame_mj"]) < 0.15
    assert abs(f42["M2_95"] - summary["gaia_dr4_epoch_rv"]["vari_selected_42"]["m2_95_trunc_mj_flame"]) < 0.20
    assert abs(f39["M2_95"] - summary["gaia_dr4_epoch_rv"]["all_3ccd_valid_39"]["m2_95_trunc_mj_flame"]) < 0.25
    assert eb_excl_46 > 10.0 and eb_excl_42 > 8.5

    print(f"OK: {len(binned)} binned points ({total_pts} TESS-SPOC points) and {len(model)} model points match findings/tic-357504233-01.md")
    print(f"OK: binned light-curve chi2 = {chi2:.2f} for {len(binned)} bins")
    print(f"OK: 8/8 TESS-SPOC transits detected: PDCSAP = {d_pdc:.0f} +/- {e_pdc:.0f} ppm ({d_pdc/e_pdc:.1f} sigma), SAP = {d_sap:.0f} +/- {e_sap:.0f} ppm ({d_sap/e_sap:.1f} sigma)")
    print(f"OK: Gaia DR4 RVs (46 valid / 42 clean / 39 all-3-CCD): M2 < {f46['M2_95']:.2f} / {f42['M2_95']:.2f} / {f39['M2_95']:.2f} M_J")
    print(f"OK: 80 M_J EB (K={k_eb80:.2f} km/s) ruled out at {eb_excl_46:.1f} sigma (46 valid) / {eb_excl_42:.1f} sigma (42 clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
