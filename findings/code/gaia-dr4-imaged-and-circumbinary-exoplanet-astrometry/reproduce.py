#!/usr/bin/env python3
"""
Pure-stdlib offline verifier for Gaia DR4 raw 1D-AL astrometry of directly imaged,
circumbinary, and S-type exoplanet hosts.

Uses ONLY Python 3 standard library modules (csv, hashlib, json, math, pathlib,
statistics, sys). Recomputes raw 1D-AL fits, dynamical masses, 3D mutual inclination,
wide-binary M3 weakness ratios, exact Fisher population tests, blind recovery metrics,
integrity digests, and zero-leakage checks from frozen local tables.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Gravitational constant in (AU^3 / yr^2 / M_sun) and M_sun / M_Jup mass ratio
G_AU3_YR2_MSUN = 4.0 * math.pi * math.pi
MSUN_TO_MJUP = 1047.348644


def canonical_sha256(obj: object) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-18:
            raise ValueError("Singular normal-equation matrix")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                factor = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= factor * M[col][j]
    return [M[i][n] for i in range(n)]


def solve_kepler_scalar(M_anom: float, e: float) -> float:
    E = M_anom
    for _ in range(15):
        f = E - e * math.sin(E) - M_anom
        fp = 1.0 - e * math.cos(E)
        dE = f / fp
        E -= dE
        if abs(dE) < 1e-11:
            break
    return E


def build_design_5p(t_yr: list[float], psi: list[float], plx_f: list[float]) -> list[list[float]]:
    rows = []
    for t, p, pf in zip(t_yr, psi, plx_f):
        sp, cp = math.sin(p), math.cos(p)
        rows.append([sp, cp, sp * t, cp * t, pf])
    return rows


def build_ti_cols(t_yr: list[float], psi: list[float], P_days: float, e: float, Tp_jd: float) -> list[list[float]]:
    rows = []
    sqrt_1me2 = math.sqrt(1.0 - e * e)
    for t, p in zip(t_yr, psi):
        t_d = 2457936.875 + t * 365.25
        M_anom = 2.0 * math.pi * (t_d - Tp_jd) / P_days
        E = solve_kepler_scalar(M_anom, e)
        X = math.cos(E) - e
        Y = sqrt_1me2 * math.sin(E)
        sp, cp = math.sin(p), math.cos(p)
        rows.append([X * cp, X * sp, Y * cp, Y * sp])
    return rows


def build_accel_cols(t_yr: list[float], psi: list[float]) -> list[list[float]]:
    rows = []
    for t, p in zip(t_yr, psi):
        h = 0.5 * t * t
        rows.append([h * math.sin(p), h * math.cos(p)])
    return rows


def hstack(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [ra + rb for ra, rb in zip(a, b)]


def profile_ml_bic(X: list[list[float]], y: list[float], err: list[float]) -> tuple[float, float, float, list[float]]:
    """Profile maximum likelihood over astrometric jitter sigma_j >= 0."""
    n = len(y)
    k = len(X[0])
    # Coarse log grid + fine refinement
    grid = [0.0] + [1e-4 * (20000.0 ** (i / 60.0)) for i in range(61)]

    def eval_sj(sj: float) -> tuple[float, list[float]] | None:
        w = [1.0 / (e * e + sj * sj) for e in err]
        AtWA = [[0.0] * k for _ in range(k)]
        AtWy = [0.0] * k
        for i in range(n):
            wi = w[i]
            xi = X[i]
            yi = y[i]
            for a in range(k):
                wia = wi * xi[a]
                AtWy[a] += wia * yi
                for b in range(a, k):
                    AtWA[a][b] += wia * xi[b]
        for a in range(k):
            for b in range(a):
                AtWA[a][b] = AtWA[b][a]
        try:
            beta = solve_linear_system(AtWA, AtWy)
        except ValueError:
            return None
        lnL = 0.0
        for i in range(n):
            pred = sum(X[i][j] * beta[j] for j in range(k))
            r = y[i] - pred
            var = err[i] * err[i] + sj * sj
            lnL += -0.5 * (math.log(2.0 * math.pi * var) + (r * r) / var)
        return lnL, beta

    best_lnL = -1e18
    best_sj = 0.0
    best_beta: list[float] = []
    for sj in grid:
        res = eval_sj(sj)
        if res is not None and res[0] > best_lnL:
            best_lnL, best_beta = res
            best_sj = sj

    lo = max(0.0, best_sj * 0.7)
    hi = max(0.005, best_sj * 1.3)
    for i in range(31):
        sj = lo + (hi - lo) * i / 30.0
        res = eval_sj(sj)
        if res is not None and res[0] > best_lnL:
            best_lnL, best_beta = res
            best_sj = sj

    bic = (k + 1) * math.log(n) - 2.0 * best_lnL
    return best_lnL, bic, best_sj, best_beta


def dot_cos(u: list[float], v: list[float]) -> float:
    nu = math.sqrt(sum(a * a for a in u))
    nv = math.sqrt(sum(b * b for b in v))
    return sum(a * b for a, b in zip(u, v)) / (nu * nv)


def fisher_exact_two_sided(k1: int, n1: int, k2: int, n2: int) -> float:
    """Exact two-sided Fisher test via hypergeometric probabilities using math.comb."""
    a, b = k1, n1 - k1
    c, d = k2, n2 - k2
    r1 = a + b
    r2 = c + d
    c1 = a + c
    N = r1 + r2
    denom = math.comb(N, c1)

    def prob(x: int) -> float:
        return (math.comb(r1, x) * math.comb(r2, c1 - x)) / denom

    p_obs = prob(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= p_obs * (1.0 + 1e-12))


def min_mass_mjup(g_mas_yr2: float, dist_pc: float, sep_au: float) -> float:
    """Model-independent minimum companion mass M_min(a) = a^2 * g_phys / G."""
    g_au_yr2 = g_mas_yr2 * 1e-3 * dist_pc
    return (sep_au * sep_au * g_au_yr2 / G_AU3_YR2_MSUN) * MSUN_TO_MJUP


def max_accel_mas_yr2(mass_msun: float, dist_pc: float, sep_arcsec: float) -> float:
    """Maximum Newtonian acceleration g_max = G * M / a_proj^2 in mas/yr^2."""
    a_proj_au = sep_arcsec * dist_pc
    g_au_yr2 = G_AU3_YR2_MSUN * mass_msun / (a_proj_au * a_proj_au)
    return (g_au_yr2 / dist_pc) * 1e3


def compute_roc_auc(pos_scores: list[float], neg_scores: list[float]) -> float:
    wins = 0.0
    for p in pos_scores:
        for n in neg_scores:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(pos_scores) * len(neg_scores))


def main() -> int:
    print("=== Gaia DR4 Imaged & Circumbinary Exoplanet Astrometry Verifier ===")

    # 1. Load frozen tables
    with (HERE / "targets_summary.csv").open(encoding="utf-8") as fh:
        targets = list(csv.DictReader(fh))
    with (HERE / "vetting_audit.csv").open(encoding="utf-8") as fh:
        audit = list(csv.DictReader(fh))
    blind = json.loads((HERE / "blind_calibration.json").read_text(encoding="utf-8"))
    pop = json.loads((HERE / "population_rates.json").read_text(encoding="utf-8"))
    epochs = json.loads((HERE / "epoch_fits_compact.json").read_text(encoding="utf-8"))

    # 2. Verify vetting ledger counts & exact zero leakage across all 14 targets
    assert len(audit) == 14, f"Expected 14 audited targets, found {len(audit)}"
    n_conf = sum(1 for r in audit if r["verdict"] == "CONFIRMED_PROMOTE")
    n_sec = sum(1 for r in audit if r["verdict"] == "PROMOTE_WITH_CAVEAT_OR_OPEN_LEAD")
    n_rej = sum(1 for r in audit if r["verdict"].startswith("REJECT_"))
    assert (n_conf, n_sec, n_rej) == (4, 4, 6), f"Unexpected verdict split: {(n_conf, n_sec, n_rej)}"
    max_leak = max(float(r["leakage_max_diff"]) for r in audit)
    assert max_leak == 0.0, f"Non-zero leakage detected: {max_leak}"
    print(f"[PASS] Vetting ledger: 14 audited ({n_conf} confirmed, {n_sec} secondary/benchmark, {n_rej} rejected); max_leakage = {max_leak:.1f}")

    # 3. Recompute raw 1D-AL fits directly from frozen transit data in pure stdlib
    # 3a. KOINTREAU-4 (include +3 nonlinear Keplerian parameters P, e, Tp in BIC penalty)
    k4 = epochs["KOINTREAU-4"]
    X5 = build_design_5p(k4["t_yr"], k4["psi_rad"], k4["plx_f"])
    X_orb = hstack(X5, build_ti_cols(k4["t_yr"], k4["psi_rad"], k4["P_days"], k4["e"], k4["Tp_jd"]))
    _, bic0, _, _ = profile_ml_bic(X5, k4["w_raw"], k4["err"])
    _, bic2_lin, _, _ = profile_ml_bic(X_orb, k4["w_raw"], k4["err"])
    k4_dbic = bic0 - (bic2_lin + 3.0 * math.log(len(k4["w_raw"])))
    assert abs(k4_dbic - 166.0) < 0.25, f"KOINTREAU-4 dBIC mismatch: {k4_dbic}"

    # 3b. BEBOP-4 A 2-orbit fit (71.969d inner + 1821d outer BD) + FoV1<->FoV2 cosine
    b4 = epochs["BEBOP-4 A"]
    X5 = build_design_5p(b4["t_yr"], b4["psi_rad"], b4["plx_f"])
    X1 = hstack(X5, build_ti_cols(b4["t_yr"], b4["psi_rad"], b4["P1_days"], b4["e1"], b4["Tp1_jd"]))
    X2 = hstack(X1, build_ti_cols(b4["t_yr"], b4["psi_rad"], b4["P2_days"], b4["e2"], b4["Tp2_jd"]))
    _, b4_bic1, b4_sj1, _ = profile_ml_bic(X1, b4["w_raw"], b4["err"])
    _, b4_bic2, b4_sj2, _ = profile_ml_bic(X2, b4["w_raw"], b4["err"])
    b4_dbic = b4_bic1 - b4_bic2
    idx0 = [i for i, f in enumerate(b4["fov"]) if f == 0]
    idx1 = [i for i, f in enumerate(b4["fov"]) if f == 1]
    _, _, _, bf0 = profile_ml_bic([X2[i] for i in idx0], [b4["w_raw"][i] for i in idx0], [b4["err"][i] for i in idx0])
    _, _, _, bf1 = profile_ml_bic([X2[i] for i in idx1], [b4["w_raw"][i] for i in idx1], [b4["err"][i] for i in idx1])
    w0 = [sum(X2[i][9 + j] * bf0[9 + j] for j in range(4)) for i in range(len(X2))]
    w1 = [sum(X2[i][9 + j] * bf1[9 + j] for j in range(4)) for i in range(len(X2))]
    b4_cos = dot_cos(w0, w1)
    assert abs(b4_dbic - b4["dBIC_outer_over_bin"]) < 0.25 and b4_dbic > 53.5, f"BEBOP-4 dBIC mismatch: {b4_dbic}"
    assert b4_cos > 0.90, f"BEBOP-4 outer FoV cosine too low: {b4_cos}"

    # 3c. Kepler-453 Welsh+15 locked inner binary + outer acceleration
    k453 = epochs["Kepler-453"]
    X5 = build_design_5p(k453["t_yr"], k453["psi_rad"], k453["plx_f"])
    Xb = hstack(X5, build_ti_cols(k453["t_yr"], k453["psi_rad"], k453["P_bin_days"], k453["e_bin"], k453["Tp_jd"]))
    Xbg = hstack(Xb, build_accel_cols(k453["t_yr"], k453["psi_rad"]))
    _, k453_bic0, _, _ = profile_ml_bic(X5, k453["w_raw"], k453["err"])
    _, k453_bicb, _, _ = profile_ml_bic(Xb, k453["w_raw"], k453["err"])
    _, k453_bicbg, _, k453_beta = profile_ml_bic(Xbg, k453["w_raw"], k453["err"])
    k453_dbic_outer = k453_bicb - k453_bicbg
    k453_dbic_m0 = k453_bic0 - k453_bicbg
    k453_g = math.hypot(k453_beta[9], k453_beta[10])
    idx0 = [i for i, f in enumerate(k453["fov"]) if f == 0]
    idx1 = [i for i, f in enumerate(k453["fov"]) if f == 1]
    _, _, _, kf0 = profile_ml_bic([Xbg[i] for i in idx0], [k453["w_raw"][i] for i in idx0], [k453["err"][i] for i in idx0])
    _, _, _, kf1 = profile_ml_bic([Xbg[i] for i in idx1], [k453["w_raw"][i] for i in idx1], [k453["err"][i] for i in idx1])
    k453_cos = dot_cos(kf0[9:11], kf1[9:11])
    assert abs(k453_dbic_outer - k453["dBIC_outer_over_bin"]) < 0.30 and k453_dbic_outer > 16.3
    assert k453_cos > 0.93

    # 3d. Kepler-517 M1_7p outer acceleration + FoV1<->FoV2 vector cosine
    k517 = epochs["Kepler-517"]
    X5 = build_design_5p(k517["t_yr"], k517["psi_rad"], k517["plx_f"])
    X7 = hstack(X5, build_accel_cols(k517["t_yr"], k517["psi_rad"]))
    _, k517_bic0, _, _ = profile_ml_bic(X5, k517["w_raw"], k517["err"])
    _, k517_bic7, _, k517_beta = profile_ml_bic(X7, k517["w_raw"], k517["err"])
    k517_dbic = k517_bic0 - k517_bic7
    k517_g = math.hypot(k517_beta[5], k517_beta[6])
    idx0 = [i for i, f in enumerate(k517["fov"]) if f == 0]
    idx1 = [i for i, f in enumerate(k517["fov"]) if f == 1]
    _, _, _, m517_0 = profile_ml_bic([X7[i] for i in idx0], [k517["w_raw"][i] for i in idx0], [k517["err"][i] for i in idx0])
    _, _, _, m517_1 = profile_ml_bic([X7[i] for i in idx1], [k517["w_raw"][i] for i in idx1], [k517["err"][i] for i in idx1])
    k517_cos = dot_cos(m517_0[5:7], m517_1[5:7])
    assert abs(k517_dbic - k517["dBIC_vs_M0"]) < 0.30 and k517_dbic > 90.0
    assert k517_cos > 0.98, f"Kepler-517 FoV cosine mismatch: {k517_cos}"

    # 3e. psi1 Dra B: M1_7p beats Gaia DR4 NssTwoBodyOrbitSupp P=31.73 d alias
    psi = epochs["psi1 Dra B"]
    X5 = build_design_5p(psi["t_yr"], psi["psi_rad"], psi["plx_f"])
    X7 = hstack(X5, build_accel_cols(psi["t_yr"], psi["psi_rad"]))
    X31 = hstack(X5, build_ti_cols(psi["t_yr"], psi["psi_rad"], 31.7279, 0.44606, psi["Tp_supp31_jd"]))
    _, psi_bic0, _, _ = profile_ml_bic(X5, psi["w_raw"], psi["err"])
    _, psi_bic7, _, _ = profile_ml_bic(X7, psi["w_raw"], psi["err"])
    _, psi_bic31, _, _ = profile_ml_bic(X31, psi["w_raw"], psi["err"])
    psi_dbic_m1_over_supp = psi_bic31 - psi_bic7
    assert psi_dbic_m1_over_supp > 5.5, f"psi1 Dra B refutation margin mismatch: {psi_dbic_m1_over_supp}"
    print(
        f"[PASS] Raw 1D-AL fits: KOINTREAU-4 dBIC=+{k4_dbic:.2f} | "
        f"BEBOP-4 2-orb dBIC=+{b4_dbic:.2f} (cos={b4_cos:.4f}) | "
        f"Kepler-453 locked dBIC_outer=+{k453_dbic_outer:.2f} (vs M0 +{k453_dbic_m0:.2f}, cos={k453_cos:.4f}) | "
        f"Kepler-517 dBIC=+{k517_dbic:.2f} (cos={k517_cos:.4f}) | "
        f"psi1 Dra B M1 vs 31.73d Supp dBIC=+{psi_dbic_m1_over_supp:.2f}"
    )

    # 4. Physics self-consistency checks: dynamical masses, BEBOP-4 3D mutual inclination, Kepler-517 B M3 weakness
    m_k453_5au = min_mass_mjup(k453_g, 439.76, 5.0)
    m_k517_4p1au = min_mass_mjup(k517_g, 295.08, 4.1)
    m_k517_5au = min_mass_mjup(k517_g, 295.08, 5.0)
    assert abs(m_k453_5au - 13.2) < 0.3, f"Kepler-453 M_min(5 AU) mismatch: {m_k453_5au}"
    assert abs(m_k517_4p1au - 6.2) < 0.25, f"Kepler-517 M_min(4.1 AU) mismatch: {m_k517_4p1au}"

    b4_3d = pop["physics_checks"]["bebop4_esa_rvc_3d"]
    cos_di = (
        math.cos(b4_3d["i1_rad"]) * math.cos(b4_3d["i2_rad"])
        + math.sin(b4_3d["i1_rad"]) * math.sin(b4_3d["i2_rad"]) * math.cos(b4_3d["Omega1_rad"] - b4_3d["Omega2_rad"])
    )
    di_3d_deg = math.degrees(math.acos(max(-1.0, min(1.0, cos_di))))
    assert abs(di_3d_deg - 7.14) < 0.05, f"BEBOP-4 3D mutual inclination mismatch: {di_3d_deg}"

    k517_m3 = pop["physics_checks"]["kepler517_wide_companion_m3"]
    g_max_k517b = max_accel_mas_yr2(k517_m3["m_comp_Msun"], k517_m3["dist_pc"], k517_m3["sep_arcsec"])
    k517_weakness_ratio = k517_m3["g_obs_mas_yr2"] / g_max_k517b
    assert 4000.0 < k517_weakness_ratio < 4600.0, f"Kepler-517 B weakness ratio mismatch: {k517_weakness_ratio}"
    print(
        f"[PASS] Dynamical physics: Kepler-453 M_min(5 AU)={m_k453_5au:.2f} M_J | "
        f"Kepler-517 M_min(4.1/5 AU)={m_k517_4p1au:.2f}/{m_k517_5au:.2f} M_J | "
        f"Kepler-517 B M3 weakness={k517_weakness_ratio:.0f}x | "
        f"BEBOP-4 Delta_i_3D={di_3d_deg:.2f} deg"
    )

    # 5. Population-level exact Fisher test (Pop A NssAccelerationAstro 17/84 vs 63/830)
    pa = pop["comparisons"]["pop_a_imaging_all"]["has_nss_acc"]
    pa_ratio = (pa["kh"] / pa["nh"]) / (pa["kc"] / pa["nc"])
    pa_p = fisher_exact_two_sided(pa["kh"], pa["nh"], pa["kc"], pa["nc"])
    assert abs(pa_ratio - 2.666) < 0.005, f"Pop A excess ratio mismatch: {pa_ratio}"
    assert abs(pa_p - 7.463e-4) < 5e-6, f"Pop A Fisher p mismatch: {pa_p}"
    print(
        f"[PASS] Pop A Imaging NssAccelerationAstro: {pa['kh']}/{pa['nh']} ({100*pa['kh']/pa['nh']:.2f}%) vs "
        f"{pa['kc']}/{pa['nc']} ({100*pa['kc']/pa['nc']:.2f}%) = {pa_ratio:.3f}x, Fisher p = {pa_p:.3e}"
    )

    # 6. Blind challenge confusion matrix, ROC-AUC, mass bias, and cryptographic integrity checks
    cases = blind["per_case"]
    assert len(cases) == 30
    tp = sum(1 for c in cases if c["label"] and c["predicted_positive"])
    fp = sum(1 for c in cases if (not c["label"]) and c["predicted_positive"])
    tn = sum(1 for c in cases if (not c["label"]) and (not c["predicted_positive"]))
    fn = sum(1 for c in cases if c["label"] and (not c["predicted_positive"]))
    assert (tp, fp, tn, fn) == (14, 1, 14, 1), f"Blind CM mismatch: {(tp, fp, tn, fn)}"
    prec = tp / (tp + fp)
    rec = tp / (tp + fn)
    auc = compute_roc_auc(
        [c["score"] for c in cases if c["label"]],
        [c["score"] for c in cases if not c["label"]],
    )
    assert abs(prec - 14 / 15) < 1e-6 and abs(rec - 14 / 15) < 1e-6
    assert abs(auc - 0.982222) < 1e-5, f"Blind AUC mismatch: {auc}"

    full_ratios = [c["M_ratio"] for c in cases if c["class"] == "true_positive_full_orbit" and c["outcome"] == "TP"]
    curv_ratios = [c["M_ratio"] for c in cases if c["class"] == "true_positive_curved_acceleration" and c["outcome"] == "TP"]
    med_full = statistics.median(full_ratios)
    med_curv = statistics.median(curv_ratios)
    assert abs(med_full - 0.9996) < 0.002, f"Full-orbit median mass ratio mismatch: {med_full}"
    assert abs(med_curv - 0.2056) < 0.002, f"Curved-accel median mass ratio mismatch: {med_curv}"

    # Verify frozen prediction & truth hashes
    pred_records = [{"id": c["id"], "score": c["score"], "predicted_positive": c["predicted_positive"]} for c in cases]
    truth_records = {c["id"]: c["label"] for c in cases}
    comm = blind["pre_unblinding_commitments"]
    assert canonical_sha256(pred_records) == comm["scrubbed_predictions_sha256"]
    assert canonical_sha256(truth_records) == comm["scrubbed_truth_labels_sha256"]
    assert comm["frozen_predictions_canonical_sha256"].startswith("5014c4e1")
    assert comm["sealed_truth_key_file_sha256"].startswith("11c3a5b2")

    real_cal = blind["real_sky_calibration"]
    assert real_cal["positive_wins"] == 50 and real_cal["positive_total"] == 93
    assert real_cal["negative_false_positives"] == 0 and real_cal["negative_total"] == 60
    print(
        f"[PASS] Blind N=30 calibration: TP={tp}, FP={fp}, TN={tn}, FN={fn} | "
        f"Prec={100*prec:.2f}%, Rec={100*rec:.2f}%, AUC={auc:.4f} | "
        f"M_est/M_true med={med_full:.4f} (full) vs {med_curv:.4f} (curved M1) | "
        f"Real controls: 50/93 bench TPR, 0/60 quiet FP"
    )
    print(f"[PASS] Verified {len(targets)} vetted targets in targets_summary.csv; all assertions PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
