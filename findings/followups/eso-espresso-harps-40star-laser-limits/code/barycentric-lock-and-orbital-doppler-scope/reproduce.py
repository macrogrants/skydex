#!/usr/bin/env python3
"""
Reproduce the barycentric-lock orbital-Doppler completeness and catalog
reconciliation audit for eso-espresso-harps-40star-laser-limits.

Uses only the parent entry's committed CSVs (eso_120_dp_ids.csv,
catalog_40star_laser_limits.csv, survey_summary.json) and Python's standard
library. Run from the repository root:

    python3 findings/followups/eso-espresso-harps-40star-laser-limits/code/barycentric-lock-and-orbital-doppler-scope/reproduce.py
"""

from __future__ import annotations

import csv
import json
import math
import pathlib
import random
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
PARENT_CODE = ROOT / "findings" / "code" / "eso-espresso-harps-40star-laser-limits"

C_KMS = 299792.458
CH1_TOL_A = 0.02  # Channel 1 barycentric lock window (+/- 0.02 A)
REF_LAMBDA_A = 5500.0  # reference optical wavelength used in parent power conversion
CH1_TOL_KMS = (CH1_TOL_A / REF_LAMBDA_A) * C_KMS  # +/- 1.090 km/s at 5500 A

# Representative published habitable-zone / inner-planet periods (days) and
# approximate circular orbital speeds (km/s) for confirmed HZ hosts in the
# 12-star M-dwarf subsample, plus generic benchmarks for all 40 stars.
PUBLISHED_MDWARF_HZ = {
    "GJ_1002": ("GJ 1002 b", 10.35, 39.2),
    "GJ_1061": ("GJ 1061 d", 13.03, 35.8),
    "Barnards_Star": ("Barnard b", 3.15, 65.5),
    "Ross_128": ("Ross 128 b", 9.87, 45.7),
    "Wolf_1061": ("Wolf 1061 c", 17.87, 46.2),
    "GJ_273": ("GJ 273 b", 18.65, 45.4),
    "GJ_581": ("GJ 581 c", 12.92, 52.9),
    "GJ_667C": ("GJ 667C c", 28.14, 41.3),
    "GJ_832": ("GJ 832 c", 35.68, 43.3),
}


def pair_retention_mc(
    mjds: list[float],
    period_days: float,
    v_orb_kms: float,
    tol_kms: float,
    n_trials: int = 50000,
    seed: int = 20261214,
) -> float:
    """
    Fraction of isotropic circular orbits (cos i ~ U(0,1), phi0 ~ U(0, 2pi))
    for which AT LEAST ONE pair among the 3 observed MJDs satisfies
    |v_r(t_a) - v_r(t_b)| <= tol_kms.
    """
    rng = random.Random(seed)
    t0, t1, t2 = sorted(mjds)
    w = 2.0 * math.pi / period_days
    d1 = w * (t1 - t0)
    d2 = w * (t2 - t0)
    hits = 0
    for _ in range(n_trials):
        cos_i = rng.random()
        amp = v_orb_kms * math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
        phi = rng.random() * 2.0 * math.pi
        v0 = amp * math.cos(phi)
        v1 = amp * math.cos(phi + d1)
        v2 = amp * math.cos(phi + d2)
        if (
            abs(v1 - v0) <= tol_kms
            or abs(v2 - v0) <= tol_kms
            or abs(v2 - v1) <= tol_kms
        ):
            hits += 1
    return hits / n_trials


def main() -> None:
    cat_rows = list(csv.DictReader((PARENT_CODE / "catalog_40star_laser_limits.csv").open()))
    dp_rows = list(csv.DictReader((PARENT_CODE / "eso_120_dp_ids.csv").open()))
    summ = json.loads((PARENT_CODE / "survey_summary.json").read_text(encoding="utf-8"))

    by_star: dict[str, list[dict]] = defaultdict(list)
    for r in dp_rows:
        by_star[r["star"]].append(r)

    per_star_out: list[dict] = []
    fgk_retentions: list[float] = []
    mdw_generic_retentions: list[float] = []
    mdw_known_retentions: list[float] = []
    max_intra_smear_kms = 0.0

    for idx, r in enumerate(cat_rows):
        star = r["star"]
        epochs = sorted(by_star[star], key=lambda x: float(x["t_min"]))
        mjds = [float(x["t_min"]) for x in epochs]
        exps = [float(x["t_exptime"]) for x in epochs]
        dt_min = min(mjds[1] - mjds[0], mjds[2] - mjds[1])
        dt_max = mjds[2] - mjds[0]
        is_m = r["spt"].startswith("M")

        if is_m:
            # Generic M-dwarf HZ orbit: P = 15 d, v_orb = 40 km/s
            ret_gen = pair_retention_mc(mjds, 15.0, 40.0, CH1_TOL_KMS, seed=20261214 + idx)
            mdw_generic_retentions.append(ret_gen)
            if star in PUBLISHED_MDWARF_HZ:
                pname, p_d, vorb = PUBLISHED_MDWARF_HZ[star]
                ret_known = pair_retention_mc(mjds, p_d, vorb, CH1_TOL_KMS, seed=20270000 + idx)
                mdw_known_retentions.append(ret_known)
            else:
                pname, p_d, vorb, ret_known = "", 15.0, 40.0, ret_gen
        else:
            # Generic 1 AU Earth-like orbit: P = 365.25 d, v_orb = 29.78 km/s
            pname, p_d, vorb = "1 AU benchmark", 365.2569, 29.78
            ret_gen = pair_retention_mc(mjds, p_d, vorb, CH1_TOL_KMS, seed=20261214 + idx)
            ret_known = ret_gen
            fgk_retentions.append(ret_gen)

        # Max intra-exposure radial acceleration smear for Channel 2 check:
        # |dv/dt|_max = v_orb * (2*pi / P_sec)
        max_accel_kms_per_s = vorb * (2.0 * math.pi / (p_d * 86400.0))
        smear_kms = max_accel_kms_per_s * max(exps)
        if smear_kms > max_intra_smear_kms:
            max_intra_smear_kms = smear_kms

        per_star_out.append(
            {
                "star": star,
                "group": "M-dwarf" if is_m else "FGK",
                "instrument": r["instrument"],
                "dt_min_days": round(dt_min, 2),
                "dt_max_days": round(dt_max, 2),
                "max_exptime_s": round(max(exps), 1),
                "max_dBERV_kms": round(float(r["max_dBERV_kms"]), 2),
                "benchmark_planet": pname or "generic M-HZ (15d, 40 km/s)",
                "ch1_retention_pct": round(100.0 * ret_known, 2),
                "max_intra_exp_smear_kms": round(smear_kms, 3),
                "csv_cw_unexplained": int(r["cw_unexplained"]),
                "csv_pulsed_unexplained": int(r["pulsed_unexplained"]),
            }
        )

    out_csv = HERE / "per_star_doppler_audit.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_star_out[0].keys()))
        w.writeheader()
        w.writerows(per_star_out)

    # Catalog vs summary reconciliation
    cw_total = sum(int(r["cw_unexplained"]) for r in cat_rows)
    pulsed_total = sum(int(r["pulsed_unexplained"]) for r in cat_rows)
    pulsed_esp_m = sum(
        int(r["pulsed_unexplained"])
        for r in cat_rows
        if r["instrument"] == "ESPRESSO" and r["spt"].startswith("M")
    )
    pulsed_harps_m = sum(
        int(r["pulsed_unexplained"])
        for r in cat_rows
        if r["instrument"] == "HARPS" and r["spt"].startswith("M")
    )
    pulsed_harps_fgk = sum(
        int(r["pulsed_unexplained"])
        for r in cat_rows
        if r["instrument"] == "HARPS" and not r["spt"].startswith("M")
    )
    pulsed_esp_fgk = sum(
        int(r["pulsed_unexplained"])
        for r in cat_rows
        if r["instrument"] == "ESPRESSO" and not r["spt"].startswith("M")
    )

    # Effective prevalence limit if only barycentric-locked fraction survives Ch1
    mean_ret_all = sum(r["ch1_retention_pct"] / 100.0 for r in per_star_out) / len(per_star_out)
    mean_ret_fgk = sum(fgk_retentions) / len(fgk_retentions)
    mean_ret_mdw_known = sum(mdw_known_retentions) / len(mdw_known_retentions)
    mean_ret_mdw_gen = sum(mdw_generic_retentions) / len(mdw_generic_retentions)

    summary = {
        "ch1_tol_A": CH1_TOL_A,
        "ch1_tol_kms_at_5500A": round(CH1_TOL_KMS, 3),
        "mean_ch1_retention_all40_pct": round(100.0 * mean_ret_all, 2),
        "mean_ch1_retention_fgk28_1au_pct": round(100.0 * mean_ret_fgk, 2),
        "mean_ch1_retention_mdw12_generic_pct": round(100.0 * mean_ret_mdw_gen, 2),
        "mean_ch1_retention_mdw9_published_hz_pct": round(100.0 * mean_ret_mdw_known, 2),
        "effective_n_stars_uncompensated_all40": round(sum(r["ch1_retention_pct"] / 100.0 for r in per_star_out), 2),
        "max_intra_exposure_smear_kms": round(max_intra_smear_kms, 3),
        "csv_reconciliation": {
            "cw_unexplained_total": cw_total,
            "cw_unexplained_stars": [
                {"star": r["star"], "cw": int(r["cw_unexplained"]), "max_dBERV_kms": round(float(r["max_dBERV_kms"]), 2)}
                for r in cat_rows
                if int(r["cw_unexplained"]) > 0
            ],
            "summary_json_persistent_cw_detections": summ["persistent_cw_detections"],
            "pulsed_unexplained_total": pulsed_total,
            "pulsed_espresso_mdwarf": pulsed_esp_m,
            "pulsed_harps_mdwarf": pulsed_harps_m,
            "pulsed_harps_fgk": pulsed_harps_fgk,
            "pulsed_espresso_fgk": pulsed_esp_fgk,
        },
    }
    (HERE / "audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print("=== ESO 40-STAR BARYCENTRIC-LOCK & CATALOG AUDIT ===")
    print(f"Channel 1 tolerance at 5500 A: +/- {CH1_TOL_A} A = +/- {CH1_TOL_KMS:.3f} km/s")
    print(f"Mean Ch1 >=2-of-3 survival (28 FGK, 1 AU circular HZ):        {100*mean_ret_fgk:.2f}%")
    print(f"Mean Ch1 >=2-of-3 survival (12 M-dwarfs, generic 15d/40km/s): {100*mean_ret_mdw_gen:.2f}%")
    print(f"Mean Ch1 >=2-of-3 survival (9 published M-dwarf HZ planets):  {100*mean_ret_mdw_known:.2f}%")
    print(f"Mean Ch1 >=2-of-3 survival (all 40 combined):                 {100*mean_ret_all:.2f}% (N_eff = {summary['effective_n_stars_uncompensated_all40']:.2f} / 40)")
    print(f"Max intra-exposure orbital smear across all 120 spectra:      {max_intra_smear_kms:.3f} km/s (vs LSF ~2.1-2.6 km/s)")
    print("\nCSV vs Markdown reconciliation:")
    print(f"  cw_unexplained in CSV:     {cw_total} ({summary['csv_reconciliation']['cw_unexplained_stars']})")
    print(f"  pulsed_unexplained in CSV: {pulsed_total} (ESPRESSO M: {pulsed_esp_m}, HARPS M: {pulsed_harps_m}, HARPS FGK: {pulsed_harps_fgk}, ESPRESSO FGK: {pulsed_esp_fgk})")


if __name__ == "__main__":
    main()
