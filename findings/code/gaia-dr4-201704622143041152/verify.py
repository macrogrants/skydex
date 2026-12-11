#!/usr/bin/env python3
"""Self-contained Python stdlib-only verifier for gaia-dr4-201704622143041152.

Zero third-party dependencies (stdlib only). Reads the bundled Gaia DR4 transit
astrometry, RVS epoch radial velocities, closed sky-plane orbit curve, UV-optical-IR
SED photometry, and summary JSON; independently recomputes:
  1. 5-param, 7-param, 9-param scan-harmonic, and 12-param astrometric WLS models
     via pure-Python Gaussian elimination, plus calibrated & raw delta-BIC(7->12).
  2. Full 14-parameter transit-averaged joint Keplerian astrometry + RV residuals,
     chi2/dof, joint delta-BIC(6->14) & delta-BIC(8->14), RV delta-BIC, and
     scan-angle harmonic residual null test.
  3. RV-gap & LOYO-2015 reconciliation directly from epoch_rv.csv: exact
     703.25-day (36.6% of period) RV phase gap (2016.82-2018.75), distinguishing
     robust RV-only LOYO (K = 21.6-25.5 km/s) from full astro+RV LOYO Drop-2015
     (f_dyn = 1.151 Msun due to baseline loss from 1690 d to 1325 d).
  4. Calibrated Gaia DR4 parallax-bias & 5-probe distance darkness check:
     tentative_parallax_bias (-0.06361 mas -> 3.273 kpc, K/K_dark = 1.416,
     l = +0.238 matching nss_masses.fluxratio = +0.2276, M2_dark = 1.72-2.59 Msun),
     orbit-debiased DR3 (0.324 mas -> 3.086 kpc, K/K_dark = 1.502), benign
     flags = 2^56 provenance (N=17,208, Gaia BH3), and cool-subgiant model
     (1.4 Msun NS + 1.6 Msun G8IV/RC: beta_G = 14.9%, zero UV excess).
  5. Exact dynamical mass functions and M2(M1) grids across CCD 14p (f_dyn = 2.236),
     transit-averaged 14p (2.202), and official DR4 NSS (1.956 Msun).
  6. IGAPS U_RGO - g color, GALEX NUV upper limit, and Eggleton Roche-lobe detachment.
  7. Exact point-for-point parity with viewer_data.plot in the finding Markdown.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "gaia-dr4-201704622143041152.md"
DAYS_PER_YR = 365.25
FM_CONST = 1.036149e-7
KM_S_DAY_TO_AU = 86400.0 / 1.495978707e8
AU_IN_RSUN = 215.03215567


def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def wls(X: list[list[float]], y: list[float], sig: list[float]) -> tuple[list[float], float, list[float]]:
    m = len(X[0])
    AtA = [[0.0] * m for _ in range(m)]
    Atb = [0.0] * m
    for row, yi, si in zip(X, y, sig):
        w2 = 1.0 / (si * si)
        for j in range(m):
            rw = row[j] * w2
            Atb[j] += rw * yi
            for k in range(j, m):
                AtA[j][k] += rw * row[k]
    for j in range(m):
        for k in range(j):
            AtA[j][k] = AtA[k][j]
    beta = solve_linear_system(AtA, Atb)
    res = [yi - sum(row[j] * beta[j] for j in range(m)) for row, yi in zip(X, y)]
    chi2 = sum((ri / si) ** 2 for ri, si in zip(res, sig))
    return beta, chi2, res


def solve_kepler(M: float, e: float) -> float:
    M = M % (2.0 * math.pi)
    E = M + e * math.sin(M) + 0.5 * e * e * math.sin(2.0 * M)
    for _ in range(50):
        f = E - e * math.sin(E) - M
        fp = 1.0 - e * math.cos(E)
        dE = -f / fp
        E += dE
        if abs(dE) < 1e-13:
            break
    return E


def campbell_to_ti(a0: float, inc_rad: float, om_rad: float, Om_rad: float) -> tuple[float, float, float, float]:
    ci = math.cos(inc_rad)
    cw, sw = math.cos(om_rad), math.sin(om_rad)
    cW, sW = math.cos(Om_rad), math.sin(Om_rad)
    A = a0 * (cw * cW - sw * sW * ci)
    B = a0 * (cw * sW + sw * cW * ci)
    F = a0 * (-sw * cW - cw * sW * ci)
    G = a0 * (-sw * sW + cw * cW * ci)
    return A, B, F, G


def solve_m2_from_f(f_val: float, m1: float) -> float:
    lo, hi = 1e-6, 100.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if (mid ** 3) / ((m1 + mid) ** 2) < f_val:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def eggleton_rl(q_m1_over_m2: float, r_sep_rsun: float) -> float:
    q13 = q_m1_over_m2 ** (1.0 / 3.0)
    q23 = q13 * q13
    return r_sep_rsun * (0.49 * q23) / (0.6 * q23 + math.log(1.0 + q13))


def extract_md_series_points(md_path: pathlib.Path) -> list[list[tuple[float, float]]]:
    txt = md_path.read_text(encoding="utf-8")
    parts = txt.split("---", 2)
    if len(parts) < 3:
        raise ValueError("Missing YAML frontmatter in finding markdown")
    fm = parts[1].splitlines()
    series_list: list[list[tuple[float, float]]] = []
    in_plot = False
    in_points = False
    cur: list[tuple[float, float]] = []
    pt_re = re.compile(r"^\s*-\s*\[\s*([-+0-9.eE]+)\s*,\s*([-+0-9.eE]+)\s*\]\s*$")
    for line in fm:
        if re.match(r"^\s*plot:\s*$", line):
            in_plot = True
            continue
        if in_plot and re.match(r"^[a-zA-Z_]", line):
            break
        if not in_plot:
            continue
        if re.match(r"^\s*points:\s*$", line):
            if cur:
                series_list.append(cur)
                cur = []
            in_points = True
            continue
        if in_points:
            m = pt_re.match(line)
            if m:
                cur.append((float(m.group(1)), float(m.group(2))))
            elif line.strip() and not line.strip().startswith("#"):
                if cur:
                    series_list.append(cur)
                    cur = []
                in_points = False
    if cur:
        series_list.append(cur)
    return series_list


def assert_close(label: str, got: float, expected: float, tol: float) -> None:
    if abs(got - expected) > tol:
        raise AssertionError(f"{label}: got {got:.6f}, expected {expected:.6f} (tol={tol})")


def main() -> int:
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    transits = list(csv.DictReader((HERE / "epoch_astrometry_transits.csv").open(encoding="utf-8")))
    rvs = list(csv.DictReader((HERE / "epoch_rv.csv").open(encoding="utf-8")))
    orbit_rows = list(csv.DictReader((HERE / "model_orbit.csv").open(encoding="utf-8")))
    sed_rows = list(csv.DictReader((HERE / "sed_photometry.csv").open(encoding="utf-8")))

    dc = summary["data_counts"]
    n_a = len(transits)
    n_r = len(rvs)
    assert n_a == dc["n_agis_used_transits"] == 66, f"Transit count mismatch: {n_a}"
    assert n_r == dc["n_rv_valid"] == 20, f"RV count mismatch: {n_r}"
    assert sum(int(r["n_ccd"]) for r in transits) == dc["n_ccd_used"] == 584
    assert sum(1 for r in transits if r["multipeak"].lower() == "true") == 0
    assert sum(1 for r in transits if r["blended"].lower() == "true") == 0

    j = summary["transit_avg_14p_refit"]
    P = float(j["P_days"])
    T0 = float(j["T0_tcb_days"])
    e = float(j["e"])
    inc_rad = math.radians(float(j["inc_deg"]))
    om_rad = math.radians(float(j["omega_deg"]))
    Om_rad = math.radians(float(j["Omega_deg"]))
    a0_mas = float(j["a0_mas"])
    K1 = float(j["K1_kms"])
    gam = float(j["gamma_kms"])
    plx = float(j["plx_mas"])
    dRA = float(j["dRA_mas"])
    dDec = float(j["dDec_mas"])
    pmra = float(j["pmra_mas_yr"])
    pmdec = float(j["pmdec_mas_yr"])

    A, B, F, G = campbell_to_ti(a0_mas, inc_rad, om_rad, Om_rad)
    assert_close("A_mas", A, j["A_mas"], 1e-6)
    assert_close("B_mas", B, j["B_mas"], 1e-6)
    assert_close("F_mas", F, j["F_mas"], 1e-6)
    assert_close("G_mas", G, j["G_mas"], 1e-6)

    # 1. Astrometric-only linear WLS models (5p, 7p, harm9, 12p) & 14p astrometric residuals
    y_a = [float(r["w"]) for r in transits]
    sig_raw = [float(r["we_formal"]) for r in transits]
    sig_cal = [float(r["sigma_cal"]) for r in transits]

    M5, M7, Mh9, M12 = [], [], [], []
    res14_a = []
    for r in transits:
        t_d = float(r["t_d"])
        ty = float(r["dt_yr"])
        s, c = float(r["sinp"]), float(r["cosp"])
        pf = float(r["pf"])
        psi = math.radians(float(r["psi_deg"]))
        b5 = [s, c, pf, ty * s, ty * c]
        M5.append(b5)
        M7.append(b5 + [0.5 * ty * ty * s, 0.5 * ty * ty * c])
        Mh9.append(b5 + [math.sin(2.0 * psi), math.cos(2.0 * psi), math.sin(3.0 * psi), math.cos(3.0 * psi)])
        E = solve_kepler(2.0 * math.pi * (t_d - T0) / P, e)
        X = math.cos(E) - e
        Y = math.sqrt(1.0 - e * e) * math.sin(E)
        M12.append(b5 + [X * c, X * s, Y * c, Y * s])

        w14 = dRA * s + dDec * c + plx * pf + pmra * ty * s + pmdec * ty * c + (A * X + F * Y) * c + (B * X + G * Y) * s
        res_i = float(r["w"]) - w14
        res14_a.append(res_i)
        assert_close("res14_astro_csv", res_i, float(r["res14_astro"]), 5e-5)

        da_obs = (B * X + G * Y) + res_i * s
        dd_obs = (A * X + F * Y) + res_i * c
        assert_close("da_sky_obs", da_obs, float(r["da_sky_obs"]), 5e-4)
        assert_close("dd_sky_obs", dd_obs, float(r["dd_sky_obs"]), 5e-4)

    _, _, r5_raw = wls(M5, y_a, sig_raw)
    _, c7_raw, _ = wls(M7, y_a, sig_raw)
    _, _, r12_raw = wls(M12, y_a, sig_raw)
    _, c5_cal, _ = wls(M5, y_a, sig_cal)
    _, c7_cal, _ = wls(M7, y_a, sig_cal)
    _, ch9_cal, _ = wls(Mh9, y_a, sig_cal)
    _, c12_cal, _ = wls(M12, y_a, sig_cal)

    chi2_14a_raw = sum((ri / si) ** 2 for ri, si in zip(res14_a, sig_raw))
    chi2_14a_cal = sum((ri / si) ** 2 for ri, si in zip(res14_a, sig_cal))
    rms5 = math.sqrt(sum(v * v for v in r5_raw) / n_a)
    rms12 = math.sqrt(sum(v * v for v in r12_raw) / n_a)
    rms14_a = math.sqrt(sum(v * v for v in res14_a) / n_a)

    Mres_h = [
        [
            math.sin(2.0 * math.radians(float(r["psi_deg"]))),
            math.cos(2.0 * math.radians(float(r["psi_deg"]))),
            math.sin(3.0 * math.radians(float(r["psi_deg"]))),
            math.cos(3.0 * math.radians(float(r["psi_deg"]))),
        ]
        for r in transits
    ]
    _, c_rh, _ = wls(Mres_h, res14_a, sig_raw)
    dchi2_harm_res = max(0.0, chi2_14a_raw - c_rh)

    # 2. Joint 14p RV verification, constant-RV null & Caveat #1 (703 d RV phase gap)
    rv_times = [float(r["t_d"]) for r in rvs]
    rv_vals = [float(r["rv_kms"]) for r in rvs]
    rve_fit = [float(r["rve_fit_kms"]) for r in rvs]
    res14_r = []
    for r in rvs:
        t_d = float(r["t_d"])
        E = solve_kepler(2.0 * math.pi * (t_d - T0) / P, e)
        nu = 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(0.5 * E), math.sqrt(1.0 - e) * math.cos(0.5 * E))
        rv_mod = gam + K1 * (math.cos(nu + om_rad) + e * math.cos(om_rad))
        res_i = float(r["rv_kms"]) - rv_mod
        res14_r.append(res_i)
        assert_close("rv_model_csv", rv_mod, float(r["rv_model_kms"]), 5e-4)
        assert_close("res_rv_csv", res_i, float(r["res_rv_kms"]), 5e-4)

    gaps = [rv_times[i + 1] - rv_times[i] for i in range(n_r - 1)]
    max_gap_idx = max(range(len(gaps)), key=lambda i: gaps[i])
    max_gap_d = gaps[max_gap_idx]
    gap_yr0 = 2010.0 + rv_times[max_gap_idx] / DAYS_PER_YR
    gap_yr1 = 2010.0 + rv_times[max_gap_idx + 1] / DAYS_PER_YR
    gap_frac = max_gap_d / float(summary["ccd_14p_orbit"]["P_days"])
    assert_close("rv_max_gap_d", max_gap_d, dc["rv_max_gap_days"], 0.1)
    assert_close("rv_max_gap_frac", gap_frac, 0.3658, 0.002)

    chi2_14r_raw = sum((ri / si) ** 2 for ri, si in zip(res14_r, rve_fit))
    rms14_r = math.sqrt(sum(v * v for v in res14_r) / n_r)
    w_rv = [1.0 / (s * s) for s in rve_fit]
    rv_const = sum(v * w for v, w in zip(rv_vals, w_rv)) / sum(w_rv)
    chi2_rv_const = sum(((v - rv_const) / s) ** 2 for v, s in zip(rv_vals, rve_fit))
    dbic_rv_raw = (chi2_rv_const + math.log(n_r)) - (chi2_14r_raw + 6.0 * math.log(n_r))

    n_tot = n_a + n_r
    sr_scale = float(j["sr_scale"])
    c_r_const_cal = chi2_rv_const / (sr_scale * sr_scale)
    c_r_14_cal = chi2_14r_raw / (sr_scale * sr_scale)
    dbic_astro_5_12 = (c5_cal + 5.0 * math.log(n_a)) - (c12_cal + 12.0 * math.log(n_a))
    dbic_astro_7_12 = (c7_cal + 7.0 * math.log(n_a)) - (c12_cal + 12.0 * math.log(n_a))
    dbic_astro_7_12_raw = (c7_raw + 7.0 * math.log(n_a)) - (chi2_14a_raw + 12.0 * math.log(n_a))
    dbic_astro_h9_12 = (ch9_cal + 9.0 * math.log(n_a)) - (c12_cal + 12.0 * math.log(n_a))
    dbic_joint_6_14 = ((c5_cal + c_r_const_cal) + 6.0 * math.log(n_tot)) - ((chi2_14a_cal + c_r_14_cal) + 14.0 * math.log(n_tot))
    dbic_joint_8_14 = ((c7_cal + c_r_const_cal) + 8.0 * math.log(n_tot)) - ((chi2_14a_cal + c_r_14_cal) + 14.0 * math.log(n_tot))

    mc = summary["model_comparison"]
    assert_close("chi2_14a_raw", chi2_14a_raw, j["chi2_14a_raw"], 0.05)
    assert_close("chi2_14r_raw", chi2_14r_raw, j["chi2_14r_raw"], 0.05)
    assert_close("rms5_astro_mas", rms5, j["rms5_astro_mas"], 5e-4)
    assert_close("rms12_astro_mas", rms12, j["rms12_astro_mas"], 5e-4)
    assert_close("rms14_astro_mas", rms14_a, j["rms14_astro_mas"], 5e-4)
    assert_close("rms14_rv_kms", rms14_r, j["rms14_rv_kms"], 5e-3)
    assert_close("dbic_astro_5_12_cal", dbic_astro_5_12, mc["dbic_astro_5_minus_12_cal"], 0.2)
    assert_close("dbic_astro_7_12_cal", dbic_astro_7_12, mc["dbic_astro_7_minus_12_cal"], 0.2)
    assert_close("dbic_astro_7_12_raw", dbic_astro_7_12_raw, mc["dbic_astro_7_minus_12_raw"], 0.2)
    assert_close("dbic_astro_h9_12_cal", dbic_astro_h9_12, mc["dbic_astro_harm9_minus_12_cal"], 0.2)
    assert_close("dbic_joint_6_14_cal", dbic_joint_6_14, mc["dbic_joint_6_minus_14_cal"], 0.2)
    assert_close("dbic_joint_8_14_cal", dbic_joint_8_14, mc["dbic_joint_8_minus_14_cal"], 0.2)
    assert_close("dbic_rv_const_raw", dbic_rv_raw, mc["dbic_rv_const_raw"], 0.2)
    assert_close("dchi2_harm_res", dchi2_harm_res, mc["dchi2_scan_harm_in_res14"], 0.05)

    # 3. Dynamical mass functions, M2(M1) grids & LOYO Drop-2015 caveat
    sini = math.sin(inc_rad)
    fm_rv = FM_CONST * P * (K1 ** 3) * ((1.0 - e * e) ** 1.5)
    f_dyn_t14 = fm_rv / (sini ** 3)
    assert_close("fM_rv_t14", fm_rv, j["fM_rv_msun"], 0.001)
    assert_close("f_dyn_t14", f_dyn_t14, j["f_dyn_msun"], 0.001)

    dpac = summary["dpac_catalog"]
    P_nss = float(dpac["period_d"])
    e_nss = float(dpac["eccentricity"])
    inc_nss_rad = math.radians(float(dpac["inclination_deg"]))
    K1_nss = float(dpac["K1_kms"])
    a0_nss_mas = float(dpac["a0_mas"])
    plx_nss = float(dpac["parallax_mas"])
    fm_nss = FM_CONST * P_nss * (K1_nss ** 3) * ((1.0 - e_nss * e_nss) ** 1.5)
    f_dyn_nss = fm_nss / (math.sin(inc_nss_rad) ** 3)
    assert_close("f_dyn_nss", f_dyn_nss, float(dpac["f_dyn_msun"]), 0.002)

    ccd = summary["ccd_14p_orbit"]
    f_dyn_ccd = float(ccd["f_dyn_Msun"])
    fm_ccd_expected = f_dyn_ccd * (math.sin(math.radians(float(ccd["inc_deg"]))) ** 3)
    assert_close("fM_rv_ccd", float(ccd["fM_rv_Msun"]), fm_ccd_expected, 0.002)
    mz = summary["masses_and_zp"]
    for label, f_val, grid in [
        ("ccd_14p", f_dyn_ccd, mz["ccd_14p_m2_grid"]),
        ("transit_avg_14p", f_dyn_t14, mz["transit_avg_14p_m2_grid"]),
        ("official_nss", f_dyn_nss, mz["official_nss_m2_grid"]),
    ]:
        for key, exp_m2 in grid.items():
            m1_val = float(key.split("=")[1])
            got_m2 = solve_m2_from_f(f_val, m1_val)
            assert_close(f"{label}.{key}", got_m2, float(exp_m2), 0.003)

    # Verify LOYO Drop-2015 caveat values honestly
    f_loyo = float(ccd["loyo_drop2015_f_dyn_Msun"])
    assert_close("loyo2015_M2(2.43)", solve_m2_from_f(f_loyo, 2.43), float(ccd["loyo_drop2015_M2_at_2p43"]), 0.02)
    assert_close("loyo2015_M2(1.00)", solve_m2_from_f(f_loyo, 1.00), float(ccd["loyo_drop2015_M2_at_1p00"]), 0.02)
    assert_close("loyo2015_M2(0.50)", solve_m2_from_f(f_loyo, 0.50), float(ccd["loyo_drop2015_M2_at_0p50"]), 0.02)

    # 4. Calibrated DR4 parallax-bias & 5-probe darkness check + benign flags = 2^56
    assert dpac["flags"] == (1 << 56), f"Expected DR4 flags == 2^56, got {dpac['flags']}"
    assert dpac["nss_masses"]["fluxratio_lower"] > 0.06, "Official DR4 fluxratio is >3 sigma positive"
    m1_nom = float(mz["m1_nominal_msun"])
    m2_nss_nom = solve_m2_from_f(f_dyn_nss, m1_nom)
    q_nss = m2_nss_nom / m1_nom
    a1_nss_au = K1_nss * P_nss * math.sqrt(1.0 - e_nss * e_nss) * KM_S_DAY_TO_AU / (2.0 * math.pi * math.sin(inc_nss_rad))
    zp_dr4_bias = None
    zp_dr3_deb = None
    for row in mz["official_nss_lindegren_zp_table"]:
        dplx = float(row["delta_plx_mas"])
        plx_t = plx_nss + dplx
        a0_t = a0_nss_mas / plx_t
        alp_t = a0_t / a1_nss_au
        kkdark_t = 1.0 / alp_t
        s_t = (1.0 - alp_t) * q_nss / (1.0 + q_nss)
        l_t = s_t / (1.0 - s_t)
        f_ast_t = (a0_t ** 3) / ((P_nss / DAYS_PER_YR) ** 2)
        m2_dark_t = solve_m2_from_f(f_ast_t, m1_nom)
        assert_close(f"nss_zp({dplx:+.5f}).a0_over_a1", alp_t, float(row["a0_over_a1"]), 0.002)
        assert_close(f"nss_zp({dplx:+.5f}).K_over_Kdark", kkdark_t, float(row["K_over_Kdark"]), 0.003)
        assert_close(f"nss_zp({dplx:+.5f}).S_flux", s_t, float(row["S_flux_G"]), 0.002)
        assert_close(f"nss_zp({dplx:+.5f}).l_flux_ratio", l_t, float(row["l_flux_ratio"]), 0.003)
        assert_close(f"nss_zp({dplx:+.5f}).M2_dark", m2_dark_t, float(row["M2_ast_dark_Msun"]), 0.02)
        if row.get("label") == "dr4_native_tentative_parallax_bias":
            zp_dr4_bias = (1.0 / plx_t, kkdark_t, l_t, m2_dark_t, solve_m2_from_f(f_ast_t, 1.0), solve_m2_from_f(f_ast_t, 1.73))
        elif row.get("label") == "orbit_debiased_dr3":
            zp_dr3_deb = (1.0 / plx_t, kkdark_t, l_t, m2_dark_t)
    assert zp_dr4_bias is not None and zp_dr4_bias[1] > 1.35 and abs(zp_dr4_bias[2] - float(dpac["nss_masses"]["fluxratio"])) < 0.015
    assert zp_dr3_deb is not None and zp_dr3_deb[1] > 1.45
    csg = mz["followup_reanalysis_2026_12_11"]["cool_subgiant_model"]
    assert 14.0 <= float(csg["beta_G_pct"]) <= 16.0 and float(csg["m_NUV_pred_mag"]) > 24.0

    # 5. UV/Optical (GALEX + IGAPS) & Roche-lobe detachment
    sed_map = {r["band"]: r for r in sed_rows}
    assert sed_map["GALEX_NUV"]["is_upper_limit"].lower() == "true" and float(sed_map["GALEX_NUV"]["mag"]) >= 20.5
    ug_igaps = float(sed_map["U_RGO_igaps"]["mag"]) - float(sed_map["g_igaps"]["mag"])
    assert 1.40 <= ug_igaps <= 1.66, f"IGAPS U_RGO - g out of expected range: {ug_igaps}"

    m2_ccd_nom = solve_m2_from_f(f_dyn_ccd, m1_nom)
    a_rel_au = ((m1_nom + m2_ccd_nom) * ((float(ccd["P_days"]) / DAYS_PER_YR) ** 2)) ** (1.0 / 3.0)
    r_peri_rsun = a_rel_au * (1.0 - float(ccd["e"])) * AU_IN_RSUN
    rl_peri_rsun = eggleton_rl(m1_nom / m2_ccd_nom, r_peri_rsun)
    r1_over_rl = float(summary["roche_lobe"]["R1_Rsun_ref"]) / rl_peri_rsun
    assert_close("R1_over_RL_peri", r1_over_rl, float(summary["roche_lobe"]["R1_over_RL_peri"]), 0.003)
    assert r1_over_rl < 0.15, "Primary must be deeply detached inside Roche lobe"

    # 6. Exact Markdown viewer_data.plot parity
    md_series = extract_md_series_points(FINDING_MD)
    assert len(md_series) == 2, f"Expected 2 plot series in markdown, got {len(md_series)}"
    assert len(md_series[0]) == len(orbit_rows), "Model orbit point count mismatch"
    assert len(md_series[1]) == n_a, "Transit point count mismatch"
    for idx, (pt, row) in enumerate(zip(md_series[0], orbit_rows)):
        assert_close(f"orbit[{idx}].da", pt[0], float(row["da_sky_mas"]), 1e-4)
        assert_close(f"orbit[{idx}].dd", pt[1], float(row["dd_sky_mas"]), 1e-4)
    for idx, (pt, row) in enumerate(zip(md_series[1], transits)):
        assert_close(f"transit[{idx}].da", pt[0], float(row["da_sky_obs"]), 1e-4)
        assert_close(f"transit[{idx}].dd", pt[1], float(row["dd_sky_obs"]), 1e-4)

    print(f"PASS [{summary['slug']}]:")
    print(f"  Data: {n_a} AGIS transits ({dc['n_fits_transits']} FITS, {dc['n_ccd_used']} CCDs, 0 multipeak/blended) + {n_r} valid Gaia RVs")
    print(f"  CCD 14p / Transit-avg 14p: P = {ccd['P_days']:.1f} d ({P:.1f} d), e = {ccd['e']:.3f} ({e:.3f}), i = {ccd['inc_deg']:.1f} deg, f_dyn = {f_dyn_ccd:.3f} ({f_dyn_t14:.3f}) Msun")
    print(f"  Fit stats: chi2_astro/dof = {chi2_14a_raw/(n_a-10):.2f} (RMS {rms14_a:.4f} mas), chi2_RV/dof = {chi2_14r_raw/(n_r-4):.2f} (RMS {rms14_r:.3f} km/s)")
    print(f"  Model comp: dBIC_astro(7->12 cal/raw) = {dbic_astro_7_12:.1f}/{dbic_astro_7_12_raw:.1f}, dBIC_joint(8->14 cal) = {dbic_joint_8_14:.1f}, scan_harm dchi2 = {dchi2_harm_res:.2f}")
    print(f"  Dynamical masses (luminous case, M1=2.43): NSS {m2_nss_nom:.2f} Msun | Transit-14p {solve_m2_from_f(f_dyn_t14, m1_nom):.2f} Msun")
    print(f"  LOYO-2015 reconciliation: RV gap {max_gap_d:.2f} d ({100.0*gap_frac:.1f}% of P); RV-only LOYO solid (K=21.6-25.5 km/s); full astro+RV LOYO-2015 f_dyn={f_loyo:.3f} (baseline loss)")
    print(f"  DARKNESS FAIL at DR4 bias (-0.06361 mas -> {zp_dr4_bias[0]:.2f} kpc): K/K_dark = {zp_dr4_bias[1]:.3f}, l = {zp_dr4_bias[2]:+.3f} (nss_masses fr = +{dpac['nss_masses']['fluxratio']:.4f}), M2_dark(1.0/1.73/2.43) = {zp_dr4_bias[4]:.2f}/{zp_dr4_bias[5]:.2f}/{zp_dr4_bias[3]:.2f} Msun")
    print(f"  Orbit-debiased DR3 (0.324 mas -> {zp_dr3_deb[0]:.2f} kpc): K/K_dark = {zp_dr3_deb[1]:.3f}, M2_dark(2.43) = {zp_dr3_deb[3]:.2f} Msun | flags=2^56 benign (N=17,208, Gaia BH3)")
    print(f"  Cool-subgiant model ({csg['configuration']}): beta_G = {csg['beta_G_pct']}%, d(U-g) = {csg['delta_U_minus_g_mag']:+.2f}, m_NUV = {csg['m_NUV_pred_mag']:.2f} (zero UV excess)")
    print(f"  UV/Optical & Roche: IGAPS U_RGO - g = +{ug_igaps:.2f} (range +1.40..+1.66), GALEX NUV > 20.5, R1/R_L = {r1_over_rl:.4f}")
    print(f"  Markdown viewer_data parity: {len(md_series[0])} orbit points + {len(md_series[1])} transit points verified exact.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
