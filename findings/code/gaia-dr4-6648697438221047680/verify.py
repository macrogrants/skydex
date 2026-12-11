#!/usr/bin/env python3
"""Self-contained Python stdlib-only verifier for gaia-dr4-6648697438221047680.

Zero third-party dependencies (stdlib only). Reads the bundled Gaia DR4 transit
astrometry, RVS epoch radial velocities, closed sky-plane orbit curve, optical-UV-IR
SED photometry, and summary JSON; independently recomputes:
  1. 5-param, 7-param, 9-param scan-harmonic, and 12-param astrometric WLS models
     via pure-Python Gaussian elimination, plus delta-chi2 and delta-BIC(7->12).
  2. Full 14-parameter joint Keplerian astrometry + RV residuals, raw chi2/dof,
     joint delta-BIC(6->14) & delta-BIC(8->14), and scan-harmonic residual null test.
  3. Exact spectroscopic mass function f(M)_RV, dynamical mass function f_dyn,
     and companion mass M2(M1) across the full primary-mass sensitivity grid.
  4. Lindegren+2021 parallax zero-point sweep (a0/a1 and companion flux ratio S_flux(G))
     across delta_plx in {-0.025, 0.0, +0.015, +0.025, +0.030} mas.
  5. Pecaut & Mamajek + Cardelli composite SED exclusion of single-MS and equal-mass
     MS+MS inner binaries, GALEX AIS NUV check, LOYO 2015 leverage summary check,
     and Eggleton Roche-lobe detachment.
  6. Exact point-for-point parity with viewer_data.plot in the finding Markdown.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "gaia-dr4-6648697438221047680.md"
DAYS_PER_YR = 365.25
FM_CONST = 1.036149e-7
KM_S_DAY_TO_AU = 86400.0 / 1.495978707e8
AU_IN_RSUN = 215.03215567

# Pecaut & Mamajek (2013/2022) MS absolute magnitudes (M_V, B-V, U-B, V-K) vs Mass (Msun)
PM_MASS = [0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.70, 2.00, 2.50, 3.00, 3.50, 4.00, 5.00]
PM_MV   = [8.40, 7.15, 6.15, 5.45, 4.75, 4.20, 3.70, 3.30, 2.95, 2.65, 2.10, 1.35, 0.45, -0.15, -0.60, -1.00, -1.55]
PM_BV   = [1.38, 1.15, 0.93, 0.79, 0.65, 0.54, 0.46, 0.40, 0.34, 0.28, 0.17, 0.04, -0.06, -0.11, -0.14, -0.16, -0.18]
PM_UB   = [1.22, 1.08, 0.68, 0.39, 0.15, 0.05, 0.00, -0.01, 0.00, 0.03, 0.10, 0.04, -0.18, -0.37, -0.49, -0.57, -0.66]
PM_VK   = [3.45, 2.78, 2.22, 1.85, 1.53, 1.25, 1.08, 0.95, 0.80, 0.68, 0.42, 0.10, -0.18, -0.32, -0.40, -0.46, -0.53]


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


def interp_linear(x: float, xs: list[float], ys: list[float]) -> float:
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i])
            return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[-1]


def ms_abs_mags(mass: float) -> dict[str, float]:
    mv = interp_linear(mass, PM_MASS, PM_MV)
    bv = interp_linear(mass, PM_MASS, PM_BV)
    ub = interp_linear(mass, PM_MASS, PM_UB)
    vk = interp_linear(mass, PM_MASS, PM_VK)
    return {"V": mv, "B": mv + bv, "U": mv + bv + ub, "K": mv - vk}


def combine_mags(m1: float, m2: float) -> float:
    return -2.5 * math.log10(10.0 ** (-0.4 * m1) + 10.0 ** (-0.4 * m2))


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

    n_a = len(transits)
    n_r = len(rvs)
    assert n_a == summary["data_counts"]["n_agis_used_transits"], f"Transit count mismatch: {n_a}"
    assert n_r == summary["data_counts"]["n_rv_valid"], f"RV count mismatch: {n_r}"
    assert sum(int(r["n_ccd"]) for r in transits) == summary["data_counts"]["n_ccd_used"]
    assert sum(1 for r in transits if r["multipeak"].lower() == "true") == 0
    assert sum(1 for r in transits if r["blended"].lower() == "true") == 0

    j = summary["joint_14p_refit"]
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

    # Scan-angle harmonic residual null test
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

    # 2. Joint 14p RV verification & constant-RV null
    rv_vals = [float(r["rv_kms"]) for r in rvs]
    rve_fit = [float(r["rve_fit_kms"]) for r in rvs]
    res14_r = []
    n_rv_2015 = 0
    for r in rvs:
        if int(r["year"]) == 2015:
            n_rv_2015 += 1
        t_d = float(r["t_d"])
        E = solve_kepler(2.0 * math.pi * (t_d - T0) / P, e)
        nu = 2.0 * math.atan2(math.sqrt(1.0 + e) * math.sin(0.5 * E), math.sqrt(1.0 - e) * math.cos(0.5 * E))
        rv_mod = gam + K1 * (math.cos(nu + om_rad) + e * math.cos(om_rad))
        res_i = float(r["rv_kms"]) - rv_mod
        res14_r.append(res_i)
        assert_close("rv_model_csv", rv_mod, float(r["rv_model_kms"]), 5e-4)
        assert_close("res_rv_csv", res_i, float(r["res_rv_kms"]), 5e-4)
    assert n_rv_2015 == 3, f"Expected 3 peak RVs in 2015, got {n_rv_2015}"

    chi2_14r_raw = sum((ri / si) ** 2 for ri, si in zip(res14_r, rve_fit))
    rms14_r = math.sqrt(sum(v * v for v in res14_r) / n_r)
    w_rv = [1.0 / (s * s) for s in rve_fit]
    rv_const = sum(v * w for v, w in zip(rv_vals, w_rv)) / sum(w_rv)
    chi2_rv_const = sum(((v - rv_const) / s) ** 2 for v, s in zip(rv_vals, rve_fit))

    n_tot = n_a + n_r
    sr_scale = float(j["sr_scale"])
    c_r_const_cal = chi2_rv_const / (sr_scale * sr_scale)
    c_r_14_cal = chi2_14r_raw / (sr_scale * sr_scale)
    dbic_astro_5_12 = (c5_cal + 5.0 * math.log(n_a)) - (c12_cal + 12.0 * math.log(n_a))
    dbic_astro_7_12 = (c7_cal + 7.0 * math.log(n_a)) - (c12_cal + 12.0 * math.log(n_a))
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
    assert_close("dbic_astro_5_12", dbic_astro_5_12, mc["dbic_astro_5_minus_12"], 0.2)
    assert_close("dbic_astro_7_12", dbic_astro_7_12, mc["dbic_astro_7_minus_12"], 0.2)
    assert_close("dbic_astro_h9_12", dbic_astro_h9_12, mc["dbic_astro_harm9_minus_12"], 0.2)
    assert_close("dbic_joint_6_14", dbic_joint_6_14, mc["dbic_joint_6_minus_14"], 0.2)
    assert_close("dbic_joint_8_14", dbic_joint_8_14, mc["dbic_joint_8_minus_14"], 0.2)
    assert_close("dchi2_harm_res", dchi2_harm_res, mc["dchi2_scan_harm_in_res14"], 0.05)

    # 3. Dynamical mass function f(M)_RV, f_dyn, and M2(M1) sensitivity grid
    sini = math.sin(inc_rad)
    fm_rv = FM_CONST * P * (K1 ** 3) * ((1.0 - e * e) ** 1.5)
    f_dyn = fm_rv / (sini ** 3)
    mf = summary["masses_and_flux_ratio"]
    m1_nom = float(mf["m1_nominal_msun"])
    m2_nom = solve_m2_from_f(f_dyn, m1_nom)
    assert_close("fM_rv", fm_rv, mf["fM_rv_msun"], 0.001)
    assert_close("f_dyn", f_dyn, mf["f_dyn_msun"], 0.001)
    assert_close("m2_nom", m2_nom, mf["m2_nominal_msun"], 0.002)

    for key, exp_m2 in mf["m2_sensitivity_grid"].items():
        m1_val = float(key.split("=")[1].split("_")[0])
        got_m2 = solve_m2_from_f(f_dyn, m1_val)
        assert_close(f"M2({key})", got_m2, float(exp_m2), 0.003)

    # 4. Lindegren+2021 parallax zero-point sweep (a0/a1 and S_flux(G))
    a1_au = K1 * P * math.sqrt(1.0 - e * e) * KM_S_DAY_TO_AU / (2.0 * math.pi * sini)
    q_nom = m2_nom / m1_nom
    zp_plus25 = None
    for row in mf["lindegren_zp_table"]:
        dplx = float(row["delta_plx_mas"])
        plx_t = plx + dplx
        d_kpc = 1.0 / plx_t
        a0_au_t = a0_mas / plx_t
        alpha_t = a0_au_t / a1_au
        s_t = q_nom * (1.0 - alpha_t) / (1.0 + q_nom * alpha_t)
        assert_close(f"zp({dplx:+.3f}).plx", plx_t, float(row["plx_true_mas"]), 0.0002)
        assert_close(f"zp({dplx:+.3f}).d_kpc", d_kpc, float(row["d_kpc"]), 0.002)
        assert_close(f"zp({dplx:+.3f}).a0_au", a0_au_t, float(row["a0_au"]), 0.003)
        assert_close(f"zp({dplx:+.3f}).alpha", alpha_t, float(row["a0_over_a1"]), 0.002)
        assert_close(f"zp({dplx:+.3f}).S_flux", s_t, float(row["S_flux_G"]), 0.002)
        if abs(dplx - 0.025) < 1e-6:
            zp_plus25 = (alpha_t, s_t)
    assert zp_plus25 is not None and abs(zp_plus25[1] - 0.040) < 0.002

    # 5. Composite SED exclusion, NS+K0V compatibility, LOYO non-2015 check, and Roche-lobe detachment
    sed_map = {r["band"]: r for r in sed_rows}
    V_obs = float(sed_map["V_xp"]["mag"])
    B_obs = float(sed_map["B_xp"]["mag"])
    U_obs = float(sed_map["U_xp"]["mag"])
    K_obs = float(sed_map["Ks_2mass"]["mag"])
    ebv = float(summary["primary_star"]["ebv_sed_model"])
    dm = 5.0 * math.log10(1000.0 / plx) - 5.0
    MV0 = V_obs - dm - 3.1 * ebv
    MB0 = B_obs - dm - 4.1 * ebv
    MU0 = U_obs - dm - 4.85 * ebv
    MK0 = K_obs - dm - 0.35 * ebv

    se = summary["sed_exclusion"]
    assert_close("MV0_obs", MV0, se["MV0_obs"], 0.02)
    assert_close("BV0_obs", MB0 - MV0, se["BV0_obs"], 0.005)
    assert_close("UB0_obs", MU0 - MB0, se["UB0_obs"], 0.005)
    assert_close("VK0_obs", MV0 - MK0, se["VK0_obs"], 0.005)

    for tag, comp in [
        ("single_MS", ms_abs_mags(m2_nom)),
        ("binary_MS_MS", {k: v - 0.7526 for k, v in ms_abs_mags(0.5 * m2_nom).items()}),
    ]:
        fV = 10.0 ** (-0.4 * (comp["V"] - MV0))
        fB = 10.0 ** (-0.4 * (comp["B"] - MB0))
        fU = 10.0 ** (-0.4 * (comp["U"] - MU0))
        dBV = (combine_mags(MB0, comp["B"]) - combine_mags(MV0, comp["V"])) - (MB0 - MV0)
        dUB = (combine_mags(MU0, comp["U"]) - combine_mags(MB0, comp["B"])) - (MU0 - MB0)
        assert_close(f"{tag}.fV", fV, se[tag]["flux_ratio_V"], 0.005)
        assert_close(f"{tag}.fB", fB, se[tag]["flux_ratio_B"], 0.01)
        assert_close(f"{tag}.fU", fU, se[tag]["flux_ratio_U"], max(0.02, 0.002 * abs(se[tag]["flux_ratio_U"])))
        assert_close(f"{tag}.dBV", dBV, se[tag]["shift_BV_if_added"], 0.005)
        assert_close(f"{tag}.dUB", dUB, se[tag]["shift_UB_if_added"], 0.005)
    assert se["binary_MS_MS"]["flux_ratio_U"] > 1.8, "Equal-mass MS+MS must exceed total observed U flux"
    assert_close("GALEX_NUV", float(sed_map["GALEX_NUV"]["mag"]), 19.965, 0.002)

    # Check 1.4 Msun NS + 0.91 Msun K0V inner binary flux ratios at both reddening baselines
    k0v = ms_abs_mags(0.91)
    nsk = se["ns_k0v"]
    fV_k0v_005 = 10.0 ** (-0.4 * (k0v["V"] - MV0))
    fU_k0v_005 = 10.0 ** (-0.4 * (k0v["U"] - MU0))
    assert_close("ns_k0v(ebv=0.05).fV", fV_k0v_005, nsk["ebv_0p05"]["flux_ratio_V"], 0.002)
    assert_close("ns_k0v(ebv=0.05).fU", fU_k0v_005, nsk["ebv_0p05"]["flux_ratio_U"], 0.002)

    ebv_vk = float(summary["primary_star"]["ebv_from_VK"])
    G_obs = float(sed_map["G_gaia"]["mag"])
    MV0_vk = V_obs - dm - 3.1 * ebv_vk
    MG0_vk = G_obs - dm - 2.65 * ebv_vk
    MU0_vk = U_obs - dm - 4.85 * ebv_vk
    fV_k0v_vk = 10.0 ** (-0.4 * (k0v["V"] - MV0_vk))
    fG_k0v_vk = 10.0 ** (-0.4 * (float(nsk["M_G_comp"]) - MG0_vk))
    fU_k0v_vk = 10.0 ** (-0.4 * (k0v["U"] - MU0_vk))
    assert_close("ns_k0v(ebv=0.155).fV", fV_k0v_vk, nsk["ebv_0p155_VK"]["flux_ratio_V"], 0.002)
    assert_close("ns_k0v(ebv=0.155).fG", fG_k0v_vk, nsk["ebv_0p155_VK"]["flux_ratio_G"], 0.002)
    assert_close("ns_k0v(ebv=0.155).fU", fU_k0v_vk, nsk["ebv_0p155_VK"]["flux_ratio_U"], 0.002)

    # Verify LOYO 2015 vs non-2015 range
    loyo = summary["joint_loyo"]
    f2015 = [r["f_dyn_Msun"] for r in loyo if r["dropped_year"] == 2015][0]
    f_other = [r["f_dyn_Msun"] for r in loyo if r["dropped_year"] != 2015]
    assert_close("loyo_2015_fdyn", f2015, 0.706, 0.002)
    assert_close("loyo_non2015_min", min(f_other), 0.876, 0.002)
    assert_close("loyo_non2015_max", max(f_other), 0.991, 0.002)

    # Roche-lobe detachment check
    a_rel_au = ((m1_nom + m2_nom) * ((P / DAYS_PER_YR) ** 2)) ** (1.0 / 3.0)
    r_peri_rsun = a_rel_au * (1.0 - e) * AU_IN_RSUN
    rl_peri_rsun = eggleton_rl(m1_nom / m2_nom, r_peri_rsun)
    r1_over_rl = float(summary["primary_star"]["R1_Rsun"]) / rl_peri_rsun
    assert_close("R1_over_RL_peri", r1_over_rl, summary["primary_star"]["R1_over_RL_peri"], 0.002)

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
    print(f"  Data: {n_a} AGIS transits ({summary['data_counts']['n_fits_transits']} FITS, {summary['data_counts']['n_ccd_used']} CCDs, 0 multipeak/blended) + {n_r} valid RVs ({n_rv_2015} in 2015)")
    print(f"  Joint 14p: P = {P:.2f} d, e = {e:.3f}, i = {j['inc_deg']:.1f} deg, plx = {plx:.4f} mas (d = {1000.0/plx:.1f} pc), a0 = {a0_mas:.4f} mas, K1 = {K1:.2f} km/s")
    print(f"  Fit stats: chi2_astro/dof = {chi2_14a_raw/(n_a-10):.2f} (RMS {rms14_a:.4f} mas), chi2_RV/dof = {chi2_14r_raw/(n_r-4):.2f} (RMS {rms14_r:.3f} km/s)")
    print(f"  Model comp: dBIC_astro(7->12) = {dbic_astro_7_12:.1f}, dBIC_joint(8->14) = {dbic_joint_8_14:.1f}, scan_harm dchi2 = {dchi2_harm_res:.2f}")
    print(f"  Masses: f(M)_RV = {fm_rv:.3f} Msun, f_dyn = {f_dyn:.3f} Msun -> M2(1.37) = {m2_nom:.3f} Msun (M1=0.95..1.89 -> 1.986..2.659 Msun)")
    print(f"  Lindegren ZP(+0.025 mas): a0/a1 = {zp_plus25[0]:.3f}, S_flux(G) = {zp_plus25[1]:+.3f} (NS+K0V: f_V={fV_k0v_005:.3f}, f_U={fU_k0v_005:.3f} @ E=0.05; f_G={fG_k0v_vk:.3f}, f_V={fV_k0v_vk:.3f}, f_U={fU_k0v_vk:.3f} @ E=0.155)")
    print(f"  SED & LOYO: MS+MS f_U = {se['binary_MS_MS']['flux_ratio_U']:.3f}x, GALEX NUV = 19.965 +/- 0.261, LOYO 2015 -> {f2015:.3f} Msun (other yrs {min(f_other):.3f}-{max(f_other):.3f} Msun), R1/R_L = {r1_over_rl:.4f}")
    print(f"  Markdown viewer_data parity: {len(md_series[0])} orbit points + {len(md_series[1])} transit points verified exact.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
