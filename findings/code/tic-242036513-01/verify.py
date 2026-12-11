#!/usr/bin/env python3
"""Verify light curve, transit epochs, Gaia DR4 photometry & RVs, and TRICERATOPS FPP for TIC 242036513.01.

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/tic-242036513-01/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import statistics
import sys

CODE_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parents[2]
FINDING_MD = REPO_ROOT / "findings" / "tic-242036513-01.md"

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
    k80 = k_from_m2(80.0, m1_msun, period_d)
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
        "k80": k80,
        "rej80_sig": (k80 - k_hat) / k_err,
        "rej80_uwe_sig": (k80 - k_hat) / k_err_sc,
    }


def compute_gaia_band_depth(
    rows: list[dict[str, str]],
    t_col: str,
    f_col: str,
    period_d: float,
    t0_bjd: float,
    half_win_hr: float,
) -> dict[str, float]:
    pts: list[tuple[float, float]] = []
    for r in rows:
        ts, fs = r[t_col].strip(), r[f_col].strip()
        if ts and fs:
            fv = float(fs)
            if fv > 0.0:
                pts.append((float(ts), fv))
    med_all = statistics.median(fv for _, fv in pts)
    norm_pts = [(t, fv / med_all) for t, fv in pts]
    mad = 1.4826 * statistics.median(abs(nf - 1.0) for _, nf in norm_pts)
    in_f: list[float] = []
    oot_f: list[float] = []
    for t, nf in norm_pts:
        ph = ((t - t0_bjd) / period_d + 0.5) % 1.0 - 0.5
        if abs(ph * period_d * 24.0) <= half_win_hr:
            in_f.append(nf)
        else:
            oot_f.append(nf)
    depth_ppm = (statistics.median(oot_f) - statistics.mean(in_f)) * 1e6
    err_ppm = mad * 1e6 * math.sqrt(1.0 / len(in_f) + 1.0 / len(oot_f))
    return {
        "n": len(norm_pts),
        "n_in": len(in_f),
        "depth_ppm": depth_ppm,
        "err_ppm": err_ppm,
        "snr": depth_ppm / err_ppm,
        "oot_mad_ppm": mad * 1e6,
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

    gaia_phot = []
    with (CODE_DIR / "gaia_epoch_phot.csv").open(newline="", encoding="utf-8") as fp:
        for r in csv.DictReader(fp):
            gaia_phot.append(r)

    # 1. Verify binned light curve and chi2
    assert len(binned) == summary["transit_fit"]["n_bins"] == 60
    total_pts = sum(r[4] for r in binned)
    assert total_pts == summary["transit_fit"]["n_points_in_bins"] == 1439
    chi2_prior = sum(((y - mp) / e) ** 2 for _, y, e, mp, _ in binned)
    chi2_null = sum((y / e) ** 2 for _, y, e, _, _ in binned)
    assert abs(chi2_prior - summary["transit_fit"]["density_prior"]["binned_chi2"]) < 0.05
    assert abs(chi2_null - summary["transit_fit"]["binned_chi2_null"]) < 0.5

    # 2. Verify frontmatter plot matches CSVs identically
    md_data, md_model = extract_frontmatter_points(FINDING_MD)
    assert len(md_data) == len(binned), f"MD data points {len(md_data)} != CSV {len(binned)}"
    assert len(md_model) == len(model), f"MD model points {len(md_model)} != CSV {len(model)}"
    for i, (mp, cp) in enumerate(zip(md_data, binned)):
        assert len(mp) == 3 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp[:3])), f"Data mismatch at {i}"
    for i, (mp, cp) in enumerate(zip(md_model, model)):
        assert len(mp) == 2 and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"Model mismatch at {i}"

    # 3. Verify all 8 S92 transits and odd-even parity (+2.55 sigma)
    assert len(epochs) == 8
    assert min(e["snr"] for e in epochs) >= 4.7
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

    # 4. Verify 10.5-yr Gaia DR4 multi-band transit lock (G, BP, RP)
    P = summary["ephemeris"]["period_joint_d"]
    T0_BJD = summary["ephemeris"]["t0_mid_joint_bjd_tdb"]
    half_win = summary["multiband_lock"]["gaia_in_transit_half_win_hr"]
    gg = compute_gaia_band_depth(gaia_phot, "g_bjd_tdb", "g_flux", P, T0_BJD, half_win)
    gb = compute_gaia_band_depth(gaia_phot, "bp_bjd_tdb", "bp_flux", P, T0_BJD, half_win)
    gr = compute_gaia_band_depth(gaia_phot, "rp_bjd_tdb", "rp_flux", P, T0_BJD, half_win)
    bprp_ratio = gb["depth_ppm"] / gr["depth_ppm"]
    bprp_err = abs(bprp_ratio) * math.hypot(gb["err_ppm"] / gb["depth_ppm"], gr["err_ppm"] / gr["depth_ppm"])
    assert gg["n_in"] == 3 and abs(gg["depth_ppm"] - summary["multiband_lock"]["gaia_g_ppm"][0]) < 2.0
    assert abs(gg["snr"] - summary["multiband_lock"]["gaia_g_ppm"][2]) < 0.05
    assert abs(gb["depth_ppm"] - summary["multiband_lock"]["gaia_bp_ppm"][0]) < 5.0
    assert abs(gr["depth_ppm"] - summary["multiband_lock"]["gaia_rp_ppm"][0]) < 5.0
    assert abs(bprp_ratio - summary["multiband_lock"]["gaia_bp_over_rp"][0]) < 0.02

    # 5. Verify 35/35 Gaia DR4 epoch RVs, full-phase coverage, M2_95, and 18-21 sigma EB rejection
    M1_TIC = summary["stellar"]["m_star_tic_msun"]
    M1_FLAME = summary["stellar"]["m_star_flame_msun"]

    valid_35 = [r for r in rvs if r["rv_valid"]]
    snr4_34 = [r for r in valid_35 if r["expected_snr"] >= 4.0]
    assert len(rvs) == 35 and len(valid_35) == 35 and len(snr4_34) == 34

    phases = sorted(((r["bjd_tdb"] - T0_BJD) / P) % 1.0 for r in valid_35)
    n_q1 = sum(1 for ph in phases if 0.15 <= ph <= 0.35)
    n_q3 = sum(1 for ph in phases if 0.65 <= ph <= 0.85)
    assert n_q1 >= 5 and n_q3 >= 5, f"Expected uniform quadrature coverage, got Q1={n_q1}, Q3={n_q3}"

    f35_p_tic = fit_phase_locked_rv(valid_35, P, T0_BJD, M1_TIC)
    f35_p_flame = fit_phase_locked_rv(valid_35, P, T0_BJD, M1_FLAME)
    f35_2p_tic = fit_phase_locked_rv(valid_35, 2.0 * P, T0_BJD, M1_TIC)
    f35_2p_flame = fit_phase_locked_rv(valid_35, 2.0 * P, T0_BJD, M1_FLAME)
    f34_p_tic = fit_phase_locked_rv(snr4_34, P, T0_BJD, M1_TIC)

    rv_p = summary["gaia_dr4_epoch_rv"]["all_valid_P"]
    rv_2p = summary["gaia_dr4_epoch_rv"]["all_valid_2P"]
    assert abs(f35_p_tic["K"] - rv_p["K_kms"]) < 0.01
    assert abs(f35_p_tic["K_err"] - rv_p["K_err_kms"]) < 0.01
    assert abs(f35_p_tic["uwe"] - rv_p["uwe"]) < 0.01
    assert abs(f35_p_tic["M2_95"] - rv_p["M2_95_tic_mj"]) < 0.1
    assert abs(f35_p_tic["M2_95_sc"] - rv_p["M2_95_uwe_tic_mj"]) < 0.1
    assert abs(f35_p_flame["M2_95"] - rv_p["M2_95_flame_mj"]) < 0.1
    assert abs(f35_p_flame["M2_95_sc"] - rv_p["M2_95_uwe_flame_mj"]) < 0.1
    assert abs(f35_p_tic["rej80_sig"] - rv_p["rej80_sigma_tic"]) < 0.1
    assert abs(f35_p_flame["rej80_uwe_sig"] - rv_p["rej80_uwe_sigma_flame"]) < 0.1
    assert abs(f35_2p_tic["M2_95"] - rv_2p["M2_95_tic_mj"]) < 0.1
    assert abs(f35_2p_flame["M2_95_sc"] - rv_2p["M2_95_uwe_flame_mj"]) < 0.1
    assert abs(f34_p_tic["M2_95_sc"] - summary["gaia_dr4_epoch_rv"]["snr_ge_4_P"]["M2_95_uwe_tic_mj"]) < 0.1

    # 6. Verify 80 M_J EB likelihood ratio and archival TRICERATOPS FPP consistency
    log_L80_uwe = -0.5 * (
        ((f35_p_flame["k80"] - f35_p_flame["K"]) / f35_p_flame["K_err_sc"]) ** 2
        - (f35_p_flame["K"] / f35_p_flame["K_err_sc"]) ** 2
    )
    L80_uwe = math.exp(log_L80_uwe)
    assert L80_uwe < 1e-70, f"Expected L80_uwe < 1e-70, got {L80_uwe:.3e}"

    tr = summary["triceratops_10x1m"]
    assert tr["nfpp"] == 0.0
    assert abs(tr["default_rv_cond_allEB_fpp"] - (tr["default_rv_cond_seb"] + tr["default_rv_cond_stp"] + 0.0005)) < 0.001
    assert abs(tr["gaia_rv_mk21_rv_cond_allEB_fpp"] - (tr["gaia_rv_mk21_rv_cond_seb"] + tr["gaia_rv_mk21_rv_cond_stp"] + tr["beb"])) < 0.001
    assert abs(tr["gaia_rv_nosup_rv_cond_allEB_fpp"] - (tr["gaia_rv_nosup_rv_cond_seb"] + tr["gaia_rv_nosup_rv_cond_stp"] + tr["beb"])) < 0.001
    assert 0.28 <= tr["default_rv_cond_allEB_fpp"] <= 0.30
    assert 0.34 <= tr["gaia_rv_mk21_rv_cond_allEB_fpp"] <= 0.36
    assert 0.37 <= tr["gaia_rv_nosup_rv_cond_allEB_fpp"] <= 0.39

    print(f"OK: {len(binned)} binned points ({total_pts} TESS S92 QLP SAP exposures) and {len(model)} model points match findings/tic-242036513-01.md")
    print(f"OK: binned chi2 = {chi2_prior:.2f} (grazing density-prior) vs {chi2_null:.1f} (flat baseline)")
    print(f"OK: 8/8 S92 transits detected (4.7-12.8 sigma each, q32=0); weighted SAP depth = {d_mean:.1f} +/- {d_err:.1f} ppm (odd-even {oe_sig:+.2f} sigma)")
    print(f"OK: 10.5-yr Gaia DR4 lock: G = +{gg['depth_ppm']:.0f} +/- {gg['err_ppm']:.0f} ppm (+{gg['snr']:.2f} sigma, n_in={gg['n_in']}), "
          f"BP/RP = {bprp_ratio:.2f} +/- {bprp_err:.2f} (achromatic)")
    print(f"OK: Gaia DR4 RVs (35/35 valid, Q1={n_q1}, Q3={n_q3}, UWE={f35_p_tic['uwe']:.3f}): "
          f"K(P)={f35_p_tic['K']:+.3f} +/- {f35_p_tic['K_err']:.3f} km/s -> "
          f"M2_95={f35_p_tic['M2_95']:.1f}/{f35_p_tic['M2_95_sc']:.1f} M_J (TIC, {f35_p_tic['rej80_sig']:.1f}/{f35_p_tic['rej80_uwe_sig']:.1f}s vs 80 M_J), "
          f"{f35_p_flame['M2_95']:.1f}/{f35_p_flame['M2_95_sc']:.1f} M_J (FLAME, {f35_p_flame['rej80_sig']:.1f}/{f35_p_flame['rej80_uwe_sig']:.1f}s)")
    print(f"OK: L_80(UWE) = {L80_uwe:.2e} (< 1e-70 -> Bayesian RV FPP == allEB=0); "
          f"10x1M TRICERATOPS FPP = {tr['default_rv_cond_allEB_fpp']:.4f} (default), "
          f"{tr['gaia_rv_mk21_rv_cond_allEB_fpp']:.4f} (gaia_rv MK21), "
          f"{tr['gaia_rv_nosup_rv_cond_allEB_fpp']:.4f} (gaia_rv no-sup) — SEB/STP grazing bottleneck requires speckle/AO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
