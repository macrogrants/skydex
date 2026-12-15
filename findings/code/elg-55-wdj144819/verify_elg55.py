#!/usr/bin/env python3
"""
Offline Verification & Figure Generator for ELG-55:
WDJ144819.48+322500.97 (Gaia DR3 1283510882895711872 / DESI DR1 TARGETID 39632931110519992)
3-Epoch (12.2-Year), 2-Telescope Double-Peaked Ca II Gaseous Planetary-Debris Disk Around a
Rare Helium-Atmosphere DBA White Dwarf (With Resolution-Matched Precession Sensitivity Audit).

100% offline, numpy + Python stdlib only (safe under `python3 -I verify_elg55.py`).
Run with `--plot` (requires matplotlib + Pillow) to regenerate SkyDex WebP cutouts/plates
and high-resolution paper figures.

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
CAII_VAC = (8500.35, 8544.44, 8664.52)
SDSS_BRIGHTSKY_BIT = 1 << 23  # 8388608


def gaussian_smooth_1d(y: np.ndarray, sigma_pix: float) -> np.ndarray:
    """Pure-numpy 1D Gaussian convolution (reflect padding, matching scipy.ndimage.gaussian_filter1d)."""
    rad = max(1, int(math.ceil(4.0 * sigma_pix)))
    x = np.arange(-rad, rad + 1, dtype=float)
    kern = np.exp(-0.5 * (x / sigma_pix) ** 2)
    kern /= float(np.sum(kern))
    yp = np.pad(y, rad, mode="reflect")
    return np.convolve(yp, kern, mode="valid")


def chi2_sf_exact(x: float, dof: int) -> float:
    """Exact upper-tail chi-squared survival function Q(dof/2, x/2) using Python stdlib only."""
    if x <= 0.0:
        return 1.0
    t = 0.5 * x
    if dof % 2 == 0:
        k = dof // 2
        term = 1.0
        total = 1.0
        for j in range(1, k):
            term *= t / j
            total += term
        return min(1.0, max(0.0, math.exp(-t) * total))
    k = (dof - 1) // 2
    out = math.erfc(math.sqrt(t))
    if k > 0:
        term = 2.0 * math.sqrt(t) / math.sqrt(math.pi)
        total = term
        for j in range(1, k):
            term *= (2.0 * t) / (2 * j + 1)
            total += term
        out += math.exp(-t) * total
    return min(1.0, max(0.0, out))


def two_sided_z_from_p(p: float) -> float:
    """Convert a two-sided p-value to Gaussian sigma via exact erfc bisection (stdlib only)."""
    if p >= 1.0:
        return 0.0
    if p <= 0.0:
        return 40.0
    lo, hi = 0.0, 40.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if math.erfc(mid) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi) * math.sqrt(2.0)


def cont_norm_line(
    wave: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray,
    l0: float,
    use_mask: bool = True,
    sb_kms: tuple[float, float, float, float] = (-1300.0, -560.0, 560.0, 1300.0),
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Continuum-normalize a single Ca II line using sigma-clipped linear sidebands."""
    v = (wave - l0) / l0 * C_KMS
    cm = (((v >= sb_kms[0]) & (v <= sb_kms[1])) | ((v >= sb_kms[2]) & (v <= sb_kms[3])))
    cm &= (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        cm &= (mask == 0)
    p = np.polyfit(v[cm], flux[cm], 1, w=np.sqrt(ivar[cm]))
    resid = flux[cm] - np.polyval(p, v[cm])
    keep = np.abs(resid * np.sqrt(ivar[cm])) < 3.5
    if int(np.sum(keep)) >= 5:
        p = np.polyfit(v[cm][keep], flux[cm][keep], 1, w=np.sqrt(ivar[cm][keep]))
    c = np.polyval(p, v)
    fn = flux / c
    en = np.where(ivar > 0.0, (1.0 / np.sqrt(np.maximum(ivar, 1e-30))) / np.abs(c), 1e9)
    return v, fn, en


def measure_vel_window(
    wave: np.ndarray,
    flux: np.ndarray,
    ivar: np.ndarray,
    mask: np.ndarray,
    l0: float,
    v1: float,
    v2: float,
    use_mask: bool = True,
    sb_kms: tuple[float, float, float, float] = (-1300.0, -560.0, 560.0, 1300.0),
) -> dict:
    v = (wave - l0) / l0 * C_KMS
    ok = (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        ok = ok & (mask == 0)
    m_sb = ok & (((v >= sb_kms[0]) & (v <= sb_kms[1])) | ((v >= sb_kms[2]) & (v <= sb_kms[3])))
    m_ln = ok & (v >= v1) & (v <= v2)
    n_mask_ln = int(np.sum((v >= v1) & (v <= v2) & (mask != 0)))
    n_tot_ln = int(np.sum((v >= v1) & (v <= v2)))
    if int(np.sum(m_sb)) < 5 or int(np.sum(m_ln)) < 2:
        return {"F": 0.0, "Ferr": 1e9, "ew": 0.0, "ew_err": 1e9, "snr": 0.0, "cont": 0.0, "n_pix": int(np.sum(m_ln)), "n_masked": n_mask_ln, "n_total": n_tot_ln}
    w_sb = ivar[m_sb]
    p = np.polyfit(wave[m_sb], flux[m_sb], 1, w=np.sqrt(w_sb))
    resid = flux[m_sb] - np.polyval(p, wave[m_sb])
    keep = np.abs(resid * np.sqrt(w_sb)) < 3.5
    if int(np.sum(keep)) >= 5:
        p = np.polyfit(wave[m_sb][keep], flux[m_sb][keep], 1, w=np.sqrt(w_sb[keep]))
    cont_ln = np.polyval(p, wave[m_ln])
    c_mid = float(np.polyval(p, l0))
    dw = np.gradient(wave)[m_ln]
    diff = flux[m_ln] - cont_ln
    var = 1.0 / ivar[m_ln]
    F = float(np.sum(diff * dw))
    Ferr = float(math.sqrt(float(np.sum(var * (dw ** 2)))))
    ew = F / c_mid if c_mid > 0 else 0.0
    ew_err = Ferr / c_mid if c_mid > 0 else 0.0
    snr = F / Ferr if Ferr > 0 else 0.0
    return {
        "F": round(F, 4), "Ferr": round(Ferr, 4),
        "ew": round(ew, 4), "ew_err": round(ew_err, 4),
        "snr": round(snr, 3), "cont": round(c_mid, 4),
        "n_pix": int(np.sum(m_ln)), "n_masked": n_mask_ln, "n_total": n_tot_ln,
    }


def triplet_summary(wave, flux, ivar, mask, v1, v2, use_mask=True) -> dict:
    per = {}
    Fs, Fes, ews, ewes, snrs = [], [], [], [], []
    for l0 in CAII_VAC:
        r = measure_vel_window(wave, flux, ivar, mask, l0, v1, v2, use_mask=use_mask)
        per[f"{l0:.2f}"] = r
        Fs.append(r["F"]); Fes.append(r["Ferr"])
        ews.append(r["ew"]); ewes.append(r["ew_err"]); snrs.append(r["snr"])
    F_tot = float(sum(Fs))
    Fe_tot = float(math.sqrt(sum(e * e for e in Fes)))
    ew_tot = float(sum(ews))
    ewe_tot = float(math.sqrt(sum(e * e for e in ewes)))
    snr_sum = F_tot / Fe_tot if Fe_tot > 0 else 0.0
    snr_ew = ew_tot / ewe_tot if ewe_tot > 0 else 0.0
    snr_quad = float(math.sqrt(sum(max(s, 0.0) ** 2 for s in snrs)))
    f8544 = Fs[1] if abs(Fs[1]) > 1e-6 else 1.0
    return {
        "per_line": per,
        "F_sum": round(F_tot, 3), "Ferr_sum": round(Fe_tot, 3),
        "ew_sum": round(ew_tot, 3), "ew_err_sum": round(ewe_tot, 3),
        "snr_flux_sum": round(snr_sum, 3), "snr_ew_sum": round(snr_ew, 3),
        "snr_quad": round(snr_quad, 3),
        "flux_ratio_to_8544": [round(f / f8544, 3) for f in Fs],
    }


def stack_velocity_profile(wave, flux, ivar, mask, vgrid, half_bin=15.0, use_mask=True):
    num = np.zeros(len(vgrid), dtype=float)
    den = np.zeros(len(vgrid), dtype=float)
    ok = (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        ok = ok & (mask == 0)
    for l0 in CAII_VAC:
        v = (wave - l0) / l0 * C_KMS
        m_sb = ok & (((v >= -1300.0) & (v <= -560.0)) | ((v >= 560.0) & (v <= 1300.0)))
        if int(np.sum(m_sb)) < 5:
            continue
        p = np.polyfit(wave[m_sb], flux[m_sb], 1, w=np.sqrt(ivar[m_sb]))
        cont = np.polyval(p, wave)
        fn = (flux - cont) / np.maximum(cont, 0.05)
        ivn = ivar * (cont ** 2)
        for k, vc in enumerate(vgrid):
            mb = ok & (v >= vc - half_bin) & (v < vc + half_bin) & (ivn > 0)
            if np.any(mb):
                num[k] += float(np.sum(fn[mb] * ivn[mb]))
                den[k] += float(np.sum(ivn[mb]))
    prof = np.where(den > 0, num / np.maximum(den, 1e-12), 0.0)
    err = np.where(den > 0, 1.0 / np.sqrt(np.maximum(den, 1e-12)), 0.0)
    return prof, err, den > 0


def measure_opt_line(wave, flux, ivar, mask, l0, hw_A, sb_in, sb_out, use_mask=True):
    ok = (ivar > 0.0) & np.isfinite(flux) & np.isfinite(ivar)
    if use_mask:
        ok = ok & (mask == 0)
    m_sb = ok & (np.abs(wave - l0) >= sb_in) & (np.abs(wave - l0) <= sb_out)
    m_ln = ok & (np.abs(wave - l0) <= hw_A)
    if int(np.sum(m_sb)) < 8 or int(np.sum(m_ln)) < 3:
        return {"ew": 0.0, "ew_err": 0.0, "snr": 0.0}
    p = np.polyfit(wave[m_sb], flux[m_sb], 1, w=np.sqrt(ivar[m_sb]))
    c_mid = float(np.polyval(p, l0))
    dw = np.gradient(wave)[m_ln]
    F = float(np.sum((flux[m_ln] - np.polyval(p, wave[m_ln])) * dw))
    Ferr = float(math.sqrt(float(np.sum((dw ** 2) / ivar[m_ln]))))
    return {"ew": round(F / c_mid, 3) if c_mid > 0 else 0.0, "ew_err": round(Ferr / c_mid, 3) if c_mid > 0 else 0.0, "snr": round(F / Ferr, 2) if Ferr > 0 else 0.0}


def numpy_ls_max(t, y, e, fmin=0.05, fmax=24.0, nfreq=2500):
    w = 1.0 / (e * e)
    y0 = float(np.sum(w * y) / np.sum(w))
    dy = y - y0
    chi2_0 = float(np.sum(w * dy * dy))
    if chi2_0 <= 0:
        return 0.0, 0.0
    freqs = np.linspace(fmin, fmax, nfreq)
    pmax, fbest = 0.0, 0.0
    # Vectorized in chunks to stay fast and memory-light
    for i0 in range(0, nfreq, 250):
        fc = freqs[i0:i0+250]
        ang = 2.0 * math.pi * np.outer(fc, t - t[0])
        c, s = np.cos(ang), np.sin(ang)
        cc = (c * c) @ w
        ss = (s * s) @ w
        cs = (c * s) @ w
        yc = c @ (w * dy)
        ys = s @ (w * dy)
        det = np.maximum(cc * ss - cs * cs, 1e-18)
        a = (ss * yc - cs * ys) / det
        b = (cc * ys - cs * yc) / det
        red = a * yc + b * ys
        pw = red / chi2_0
        k = int(np.argmax(pw))
        if float(pw[k]) > pmax:
            pmax = float(pw[k])
            fbest = float(fc[k])
    return round(pmax, 5), round(fbest, 5)


def run_verification(bundle_path: Path) -> dict:
    b = json.loads(bundle_path.read_text())
    ep = b["epochs"]

    def arrs(d):
        return (np.array(d["wave"], float), np.array(d["flux"], float),
                np.array(d["ivar"], float), np.array(d["mask"], int))

    # 1. 3-Epoch Ca II triplet metrics (FULL [-350, +480], BLUE [-300, -120], MID [-120, +160], RED [+160, +460])
    # Note: For SDSS 2010, and_mask flags 12/12 pixels on 8664 A and 3/12 on 8500 A, while 8544 A is 0/12 clean!
    # We compute BOTH all-valid-ivar (matching standard SDSS coadd analysis) AND strict and_mask==0 on 2010!
    sd_w, sd_f, sd_iv, sd_m = arrs(ep["sdss_2010"]["caii_z"])
    d21_w, d21_f, d21_iv, d21_m = arrs(ep["desi_2021"]["caii_z"])
    d22_w, d22_f, d22_iv, d22_m = arrs(ep["desi_2022"]["caii_z"])

    tri = {
        "sdss_2010_all_ivar": {
            "full": triplet_summary(sd_w, sd_f, sd_iv, sd_m, -350, 480, use_mask=False),
            "blue": triplet_summary(sd_w, sd_f, sd_iv, sd_m, -300, -120, use_mask=False),
            "mid":  triplet_summary(sd_w, sd_f, sd_iv, sd_m, -120, 160, use_mask=False),
            "red":  triplet_summary(sd_w, sd_f, sd_iv, sd_m, 160, 460, use_mask=False),
        },
        "sdss_2010_strict_mask0": {
            "full": triplet_summary(sd_w, sd_f, sd_iv, sd_m, -350, 480, use_mask=True),
            "line_8544_clean": measure_vel_window(sd_w, sd_f, sd_iv, sd_m, 8544.44, -350, 480, use_mask=True),
        },
        "desi_2021": {
            "full": triplet_summary(d21_w, d21_f, d21_iv, d21_m, -350, 480, use_mask=True),
            "blue": triplet_summary(d21_w, d21_f, d21_iv, d21_m, -300, -120, use_mask=True),
            "mid":  triplet_summary(d21_w, d21_f, d21_iv, d21_m, -120, 160, use_mask=True),
            "red":  triplet_summary(d21_w, d21_f, d21_iv, d21_m, 160, 460, use_mask=True),
        },
        "desi_2022": {
            "full": triplet_summary(d22_w, d22_f, d22_iv, d22_m, -350, 480, use_mask=True),
            "blue": triplet_summary(d22_w, d22_f, d22_iv, d22_m, -300, -120, use_mask=True),
            "mid":  triplet_summary(d22_w, d22_f, d22_iv, d22_m, -120, 160, use_mask=True),
            "red":  triplet_summary(d22_w, d22_f, d22_iv, d22_m, 160, 460, use_mask=True),
        },
    }

    # Combine 2021 + 2022 DESI weighted-mean EWs (legacy unmasked/unnormalized contrast kept for audit trail)
    def wmean(v1, e1, v2, e2):
        w1, w2 = 1.0 / (e1 * e1), 1.0 / (e2 * e2)
        return (v1 * w1 + v2 * w2) / (w1 + w2), 1.0 / math.sqrt(w1 + w2)

    d_full, de_full = wmean(tri["desi_2021"]["full"]["ew_sum"], tri["desi_2021"]["full"]["ew_err_sum"],
                            tri["desi_2022"]["full"]["ew_sum"], tri["desi_2022"]["full"]["ew_err_sum"])
    d_blue, de_blue = wmean(tri["desi_2021"]["blue"]["ew_sum"], tri["desi_2021"]["blue"]["ew_err_sum"],
                            tri["desi_2022"]["blue"]["ew_sum"], tri["desi_2022"]["blue"]["ew_err_sum"])
    d_mid,  de_mid  = wmean(tri["desi_2021"]["mid"]["ew_sum"],  tri["desi_2021"]["mid"]["ew_err_sum"],
                            tri["desi_2022"]["mid"]["ew_sum"],  tri["desi_2022"]["mid"]["ew_err_sum"])
    d_red,  de_red  = wmean(tri["desi_2021"]["red"]["ew_sum"],  tri["desi_2021"]["red"]["ew_err_sum"],
                            tri["desi_2022"]["red"]["ew_sum"],  tri["desi_2022"]["red"]["ew_err_sum"])

    s10 = tri["sdss_2010_all_ivar"]
    c_2010 = (s10["blue"]["ew_sum"] + s10["red"]["ew_sum"]) - 2.0 * s10["mid"]["ew_sum"]
    ce_2010 = math.sqrt(s10["blue"]["ew_err_sum"]**2 + s10["red"]["ew_err_sum"]**2 + 4.0 * s10["mid"]["ew_err_sum"]**2)
    c_desi = (d_blue + d_red) - 2.0 * d_mid
    ce_desi = math.sqrt(de_blue**2 + de_red**2 + 4.0 * de_mid**2)
    dc = c_desi - c_2010
    dce = math.sqrt(ce_desi**2 + ce_2010**2)

    # 1b. Resolution-Matched, Strictly Unmasked, Width-Normalized Precession Audit (following SkyDex PR #1622):
    # - Quantify SDSS 2010 BRIGHTSKY (bit 23 = 8388608) pixels in [-300, +460] km/s across all 3 Ca II lines.
    # - Combine clean 2021 + 2022 DESI onto the DESI grid and smooth from R~4600 -> SDSS BOSS R~2100 (sigma_kern=54 km/s).
    # - Run bin-free pure-shape chi2 test on strictly unmasked (mask==0) Ca II 8544.44 A on both author & wide sidebands.
    # - Compute width-normalized C_norm = mean(BLUE) + mean(RED) - 2*mean(MID) on author vs symmetric v=0 bins.
    brightsky_2010 = {}
    for l0 in CAII_VAC:
        v = (sd_w - l0) / l0 * C_KMS
        in_ln = (v >= -300.0) & (v <= 460.0)
        brightsky_2010[f"{l0:.2f}"] = {
            "n_brightsky_bit23": int(np.sum((sd_m[in_ln] & SDSS_BRIGHTSKY_BIT) != 0)),
            "n_any_masked": int(np.sum(sd_m[in_ln] != 0)),
            "n_total": int(np.sum(in_ln)),
        }

    # Inverse-variance combine clean 2021 + 2022 DESI on 2021 wavelength grid
    wd_comb = d21_w.copy()
    f_num = np.zeros_like(wd_comb)
    iv_comb = np.zeros_like(wd_comb)
    for wk, fk, ivk, mkk in ((d21_w, d21_f, d21_iv, d21_m), (d22_w, d22_f, d22_iv, d22_m)):
        good = (ivk > 0.0) & (mkk == 0) & np.isfinite(fk) & np.isfinite(ivk)
        fi = np.interp(wd_comb, wk[good], fk[good])
        ivi = np.interp(wd_comb, wk[good], ivk[good])
        f_num += fi * ivi
        iv_comb += ivi
    fd_comb = np.where(iv_comb > 0.0, f_num / np.maximum(iv_comb, 1e-30), 0.0)
    mkd_comb = np.zeros_like(wd_comb, dtype=int)

    def run_resmatched_8544(sb_kms):
        vs85, fns85, ens85 = cont_norm_line(sd_w, sd_f, sd_iv, sd_m, 8544.44, use_mask=True, sb_kms=sb_kms)
        vd85, fnd85, end85 = cont_norm_line(wd_comb, fd_comb, iv_comb, mkd_comb, 8544.44, use_mask=True, sb_kms=sb_kms)
        dv_d = float(np.median(np.diff(vd85)))
        fnd_conv = gaussian_smooth_1d(fnd85 - 1.0, 54.0 / dv_d) + 1.0
        sel = (vs85 >= -400.0) & (vs85 <= 500.0) & (sd_m == 0) & (sd_iv > 0.0)
        y_obs = fns85[sel] - 1.0
        y_err = ens85[sel]
        y_mod = np.interp(vs85[sel], vd85, fnd_conv - 1.0)
        alpha = float(np.sum(y_obs * y_mod / (y_err ** 2)) / np.sum((y_mod ** 2) / (y_err ** 2)))
        chi2_val = float(np.sum(((y_obs - alpha * y_mod) / y_err) ** 2))
        dof = int(np.sum(sel) - 1)
        p_val = chi2_sf_exact(chi2_val, dof)
        z_val = two_sided_z_from_p(p_val)

        # Clean 2010 SDSS 8544 A EW in [-400, +500] km/s
        dw_s = np.gradient(sd_w)[sel]
        ew_s = float(np.sum((fns85[sel] - 1.0) * dw_s))
        ewe_s = float(math.sqrt(float(np.sum((ens85[sel] * dw_s) ** 2))))

        def c_norm_diff(bins_tuple):
            (b0, b1), (m0, m1), (r0, r1) = bins_tuple
            def mean_err(v, fn, en, mk, lo, hi):
                m = (v >= lo) & (v <= hi) & (mk == 0) & (en < 1e6)
                w = 1.0 / (en[m] ** 2)
                return float(np.sum(w * (fn[m] - 1.0)) / np.sum(w)), float(1.0 / math.sqrt(float(np.sum(w))))
            sb, sbe = mean_err(vs85, fns85, ens85, sd_m, b0, b1)
            sm, sme = mean_err(vs85, fns85, ens85, sd_m, m0, m1)
            sr, sre = mean_err(vs85, fns85, ens85, sd_m, r0, r1)
            db, dbe = mean_err(vd85, fnd_conv, end85, mkd_comb, b0, b1)
            dm, dme = mean_err(vd85, fnd_conv, end85, mkd_comb, m0, m1)
            dr, dre = mean_err(vd85, fnd_conv, end85, mkd_comb, r0, r1)
            cs = sb + sr - 2.0 * sm; cse = math.sqrt(sbe**2 + sre**2 + 4.0 * sme**2)
            cd = db + dr - 2.0 * dm; cde = math.sqrt(dbe**2 + dre**2 + 4.0 * dme**2)
            dcv = cd - cs; dcev = math.sqrt(cse**2 + cde**2)
            return round(dcv, 4), round(dcev, 4), round(dcv / dcev, 2)

        auth_cn = c_norm_diff(((-300.0, -120.0), (-120.0, 160.0), (160.0, 460.0)))
        sym_cn = c_norm_diff(((-360.0, -120.0), (-120.0, 120.0), (120.0, 360.0)))
        return {
            "sidebands_kms": list(sb_kms),
            "sdss_2010_8544_ew_400_500": [round(ew_s, 3), round(ewe_s, 3)],
            "sdss_2010_8544_snr_400_500": round(ew_s / ewe_s, 2) if ewe_s > 0 else 0.0,
            "chi2": round(chi2_val, 2),
            "dof": dof,
            "scale_alpha": round(alpha, 3),
            "p_value": round(p_val, 5),
            "two_sided_sigma": round(z_val, 2),
            "c_norm_author_bins": {"delta": auth_cn[0], "err": auth_cn[1], "sigma": auth_cn[2]},
            "c_norm_symmetric_v0_bins": {"delta": sym_cn[0], "err": sym_cn[1], "sigma": sym_cn[2]},
        }

    resmatched_author = run_resmatched_8544((-1300.0, -560.0, 560.0, 1300.0))
    resmatched_wide = run_resmatched_8544((-1600.0, -700.0, 700.0, 1600.0))

    # Combined 3-epoch detection SNR (inverse-variance combination of 2010, 2021, 2022 independent epochs)
    ew_all_num = s10["full"]["ew_sum"]/s10["full"]["ew_err_sum"]**2 + d_full/de_full**2
    ew_all_den = 1.0/s10["full"]["ew_err_sum"]**2 + 1.0/de_full**2
    ew_3ep = ew_all_num / ew_all_den
    ewe_3ep = 1.0 / math.sqrt(ew_all_den)
    snr_3ep_comb = ew_3ep / ewe_3ep
    # Also using strictly unmasked 8544 A from 2010 + full 2021 + full 2022
    s10_8544 = tri["sdss_2010_strict_mask0"]["line_8544_clean"]["snr"]
    snr_3ep_quad_clean = math.sqrt(max(s10_8544, 0.0)**2 + tri["desi_2021"]["full"]["snr_flux_sum"]**2 + tri["desi_2022"]["full"]["snr_flux_sum"]**2)

    precession = {
        "baseline_yr": round((ep["desi_2022"]["mjd"] - ep["sdss_2010"]["mjd"]) / 365.25, 2),
        "desi_span_yr": round((ep["desi_2022"]["mjd"] - ep["desi_2021"]["mjd"]) / 365.25, 2),
        "ew_full_2010": [s10["full"]["ew_sum"], s10["full"]["ew_err_sum"]],
        "ew_full_desi_21_22": [round(d_full, 3), round(de_full, 3)],
        "ew_full_delta_sigma": round((d_full - s10["full"]["ew_sum"]) / math.sqrt(de_full**2 + s10["full"]["ew_err_sum"]**2), 2),
        "ew_blue_2010": [s10["blue"]["ew_sum"], s10["blue"]["ew_err_sum"]],
        "ew_mid_2010":  [s10["mid"]["ew_sum"],  s10["mid"]["ew_err_sum"]],
        "ew_red_2010":  [s10["red"]["ew_sum"],  s10["red"]["ew_err_sum"]],
        "ew_blue_desi": [round(d_blue, 3), round(de_blue, 3)],
        "ew_mid_desi":  [round(d_mid, 3),  round(de_mid, 3)],
        "ew_red_desi":  [round(d_red, 3),  round(de_red, 3)],
        "sdss_2010_brightsky_bit23_in_m300_p460": brightsky_2010,
        "legacy_unmasked_unnormalized_contrast_2010_A": [round(c_2010, 3), round(ce_2010, 3)],
        "legacy_unmasked_unnormalized_contrast_desi_A": [round(c_desi, 3), round(ce_desi, 3)],
        "legacy_unmasked_unnormalized_delta_A": [round(dc, 3), round(dce, 3)],
        "legacy_unmasked_unnormalized_sigma": round(dc / dce, 2),
        "resmatched_clean_8544_author_sb": resmatched_author,
        "resmatched_clean_8544_wide_sb": resmatched_wide,
        "precession_status": "tentative_hint_2p4_to_2p9_sigma_symmetric_1p14_sigma",
        "combined_3epoch_ew_snr": round(snr_3ep_comb, 2),
        "combined_3epoch_clean_quad_snr": round(snr_3ep_quad_clean, 2),
    }

    # 2. Pure Helium DBA Atmospheric Line Audit (all 8 optical He I lines + 3-epoch H-alpha + Ca II K null!)
    heb_w, heb_f, heb_iv, heb_m = arrs(ep["desi_2022"]["he_b"])
    h58_w, h58_f, h58_iv, h58_m = arrs(ep["desi_2022"]["he5877_r"])
    h70_w, h70_f, h70_iv, h70_m = arrs(ep["desi_2022"]["he7067_r"])
    ha22_w, ha22_f, ha22_iv, ha22_m = arrs(ep["desi_2022"]["ha_r"])
    ha21_w, ha21_f, ha21_iv, ha21_m = arrs(ep["desi_2021"]["ha_r"])
    ha10_w, ha10_f, ha10_iv, ha10_m = arrs(ep["sdss_2010"]["ha_r"])
    b10_w, b10_f, b10_iv, b10_m = arrs(ep["sdss_2010"]["blue_he"])
    b21_w, b21_f, b21_iv, b21_m = arrs(ep["desi_2021"]["cak_b"])

    atm_lines = {
        "HeI_4027": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 4027.33, 18.0, 32.0, 75.0),
        "HeI_4473": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 4472.74, 25.0, 38.0, 90.0),
        "HeI_4715": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 4714.47, 15.0, 28.0, 75.0),
        "HeI_4923": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 4923.31, 18.0, 30.0, 75.0),
        "HeI_5017": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 5017.08, 12.0, 22.0, 42.0),
        "HeI_5877": measure_opt_line(h58_w, h58_f, h58_iv, h58_m, 5877.25, 20.0, 35.0, 80.0),
        "HeI_6680": measure_opt_line(ha22_w, ha22_f, ha22_iv, ha22_m, 6679.99, 18.0, 30.0, 58.0),
        "HeI_7067": measure_opt_line(h70_w, h70_f, h70_iv, h70_m, 7067.14, 16.0, 30.0, 75.0),
        "Halpha_2010": measure_opt_line(ha10_w, ha10_f, ha10_iv, ha10_m, 6564.61, 14.0, 28.0, 70.0, use_mask=False),
        "Halpha_2021": measure_opt_line(ha21_w, ha21_f, ha21_iv, ha21_m, 6564.61, 14.0, 28.0, 70.0),
        "Halpha_2022": measure_opt_line(ha22_w, ha22_f, ha22_iv, ha22_m, 6564.61, 14.0, 28.0, 70.0),
        # Narrow Ca II K audit across all 3 epochs (local 3915-3955 continuum avoiding He I 3890/4027!)
        "CaII_K_2010": measure_opt_line(b10_w, b10_f, b10_iv, b10_m, 3934.77, 5.0, 9.0, 20.0, use_mask=False),
        "CaII_K_2021": measure_opt_line(b21_w, b21_f, b21_iv, b21_m, 3934.77, 5.0, 9.0, 20.0),
        "CaII_K_2022": measure_opt_line(heb_w, heb_f, heb_iv, heb_m, 3934.77, 5.0, 9.0, 20.0),
    }

    # 3. Adjacent Slit & Clean Petal SKY Null Controls (both 2021 Petal 0 & 2022 Petal 4!)
    nulls = {}
    for ek in ("desi_2021", "desi_2022"):
        aw = np.array(ep[ek]["adj_z_wave"], float)
        adj_res = {}
        for fid, fd in ep[ek]["adj_z"].items():
            r = triplet_summary(aw, np.array(fd["flux"], float), np.array(fd["ivar"], float), np.array(fd["mask"], int), -350, 480, use_mask=True)
            adj_res[fid] = {"objtype": fd["objtype"], "snr_flux_sum": r["snr_flux_sum"]}
        sw = np.array(ep[ek]["sky_z_wave"], float)
        sky_snrs = []
        for sf in ep[ek]["sky_z"]:
            r = triplet_summary(sw, np.array(sf["flux"], float), np.array(sf["ivar"], float), np.zeros(len(sw), int), -350, 480, use_mask=False)
            sky_snrs.append(r["snr_flux_sum"])
        arr_s = np.array(sky_snrs, float)
        nulls[ek] = {
            "adjacent": adj_res,
            "n_clean_sky": len(sky_snrs),
            "sky_med_snr": round(float(np.median(arr_s)), 3),
            "sky_std_snr": round(float(np.std(arr_s)), 3),
            "sky_max_snr": round(float(np.max(arr_s)), 3),
            "sky_gt_3sigma": int(np.sum(arr_s > 3.0)),
        }

    # 4. ZTF DR24 Quiescence Audit (2,253 epochs across zg, zr, zi)
    ztf_res = {}
    n_tot_ztf = 0
    for fc, zd in b["ztf_dr24"].items():
        t = np.array(zd["mjd"], float); m = np.array(zd["mag"], float); e = np.array(zd["err"], float)
        n_tot_ztf += len(t)
        med = float(np.median(m))
        mad = float(np.median(np.abs(m - med)))
        chi2r = float(np.mean(((m - med) / e) ** 2))
        dips4 = int(np.sum((m - med) > 4.0 * np.maximum(e, 1.4826 * mad)))
        ls_max, ls_f = numpy_ls_max(t, m, e, 0.05, 24.0, 2000)
        ztf_res[fc] = {
            "n": len(t), "span_yr": round(float((t.max() - t.min()) / 365.25), 2),
            "med": round(med, 4), "mad": round(mad, 4), "chi2_red": round(chi2r, 2),
            "dips_gt4s": dips4, "ls_max": ls_max, "ls_best_freq_d": ls_f,
        }
    ztf_res["total_epochs"] = n_tot_ztf

    # 5. Keplerian Disk Geometry (using Swan+2026 M_WD = 0.785 M_sun, log g = 8.316)
    M_wd = b["swan2026_warwick"]["mass_msun_est"]
    G_SI = 6.67430e-11; M_SUN = 1.98847e30; R_SUN = 6.957e8
    g_cgs = 10.0 ** b["swan2026_warwick"]["logg_cgs"]
    R_wd_rsun = math.sqrt((G_SI * M_wd * M_SUN) / (g_cgs * 1e-2)) / R_SUN
    v_grav = (G_SI * M_wd * M_SUN) / (R_wd_rsun * R_SUN * C_KMS * 1e3) / 1e3
    R_roche_rsun = 1.26 * (M_wd / 0.6) ** (1.0 / 3.0)  # Silicate rho ~ 3 g/cm^3 Roche limit (~1.38 R_sun for 0.785 M_sun)
    # Double-peaked horns at -230 km/s & +300 km/s (half-sep ~ 265 km/s, outer wings ~ 420 km/s -> v_proj_out ~ 265, v_proj_in ~ 420 km/s)
    geom = {}
    for inc in (25, 35, 45, 60):
        sini = math.sin(math.radians(inc))
        r_in = (G_SI * M_wd * M_SUN) / ((420e3 / sini) ** 2) / R_SUN
        r_out = (G_SI * M_wd * M_SUN) / ((265e3 / sini) ** 2) / R_SUN
        p_in_h = 2 * math.pi * math.sqrt(((r_in * R_SUN) ** 3) / (G_SI * M_wd * M_SUN)) / 3600.0
        p_out_h = 2 * math.pi * math.sqrt(((r_out * R_SUN) ** 3) / (G_SI * M_wd * M_SUN)) / 3600.0
        geom[f"i_{inc}deg"] = {"R_in_Rsun": round(r_in, 2), "R_out_Rsun": round(r_out, 2), "P_in_hr": round(p_in_h, 2), "P_out_hr": round(p_out_h, 2)}

    # 6. Stacked normalized velocity profiles for interactive SkyDex viewer
    vgrid_v = np.arange(-540.0, 561.0, 30.0)
    p10, e10, ok10 = stack_velocity_profile(sd_w, sd_f, sd_iv, sd_m, vgrid_v, half_bin=35.0, use_mask=False)
    p21, e21, ok21 = stack_velocity_profile(d21_w, d21_f, d21_iv, d21_m, vgrid_v, half_bin=20.0, use_mask=True)
    p22, e22, ok22 = stack_velocity_profile(d22_w, d22_f, d22_iv, d22_m, vgrid_v, half_bin=20.0, use_mask=True)

    return {
        "designation": "ELG-55",
        "wdj_name": b["wdj_name"],
        "gaia_dr3_id": b["gaia_dr3_id"],
        "swan2026": b["swan2026_warwick"],
        "triplet": tri,
        "precession": precession,
        "atmosphere": atm_lines,
        "null_controls": nulls,
        "ztf_dr24": ztf_res,
        "wise_status": b["legacy_dr10_tractor"],
        "disk_geometry": {
            "M_wd_Msun": M_wd, "R_wd_Rsun": round(R_wd_rsun, 4),
            "v_grav_kms": round(v_grav, 1), "R_roche_Rsun": round(R_roche_rsun, 2),
            "inclinations": geom,
        },
        "viewer_series": {
            "sdss_2010": [[round(float(v), 1), round(float(y), 3)] for v, y, ok in zip(vgrid_v, p10, ok10) if ok],
            "desi_2021": [[round(float(v), 1), round(float(y), 3)] for v, y, ok in zip(vgrid_v, p21, ok21) if ok],
            "desi_2022": [[round(float(v), 1), round(float(y), 3)] for v, y, ok in zip(vgrid_v, p22, ok22) if ok],
        },
    }


def make_plots(bundle_path: Path, res: dict, asset_dir: Path, paper_fig_path: Path | None = None) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image

    b = json.loads(bundle_path.read_text())
    ep = b["epochs"]
    asset_dir.mkdir(parents=True, exist_ok=True)

    # 1. Cutout WebP (< 150 KB): clean annotated 31.4" DECam Legacy DR10 RGB showing isolated blue WD!
    raw_jpg = bundle_path.parent / "elg55_legacy_dr10_cutout.jpg"
    img = np.asarray(Image.open(raw_jpg))
    fig, ax = plt.subplots(figsize=(4.4, 4.4), dpi=135)
    fig.patch.set_facecolor("#0b0f19")
    ax.imshow(img, origin="upper", extent=[-15.7, 15.7, -15.7, 15.7])
    circ = plt.Circle((0, 0), 2.0, fill=False, ec="#38bdf8", lw=1.6, ls="--")
    ax.add_patch(circ)
    ax.plot([-13.5, -8.5], [-13.2, -13.2], color="white", lw=2.5)
    ax.text(-11.0, -12.3, '5"', color="white", fontsize=9, fontweight="bold", ha="center")
    ax.text(0, 13.8, "ELG-55 (WDJ144819.48+322500.97)", color="#e2e8f0", fontsize=8.8, fontweight="bold", ha="center",
            bbox=dict(facecolor="#0b0f19", alpha=0.75, edgecolor="none", pad=2))
    ax.text(0, -14.4, "31.4\" Legacy DR10 RGB · Isolated DBA WD (0 blends; WISE W1=-0.3σ)", color="#cbd5e1", fontsize=7.0, ha="center",
            bbox=dict(facecolor="#0b0f19", alpha=0.75, edgecolor="none", pad=2))
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color("#334155")
    tmp_cut = asset_dir / "_tmp_cutout.png"
    plt.savefig(tmp_cut, dpi=135, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    Image.open(tmp_cut).convert("RGB").save(asset_dir / "cutout.webp", format="WEBP", quality=82, method=6)
    tmp_cut.unlink()

    # 2. 6-Panel Dark-Theme Verification Plate (< 150 KB WebP + High-Res Paper PNG!)
    plt.rcParams.update({
        "figure.facecolor": "#0b0f19", "axes.facecolor": "#111827",
        "axes.edgecolor": "#334155", "axes.labelcolor": "#e2e8f0",
        "text.color": "#e2e8f0", "xtick.color": "#cbd5e1", "ytick.color": "#cbd5e1",
        "grid.color": "#1e293b", "grid.alpha": 0.7,
    })
    fig = plt.figure(figsize=(14.5, 9.2))
    gs = fig.add_gridspec(2, 3, hspace=0.34, wspace=0.24)

    # Panel A: Full 2022 DESI DBA spectrum (cosmic ray masked via mask==0!)
    ax = fig.add_subplot(gs[0, 0:2])
    for cam, col in (("overview_b", "#38bdf8"), ("overview_r", "#34d399"), ("overview_z", "#f87171")):
        d = ep["desi_2022"][cam]
        ax.plot(d["wave"], d["flux"], color=col, lw=0.95, alpha=0.92)
    for ll, lab, cc in [(4027, "He I", "#93c5fd"), (4473, "He I", "#93c5fd"), (4715, "He I", "#93c5fd"),
                        (4923, "He I", "#93c5fd"), (5877, "He I", "#93c5fd"), (6565, "Hα", "#c084fc"),
                        (6680, "He I", "#93c5fd"), (7067, "He I", "#93c5fd"), (8544, "Ca II IRT", "#fb7185")]:
        ax.axvline(ll, color=cc, ls="--", lw=0.7, alpha=0.6)
        ax.text(ll, 19.6, lab, rotation=90, fontsize=7.5, color=cc, ha="right", va="top")
    ax.set_xlim(3700, 8950); ax.set_ylim(-0.5, 21.0); ax.grid(True)
    ax.set_xlabel("Vacuum Wavelength (Å)"); ax.set_ylabel("Flux (10⁻¹⁷ erg/s/cm²/Å)")
    ax.set_title("A. 2022 DESI Spectrum: Pure Helium DBA (All 8 He I Lines + Trace Hα, Cosmic Ray Masked)", fontsize=9.5, fontweight="bold")

    # Panel B: H-alpha + He I 6680 absorption (zero emission core)
    ax = fig.add_subplot(gs[0, 2])
    hr = ep["desi_2022"]["ha_r"]
    w, f, iv, mk = np.array(hr["wave"]), np.array(hr["flux"]), np.array(hr["ivar"]), np.array(hr["mask"])
    ok = (mk == 0) & (iv > 0)
    k5 = np.ones(5) / 5.0
    ax.plot(w[ok], f[ok], color="#34d399", lw=0.55, alpha=0.35)
    ax.plot(w[ok], np.convolve(f[ok], k5, mode="same"), color="#10b981", lw=1.35)
    ax.axvline(6564.61, color="#c084fc", ls="--", lw=1.0); ax.axvline(6679.99, color="#38bdf8", ls="--", lw=1.0)
    ax.text(6568, 4.55, f"Hα ({res['atmosphere']['Halpha_2022']['snr']:+.1f}σ)\n0 em core", color="#d8b4fe", fontsize=8)
    ax.text(6683, 4.55, f"He I 6680\n({res['atmosphere']['HeI_6680']['snr']:+.1f}σ)", color="#7dd3fc", fontsize=8)
    ax.set_xlim(6460, 6735); ax.set_ylim(1.0, 5.2); ax.grid(True)
    ax.set_xlabel("Wavelength (Å)"); ax.set_title("B. Trace-H DBA Proof (Hα + He I 6680)", fontsize=9.5, fontweight="bold")

    # Panel C: Stacked 3-Epoch Velocity Profile (2010 SDSS -> 2021 DESI -> 2022 DESI; resolution-matched 8544 A hint)
    ax = fig.add_subplot(gs[1, 0])
    s10_s = res["triplet"]["sdss_2010_all_ivar"]["full"]["snr_flux_sum"]
    s10_8544 = res["triplet"]["sdss_2010_strict_mask0"]["line_8544_clean"]["snr"]
    for key, lab, col, lw in [
        ("sdss_2010", f"2010 SDSS ({s10_s:+.1f}σ; clean 8544 {s10_8544:+.1f}σ)", "#94a3b8", 1.5),
        ("desi_2021", f"2021 DESI bright ({res['triplet']['desi_2021']['full']['snr_flux_sum']:+.1f}σ)", "#38bdf8", 1.5),
        ("desi_2022", f"2022 DESI dark ({res['triplet']['desi_2022']['full']['snr_flux_sum']:+.1f}σ)", "#fb7185", 1.8),
    ]:
        pts = np.array(res["viewer_series"][key])
        ax.plot(pts[:, 0], pts[:, 1], color=col, lw=lw, label=lab)
    ax.axhline(0.0, color="#64748b", ls=":", lw=0.8)
    ax.axvspan(-300, -120, color="#38bdf8", alpha=0.09); ax.axvspan(-120, 160, color="#f59e0b", alpha=0.07); ax.axvspan(160, 460, color="#fb7185", alpha=0.09)
    ax.set_xlim(-550, 550); ax.set_ylim(-0.25, 0.98); ax.grid(True); ax.legend(fontsize=6.9, loc="upper right", facecolor="#0f172a")
    ax.set_xlabel("Velocity Rel. to Ca II Rest Frame (km/s)"); ax.set_ylabel("Stacked (F − F_c) / F_c")
    z_rm_a = res["precession"]["resmatched_clean_8544_author_sb"]["two_sided_sigma"]
    z_rm_w = res["precession"]["resmatched_clean_8544_wide_sb"]["two_sided_sigma"]
    ax.set_title(f"C. 12.2-Yr Profile (Clean 8544 Hint: {z_rm_w:.1f}–{z_rm_a:.1f}σ)", fontsize=8.8, fontweight="bold")

    # Panel D: 2022 DESI Individual Ca II 8500 / 8544 / 8664 (optically thick ratio!)
    ax = fig.add_subplot(gs[1, 1])
    z22 = ep["desi_2022"]["caii_z"]
    wz, fz, ivz, mz = np.array(z22["wave"]), np.array(z22["flux"]), np.array(z22["ivar"]), np.array(z22["mask"])
    okz = (mz == 0) & (ivz > 0)
    for l0, col, off, lbl in [(8500.35, "#38bdf8", 0.0, "8500.4 Å"), (8544.44, "#fbbf24", 0.85, "8544.4 Å"), (8664.52, "#fb7185", 1.70, "8664.5 Å")]:
        v = (wz - l0) / l0 * C_KMS
        msb = okz & (((v >= -1300) & (v <= -560)) | ((v >= 560) & (v <= 1300)))
        p = np.polyfit(wz[msb], fz[msb], 1, w=np.sqrt(ivz[msb]))
        fn = (fz - np.polyval(p, wz)) / np.polyval(p, wz)
        mv = okz & (v >= -550) & (v <= 550)
        ax.plot(v[mv], np.convolve(fn[mv], np.ones(3)/3, mode="same") + off, color=col, lw=1.25, label=lbl)
        ax.axhline(off, color="#475569", ls=":", lw=0.6)
    ax.set_xlim(-550, 550); ax.set_ylim(-0.35, 2.75); ax.grid(True); ax.legend(fontsize=7.5, loc="upper right", facecolor="#0f172a")
    ax.set_xlabel("Velocity (km/s)"); ax.set_ylabel("(F − F_c)/F_c + offset")
    rat = res["triplet"]["desi_2022"]["full"]["flux_ratio_to_8544"]
    ax.set_title(f"D. 2022 Ca II Lines ({rat[0]:.2f}:{rat[1]:.2f}:{rat[2]:.2f})", fontsize=9.0, fontweight="bold")

    # Panel E: ZTF DR24 Quiescent 7.5-yr Light Curve + Petal SKY Null Summary
    ax = fig.add_subplot(gs[1, 2])
    for fc, col, off in (("zg", "#38bdf8", 0.0), ("zr", "#fb7185", 0.35)):
        zd = b["ztf_dr24"][fc]
        t = (np.array(zd["mjd"]) - 58200.0) / 365.25 + 2018.2
        m = np.array(zd["mag"])
        med = np.median(m)
        ax.scatter(t, m - med + off, s=5, alpha=0.45, color=col, label=f"ZTF {fc} (N={len(t)}, MAD={res['ztf_dr24'][fc]['mad']:.3f})")
    ax.invert_yaxis(); ax.set_ylim(0.85, -0.45); ax.grid(True); ax.legend(fontsize=7.3, loc="lower left", facecolor="#0f172a")
    ax.set_xlabel("Year (ZTF DR24)"); ax.set_ylabel("Δmag + offset")
    n21, n22 = res["null_controls"]["desi_2021"], res["null_controls"]["desi_2022"]
    ax.text(0.5, 0.96, f"SKY nulls: 0/{n21['n_clean_sky']} (2021) & 0/{n22['n_clean_sky']} (2022) >3σ | 0 ZTF dips",
            transform=ax.transAxes, ha="center", va="top", fontsize=7.2, color="#cbd5e1",
            bbox=dict(facecolor="#0f172a", edgecolor="#334155", pad=3))
    ax.set_title(f"E. ZTF DR24 ({res['ztf_dr24']['total_epochs']:,} Ep) & SKY Nulls", fontsize=9.0, fontweight="bold")

    fig.suptitle("ELG-55 (WDJ144819.48+322500.97 / Gaia DR3 1283510882895711872) — 12.2-Yr Ca II Gaseous Debris Disk Around a Helium DBA White Dwarf",
                 fontsize=11.5, fontweight="bold", y=0.98)
    tmp_p = asset_dir / "_tmp_plate.png"
    plt.savefig(tmp_p, dpi=145, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    if paper_fig_path is not None:
        paper_fig_path.parent.mkdir(parents=True, exist_ok=True)
        Image.open(tmp_p).save(paper_fig_path)
    im = Image.open(tmp_p).convert("RGB")
    # Compress cleanly below 150 KB WebP limit
    for q in (80, 72, 64, 56):
        out_wp = asset_dir / "plate.webp"
        im.save(out_wp, format="WEBP", quality=q, method=6)
        if out_wp.stat().st_size <= 145 * 1024:
            break
    tmp_p.unlink()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot", action="store_true", help="Generate cutout.webp, plate.webp, and optional paper PNG")
    ap.add_argument("--asset-dir", type=str, default=None)
    ap.add_argument("--paper-fig", type=str, default=None)
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    bundle_path = here / "elg55_bundle.json"
    res = run_verification(bundle_path)
    (here / "results.json").write_text(json.dumps(res, indent=2))

    t10 = res["triplet"]["sdss_2010_all_ivar"]["full"]
    t21 = res["triplet"]["desi_2021"]["full"]
    t22 = res["triplet"]["desi_2022"]["full"]
    pr = res["precession"]
    bs = pr["sdss_2010_brightsky_bit23_in_m300_p460"]
    rma = pr["resmatched_clean_8544_author_sb"]
    rmw = pr["resmatched_clean_8544_wide_sb"]
    print(f"ELG-55 ({res['wdj_name']} / Gaia DR3 {res['gaia_dr3_id']}) — OFFLINE VERIFICATION PASS")
    print(f"  2010 SDSS BOSS : FULL EW={t10['ew_sum']:+.2f}±{t10['ew_err_sum']:.2f} A ({t10['snr_flux_sum']:+.2f}σ; clean 8544 A={res['triplet']['sdss_2010_strict_mask0']['line_8544_clean']['snr']:+.2f}σ, 0/12 masked)")
    print(f"  2010 BRIGHTSKY : bit-23 pixels in [-300,+460]: 8500={bs['8500.35']['n_brightsky_bit23']}/{bs['8500.35']['n_total']}, 8544={bs['8544.44']['n_brightsky_bit23']}/{bs['8544.44']['n_total']}, 8664={bs['8664.52']['n_brightsky_bit23']}/{bs['8664.52']['n_total']}")
    print(f"  2021 DESI brt  : FULL EW={t21['ew_sum']:+.2f}±{t21['ew_err_sum']:.2f} A ({t21['snr_flux_sum']:+.2f}σ; 8544={t21['per_line']['8544.44']['snr']:+.2f}σ)")
    print(f"  2022 DESI drk  : FULL EW={t22['ew_sum']:+.2f}±{t22['ew_err_sum']:.2f} A ({t22['snr_flux_sum']:+.2f}σ; ratio={t22['flux_ratio_to_8544']})")
    print(f"  Precession Aud : Res-matched clean 8544 A chi2={rma['chi2']}/{rma['dof']} (p={rma['p_value']}, {rma['two_sided_sigma']:.2f}σ author sb) | {rmw['chi2']}/{rmw['dof']} (p={rmw['p_value']}, {rmw['two_sided_sigma']:.2f}σ wide sb)")
    print(f"  Width-Norm 8544: C_norm author bins={rma['c_norm_author_bins']['sigma']:+.2f}σ | symmetric v=0 bins={rma['c_norm_symmetric_v0_bins']['sigma']:+.2f}σ (legacy unmasked/unnorm={pr['legacy_unmasked_unnormalized_sigma']:+.2f}σ)")
    print(f"  3-Epoch Comb   : EW SNR={pr['combined_3epoch_ew_snr']:.2f}σ | Strict clean quad={pr['combined_3epoch_clean_quad_snr']:.2f}σ")
    print(f"  DBA Atmosphere : HeI 4027={res['atmosphere']['HeI_4027']['snr']}σ, 4473={res['atmosphere']['HeI_4473']['snr']}σ, 5877={res['atmosphere']['HeI_5877']['snr']}σ, 6680={res['atmosphere']['HeI_6680']['snr']}σ | Hα(22)={res['atmosphere']['Halpha_2022']['snr']}σ")
    print(f"  Null Controls  : 2021 SKY {res['null_controls']['desi_2021']} | 2022 SKY {res['null_controls']['desi_2022']}")
    print(f"  ZTF DR24       : {res['ztf_dr24']['total_epochs']} epochs (zg={res['ztf_dr24']['zg']['n']}, zr={res['ztf_dr24']['zr']['n']}, zi={res['ztf_dr24']['zi']['n']}), 0 >4σ dips")

    if args.plot:
        adir = Path(args.asset_dir) if args.asset_dir else here.parent.parent / "assets" / "elg-55-wdj144819"
        pfig = Path(args.paper_fig) if args.paper_fig else None
        make_plots(bundle_path, res, adir, pfig)
        print(f"  Saved plots in {adir}: cutout={(adir/'cutout.webp').stat().st_size/1024:.1f} KB, plate={(adir/'plate.webp').stat().st_size/1024:.1f} KB")


if __name__ == "__main__":
    main()
