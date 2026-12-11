#!/usr/bin/env python3
"""Verify the multi-instrument confirmation of HIP 64443 b (Gaia-ASOI-00130).

Uses only the Python standard library and requires no external downloads.
Run from the Skydex repository root:
    python3 findings/code/hip-64443-b/verify.py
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
FINDING_MD = REPO_ROOT / "findings" / "hip-64443-b.md"

MJUP_IN_MSUN = 1.0 / 1047.5655


def solve_kepler(m_rad: float, ecc: float) -> float:
    m_wrap = (m_rad + math.pi) % (2.0 * math.pi) - math.pi
    e_anom = m_wrap + ecc * math.sin(m_wrap) + 0.5 * (ecc * ecc) * math.sin(2.0 * m_wrap)
    for _ in range(25):
        de = (e_anom - ecc * math.sin(e_anom) - m_wrap) / (1.0 - ecc * math.cos(e_anom))
        e_anom -= de
        if abs(de) < 1e-13:
            break
    return e_anom


def rv_kepler(t_rel: float, period_d: float, tp_rel: float, ecc: float, om_rad: float, k_ms: float) -> float:
    m_rad = 2.0 * math.pi * (t_rel - tp_rel) / period_d
    e_anom = solve_kepler(m_rad, ecc)
    nu = 2.0 * math.atan2(
        math.sqrt(1.0 + ecc) * math.sin(0.5 * e_anom),
        math.sqrt(1.0 - ecc) * math.cos(0.5 * e_anom),
    )
    return k_ms * (math.cos(nu + om_rad) + ecc * math.cos(om_rad))


def student_t_two_sided_p(t_stat: float, df: int) -> float:
    """Exact two-sided Student-t p-value via numerical integration of the t PDF."""
    x = abs(t_stat)
    c = math.exp(math.lgamma(0.5 * (df + 1)) - math.lgamma(0.5 * df)) / math.sqrt(df * math.pi)
    # Integrate 2 * int_x^inf pdf(u) du via substitution u = x + tan(theta), theta in [0, pi/2)
    n = 4000
    h = (0.5 * math.pi) / n
    total = 0.0
    for i in range(n):
        th = (i + 0.5) * h
        tan_th = math.tan(th)
        u = x + tan_th
        sec2 = 1.0 + tan_th * tan_th
        pdf = c * ((1.0 + (u * u) / df) ** (-0.5 * (df + 1)))
        total += pdf * sec2
    return min(1.0, 2.0 * total * h)


def pearson_r_p(xs: list[float], ys: list[float]) -> tuple[float, float]:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    r = sxy / math.sqrt(sxx * syy)
    t_stat = r * math.sqrt((n - 2) / max(1e-15, 1.0 - r * r))
    return r, student_t_two_sided_p(t_stat, n - 2)


def ranks(vals: list[float]) -> list[float]:
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    out = [0.0] * len(vals)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[order[k]] = avg_r
        i = j + 1
    return out


def spearman_rho_p(xs: list[float], ys: list[float]) -> tuple[float, float]:
    return pearson_r_p(ranks(xs), ranks(ys))


def std_ddof1(vals: list[float]) -> float:
    m = sum(vals) / len(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))


def extract_frontmatter_series(md_path: pathlib.Path) -> list[list[list[float]]]:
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
    return parsed


def main() -> int:
    summary = json.loads((CODE_DIR / "summary.json").read_text(encoding="utf-8"))
    t_ref = summary["gaia_dr4_nss_prior"]["t_ref_jd_tdb"]

    # Load CORALIE spectra
    cor_all = list(csv.DictReader((CODE_DIR / "coralie_rvs.csv").open(newline="", encoding="utf-8")))
    assert len(cor_all) == 25
    c14 = [r for r in cor_all if r["era"] == "C14" and r["used"] == "true"]
    c98 = [r for r in cor_all if r["era"] == "C98" and r["used"] == "true"]
    rej = [r for r in cor_all if r["used"] != "true"]
    assert len(c14) == 13 and len(c98) == 11 and len(rej) == 1
    assert rej[0]["era"] == "C07" and float(rej[0]["fwhm_kms"]) > 9.5

    # Load Gaia transit astrometry
    ast = list(csv.DictReader((CODE_DIR / "gaia_transit_astrometry.csv").open(newline="", encoding="utf-8")))
    assert len(ast) == 71

    # Load model RV curve
    mod_rows = list(csv.DictReader((CODE_DIR / "model_rv_curve.csv").open(newline="", encoding="utf-8")))
    assert len(mod_rows) == 101

    # 1. Zero-free-parameter Gaia DR4 prediction on CORALIE-14
    nss = summary["gaia_dr4_nss_prior"]
    m1 = summary["host_star"]["m1_gaia_msun"]
    m2_g = nss["m2_msun"]
    P_g, Tp_g, e_g = nss["period_d"][0], nss["t_periastron_rel_d"], nss["eccentricity"][0]
    inc_g, om_g = nss["inclination_deg"][0], nss["omega_deg"]
    K_pred = (
        28.4329
        * (m2_g / MJUP_IN_MSUN)
        * math.sin(math.radians(inc_g))
        * ((P_g / 365.25) ** (-1.0 / 3.0))
        * ((m1 + m2_g) ** (-2.0 / 3.0))
        / math.sqrt(1.0 - e_g * e_g)
    )
    t14 = [float(r["bjd_tdb"]) - t_ref for r in c14]
    y14 = [float(r["rv_kms"]) * 1000.0 for r in c14]
    e14 = [float(r["rv_err_kms"]) * 1000.0 for r in c14]
    w14 = [1.0 / (e * e) for e in e14]
    wmean = sum(w * y for w, y in zip(w14, y14)) / sum(w14)
    chi2_const = sum(((y - wmean) / e) ** 2 for y, e in zip(y14, e14))

    def eval_branch(om_deg: float) -> float:
        vp = [rv_kepler(t, P_g, Tp_g, e_g, math.radians(om_deg), K_pred) for t in t14]
        gam = sum(w * (y - v) for w, y, v in zip(w14, y14, vp)) / sum(w14)
        return sum(((y - gam - v) / e) ** 2 for y, v, e in zip(y14, vp, e14))

    chi2_om = eval_branch(om_g)
    chi2_om180 = eval_branch((om_g + 180.0) % 360.0)
    dchi2_pred = chi2_const - chi2_om
    dchi2_branch = chi2_om180 - chi2_om
    assert abs(K_pred - summary["zero_free_param_gaia_prediction_on_c14"]["K_pred_ms"]) < 0.05
    assert abs(chi2_const - summary["zero_free_param_gaia_prediction_on_c14"]["chi2_const"]) < 0.2
    assert abs(chi2_om - summary["zero_free_param_gaia_prediction_on_c14"]["chi2_omega_branch"]) < 0.2
    assert abs(chi2_om180 - summary["zero_free_param_gaia_prediction_on_c14"]["chi2_omega_plus_180_branch"]) < 0.3

    # 2. Physical 3D Thiele-Innes <-> Campbell & RV coupling at jitter-corrected joint solution
    jf = summary["joint_3d_jitter_corrected_fit"]
    P_j, Tp_j, e_j = jf["P_d"][0], jf["Tp_rel_d"][0], jf["e"][0]
    inc_j, Om_j, om_j = jf["inc_deg"][0], jf["Omega_deg"][0], jf["omega_star_deg"][0]
    m2_j = jf["M2_mj"][0]
    plx = summary["host_star"]["parallax_mas"][0]
    m2_msun = m2_j * MJUP_IN_MSUN
    a_tot = ((P_j / 365.25) ** 2 * (m1 + m2_msun)) ** (1.0 / 3.0)
    a0_mas = a_tot * (m2_msun / (m1 + m2_msun)) * plx
    K_j = (
        28.4329
        * m2_j
        * math.sin(math.radians(inc_j))
        * ((P_j / 365.25) ** (-1.0 / 3.0))
        * ((m1 + m2_msun) ** (-2.0 / 3.0))
        / math.sqrt(1.0 - e_j * e_j)
    )
    assert abs(a_tot - jf["a_au"]) < 0.002
    assert abs(a0_mas - jf["a0_mas"]) < 0.0005
    assert abs(K_j - jf["K_ms"]) < 0.1

    # Thiele-Innes round-trip check
    om_r, Om_r, inc_r = math.radians(om_j), math.radians(Om_j), math.radians(inc_j)
    A = a0_mas * (math.cos(om_r) * math.cos(Om_r) - math.sin(om_r) * math.sin(Om_r) * math.cos(inc_r))
    B = a0_mas * (math.cos(om_r) * math.sin(Om_r) + math.sin(om_r) * math.cos(Om_r) * math.cos(inc_r))
    F = a0_mas * (-math.sin(om_r) * math.cos(Om_r) - math.cos(om_r) * math.sin(Om_r) * math.cos(inc_r))
    G = a0_mas * (-math.sin(om_r) * math.sin(Om_r) + math.cos(om_r) * math.cos(Om_r) * math.cos(inc_r))
    u = 0.5 * (A * A + B * B + F * F + G * G)
    v = A * G - B * F
    a0_rt = math.sqrt(u + math.sqrt(max(0.0, u * u - v * v)))
    assert abs(a0_rt - a0_mas) < 1e-6

    # Recompute C14 and C98 residual RMS and jittered chi2_rv
    g98, g14 = jf["gamma_c98_ms"], jf["gamma_c14_ms"]
    jit98, jit14 = jf["jitter_c98_ms"], jf["jitter_c14_ms"]
    res14, res98 = [], []
    chi2_rv = 0.0
    for r in c14 + c98:
        t_rel = float(r["bjd_tdb"]) - t_ref
        v_obs = float(r["rv_kms"]) * 1000.0
        e_raw = float(r["rv_err_kms"]) * 1000.0
        v_mod = rv_kepler(t_rel, P_j, Tp_j, e_j, om_r, K_j)
        if r["era"] == "C14":
            resid = (v_obs - g14) - v_mod
            res14.append(resid)
            chi2_rv += (resid / math.hypot(e_raw, jit14)) ** 2
        else:
            resid = (v_obs - g98) - v_mod
            res98.append(resid)
            chi2_rv += (resid / math.hypot(e_raw, jit98)) ** 2
    rms14 = std_ddof1(res14)
    rms98 = std_ddof1(res98)
    assert abs(rms14 - jf["rv_rms_c14_ms"]) < 0.1
    assert abs(rms98 - jf["rv_rms_c98_ms"]) < 0.1
    assert abs(chi2_rv - jf["chi2_rv"]) < 0.1

    # 3. Activity audit on C14
    bis14 = [float(r["bis_kms"]) for r in c14]
    con14 = [float(r["contrast"]) for r in c14]
    fwhm14 = [float(r["fwhm_kms"]) for r in c14]
    mjd14 = [float(r["mjd"]) for r in c14]
    r_bis, p_bis = pearson_r_p(y14, bis14)
    rho_con, p_con = spearman_rho_p(y14, con14)
    c14_drop = [r for r in c14 if not r["date_obs"].startswith("2018-07-03")]
    assert len(c14_drop) == 12
    y_d = [float(r["rv_kms"]) * 1000.0 for r in c14_drop]
    b_d = [float(r["bis_kms"]) for r in c14_drop]
    r_bis_d, p_bis_d = pearson_r_p(y_d, b_d)
    rho_bis_d, prho_bis_d = spearman_rho_p(y_d, b_d)
    r_res_bis, p_res_bis = pearson_r_p(res14, bis14)
    r_fwhm_mjd, p_fwhm_mjd = pearson_r_p(mjd14, fwhm14)
    assert abs(r_bis - 0.5644) < 0.002 and abs(p_bis - 0.0445) < 0.002
    assert abs(rho_con - 0.6264) < 0.002 and abs(p_con - 0.0220) < 0.002
    assert abs(r_bis_d - 0.3137) < 0.002 and abs(p_bis_d - 0.3207) < 0.003
    assert abs(rho_bis_d - 0.2517) < 0.002 and abs(prho_bis_d - 0.4299) < 0.003
    assert abs(r_res_bis) < 0.05 and p_res_bis > 0.85
    assert abs(r_fwhm_mjd - (-0.7230)) < 0.002

    # 4. Exact frontmatter plot parity with CSVs (3 series: C14, C98, joint model curve)
    md_series = extract_frontmatter_series(FINDING_MD)
    assert len(md_series) == 3, f"Expected 3 plot series in frontmatter, found {len(md_series)}"
    exp_c14 = [[float(r["orbital_phase"]), float(r["rv_rel_ms"]), float(r["rv_err_eff_ms"])] for r in c14]
    exp_c98 = [[float(r["orbital_phase"]), float(r["rv_rel_ms"]), float(r["rv_err_eff_ms"])] for r in c98]
    exp_mod = [[float(r["orbital_phase"]), float(r["joint_model_rv_ms"])] for r in mod_rows]
    for label, got, exp in [("C14", md_series[0], exp_c14), ("C98", md_series[1], exp_c98), ("Model", md_series[2], exp_mod)]:
        assert len(got) == len(exp), f"{label} count mismatch: MD {len(got)} != CSV {len(exp)}"
        for i, (mp, cp) in enumerate(zip(got, exp)):
            assert len(mp) == len(cp) and all(abs(a - b) < 1e-6 for a, b in zip(mp, cp)), f"{label} mismatch at {i}"

    print(f"OK: Zero-free-param Gaia DR4 prediction on CORALIE-14 (K_pred={K_pred:.2f} m/s): chi2 {chi2_const:.1f} -> {chi2_om:.1f} (dchi2=+{dchi2_pred:.1f}) vs omega+180 chi2={chi2_om180:.1f} (dchi2_branch={dchi2_branch:.1f})")
    print(f"OK: Joint 3D jitter-corrected fit (18 m/s C98, 6 m/s C14, M1={m1:.3f} Msun): P={P_j:.2f} d, e={e_j:.3f}, i={inc_j:.2f} deg, M2={m2_j:.2f} +/- {jf['M2_mj'][1]:.2f} M_J, a={a_tot:.3f} AU, a0={a0_mas:.4f} mas, K={K_j:.2f} m/s")
    print(f"OK: Thiele-Innes round-trip a0={a0_rt:.6f} mas exact; C14 RMS={rms14:.2f} m/s, C98 RMS={rms98:.2f} m/s, chi2_rv={chi2_rv:.2f}; 71 Gaia astrometry transits attached")
    print(f"OK: C14 activity audit: raw RV-BIS r={r_bis:+.3f} (p={p_bis:.4f}), drop 2018-07-03 -> r={r_bis_d:+.3f} (p={p_bis_d:.2f}) / rho={rho_bis_d:+.3f} (p={prho_bis_d:.2f}), RV_resid-BIS r={r_res_bis:+.3f} (p={p_res_bis:.2f}), FWHM-MJD r={r_fwhm_mjd:+.3f}")
    print(f"OK: All 13 C14, 11 C98, and 101 joint-model points in findings/hip-64443-b.md match CSVs exactly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
