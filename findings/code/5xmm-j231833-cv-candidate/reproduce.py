#!/usr/bin/env python3
"""Offline verification script for 5XMM J231833.9-364930 / Gaia DR4 6550179890699442816."""
import csv
import json
import math
import pathlib
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def main():
    d = json.loads((HERE / "summary_data.json").read_text())
    xm = d["target"]
    gd = d["gaia_dr4"]
    bs = d["boresight_control"]

    # 1. Astrometric match with proper-motion propagation (J2017.5 -> 2022.9347) and field boresight
    dt_yr = xm["xmm_epoch_yr"] - gd["ref_epoch"]
    cosd = math.cos(math.radians(gd["dec_deg"]))
    dra_raw = (gd["ra_deg"] - xm["xmm_ra_deg"]) * 3600.0 * cosd
    ddec_raw = (gd["dec_deg"] - xm["xmm_dec_deg"]) * 3600.0
    sep_raw = math.hypot(dra_raw, ddec_raw)

    dra_pm = dra_raw + (gd["pmra_mas_yr"] * dt_yr) / 1000.0
    ddec_pm = ddec_raw + (gd["pmdec_mas_yr"] * dt_yr) / 1000.0
    sep_pm = math.hypot(dra_pm, ddec_pm)

    dra_corr = dra_pm - bs["median_dra_gaia_minus_xmm_arcsec"]
    ddec_corr = ddec_pm - bs["median_ddec_gaia_minus_xmm_arcsec"]
    sep_corr = math.hypot(dra_corr, ddec_corr)

    # 2. Poisson chance-alignment probabilities inside r = 15 arcmin
    area_arcsec2 = math.pi * (bs["field_radius_arcmin"] * 60.0) ** 2
    rho_all = bs["n_gaia_all_15arcmin"] / area_arcsec2
    rho_wd = bs["n_gaia_wd_15arcmin"] / area_arcsec2
    for lbl, r_as in [("boresight+PM (0.36\")", sep_corr), ("PM-only (1.09\")", sep_pm), ("raw (1.26\")", sep_raw)]:
        p_all = 1.0 - math.exp(-math.pi * r_as**2 * rho_all)
        p_wd = 1.0 - math.exp(-math.pi * r_as**2 * rho_wd)
        print(f"Match {lbl:22s}: sep={r_as:.3f}\" | P_any={p_all:.2e} | P_wd={p_wd:.2e}")

    # 3. Distance, M_G, X-ray luminosity, and Fx/Fopt
    plx = gd["parallax_mas"]
    plx_e = gd["parallax_err_mas"]
    d_pc = 1000.0 / plx
    d_lo = 1000.0 / (plx + plx_e)
    d_hi = 1000.0 / (plx - plx_e)
    mg = gd["phot_g_mean_mag"] + 5.0 * math.log10(plx / 100.0)
    fx_sum = sum(xm["xmm_bands_erg_cm2_s"].values())
    d_cm = d_pc * 3.085677581e18
    lx = 4.0 * math.pi * d_cm**2 * fx_sum
    # Optical flux proxy in Gaia G band (zero-point F_0 ~ 2.50e-5 erg/cm^2/s over G passband)
    f_opt = 2.50e-5 * 10.0 ** (-0.4 * gd["phot_g_mean_mag"])
    fx_fopt = fx_sum / f_opt
    print(f"Distance: d={d_pc:.1f} (+{d_hi-d_pc:.1f}/-{d_pc-d_lo:.1f}) pc | M_G={mg:.2f} | BP-RP={gd['bp_rp']:.3f}")
    print(f"X-ray: Fx(0.2-12 keV)={fx_sum:.2e} erg/cm2/s | Lx={lx:.2e} erg/s | Fx/Fopt={fx_fopt:.2f}")
    print(f"Hardness: ep_5(4.5-12 keV)/Fx_sum = {xm['xmm_bands_erg_cm2_s']['ep_5_4.5_12.0']/fx_sum:.2f} | fvar={xm['xmm_fvar']:.3f}+/-{xm['xmm_fvar_err']:.3f}")

    # 4. Gaia DR4 EPOCH_PHOTOMETRY real-variability test (constant-flux chi2 & yearly drift)
    with (HERE / "gaia_dr4_epoch_photometry.csv").open() as f:
        rows = list(csv.DictReader(f))
    t = np.array([float(r["g_obs_time"]) for r in rows if r.get("g_mag") and r.get("g_flux_error")])
    g = np.array([float(r["g_mag"]) for r in rows if r.get("g_mag") and r.get("g_flux_error")])
    fl = np.array([float(r["g_flux"]) for r in rows if r.get("g_mag") and r.get("g_flux_error")])
    fe = np.array([float(r["g_flux_error"]) for r in rows if r.get("g_mag") and r.get("g_flux_error")])
    w = 1.0 / fe**2
    fl_mean = float(np.sum(w * fl) / np.sum(w))
    chi2 = float(np.sum(((fl - fl_mean) / fe) ** 2))
    dof = len(fl) - 1
    med_merr = float(np.median(1.085736 * fe / fl))
    mid = np.median(t)
    print(f"Gaia DR4 EP: n={len(g)}, G={g.min():.3f}..{g.max():.3f} (dG={g.max()-g.min():.3f}), std={g.std():.4f}, med_err={med_merr:.4f}")
    print(f"Constant-flux chi2 = {chi2:.1f} / {dof} (rchi2 = {chi2/dof:.2f}) | half1 medG={np.median(g[t<mid]):.3f}, half2 medG={np.median(g[t>=mid]):.3f}")

    # 5. Composite UV/optical + NIR excess diagnostic
    sed = d["sed_photometry"]
    print(f"SED colors: NUV-g={sed['GALEX_NUV_mag'][0]-sed['SMSS_g_psf'][0]:+.2f}, g-i={sed['SMSS_g_psf'][0]-sed['SMSS_i_psf'][0]:+.2f} (blue WD), "
          f"i-J={sed['SMSS_i_psf'][0]-sed['VHS_J_pmag'][0]:+.2f}, J-Ks={sed['VHS_J_pmag'][0]-sed['VHS_Ks_pmag'][0]:+.2f} (NIR excess)")


if __name__ == "__main__":
    main()
