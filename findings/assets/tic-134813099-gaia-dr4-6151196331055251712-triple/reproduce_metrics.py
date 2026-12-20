#!/usr/bin/env python3
"""
Standalone offline reproduction script for TIC 134813099 (Gaia DR4 6151196331055251712).
Recomputes and asserts every reported key metric from local CSV/JSON receipts:
  1) Independent paired-sector LTTE WLS fit (K_P, K_S, A_obs, ratio, Delta chi2, M3, f3)
  2) Frozen pre-download witness SHA-256 lock(s) and blind TESSCut score recomputation (z_P, z_S, Delta chi2)
  3) Gaia DR4 orbital elements, scan-angle sig35 status, and NASA ADS full-text prior-art clearance
  4) Built-in negative-mutation checks proving impossible values fail

Runs 100% offline using numpy only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" if (HERE / "data").is_dir() else HERE


def kepler_z(t_btjd: np.ndarray, p_out: float, tp_j20175: float, e: float, w_deg: float) -> np.ndarray:
    tp_btjd = 936.875 + tp_j20175
    M = np.mod(2.0 * np.pi * (t_btjd - tp_btjd) / p_out, 2.0 * np.pi)
    E = M + e * np.sin(M)
    for _ in range(30):
        E = E - (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
    w = math.radians(w_deg)
    return (np.cos(E) - e) * math.sin(w) + math.sqrt(1.0 - e * e) * np.sin(E) * math.cos(w)


def wls_fit(t: np.ndarray, basis_col: np.ndarray, y: np.ndarray, s: np.ndarray):
    tau = (t - 2500.0) / 365.25
    X = np.column_stack([np.ones(len(t)), tau, basis_col]) / s[:, None]
    b = y / s
    v, _, _, _ = np.linalg.lstsq(X, b, rcond=None)
    chi2 = float(np.sum((b - X @ v) ** 2))
    cov = np.linalg.inv(X.T @ X) * max(1.0, chi2 / max(len(t) - 3, 1))
    return v, cov, chi2


def solve_m3(m12: float, p_out_d: float, k_obs_s: float, inc_deg: float) -> float:
    p_yr = p_out_d / 365.25
    sini = math.sin(math.radians(inc_deg))
    a12_au = (abs(k_obs_s) / 499.00478) / sini
    rhs = (a12_au ** 3) / (p_yr ** 2)
    lo, hi = 0.01, 100.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if mid ** 3 - rhs * (m12 + mid) ** 2 < 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def design_orbit(t: np.ndarray, z: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(t)), (t - 2500.0) / 365.25, z])


def design_drift(t: np.ndarray) -> np.ndarray:
    tau = (t - 2500.0) / 365.25
    return np.column_stack([np.ones(len(t)), tau, tau ** 2])


def validate_all_metrics(
    summary: dict,
    kp: float,
    ks: float,
    ekp: float,
    eks: float,
    A_obs: float,
    A_err: float,
    ratio: float,
    dchi2: float,
    z_diff: float,
    m3_est: float,
    f3_est: float,
    blind_checks: list[dict],
    prior: dict,
) -> None:
    # 1. Core Gaia & binary parameters
    assert summary["tic"] == 134813099
    assert summary["gaia_dr4_id"] == "6151196331055251712"
    assert abs(summary["p_in_d"] - 2.929411) < 1e-5
    assert abs(summary["p_out_d"] - 1526.5397) < 1e-2
    assert abs(summary["e_out"] - 0.044918) < 1e-4

    # 2. Independent recount amplitude, sign, ratio, Delta chi2, mass & light fraction
    assert (kp * ks) > 0, f"Sign mismatch: kp={kp}, ks={ks}"
    assert kp * -1 > 0, f"Unexpected sign: kp={kp}"
    assert abs(kp - summary["K_primary_s"]) < 0.05
    assert abs(ks - summary["K_secondary_s"]) < 0.05
    assert abs(A_obs - summary["A_obs_s"]) < 0.05
    assert abs(A_err - summary["A_err_s"]) < 0.05
    assert abs(ratio - summary["ratio"]) < 0.002
    assert ratio > 1.25, f"Not luminous-attenuated: ratio={ratio}"
    assert abs(dchi2 - summary["delta_chi2_vs_drift"]) < 0.1
    assert dchi2 > 100.0
    assert abs(z_diff - summary["dark_z_tension"]) < 0.05
    assert z_diff > 3.5
    assert abs(m3_est - summary["m3_est_Msun"]) < 0.02
    assert abs(f3_est - summary["f3_light_frac"]) < 0.01

    # 3. Gaia scan-angle sig35 status
    assert abs(summary["astro_scanangle_sig35"] - 3.706) < 0.01

    # 4. Blind witness recomputed scores & SHA-256 locks
    assert len(blind_checks) == 2
    for bc in blind_checks:
        assert bc["sha_ok"] is True, f"SHA mismatch on sector {bc['sector']}"
        assert bc["passed_3sigma"] is True, f"Blind 3-sigma failed on sector {bc['sector']}"
        assert bc["orbit_wins"] is True, f"Orbit did not win on sector {bc['sector']}"
        assert abs(bc["z_P"]) <= 3.0 and abs(bc["z_S"]) <= 3.0
        assert abs(bc["z_P"] - bc["expected_z_P"]) < 0.02
        assert abs(bc["z_S"] - bc["expected_z_S"]) < 0.02
        assert abs(bc["dchi2"] - bc["expected_dchi2"]) < 0.2
        assert bc["centroid_arcsec"] < 5.0

    # 5. Prior art & ADS full-text audit
    assert prior["positive_controls"]["nasa_ads_full_5952403_hits"] >= 10
    assert all(v == 0 for v in prior["nasa_ads_fulltext_queries"].values())


def run_negative_mutation_checks(
    summary: dict,
    kp: float,
    ks: float,
    ekp: float,
    eks: float,
    A_obs: float,
    A_err: float,
    ratio: float,
    dchi2: float,
    z_diff: float,
    m3_est: float,
    f3_est: float,
    blind_checks: list[dict],
    prior: dict,
) -> None:
    mutations = [
        ("opposite_sign_secondary", lambda: validate_all_metrics(
            summary, kp, -ks, ekp, eks, A_obs, A_err, ratio, dchi2, z_diff, m3_est, f3_est, blind_checks, prior
        )),
        ("dark_companion_ratio_1", lambda: validate_all_metrics(
            summary, kp, ks, ekp, eks, summary["K_dark_s"], A_err, 1.00, dchi2, 0.0, m3_est, 0.0, blind_checks, prior
        )),
        ("corrupted_witness_sha", lambda: validate_all_metrics(
            summary, kp, ks, ekp, eks, A_obs, A_err, ratio, dchi2, z_diff, m3_est, f3_est,
            [{**blind_checks[0], "sha_ok": False}] + blind_checks[1:], prior
        )),
        ("failed_blind_z_score", lambda: validate_all_metrics(
            summary, kp, ks, ekp, eks, A_obs, A_err, ratio, dchi2, z_diff, m3_est, f3_est,
            [{**blind_checks[0], "z_P": 5.5, "passed_3sigma": False}] + blind_checks[1:], prior
        )),
    ]
    for name, fn in mutations:
        failed = False
        try:
            fn()
        except AssertionError:
            failed = True
        assert failed, f"Negative-mutation check did not fail for {name}!"


def main() -> None:
    summary = json.loads((DATA / "recount_summary.json").read_text(encoding="utf-8"))
    prior = json.loads((DATA / "prior_art_audit.json").read_text(encoding="utf-8"))

    with (DATA / "sector_recount_pairs.csv").open(newline="", encoding="utf-8") as fh:
        pair_rows = list(csv.DictReader(fh))
    assert len(pair_rows) == summary["n_train_sectors"]

    tp = np.array([float(r["p_t_med"]) for r in pair_rows])
    yp = np.array([float(r["p_oc_sec"]) for r in pair_rows])
    sp = np.array([float(r["p_err_sec"]) for r in pair_rows])
    ts = np.array([float(r["s_t_med"]) for r in pair_rows])
    ys = np.array([float(r["s_oc_sec"]) for r in pair_rows])
    ss = np.array([float(r["s_err_sec"]) for r in pair_rows])

    zp = kepler_z(tp, summary["p_out_d"], summary["tp_j20175"], summary["e_out"], summary["omega_deg"])
    zs = kepler_z(ts, summary["p_out_d"], summary["tp_j20175"], summary["e_out"], summary["omega_deg"])

    vp, covp, chip = wls_fit(tp, zp, yp, sp)
    vs, covs, chis = wls_fit(ts, zs, ys, ss)
    _, _, qchip = wls_fit(tp, ((tp - 2500.0) / 365.25) ** 2, yp, sp)
    _, _, qchis = wls_fit(ts, ((ts - 2500.0) / 365.25) ** 2, ys, ss)

    kp, ks = float(vp[2]), float(vs[2])
    ekp, eks = math.sqrt(float(covp[2, 2])), math.sqrt(float(covs[2, 2]))
    A_obs = 0.5 * abs(kp + ks)
    A_err = 0.5 * math.hypot(ekp, eks)
    ratio = A_obs / summary["K_dark_s"]
    dchi2 = (qchip + qchis) - (chip + chis)
    z_diff = abs(A_obs - summary["K_dark_s"]) / math.hypot(A_err, summary["K_dark_err_s"])
    m3_est = solve_m3(summary["m12_Msun"], summary["p_out_d"], A_obs, summary["inc_deg"])
    B_mass = m3_est / (summary["m12_Msun"] + m3_est)
    f3_est = B_mass * (1.0 - 1.0 / ratio)

    # Recompute blind TESSCut witness scores from blind_witness_tesscut.csv & frozen JSON
    with (DATA / "blind_witness_tesscut.csv").open(newline="", encoding="utf-8") as fh:
        wit_rows = list(csv.DictReader(fh))

    blind_checks = []
    for bw in summary["blind_witnesses"]:
        sec = int(bw["sector"])
        lock_path = DATA / bw["filename"]
        sha = hashlib.sha256(lock_path.read_bytes()).hexdigest()
        lock_json = json.loads(lock_path.read_text(encoding="utf-8"))
        sec_rows = [r for r in wit_rows if int(r["sector"]) == sec]
        detail_map = {}
        for k in (0, 1):
            kr = [r for r in sec_rows if int(r["kind"]) == k]
            t_ecl = np.array([float(r["t_lin"]) for r in kr])
            oc_obs = np.array([float(r["oc_sec"]) for r in kr])
            sig_ecl = np.array([float(r["err_sec"]) for r in kr])
            med_oc = float(np.median(oc_obs))
            mad_oc = 1.4826 * float(np.median(np.abs(oc_obs - med_oc)))
            s_sec = max(12.0, 1.2533 * max(float(np.median(sig_ecl)), mad_oc) / math.sqrt(len(oc_obs)))
            t_med = float(np.median(t_ecl))
            z_med = kepler_z(np.array([t_med]), summary["p_out_d"], summary["tp_j20175"], summary["e_out"], summary["omega_deg"])
            u_vec = design_orbit(np.array([t_med]), z_med)[0]
            cov_fit = np.array(lock_json["fit"][k]["cov"])
            err = math.sqrt(s_sec ** 2 + float(u_vec @ cov_fit @ u_vec))
            z_all = kepler_z(t_ecl, summary["p_out_d"], summary["tp_j20175"], summary["e_out"], summary["omega_deg"])
            pred_orb = design_orbit(t_ecl, z_all) @ np.array(lock_json["fit"][k]["v"])
            pred_drf = design_drift(t_ecl) @ np.array(lock_json["quad"][k]["v"])
            z_orb = float(np.median(oc_obs - pred_orb)) / err
            z_drf = float(np.median(oc_obs - pred_drf)) / err
            detail_map[k] = {"z_orb": z_orb, "z_drf": z_drf, "obs_med": med_oc, "n": len(kr)}

        sc3 = bw["score_3x3"]
        exp_p = [d for d in sc3["detail"] if d["k"] == 0][0]["z_orb"]
        exp_s = [d for d in sc3["detail"] if d["k"] == 1][0]["z_orb"]
        dchi2_b = (detail_map[0]["z_drf"] ** 2 - detail_map[0]["z_orb"] ** 2) + (detail_map[1]["z_drf"] ** 2 - detail_map[1]["z_orb"] ** 2)
        blind_checks.append({
            "sector": sec,
            "sha_ok": sha == bw["sha256"],
            "passed_3sigma": abs(detail_map[0]["z_orb"]) <= 3.0 and abs(detail_map[1]["z_orb"]) <= 3.0,
            "orbit_wins": dchi2_b > 0,
            "z_P": detail_map[0]["z_orb"],
            "z_S": detail_map[1]["z_orb"],
            "expected_z_P": exp_p,
            "expected_z_S": exp_s,
            "dchi2": dchi2_b,
            "expected_dchi2": sc3["delta_chi2_over_drift"],
            "centroid_arcsec": bw["centroid"]["diff_vs_ooe_3x3_arcsec"],
        })

    # Assert EVERY reported metric BEFORE printing any summary field
    validate_all_metrics(
        summary, kp, ks, ekp, eks, A_obs, A_err, ratio, dchi2, z_diff, m3_est, f3_est, blind_checks, prior
    )
    run_negative_mutation_checks(
        summary, kp, ks, ekp, eks, A_obs, A_err, ratio, dchi2, z_diff, m3_est, f3_est, blind_checks, prior
    )

    print(f"=== TIC {summary['tic']} (Gaia DR4 {summary['gaia_dr4_id']}) Verified Offline Replay ===")
    print(f"P_in={summary['p_in_d']:.6f} d | Gaia P_out={summary['p_out_d']:.2f} d, e={summary['e_out']:.4f}")
    print(f"K_P={kp:+.1f}+/-{ekp:.1f} s, K_S={ks:+.1f}+/-{eks:.1f} s -> A={A_obs:.1f}+/-{A_err:.1f} s (ratio={ratio:.3f}, dChi2={dchi2:.1f})")
    print(f"Luminous M3~{m3_est:.2f} Msun (~{f3_est*100:.1f}% light, {z_diff:.1f} sigma vs dark K_dark={summary['K_dark_s']:.1f} s)")
    print(f"Gaia astro_scanangle_sig35={summary['astro_scanangle_sig35']:.3f}")
    for bc in blind_checks:
        print(f"Blind TESSCut S{bc['sector']}: z_P={bc['z_P']:+.2f}, z_S={bc['z_S']:+.2f}, dChi2={bc['dchi2']:+.1f}, centroid={bc['centroid_arcsec']:.2f} arcsec")
    print("[PASS] All asserted metrics and 4 negative-mutation checks verified offline.")


if __name__ == "__main__":
    main()
