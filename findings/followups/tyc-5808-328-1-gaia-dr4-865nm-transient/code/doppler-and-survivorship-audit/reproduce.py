#!/usr/bin/env python3
"""
Reproduce the survivorship-bias and orbital-Doppler audit for
TYC 5808-328-1 (Gaia DR4 6840450861648293504).

Uses only committed repository tables from the independent 800-file Gaia DR4
Golden Sample survey (independent-check-significance) and Python's standard
library. Run from the repository root:

    python3 findings/followups/tyc-5808-328-1-gaia-dr4-865nm-transient/code/doppler-and-survivorship-audit/reproduce.py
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
SIGNIF_DIR = (
    ROOT
    / "findings"
    / "followups"
    / "tyc-5808-328-1-gaia-dr4-865nm-transient"
    / "code"
    / "independent-check-significance"
)

C_KMS = 299792.458
LAMBDA_NM = 865.59  # barycentric wavelength of TYC 5808-328-1 pair (nm)
BIN_PM = 25.0  # Gaia DR4 RVS published grid spacing (0.025 nm = 25 pm)
TYC_GAP_PM = 7.410990280618535  # fixed-LSF separation from target.json (pm)
TYC_Q_CUT = 7.611135876238621  # quadrature score at common bin from target.json
TYC_DT_DAYS = 46.80002069736565  # elapsed time between Hit 1 and Hit 2 (days)
TYC_MASS_MSUN = 1.158  # entry stellar mass (M_sun)
NOMINAL_LSF_SIGMA_PX = 1.27

# Scaling ratios from independent-check-significance/pipeline/project.py:
#   800 files: 857,479 total stars, 74,000 high-S/N stars
#   original parent census: 628,969 stars
PARENT_TOTAL_SCALE = 628969.0 / 857479.0
ALL_HIGH_SCALE = 628969.0 / 74000.0


def quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (pos - lo) * (sorted_vals[hi] - sorted_vals[lo])


def load_events() -> list[dict]:
    events_path = SIGNIF_DIR / "data" / "offca_events.csv"
    rows: list[dict] = []
    with events_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.append(
                {
                    "star": int(r["star"]),
                    "bin": int(r["bin"]),
                    "core_pm": float(r["core"]) * BIN_PM,
                    "lsf_pm": float(r["lsf"]) * BIN_PM,
                    "b0": float(r["b0"]),
                    "sigma": float(r["sigma"]),
                    "red_chi2": float(r["red_chi2"]),
                    "skew": float(r["skew"]),
                    "out": int(r["out"]),
                    "shape": int(r["shape"]),
                    "snr": float(r["snr"]),
                }
            )
    return rows


def run_survivorship_audit(rows: list[dict]) -> dict:
    n = len(rows)
    shape_pass = [r for r in rows if r["shape"] == 1]
    sigmas = sorted(r["sigma"] for r in rows)
    sigmas_sp = sorted(r["sigma"] for r in shape_pass)
    b0s = sorted(r["b0"] for r in rows)
    b0s_sp = sorted(r["b0"] for r in shape_pass)
    red_sp = sorted(r["red_chi2"] for r in shape_pass)
    skew_sp = sorted(abs(r["skew"]) for r in shape_pass)

    # Compare against TYC's two hits from target.json:
    # Hit 1: sigma=1.099 px, b0=4.712 (peak_score=5.254), red_chi2=0.728, |skew|=0.026
    # Hit 2: sigma=1.266 px, b0=5.977 (peak_score=5.977), red_chi2=0.505, |skew|=0.154
    in_lsf_band = sum(1 for r in rows if 0.90 <= r["sigma"] <= 1.65)
    ge_525 = sum(1 for r in rows if r["b0"] >= 5.25)

    summary = {
        "n_offca_events": n,
        "n_shape_pass": len(shape_pass),
        "frac_shape_pass": len(shape_pass) / n,
        "sigma_all_median": quantile(sigmas, 0.50),
        "sigma_all_q25": quantile(sigmas, 0.25),
        "sigma_all_q75": quantile(sigmas, 0.75),
        "sigma_shape_median": quantile(sigmas_sp, 0.50),
        "sigma_shape_q25": quantile(sigmas_sp, 0.25),
        "sigma_shape_q75": quantile(sigmas_sp, 0.75),
        "frac_sigma_090_165": in_lsf_band / n,
        "b0_all_median": quantile(b0s, 0.50),
        "b0_all_q25": quantile(b0s, 0.25),
        "b0_all_q75": quantile(b0s, 0.75),
        "frac_b0_ge_525": ge_525 / n,
        "b0_shape_median": quantile(b0s_sp, 0.50),
        "red_chi2_shape_median": quantile(red_sp, 0.50),
        "abs_skew_shape_median": quantile(skew_sp, 0.50),
    }

    # Write width histogram CSV for plotting / verification
    hist_path = HERE / "background_width_hist.csv"
    bin_edges = [0.4 + 0.1 * i for i in range(23)]  # 0.4 to 2.6 px
    with hist_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sigma_lo_px", "sigma_hi_px", "sigma_mid_px", "count_all", "count_shape_pass"])
        for lo, hi in zip(bin_edges[:-1], bin_edges[1:]):
            c_all = sum(1 for r in rows if lo <= r["sigma"] < hi)
            c_sp = sum(1 for r in shape_pass if lo <= r["sigma"] < hi)
            w.writerow([f"{lo:.2f}", f"{hi:.2f}", f"{0.5 * (lo + hi):.2f}", c_all, c_sp])

    return summary


def run_keplerian_drift_mc(n_trials: int = 200000, seed: int = 20261214) -> list[dict]:
    """
    Isotropic circular-orbit radial velocity drift |v_r(t0 + dt) - v_r(t0)| over
    dt = 46.800 d around TYC 5808-328-1 (M = 1.158 M_sun).
    For a circular orbit: v_r(t) = v_orb * sin(i) * cos(phi(t)),
    so |Delta v_r| = 2 * v_orb * sin(i) * |sin(Delta_phi / 2)| * |sin(phi_mid)|.
    """
    rng = random.Random(seed)
    # Pre-draw isotropic sin(i) = sqrt(1 - cos^2(i)) and |sin(phi_mid)|
    geom = []
    for _ in range(n_trials):
        cos_i = rng.random()
        sin_i = math.sqrt(max(0.0, 1.0 - cos_i * cos_i))
        phi = rng.random() * 2.0 * math.pi
        geom.append(sin_i * abs(math.sin(phi)))

    tyc_dv_kms = (TYC_GAP_PM / 1000.0) / LAMBDA_NM * C_KMS
    out_rows: list[dict] = []
    for label, a_au in [
        ("1.0 AU reference", 1.00),
        ("1.40 AU primordial HZ (entry)", 1.40),
        ("1.86 AU inner shifted HZ (entry)", 1.86),
        ("2.50 AU mid shifted HZ", 2.50),
        ("3.18 AU outer shifted HZ (entry)", 3.18),
    ]:
        p_days = 365.256898 * math.sqrt((a_au ** 3) / TYC_MASS_MSUN)
        v_orb_kms = 29.7846918 * math.sqrt(TYC_MASS_MSUN / a_au)
        dphi = 2.0 * math.pi * TYC_DT_DAYS / p_days
        max_dv_kms = 2.0 * v_orb_kms * abs(math.sin(0.5 * dphi))
        dvs = sorted(max_dv_kms * g for g in geom)
        row = {
            "orbit": label,
            "a_au": round(a_au, 2),
            "period_days": round(p_days, 1),
            "v_orb_kms": round(v_orb_kms, 2),
            "delta_phi_deg": round(math.degrees(dphi), 1),
            "max_dv_kms": round(max_dv_kms, 2),
            "median_dv_kms": round(quantile(dvs, 0.50), 2),
            "p90_dv_kms": round(quantile(dvs, 0.90), 2),
            "frac_within_tyc_2p57kms": round(
                sum(1 for x in dvs if x <= tyc_dv_kms) / n_trials, 4
            ),
            "frac_within_5kms": round(sum(1 for x in dvs if x <= 5.0) / n_trials, 4),
            "frac_within_10kms": round(sum(1 for x in dvs if x <= 10.0) / n_trials, 4),
            "frac_within_15kms": round(sum(1 for x in dvs if x <= 15.0) / n_trials, 4),
        }
        out_rows.append(row)

    out_path = HERE / "keplerian_drift_46p8d.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    return out_rows


def run_doppler_window_scan(rows: list[dict]) -> list[dict]:
    by_star: dict[int, list[dict]] = defaultdict(list)
    for r in rows:
        by_star[r["star"]].append(r)
    pairs_2 = [v for v in by_star.values() if len(v) == 2]
    n_pairs = len(pairs_2)
    assert n_pairs == 246, f"Expected 246 two-peak stars, got {n_pairs}"

    shape_pass = sorted([r for r in rows if r["shape"] == 1], key=lambda r: r["lsf_pm"])
    total_comb = len(rows) * (len(rows) - 1) // 2

    windows_kms = [
        ("TYC fitted (2.57 km/s)", (TYC_GAP_PM / 1000.0) / LAMBDA_NM * C_KMS, TYC_GAP_PM),
        ("5 km/s", 5.0, 5.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("7.5 km/s", 7.5, 7.5 / C_KMS * LAMBDA_NM * 1000.0),
        ("10 km/s", 10.0, 10.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("15 km/s", 15.0, 15.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("20 km/s", 20.0, 20.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("25 km/s", 25.0, 25.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("30 km/s", 30.0, 30.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("40 km/s", 40.0, 40.0 / C_KMS * LAMBDA_NM * 1000.0),
        ("50 km/s", 50.0, 50.0 / C_KMS * LAMBDA_NM * 1000.0),
    ]

    results: list[dict] = []
    for label, dv_kms, dlam_pm in windows_kms:
        obs_all = sum(1 for a, b in pairs_2 if abs(a["lsf_pm"] - b["lsf_pm"]) <= dlam_pm)
        obs_pass = sum(
            1
            for a, b in pairs_2
            if a["shape"] == 1
            and b["shape"] == 1
            and abs(a["lsf_pm"] - b["lsf_pm"]) <= dlam_pm
            and math.hypot(a["b0"], b["b0"]) >= TYC_Q_CUT
        )
        elig = 0
        j = 0
        for i in range(len(shape_pass)):
            while j < len(shape_pass) and shape_pass[j]["lsf_pm"] - shape_pass[i]["lsf_pm"] <= dlam_pm:
                j += 1
            bi = shape_pass[i]["b0"]
            for k in range(i + 1, j):
                if math.hypot(bi, shape_pass[k]["b0"]) >= TYC_Q_CUT:
                    elig += 1
        p_pair = elig / total_comb
        mu_sample = n_pairs * p_pair
        mu_parent = mu_sample * PARENT_TOTAL_SCALE
        mu_all_high = mu_sample * ALL_HIGH_SCALE
        results.append(
            {
                "window": label,
                "dv_kms": round(dv_kms, 2),
                "dlam_pm": round(dlam_pm, 2),
                "bins": round(dlam_pm / BIN_PM, 2),
                "obs_pairs_raw": obs_all,
                "obs_pairs_pass": obs_pass,
                "eligible_combinations": elig,
                "mu_74k_high": round(mu_sample, 4),
                "pct_74k_high": round(100.0 * (-math.expm1(-mu_sample)), 2),
                "mu_629k_mixed": round(mu_parent, 4),
                "pct_629k_mixed": round(100.0 * (-math.expm1(-mu_parent)), 2),
                "mu_629k_all_high": round(mu_all_high, 4),
                "pct_629k_all_high": round(100.0 * (-math.expm1(-mu_all_high)), 2),
            }
        )

    out_path = HERE / "doppler_window_rates.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    return results


def main() -> None:
    rows = load_events()
    surv = run_survivorship_audit(rows)
    kep = run_keplerian_drift_mc()
    dop = run_doppler_window_scan(rows)

    summary = {
        "survivorship": surv,
        "keplerian_drift_46p8d": kep,
        "doppler_windows": dop,
    }
    (HERE / "audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print("=== 1. DPAC SURVIVORSHIP AUDIT (5,558 real off-Ca-II spikes) ===")
    print(
        f"Shape-gate pass: {surv['n_shape_pass']}/{surv['n_offca_events']} "
        f"({100*surv['frac_shape_pass']:.1f}%)"
    )
    print(
        f"Gaussian sigma (nominal LSF {NOMINAL_LSF_SIGMA_PX} px): "
        f"all median={surv['sigma_all_median']:.2f} IQR=[{surv['sigma_all_q25']:.2f}, {surv['sigma_all_q75']:.2f}] | "
        f"shape-pass median={surv['sigma_shape_median']:.2f} IQR=[{surv['sigma_shape_q25']:.2f}, {surv['sigma_shape_q75']:.2f}]"
    )
    print(
        f"Matched-filter b0: median={surv['b0_all_median']:.2f} "
        f"IQR=[{surv['b0_all_q25']:.2f}, {surv['b0_all_q75']:.2f}], >=5.25: {100*surv['frac_b0_ge_525']:.1f}%"
    )
    print("\n=== 2. KEPLERIAN RADIAL-VELOCITY DRIFT OVER 46.800 d (M = 1.158 M_sun) ===")
    for r in kep:
        print(
            f"  {r['orbit']:34s} P={r['period_days']:6.1f}d  v_orb={r['v_orb_kms']:5.2f} km/s  "
            f"med|dv|={r['median_dv_kms']:4.2f}  p90={r['p90_dv_kms']:5.2f}  "
            f"<=2.57 km/s: {100*r['frac_within_tyc_2p57kms']:5.1f}%  <=10 km/s: {100*r['frac_within_10kms']:5.1f}%"
        )
    print("\n=== 3. DOPPLER-RELAXED CHANCE RATES (246 two-peak stars, 5,558 events) ===")
    for r in dop:
        print(
            f"  {r['window']:22s} ({r['dlam_pm']:6.2f} pm) obs_pass={r['obs_pairs_pass']} (raw={r['obs_pairs_raw']}) "
            f"| 74k high-SN: {r['pct_74k_high']:5.2f}% (mu={r['mu_74k_high']:.3f}) "
            f"| 629k mixed: {r['pct_629k_mixed']:5.2f}% | 629k all-high: {r['pct_629k_all_high']:5.2f}% (mu={r['mu_629k_all_high']:.2f})"
        )


if __name__ == "__main__":
    main()
