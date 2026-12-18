#!/usr/bin/env python3
"""Standalone stdlib reproduction script for TIC 175399745 (Gaia DR4 6549311620110170880).

Reads derived TESS S96/S106 eclipse mid-times, phase-binned photometry, and
Gaia DR4 EpochPhotometry for Components A, B, and C, reproducing every quoted
ephemeris, depth, dilution, and host-localization statistic.
"""
import csv
import math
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


def interp_periodic(x, xp, yp):
    # xp sorted in [-0.25, 0.75)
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
    prim_fwhm = statistics.mean(float(r["fwhm_hr"]) for r in prim_fit)
    sec_fwhm = statistics.mean(float(r["fwhm_hr"]) for r in sec_all)

    undil_p = prim_depth / F_COMP_B
    undil_s = sec_depth / F_COMP_B
    undil_p_mag = -2.5 * math.log10(1.0 - undil_p)
    undil_s_mag = -2.5 * math.log10(1.0 - undil_s)

    # Profile-matched 11-year joint period (TESS primaries + clean Gaia DR4 Comp B epochs)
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

    # Component A/B/C summary
    print("=== TIC 175399745 (Gaia DR4 6549311620110170880) Reproduction ===")
    print(f"TESS complete primary fit (n={len(prim_fit)}): P = {P_tess:.7f} +/- {P_err:.7f} d")
    print(f"TESS T0 = {T0_tess:.6f} +/- {T0_err:.6f} BTJD (RMS = {rms_d * 86400.0:.1f} s)")
    print(f"TESS secondary phase = {sec_ph_mean:.5f} +/- {sec_ph_sd:.5f} (e cos w = {ecosw:+.5f})")
    print(f"Blended depths: primary = {prim_depth*100:.2f}% (FWHM {prim_fwhm:.2f} hr), secondary = {sec_depth*100:.2f}% (FWHM {sec_fwhm:.2f} hr)")
    print(f"Deblended Comp B (f_B={F_COMP_B}): primary = {undil_p*100:.1f}% ({undil_p_mag:.3f} mag), secondary = {undil_s*100:.1f}% ({undil_s_mag:.3f} mag)")
    print(f"11-year joint TESS+Gaia period: P = {best_p:.7f} +/- {p_joint_err:.7f} d (chi2 = {best_c2:.1f})")

    for comp in ("A", "B", "C"):
        rows = [r for r in gaia if r["component"] == comp]
        dmags = [float(r["dmag_from_med"]) for r in rows]
        n_dim = sum(1 for d in dmags if d > 0.12)
        n_brt = sum(1 for d in dmags if d < -0.15)
        print(f"Gaia Comp {comp}: N={len(rows)}, std={statistics.stdev(dmags):.4f} mag, n_dim(>0.12)={n_dim}, n_bright(<-0.15)={n_brt}")

    print("\nComponent B Gaia DR4 eclipse transits vs. TESS deblended profile:")
    for r in b_clean:
        if r["flag"] != "clean":
            ph = ((float(r["btjd"]) - T0_tess) / best_p) % 1.0
            if ph > 0.75:
                ph -= 1.0
            pred = interp_periodic(ph, ph_grid, dm_grid)
            print(f"  {r['flag']:18s} BTJD={float(r['btjd']):10.5f}  phase={ph:+.5f}  obs_dG={float(r['dmag_from_med']):+.4f}  TESS_pred={pred:+.4f}")


if __name__ == "__main__":
    main()
