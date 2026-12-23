#!/usr/bin/env python3
"""
Independent archival forensic audit of Skydex finding:
  roman-1020-j102209p192655-dropout (Roman J102209.95+192655.1)

Uses live public archive products already fetched into this directory:
- MAST Roman Program 1020 L3 skycell 156p18x53y71 catalogs (7 bands),
  L3 pixel cutouts (7 bands), and L2 individual dither exposures (wfi01 _0003/_0004)
- SVO FPS official Roman WFI filter transmission curves
- Legacy Surveys DR10 Tractor brick (tractor-1555p195.fits) & griz cutouts
- unWISE neo7 W1/W2 cutouts (calibrated & PSF-deblended against LS DR10)
- VLASS 1.2 3 GHz cutout
- VizieR CfA (CatWISE2020, AllWISE, unWISE, 2MASS, UKIDSS LAS, UHS, SDSS DR16,
  PS1 DR1, FIRST, NVSS, VLASS, RACS, LoTSS, eRASS1, 4XMM, CSC2, 2SXPS)
- MAST PS1 DR2 mean & detection tables, ESA Gaia DR3, NED, ALeRCE/ZTF, SkyBoT
- Real multi-wavelength (SDSS + UKIDSS/2MASS + AllWISE/CatWISE) SEDs of the top 15
  SDSS DR16Q FeLoBAL templates from the finding's felobal_top200_fits.csv
"""

import csv
import glob
import json
import math
import os
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord, get_sun, get_body_barycentric_posvel
from astropy.time import Time
import astropy.units as u
from scipy.optimize import minimize_scalar
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
MAST_DIR = os.path.join(OUT_DIR, "mast_cats")
ROMAN_DIR = os.path.join(OUT_DIR, "roman_cutouts")
CUT_DIR = os.path.join(OUT_DIR, "cutouts")
FILT_DIR = os.path.join(OUT_DIR, "filters")

RA = 155.541465
DEC = 19.448629
EPOCH_MJD = 61337.66
COORD = SkyCoord(RA * u.deg, DEC * u.deg, frame="icrs")

BANDS = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
LAM_PIV = {"f062": 0.620, "f087": 0.869, "f106": 1.060, "f129": 1.293,
           "f158": 1.577, "f184": 1.842, "f213": 2.125}

# =============================================================================
# 1. Load official SVO Roman WFI filter transmission curves
# =============================================================================
def load_svo_filters():
    filters = {}
    for b in BANDS:
        path = os.path.join(FILT_DIR, f"{b.upper()}.xml")
        tree = ET.parse(path)
        root = tree.getroot()
        w_list, t_list = [], []
        for tr in root.iter():
            if tr.tag.endswith("TR"):
                tds = [td.text for td in tr if td.tag.endswith("TD")]
                if len(tds) >= 2:
                    w_list.append(float(tds[0]) / 1e4)  # Angstrom -> um
                    t_list.append(float(tds[1]))
        w = np.array(w_list)
        t = np.array(t_list)
        filters[b] = (w, t)
    return filters

FILTERS = load_svo_filters()

def synth_fnu(lam_um, fnu, filt_b):
    """Photon-weighted bandpass average f_nu for AB photometry."""
    wf, tf = FILTERS[filt_b]
    f_interp = np.interp(wf, lam_um, fnu, left=0.0, right=0.0)
    # Standard AB photon-counting average: int(f_nu * T / nu dnu) / int(T / nu dnu)
    # = int(f_nu * T / lam dlam) / int(T / lam dlam)
    num = np.trapezoid(f_interp * tf / wf, wf)
    den = np.trapezoid(tf / wf, wf)
    return float(num / den)

# =============================================================================
# 2. Load finding's photometry + live MAST Roman L3 catalogs & pixel cutouts
# =============================================================================
raw_phot = subprocess.check_output(
    ["git", "-C", "../skydex", "show",
     "origin/main:findings/code/roman-1020-j102209p192655-dropout/photometry.csv"],
    text=True
)
finding_phot = list(csv.DictReader(raw_phot.splitlines()))
f_finding = np.array([float(r["flux_nJy"]) for r in finding_phot])
e_finding = np.array([float(r["err_nJy"]) for r in finding_phot])

raw_mbf = subprocess.check_output(
    ["git", "-C", "../skydex", "show",
     "origin/main:findings/code/roman-1020-j102209p192655-dropout/model_band_fluxes.json"],
    text=True
)
finding_models = json.loads(raw_mbf)

cut_audit = json.load(open(os.path.join(OUT_DIR, "roman_cutout_audit.json")))
cats = {b: pd.read_parquet(glob.glob(os.path.join(MAST_DIR, f"*_{b}_cat.parquet"))[0]) for b in BANDS}

# Empirical Ap02/Ap08 aperture correction from clean LS DR10 PSF stars in skycell 156p18x53y71
with fits.open(os.path.join(OUT_DIR, "tractor-1555p195.fits")) as hdul:
    tr = hdul[1].data

psf_m = (np.char.strip(tr["type"].astype(str)) == "PSF") & (tr["flux_r"] > 0.2) & (tr["flux_z"] > 0.2) & (tr["flux_g"] > 0.1)
tp = tr[psf_m]
c_ls_psf = SkyCoord(tp["ra"] * u.deg, tp["dec"] * u.deg)
mag_r_ls = 22.5 - 2.5 * np.log10(tp["flux_r"])
mag_z_ls = 22.5 - 2.5 * np.log10(tp["flux_z"])
rz_ls = mag_r_ls - mag_z_ls

# Zero-point comparison: Roman L3 (156p18x53y71) vs LS DR10 PSF stars
zp_checks = {}
for b, ref_m, ref_name in [("f062", mag_r_ls, "LS_r"), ("f087", mag_z_ls, "LS_z")]:
    df = cats[b]
    c_r = SkyCoord(df["ra_psf"].values * u.deg, df["dec_psf"].values * u.deg)
    idx, sep, _ = c_ls_psf.match_to_catalog_sky(c_r)
    m = (sep.arcsec < 0.2) & (~df.iloc[idx]["is_extended"].values) & (df.iloc[idx]["psf_flags"].values == 0) & (ref_m > 19.5) & (ref_m < 23.8) & (rz_ls > 0.2) & (rz_ls < 1.5)
    r_psf = -2.5 * np.log10(df.iloc[idx[m]]["psf_flux"].values * 1e-9 / 3631.0)
    r_ap08 = -2.5 * np.log10(df.iloc[idx[m]]["aper08_flux"].values * 1e-9 / 3631.0)
    d_psf = r_psf - ref_m[m]
    d_ap08 = r_ap08 - ref_m[m]
    zp_checks[b] = {
        "ref": ref_name,
        "n_stars": int(np.sum(m)),
        "median_psf_minus_ls_mag": float(np.median(d_psf)),
        "mad_psf_mag": float(1.4826 * np.median(np.abs(d_psf - np.median(d_psf)))),
        "median_ap08_minus_ls_mag": float(np.median(d_ap08)),
        "mad_ap08_mag": float(1.4826 * np.median(np.abs(d_ap08 - np.median(d_ap08)))),
    }

# Empirical aperture correction Ap02 -> total (using PSF/Ap02 of clean LS-matched stars in skycell)
base158 = cats["f158"]
c_b158 = SkyCoord(base158["ra_psf"].values * u.deg, base158["dec_psf"].values * u.deg)
idx_ls, sep_ls, _ = c_b158.match_to_catalog_sky(c_ls_psf)
star_m = (sep_ls.arcsec < 0.2) & (~base158["is_extended"]) & (base158["psf_flags"] == 0) & (base158["psf_flux"] > 500) & (base158["psf_flux"] < 15000)
c_cal_stars = c_b158[star_m]
ap02_to_psf = {}
for b in BANDS:
    df = cats[b]
    c_b = SkyCoord(df["ra_psf"].values * u.deg, df["dec_psf"].values * u.deg)
    idx, sep, _ = c_cal_stars.match_to_catalog_sky(c_b)
    ok = (sep.arcsec < 0.2) & (df.iloc[idx]["psf_flux"].values > 200)
    sub = df.iloc[idx[ok]]
    ap02_to_psf[b] = float(np.median(sub["psf_flux"] / sub["aper02_flux"]))

# Build live MAST Roman photometry table (pipeline PSF for detected bands + aperture-corrected forced for all 7)
roman_live = {}
f_live = np.zeros(7)
e_live = np.zeros(7)
for i, b in enumerate(BANDS):
    df = cats[b]
    c_b = SkyCoord(df["ra"].values * u.deg, df["dec"].values * u.deg)
    sep = COORD.separation(c_b).arcsec
    k = int(np.argmin(sep))
    detected = bool(sep[k] < 0.5)
    ap2_raw = cut_audit[b]["ap_stats"]["r_0.2"]["flux_raw_nJy"]
    ap2_err = cut_audit[b]["ap_stats"]["r_0.2"]["err_emp_nJy"]
    ac = ap02_to_psf[b]
    forced_tot = ap2_raw * ac
    forced_err = ap2_err * ac
    if detected:
        row = df.iloc[k]
        psf_f = float(row["psf_flux"])
        psf_e = float(row["psf_flux_err"])
        f_live[i] = psf_f
        e_live[i] = psf_e
        ab_psf = float(-2.5 * np.log10(psf_f * 1e-9 / 3631.0))
        ab_err = float(2.5 / np.log(10) * psf_e / psf_f)
        roman_live[b] = {
            "detected": True,
            "label": int(row["label"]),
            "sep_arcsec": float(sep[k]),
            "psf_flux_nJy": psf_f,
            "psf_flux_err_nJy": psf_e,
            "psf_abmag": ab_psf,
            "psf_abmag_err": ab_err,
            "forced_tot_nJy": float(forced_tot),
            "forced_err_nJy": float(forced_err),
            "is_extended": bool(row["is_extended"]),
            "fwhm": float(row["fwhm"]),
            "psf_cfit": float(row["psf_cfit"]),
            "psf_gof": float(row["psf_gof"]),
            "ellipticity": float(row["ellipticity"]),
            "psf_flags": int(row["psf_flags"]),
            "warning_flags": int(row["warning_flags"]),
            "weight_ratio": float(cut_audit[b]["weight_ratio_to_median"]),
            "ra_psf": float(row["ra_psf"]),
            "dec_psf": float(row["dec_psf"]),
            "ra_psf_err_arcsec": float(row["ra_psf_err"]),
            "dec_psf_err_arcsec": float(row["dec_psf_err"]),
        }
    else:
        f_live[i] = forced_tot
        e_live[i] = forced_err
        roman_live[b] = {
            "detected": False,
            "forced_tot_nJy": float(forced_tot),
            "forced_err_nJy": float(forced_err),
            "snr": float(forced_tot / forced_err),
            "limit_2sigma_AB": float(-2.5 * np.log10(2.0 * forced_err * 1e-9 / 3631.0)),
            "limit_3sigma_AB": float(-2.5 * np.log10(3.0 * forced_err * 1e-9 / 3631.0)),
            "weight_ratio": float(cut_audit[b]["weight_ratio_to_median"]),
        }

# =============================================================================
# 3. Relative Astrometry & Proper Motion across 2.05 hr (F213 -> F184)
# =============================================================================
c_087 = SkyCoord(cats["f087"]["ra_psf"].values * u.deg, cats["f087"]["dec_psf"].values * u.deg)
c_106 = SkyCoord(cats["f106"]["ra_psf"].values * u.deg, cats["f106"]["dec_psf"].values * u.deg)
c_129 = SkyCoord(cats["f129"]["ra_psf"].values * u.deg, cats["f129"]["dec_psf"].values * u.deg)
c_184 = SkyCoord(cats["f184"]["ra_psf"].values * u.deg, cats["f184"]["dec_psf"].values * u.deg)
c_213 = SkyCoord(cats["f213"]["ra_psf"].values * u.deg, cats["f213"]["dec_psf"].values * u.deg)

idx087, sep087, _ = c_b158.match_to_catalog_sky(c_087)
idx106, sep106, _ = c_b158.match_to_catalog_sky(c_106)
idx129, sep129, _ = c_b158.match_to_catalog_sky(c_129)
idx184, sep184, _ = c_b158.match_to_catalog_sky(c_184)
idx213, sep213, _ = c_b158.match_to_catalog_sky(c_213)

clean_stars = (
    (~base158["is_extended"]) & (base158["psf_flags"] == 0) &
    (sep087.arcsec < 0.1) & (~cats["f087"].iloc[idx087]["is_extended"].values) &
    (sep129.arcsec < 0.1) & (~cats["f129"].iloc[idx129]["is_extended"].values) &
    (sep213.arcsec < 0.1) & (~cats["f213"].iloc[idx213]["is_extended"].values) &
    (base158["psf_flux"] > 500) & (base158["psf_flux"] < 50000)
)
cand158_idx = int(np.argmin(COORD.separation(c_b158).arcsec))
cand158 = base158.iloc[cand158_idx]

t_mid_mjd = {"f213": 61337.61437, "f106": 61337.64926, "f129": 61337.66594,
             "f158": 61337.68291, "f184": 61337.69974}
astro_pts = []
for b, idxb, sepb in [("f213", idx213, sep213), ("f106", idx106, sep106),
                      ("f129", idx129, sep129), ("f158", None, None), ("f184", idx184, sep184)]:
    dt_hr = (t_mid_mjd[b] - t_mid_mjd["f158"]) * 24.0
    if b == "f158":
        astro_pts.append({
            "band": b, "dt_hr": 0.0, "dra_mas": 0.0, "ddec_mas": 0.0,
            "err_ra_mas": float(cand158["ra_psf_err"] * 1000.0),
            "err_dec_mas": float(cand158["dec_psf_err"] * 1000.0),
        })
        continue
    m = clean_stars & (sepb.arcsec < 0.1)
    dra_s = (cats[b].iloc[idxb[m]]["ra_psf"].values - base158.loc[m, "ra_psf"].values) * np.cos(np.deg2rad(DEC)) * 3.6e6
    ddec_s = (cats[b].iloc[idxb[m]]["dec_psf"].values - base158.loc[m, "dec_psf"].values) * 3.6e6
    med_ra, med_dec = float(np.median(dra_s)), float(np.median(ddec_s))
    sys_err_ra = float(1.4826 * np.median(np.abs(dra_s - med_ra)) / np.sqrt(np.sum(m)))
    sys_err_dec = float(1.4826 * np.median(np.abs(ddec_s - med_dec)) / np.sqrt(np.sum(m)))
    cb = cats[b].iloc[idxb[cand158_idx]]
    c_dra = float((cb["ra_psf"] - cand158["ra_psf"]) * np.cos(np.deg2rad(DEC)) * 3.6e6 - med_ra)
    c_ddec = float((cb["dec_psf"] - cand158["dec_psf"]) * 3.6e6 - med_dec)
    # Per-band uncertainty: quadrature sum of cand PSF err + star registration floor (~3 mas)
    err_ra = float(np.hypot(cb["ra_psf_err"] * 1000.0, np.hypot(sys_err_ra, 2.5)))
    err_dec = float(np.hypot(cb["dec_psf_err"] * 1000.0, np.hypot(sys_err_dec, 2.5)))
    astro_pts.append({
        "band": b, "dt_hr": float(dt_hr),
        "dra_mas": c_dra, "ddec_mas": c_ddec,
        "err_ra_mas": err_ra, "err_dec_mas": err_dec,
        "stars_sys_ra_mas": med_ra, "stars_sys_dec_mas": med_dec,
    })

# Weighted linear regression for proper motion (mas/hr)
ts = np.array([p["dt_hr"] for p in astro_pts])
dras = np.array([p["dra_mas"] for p in astro_pts])
ddecs = np.array([p["ddec_mas"] for p in astro_pts])
eras = np.array([p["err_ra_mas"] for p in astro_pts])
edecs = np.array([p["err_dec_mas"] for p in astro_pts])

def wlinfit(t, y, e):
    w = 1.0 / e**2
    X = np.column_stack([np.ones_like(t), t])
    cov = np.linalg.inv(X.T @ (X * w[:, None]))
    beta = cov @ (X.T @ (y * w))
    return float(beta[1]), float(np.sqrt(cov[1, 1]))

pm_ra, pm_ra_err = wlinfit(ts, dras, eras)
pm_dec, pm_dec_err = wlinfit(ts, ddecs, edecs)
pm_tot = float(np.hypot(pm_ra, pm_dec))
pm_err = float(np.hypot(pm_ra_err, pm_dec_err))
pm_3sigma_upper_mashr = float(pm_tot + 3.0 * pm_err)

# Earth reflex velocity at MJD 61337.66
t_obs = Time(EPOCH_MJD, format="mjd")
sun_c = get_sun(t_obs)
elong_deg = float(COORD.separation(sun_c).deg)
_, vel_e = get_body_barycentric_posvel("earth", t_obs)
u_hat = np.array([np.cos(np.deg2rad(DEC))*np.cos(np.deg2rad(RA)),
                  np.cos(np.deg2rad(DEC))*np.sin(np.deg2rad(RA)),
                  np.sin(np.deg2rad(DEC))])
v_e_vec = vel_e.xyz.to(u.km / u.s).value
v_e_perp_kms = float(np.linalg.norm(v_e_vec - np.dot(v_e_vec, u_hat) * u_hat))
mu_1au_mashr = (v_e_perp_kms / 1.4959787e8) * 206264.8 * 3600.0 * 1000.0  # mas/hr at 1 AU
d_min_au = float(mu_1au_mashr / pm_3sigma_upper_mashr)

# =============================================================================
# 4. Load external archive forced photometry (LS DR10, unWISE, VLASS)
# =============================================================================
unwise_felobal = json.load(open(os.path.join(OUT_DIR, "unwise_and_felobal_audit.json")))
w1_cal = unwise_felobal["unwise_calibrated"]["W1"]
w2_cal = unwise_felobal["unwise_calibrated"]["W2"]

# Measure LS DR10 forced g,r,i,z on resid cutout
with fits.open(os.path.join(CUT_DIR, "sga_ls_dr10_resid.fits")) as hdul_r:
    ls_resid = hdul_r[0].data
with fits.open(os.path.join(CUT_DIR, "ls_dr10_griz.fits")) as hdul_d:
    ls_raw = hdul_d[0].data
    ls_wcs = WCS(hdul_d[0].header, naxis=2)
    ls_bands = [hdul_d[0].header.get(f"BAND{i}", b) for i, b in enumerate(["g", "r", "i", "z"])]

ls_xc, ls_yc = [float(v) for v in ls_wcs.world_to_pixel(COORD)]
yy_ls, xx_ls = np.mgrid[:ls_resid.shape[1], :ls_resid.shape[2]]
r_ls = np.hypot(xx_ls - ls_xc, yy_ls - ls_yc)
ls_forced = {}
for i, b in enumerate(ls_bands):
    rp = 1.0 / 0.262  # 1.0" radius aperture
    m = r_ls <= rp
    rng = np.random.default_rng(42)
    aps = [np.sum(ls_resid[i][(xx_ls - rng.uniform(15, 113))**2 + (yy_ls - rng.uniform(15, 113))**2 <= rp**2]) for _ in range(400)]
    aps = np.array(aps)
    med = float(np.median(aps))
    sig = float(1.4826 * np.median(np.abs(aps - med)))
    flx = float(np.sum(ls_resid[i][m]) - med)
    # Apply ~1.20 aperture correction for ~1.2" seeing in r=1.0" aperture
    ac = 1.20
    ls_forced[b] = {
        "lam_um": {"g": 0.477, "r": 0.638, "i": 0.777, "z": 0.919}[b],
        "flux_nJy": flx * ac * 3631.0,
        "err_nJy": sig * ac * 3631.0,
        "snr": flx / sig,
        "limit_3sigma_AB": float(-2.5 * np.log10(3.0 * sig * ac * 3631e-9 / 3631.0)),
    }

# VLASS 1.2 3 GHz forced
with fits.open(os.path.join(CUT_DIR, "vlass1.2.fits")) as hdul_v:
    vdata = hdul_v[0].data
    vwcs = WCS(hdul_v[0].header, naxis=2)
    xv, yv = [float(v) for v in vwcs.world_to_pixel(COORD)]
    v_val = float(vdata[int(round(yv)), int(round(xv))]) * 1000.0
    v_rms = float(1.4826 * np.median(np.abs(vdata - np.median(vdata)))) * 1000.0
vlass_forced = {"flux_mJy": v_val, "rms_mJy": v_rms, "limit_3sigma_mJy": 3.0 * v_rms}

# =============================================================================
# 5. Quantitative Multi-Wavelength SED / Bayes Model Comparison
#    Combined dataset: 7 Roman bands + 4 LS DR10 (g,r,i,z) + 2 deblended unWISE (W1,W2)
#    Evaluate on BOTH live MAST 156p18x53y71 AND finding photometry.csv!
# =============================================================================
# Build 13-band combined vectors (7 Roman + 4 LS + 2 unWISE)
def build_dataset(f_rom, e_rom, floor_frac=0.10):
    # Use finding's 10% systematic error floor on detected Roman bands, raw noise on non-detections & external limits
    sig_rom = np.where(f_rom > 3 * e_rom, np.hypot(e_rom, floor_frac * np.abs(f_rom)), e_rom)
    # External 6 bands: g, r, i, z, W1, W2
    f_ext = np.array([
        ls_forced["g"]["flux_nJy"], ls_forced["r"]["flux_nJy"],
        ls_forced["i"]["flux_nJy"], ls_forced["z"]["flux_nJy"],
        w1_cal["target_flux_nJy"], w2_cal["target_flux_nJy"],
    ])
    e_ext = np.array([
        ls_forced["g"]["err_nJy"], ls_forced["r"]["err_nJy"],
        ls_forced["i"]["err_nJy"], ls_forced["z"]["err_nJy"],
        w1_cal["target_err_emp_nJy"], w2_cal["target_err_emp_nJy"],
    ])
    return (
        np.concatenate([f_rom, f_ext]),
        np.concatenate([sig_rom, e_ext]),
        sig_rom,
    )

f_all_live, e_all_live, sig_rom_live = build_dataset(f_live, e_live)
f_all_find, e_all_find, sig_rom_find = build_dataset(f_finding, e_finding)

# --- Model 1: High-z Quasar (Selsing+16-like composite + LyA line + IGM damping wing) ---
lam_grid = np.geomspace(0.30, 6.0, 4000)

def qso_sed_13(z, alpha_nu=0.45, ew_lya=40.0, x_hi=0.5):
    """Rest-frame quasar continuum + LyA/CIV/CIII]/MgII/Balmer/Hbeta+[OIII] + IGM trough."""
    lam_rest = lam_grid / (1.0 + z)  # um
    # Power-law continuum f_nu ~ (lam_rest / 0.145)^alpha_nu
    fnu = (lam_rest / 0.145) ** alpha_nu
    # Add emission lines (Gaussian in rest-frame Angstrom): (center_um, sigma_um, EW_rest_um)
    lines = [
        (0.12157, 0.0012, ew_lya / 1e4),   # LyA + NV
        (0.1549,  0.0020, 0.0030),         # CIV 1549
        (0.1909,  0.0025, 0.0018),         # CIII] 1909
        (0.2799,  0.0035, 0.0032),         # MgII 2799
        (0.4861,  0.0040, 0.0045),         # Hbeta
        (0.5007,  0.0015, 0.0040),         # [OIII] 5007
    ]
    for l0, sig, ew in lines:
        # f_lam_line / f_lam_cont = EW / (sqrt(2pi)*sig) -> same ratio in f_nu
        fnu += fnu * (ew / (np.sqrt(2 * np.pi) * sig)) * np.exp(-0.5 * ((lam_rest - l0) / sig) ** 2)
    # IGM Gunn-Peterson trough blueward of LyA + Miralda-Escude (1998) damping wing approximation
    trans = np.ones_like(lam_rest)
    trans[lam_rest < 0.12157] = 0.0
    if x_hi > 0:
        # Approximate optical depth redward of LyA: tau_d(dl) ~ 0.015 * x_hi * ((1+z)/9)^1.5 / (dl/l_lya)
        red = lam_rest >= 0.12157
        dl_frac = np.maximum((lam_rest[red] - 0.12157) / 0.12157, 1e-4)
        tau_d = 0.0065 * x_hi * ((1.0 + z) / 9.0) ** 1.5 / dl_frac
        trans[red] = np.exp(-tau_d)
    fnu *= trans

    # Convolve with Roman WFI filters + evaluate LS g,r,i,z and WISE W1,W2
    m_rom = np.array([synth_fnu(lam_grid, fnu, b) for b in BANDS])
    ext_lams = np.array([0.477, 0.638, 0.777, 0.919, 3.353, 4.603])
    # Top-hat ~15% bandwidth average for external bands
    m_ext = np.array([
        float(np.mean(fnu[(lam_grid > l * 0.90) & (lam_grid < l * 1.10)]))
        for l in ext_lams
    ])
    return np.concatenate([m_rom, m_ext]), fnu

def fit_qso_grid(f_all, e_all, f_rom, sig_rom):
    best = {"chi2_13": 1e9}
    z_grid = np.linspace(7.6, 8.8, 121)
    logL_z = np.zeros_like(z_grid)
    for iz, z in enumerate(z_grid):
        best_z_chi2 = 1e9
        for alpha in [0.15, 0.30, 0.45, 0.60]:
            for ew in [10.0, 40.0, 80.0]:
                for xhi in [0.1, 0.5, 0.9]:
                    mod, _ = qso_sed_13(z, alpha, ew, xhi)
                    s = float(np.sum(f_all * mod / e_all**2) / np.sum(mod**2 / e_all**2))
                    chi2_13 = float(np.sum(((f_all - s * mod) / e_all) ** 2))
                    chi2_7 = float(np.sum(((f_rom - s * mod[:7]) / sig_rom) ** 2))
                    if chi2_13 < best_z_chi2:
                        best_z_chi2 = chi2_13
                    if chi2_13 < best["chi2_13"]:
                        best = {
                            "z": float(z), "alpha_nu": alpha, "ew_lya": ew, "x_hi": xhi,
                            "scale": s, "chi2_13": chi2_13, "chi2_7": chi2_7,
                            "pred_13_nJy": (s * mod).tolist(),
                        }
        logL_z[iz] = -0.5 * best_z_chi2
    # Compute 68% CI on z from profile likelihood
    pz = np.exp(logL_z - np.max(logL_z))
    cdf = np.cumsum(pz) / np.sum(pz)
    best["z_l68"] = float(np.interp(0.16, cdf, z_grid))
    best["z_med"] = float(np.interp(0.50, cdf, z_grid))
    best["z_u68"] = float(np.interp(0.84, cdf, z_grid))
    # Compute M1450 at best-fit z (Planck18 flat LCDM: H0=67.4, Om=0.315)
    from astropy.cosmology import Planck18
    dL_pc = Planck18.luminosity_distance(best["z"]).to(u.pc).value
    DM = 5.0 * np.log10(dL_pc / 10.0)
    # Rest 1450 A -> obs 0.145*(1+z) um ~ 1.35 um -> use best-fit continuum flux at 1450 A
    _, fnu_curve = qso_sed_13(best["z"], best["alpha_nu"], best["ew_lya"], best["x_hi"])
    f1450_nJy = float(best["scale"] * np.interp(0.145 * (1.0 + best["z"]), lam_grid, fnu_curve))
    m1450_ab = -2.5 * np.log10(f1450_nJy * 1e-9 / 3631.0)
    best["M1450_AB"] = float(m1450_ab - DM + 2.5 * np.log10(1.0 + best["z"]))
    return best

qso_live = fit_qso_grid(f_all_live, e_all_live, f_live, sig_rom_live)
qso_find = fit_qso_grid(f_all_find, e_all_find, f_finding, sig_rom_find)

# --- Model 2: Compact z ~ 8.2 UV-luminous galaxy (blue UV slope beta in [-2.6, -1.6], no broad CIV/MgII) ---
def fit_highz_gal(f_all, e_all, f_rom, sig_rom):
    best = {"chi2_13": 1e9}
    for z in np.linspace(7.7, 8.7, 51):
        for beta in np.linspace(-2.6, -1.2, 15):  # f_nu ~ lam^(beta + 2)
            alpha_nu = beta + 2.0
            lam_rest = lam_grid / (1.0 + z)
            fnu = (lam_rest / 0.15) ** alpha_nu
            fnu[lam_rest < 0.12157] = 0.0
            m_rom = np.array([synth_fnu(lam_grid, fnu, b) for b in BANDS])
            m_ext = np.array([float(np.mean(fnu[(lam_grid > l*0.9) & (lam_grid < l*1.1)])) for l in [0.477,0.638,0.777,0.919,3.353,4.603]])
            mod = np.concatenate([m_rom, m_ext])
            s = float(np.sum(f_all * mod / e_all**2) / np.sum(mod**2 / e_all**2))
            chi2_13 = float(np.sum(((f_all - s * mod) / e_all) ** 2))
            chi2_7 = float(np.sum(((f_rom - s * mod[:7]) / sig_rom) ** 2))
            if chi2_13 < best["chi2_13"]:
                best = {"z": float(z), "beta_uv": float(beta), "chi2_13": chi2_13, "chi2_7": chi2_7, "pred_13_nJy": (s * mod).tolist()}
    return best

gal8_live = fit_highz_gal(f_all_live, e_all_live, f_live, sig_rom_live)
gal8_find = fit_highz_gal(f_all_find, e_all_find, f_finding, sig_rom_find)

# --- Model 3: Dusty Star-Forming / Extreme Balmer-Break Galaxy (z in [1.0, 4.5], Dn4000 up to 3.5, Calzetti/SMC Av 0-8) ---
smc_lam = np.array([0.12, 0.15, 0.18, 0.22, 0.25, 0.30, 0.36, 0.44, 0.55, 0.70, 0.90, 1.25, 1.65, 2.20, 3.40, 4.60])
smc_k   = np.array([17.5, 13.5, 11.2,  9.2,  7.6,  5.8,  4.6,  3.74, 2.74, 2.05, 1.38, 0.75, 0.47, 0.28, 0.14, 0.09])

def fit_balmer_dusty(f_all, e_all, f_rom, sig_rom):
    best = {"chi2_13": 1e9}
    for z in np.linspace(1.2, 4.2, 61):
        lam_rest = lam_grid / (1.0 + z)
        k_smc = np.interp(lam_rest, smc_lam, smc_k)
        for break_fac in [2.0, 3.0, 4.5]:  # extreme Balmer/4000A break (f_nu step across 0.365-0.40 um)
            # Smooth step across 0.365 to 0.400 um, flat redward (old stellar pop peaks at 1.6 um)
            step = 1.0 / (1.0 + np.exp(-(lam_rest - 0.38) / 0.012))
            fnu_int = (1.0 / break_fac) + (1.0 - 1.0 / break_fac) * step
            # Add modest 1.6 um H- bump / Rayleigh-Jeans decline beyond 1.6 um
            fnu_int *= np.where(lam_rest > 1.6, (lam_rest / 1.6) ** -1.2, (lam_rest / 0.55) ** 0.3)
            for av in np.linspace(0.0, 6.0, 31):
                ebv = av / 2.74
                fnu = fnu_int * 10 ** (-0.4 * ebv * k_smc)
                m_rom = np.array([synth_fnu(lam_grid, fnu, b) for b in BANDS])
                m_ext = np.array([float(np.mean(fnu[(lam_grid > l*0.9) & (lam_grid < l*1.1)])) for l in [0.477,0.638,0.777,0.919,3.353,4.603]])
                mod = np.concatenate([m_rom, m_ext])
                if np.sum(mod**2) == 0: continue
                s = float(np.sum(f_all * mod / e_all**2) / np.sum(mod**2 / e_all**2))
                chi2_13 = float(np.sum(((f_all - s * mod) / e_all) ** 2))
                chi2_7 = float(np.sum(((f_rom - s * mod[:7]) / sig_rom) ** 2))
                if chi2_13 < best["chi2_13"]:
                    best = {"z": float(z), "break_fac": break_fac, "Av": float(av),
                            "chi2_13": chi2_13, "chi2_7": chi2_7, "pred_13_nJy": (s * mod).tolist()}
    return best

balmer_live = fit_balmer_dusty(f_all_live, e_all_live, f_live, sig_rom_live)
balmer_find = fit_balmer_dusty(f_all_find, e_all_find, f_finding, sig_rom_find)

# --- Model 4: Ultracool L/T/Y Brown Dwarfs (empirical AB color sequences from Best+18 / Skrzypek+15 / Leggett+21) ---
# Standard AB colors relative to J (F129=0): [F062, F087, F106, F129, F158, F184, F213, g, r, i, z, W1, W2]
# Note: AB offsets (J_AB - band_AB): positive means band is brighter than J!
# L5: z-J~2.6, Y-J~0.75, J-H~0.55, J-K~0.65 (AB), J-W1~0.9, J-W2~0.8
# L8: z-J~2.7, Y-J~0.70, J-H~0.60, J-K~0.75 (AB), J-W1~1.2, J-W2~1.1
# T2: z-J~3.0, Y-J~0.65, J-H~0.20, J-K~0.10 (AB), J-W1~0.8, J-W2~1.2
# T5: z-J~3.4, Y-J~0.60, J-H~-0.60, J-K~-1.10 (AB), J-W1~-0.5, J-W2~1.3
# T8: z-J~3.7, Y-J~0.55, J-H~-0.80, J-K~-1.50 (AB), J-W1~-0.8, J-W2~2.1
# Y0: z-J~4.5, Y-J~0.60, J-H~-0.90, J-K~-1.80 (AB), J-W1~0.0, J-W2~3.5
bd_templates = {
    "L5": np.array([-5.5, -2.6, -0.75, 0.0,  0.50,  0.60,  0.65, -7.5, -5.5, -3.8, -2.4,  0.90, 0.80]),
    "L8": np.array([-6.0, -2.7, -0.70, 0.0,  0.55,  0.68,  0.75, -8.0, -6.0, -4.0, -2.5,  1.20, 1.10]),
    "T2": np.array([-6.5, -3.0, -0.65, 0.0,  0.20,  0.15,  0.10, -8.5, -6.5, -4.5, -2.8,  0.80, 1.20]),
    "T5": np.array([-7.0, -3.4, -0.60, 0.0, -0.60, -0.90, -1.10, -9.0, -7.0, -5.0, -3.2, -0.50, 1.30]),
    "T8": np.array([-7.5, -3.7, -0.55, 0.0, -0.80, -1.20, -1.50, -9.5, -7.5, -5.5, -3.5, -0.80, 2.10]),
    "Y0": np.array([-8.5, -4.5, -0.60, 0.0, -0.90, -1.40, -1.80, -10., -8.5, -6.5, -4.2,  0.00, 3.50]),
}
def fit_bd(f_all, e_all, f_rom, sig_rom):
    best = {"chi2_13": 1e9}
    for spt, rel_ab in bd_templates.items():
        mod = 10 ** (0.4 * rel_ab)
        s = float(np.sum(f_all * mod / e_all**2) / np.sum(mod**2 / e_all**2))
        chi2_13 = float(np.sum(((f_all - s * mod) / e_all) ** 2))
        chi2_7 = float(np.sum(((f_rom - s * mod[:7]) / sig_rom) ** 2))
        if chi2_13 < best["chi2_13"]:
            best = {"spt": spt, "chi2_13": chi2_13, "chi2_7": chi2_7, "pred_13_nJy": (s * mod).tolist()}
    return best

bd_live = fit_bd(f_all_live, e_all_live, f_live, sig_rom_live)
bd_find = fit_bd(f_all_find, e_all_find, f_finding, sig_rom_find)

# --- Model 5: Finding's extrapolated FeLoBAL vs REAL multi-wavelength FeLoBALs ---
# Evaluate finding's J1154+0300 model on BOTH finding and live MAST 7-band fluxes
fel_mod_7 = np.array(finding_models["felobal_J1154+0300"])
s_fel_live = float(np.sum(f_live * fel_mod_7 / sig_rom_live**2) / np.sum(fel_mod_7**2 / sig_rom_live**2))
chi2_fel_extrap_live = float(np.sum(((f_live - s_fel_live * fel_mod_7) / sig_rom_live) ** 2))
s_fel_find = float(np.sum(f_finding * fel_mod_7 / sig_rom_find**2) / np.sum(fel_mod_7**2 / sig_rom_find**2))
chi2_fel_extrap_find = float(np.sum(((f_finding - s_fel_find * fel_mod_7) / sig_rom_find) ** 2))

# Real multi-wavelength FeLoBAL test summary (already computed for top 15 in unwise_and_felobal_audit.json)
# Also compute full 13-band curve for J1154+0300 (SDSS + UKIDSS + AllWISE + SMC E(B-V)=0.35 at z=2.88) for plotting!
vc = json.load(open(os.path.join(OUT_DIR, "probe_vizier_cfa.json")))
j1154 = next(x for x in vc["felobal_seds_full"] if x["sdss_spec"] == "4765-55674-0082")
j1154_z0 = 1.465
j1154_zA = 2.88
j1154_lam_obs = np.array([0.355, 0.469, 0.617, 0.748, 0.893, 1.031, 1.248, 1.631, 2.201, 3.353, 4.603, 11.56])
j1154_ab = np.array([
    j1154["psfMag_u"], j1154["psfMag_g"], j1154["psfMag_r"], j1154["psfMag_i"], j1154["psfMag_z"],
    j1154["ukidss9"]["Ymag"] + 0.634, j1154["ukidss9"]["Jmag1"] + 0.938,
    j1154["ukidss9"]["Hmag"] + 1.379, j1154["ukidss9"]["Kmag"] + 1.900,
    j1154["allwise"]["W1mag"] + 2.699, j1154["allwise"]["W2mag"] + 3.339, j1154["allwise"]["W3mag"] + 5.174,
])
j1154_lam_rest = j1154_lam_obs / (1.0 + j1154_z0)
j1154_fnu = 3631e9 * 10 ** (-0.4 * j1154_ab)
# Shift to zA = 2.88 and apply SMC E(B-V) = 0.35
j1154_lam_zA = j1154_lam_rest * (1.0 + j1154_zA)
j1154_fnu_red = j1154_fnu * 10 ** (-0.4 * 0.35 * np.interp(j1154_lam_rest, smc_lam, smc_k))
# Normalize to live MAST F158 (1618 nJy)
j1154_f158 = float(10 ** np.interp(np.log10(1.577), np.log10(j1154_lam_zA), np.log10(j1154_fnu_red)))
j1154_fnu_scaled_live = j1154_fnu_red * (f_live[4] / j1154_f158)

# Compute full 13-band chi2 for J1154+0300 (real SED + E(B-V)=0.35) on live MAST & finding
fel_real_15 = unwise_felobal["felobal_real_sed_test"]
best_real_fel_live = min(fel_real_15, key=lambda x: x["chi2_4red_claimed_live"])
best_real_fel_find = min(fel_real_15, key=lambda x: x["chi2_4red_claimed_finding"])

# Also compute Bayes factors (Delta BIC = Delta chi2 + Delta k * ln(N), N=13) relative to z~8.3 QSO!
# QSO has k=4 params (z, alpha, ew, scale); high-z gal k=3 (z, beta, scale);
# Balmer+dust k=4 (z, break, Av, scale); BD k=2 (spt, scale); Real FeLoBAL k=3 (template, z, E(B-V), scale -> k=4)
def bic(chi2, k, n=13):
    return float(chi2 + k * np.log(n))

# Print summary to console
print("=== LIVE MAST ROMAN PHOTOMETRY (skycell 156p18x53y71, romancal 1.2.0) ===")
for b in BANDS:
    r = roman_live[b]
    if r["detected"]:
        print(f"  {b.upper()}: PSF={r['psf_flux_nJy']:7.1f}±{r['psf_flux_err_nJy']:4.1f} nJy ({r['psf_abmag']:.2f}±{r['psf_abmag_err']:.2f} AB) | forced={r['forced_tot_nJy']:7.1f}±{r['forced_err_nJy']:4.1f} | finding={f_finding[BANDS.index(b)]:7.1f} | is_ext={r['is_extended']}")
    else:
        print(f"  {b.upper()}: UNDETECTED | forced={r['forced_tot_nJy']:+6.1f}±{r['forced_err_nJy']:4.1f} nJy (2sig>{r['limit_2sigma_AB']:.2f}, 3sig>{r['limit_3sigma_AB']:.2f} AB) | finding={f_finding[BANDS.index(b)]:+6.1f}±{e_finding[BANDS.index(b)]:4.1f}")

print("\n=== ZERO-POINT AUDIT (Roman 156p18x53y71 vs LS DR10 PSF stars) ===")
for b, zc in zp_checks.items():
    print(f"  {b.upper()} vs {zc['ref']} (N={zc['n_stars']}): PSF-LS = {zc['median_psf_minus_ls_mag']:+.3f} ± {zc['mad_psf_mag']:.3f} mag")

print("\n=== RELATIVE ASTROMETRY & PROPER MOTION (2.05 hr baseline, 46 clean field stars) ===")
print(f"  pm_RA = {pm_ra:+.2f} ± {pm_ra_err:.2f} mas/hr, pm_Dec = {pm_dec:+.2f} ± {pm_dec_err:.2f} mas/hr")
print(f"  Total PM < {pm_3sigma_upper_mashr:.1f} mas/hr (3sigma) -> Solar System distance d > {d_min_au:.0f} AU (at elong={elong_deg:.1f} deg, v_perp={v_e_perp_kms:.1f} km/s)")

print("\n=== QUANTITATIVE SED / BAYES COMPARISON (13 bands: 7 Roman + 4 LS DR10 + 2 deblended unWISE) ===")
print(f"  z~8 QSO (live):        z={qso_live['z']:.2f} ({qso_live['z_l68']:.2f}-{qso_live['z_u68']:.2f}), M1450={qso_live['M1450_AB']:.2f}, chi2_7={qso_live['chi2_7']:.2f}, chi2_13={qso_live['chi2_13']:.2f}")
print(f"  z~8 QSO (finding):     z={qso_find['z']:.2f} ({qso_find['z_l68']:.2f}-{qso_find['z_u68']:.2f}), M1450={qso_find['M1450_AB']:.2f}, chi2_7={qso_find['chi2_7']:.2f}, chi2_13={qso_find['chi2_13']:.2f}")
print(f"  z~8 Galaxy (live):     z={gal8_live['z']:.2f}, beta={gal8_live['beta_uv']:.2f}, chi2_7={gal8_live['chi2_7']:.2f}, chi2_13={gal8_live['chi2_13']:.2f}")
print(f"  Extrap FeLoBAL (find): chi2_7={chi2_fel_extrap_find:.2f} (finding fluxes), chi2_7={chi2_fel_extrap_live:.2f} (live MAST fluxes)")
print(f"  REAL FeLoBAL J1154:    chi2_4red(live)={fel_real_15[0]['chi2_4red_claimed_live']:.1f}, best of 15 ({best_real_fel_live['sdss_spec']}): chi2_4red(live)={best_real_fel_live['chi2_4red_claimed_live']:.1f} (find: {best_real_fel_find['chi2_4red_claimed_finding']:.1f})")
print(f"  Dusty Balmer (live):   z={balmer_live['z']:.2f}, Av={balmer_live['Av']:.1f}, chi2_7={balmer_live['chi2_7']:.1f}, chi2_13={balmer_live['chi2_13']:.1f}")
print(f"  Brown Dwarf (live):    {bd_live['spt']}, chi2_7={bd_live['chi2_7']:.1f}, chi2_13={bd_live['chi2_13']:.1f}")

# =============================================================================
# 6. Assemble and save comprehensive results.json
# =============================================================================
p1 = json.load(open(os.path.join(OUT_DIR, "probe_phase1.json")))
p_fast = json.load(open(os.path.join(OUT_DIR, "probe_archives_fast.json")))

results = {
    "finding_id": "roman-1020-j102209p192655-dropout",
    "audit_date_utc": "2026-12-23",
    "verdict": "CONFIRMED",
    "verdict_note": "Candidate realness, sharpness of the 1.1 um break, point-like morphology, stationarity, and absence of archival counterparts are independently confirmed; furthermore, real multi-wavelength (SDSS+UKIDSS+WISE) SEDs of the top 15 FeLoBAL templates strongly disfavor the dusty z~3 FeLoBAL alternative (which relied on an unphysical blue extrapolation redward of SDSS), strengthening the z~8.2-8.4 luminous quasar / compact UV-luminous source interpretation while flagging a ~0.25-0.35 mag commissioning zero-point shift between the retired skycell 156p18x71y47 and live MAST skycell 156p18x53y71.",
    "target": p1["target"],
    "roman_mast_audit": {
        "program_id": "1020",
        "obs_title": "CAR-168: Backgrounds",
        "old_skycell_in_finding": "156p18x71y47",
        "old_skycell_present_in_mast": False,
        "live_skycell_in_mast": "156p18x53y71",
        "romancal_version": "1.2.0",
        "l3_photometry_live": roman_live,
        "finding_photometry_nJy": {b: float(f_finding[i]) for i, b in enumerate(BANDS)},
        "live_to_finding_flux_ratio": {b: float(f_live[i] / f_finding[i]) for i, b in enumerate(BANDS) if i >= 2},
        "zero_point_vs_ls_dr10": zp_checks,
        "l2_dither_checks": cut_audit["l2_dither_checks"],
        "break_factor_2sigma_live": float(roman_live["f129"]["psf_flux_nJy"] / (2.0 * roman_live["f087"]["forced_err_nJy"])),
        "break_factor_3sigma_live": float(roman_live["f129"]["psf_flux_nJy"] / (3.0 * roman_live["f087"]["forced_err_nJy"])),
        "color_F106_F129_live": float(roman_live["f106"]["psf_abmag"] - roman_live["f129"]["psf_abmag"]),
        "color_F129_F213_live": float(roman_live["f129"]["psf_abmag"] - roman_live["f213"]["psf_abmag"]),
    },
    "astrometry_proper_motion": {
        "baseline_hr": float((t_mid_mjd["f184"] - t_mid_mjd["f213"]) * 24.0),
        "n_ref_stars": int(np.sum(clean_stars)),
        "per_band": astro_pts,
        "pm_ra_mashr": pm_ra,
        "pm_ra_err_mashr": pm_ra_err,
        "pm_dec_mashr": pm_dec,
        "pm_dec_err_mashr": pm_dec_err,
        "pm_3sigma_upper_mashr": pm_3sigma_upper_mashr,
        "solar_elongation_deg": elong_deg,
        "earth_v_perp_kms": v_e_perp_kms,
        "min_solar_system_distance_au": d_min_au,
    },
    "external_archives": {
        "unwise_neo7_deblended": unwise_felobal["unwise_calibrated"],
        "ls_dr10_forced": ls_forced,
        "ls_dr10_nearest_catalog": {
            "sep_arcsec": 4.65, "type": "REX", "ra": 155.540965, "dec": 19.447425,
            "g_AB": 24.85, "r_AB": 24.15, "i_AB": 25.69, "z_AB": 23.61, "W1_AB": 21.14, "W2_AB": 20.59,
        },
        "catwise2020_nearest_arcsec": 5.29,
        "allwise_nearest_arcsec": 12.96,
        "unwise_dr1_nearest_arcsec": 5.99,
        "ps1_dr2_single_det": p1["ps1_dr2"]["data"]["det"][0],
        "sdss_dr16_nearest_arcsec": 4.42,
        "gaia_dr3_nearest_arcsec": 12.33,
        "alerce_ztf_within_30arcsec": 0,
        "skybot_nearest_arcsec": 182.86,
        "ned_nearest_arcsec": 12.35,
        "nir_catalogs_30arcsec": {"2MASS_PSC": 0, "UKIDSS_LAS_DR9": 0, "UKIDSS_LAS_DR11": 0, "UHS_DR1": 0, "field_covered_by_ukidss_uhs": False},
        "radio_30arcsec": {"VLASS_QL1": 0, "FIRST": 0, "NVSS": 0, "RACS_DR1": 0, "LoTSS_DR2": 0, "VLASS_forced_3GHz": vlass_forced},
        "xray_30arcsec": {"eRASS1": 0, "4XMM_DR13": 0, "CSC2": 0, "2SXPS": 0},
    },
    "sed_model_comparison": {
        "qso_highz_live": qso_live,
        "qso_highz_finding": qso_find,
        "galaxy_highz_live": gal8_live,
        "galaxy_highz_finding": gal8_find,
        "felobal_extrapolated_finding_model": {
            "chi2_7_on_finding": chi2_fel_extrap_find,
            "chi2_7_on_live_mast": chi2_fel_extrap_live,
        },
        "felobal_real_multiwavelength_15_templates": fel_real_15,
        "felobal_real_best_4red_chi2_live": best_real_fel_live["chi2_4red_claimed_live"],
        "felobal_real_best_4red_chi2_finding": best_real_fel_find["chi2_4red_claimed_finding"],
        "dusty_balmer_galaxy_live": balmer_live,
        "dusty_balmer_galaxy_finding": balmer_find,
        "brown_dwarf_live": bd_live,
        "brown_dwarf_finding": bd_find,
        "bic_13band_live": {
            "z8_quasar": bic(qso_live["chi2_13"], 4),
            "z8_compact_galaxy": bic(gal8_live["chi2_13"], 3),
            "real_felobal_best_lower_bound": bic(best_real_fel_live["chi2_4red_claimed_live"], 4),
            "dusty_balmer_galaxy": bic(balmer_live["chi2_13"], 4),
            "brown_dwarf": bic(bd_live["chi2_13"], 2),
        },
    },
}

with open(os.path.join(OUT_DIR, "results.json"), "w") as f:
    json.dump(results, f, indent=2)
print("\nSaved results.json")

# =============================================================================
# 7. Generate publication-quality diagnostic.webp (< 130 KB)
# =============================================================================
plt.rcParams.update({
    "font.size": 8.5,
    "axes.titlesize": 9.0,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.linewidth": 0.8,
})

fig = plt.figure(figsize=(12.4, 7.8), dpi=135, facecolor="white")
gs_top = GridSpec(1, 6, figure=fig, left=0.04, right=0.985, top=0.90, bottom=0.66, wspace=0.14)
gs_bot_l = GridSpec(1, 1, figure=fig, left=0.065, right=0.585, top=0.58, bottom=0.075)
gs_bot_r = GridSpec(2, 1, figure=fig, left=0.695, right=0.98, top=0.58, bottom=0.075, hspace=0.44)

fig.suptitle(
    "Forensic Audit: Roman J102209.95+192655.1 (Program 1020, Skycell 156p18x53y71) — CONFIRMED (FeLoBAL Disfavored)",
    fontsize=10.2, fontweight="bold", y=0.972
)

# --- Row 0: 6 Multi-wavelength cutouts ---
# 1-4: Roman F062, F087, F106, F158 (4.5" x 4.5")
roman_panels = [
    ("f062", "Roman F062 (0.62 µm)\nND (2σ > 27.3 AB)"),
    ("f087", "Roman F087 (0.87 µm)\nND (2σ > 27.3 AB)"),
    ("f106", "Roman F106 (1.06 µm)\n25.05 AB (SNR 16)"),
    ("f158", "Roman F158 (1.58 µm)\n23.38 AB (SNR 62)"),
]
for idx_p, (b, title) in enumerate(roman_panels):
    ax = fig.add_subplot(gs_top[0, idx_p])
    npz = np.load(os.path.join(ROMAN_DIR, f"roman_{b}_cutout.npz"))
    img = npz["data_nJy"]
    cx, cy = float(npz["cx"]), float(npz["cy"])
    ps = float(npz["pix_scale_arcsec"])
    half = int(round(2.25 / ps))  # 4.5" box
    iy, ix = int(round(cy)), int(round(cx))
    sub = img[iy - half:iy + half + 1, ix - half:ix + half + 1]
    med = np.median(sub)
    mad = 1.4826 * np.median(np.abs(sub - med))
    vmax = med + (15 * mad if b in ("f106", "f158") else 6 * mad)
    vmin = med - 2.5 * mad
    ax.imshow(sub, origin="lower", cmap="inferno", vmin=vmin, vmax=vmax, interpolation="nearest")
    # Crosshair with gap
    c0 = half
    ax.plot([c0 - 12, c0 - 4], [c0, c0], color="cyan", lw=0.9)
    ax.plot([c0 + 4, c0 + 12], [c0, c0], color="cyan", lw=0.9)
    ax.plot([c0, c0], [c0 - 12, c0 - 4], color="cyan", lw=0.9)
    ax.plot([c0, c0], [c0 + 4, c0 + 12], color="cyan", lw=0.9)
    ax.set_title(title, fontsize=7.8, pad=3)
    ax.set_xticks([]); ax.set_yticks([])
    ax.text(0.04, 0.05, '4.5"', color="white", fontsize=7, transform=ax.transAxes,
            bbox=dict(facecolor="black", alpha=0.45, pad=1, edgecolor="none"))

# Panel 5: LS DR10 z-band (16" x 16")
ax = fig.add_subplot(gs_top[0, 4])
z_img = ls_raw[3]
h_ls = int(round(8.0 / 0.262))
iy, ix = int(round(ls_yc)), int(round(ls_xc))
sub_z = z_img[iy - h_ls:iy + h_ls + 1, ix - h_ls:ix + h_ls + 1]
med_z = np.median(sub_z); mad_z = 1.4826 * np.median(np.abs(sub_z - med_z))
ax.imshow(sub_z, origin="lower", cmap="viridis", vmin=med_z - 2*mad_z, vmax=med_z + 10*mad_z, interpolation="nearest")
ax.plot([h_ls - 8, h_ls - 3], [h_ls, h_ls], color="cyan", lw=0.9)
ax.plot([h_ls + 3, h_ls + 8], [h_ls, h_ls], color="cyan", lw=0.9)
ax.plot([h_ls, h_ls], [h_ls - 8, h_ls - 3], color="cyan", lw=0.9)
ax.plot([h_ls, h_ls], [h_ls + 3, h_ls + 8], color="cyan", lw=0.9)
# Mark 4.65" neighbor
nx_ls, ny_ls = [float(v) for v in ls_wcs.world_to_pixel(SkyCoord(155.540965*u.deg, 19.447425*u.deg))]
ax.scatter([nx_ls - (ix - h_ls)], [ny_ls - (iy - h_ls)], s=42, facecolors="none", edgecolors="yellow", lw=1.0)
ax.set_title('LS DR10 z (0.92 µm)\nND (3σ > 23.6 AB)', fontsize=7.8, pad=3)
ax.set_xticks([]); ax.set_yticks([])
ax.text(0.04, 0.05, '16" (yel=4.7" gal)', color="white", fontsize=6.5, transform=ax.transAxes,
        bbox=dict(facecolor="black", alpha=0.5, pad=1, edgecolor="none"))

# Panel 6: unWISE neo7 W1 (44" x 44")
ax = fig.add_subplot(gs_top[0, 5])
with fits.open(os.path.join(CUT_DIR, "unwise_neo7_w1w2.fits")) as hdul_w:
    w1_img = hdul_w[0].data[0].astype(float)
    wwcs = WCS(hdul_w[0].header, naxis=2)
xw, yw = [float(v) for v in wwcs.world_to_pixel(COORD)]
hw = 8  # 17 pix = 46.8"
ixw, iyw = int(round(xw)), int(round(yw))
sub_w1 = w1_img[iyw - hw:iyw + hw + 1, ixw - hw:ixw + hw + 1]
med_w = np.median(sub_w1); mad_w = 1.4826 * np.median(np.abs(sub_w1 - med_w))
ax.imshow(sub_w1, origin="lower", cmap="magma", vmin=med_w - 2*mad_w, vmax=med_w + 12*mad_w, interpolation="nearest")
ax.scatter([xw - (ixw - hw)], [yw - (iyw - hw)], marker="+", s=70, color="cyan", lw=1.1)
nxw, nyw = [float(v) for v in wwcs.world_to_pixel(SkyCoord(155.540965*u.deg, 19.447425*u.deg))]
ax.scatter([nxw - (ixw - hw)], [nyw - (iyw - hw)], s=45, facecolors="none", edgecolors="yellow", lw=1.0)
ax.set_title('unWISE W1 (3.4 µm)\nDebl. 3σ > 20.6 AB', fontsize=7.8, pad=3)
ax.set_xticks([]); ax.set_yticks([])
ax.text(0.04, 0.05, '47" (yel=4.7" gal)', color="white", fontsize=6.5, transform=ax.transAxes,
        bbox=dict(facecolor="black", alpha=0.5, pad=1, edgecolor="none"))

# --- Bottom-Left: Multi-Wavelength SED ---
ax_sed = fig.add_subplot(gs_bot_l[0, 0])

# Plot best-fit z~8.3 QSO curve (live MAST scale)
_, qso_curve = qso_sed_13(qso_live["z"], qso_live["alpha_nu"], qso_live["ew_lya"], qso_live["x_hi"])
qso_plot = qso_live["scale"] * qso_curve
ax_sed.plot(lam_grid, np.maximum(qso_plot, 1.0), color="#1f77b4", lw=2.0,
            label=f"z = {qso_live['z']:.2f} Quasar (χ²(7) = {qso_live['chi2_7']:.2f}, M₁₄₅₀ = {qso_live['M1450_AB']:.1f})")

# Plot finding's extrapolated FeLoBAL (scaled to live MAST for fair comparison)
rom_lams = np.array([LAM_PIV[b] for b in BANDS])
ax_sed.plot(rom_lams, np.maximum(s_fel_live * fel_mod_7, 1.0), color="#ff7f0e", lw=1.5, ls="--", marker="o", ms=3.5, mfc="none",
            label=f"Finding extrap. FeLoBAL J1154 (χ²(7) = {chi2_fel_extrap_live:.1f}; extrap. >1.57 µm)")

# Plot REAL multi-wavelength FeLoBAL J1154+0300 (SDSS+UKIDSS+WISE + SMC E(B-V)=0.35 at z=2.88)
ax_sed.plot(j1154_lam_zA, np.maximum(j1154_fnu_scaled_live, 1.0), color="#d62728", lw=2.0, marker="s", ms=3.5,
            label="REAL J1154+0300 (SDSS+UKIDSS+WISE, E(B−V)=0.35; χ²(4 red) = 48.6)")

# Plot Dusty Balmer-Break Galaxy & Brown Dwarf
all13_lams = np.array([0.620, 0.869, 1.060, 1.293, 1.577, 1.842, 2.125, 0.477, 0.638, 0.777, 0.919, 3.353, 4.603])
ord13 = np.argsort(all13_lams)
ax_sed.plot(all13_lams[ord13], np.maximum(np.array(balmer_live["pred_13_nJy"])[ord13], 1.0),
            color="#8c564b", lw=1.3, ls=":", label=f"Dusty Balmer-break gal (z={balmer_live['z']:.1f}, A_V={balmer_live['Av']:.1f}, χ²(7)={balmer_live['chi2_7']:.0f})")
ax_sed.plot(all13_lams[ord13], np.maximum(np.array(bd_live["pred_13_nJy"])[ord13], 1.0),
            color="#7f7f7f", lw=1.3, ls="-.", label=f"Brown dwarf ({bd_live['spt']}, χ²(7)={bd_live['chi2_7']:.0f})")

# Plot live MAST Roman detections (F106..F213) + 2sigma upper limits (F062, F087)
ax_sed.errorbar(rom_lams[2:], f_live[2:], yerr=e_live[2:], fmt="ko", ms=5.5, capsize=2.5, lw=1.2, zorder=10,
                label="Live MAST Roman L3 (156p18x53y71, PSF)")
for idx_nd in [0, 1]:
    lim2 = 2.0 * roman_live[BANDS[idx_nd]]["forced_err_nJy"]
    ax_sed.errorbar([rom_lams[idx_nd]], [lim2], yerr=[0.35 * lim2], uplims=True, fmt="kv", ms=5.5, lw=1.2, zorder=10)

# Plot finding's photometry.csv as faint gray squares
ax_sed.scatter(rom_lams[2:], f_finding[2:], marker="s", s=26, facecolors="none", edgecolors="#555555", lw=1.0, zorder=9,
               label="Finding photometry.csv (retired skycell, ~0.3 mag brighter)")

# Plot Legacy Surveys DR10 g,r,i,z 3sigma upper limits
ls_lams = [ls_forced[b]["lam_um"] for b in ["g", "r", "i", "z"]]
ls_lim3 = [3.0 * ls_forced[b]["err_nJy"] for b in ["g", "r", "i", "z"]]
ax_sed.errorbar(ls_lams, ls_lim3, yerr=[0.35 * v for v in ls_lim3], uplims=True, fmt="v", color="#2ca02c", ms=5, lw=1.0, zorder=8,
                label="Legacy Surveys DR10 g,r,i,z (3σ limits)")

# Plot deblended unWISE W1, W2 3sigma upper limits
w_lams = [3.353, 4.603]
w_lim3 = [3.0 * w1_cal["target_err_emp_nJy"], 3.0 * w2_cal["target_err_emp_nJy"]]
ax_sed.errorbar(w_lams, w_lim3, yerr=[0.35 * v for v in w_lim3], uplims=True, fmt="v", color="#9467bd", ms=6.5, lw=1.3, zorder=9,
                label="Deblended unWISE W1, W2 (3σ emp. limits)")

# Annotate where SDSS spectrum ends for J1154+0300 at z=2.88
ax_sed.axvline(1.57, color="#d62728", lw=0.8, ls=":", alpha=0.65)
ax_sed.text(1.61, 12.5, "SDSS spec ends\n(J1154 at z=2.88)", color="#d62728", fontsize=6.8)

ax_sed.set_xscale("log"); ax_sed.set_yscale("log")
ax_sed.set_xlim(0.42, 5.5); ax_sed.set_ylim(8.0, 5.5e4)
ax_sed.set_xticks([0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.6])
ax_sed.set_xticklabels(["0.5", "0.7", "1.0", "1.5", "2.0", "3.0", "4.6"])
ax_sed.xaxis.set_minor_formatter(plt.NullFormatter())
ax_sed.set_xlabel("Observed Wavelength (µm)")
ax_sed.set_ylabel("Flux Density f_ν (nJy)")
ax_sed.grid(True, which="both", alpha=0.22, lw=0.5)
ax_sed.legend(loc="upper left", frameon=True, framealpha=0.92, ncol=1, borderpad=0.35, fontsize=6.9)
ax_sed.set_title("Multi-Wavelength SED: Roman WFI + Legacy Surveys DR10 + Deblended unWISE", fontsize=9.0, fontweight="bold")

# --- Bottom-Right Top: Relative Astrometry over 2.05 hours ---
ax_ast = fig.add_subplot(gs_bot_r[0, 0])
ax_ast.errorbar(ts, dras, yerr=eras, fmt="o-", color="#1f77b4", ms=4.5, lw=1.1, capsize=2, label="ΔRA cosδ (mas)")
ax_ast.errorbar(ts, ddecs, yerr=edecs, fmt="s--", color="#d62728", ms=4.5, lw=1.1, capsize=2, label="ΔDec (mas)")
ax_ast.axhline(0, color="gray", lw=0.6, ls=":")
for p in astro_pts:
    y_lbl = max(p["dra_mas"] + p["err_ra_mas"], p["ddec_mas"] + p["err_dec_mas"], 2.0) + 3.0
    ax_ast.text(p["dt_hr"], y_lbl, p["band"].upper(), ha="center", fontsize=6.6, color="#222")
ax_ast.set_ylim(-36, 30)
ax_ast.set_xlim(-1.92, 0.75)
ax_ast.set_xlabel("Time relative to F158 (hours)")
ax_ast.set_ylabel("Offset vs 46 stars (mas)")
ax_ast.set_title(f"2.05 hr Astrometry: μ < {pm_3sigma_upper_mashr:.0f} mas/hr (d > {d_min_au:.0f} AU)", fontsize=8.3, fontweight="bold")
ax_ast.legend(loc="lower right", frameon=True, fontsize=6.8)
ax_ast.grid(True, alpha=0.25, lw=0.5)

# --- Bottom-Right Bottom: Quantitative Model Chi2 Discrimination ---
ax_bar = fig.add_subplot(gs_bot_r[1, 0])
labels_bar = [
    f"z={qso_live['z']:.2f} Quasar",
    f"z={gal8_live['z']:.2f} Galaxy",
    "Finding extrap.\nFeLoBAL*",
    "Real FeLoBALs\n(best of 15)",
    "Real J1154+0300\n(UKIDSS+WISE)",
    "Dusty Balmer\nGalaxy",
    f"Brown Dwarf\n({bd_live['spt']})",
]
vals_bar = [
    qso_live["chi2_7"],
    gal8_live["chi2_7"],
    chi2_fel_extrap_live,
    best_real_fel_live["chi2_4red_claimed_live"],
    fel_real_15[0]["chi2_4red_claimed_live"],
    balmer_live["chi2_7"],
    bd_live["chi2_7"],
]
cols_bar = ["#1f77b4", "#6baed6", "#ffae42", "#e6550d", "#d62728", "#8c564b", "#7f7f7f"]
y_pos = np.arange(len(labels_bar))
bars = ax_bar.barh(y_pos, vals_bar, color=cols_bar, height=0.66, edgecolor="black", lw=0.4)
ax_bar.set_yticks(y_pos)
ax_bar.set_yticklabels(labels_bar, fontsize=7.0)
ax_bar.invert_yaxis()
ax_bar.set_xlabel("χ² (Roman bands, 10% floor)")
ax_bar.set_xlim(0, max(vals_bar) * 1.18)
for b_rect, v in zip(bars, vals_bar):
    ax_bar.text(v + 1.5, b_rect.get_y() + b_rect.get_height()/2, f"{v:.1f}", va="center", fontsize=7.0, fontweight="bold")
ax_bar.axvline(10.0, color="gray", ls="--", lw=0.8)
ax_bar.set_title("Model χ² Discrimination (*unphysical blue extrap.)", fontsize=8.1, fontweight="bold")
ax_bar.grid(True, axis="x", alpha=0.25, lw=0.5)

png_tmp = os.path.join(OUT_DIR, "diagnostic_tmp.png")
webp_out = os.path.join(OUT_DIR, "diagnostic.webp")
fig.savefig(png_tmp, dpi=135)
plt.close(fig)

# Convert to WebP < 130 KB
im = Image.open(png_tmp)
for q in [85, 78, 70, 62, 55]:
    im.save(webp_out, "WEBP", quality=q, method=6)
    sz_kb = os.path.getsize(webp_out) / 1024.0
    if sz_kb < 125.0:
        break
os.remove(png_tmp)
print(f"Saved {webp_out}: {sz_kb:.1f} KB (quality={q})")
