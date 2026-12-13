#!/usr/bin/env python3
"""Bus-DeMeo / Roman WFI 7-to-8-Band Spectrophotometric Taxonomy Library.

Implements the pre-registered rules frozen in work/RULES.md (2026-12-12):
- Roman WFI filter pivot wavelengths and Galactic dust extinction coefficients.
- DeMeo et al. (2009, Icarus 202, 160) canonical taxonomic templates interpolated
  to Roman WFI bands.
- Pre-registered spectral diagnostics: slope S' (%/100 nm), 1 um band depth D_1um,
  2 um band depth D_2um, linear chi2_nu, template chi2 fits, and Tier-1 / Tier-2
  M-type (Xk/M) metallic-core candidate classification.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np

# Roman WFI imaging filter pivot wavelengths (microns)
FILT_WAVE = {
    "f062": 0.620,
    "f087": 0.869,
    "f106": 1.060,
    "f129": 1.293,
    "f146": 1.464,
    "f158": 1.577,
    "f184": 1.842,
    "f213": 2.125,
}

# Standard 7-band sequence (Program 1020)
FILTS_7 = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
FILTS_8 = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]

# Galactic extinction A_lambda / E(B-V) for Rv=3.1 (Schlafly & Finkbeiner 2011 / Fitzpatrick 1999)
A_OVER_EBV = {
    "f062": 2.62,
    "f087": 1.54,
    "f106": 1.09,
    "f129": 0.78,
    "f146": 0.62,
    "f158": 0.56,
    "f184": 0.43,
    "f213": 0.34,
}

# Theoretical CALSPEC Solar (G2V) AB colors m_sun(f) - m_sun(f129)
# Reference: Bohlin et al. 2014 sun_reference_stis_002 / Willmer 2018 ApJS 236, 47
# (Cross-checked and superseded by empirical in-field Gaia DR4 G2V solar-analog calibration!)
THEORETICAL_SUN_COLOR_VS_F129 = {
    "f062": +0.115,
    "f087": -0.068,
    "f106": -0.105,
    "f129":  0.000,
    "f146": -0.015,
    "f158": -0.042,
    "f184": +0.125,
    "f213": +0.398,
}

# Canonical DeMeo et al. (2009, Icarus 202, 160) Bus-DeMeo mean reflectance templates
# normalized to R(0.620 um) = 1.0 at Roman WFI pivot wavelengths.
BUS_DEMEO_TEMPLATES = {
    "M_Xk": {
        "f062": 1.000, "f087": 1.078, "f106": 1.117, "f129": 1.194,
        "f146": 1.252, "f158": 1.291, "f184": 1.369, "f213": 1.447,
    },
    "M_X": {
        "f062": 1.000, "f087": 1.115, "f106": 1.192, "f129": 1.298,
        "f146": 1.375, "f158": 1.433, "f184": 1.558, "f213": 1.683,
    },
    "S": {
        "f062": 1.000, "f087": 0.991, "f106": 1.000, "f129": 1.157,
        "f146": 1.228, "f158": 1.269, "f184": 1.194, "f213": 1.185,
    },
    "Sq": {
        "f062": 1.000, "f087": 0.916, "f106": 0.925, "f129": 1.112,
        "f146": 1.190, "f158": 1.234, "f184": 1.159, "f213": 1.140,
    },
    "Q": {
        "f062": 1.000, "f087": 0.838, "f106": 0.848, "f129": 1.010,
        "f146": 1.055, "f158": 1.076, "f184": 0.990, "f213": 0.981,
    },
    "V": {
        "f062": 1.000, "f087": 0.716, "f106": 0.780, "f129": 1.083,
        "f146": 1.145, "f158": 1.174, "f184": 0.807, "f213": 0.881,
    },
    "A": {
        "f062": 1.000, "f087": 0.912, "f106": 0.807, "f129": 1.053,
        "f146": 1.280, "f158": 1.421, "f184": 1.509, "f213": 1.561,
    },
    "C": {
        "f062": 1.000, "f087": 1.000, "f106": 1.000, "f129": 1.020,
        "f146": 1.032, "f158": 1.040, "f184": 1.050, "f213": 1.059,
    },
    "B": {
        "f062": 1.000, "f087": 0.949, "f106": 0.918, "f129": 0.908,
        "f146": 0.902, "f158": 0.898, "f184": 0.898, "f213": 0.898,
    },
    "D": {
        "f062": 1.000, "f087": 1.204, "f106": 1.352, "f129": 1.528,
        "f146": 1.650, "f158": 1.741, "f184": 1.926, "f213": 2.111,
    },
    "L": {
        "f062": 1.000, "f087": 1.120, "f106": 1.130, "f129": 1.157,
        "f146": 1.180, "f158": 1.194, "f184": 1.213, "f213": 1.241,
    },
}

TEMPLATE_COMPLEX = {
    "M_Xk": "X/M",
    "M_X": "X/M",
    "S": "S",
    "Sq": "S",
    "Q": "Q",
    "V": "V",
    "A": "A",
    "C": "C",
    "B": "C",
    "D": "D",
    "L": "L",
}


def compute_reflectance_from_ab(
    ab_mags: dict[str, float],
    ab_errs: dict[str, float],
    sun_color_vs_ref: dict[str, float],
    ref_filt: str = "f129",
    sys_floor_mag: float = 0.02,
) -> tuple[dict[str, float], dict[str, float]]:
    """Convert Roman AB magnitudes and empirical G2V solar colors into normalized reflectance R(f)."""
    if ref_filt not in ab_mags or not np.isfinite(ab_mags[ref_filt]):
        # Fall back to first available anchor in priority order
        for fb in ("f129", "f158", "f106", "f062"):
            if fb in ab_mags and np.isfinite(ab_mags[fb]):
                ref_filt = fb
                break
    m_ref = ab_mags[ref_filt]
    s_ref = sun_color_vs_ref[ref_filt]
    R = {}
    R_err = {}
    for f, m in ab_mags.items():
        if not np.isfinite(m) or f not in sun_color_vs_ref:
            continue
        dm_ast = m - m_ref
        dm_sun = sun_color_vs_ref[f] - s_ref
        r_val = 10.0 ** (-0.4 * (dm_ast - dm_sun))
        em = float(ab_errs.get(f, 0.05))
        if not np.isfinite(em):
            em = 0.05
        # Include photometric error + systematic floor (not double-counting ref error in relative profile)
        sig_m = np.hypot(em, sys_floor_mag)
        R[f] = float(r_val)
        R_err[f] = float(r_val * 0.921034 * sig_m)
    # Rescale so R(f062) = 1.0 (or linear fit at 0.620 = 1.0 if f062 present)
    norm = R.get("f062", None)
    if norm is None or not np.isfinite(norm) or norm <= 0:
        norm = float(np.median(list(R.values()))) if R else 1.0
    for f in list(R.keys()):
        R[f] /= norm
        R_err[f] /= norm
    return R, R_err


def classify_spectrum(
    R: dict[str, float],
    R_err: dict[str, float],
    p_V: float | None = None,
    p_V_err: float | None = None,
) -> dict:
    """Apply pre-registered RULES.md spectrophotometric & albedo classification."""
    filts = [f for f in FILTS_8 if f in R and np.isfinite(R[f]) and np.isfinite(R_err.get(f, np.nan)) and R_err[f] > 0]
    n_filts = len(filts)

    has_f062 = "f062" in filts
    has_1um = ("f087" in filts) or ("f106" in filts)
    has_cont = ("f158" in filts) or ("f129" in filts)
    has_2um = ("f184" in filts) or ("f213" in filts)
    coverage_ok = (n_filts >= 5) and has_f062 and has_1um and has_cont and has_2um

    if n_filts < 4:
        return {
            "n_filts": n_filts, "coverage_ok": False,
            "slope_pct_100nm": np.nan, "slope_err": np.nan,
            "D_1um": np.nan, "D_1um_err": np.nan,
            "D_2um": np.nan, "D_2um_err": np.nan,
            "chi2_nu_lin": np.nan, "best_template": "NONE",
            "best_complex": "UNCLASSIFIED", "chi2_nu_best": np.nan,
            "chi2_xk": np.nan, "chi2_nu_xk": np.nan,
            "chi2_silicate_min": np.nan, "delta_chi2_sil_minus_xk": np.nan,
            "roman_class": "INCOMPLETE", "m_tier": "NONE",
        }

    # 1. Weighted linear fit across continuum bands (f062, f129, f158, f213) for S'
    cont_filts = [f for f in ("f062", "f129", "f158", "f213") if f in filts]
    if len(cont_filts) < 3:
        cont_filts = filts
    x_c = np.array([FILT_WAVE[f] - 0.620 for f in cont_filts])
    y_c = np.array([R[f] for f in cont_filts])
    w_c = np.array([1.0 / (R_err[f] ** 2) for f in cont_filts])
    # Weighted linear regression y = a + b*x
    S0 = np.sum(w_c)
    Sx = np.sum(w_c * x_c)
    Sy = np.sum(w_c * y_c)
    Sxx = np.sum(w_c * x_c * x_c)
    Sxy = np.sum(w_c * x_c * y_c)
    det = S0 * Sxx - Sx * Sx
    if det > 0:
        a_c = (Sxx * Sy - Sx * Sxy) / det
        b_c = (S0 * Sxy - Sx * Sy) / det
        sig_b = np.sqrt(S0 / det)
    else:
        a_c, b_c, sig_b = 1.0, 0.0, np.nan
    slope_pct = 10.0 * (b_c / max(a_c, 1e-3))
    slope_err = 10.0 * (sig_b / max(a_c, 1e-3))

    # Full-band weighted linear fit for linearity chi2_nu
    x_all = np.array([FILT_WAVE[f] - 0.620 for f in filts])
    y_all = np.array([R[f] for f in filts])
    e_all = np.array([R_err[f] for f in filts])
    w_all = 1.0 / (e_all ** 2)
    S0a, Sxa, Sya = np.sum(w_all), np.sum(w_all * x_all), np.sum(w_all * y_all)
    Sxxa, Sxya = np.sum(w_all * x_all * x_all), np.sum(w_all * x_all * y_all)
    deta = S0a * Sxxa - Sxa * Sxa
    if deta > 0:
        a_all = (Sxxa * Sya - Sxa * Sxya) / deta
        b_all = (S0a * Sxya - Sxa * Sya) / deta
        chi2_lin = float(np.sum(((y_all - (a_all + b_all * x_all)) / e_all) ** 2))
        chi2_nu_lin = chi2_lin / max(1, n_filts - 2)
    else:
        chi2_nu_lin = np.nan

    # 2. Continuum chord from f062 to f158 (or f129 fallback) for D_1um and D_2um
    f_red_anchor = "f158" if "f158" in filts else ("f129" if "f129" in filts else None)
    if has_f062 and f_red_anchor is not None:
        w0, w1 = FILT_WAVE["f062"], FILT_WAVE[f_red_anchor]
        r0, e0 = R["f062"], R_err["f062"]
        r1, e1 = R[f_red_anchor], R_err[f_red_anchor]

        def chord_val_err(wl: float) -> tuple[float, float]:
            t = (wl - w0) / (w1 - w0)
            rc = (1.0 - t) * r0 + t * r1
            ec = np.hypot((1.0 - t) * e0, t * e1)
            return rc, ec

        # D_1um across available f087 / f106
        d1_vals, d1_vars = [], []
        for fb in ("f087", "f106"):
            if fb in filts:
                rc, ec = chord_val_err(FILT_WAVE[fb])
                if rc > 0:
                    ratio = R[fb] / rc
                    var_ratio = (R_err[fb] / rc) ** 2 + (R[fb] * ec / (rc ** 2)) ** 2
                    d1_vals.append(1.0 - ratio)
                    d1_vars.append(var_ratio)
        if d1_vals:
            inv_v = np.array([1.0 / v for v in d1_vars])
            D_1um = float(np.sum(np.array(d1_vals) * inv_v) / np.sum(inv_v))
            D_1um_err = float(np.sqrt(1.0 / np.sum(inv_v)))
        else:
            D_1um, D_1um_err = np.nan, np.nan

        # D_2um at f184 (or f213 if f184 missing)
        f2_band = "f184" if "f184" in filts else ("f213" if "f213" in filts else None)
        if f2_band is not None:
            rc2, ec2 = chord_val_err(FILT_WAVE[f2_band])
            if rc2 > 0:
                ratio2 = R[f2_band] / rc2
                D_2um = float(1.0 - ratio2)
                D_2um_err = float(np.sqrt((R_err[f2_band] / rc2) ** 2 + (R[f2_band] * ec2 / (rc2 ** 2)) ** 2))
            else:
                D_2um, D_2um_err = np.nan, np.nan
        else:
            D_2um, D_2um_err = np.nan, np.nan
    else:
        D_1um, D_1um_err, D_2um, D_2um_err = np.nan, np.nan, np.nan, np.nan

    # 3. Bus-DeMeo template fitting (optimal overall scale factor alpha per template)
    t_chi2 = {}
    for tname, tdict in BUS_DEMEO_TEMPLATES.items():
        t_vec = np.array([tdict[f] for f in filts])
        alpha = float(np.sum(w_all * y_all * t_vec) / np.sum(w_all * t_vec * t_vec))
        chi2 = float(np.sum(((y_all - alpha * t_vec) / e_all) ** 2))
        t_chi2[tname] = chi2

    dof = max(1, n_filts - 1)
    best_tpl = min(t_chi2, key=t_chi2.get)
    best_chi2_nu = t_chi2[best_tpl] / dof
    chi2_xk = min(t_chi2["M_Xk"], t_chi2["M_X"])
    chi2_nu_xk = chi2_xk / dof
    chi2_sil = min(t_chi2["S"], t_chi2["Sq"], t_chi2["Q"], t_chi2["V"])
    delta_chi2_sil_xk = chi2_sil - chi2_xk

    # 4. Pre-registered RULES.md classification decision tree
    pv_valid = (p_V is not None) and np.isfinite(p_V) and (p_V > 0)
    is_featureless_red = (
        coverage_ok
        and np.isfinite(slope_pct) and (2.0 <= slope_pct <= 12.0)
        and np.isfinite(D_1um) and (D_1um < 0.04)
        and np.isfinite(D_2um) and (D_2um < 0.04)
        and (chi2_nu_xk <= 2.5)
        and (delta_chi2_sil_xk >= 4.0)
    )

    m_tier = "NONE"
    if is_featureless_red:
        if pv_valid:
            if 0.10 <= p_V <= 0.35:
                roman_class = "M_cand"
                m_tier = "TIER1_ALBEDO_CONFIRMED"
            elif p_V > 0.35:
                roman_class = "E_cand"
                m_tier = "E_HIGH_ALBEDO"
            elif 0.08 <= p_V < 0.10:
                roman_class = "Xk_M_borderline_pv"
                m_tier = "TIER2_BORDERLINE_PV"
            else:
                roman_class = "P_D_dark"
                m_tier = "REJECTED_LOW_PV"
        else:
            roman_class = "Xk_M_spec_no_pv"
            m_tier = "TIER2_SPEC_NO_PV"
    elif not coverage_ok:
        roman_class = "INCOMPLETE"
    elif np.isfinite(D_1um) and (D_1um >= 0.05 or (np.isfinite(D_2um) and D_2um >= 0.05)) and TEMPLATE_COMPLEX[best_tpl] in ("S", "Q", "V", "A"):
        roman_class = TEMPLATE_COMPLEX[best_tpl]
    elif np.isfinite(slope_pct) and slope_pct < 1.5 and (not np.isfinite(D_1um) or D_1um < 0.05) and (not np.isfinite(D_2um) or D_2um < 0.05):
        roman_class = "C"
    else:
        roman_class = TEMPLATE_COMPLEX[best_tpl]

    return {
        "n_filts": n_filts,
        "coverage_ok": bool(coverage_ok),
        "slope_pct_100nm": round(float(slope_pct), 3) if np.isfinite(slope_pct) else np.nan,
        "slope_err": round(float(slope_err), 3) if np.isfinite(slope_err) else np.nan,
        "D_1um": round(float(D_1um), 4) if np.isfinite(D_1um) else np.nan,
        "D_1um_err": round(float(D_1um_err), 4) if np.isfinite(D_1um_err) else np.nan,
        "D_2um": round(float(D_2um), 4) if np.isfinite(D_2um) else np.nan,
        "D_2um_err": round(float(D_2um_err), 4) if np.isfinite(D_2um_err) else np.nan,
        "chi2_nu_lin": round(float(chi2_nu_lin), 3) if np.isfinite(chi2_nu_lin) else np.nan,
        "best_template": best_tpl,
        "best_complex": TEMPLATE_COMPLEX[best_tpl],
        "chi2_nu_best": round(float(best_chi2_nu), 3),
        "chi2_xk": round(float(chi2_xk), 3),
        "chi2_nu_xk": round(float(chi2_nu_xk), 3),
        "chi2_silicate_min": round(float(chi2_sil), 3),
        "delta_chi2_sil_minus_xk": round(float(delta_chi2_sil_xk), 3),
        "roman_class": roman_class,
        "m_tier": m_tier,
    }
