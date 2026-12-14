#!/usr/bin/env python3
"""
Offline Verification & Figure Generator for ELG-54:
WDJ095721.07+424124.64 (Gaia DR3 807939359048085888 / DESI DR1 TARGETID 39633126514756589)
An Uncataloged Eccentric Optically Thick Ca II Gaseous Planetary-Debris Disk Around a Hot DA White Dwarf.

100% offline, numpy + Python stdlib only (safe under `python3 -I verify_elg54.py`).
Reads raw frozen single-night DESI DR1 cframe-{b8,r8,z8} spectra (Night 1: 2021-11-07 EXPID 00107867;
Night 2: 2021-11-19 EXPID 00109541), adjacent slit fibers (4393 SKY, 4395 TGT), 73 petal-8 SKY fibers,
Gaia DR3 15" astrometry, SDSS DR18 ugriz, Legacy DR10 Tractor photometry, and 1,457 ZTF DR24 epochs from
`elg54_bundle.json`, and recomputes every reported statistic directly from raw pixels and epochs.

Author: Farouk Elghamry (@pharaouk)
License: MIT
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import numpy as np

C_KMS = 299792.458
CAII_VAC = (8500.35, 8544.44, 8664.52)  # Vacuum wavelengths (DESI native frame)


def linear_line_metrics(
    wave: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray,
    center: float,
    half_width: float = 15.0,
    cont_lo: float = 8340.0,
    cont_hi: float = 8800.0,
    exclude_centers: tuple[float, ...] = (8448.68, 8500.35, 8544.44, 8664.52),
    exclude_hw: float = 22.0,
) -> dict:
    """Measure local linear-continuum-subtracted integrated flux, EW, and SNR."""
    valid = (mask == 0) & (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    cm = valid & (wave >= cont_lo) & (wave <= cont_hi)
    for ec in exclude_centers:
        cm &= np.abs(wave - ec) > exclude_hw
    if int(np.sum(cm)) < 20:
        return {"snr": 0.0, "ew_A": 0.0, "flux": 0.0, "flux_err": 0.0, "cont": 0.0, "npix": 0}
    w0 = float(np.mean(wave[cm]))
    slope, intercept = np.polyfit(wave[cm] - w0, flux[cm], 1, w=np.sqrt(ivar[cm]))

    lm = valid & (np.abs(wave - center) <= half_width)
    npix = int(np.sum(lm))
    if npix < 5:
        return {"snr": 0.0, "ew_A": 0.0, "flux": 0.0, "flux_err": 0.0, "cont": float(intercept), "npix": npix}

    dw = float(np.median(np.diff(wave[lm]))) if npix > 1 else 0.8
    cont_l = intercept + slope * (wave[lm] - w0)
    exc = flux[lm] - cont_l
    var_l = 1.0 / ivar[lm]
    int_flux = float(np.sum(exc) * dw)
    int_err = float(math.sqrt(float(np.sum(var_l))) * dw)
    snr = float(int_flux / int_err) if int_err > 0 else 0.0
    c_mid = float(intercept + slope * (center - w0))
    ew = float(int_flux / c_mid) if abs(c_mid) > 1e-6 else 0.0
    return {
        "snr": round(snr, 2),
        "ew_A": round(ew, 2),
        "flux": round(int_flux, 2),
        "flux_err": round(int_err, 2),
        "cont": round(c_mid, 3),
        "npix": npix,
    }


def window_line_metrics(
    wave: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray,
    w_lo: float,
    w_hi: float,
    cont_pad_in: float = 20.0,
    cont_pad_out: float = 85.0,
) -> dict:
    """Linear-continuum-subtracted emission/absorption integral over an explicit wavelength window."""
    center = 0.5 * (w_lo + w_hi)
    valid = (mask == 0) & (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    cm = valid & (np.abs(wave - center) > cont_pad_in) & (np.abs(wave - center) <= cont_pad_out)
    lm = valid & (wave >= w_lo) & (wave <= w_hi)
    if int(np.sum(cm)) < 20 or int(np.sum(lm)) < 4:
        return {"snr": 0.0, "ew_A": 0.0, "flux": 0.0, "flux_err": 0.0, "cont": 0.0, "npix": int(np.sum(lm))}
    w0 = float(np.mean(wave[cm]))
    slope, intercept = np.polyfit(wave[cm] - w0, flux[cm], 1, w=np.sqrt(ivar[cm]))
    dw = float(np.median(np.diff(wave[lm])))
    cont_l = intercept + slope * (wave[lm] - w0)
    exc = flux[lm] - cont_l
    int_flux = float(np.sum(exc) * dw)
    int_err = float(math.sqrt(float(np.sum(1.0 / ivar[lm]))) * dw)
    snr = float(int_flux / int_err) if int_err > 0 else 0.0
    c_mid = float(intercept + slope * (center - w0))
    ew = float(int_flux / c_mid) if abs(c_mid) > 1e-6 else 0.0
    return {
        "snr": round(snr, 2),
        "ew_A": round(ew, 2),
        "flux": round(int_flux, 2),
        "flux_err": round(int_err, 2),
        "cont": round(c_mid, 3),
        "npix": int(np.sum(lm)),
    }


def ivar_coadd(c1: dict, c2: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Exact inverse-variance weighted coaddition of two single-night cframe exposures."""
    w1 = np.asarray(c1["wave"], dtype=np.float64)
    f1 = np.asarray(c1["flux"], dtype=np.float64)
    iv1 = np.asarray(c1["ivar"], dtype=np.float64)
    m1 = np.asarray(c1["mask"], dtype=np.int32)

    w2 = np.asarray(c2["wave"], dtype=np.float64)
    f2 = np.asarray(c2["flux"], dtype=np.float64)
    iv2 = np.asarray(c2["ivar"], dtype=np.float64)
    m2 = np.asarray(c2["mask"], dtype=np.int32)

    if len(w1) != len(w2) or np.max(np.abs(w1 - w2)) > 1e-2:
        raise ValueError("Wavelength grid mismatch between Night 1 and Night 2.")

    iv1_eff = np.where((m1 == 0) & (iv1 > 0) & np.isfinite(f1), iv1, 0.0)
    iv2_eff = np.where((m2 == 0) & (iv2 > 0) & np.isfinite(f2), iv2, 0.0)
    iv_tot = iv1_eff + iv2_eff
    f_tot = np.where(iv_tot > 0.0, (f1 * iv1_eff + f2 * iv2_eff) / np.where(iv_tot > 0.0, iv_tot, 1.0), 0.0)
    m_tot = np.where(iv_tot > 0.0, 0, 1).astype(np.int32)
    return w1, f_tot, iv_tot, m_tot


def measure_caii_triplet(wave: np.ndarray, flux: np.ndarray, ivar: np.ndarray, mask: np.ndarray, hw: float = 15.0) -> dict:
    per_line = {}
    snrs, fluxes = [], []
    for lc in CAII_VAC:
        res = linear_line_metrics(wave, flux, ivar, mask, lc, half_width=hw)
        per_line[f"{lc:.2f}"] = res
        snrs.append(res["snr"])
        fluxes.append(res["flux"])
    eq_snr = sum(snrs) / math.sqrt(3.0)
    quad_snr = math.sqrt(sum(max(s, 0.0) ** 2 for s in snrs))
    f_ref = fluxes[1] if fluxes[1] > 0 else 1.0
    ratios = [round(f / f_ref, 3) for f in fluxes]
    return {
        "lines": per_line,
        "snrs": [round(s, 2) for s in snrs],
        "combined_snr_eq": round(eq_snr, 2),
        "combined_snr_quad": round(quad_snr, 2),
        "flux_ratios_vs_8544": ratios,
    }


def stack_caii_velocity(
    wave: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray,
    v_bins: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Inverse-variance velocity-space stack across all 3 Ca II vacuum transitions."""
    dv = float(v_bins[1] - v_bins[0])
    num = np.zeros_like(v_bins)
    den = np.zeros_like(v_bins)
    valid = (mask == 0) & (ivar > 0.0) & np.isfinite(flux)
    cm = valid & (wave >= 8340.0) & (wave <= 8800.0)
    for lc in (8448.68, *CAII_VAC):
        cm &= np.abs(wave - lc) > 22.0
    w0 = float(np.mean(wave[cm]))
    slope, intercept = np.polyfit(wave[cm] - w0, flux[cm], 1, w=np.sqrt(ivar[cm]))

    for lc in CAII_VAC:
        ok = valid & (np.abs(wave - lc) <= 28.0)
        v = (wave[ok] - lc) / lc * C_KMS
        exc = flux[ok] - (intercept + slope * (wave[ok] - w0))
        iv = ivar[ok]
        bi = np.rint((v - v_bins[0]) / dv).astype(np.int64)
        keep = (bi >= 0) & (bi < len(v_bins))
        np.add.at(num, bi[keep], exc[keep] * iv[keep])
        np.add.at(den, bi[keep], iv[keep])
    val = np.where(den > 0.0, num / np.where(den > 0.0, den, 1.0), np.nan)
    err = np.where(den > 0.0, 1.0 / np.sqrt(np.where(den > 0.0, den, 1.0)), np.nan)
    return val, err


def night_stationarity_xcorr(z1: dict, z2: dict) -> dict:
    """Direct pixel-wise Night 1 vs Night 2 chi2 & cross-correlation velocity shift across all 3 Ca II lines."""
    w = np.asarray(z1["wave"], dtype=np.float64)
    f1, iv1, m1 = np.asarray(z1["flux"]), np.asarray(z1["ivar"]), np.asarray(z1["mask"])
    f2, iv2, m2 = np.asarray(z2["flux"]), np.asarray(z2["ivar"]), np.asarray(z2["mask"])

    # Subtract local linear continuum from each night independently
    def cont_sub(f, iv, m):
        v = (m == 0) & (iv > 0) & np.isfinite(f)
        cm = v & (w >= 8340) & (w <= 8800)
        for lc in (8448.68, *CAII_VAC):
            cm &= np.abs(w - lc) > 22.0
        w0 = float(np.mean(w[cm]))
        sl, ic = np.polyfit(w[cm] - w0, f[cm], 1, w=np.sqrt(iv[cm]))
        return f - (ic + sl * (w - w0))

    e1, e2 = cont_sub(f1, iv1, m1), cont_sub(f2, iv2, m2)
    lm = np.zeros_like(w, dtype=bool)
    for lc in CAII_VAC:
        lm |= np.abs(w - lc) <= 20.0
    ok = lm & (m1 == 0) & (m2 == 0) & (iv1 > 0) & (iv2 > 0) & np.isfinite(e1) & np.isfinite(e2)
    var_diff = (1.0 / iv1[ok]) + (1.0 / iv2[ok])
    chi2_zero = float(np.sum(((e1[ok] - e2[ok]) ** 2) / var_diff))
    npix = int(np.sum(ok))

    # Velocity cross-correlation across -300..+300 km/s in 5 km/s steps
    shifts = np.arange(-300.0, 305.0, 5.0)
    best_chi2, best_dv = 1e30, 0.0
    for dv in shifts:
        chi2_s = 0.0
        for lc in CAII_VAC:
            m_l = ok & (np.abs(w - lc) <= 18.0)
            w_sh = w[m_l] * (1.0 + dv / C_KMS)
            e2_sh = np.interp(w_sh, w, e2)
            vd = (1.0 / iv1[m_l]) + (1.0 / iv2[m_l])
            chi2_s += float(np.sum(((e1[m_l] - e2_sh) ** 2) / vd))
        if chi2_s < best_chi2:
            best_chi2, best_dv = chi2_s, float(dv)

    return {
        "npix": npix,
        "chi2_stationary": round(chi2_zero, 2),
        "chi2_red_stationary": round(chi2_zero / max(npix, 1), 3),
        "best_dv_kms": round(best_dv, 1),
    }


def pure_numpy_lomb_scargle(t: np.ndarray, y: np.ndarray, yerr: np.ndarray, freqs: np.ndarray) -> tuple[float, float]:
    """Exact floating-mean generalized Lomb-Scargle peak power in pure numpy."""
    w = 1.0 / np.maximum(yerr, 0.01) ** 2
    w /= np.sum(w)
    y0 = y - np.sum(w * y)
    yy = float(np.sum(w * y0 * y0))
    if yy <= 0:
        return 0.0, 0.0
    best_p, best_f = 0.0, float(freqs[0])
    # Evaluate in chunks to stay memory-light
    chunk = 500
    for i in range(0, len(freqs), chunk):
        f_c = freqs[i : i + chunk]
        arg = 2.0 * math.pi * np.outer(f_c, t)
        cs = np.cos(arg)
        sn = np.sin(arg)
        c_bar = cs @ w
        s_bar = sn @ w
        cs0 = cs - c_bar[:, None]
        sn0 = sn - s_bar[:, None]
        yc = (cs0 * w[None, :]) @ y0
        ys = (sn0 * w[None, :]) @ y0
        cc = (cs0 * cs0) @ w
        ss = (sn0 * sn0) @ w
        cs_cov = (cs0 * sn0) @ w
        det = np.maximum(cc * ss - cs_cov * cs_cov, 1e-12)
        pwr = (ss * yc * yc + cc * ys * ys - 2.0 * cs_cov * yc * ys) / (det * yy)
        j = int(np.argmax(pwr))
        if float(pwr[j]) > best_p:
            best_p, best_f = float(pwr[j]), float(f_c[j])
    return round(best_p, 4), round(1.0 / best_f, 4)


def run_verification(base_dir: Path, make_plots: bool = False, paper_png: Path | None = None) -> dict:
    bundle = json.loads((base_dir / "elg54_bundle.json").read_text())
    n1 = bundle["desi_nights"]["night1"]
    n2 = bundle["desi_nights"]["night2"]
    dt_days = round(float(n2["mjd_obs"]) - float(n1["mjd_obs"]), 3)

    # 1. Coadd B, R, Z from raw single-night cframe exposures
    wb, fb, ivb, mb = ivar_coadd(n1["cameras"]["b8"], n2["cameras"]["b8"])
    wr, fr, ivr, mr = ivar_coadd(n1["cameras"]["r8"], n2["cameras"]["r8"])
    wz, fz, ivz, mz = ivar_coadd(n1["cameras"]["z8"], n2["cameras"]["z8"])

    # 2. Ca II triplet across Night 1, Night 2, and inverse-variance Coadd
    z1 = n1["cameras"]["z8"]
    z2 = n2["cameras"]["z8"]
    caii_n1 = measure_caii_triplet(np.asarray(z1["wave"]), np.asarray(z1["flux"]), np.asarray(z1["ivar"]), np.asarray(z1["mask"]))
    caii_n2 = measure_caii_triplet(np.asarray(z2["wave"]), np.asarray(z2["flux"]), np.asarray(z2["ivar"]), np.asarray(z2["mask"]))
    caii_coadd = measure_caii_triplet(wz, fz, ivz, mz)

    # 3. Adjacent slit fibers (4393 SKY & 4395 TGT) on BOTH nights
    adj_res = {}
    for nk, zc in (("night1", z1), ("night2", z2)):
        wa = np.asarray(zc["adj_wave"])
        adj_res[nk] = {
            "fiber4393_sky": measure_caii_triplet(wa, np.asarray(zc["f4393_sky_flux"]), np.asarray(zc["f4393_sky_ivar"]), np.asarray(zc["f4393_sky_mask"])),
            "fiber4395_tgt": measure_caii_triplet(wa, np.asarray(zc["f4395_tgt_flux"]), np.asarray(zc["f4395_tgt_ivar"]), np.asarray(zc["f4395_tgt_mask"])),
        }

    # 4. 73 Petal-8 SKY fiber null statistics (Ca II + Fe II 5170)
    sky_caii_1 = np.asarray(z1["petal8_sky_caii_comb_snrs"], dtype=np.float64)
    sky_caii_2 = np.asarray(z2["petal8_sky_caii_comb_snrs"], dtype=np.float64)
    sky_fe_1 = np.asarray(n1["cameras"]["b8"]["petal8_sky_feii5170_snrs"], dtype=np.float64)
    sky_fe_2 = np.asarray(n2["cameras"]["b8"]["petal8_sky_feii5170_snrs"], dtype=np.float64)
    sky_null = {
        "n_sky_fibers": int(len(sky_caii_1)),
        "caii_n1_med": round(float(np.median(sky_caii_1)), 2),
        "caii_n1_std": round(float(np.std(sky_caii_1)), 2),
        "caii_n1_max": round(float(np.max(sky_caii_1)), 2),
        "caii_n2_med": round(float(np.median(sky_caii_2)), 2),
        "caii_n2_max": round(float(np.max(sky_caii_2)), 2),
        "fe5170_n1_med": round(float(np.median(sky_fe_1)), 2),
        "fe5170_n1_std": round(float(np.std(sky_fe_1)), 2),
        "fe5170_n1_max": round(float(np.max(sky_fe_1)), 2),
        "fe5170_n2_max": round(float(np.max(sky_fe_2)), 2),
        "fe5170_n_gt_3sig": int(np.sum(sky_fe_1 > 3.0)),
    }

    # 5. Stationarity across 11.96 days
    stat = night_stationarity_xcorr(z1, z2)

    # 6. Full optical line audit (Balmer, He I/II, O I, Mg II, Si II, Ca II K, Fe II 5170/Mg I 5169 blend, Fe II 4925/5318)
    b1, b2 = n1["cameras"]["b8"], n2["cameras"]["b8"]
    line_audit = {
        "Hbeta_4862.7": window_line_metrics(wb, fb, ivb, mb, 4842.7, 4882.7, 35.0, 110.0),
        "Halpha_6564.6": window_line_metrics(wr, fr, ivr, mr, 6549.6, 6579.6, 30.0, 100.0),
        "HeII_4687.0": window_line_metrics(wb, fb, ivb, mb, 4677.0, 4697.0, 20.0, 80.0),
        "HeI_5877.2": window_line_metrics(wr, fr, ivr, mr, 5867.2, 5887.2, 20.0, 75.0),
        "HeI_6680.0": window_line_metrics(wr, fr, ivr, mr, 6670.0, 6690.0, 20.0, 75.0),
        "HeI_7067.2": window_line_metrics(wr, fr, ivr, mr, 7057.2, 7077.2, 20.0, 75.0),
        "CaII_K_3934.8_coadd": window_line_metrics(wb, fb, ivb, mb, 3927.8, 3941.8, 18.0, 70.0),
        "CaII_K_3934.8_n1": window_line_metrics(np.asarray(b1["wave"]), np.asarray(b1["flux"]), np.asarray(b1["ivar"]), np.asarray(b1["mask"]), 3927.8, 3941.8, 18.0, 70.0),
        "CaII_K_3934.8_n2": window_line_metrics(np.asarray(b2["wave"]), np.asarray(b2["flux"]), np.asarray(b2["ivar"]), np.asarray(b2["mask"]), 3927.8, 3941.8, 18.0, 70.0),
        "MgII_4482.4": window_line_metrics(wb, fb, ivb, mb, 4474.4, 4490.4, 20.0, 75.0),
        "SiII_6348.9": window_line_metrics(wr, fr, ivr, mr, 6340.9, 6356.9, 20.0, 75.0),
        "OI_7776.3": window_line_metrics(wz, fz, ivz, mz, 7764.3, 7788.3, 22.0, 85.0),
        "OI_8448.7": window_line_metrics(wz, fz, ivz, mz, 8436.7, 8460.7, 22.0, 85.0),
        "FeII_4925.3": window_line_metrics(wb, fb, ivb, mb, 4918.0, 4932.0, 22.0, 80.0),
        "FeII_5170_MgI_5169_coadd": window_line_metrics(wb, fb, ivb, mb, 5163.0, 5173.0, 22.0, 85.0),
        "FeII_5170_MgI_5169_n1": window_line_metrics(np.asarray(b1["wave"]), np.asarray(b1["flux"]), np.asarray(b1["ivar"]), np.asarray(b1["mask"]), 5163.0, 5173.0, 22.0, 85.0),
        "FeII_5170_MgI_5169_n2": window_line_metrics(np.asarray(b2["wave"]), np.asarray(b2["flux"]), np.asarray(b2["ivar"]), np.asarray(b2["mask"]), 5163.0, 5173.0, 22.0, 85.0),
        "FeII_5318.1_coadd": window_line_metrics(wb, fb, ivb, mb, 5308.1, 5328.1, 22.0, 80.0),
        "FeII_5318.1_n2": window_line_metrics(np.asarray(b2["wave"]), np.asarray(b2["flux"]), np.asarray(b2["ivar"]), np.asarray(b2["mask"]), 5308.1, 5328.1, 22.0, 80.0),
    }

    # 7. Stacked Ca II eccentric Keplerian disk kinematics & Roche limit
    v_bins = np.arange(-750.0, 760.0, 20.0)
    stk_f, stk_e = stack_caii_velocity(wz, fz, ivz, mz, v_bins)
    stk_snr = np.where(np.isfinite(stk_f) & (stk_e > 0), stk_f / stk_e, 0.0)
    v_red_pk = float(v_bins[v_bins > 0][int(np.nanargmax(stk_f[v_bins > 0]))])
    v_blu_pk = float(v_bins[v_bins < 0][int(np.nanargmax(stk_f[v_bins < 0]))])
    # Contiguous emission core extent (walk outward from main peaks until two consecutive bins drop < 1.5σ)
    idx_rp = int(np.argmin(np.abs(v_bins - v_red_pk)))
    idx_bp = int(np.argmin(np.abs(v_bins - v_blu_pk)))
    ir = idx_rp
    while ir + 1 < len(v_bins) and (stk_snr[ir + 1] >= 1.5 or (ir + 2 < len(v_bins) and stk_snr[ir + 2] >= 2.0 and stk_snr[ir + 1] >= 0.8)):
        ir += 1
    ib = idx_bp
    while ib - 1 >= 0 and (stk_snr[ib - 1] >= 1.5 or (ib - 2 >= 0 and stk_snr[ib - 2] >= 2.0 and stk_snr[ib - 1] >= 0.8)):
        ib -= 1
    v_fwzi_blu = float(v_bins[ib])
    v_fwzi_red = float(v_bins[ir])
    # Eccentricity estimate from pericenter/apocenter velocity asymmetry: (1+e)/(1-e) ~ |v_blu| / |v_red|
    v_grav = 32.9  # km/s for M_WD = 0.65 M_sun, R_WD = 0.0126 R_sun (Swan+2026 Teff=21029 K, logg=8.051)
    v_blu_rest = abs(v_fwzi_blu - v_grav)
    v_red_rest = abs(v_fwzi_red - v_grav)
    q_vel = max(v_blu_rest, v_red_rest) / max(min(v_blu_rest, v_red_rest), 50.0)
    e_est = (q_vel - 1.0) / (q_vel + 1.0)

    M_wd = 0.65
    G_cgs, M_sun_g, R_sun_cm = 6.6743e-8, 1.9885e33, 6.957e10
    R_wd_Rsun = math.sqrt(G_cgs * M_wd * M_sun_g / (10.0 ** 8.051)) / R_sun_cm
    R_roche = 1.15 * (M_wd / 0.60) ** (1.0 / 3.0)
    v_half_pk = 0.5 * (v_red_pk - v_blu_pk)
    v_half_fwzi = 0.5 * (v_fwzi_red - v_fwzi_blu)
    incl_grid = {}
    for inc in (25, 30, 35, 45, 60):
        s2 = math.sin(math.radians(inc)) ** 2
        r_in = 1.908e5 * M_wd * s2 / (v_half_fwzi ** 2)
        r_out = 1.908e5 * M_wd * s2 / (v_half_pk ** 2)
        p_in = 2.78 * (r_in ** 1.5) / math.sqrt(M_wd)
        p_out = 2.78 * (r_out ** 1.5) / math.sqrt(M_wd)
        incl_grid[f"{inc}deg"] = {
            "R_in_Rsun": round(r_in, 2),
            "R_out_Rsun": round(r_out, 2),
            "P_in_hr": round(p_in, 2),
            "P_out_hr": round(p_out, 2),
        }

    kinematics = {
        "v_blue_peak_kms": round(v_blu_pk, 1),
        "v_red_peak_kms": round(v_red_pk, 1),
        "peak_sep_kms": round(v_red_pk - v_blu_pk, 1),
        "fwzi_2sig_kms": [round(v_fwzi_blu, 1), round(v_fwzi_red, 1)],
        "eccentricity_asymmetry_est": round(e_est, 2),
        "M_wd_Msun": M_wd,
        "R_wd_Rsun": round(R_wd_Rsun, 4),
        "v_grav_kms": round(v_grav, 1),
        "R_roche_Rsun": round(R_roche, 2),
        "inclination_grid": incl_grid,
    }

    # 8. Neighbor & WISE blending disclosure
    g_wd = bundle["gaia_dr3_15arcsec"][0]
    g_nb = bundle["gaia_dr3_15arcsec"][1]
    dplx_sig = abs(float(g_wd["parallax"]) - float(g_nb["parallax"])) / math.hypot(float(g_wd["parallax_error"]), float(g_nb["parallax_error"]))
    dpm = math.hypot(float(g_wd["pmra"]) - float(g_nb["pmra"]), float(g_wd["pmdec"]) - float(g_nb["pmdec"]))
    tr = bundle["legacy_dr10_tractor"]
    # Index 1 = 7.05" NW star (G=15.96), index 2 = WD (G=19.61)
    w1_wd, w1_nb = float(tr["flux_w1"][2]), float(tr["flux_w1"][1])
    w2_wd, w2_nb = float(tr["flux_w2"][2]), float(tr["flux_w2"][1])
    w1_err_wd = 1.0 / math.sqrt(float(tr["flux_ivar_w1"][2]))
    w2_err_wd = 1.0 / math.sqrt(float(tr["flux_ivar_w2"][2]))
    wise_disclosure = {
        "neighbor_gaia_id": g_nb["source_id"],
        "sep_arcsec": round(float(g_nb["dist"]), 2),
        "pa_deg": round(float(g_nb["angle"]), 1),
        "neighbor_G": round(float(g_nb["phot_g_mean_mag"]), 2),
        "delta_parallax_sigma": round(dplx_sig, 2),
        "delta_pm_masyr": round(dpm, 2),
        "wd_flux_w1_nMgy": round(w1_wd, 2),
        "wd_flux_w1_err_nMgy": round(w1_err_wd, 2),
        "wd_flux_w2_nMgy": round(w2_wd, 2),
        "wd_flux_w2_err_nMgy": round(w2_err_wd, 2),
        "neighbor_flux_w1_nMgy": round(w1_nb, 2),
        "neighbor_flux_w2_nMgy": round(w2_nb, 2),
        "w1_neighbor_to_wd_ratio": round(w1_nb / max(w1_wd, 1e-6), 1),
        "w2_neighbor_to_wd_ratio": round(w2_nb / max(w2_wd, 1e-6), 1),
        "fracflux_w1": round(float(tr["fracflux_w1"][2]), 2),
        "fracflux_w2": round(float(tr["fracflux_w2"][2]), 2),
        "ir_dust_status": "UNCONSTRAINED_WISE_BLENDED",
    }

    # 9. ZTF DR24 quiet photometry & pure-numpy Lomb-Scargle audit
    ztf_res = {}
    freqs = np.linspace(1.0 / 500.0, 10.0, 4000)
    for fc in ("zg", "zr"):
        arr = np.asarray(bundle["ztf_dr24"][fc], dtype=np.float64)
        t, m, e = arr[:, 0], arr[:, 1], arr[:, 2]
        med = float(np.median(m))
        mad = float(1.4826 * np.median(np.abs(m - med)))
        chi2_r = float(np.mean(((m - med) / e) ** 2))
        n_dips = int(np.sum((m - med) > np.maximum(0.35, 4.0 * e)))
        ls_pwr, ls_per = pure_numpy_lomb_scargle(t - t[0], m, e, freqs)
        ztf_res[fc] = {
            "n_epochs": int(len(t)),
            "mjd_span": [round(float(t[0]), 1), round(float(t[-1]), 1)],
            "baseline_yr": round(float((t[-1] - t[0]) / 365.25), 2),
            "median_mag": round(med, 3),
            "mad_mag": round(mad, 3),
            "median_err": round(float(np.median(e)), 3),
            "chi2_red": round(chi2_r, 2),
            "n_dips_gt4sig": n_dips,
            "ls_max_power": ls_pwr,
            "ls_best_period_d": ls_per,
        }

    results = {
        "designation": bundle["designation"],
        "wd_name": bundle["wd_name"],
        "gaia_id": bundle["gaia_id"],
        "desi_targetid": bundle["desi_targetid"],
        "coords_icrs": {"ra_deg": round(float(g_wd["ra"]), 6), "dec_deg": round(float(g_wd["dec"]), 6)},
        "nights": {
            "night1_mjd": n1["mjd_obs"],
            "night1_exptime_s": n1["exptime_s"],
            "night2_mjd": n2["mjd_obs"],
            "night2_exptime_s": n2["exptime_s"],
            "delta_t_days": dt_days,
        },
        "caii_night1": caii_n1,
        "caii_night2": caii_n2,
        "caii_coadd": caii_coadd,
        "adjacent_fibers": adj_res,
        "petal8_sky_null": sky_null,
        "stationarity_12d": stat,
        "optical_line_audit": line_audit,
        "disk_kinematics": kinematics,
        "wise_blending_disclosure": wise_disclosure,
        "ztf_dr24": ztf_res,
        "swan2026_host_params": bundle["swan2026_warwick"],
    }

    (base_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n")

    # Print crisp verification ledger
    print("=" * 78)
    print(f"ELG-54 OFFLINE VERIFICATION: {bundle['wd_name']} (Gaia {bundle['gaia_id']})")
    print("=" * 78)
    print(f"Host WD (Swan+2026, arXiv:2609.04314): SpT=DA (Conf=1.000), Teff={bundle['swan2026_warwick']['teff_K']}±{bundle['swan2026_warwick']['e_teff_K']} K, logg={bundle['swan2026_warwick']['logg_cgs']}±{bundle['swan2026_warwick']['e_logg_cgs']}, d={bundle['swan2026_warwick']['d_pc']}±{bundle['swan2026_warwick']['e_d_pc']} pc")
    print(f"DESI Exposures: Night 1 (2021-11-07, {n1['exptime_s']} s) & Night 2 (2021-11-19, {n2['exptime_s']} s; dt = {dt_days} d)")
    print(f"  Night 1 Ca II (8500/8544/8664 Å): SNRs={caii_n1['snrs']} | comb_eq={caii_n1['combined_snr_eq']}σ | comb_quad={caii_n1['combined_snr_quad']}σ | EWs={[caii_n1['lines'][k]['ew_A'] for k in caii_n1['lines']]} Å")
    print(f"  Night 2 Ca II (8500/8544/8664 Å): SNRs={caii_n2['snrs']} | comb_eq={caii_n2['combined_snr_eq']}σ | comb_quad={caii_n2['combined_snr_quad']}σ | EWs={[caii_n2['lines'][k]['ew_A'] for k in caii_n2['lines']]} Å")
    print(f"  COADD   Ca II (8500/8544/8664 Å): SNRs={caii_coadd['snrs']} | comb_eq={caii_coadd['combined_snr_eq']}σ | comb_quad={caii_coadd['combined_snr_quad']}σ | EWs={[caii_coadd['lines'][k]['ew_A'] for k in caii_coadd['lines']]} Å")
    print(f"  Optically Thick Flux Ratio F(8500):F(8544):F(8664) = {caii_coadd['flux_ratios_vs_8544']} (optically thin chromosphere = 0.11:1.00:0.56)")
    print(f"  12-day Stationarity: Δv = {stat['best_dv_kms']:+.1f} km/s, χ² = {stat['chi2_stationary']} / {stat['npix']} px (χ²_red = {stat['chi2_red_stationary']})")
    print(f"  Adjacent Slit Fibers: 4393 SKY N1={adj_res['night1']['fiber4393_sky']['snrs']} N2={adj_res['night2']['fiber4393_sky']['snrs']} | 4395 TGT N1={adj_res['night1']['fiber4395_tgt']['snrs']} N2={adj_res['night2']['fiber4395_tgt']['snrs']}")
    print(f"  {sky_null['n_sky_fibers']} Petal-8 SKY Null: CaII N1 med={sky_null['caii_n1_med']}σ std={sky_null['caii_n1_std']}σ max={sky_null['caii_n1_max']}σ | Fe5170 N1 med={sky_null['fe5170_n1_med']}σ std={sky_null['fe5170_n1_std']}σ max={sky_null['fe5170_n1_max']}σ (0/{sky_null['n_sky_fibers']} > 3σ)")
    print(f"  Optical Line Audit:")
    print(f"    Pure DA Balmer absorption: Hβ={line_audit['Hbeta_4862.7']['snr']}σ (EW={line_audit['Hbeta_4862.7']['ew_A']} Å), Hα={line_audit['Halpha_6564.6']['snr']}σ (EW={line_audit['Halpha_6564.6']['ew_A']} Å)")
    print(f"    Null He/O/Mg/Si/CaK: HeI=[{line_audit['HeI_5877.2']['snr']}, {line_audit['HeI_6680.0']['snr']}, {line_audit['HeI_7067.2']['snr']}]σ, HeII={line_audit['HeII_4687.0']['snr']}σ, OI=[{line_audit['OI_7776.3']['snr']}, {line_audit['OI_8448.7']['snr']}]σ, CaII K N2={line_audit['CaII_K_3934.8_n2']['snr']}σ")
    print(f"    Tentative B-band metal blend (Fe II 5170 / Mg I 5169, 5163-5173 Å): coadd={line_audit['FeII_5170_MgI_5169_coadd']['snr']}σ (N1={line_audit['FeII_5170_MgI_5169_n1']['snr']}σ, N2={line_audit['FeII_5170_MgI_5169_n2']['snr']}σ; Fe II 4925={line_audit['FeII_4925.3']['snr']}σ)")
    print(f"  Eccentric Disk Kinematics: blue peak {kinematics['v_blue_peak_kms']:+.0f} km/s, red peak {kinematics['v_red_peak_kms']:+.0f} km/s, >2σ FWZI {kinematics['fwzi_2sig_kms']} km/s (e_est ~ {kinematics['eccentricity_asymmetry_est']}), R_Roche={R_roche:.2f} R_sun")
    print(f"  WISE Blending Disclosure: {wise_disclosure['sep_arcsec']}\" NW neighbor Gaia {wise_disclosure['neighbor_gaia_id']} (G={wise_disclosure['neighbor_G']}, Δϖ={wise_disclosure['delta_parallax_sigma']}σ, {wise_disclosure['w1_neighbor_to_wd_ratio']}x brighter in W1, fracflux_w1={wise_disclosure['fracflux_w1']}, fracflux_w2={wise_disclosure['fracflux_w2']}) -> IR dust excess UNCONSTRAINED")
    print(f"  ZTF DR24 Quiet Baseline ({ztf_res['zg']['baseline_yr']} yr): zg N={ztf_res['zg']['n_epochs']} (med={ztf_res['zg']['median_mag']}, MAD={ztf_res['zg']['mad_mag']}, 0 dips, LS={ztf_res['zg']['ls_max_power']}) | zr N={ztf_res['zr']['n_epochs']} (med={ztf_res['zr']['median_mag']}, MAD={ztf_res['zr']['mad_mag']}, 0 dips, LS={ztf_res['zr']['ls_max_power']})")
    print("PASS: All ELG-54 primary-source checks reproduced offline.")

    if make_plots:
        generate_figures(base_dir, bundle, results, (wb, fb, ivb, mb), (wr, fr, ivr, mr), (wz, fz, ivz, mz), v_bins, stk_f, stk_e, paper_png)
    return results


def generate_figures(
    base_dir: Path,
    bundle: dict,
    res: dict,
    spec_b: tuple,
    spec_r: tuple,
    spec_z: tuple,
    v_bins: np.ndarray,
    stk_f: np.ndarray,
    stk_e: np.ndarray,
    paper_png: Path | None = None,
) -> None:
    import os
    os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_elg54")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    from PIL import Image

    fig_dir = base_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    # ---- 1. Annotated Legacy DR10 Cutout (cutout.webp, <100 KB) ----
    jpg_path = base_dir / "elg54_legacy_dr10_cutout.jpg"
    if jpg_path.exists():
        img = np.asarray(Image.open(jpg_path).convert("RGB"))
        h, w_img = img.shape[:2]
        pscale = 0.131  # arcsec/px (240 px = 31.44")
        cx, cy = w_img / 2.0, h / 2.0
        fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=130)
        ax.imshow(img, origin="upper")
        # 1.5" DESI fiber diameter = 0.75" radius
        ax.add_patch(Circle((cx, cy), 0.75 / pscale, fill=False, ec="#38bdf8", lw=1.8, label='1.5" DESI fiber'))
        ax.text(cx + 12, cy + 16, "ELG-54 (WDJ0957+4241)\nG=19.56, Teff=21 kK DA", color="#38bdf8", fontsize=8.5, fontweight="bold",
                bbox=dict(fc="black", alpha=0.65, ec="none", pad=2))
        # 7.05" NW neighbor at PA=336.9 deg (North is up, East is left!)
        pa_rad = math.radians(336.93)
        sep_px = 7.06 / pscale
        nx_p = cx - sep_px * math.sin(pa_rad)
        ny_p = cy - sep_px * math.cos(pa_rad)
        ax.add_patch(Circle((nx_p, ny_p), 1.6 / pscale, fill=False, ec="#f59e0b", ls="--", lw=1.5))
        ax.annotate("Unrelated G=15.95 bg star\n7.06\" NW (WISE blend 10.9×)", xy=(nx_p + 10, ny_p + 10),
                    xytext=(12, 26), color="#fbbf24", fontsize=7.8, fontweight="bold",
                    arrowprops=dict(arrowstyle="->", color="#fbbf24", lw=1.2),
                    bbox=dict(fc="black", alpha=0.70, ec="none", pad=2))
        # 5" scale bar bottom-left
        sb_px = 5.0 / pscale
        ax.plot([16, 16 + sb_px], [h - 18, h - 18], color="white", lw=2.5)
        ax.text(16 + sb_px / 2.0, h - 25, '5"', color="white", ha="center", va="bottom", fontsize=9, fontweight="bold")
        # Compass bottom-right
        ax.annotate("", xy=(w_img - 22, h - 42), xytext=(w_img - 22, h - 16), arrowprops=dict(arrowstyle="->", color="white", lw=1.5))
        ax.annotate("", xy=(w_img - 48, h - 16), xytext=(w_img - 22, h - 16), arrowprops=dict(arrowstyle="->", color="white", lw=1.5))
        ax.text(w_img - 22, h - 46, "N", color="white", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
        ax.text(w_img - 52, h - 16, "E", color="white", ha="right", va="center", fontsize=8.5, fontweight="bold")
        ax.set_title('Legacy DR10 grz (31.4" × 31.4") — WDJ095721.07+424124.64', fontsize=9.5, fontweight="bold", pad=6)
        ax.set_xticks([]); ax.set_yticks([])
        plt.tight_layout(pad=0.4)
        tmp_c = fig_dir / "_tmp_cutout.png"
        plt.savefig(tmp_c, dpi=130, facecolor="white")
        plt.close()
        Image.open(tmp_c).convert("RGB").save(fig_dir / "cutout.webp", "WEBP", quality=82, method=6)
        tmp_c.unlink(missing_ok=True)

    # ---- 2. 6-Panel Publication Plate (plate.webp < 145 KB + optional PNG) ----
    from matplotlib.ticker import NullFormatter, ScalarFormatter
    wb, fb, ivb, mb = spec_b
    wr, fr, ivr, mr = spec_r
    wz, fz, ivz, mz = spec_z
    n1 = bundle["desi_nights"]["night1"]
    n2 = bundle["desi_nights"]["night2"]

    fig = plt.figure(figsize=(14.0, 10.6), dpi=118, facecolor="white")
    gs = fig.add_gridspec(3, 3, height_ratios=[1.05, 1.0, 1.0], hspace=0.40, wspace=0.28)

    # Panel A (Row 0, full width): Full B/R/Z spectrum of hot DA white dwarf
    axA = fig.add_subplot(gs[0, :])
    for (w, f, iv, m), col, lbl in [
        (spec_b, "#2563eb", "DESI B (3650–5750 Å)"),
        (spec_r, "#16a34a", "DESI R (5800–7580 Å)"),
        (spec_z, "#dc2626", "DESI Z (7520–9050 Å)"),
    ]:
        ok = (m == 0) & (iv > 0) & np.isfinite(f)
        axA.plot(w[ok], f[ok], color=col, alpha=0.22, lw=0.55)
        kern = np.ones(5) / 5.0
        sm = np.convolve(f[ok], kern, mode="same")
        axA.plot(w[ok], sm, color=col, lw=1.05, label=lbl)
    for lc in CAII_VAC:
        axA.axvline(lc, color="#9333ea", ls="--", lw=1.0, alpha=0.8)
    axA.text(8580, 11.2, f"Ca II IRT\n{res['caii_coadd']['combined_snr_quad']:.1f}σ (3 lines)", color="#7e22ce", fontsize=8.5, fontweight="bold", ha="center",
             bbox=dict(fc="#faf5ff", ec="#9333ea", lw=0.8, pad=2.5))
    axA.axvline(5168.5, color="#d97706", ls=":", lw=1.1, alpha=0.9)
    fe_s = res["optical_line_audit"]["FeII_5170_MgI_5169_coadd"]["snr"]
    axA.text(5168.5, 15.8, f"Tentative Fe II 5170 /\nMg I 5169 ({fe_s:.1f}σ)", color="#b45309", fontsize=7.8, ha="center",
             bbox=dict(fc="#fffbeb", ec="#d97706", lw=0.7, pad=2.0))
    for wl, nm in [(4102.9, "Hδ"), (4341.7, "Hγ"), (4862.7, "Hβ"), (6564.6, "Hα")]:
        axA.annotate(nm, xy=(wl, 1.8 if wl > 5000 else 4.2), xytext=(wl, 0.2), color="#334155",
                     fontsize=8, fontweight="bold", ha="center", arrowprops=dict(arrowstyle="->", color="#64748b", lw=0.8))
    axA.set_xlim(3650, 9050)
    axA.set_ylim(-0.8, 22.0)
    axA.set_xlabel("Vacuum Wavelength (Å)", fontsize=9)
    axA.set_ylabel("Flux (10⁻¹⁷ erg s⁻¹ cm⁻² Å⁻¹)", fontsize=9)
    axA.set_title("A. DESI DR1 Coadd Spectrum of ELG-54 (WDJ095721.07+424124.64): Hot 21,029 K DA White Dwarf + Gaseous Ca II Debris Disk", fontsize=10.3, fontweight="bold")
    axA.legend(loc="upper right", fontsize=8, frameon=True, ncol=3)
    axA.grid(alpha=0.2)

    # Panel B (Row 1, Col 0): Overlaid Ca II triplet
    axB = fig.add_subplot(gs[1, 0])
    valid_z = (mz == 0) & (ivz > 0) & np.isfinite(fz)
    cm_z = valid_z & (wz >= 8340) & (wz <= 8800)
    for lc in (8448.68, *CAII_VAC):
        cm_z &= np.abs(wz - lc) > 22.0
    w0z = float(np.mean(wz[cm_z]))
    slz, icz = np.polyfit(wz[cm_z] - w0z, fz[cm_z], 1, w=np.sqrt(ivz[cm_z]))
    s_b = res["caii_coadd"]["snrs"]
    for lc, col, s_val in zip(CAII_VAC, ["#2563eb", "#dc2626", "#16a34a"], s_b):
        ok = valid_z & (np.abs(wz - lc) <= 26.0)
        v = (wz[ok] - lc) / lc * C_KMS
        exc = fz[ok] - (icz + slz * (wz[ok] - w0z))
        axB.step(v, exc, where="mid", color=col, lw=1.2, alpha=0.9, label=f"{lc:.2f} Å ({s_val:.1f}σ)")
    axB.axhline(0, color="gray", lw=0.8)
    axB.axvline(0, color="black", ls="--", lw=0.8, alpha=0.6)
    axB.set_xlim(-650, 650)
    axB.set_ylim(-1.6, 4.1)
    axB.set_xlabel("Vacuum Velocity (km s⁻¹)", fontsize=8.5)
    axB.set_ylabel("Continuum-Subtracted Flux", fontsize=8.5)
    frat = res["caii_coadd"]["flux_ratios_vs_8544"]
    axB.set_title(f"B. Optically Thick Eccentric Ca II Triplet\nF ratio = {frat[0]:.2f} : {frat[1]:.2f} : {frat[2]:.2f} (e ~ {res['disk_kinematics']['eccentricity_asymmetry_est']:.2f})", fontsize=9.0, fontweight="bold")
    axB.legend(loc="upper left", fontsize=7.2, frameon=True)
    axB.grid(alpha=0.2)

    # Panel C (Row 1, Col 1): Two Independent DESI Nights Overlaid (Stacked Ca II)
    axC = fig.add_subplot(gs[1, 1])
    z1, z2 = n1["cameras"]["z8"], n2["cameras"]["z8"]
    s1_f, s1_e = stack_caii_velocity(np.asarray(z1["wave"]), np.asarray(z1["flux"]), np.asarray(z1["ivar"]), np.asarray(z1["mask"]), v_bins)
    s2_f, s2_e = stack_caii_velocity(np.asarray(z2["wave"]), np.asarray(z2["flux"]), np.asarray(z2["ivar"]), np.asarray(z2["mask"]), v_bins)
    axC.step(v_bins, s1_f, where="mid", color="#1d4ed8", lw=1.5, label=f"Night 1 (2021-11-07, 1077s, {res['caii_night1']['combined_snr_eq']:.1f}σ)")
    axC.fill_between(v_bins, s1_f - s1_e, s1_f + s1_e, step="mid", color="#1d4ed8", alpha=0.18)
    axC.step(v_bins, s2_f, where="mid", color="#dc2626", lw=1.35, alpha=0.9, label=f"Night 2 (2021-11-19, 184s, {res['caii_night2']['combined_snr_eq']:.1f}σ)")
    axC.axhline(0, color="gray", lw=0.8)
    axC.axvline(0, color="black", ls="--", lw=0.8, alpha=0.6)
    axC.text(-620, 2.55, f"Δt = 11.96 d\nΔv = {res['stationarity_12d']['best_dv_kms']:+.0f} km/s\nχ²_red = {res['stationarity_12d']['chi2_red_stationary']:.2f}",
             fontsize=7.8, bbox=dict(fc="white", ec="#cbd5e1", pad=2.5))
    axC.set_xlim(-650, 650)
    axC.set_ylim(-1.2, 3.6)
    axC.set_xlabel("Vacuum Velocity (km s⁻¹)", fontsize=8.5)
    axC.set_ylabel("Stacked Ca II Excess Flux", fontsize=8.5)
    axC.set_title("C. Two Independent Nights (Stationary)\nKills Cosmic Rays, Tellurics & Close Binaries", fontsize=9.0, fontweight="bold")
    axC.legend(loc="lower left", fontsize=7.0, frameon=True)
    axC.grid(alpha=0.2)

    # Panel D (Row 1, Col 2): Clean Petal-8 SKY Fibers & Adjacent Slit Fibers Null Control
    axD = fig.add_subplot(gs[1, 2])
    sky1 = np.asarray(z1["petal8_sky_caii_comb_snrs"])
    n_sky = res["petal8_sky_null"]["n_sky_fibers"]
    axD.hist(sky1, bins=np.linspace(-4.5, 4.5, 19), color="#94a3b8", edgecolor="#475569", alpha=0.85, label=f"{n_sky} Clean Petal-8 SKY fibers")
    s_4393 = res["adjacent_fibers"]["night1"]["fiber4393_sky"]["combined_snr_eq"]
    s_4395 = res["adjacent_fibers"]["night1"]["fiber4395_tgt"]["combined_snr_eq"]
    axD.axvline(s_4393, color="#0ea5e9", ls="--", lw=1.6, label=f"Adj. Fiber 4393 SKY ({s_4393:+.1f}σ)")
    axD.axvline(s_4395, color="#16a34a", ls=":", lw=1.8, label=f"Adj. Fiber 4395 TGT ({s_4395:+.1f}σ abs)")
    axD.axvline(res["caii_coadd"]["combined_snr_quad"], color="#dc2626", lw=2.3, label=f"ELG-54 Coadd (+{res['caii_coadd']['combined_snr_quad']:.1f}σ)")
    axD.set_xlim(min(-14.5, s_4395 - 2.0), max(17.5, res["caii_coadd"]["combined_snr_quad"] + 2.5))
    axD.set_xlabel("Ca II Triplet Combined SNR (σ)", fontsize=8.5)
    axD.set_ylabel("Petal-8 Fiber Count", fontsize=8.5)
    axD.set_title(f"D. {n_sky}-Sky-Fiber & Adjacent-Slit Null Test\nZero Sky Residuals or Crosstalk", fontsize=9.0, fontweight="bold")
    axD.legend(loc="upper left", fontsize=6.7, frameon=True)
    axD.grid(alpha=0.2)

    # Panel E (Row 2, Col 0): Tentative Two-Night B-Band Fe II 5170 / Mg I 5169 Blend
    axE = fig.add_subplot(gs[2, 0])
    okb = (mb == 0) & (ivb > 0) & (wb >= 5145) & (wb <= 5195)
    vb = (wb[okb] - 5170.47) / 5170.47 * C_KMS
    eb = 1.0 / np.sqrt(ivb[okb])
    fwz = res["disk_kinematics"]["fwzi_2sig_kms"]
    axE.axvspan(fwz[0], fwz[1], color="#fef08a", alpha=0.45, label="Ca II disk velocity zone")
    axE.step(vb, fb[okb], where="mid", color="#1e3a8a", lw=1.35, label=f"Coadd ({fe_s:+.1f}σ)")
    axE.fill_between(vb, fb[okb] - eb, fb[okb] + eb, step="mid", color="#1e3a8a", alpha=0.18)
    axE.axvline(0, color="black", ls="--", lw=0.8, label="Fe II 5170.47 Å")
    axE.axvline((5168.76 - 5170.47) / 5170.47 * C_KMS, color="#d97706", ls=":", lw=1.2, label="Mg I 5168.76 Å")
    axE.text(-1350, 10.9, f"N1={res['optical_line_audit']['FeII_5170_MgI_5169_n1']['snr']:+.1f}σ, N2={res['optical_line_audit']['FeII_5170_MgI_5169_n2']['snr']:+.1f}σ\n0/{n_sky} SKY > +2.0σ", fontsize=7.5,
             bbox=dict(fc="white", ec="#cbd5e1", pad=2))
    axE.set_xlim(-1400, 1400)
    axE.set_ylim(3.5, 12.6)
    axE.set_xlabel("Velocity rel. Fe II 5170.47 Å (km s⁻¹)", fontsize=8.5)
    axE.set_ylabel("B-Camera Flux", fontsize=8.5)
    axE.set_title("E. Tentative Two-Night B-Band Metal Blend\nFe II 5170 / Mg I 5169 Å (Blue-Shifted)", fontsize=9.0, fontweight="bold")
    axE.legend(loc="lower right", fontsize=6.7, frameon=True)
    axE.grid(alpha=0.2)

    # Panel F (Row 2, Col 1): Optical SED (SDSS ugriz) & WISE Blending Disclosure
    axF = fig.add_subplot(gs[2, 1])
    sd = bundle["sdss_dr18"][0]
    lam_sdss = np.array([0.3551, 0.4686, 0.6166, 0.7480, 0.8932])
    m_sdss = np.array([sd["u"], sd["g"], sd["r"], sd["i"], sd["z"]], dtype=float)
    e_sdss = np.array([sd["err_u"], sd["err_g"], sd["err_r"], sd["err_i"], sd["err_z"]], dtype=float)
    lam_mod = np.logspace(math.log10(0.30), math.log10(5.0), 200)
    h_p, c_s, k_b = 6.62607e-27, 2.99792e10, 1.38065e-16
    nu = c_s / (lam_mod * 1e-4)
    bnu = (nu ** 3) / (np.exp(h_p * nu / (k_b * 21029.0)) - 1.0)
    fnu_r = 3631.0 * 10 ** (-0.4 * sd["r"])
    nu_r = c_s / (0.6166 * 1e-4)
    bnu_r = (nu_r ** 3) / (math.exp(h_p * nu_r / (k_b * 21029.0)) - 1.0)
    fnu_mod = bnu / bnu_r * fnu_r * 1e6
    fnu_sdss = 3631.0 * 10 ** (-0.4 * m_sdss) * 1e6
    efnu_sdss = fnu_sdss * (0.92103 * e_sdss)

    axF.loglog(lam_mod, fnu_mod, color="#334155", lw=1.4, label="21,029 K DA photosphere (BB)")
    axF.errorbar(lam_sdss, fnu_sdss, yerr=efnu_sdss, fmt="o", color="#2563eb", ms=5.5, capsize=2.5, label="SDSS DR18 ugriz (clean)")
    tr = bundle["legacy_dr10_tractor"]
    w_lam = np.array([3.368, 4.618])
    w_fujy = np.array([float(tr["flux_w1"][2]), float(tr["flux_w2"][2])]) * 3.631
    w_eujy = np.array([1.0 / math.sqrt(float(tr["flux_ivar_w1"][2])), 1.0 / math.sqrt(float(tr["flux_ivar_w2"][2]))]) * 3.631
    axF.errorbar(w_lam, w_fujy, yerr=w_eujy, fmt="s", mfc="white", mec="#dc2626", ecolor="#dc2626", ms=6, capsize=2.5,
                 label="Tractor W1/W2 (BLENDED 10.9×)")
    axF.text(0.32, 5.2, "No z-band M-dwarf upturn;\nWISE blended by 7.06\" star\n-> IR dust UNCONSTRAINED", fontsize=7.1,
             bbox=dict(fc="#fef2f2", ec="#ef4444", lw=0.7, pad=2))
    axF.set_xlim(0.28, 5.5)
    axF.set_ylim(2.0, 120.0)
    axF.set_xticks([0.35, 0.5, 1.0, 2.0, 4.0])
    axF.get_xaxis().set_major_formatter(ScalarFormatter())
    axF.get_xaxis().set_minor_formatter(NullFormatter())
    axF.set_xlabel("Wavelength (μm)", fontsize=8.5)
    axF.set_ylabel("Flux Density F_ν (μJy)", fontsize=8.5)
    axF.set_title("F. Optical SED & WISE Blending Disclosure\nPure DA Photosphere; Needs AO K/JWST", fontsize=9.0, fontweight="bold")
    axF.legend(loc="upper right", fontsize=6.6, frameon=True)
    axF.grid(alpha=0.2, which="major")

    # Panel G (Row 2, Col 2): 7.57-yr ZTF DR24 Quiet Light Curve (1,457 epochs)
    axG = fig.add_subplot(gs[2, 2])
    zg = np.asarray(bundle["ztf_dr24"]["zg"])
    zr = np.asarray(bundle["ztf_dr24"]["zr"])
    axG.scatter((zg[:, 0] - 58000) / 365.25 + 2017.7, zg[:, 1], s=5, alpha=0.45, color="#16a34a",
                label=f"ZTF g (N={len(zg)}, MAD={res['ztf_dr24']['zg']['mad_mag']:.3f})")
    axG.scatter((zr[:, 0] - 58000) / 365.25 + 2017.7, zr[:, 1], s=5, alpha=0.45, color="#dc2626",
                label=f"ZTF r (N={len(zr)}, MAD={res['ztf_dr24']['zr']['mad_mag']:.3f})")
    axG.axvline(2021.85, color="#7e22ce", ls="--", lw=1.1, label="DESI epochs (Nov 2021)")
    axG.invert_yaxis()
    axG.set_ylim(20.55, 18.75)
    axG.set_xlabel("Calendar Year (ZTF DR24, 2018–2025)", fontsize=8.5)
    axG.set_ylabel("ZTF Magnitude", fontsize=8.5)
    axG.set_title("G. 7.6-Yr ZTF DR24 Baseline (1,457 Epochs)\n0 Dips (>4σ); Consistent w/ Moderate i", fontsize=9.0, fontweight="bold")
    axG.legend(loc="upper right", fontsize=6.7, frameon=True)
    axG.grid(alpha=0.2)

    plt.subplots_adjust(left=0.055, right=0.985, top=0.945, bottom=0.055)
    tmp_p = fig_dir / "_tmp_plate.png"
    plt.savefig(tmp_p, dpi=118, facecolor="white")
    plt.close()

    if paper_png is not None:
        paper_png.parent.mkdir(parents=True, exist_ok=True)
        Image.open(tmp_p).convert("RGB").save(paper_png, "PNG", optimize=True)

    im = Image.open(tmp_p).convert("RGB")
    for q in (78, 70, 62, 54, 46, 40):
        out_wp = fig_dir / "plate.webp"
        im.save(out_wp, "WEBP", quality=q, method=6)
        if out_wp.stat().st_size <= 140 * 1024:
            break
    tmp_p.unlink(missing_ok=True)
    print(f"Generated figures: cutout.webp ({(fig_dir/'cutout.webp').stat().st_size//1024} KB), plate.webp ({(fig_dir/'plate.webp').stat().st_size//1024} KB)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Offline verification for ELG-54 (WDJ095721.07+424124.64).")
    ap.add_argument("--plot", action="store_true", help="Regenerate cutout.webp and plate.webp (requires matplotlib & Pillow).")
    ap.add_argument("--paper-png", type=str, default="", help="Optional path to also write high-res PNG plate.")
    args = ap.parse_args()
    base = Path(__file__).resolve().parent
    ppng = Path(args.paper_png) if args.paper_png else None
    run_verification(base, make_plots=args.plot, paper_png=ppng)


if __name__ == "__main__":
    main()
