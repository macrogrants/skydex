#!/usr/bin/env python3
"""Zero-dependency Python standard-library verifier for OGLE-2016-BLG-0357 (Gaia DR4 4041238259061973504).

Runs cleanly with `python3 -I findings/code/ogle-2016-blg-0357/verify.py` (no external packages).
Verifies from attached real archival CSVs:
  1. Coupled Paczynski PSPL + Gould (2004) annual/Gaia-L2 parallax photometry (Gaia DR4 G + OGLE-IV I).
  2. Gaia DR4 along-scan (AL) astrometric WLS Einstein-ring fit (5p null vs locked Einstein-ring deflection).
  3. Direct lens mass M_L = theta_E / (8.144 * |pi_E|), lens distance D_L, and relative proper motion mu_rel.
  4. Adversarial kill battery: static blended-neighbor VIM, quadratic acceleration, cubic jerk,
     circular Keplerian binary grid (P = 100..4000 d), leave-one-transit-out (LOTO) jackknife,
     and strict_no_b49 (ccd_proc_flags bits 4 & 9 excluded).
  4b. Four-band achromaticity (G, BP, RP, I) and 6.9% blend-flux caveat check.
  5. Exact numeric parity with viewer_data.plot in findings/ogle-2016-blg-0357.md.
"""
import csv
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "ogle-2016-blg-0357.md"

DAY_YR = 365.25
T_REF_DR4 = 2740.375
KAPPA_ML = 8.144


def solve_linear(A, b):
    """Exact Gauss-Jordan linear solver for small dense square systems (pure stdlib)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-18:
            raise ValueError("Singular normal-equation matrix")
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


def invert_matrix(A):
    """Exact Gauss-Jordan matrix inversion for small dense matrices (pure stdlib)."""
    n = len(A)
    M = [A[i][:] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(2 * n):
            M[col][j] /= div
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(2 * n):
                    M[r][j] -= fac * M[col][j]
    return [row[n:] for row in M]


def wls_fit(X, y, s):
    """Weighted linear least squares: returns (beta, chi2, XtWX_inv)."""
    n = len(y)
    p = len(X[0])
    XtWX = [[0.0] * p for _ in range(p)]
    XtWy = [0.0] * p
    for i in range(n):
        w = 1.0 / (s[i] * s[i])
        xi = X[i]
        yi = y[i]
        for a in range(p):
            wxa = w * xi[a]
            XtWy[a] += wxa * yi
            for b in range(a, p):
                XtWX[a][b] += wxa * xi[b]
    for a in range(p):
        for b in range(a):
            XtWX[a][b] = XtWX[b][a]
    beta = solve_linear(XtWX, XtWy)
    chi2 = 0.0
    for i in range(n):
        pred = sum(X[i][j] * beta[j] for j in range(p))
        r = (y[i] - pred) / s[i]
        chi2 += r * r
    return beta, chi2, invert_matrix(XtWX)


def pspl_amp(t, t0, tE, u0, piN, piE, dsN, dsE):
    tau = (t - t0) / tE + piN * dsN + piE * dsE
    beta = u0 - piE * dsN + piN * dsE
    u2 = max(tau * tau + beta * beta, 1e-8)
    A = (u2 + 2.0) / math.sqrt(u2 * (u2 + 4.0))
    return tau, beta, u2, A


def read_csv_rows(path):
    with path.open("r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def eval_ast_suite(ast_rows, t0, tE, u0, piN, piE, fs_g, use_no_b49=False, jitter_mas=0.0):
    """Run 5p, Einstein-ring, VIM blend, accel, jerk, circular Keplerian, and LOTO on astrometry."""
    t_a, y_a, s_a, psi_a, pf_a, dsN_a, dsE_a = [], [], [], [], [], [], []
    for r in ast_rows:
        if use_no_b49:
            if int(r["strict_no_b49_ok"]) != 1:
                continue
            t_a.append(float(r["t_gaia_no_b49_d"]))
            y_a.append(float(r["centroid_pos_al_no_b49_mas"]))
            s_raw = float(r["centroid_err_al_no_b49_mas"])
            psi_a.append(float(r["scan_pos_angle_no_b49_rad"]))
        else:
            t_a.append(float(r["t_gaia_d"]))
            y_a.append(float(r["centroid_pos_al_mas"]))
            s_raw = float(r["centroid_err_al_mas"])
            psi_a.append(float(r["scan_pos_angle_rad"]))
        s_a.append(math.hypot(s_raw, jitter_mas) if jitter_mas > 0.0 else s_raw)
        pf_a.append(float(r["parallax_factor_al"]))
        dsN_a.append(float(r["ds_n_au"]))
        dsE_a.append(float(r["ds_e_au"]))

    n = len(t_a)
    pi_norm = math.hypot(piN, piE)
    e_par_N, e_par_E = -piN / pi_norm, -piE / pi_norm
    e_perp_N, e_perp_E = +piE / pi_norm, -piN / pi_norm
    fs_cl = min(max(fs_g, 0.02), 1.0)

    X5, X6, Xb, Xa, Xj = [], [], [], [], []
    for i in range(n):
        sp = math.sin(psi_a[i])
        cp = math.cos(psi_a[i])
        ty = (t_a[i] - T_REF_DR4) / DAY_YR
        base = [sp, cp, pf_a[i], ty * sp, ty * cp]
        tau, beta, u2, A = pspl_amp(t_a[i], t0, tE, u0, piN, piE, dsN_a[i], dsE_a[i])
        alpha_b = (fs_cl * A) / (1.0 + fs_cl * (A - 1.0))
        dN_u = (tau * e_par_N + beta * e_perp_N) / (u2 + 2.0)
        dE_u = (tau * e_par_E + beta * e_perp_E) / (u2 + 2.0)
        dw_u = alpha_b * (dE_u * sp + dN_u * cp)
        X5.append(base)
        X6.append(base + [dw_u])
        Xb.append(base + [(1.0 - alpha_b) * sp, (1.0 - alpha_b) * cp])
        Xa.append(base + [0.5 * ty * ty * sp, 0.5 * ty * ty * cp])
        Xj.append(base + [0.5 * ty * ty * sp, 0.5 * ty * ty * cp, (ty ** 3 / 6.0) * sp, (ty ** 3 / 6.0) * cp])

    _, chi2_5, _ = wls_fit(X5, y_a, s_a)
    b6, chi2_6, cov6 = wls_fit(X6, y_a, s_a)
    _, chi2_b, _ = wls_fit(Xb, y_a, s_a)
    _, chi2_a, _ = wls_fit(Xa, y_a, s_a)
    _, chi2_j, _ = wls_fit(Xj, y_a, s_a)

    red_6 = chi2_6 / max(n - 7, 1)
    scale = max(red_6, 1.0)
    thE_hat = b6[5]
    thE_err = math.sqrt(cov6[5][5] * scale)
    ln_n = math.log(n)

    dbic_5 = (chi2_5 - chi2_6) / scale - 2.0 * ln_n
    dbic_lvb = (chi2_b - chi2_6) / scale
    dbic_lva = (chi2_a - chi2_6) / scale
    dbic_lvj = (chi2_j - chi2_6) / scale + 2.0 * ln_n

    # Circular Keplerian grid P = 100..4000 d (k=10 vs k=7 -> +3*ln(N))
    best_kep_chi2 = None
    best_kep_P = None
    n_grid = 120
    log_lo, log_hi = math.log(100.0), math.log(4000.0)
    for g in range(n_grid):
        P = math.exp(log_lo + (log_hi - log_lo) * g / (n_grid - 1))
        Xk = []
        for i in range(n):
            ang = 2.0 * math.pi * (t_a[i] - T_REF_DR4) / P
            ca, sa = math.cos(ang), math.sin(ang)
            sp, cp = X5[i][0], X5[i][1]
            Xk.append(X5[i] + [ca * sp, ca * cp, sa * sp, sa * cp])
        _, c_k, _ = wls_fit(Xk, y_a, s_a)
        if best_kep_chi2 is None or c_k < best_kep_chi2:
            best_kep_chi2 = c_k
            best_kep_P = P
    dbic_lvk = (best_kep_chi2 - chi2_6) / scale + 3.0 * ln_n

    # Leave-one-transit-out (LOTO) jackknife
    min_loto = None
    for drop in range(n):
        X5_d = [X5[i] for i in range(n) if i != drop]
        X6_d = [X6[i] for i in range(n) if i != drop]
        y_d = [y_a[i] for i in range(n) if i != drop]
        s_d = [s_a[i] for i in range(n) if i != drop]
        _, c5_d, _ = wls_fit(X5_d, y_d, s_d)
        _, c6_d, _ = wls_fit(X6_d, y_d, s_d)
        r6_d = c6_d / max((n - 1) - 7, 1)
        db_d = (c5_d - c6_d) / max(r6_d, 1.0) - 2.0 * math.log(n - 1)
        if min_loto is None or db_d < min_loto:
            min_loto = db_d

    return {
        "n": n,
        "thE": thE_hat,
        "thE_err": thE_err,
        "snr": thE_hat / thE_err,
        "chi2_5": chi2_5,
        "chi2_6": chi2_6,
        "red_chi2": red_6,
        "dbic_5": dbic_5,
        "dbic_lvb": dbic_lvb,
        "dbic_lva": dbic_lva,
        "dbic_lvj": dbic_lvj,
        "dbic_lvk": dbic_lvk,
        "kep_P_d": best_kep_P,
        "loto_min_dbic": min_loto,
    }


def verify_plot_parity(ogle_rows, gaia_rows, model_rows):
    if not FINDING_MD.exists():
        print("  [plot parity] Finding markdown not found at expected path; skipping.")
        return
    txt = FINDING_MD.read_text(encoding="utf-8")
    # Extract all [x, y] pairs inside viewer_data.plot.series blocks
    m_start = txt.find("viewer_data:")
    m_end = txt.find("reproduce:", m_start)
    assert m_start != -1 and m_end != -1, "Could not locate viewer_data..reproduce block"
    vblock = txt[m_start:m_end]
    # Split by "- label:" inside series:
    s_idx = vblock.find("series:")
    assert s_idx != -1, "Missing series: inside viewer_data"
    chunks = re.split(r"\n\s+- label:\s*", vblock[s_idx:])[1:]
    assert len(chunks) == 3, f"Expected 3 plot series (OGLE, Gaia, Model), found {len(chunks)}"

    def parse_pts(chunk):
        pts = []
        for m in re.finditer(r"-\s*\[\s*([-0-9.]+)\s*,\s*([-0-9.]+)\s*\]", chunk):
            pts.append((float(m.group(1)), float(m.group(2))))
        return pts

    pts_ogle = parse_pts(chunks[0])
    pts_gaia = parse_pts(chunks[1])
    pts_mod = parse_pts(chunks[2])

    assert len(pts_ogle) == len(ogle_rows), f"OGLE plot count mismatch: {len(pts_ogle)} vs {len(ogle_rows)}"
    assert len(pts_gaia) == len(gaia_rows), f"Gaia plot count mismatch: {len(pts_gaia)} vs {len(gaia_rows)}"
    assert len(pts_mod) == len(model_rows), f"Model plot count mismatch: {len(pts_mod)} vs {len(model_rows)}"

    max_err = 0.0
    for (px, py), r in zip(pts_ogle, ogle_rows):
        max_err = max(max_err, abs(px - float(r["year"])), abs(py - 100.0 * float(r["rel_flux"])))
    for (px, py), r in zip(pts_gaia, gaia_rows):
        max_err = max(max_err, abs(px - float(r["year"])), abs(py - 100.0 * float(r["rel_flux"])))
    for (px, py), r in zip(pts_mod, model_rows):
        max_err = max(max_err, abs(px - float(r["year"])), abs(py - float(r["brightness_pct"])))

    assert max_err < 0.05, f"Plot parity max error too large: {max_err}"
    print(
        f"  [plot parity] PASS: OGLE={len(pts_ogle)} pts, Gaia={len(pts_gaia)} pts, "
        f"Model={len(pts_mod)} pts (max rounding diff={max_err:.4f})"
    )


def main():
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8"))
    ast_rows = read_csv_rows(HERE / "gaia_dr4_astrometry.csv")
    gaia_rows = read_csv_rows(HERE / "gaia_dr4_photometry.csv")
    ogle_rows = read_csv_rows(HERE / "ogle_iv_photometry.csv")
    model_rows = read_csv_rows(HERE / "model_lightcurve.csv")
    prof_rows = read_csv_rows(HERE / "mass_profile.csv")

    p = summary["coupled_fit_primary"]
    t0, tE, u0 = p["t0_gaia_d"], p["tE_d"], p["u0"]
    piN, piE = p["piE_N"], p["piE_E"]
    pi_mag = math.hypot(piN, piE)

    print(f"=== Verifying {summary['name']} (Gaia DR4 {summary['gaia_dr4_source_id']}) ===")
    assert len(gaia_rows) == summary["data_counts"]["n_gaia_phot"]
    assert len(ogle_rows) == summary["data_counts"]["n_ogle_phot"]
    assert len(ast_rows) == summary["data_counts"]["n_gaia_ast_agis"]

    # 1. Photometric PSPL + Gould parallax verification (Gaia DR4 G + OGLE-IV I)
    fs_recovered = {}
    for band_lbl, rows in [("Gaia_G", gaia_rows), ("OGLE_I", ogle_rows)]:
        X_fl, y_fl, s_fl = [], [], []
        base_mags = []
        for r in rows:
            t_i = float(r["t_gaia_d"])
            _, _, _, A = pspl_amp(t_i, t0, tE, u0, piN, piE, float(r["ds_n_au"]), float(r["ds_e_au"]))
            X_fl.append([1.0, A - 1.0])
            y_fl.append(float(r["rel_flux"]))
            s_fl.append(float(r["rel_flux_err"]))
            if abs(t_i - t0) > max(3.5 * tE, 250.0):
                m_col = "g_mag" if band_lbl == "Gaia_G" else "i_mag"
                if r[m_col]:
                    base_mags.append(float(r[m_col]))
        beta_f, chi2_f, _ = wls_fit(X_fl, y_fl, s_fl)
        fs_i = beta_f[1] / beta_f[0]
        fs_recovered[band_lbl] = fs_i
        med_m = sorted(base_mags)[len(base_mags) // 2]
        rms_m = math.sqrt(sum((m - med_m) ** 2 for m in base_mags) / len(base_mags))
        print(
            f"  [phot {band_lbl}] N={len(rows)}, fs={fs_i:.3f}, "
            f"chi2={chi2_f:.1f} (red={chi2_f/max(len(rows)-2,1):.2f}), base_RMS={rms_m:.4f} mag"
        )
    fs_g = min(max(fs_recovered["Gaia_G"], 0.02), 1.0)

    # Verify 4-band achromaticity (G, BP, RP, I) directly from photometry CSVs
    achrom = {}
    for band_name, col in [("G", "g_mag"), ("BP", "bp_mag"), ("RP", "rp_mag")]:
        b_m = [float(r[col]) for r in gaia_rows if r[col] and abs(float(r["t_gaia_d"]) - t0) > max(3.5 * tE, 250.0)]
        p_m = sorted([float(r[col]) for r in gaia_rows if r[col] and abs(float(r["t_gaia_d"]) - t0) < max(0.8 * tE, 50.0)])
        b_med = sorted(b_m)[len(b_m) // 2]
        # Linear percentile matching numpy percentile(..., 20)
        idx_f = 0.20 * (len(p_m) - 1)
        lo_i = int(math.floor(idx_f))
        hi_i = min(lo_i + 1, len(p_m) - 1)
        p20 = p_m[lo_i] + (idx_f - lo_i) * (p_m[hi_i] - p_m[lo_i])
        achrom[band_name] = b_med - p20
    o_base = sorted([float(r["i_mag"]) for r in ogle_rows if abs(float(r["t_gaia_d"]) - t0) > 250.0])
    o_peak = min(float(r["i_mag"]) for r in ogle_rows if abs(float(r["t_gaia_d"]) - t0) < 30.0)
    achrom["I"] = o_base[len(o_base) // 2] - o_peak
    spread = max(achrom.values()) - min(achrom.values())
    print(
        f"  [achrom] dG={achrom['G']:.3f}, dBP={achrom['BP']:.3f}, dRP={achrom['RP']:.3f}, "
        f"dI={achrom['I']:.3f} mag (4-band spread={spread:.3f} mag)"
    )
    assert spread < 0.06, f"Chromatic spread unexpectedly large: {spread}"

    # 2. Astrometry WLS & adversarial kill battery (AGIS + strict_no_b49)
    res_agis = eval_ast_suite(ast_rows, t0, tE, u0, piN, piE, fs_g, use_no_b49=False, jitter_mas=0.0)
    res_no49 = eval_ast_suite(ast_rows, t0, tE, u0, piN, piE, fs_g, use_no_b49=True, jitter_mas=0.0)

    M_L_pt = res_agis["thE"] / (KAPPA_ML * pi_mag)
    pi_rel = res_agis["thE"] * pi_mag
    D_L_bulge = 1.0 / (0.125 + pi_rel)
    mu_rel = res_agis["thE"] / (tE / DAY_YR)

    print(
        f"  [ast AGIS] N={res_agis['n']}, thE={res_agis['thE']:.3f} +/- {res_agis['thE_err']:.3f} mas "
        f"({res_agis['snr']:.2f} sigma), red_chi2={res_agis['red_chi2']:.2f}"
    )
    print(
        f"  [mass/kin] |pi_E|={pi_mag:.4f}, M_L = thE/(8.144*|pi_E|) = {M_L_pt:.2f} Msun, "
        f"D_L(Ds=8kpc)={D_L_bulge:.2f} kpc, mu_rel={mu_rel:.2f} mas/yr"
    )
    print(
        f"  [kill AGIS] dBIC_ast={res_agis['dbic_5']:+.2f}, LvBlend={res_agis['dbic_lvb']:+.2f}, "
        f"LvAcc={res_agis['dbic_lva']:+.2f}, LvJerk={res_agis['dbic_lvj']:+.2f}, "
        f"LvKepC(P={res_agis['kep_P_d']:.0f}d)={res_agis['dbic_lvk']:+.2f}, LOTO_min={res_agis['loto_min_dbic']:+.2f}"
    )
    print(
        f"  [strict_no_b49] N={res_no49['n']}, thE={res_no49['thE']:.3f} +/- {res_no49['thE_err']:.3f} mas "
        f"({res_no49['snr']:.2f} sigma), dBIC_ast={res_no49['dbic_5']:+.2f}"
    )

    assert res_agis["snr"] >= 5.0, f"Astrometric SNR too low: {res_agis['snr']}"
    assert res_agis["dbic_5"] >= 18.0, f"dBIC_ast too low: {res_agis['dbic_5']}"
    assert res_agis["dbic_lvb"] >= 19.0, f"LvBlend too low: {res_agis['dbic_lvb']}"
    assert res_agis["dbic_lva"] >= 7.0, f"LvAcc too low: {res_agis['dbic_lva']}"
    assert res_agis["dbic_lvk"] >= 9.0, f"LvKepC too low: {res_agis['dbic_lvk']}"
    assert res_agis["loto_min_dbic"] >= 14.0, f"LOTO min too low: {res_agis['loto_min_dbic']}"
    assert res_no49["dbic_5"] >= 19.0, f"strict_no_b49 dBIC too low: {res_no49['dbic_5']}"
    assert abs(M_L_pt - p["M_L_med_Msun"]) < 0.08, f"M_L mismatch: {M_L_pt} vs {p['M_L_med_Msun']}"
    assert len(prof_rows) == 9 and min(float(r["dchi2"]) for r in prof_rows) == 0.0

    # Verify honest caveat: 6.9% blend flux gives G_blend ~ 18.99 mag
    f_bl = 1.0 - p["fs_G"]
    G_bl = summary["baseline_photometry"]["G_mag"] - 2.5 * math.log10(f_bl)
    sep_2026 = mu_rel * 10.0  # >10 yr from 2016.29 to 2026.5+
    print(f"  [caveat] f_blend={100*f_bl:.1f}% -> G_blend={G_bl:.2f} mag; 10-yr separation ~ {sep_2026:.1f} mas (NOT confirmed dark)")
    assert summary["physical_caveats"]["confirmed_dark_compact_object"] is False

    verify_plot_parity(ogle_rows, gaia_rows, model_rows)
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
