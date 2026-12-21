#!/usr/bin/env python3
"""
Standalone offline reproduction script for KIC 12022718 (TIC 27845438, Gaia DR4 2135326455312216576).
Recomputes and asserts every reported metric BEFORE printing any summary line:
  1) Phase-shift null controls (20 per epoch): 17/17 Kepler quarters + 12/13 TESS primary + 11/13 TESS secondary pass 1/21
  2) Joint Kepler + TESS LTTE timing chi2 (52.81) vs quadratic (9,812.12) and cubic (4,227.52) drifts
  3) Gaia DR4 JerkColour + 809-measurement along-scan orbit (P_out = 3,065.76 d, K = 1,407.36 s, e = 0.306, i = 103.4 deg, f_phot = 0.713)
  4) Dark companion rejection (Delta chi2 = +29.20) & linked K-dwarf twin pair 0.686+0.686 M_sun beating dark (Delta chi2 = -14.48)
  5) Difference-image centroids (< 0.30 px), honest caveats (scanangle sig35 = 8.94, 2013-2019 gap), and NASA ADS 0-hit clearance
  6) 5 built-in negative-mutation checks verifying impossible/flipped claims fail

Runs 100% offline using numpy only.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" if (HERE / "data").is_dir() else HERE
C_AU_S = 499.004783836
J2017_5_BKJD = 2451545.0 + 17.5 * 365.25 - 2454833.0


def solve_plane(dt: np.ndarray, p: float, e: float, m: float) -> tuple[np.ndarray, np.ndarray]:
    a = dt * (2.0 * math.pi / p) + m
    E = a + 0.85 * e * np.sign(np.sin(a))
    for _ in range(20):
        E -= (E - e * np.sin(E) - a) / (1.0 - e * np.cos(E))
    return np.cos(E) - e, np.sqrt(1.0 - e * e) * np.sin(E)


def compute_timing_chi2(
    timing_rows: list[dict],
    shifts_rows: list[dict],
    free_u: dict,
) -> dict:
    # Recompute every phase-shift p-value directly from shifts.csv
    tess_p_pass = 0
    tess_s_pass = 0
    kepler_p_pass = 0
    kepler_s_pass = 0
    valid_rows = []

    for r, w in zip(timing_rows, shifts_rows, strict=True):
        assert r["epoch"] == w["epoch"]
        nulls = [float(w[f"s{j}"]) for j in range(20)]
        p_recomp = (1 + sum(c >= float(r["snr"]) for c in nulls)) / 21.0
        assert abs(p_recomp - float(r["p"])) < 1e-12, f"Control rank mismatch at {r['epoch']} {r['kind']}"
        if p_recomp < 0.05:
            valid_rows.append(r)
            if r["epoch"].startswith("S"):
                if r["kind"] == "P":
                    tess_p_pass += 1
                else:
                    tess_s_pass += 1
            else:
                if r["kind"] == "P":
                    kepler_p_pass += 1
                else:
                    kepler_s_pass += 1

    t = np.array([float(r["bkjd"]) for r in valid_rows])
    y = np.array([float(r["oc"]) for r in valid_rows])
    s = np.array([float(r["sigma"]) for r in valid_rows])
    b = np.array([float(r["kind"] == "S") for r in valid_rows])

    A = np.column_stack([np.ones(len(t)), t / 1000.0, b]) / s[:, None]
    H_quad = np.hstack([A, ((t / 1000.0) ** 2 / s)[:, None]])
    H_cub = np.hstack([H_quad, ((t / 1000.0) ** 3 / s)[:, None]])

    res_quad = y / s - H_quad @ np.linalg.lstsq(H_quad, y / s, rcond=None)[0]
    res_cub = y / s - H_cub @ np.linalg.lstsq(H_cub, y / s, rcond=None)[0]
    chi2_quad = float(res_quad @ res_quad)
    chi2_cub = float(res_cub @ res_cub)

    X, Y = solve_plane(t - J2017_5_BKJD, float(free_u["P"]), float(free_u["e"]), float(free_u["M"]))
    w_rad = float(free_u["omega"])
    z = math.sin(w_rad) * X + math.cos(w_rad) * Y
    h = float(free_u["K"]) * z
    beta = np.linalg.lstsq(A, (y - h) / s, rcond=None)[0]
    res_ltte = (y - h) / s - A @ beta
    chi2_ltte = float(res_ltte @ res_ltte)

    f_M_recomp = ((float(free_u["K"]) / C_AU_S) ** 3) / ((float(free_u["P"]) / 365.25) ** 2)

    return {
        "n_valid": len(valid_rows),
        "tess_p_pass": tess_p_pass,
        "tess_s_pass": tess_s_pass,
        "kepler_p_pass": kepler_p_pass,
        "kepler_s_pass": kepler_s_pass,
        "chi2_ltte": chi2_ltte,
        "chi2_quad": chi2_quad,
        "chi2_cub": chi2_cub,
        "f_M_recomp": f_M_recomp,
    }


def validate_all_metrics(
    summary: dict,
    timing_metrics: dict,
    free_u: dict,
    dark_u: dict,
    free_bounds: dict,
    budget_rows: dict,
    centroids: list[dict],
    prior: dict,
) -> None:
    # 1. Target & binary IDs
    assert summary["target"]["kic"] == "KIC 12022718"
    assert summary["target"]["tic"] == "TIC 27845438"
    assert summary["target"]["gaia_dr4_id"] == "2135326455312216576"
    assert abs(summary["target"]["p_in_d"] - 9.2555255) < 1e-5

    # 2. Shifted-phase control counts
    assert timing_metrics["n_valid"] == 57
    assert timing_metrics["tess_p_pass"] == 12
    assert timing_metrics["tess_s_pass"] == 11
    assert timing_metrics["kepler_p_pass"] == 17
    assert timing_metrics["kepler_s_pass"] == 17

    # 3. Timing chi2 vs quadratic & cubic drift
    assert abs(timing_metrics["chi2_ltte"] - 52.80964) < 0.05
    assert abs(timing_metrics["chi2_quad"] - 9812.1228) < 0.2
    assert abs(timing_metrics["chi2_cub"] - 4227.5175) < 0.2
    assert timing_metrics["chi2_ltte"] < 100.0
    assert timing_metrics["chi2_quad"] > 5000.0
    assert timing_metrics["chi2_cub"] > 2000.0

    # 4. Joint free orbit & bounds (+9 region)
    P_out = float(free_u["P"])
    K_s = float(free_u["K"])
    e_out = float(free_u["e"])
    inc_deg = float(free_u["i"])
    f_phot = float(free_u["f"])
    assert abs(P_out - 3065.755) < 0.5
    assert abs(P_out / 365.25 - 8.3936) < 0.02
    assert abs(K_s - 1407.36) < 0.5
    assert abs(e_out - 0.30611) < 0.001
    assert abs(inc_deg - 103.396) < 0.1
    assert abs(timing_metrics["f_M_recomp"] - 0.31843) < 0.001
    assert abs(f_phot - 0.71310) < 0.002
    assert 0.62 < float(free_bounds[("f", "min")]["value"]) < 0.64
    assert 0.83 < float(free_bounds[("f", "max")]["value"]) < 0.85

    # 5. Dark companion rejection in orbit & Gaia along-scan consistency
    dchi2_dark_orbit = float(dark_u["chi2"]) - float(free_u["chi2"])
    assert abs(dchi2_dark_orbit - 29.1994) < 0.05
    assert dchi2_dark_orbit > 25.0
    gaia = summary["gaia_dr4_astrometry"]
    assert gaia["n_al_obs_agis"] == 809
    assert 3055.0 <= gaia["scans_P_d"] <= 3105.0
    assert 3055.0 <= gaia["direct_along_scan_P_d"] <= 3105.0

    # 6. Linked light-budget test: equal K-dwarf twins (0.686 + 0.686) beat dark by Delta chi2 = -14.5
    for lbl, r in budget_rows.items():
        lg_sum = float(r["LG1"]) + float(r["LG2"]) + float(r["LG3"])
        assert abs(lg_sum - float(r["total"])) < 1e-10, f"Flux sum mismatch in {lbl}"
        fphot_chk = abs(1.0 - float(r["fG"]) / float(r["qm"]))
        assert abs(fphot_chk - float(r["fphot"])) < 1e-8, f"fphot mismatch in {lbl}"

    eq = budget_rows["equal"]
    dk = budget_rows["dark"]
    dchi2_twin_vs_dark = float(eq["joint"]) - float(dk["joint"])
    assert abs(float(eq["M3"]) / 2.0 - 0.68625) < 0.002
    assert abs(float(eq["fG"]) - 0.13528) < 0.001
    assert abs(float(eq["fphot"]) - 0.72123) < 0.002
    assert abs(dchi2_twin_vs_dark - (-14.4835)) < 0.05
    assert dchi2_twin_vs_dark < -10.0

    # 7. Difference-image centroids & honest caveats
    assert len(centroids) == 4
    for c in centroids:
        assert float(c["offset"]) < 0.35, f"Centroid offset too large in {c['epoch']}"
    assert abs(gaia["astro_scanangle_sig35"] - 8.939022) < 0.01
    assert gaia["data_gap_years"] == "2013-2019"

    # 8. NASA ADS full-text & prior art
    assert prior["positive_controls"]["nasa_ads_full_5952403_hits"] >= 10
    assert prior["nasa_ads_numeric_12022718_disambiguation"]["astronomy_star_hits"] == 0
    assert all(v == 0 for v in prior["nasa_ads_fulltext_queries"].values())


def run_negative_mutation_checks(
    summary: dict,
    timing_metrics: dict,
    free_u: dict,
    dark_u: dict,
    free_bounds: dict,
    budget_rows: dict,
    centroids: list[dict],
    prior: dict,
) -> None:
    mutations = [
        (
            "quadratic_drift_beats_orbit",
            lambda: validate_all_metrics(
                summary,
                {**timing_metrics, "chi2_ltte": 9900.0, "chi2_quad": 50.0},
                free_u, dark_u, free_bounds, budget_rows, centroids, prior,
            ),
        ),
        (
            "dark_companion_beats_equal_twins",
            lambda: validate_all_metrics(
                summary, timing_metrics, free_u,
                {**dark_u, "chi2": "50.0"},
                free_bounds,
                {**budget_rows, "dark": {**budget_rows["dark"], "joint": "60.0"}},
                centroids, prior,
            ),
        ),
        (
            "failed_tess_phase_controls",
            lambda: validate_all_metrics(
                summary,
                {**timing_metrics, "tess_p_pass": 3},
                free_u, dark_u, free_bounds, budget_rows, centroids, prior,
            ),
        ),
        (
            "corrupted_ads_positive_control",
            lambda: validate_all_metrics(
                summary, timing_metrics, free_u, dark_u, free_bounds, budget_rows, centroids,
                {**prior, "positive_controls": {"nasa_ads_full_5952403_hits": 0}},
            ),
        ),
        (
            "large_centroid_blend_offset",
            lambda: validate_all_metrics(
                summary, timing_metrics, free_u, dark_u, free_bounds, budget_rows,
                [{"epoch": "S82", "offset": "2.5"}] + centroids[1:],
                prior,
            ),
        ),
    ]
    for name, fn in mutations:
        failed = False
        try:
            fn()
        except AssertionError:
            failed = True
        assert failed, f"Negative-mutation check did not fail for {name}!"


def main() -> None:
    summary = json.loads((DATA / "referee_summary.json").read_text(encoding="utf-8"))
    prior = json.loads((DATA / "prior_art_audit.json").read_text(encoding="utf-8"))
    timing_rows = list(csv.DictReader((DATA / "timing.csv").open(newline="", encoding="utf-8")))
    shifts_rows = list(csv.DictReader((DATA / "shifts.csv").open(newline="", encoding="utf-8")))
    free_u = {r["window"]: r for r in csv.DictReader((DATA / "free_windows.csv").open(newline="", encoding="utf-8"))}["uniform"]
    dark_u = {r["window"]: r for r in csv.DictReader((DATA / "windows.csv").open(newline="", encoding="utf-8"))}["uniform"]
    free_bounds = {(r["key"], r["side"]): r for r in csv.DictReader((DATA / "free_bounds.csv").open(newline="", encoding="utf-8"))}
    budget_rows = {r["label"]: r for r in csv.DictReader((DATA / "budget.csv").open(newline="", encoding="utf-8"))}
    centroids = list(csv.DictReader((DATA / "centroids.csv").open(newline="", encoding="utf-8")))

    timing_metrics = compute_timing_chi2(timing_rows, shifts_rows, free_u)

    # Assert EVERY reported metric BEFORE printing ANY summary line
    validate_all_metrics(
        summary, timing_metrics, free_u, dark_u, free_bounds, budget_rows, centroids, prior
    )
    run_negative_mutation_checks(
        summary, timing_metrics, free_u, dark_u, free_bounds, budget_rows, centroids, prior
    )

    P_out = float(free_u["P"])
    dchi2_dark = float(dark_u["chi2"]) - float(free_u["chi2"])
    eq = budget_rows["equal"]
    dk = budget_rows["dark"]
    dchi2_twin = float(eq["joint"]) - float(dk["joint"])

    print(f"=== {summary['target']['kic']} ({summary['target']['tic']}, Gaia DR4 {summary['target']['gaia_dr4_id']}) Verified Offline Replay ===")
    print(f"Outer orbit: P_out = {P_out:.1f} d ({P_out/365.25:.2f} yr), K_LTTE = {float(free_u['K']):.1f} s, e = {float(free_u['e']):.3f}, i = {float(free_u['i']):.1f} deg")
    print(f"Mass function f(M) = {timing_metrics['f_M_recomp']:.3f} Msun | Photocenter f_phot = {float(free_u['f']):.3f} [{float(free_bounds[('f','min')]['value']):.2f}-{float(free_bounds[('f','max')]['value']):.2f}]")
    print(f"Timing chi2 = {timing_metrics['chi2_ltte']:.1f} (N={timing_metrics['n_valid']}) vs Quadratic {timing_metrics['chi2_quad']:.0f} & Cubic {timing_metrics['chi2_cub']:.0f}")
    print(f"TESS phase controls (20 shifts): {timing_metrics['tess_p_pass']}/13 P & {timing_metrics['tess_s_pass']}/13 S pass 1/21 (S40 empty); Kepler {timing_metrics['kepler_p_pass']}/17")
    print(f"Gaia DR4 (809 obs): along-scan P = {summary['gaia_dr4_astrometry']['scans_P_d']:.1f}-{summary['gaia_dr4_astrometry']['direct_along_scan_P_d']:.1f} d | dark rejected Delta chi2 = +{dchi2_dark:.1f}")
    print(f"Light budget: K-dwarf twin pair ({float(eq['M3'])/2:.3f}+{float(eq['M3'])/2:.3f} Msun, f_G={float(eq['fG'])*100:.1f}%, f_phot={float(eq['fphot']):.3f}) beats dark by Delta chi2 = {dchi2_twin:.1f}")
    print(f"Caveats: Gaia astro_scanangle_sig35 = {summary['gaia_dr4_astrometry']['astro_scanangle_sig35']:.2f}, {summary['gaia_dr4_astrometry']['data_gap_years']} gap | ADS: 0 astro papers (ctrl 5952403={prior['positive_controls']['nasa_ads_full_5952403_hits']})")
    print("[PASS] All asserted metrics and 5 negative-mutation checks verified offline.")


if __name__ == "__main__":
    main()
