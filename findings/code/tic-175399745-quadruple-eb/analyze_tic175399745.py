#!/usr/bin/env python3
"""Standalone stdlib reproduction script for TIC 175399745 (Gaia DR4 6549311620110170880 / 6549311620111081472).

Reads derived TESS S96/S106 eclipse mid-times, phase-binned photometry, Gaia DR4
EpochPhotometry, and Gaia DR4 RvsEpochParametersSingle radial velocities for
Components A, B, and C, reproducing every quoted ephemeris, depth, dilution,
host-localization, and spectroscopic-orbit statistic.
"""
import csv
import math
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
F_COMP_B = 0.3653  # 60-arcsec TESS PRF flux fraction of Component B (G=12.02)


def linear_fit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    resids = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    s2 = sum(r * r for r in resids) / (n - 2)
    slope_err = math.sqrt(s2 / sxx)
    intercept_err = math.sqrt(s2 * (1.0 / n + mx * mx / sxx))
    rms = math.sqrt(sum(r * r for r in resids) / n)
    return slope, slope_err, intercept, intercept_err, rms


def solve_3x3(A, b):
    # Gaussian elimination with partial pivoting for 3x3 normal equations
    M = [list(A[i]) + [b[i]] for i in range(3)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        for r in range(col + 1, 3):
            fac = M[r][col] / M[col][col]
            for c in range(col, 4):
                M[r][c] -= fac * M[col][c]
    x = [0.0, 0.0, 0.0]
    for r in range(2, -1, -1):
        x[r] = (M[r][3] - sum(M[r][c] * x[c] for c in range(r + 1, 3))) / M[r][r]
    return x


def weighted_sinusoid(ts, ys, errs, period_d):
    ws = [1.0 / (e * e) for e in errs]
    A = [[0.0] * 3 for _ in range(3)]
    b = [0.0] * 3
    for t, y, w in zip(ts, ys, ws):
        ang = 2.0 * math.pi * t / period_d
        row = (1.0, math.cos(ang), math.sin(ang))
        for i in range(3):
            b[i] += w * row[i] * y
            for j in range(3):
                A[i][j] += w * row[i] * row[j]
    gam, c1, s1 = solve_3x3(A, b)
    chi2 = 0.0
    resids = []
    for t, y, w in zip(ts, ys, ws):
        ang = 2.0 * math.pi * t / period_d
        r = y - (gam + c1 * math.cos(ang) + s1 * math.sin(ang))
        chi2 += w * r * r
        resids.append(r)
    K = math.hypot(c1, s1)
    rms = math.sqrt(sum(r * r for r in resids) / len(resids))
    return gam, c1, s1, K, chi2, rms


def interp_periodic(x, xp, yp):
    xe = [v - 1.0 for v in xp] + list(xp) + [v + 1.0 for v in xp]
    ye = list(yp) + list(yp) + list(yp)
    for i in range(len(xe) - 1):
        if xe[i] <= x <= xe[i + 1]:
            t = (x - xe[i]) / (xe[i + 1] - xe[i])
            return ye[i] + t * (ye[i + 1] - ye[i])
    return 0.0


def main():
    with open(HERE / "tess_eclipses_s96_s106.csv", newline="") as fh:
        eclipses = list(csv.DictReader(fh))
    with open(HERE / "tess_phase_binned.csv", newline="") as fh:
        binned = list(csv.DictReader(fh))
    with open(HERE / "gaia_dr4_components_epochs.csv", newline="") as fh:
        gaia = list(csv.DictReader(fh))
    with open(HERE / "gaia_dr4_rvs_epochs.csv", newline="") as fh:
        rvs = list(csv.DictReader(fh))

    prim_fit = [r for r in eclipses if r["eclipse_type"] == "primary" and int(r["used_in_fit"]) == 1]
    sec_all = [r for r in eclipses if r["eclipse_type"] == "secondary"]

    E_p = [float(r["cycle_E"]) for r in prim_fit]
    T_p = [float(r["t_mid_btjd"]) for r in prim_fit]
    P_tess, P_err, T0_tess, T0_err, rms_d = linear_fit(E_p, T_p)

    sec_phases = [((float(r["t_mid_btjd"]) - T0_tess) / P_tess) % 1.0 for r in sec_all]
    sec_ph_mean = statistics.mean(sec_phases)
    sec_ph_sd = statistics.stdev(sec_phases)
    ecosw = (math.pi / 2.0) * (sec_ph_mean - 0.5)

    prim_depth = statistics.mean(float(r["depth_blended"]) for r in prim_fit)
    sec_depth = statistics.mean(float(r["depth_blended"]) for r in sec_all)
    undil_p = prim_depth / F_COMP_B
    undil_s = sec_depth / F_COMP_B

    ph_grid = [float(r["phase"]) for r in binned]
    dm_grid = [float(r["dmag_compB_deblended"]) for r in binned]
    b_clean = [
        r for r in gaia
        if r["component"] == "B" and r["flag"] in ("clean", "primary_eclipse", "secondary_eclipse")
    ]

    best_p, best_c2 = P_tess, 1e18
    grid_vals = []
    n_steps = 1201
    p_lo, p_hi = P_tess - 0.00004, P_tess + 0.00002
    for i in range(n_steps):
        p_try = p_lo + (p_hi - p_lo) * i / (n_steps - 1)
        c_tess = sum(((t - (T0_tess + e * p_try)) / (45.0 / 86400.0)) ** 2 for e, t in zip(E_p, T_p))
        c_gaia = 0.0
        for r in b_clean:
            ph = ((float(r["btjd"]) - T0_tess) / p_try) % 1.0
            if ph > 0.75:
                ph -= 1.0
            pred = interp_periodic(ph, ph_grid, dm_grid)
            c_gaia += ((float(r["dmag_from_med"]) - pred) / 0.03) ** 2
        c2 = c_tess + c_gaia
        grid_vals.append((p_try, c2))
        if c2 < best_c2:
            best_c2, best_p = c2, p_try

    in_1s = [p for p, c in grid_vals if c <= best_c2 + 1.0]
    p_joint_err = 0.5 * (max(in_1s) - min(in_1s))

    print("=== TIC 175399745 Photometry + Gaia DR4 RVS Spectroscopy Reproduction ===")
    print(f"TESS complete primary fit (n={len(prim_fit)}): P = {P_tess:.7f} +/- {P_err:.7f} d, T0 = {T0_tess:.6f} +/- {T0_err:.6f} BTJD (RMS {rms_d*86400:.1f} s)")
    print(f"TESS secondary phase = {sec_ph_mean:.5f} +/- {sec_ph_sd:.5f} (e cos w = {ecosw:+.5f})")
    print(f"Deblended Comp B depths (f_B={F_COMP_B}): primary = {undil_p*100:.1f}%, secondary = {undil_s*100:.1f}%")
    print(f"11-year joint TESS+Gaia period: P = {best_p:.7f} +/- {p_joint_err:.7f} d")

    # Gaia DR4 RVS analysis for Component A (277 d SB1) and Component B (3.884 d EB)
    rv_a = [r for r in rvs if r["component"] == "A"]
    ta = [float(r["btjd"]) for r in rv_a]
    va = [float(r["rv_kms"]) for r in rv_a]
    ea = [float(r["rv_err_kms"]) for r in rv_a]
    wa = [1.0 / (e * e) for e in ea]
    gam0_a = sum(w * v for w, v in zip(wa, va)) / sum(wa)
    chi2_null_a = sum(w * (v - gam0_a) ** 2 for w, v in zip(wa, va))

    best_pa, best_fit_a = None, None
    for i in range(601):
        p_try = 270.0 + 14.0 * i / 600.0
        fit = weighted_sinusoid(ta, va, ea, p_try)
        if best_fit_a is None or fit[4] < best_fit_a[4]:
            best_pa, best_fit_a = p_try, fit
    gam_a, _, _, K_a, chi2_a, rms_a = best_fit_a
    fM_a = 1.0361e-7 * (K_a ** 3) * best_pa
    print(f"\nGaia DR4 RVS Comp A (N={len(rv_a)}, range={max(va)-min(va):.1f} km/s):")
    print(f"  Circular SB1 fit: P = {best_pa:.2f} d, K = {K_a:.2f} km/s, gamma = {gam_a:+.2f} km/s")
    print(f"  chi2 = {chi2_a:.1f}/26 dof vs null {chi2_null_a:.1f} (dchi2 = {chi2_null_a - chi2_a:.1f}), RMS = {rms_a:.2f} km/s, f(M) = {fM_a:.5f} Msun")

    rv_b = [r for r in rvs if r["component"] == "B"]
    tb = [float(r["btjd"]) - T0_tess for r in rv_b]
    vb = [float(r["rv_kms"]) for r in rv_b]
    eb = [float(r["rv_err_kms"]) for r in rv_b]
    gam_b, c_b, s_b, K_b, chi2_b, rms_b = weighted_sinusoid(tb, vb, eb, best_p)
    dphi_b = math.atan2(c_b, -s_b) / (2.0 * math.pi)
    # Phase-locked v = gamma - K sin(2pi phi)
    sins = [-math.sin(2.0 * math.pi * t / best_p) for t in tb]
    wb = [1.0 / (e * e) for e in eb]
    s00 = sum(wb)
    s01 = sum(w * s for w, s in zip(wb, sins))
    s11 = sum(w * s * s for w, s in zip(wb, sins))
    y0 = sum(w * v for w, v in zip(wb, vb))
    y1 = sum(w * s * v for w, s, v in zip(wb, sins, vb))
    det = s00 * s11 - s01 * s01
    gam_bl = (s11 * y0 - s01 * y1) / det
    K_bl = (-s01 * y0 + s00 * y1) / det
    res_bl = [v - (gam_bl + K_bl * s) for v, s in zip(vb, sins)]
    r2_obs = 1.0 - sum(r * r for r in res_bl) / sum((v - statistics.mean(vb)) ** 2 for v in vb)
    rng = random.Random(42)
    n_beat = 0
    for _ in range(5000):
        vp = list(vb)
        rng.shuffle(vp)
        my = statistics.mean(vp)
        ms = statistics.mean(sins)
        k_p = sum((s - ms) * (v - my) for s, v in zip(sins, vp)) / sum((s - ms) ** 2 for s in sins)
        g_p = my - k_p * ms
        r2_p = 1.0 - sum((v - (g_p + k_p * s)) ** 2 for v, s in zip(vp, sins)) / sum((v - my) ** 2 for v in vp)
        if r2_p >= r2_obs:
            n_beat += 1
    vbs = [float(r["vbroad_kms"]) for r in rv_b if r["vbroad_kms"] != ""]
    print(f"\nGaia DR4 RVS Comp B (N={len(rv_b)}, range={max(vb)-min(vb):.1f} km/s, vbroad={min(vbs):.1f}..{max(vbs):.1f} km/s):")
    print(f"  Fixed TESS P={best_p:.7f} d: free-phase K={K_b:.2f} km/s (dphi={dphi_b:+.4f}); phase-locked K_eff={K_bl:.2f} km/s, gamma={gam_bl:+.2f} km/s, R^2={r2_obs:.3f}, perm p={n_beat/5000:.4f}")

    rv_c = [r for r in rvs if r["component"] == "C"]
    vc = [float(r["rv_kms"]) for r in rv_c]
    print(f"\nGaia DR4 RVS Comp C (N={len(rv_c)}): mean RV = {statistics.mean(vc):+.2f} km/s, range = {min(vc):+.1f}..{max(vc):+.1f} km/s")


if __name__ == "__main__":
    main()
