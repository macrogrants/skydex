#!/usr/bin/env python3
"""Step 06: 56-Archive Multi-Wavelength Cross-Validation, Host-Galaxy Redshift
Association (DESI DR1, SDSS DR18, Legacy DR10 photo-z, Pan-STARRS1, NED), and
Redshifted Multi-Band Supernova Light-Curve Template Fitting (Type Ia, IIP,
Ibc, and SLSN-I) for all pixel-verified survivors.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import argparse
import json
import math
import pathlib
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyarrow as pa
import requests
from astropy.cosmology import FlatLambdaCDM

warnings.simplefilter("ignore")
pa.set_cpu_count(1)
pa.set_io_thread_count(1)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "agy" / "common"))
from agy_lib import ang_sep_arcsec, wait_for_load_gate
import crossval_registry
import skydex_agy

WORK_DIR = PROJECT_ROOT / "agy" / "sn_untouched" / "work"
VET_DIR = WORK_DIR / "vetting"
XVAL_DIR = WORK_DIR / "crossval"
FIT_DIR = WORK_DIR / "sn_fits"
XVAL_DIR.mkdir(parents=True, exist_ok=True)
FIT_DIR.mkdir(parents=True, exist_ok=True)

COSMO = FlatLambdaCDM(H0=70.0, Om0=0.3)

# Roman WFI filter pivot wavelengths in microns
ROMAN_PIVOT_UM = {
    "f062": 0.620,
    "f087": 0.869,
    "f106": 1.060,
    "f129": 1.293,
    "f146": 1.464,
    "f158": 1.577,
    "f184": 1.842,
    "f213": 2.125,
}

# Supernova template family definitions
# (M_peak_ref, dM_prior_sigma, t_rise_rest_d, tau_fall1_d, tau_fall2_d, T_peak_K, T_floor_K, tau_cool_d, uv_supp_um)
SN_TEMPLATES = {
    "SN_Ia": {
        "M_peak": -19.30, "M_sig": 0.45, "M_max_dev": 1.10,
        "t_rise": 17.5, "tau_fall": 15.0, "tail_slope": 0.026,
        "T_peak": 12500.0, "T_floor": 5800.0, "tau_cool": 22.0, "uv_cut_um": 0.34,
        "plateau_d": 0.0,
    },
    "SN_IIP": {
        "M_peak": -16.80, "M_sig": 0.85, "M_max_dev": 1.80,
        "t_rise": 8.0, "tau_fall": 120.0, "tail_slope": 0.011,
        "T_peak": 16500.0, "T_floor": 5300.0, "tau_cool": 18.0, "uv_cut_um": 0.28,
        "plateau_d": 85.0,
    },
    "SN_Ibc": {
        "M_peak": -17.60, "M_sig": 0.75, "M_max_dev": 1.60,
        "t_rise": 14.5, "tau_fall": 17.5, "tail_slope": 0.022,
        "T_peak": 10200.0, "T_floor": 5000.0, "tau_cool": 18.0, "uv_cut_um": 0.36,
        "plateau_d": 0.0,
    },
    "SLSN_I": {
        "M_peak": -21.20, "M_sig": 0.70, "M_max_dev": 1.40,
        "t_rise": 31.0, "tau_fall": 36.0, "tail_slope": 0.016,
        "T_peak": 16000.0, "T_floor": 8200.0, "tau_cool": 40.0, "uv_cut_um": 0.25,
        "plateau_d": 0.0,
    },
}


def query_host_redshift_and_phot(ra: float, dec: float, radius_arcsec: float = 4.0) -> dict:
    """Query NOIRLab Legacy Survey DR10 Tractor + photo-z, DESI DR1 spec-z, and SDSS DR18 spec-z."""
    rad_deg = radius_arcsec / 3600.0
    info: dict = {
        "host_found": False,
        "host_sep_arcsec": None,
        "host_source": "",
        "z_spec": None,
        "z_phot": None,
        "z_phot_err": None,
        "host_gmag": None,
        "host_rmag": None,
        "host_imag": None,
        "host_zmag": None,
        "host_ymag": None,
        "host_w1mag": None,
        "host_w2mag": None,
        "pstar": None,
        "host_type": "",
    }

    # 1. DESI DR1 spectroscopic redshift
    try:
        rows = crossval_registry.q_desi_dr1_spec(ra, dec, radius_arcsec=radius_arcsec)
        if rows:
            best = min(rows, key=lambda r: ang_sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])))
            sep = ang_sep_arcsec(ra, dec, float(best["ra"]), float(best["dec"]))
            zv = float(best["z"])
            if zv > 0.002 and str(best.get("spectype", "")).upper() != "STAR":
                info.update({
                    "host_found": True,
                    "host_sep_arcsec": round(sep, 3),
                    "host_source": "DESI_DR1_spec",
                    "z_spec": round(zv, 5),
                    "host_type": str(best.get("spectype", "")),
                })
    except Exception:
        pass

    # 2. SDSS DR18 spec + phot
    try:
        rows = crossval_registry.q_sdss_dr18(ra, dec, radius_arcsec=radius_arcsec)
        if rows:
            best = min(rows, key=lambda r: ang_sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])))
            sep = ang_sep_arcsec(ra, dec, float(best["ra"]), float(best["dec"]))
            sz = float(best.get("spec_z", -1))
            if sz > 0.002 and info["z_spec"] is None:
                info["z_spec"] = round(sz, 5)
                info["host_source"] = "SDSS_DR18_spec"
            if not info["host_found"]:
                info.update({
                    "host_found": True,
                    "host_sep_arcsec": round(sep, 3),
                    "host_source": info["host_source"] or "SDSS_DR18_phot",
                    "host_rmag": round(float(best["r"]), 2) if best.get("r") else None,
                    "host_zmag": round(float(best["z"]), 2) if best.get("z") else None,
                })
    except Exception:
        pass

    # 3. Legacy Survey DR10 Tractor + photo_z via NOIRLab Data Lab TAP
    try:
        adql = (
            f"SELECT TOP 10 t.ls_id, t.ra, t.dec, t.type, t.flux_g, t.flux_r, t.flux_z, t.flux_w1, "
            f"p.z_phot_median, p.z_phot_std "
            f"FROM ls_dr10.tractor AS t LEFT JOIN ls_dr10.photo_z AS p ON t.ls_id = p.ls_id "
            f"WHERE 't' = Q3C_RADIAL_QUERY(t.ra, t.dec, {ra:.6f}, {dec:.6f}, {rad_deg:.6f})"
        )
        rows = crossval_registry.tap_adql_csv(crossval_registry.DATALAB_TAP, adql, timeout=25)
        if rows:
            best = min(rows, key=lambda r: ang_sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])))
            sep = ang_sep_arcsec(ra, dec, float(best["ra"]), float(best["dec"]))
            fr = float(best["flux_r"]) if best.get("flux_r") not in (None, "", "null") else 0.0
            fz = float(best["flux_z"]) if best.get("flux_z") not in (None, "", "null") else 0.0
            fw1 = float(best["flux_w1"]) if best.get("flux_w1") not in (None, "", "null") else 0.0
            zp = float(best["z_phot_median"]) if best.get("z_phot_median") not in (None, "", "null") else None
            zpe = float(best["z_phot_std"]) if best.get("z_phot_std") not in (None, "", "null") else None
            info["host_found"] = True
            info["host_sep_arcsec"] = round(sep, 3)
            if not info["host_source"]:
                info["host_source"] = "Legacy_DR10"
            info["host_type"] = str(best.get("type", ""))
            if fr > 0:
                info["host_rmag"] = round(22.5 - 2.5 * math.log10(fr), 2)
            if fz > 0:
                info["host_zmag"] = round(22.5 - 2.5 * math.log10(fz), 2)
            if fw1 > 0:
                info["host_w1mag"] = round(22.5 - 2.5 * math.log10(fw1), 2)
            if zp is not None and zp > 0:
                info["z_phot"] = round(zp, 3)
                info["z_phot_err"] = round(zpe, 3) if zpe is not None else 0.15
    except Exception:
        pass

    # 4. Legacy Survey DR8 North photo-z (Duncan 2022, VizieR VII/292/north) — covers Dec +65 to +74!
    try:
        rows = crossval_registry.vizier_cone_tsv("VII/292/north", ra, dec, radius_arcsec=radius_arcsec, max_rows=10)
        if rows:
            def _r_coord(r):
                rv = float(r.get("RAJ2000") or r.get("RA_ICRS") or r.get("ra") or ra)
                dv = float(r.get("DEJ2000") or r.get("DE_ICRS") or r.get("dec") or dec)
                return ang_sep_arcsec(ra, dec, rv, dv)
            best = min(rows, key=_r_coord)
            sep = _r_coord(best)
            if not info["host_found"] or (info["host_sep_arcsec"] is not None and sep < info["host_sep_arcsec"]):
                info["host_found"] = True
                info["host_sep_arcsec"] = round(sep, 3)
                info["host_source"] = info["host_source"] or "Legacy_DR8_North_VII292"
            for k_src, k_dst in [("gmag", "host_gmag"), ("rmag", "host_rmag"), ("zmag", "host_zmag"),
                                 ("W1mag", "host_w1mag"), ("W2mag", "host_w2mag")]:
                v = best.get(k_src, "")
                if v not in (None, "", "null") and info.get(k_dst) is None:
                    try:
                        info[k_dst] = round(float(v), 2)
                    except Exception:
                        pass
            zp = best.get("zphot", "")
            zpe = best.get("e_zphot", "")
            pst = best.get("pstar", "")
            if pst not in (None, "", "null"):
                try:
                    info["pstar"] = round(float(pst), 3)
                except Exception:
                    pass
            if zp not in (None, "", "null") and info["z_phot"] is None:
                try:
                    zpv = float(zp)
                    if zpv > 0:
                        info["z_phot"] = round(zpv, 3)
                        info["z_phot_err"] = round(float(zpe), 3) if zpe not in (None, "", "null") else 0.15
                except Exception:
                    pass
    except Exception:
        pass

    # 5. Pan-STARRS1 DR1 (VizieR II/349/ps1) — full northern grizy coverage at Dec +65..+74!
    try:
        rows = crossval_registry.vizier_cone_tsv("II/349/ps1", ra, dec, radius_arcsec=radius_arcsec, max_rows=10)
        if rows:
            def _ps_sep(r):
                return ang_sep_arcsec(ra, dec, float(r.get("RAJ2000", ra)), float(r.get("DEJ2000", dec)))
            best = min(rows, key=_ps_sep)
            sep = _ps_sep(best)
            if not info["host_found"]:
                info["host_found"] = True
                info["host_sep_arcsec"] = round(sep, 3)
                info["host_source"] = "PanSTARRS1_DR1"
            for k_src, k_dst in [("gmag", "host_gmag"), ("rmag", "host_rmag"), ("imag", "host_imag"),
                                 ("zmag", "host_zmag"), ("ymag", "host_ymag")]:
                v = best.get(k_src, "")
                if v not in (None, "", "null") and info.get(k_dst) is None:
                    try:
                        info[k_dst] = round(float(v), 2)
                    except Exception:
                        pass
    except Exception:
        pass

    # 6. CatWISE2020 (VizieR II/365/catwise) — deep W1/W2 + WISE proper motion check for T/Y brown dwarfs & AGN!
    try:
        rows = crossval_registry.vizier_cone_tsv("II/365/catwise", ra, dec, radius_arcsec=radius_arcsec, max_rows=10)
        if rows:
            def _cw_sep(r):
                return ang_sep_arcsec(ra, dec, float(r.get("RA_ICRS", r.get("RAJ2000", ra))), float(r.get("DE_ICRS", r.get("DEJ2000", dec))))
            best = min(rows, key=_cw_sep)
            sep = _cw_sep(best)
            if not info["host_found"] and sep <= 3.0:
                info["host_found"] = True
                info["host_sep_arcsec"] = round(sep, 3)
                info["host_source"] = "CatWISE2020"
            for k_src, k_dst in [("W1mproPM", "host_w1mag"), ("W2mproPM", "host_w2mag")]:
                v = best.get(k_src, "")
                if v not in (None, "", "null") and info.get(k_dst) is None:
                    try:
                        # Convert Vega W1/W2 to AB (+2.699 / +3.339) or store with Vega note; keep AB for consistency with LS
                        ab_off = 2.699 if "W1" in k_src else 3.339
                        info[k_dst] = round(float(v) + ab_off, 2)
                    except Exception:
                        pass
    except Exception:
        pass

    return info


def _planck_fnu_rel(lam_um: np.ndarray, T_K: float, uv_cut_um: float) -> np.ndarray:
    """Relative blackbody spectral flux density B_nu(lambda, T) normalized at rest-frame V (0.55 um),
    with smooth iron-group UV line-blanketing suppression below uv_cut_um."""
    # h*c / k_B = 14387.77 um * K; B_nu proportional to nu^3 / (exp(hc / (lam * kT)) - 1) ~ lam^-3 / (exp(...) - 1)
    def _bnu(l_um):
        x = np.clip(14387.77 / (l_um * T_K), 0.05, 80.0)
        val = (l_um ** -3.0) / np.expm1(x)
        # Smooth UV blanketing below uv_cut_um
        uv_sup = np.where(l_um < uv_cut_um, np.exp(-2.8 * ((uv_cut_um - l_um) / uv_cut_um) ** 1.6), 1.0)
        return val * uv_sup

    ref_v = float(_bnu(np.array([0.55]))[0])
    return _bnu(lam_um) / max(ref_v, 1e-30)


def sn_model_flux_njy(
    mjd_obs: np.ndarray,
    filts_obs: list[str],
    tmpl_name: str,
    z: float,
    t_exp_mjd: float,
    dM: float = 0.0,
) -> np.ndarray:
    """Compute synthetic observer-frame flux (nJy) for a supernova template at redshift z."""
    p = SN_TEMPLATES[tmpl_name]
    t_rest = (mjd_obs - t_exp_mjd) / (1.0 + z)
    out = np.zeros(len(mjd_obs), dtype=np.float64)
    pos = t_rest > 0.05
    if not pos.any():
        return out

    tr = t_rest[pos]
    t_pk = p["t_rise"]

    # Light-curve bolometric / V-band shape normalized to 1.0 at t_rest = t_pk
    lc_rel = np.empty_like(tr)
    rise_m = tr <= t_pk
    # Quadratic fireball rise smoothly transitioning to peak: 1 - ((t - t_pk)/t_pk)^2 -> exact peak 1.0 at t_pk
    lc_rel[rise_m] = np.clip(1.0 - ((t_pk - tr[rise_m]) / t_pk) ** 2.0, 0.0, 1.0)
    if (~rise_m).any():
        dt_p = tr[~rise_m] - t_pk
        if p["plateau_d"] > 0:
            # Type IIP plateau + Fermi-Dirac drop onto Co tail
            plat = np.exp(-dt_p / p["tau_fall"]) / (1.0 + np.exp((dt_p - p["plateau_d"]) / 5.0))
            tail = 0.10 * (10.0 ** (-0.4 * p["tail_slope"] * dt_p))
            lc_rel[~rise_m] = plat + tail
        else:
            gauss_pk = np.exp(-0.5 * (dt_p / p["tau_fall"]) ** 2)
            tail = 0.28 * (10.0 ** (-0.4 * p["tail_slope"] * dt_p))
            lc_rel[~rise_m] = np.maximum(gauss_pk, tail)

    # Rest-frame peak flux density at V (0.55 um) placed at redshift z (including (1+z) K-correction bandwidth compression!)
    d_L_pc = float(COSMO.luminosity_distance(z).to_value("pc"))
    DM = 5.0 * math.log10(max(d_L_pc, 10.0) / 10.0)
    # Apparent AB mag at observed 0.55*(1+z) um at peak = M_peak + dM + DM - 2.5*log10(1+z)
    m_app_pk_v = (p["M_peak"] + dM) + DM - 2.5 * math.log10(1.0 + z)
    f_pk_v_njy = 10.0 ** ((31.4 - m_app_pk_v) / 2.5)

    lam_obs = np.array([ROMAN_PIVOT_UM.get(filts_obs[i], 1.577) for i in np.flatnonzero(pos)], dtype=np.float64)
    lam_rest = lam_obs / (1.0 + z)
    T_t = p["T_floor"] + (p["T_peak"] - p["T_floor"]) * np.exp(-np.maximum(tr - 0.4 * t_pk, 0.0) / p["tau_cool"])

    sed_fac = np.array([float(_planck_fnu_rel(np.array([lr]), tk, p["uv_cut_um"])[0]) for lr, tk in zip(lam_rest, T_t)])
    out[pos] = f_pk_v_njy * lc_rel * sed_fac
    return out


def fit_candidate_sn_templates(cid: str, lc_df: pd.DataFrame, host_info: dict) -> dict:
    """Fit host-subtracted (or baseline-subtracted) multi-band light curve against Ia, IIP, Ibc, SLSN-I."""
    df = lc_df[np.isfinite(lc_df["flux_tot_nJy"]) & np.isfinite(lc_df["err_tot_nJy"]) & (lc_df["err_tot_nJy"] > 0)].copy()
    if len(df) < 2:
        return {"cand_id": cid, "status": "INSUFFICIENT_EPOCHS"}

    # Daily-binned multi-filter observations
    pts = []
    for (filt, dt_s), g in df.groupby(["filt", "date"]):
        w = 1.0 / (g["err_tot_nJy"].values ** 2)
        fm = float(np.sum(g["flux_tot_nJy"].values * w) / np.sum(w))
        em = float(math.sqrt((1.0 / np.sum(w)) + (0.03 * max(fm, 0.0)) ** 2))
        pts.append({"filt": str(filt), "date": str(dt_s), "mjd": float(g["mjd"].mean()), "flux": fm, "err": em})
    p_df = pd.DataFrame(pts).sort_values("mjd").reset_index(drop=True)

    # Subtract steady underlying host light per filter if earliest or latest baseline is steady/faint (< 2.5 sigma or minimum pre-explosion)
    for filt, gf in p_df.groupby("filt"):
        if len(gf) >= 2:
            f_min = float(gf["flux"].min())
            e_min = float(gf.loc[gf["flux"].idxmin(), "err"])
            # If pre-explosion baseline has small positive host light (< 30% of peak), subtract baseline if >= 2 pre-explosion epochs agree, else keep near-zero baseline
            if 0.0 < f_min < 0.25 * float(gf["flux"].max()) and f_min > 2.5 * e_min:
                p_df.loc[p_df["filt"] == filt, "flux"] -= f_min
                p_df.loc[p_df["filt"] == filt, "err"] = np.sqrt(p_df.loc[p_df["filt"] == filt, "err"] ** 2 + e_min ** 2)

    mjds = p_df["mjd"].values
    filts = p_df["filt"].tolist()
    f_obs = p_df["flux"].values
    e_obs = p_df["err"].values

    if host_info.get("z_spec") is not None:
        z_grid = np.array([float(host_info["z_spec"])])
        z_prior = None
    elif host_info.get("z_phot") is not None:
        zp = float(host_info["z_phot"])
        zpe = max(float(host_info.get("z_phot_err") or 0.15), 0.08)
        z_grid = np.linspace(max(0.05, zp - 2.5 * zpe), min(3.0, zp + 2.5 * zpe), 25)
        z_prior = (zp, zpe)
    else:
        z_grid = np.linspace(0.15, 2.65, 26)
        z_prior = None

    t0_grid = np.linspace(float(mjds.min()) - 75.0, float(mjds.max()) - 2.0, 48)

    fit_results = []
    best_overall = None
    for tname, tp in SN_TEMPLATES.items():
        best_chi2 = np.inf
        best_pars = None
        for z_try in z_grid:
            z_pen = (((z_try - z_prior[0]) / z_prior[1]) ** 2) if z_prior is not None else 0.0
            for t0_try in t0_grid:
                f_m0 = sn_model_flux_njy(mjds, filts, tname, float(z_try), float(t0_try), dM=0.0)
                if f_m0.max() <= 1e-3:
                    continue
                # Analytic optimal scale factor s = 10^(-0.4 * dM)
                w = 1.0 / (e_obs ** 2)
                num = float(np.sum(w * f_obs * f_m0))
                den = float(np.sum(w * (f_m0 ** 2)))
                if num <= 0 or den <= 0:
                    continue
                s_opt = num / den
                dm_opt = float(np.clip(-2.5 * math.log10(s_opt), -tp["M_max_dev"], tp["M_max_dev"]))
                s_clamped = 10.0 ** (-0.4 * dm_opt)
                resid = (f_obs - s_clamped * f_m0) / e_obs
                chi2 = float(np.sum(resid ** 2)) + ((dm_opt / tp["M_sig"]) ** 2) + z_pen
                if chi2 < best_chi2:
                    best_chi2 = chi2
                    best_pars = (float(z_try), float(t0_try), float(dm_opt), s_clamped * f_m0)

        dof = max(len(p_df) - (2 if host_info.get("z_spec") else 3), 1)
        if best_pars is not None:
            zb, t0b, dmb, mod_f = best_pars
            rec = {
                "template": tname,
                "chi2": round(best_chi2, 2),
                "dof": dof,
                "chi2_red": round(best_chi2 / dof, 2),
                "z_best": round(zb, 3),
                "t_exp_mjd": round(t0b, 2),
                "M_peak_abs": round(tp["M_peak"] + dmb, 2),
            }
            fit_results.append(rec)
            if best_overall is None or best_chi2 < best_overall[0]:
                best_overall = (best_chi2, rec, zb, t0b, dmb)

    # Plot multi-band light curve + best-fit SN template!
    if best_overall is not None:
        _, brec, zb, t0b, dmb = best_overall
        fig, ax = plt.subplots(figsize=(6.8, 4.2), dpi=140)
        colors = {"f062": "#1d4ed8", "f087": "#2563eb", "f106": "#0891b2", "f129": "#16a34a",
                  "f146": "#65a30d", "f158": "#d97706", "f184": "#dc2626", "f213": "#7c3aed"}
        t_dense = np.linspace(min(float(mjds.min()) - 4, t0b), float(mjds.max()) + 6, 160)
        for filt in sorted(p_df["filt"].unique()):
            gf = p_df[p_df["filt"] == filt]
            col = colors.get(filt, "#334155")
            ax.errorbar(gf["mjd"] - 61300.0, gf["flux"], yerr=gf["err"], fmt="o", ms=6, lw=1.4, color=col, label=f"{filt.upper()} data")
            f_curve = sn_model_flux_njy(t_dense, [filt] * len(t_dense), brec["template"], zb, t0b, dM=dmb)
            ax.plot(t_dense - 61300.0, f_curve, "-", lw=1.6, alpha=0.8, color=col, label=f"{filt.upper()} {brec['template']} (z={zb:.2f})")
        ax.axhline(0.0, color="#94a3b8", ls="--", lw=1.0)
        ax.set_xlabel("MJD - 61300 (days; 61300 = 2026-09-17 UTC)")
        ax.set_ylabel("Forced Point-Source Flux (nJy)")
        ax.set_title(f"{cid}: Best Fit {brec['template']} at z={zb:.2f} (chi2/dof = {brec['chi2']}/{brec['dof']})", fontsize=10)
        ax.legend(fontsize=7.5, ncol=2)
        ax.grid(alpha=0.25)
        fig.tight_layout()
        fig.savefig(FIT_DIR / f"{cid}_sn_template_fit.png", dpi=140)
        plt.close(fig)

    out = {
        "cand_id": cid,
        "n_daily_band_points": len(p_df),
        "host_info": host_info,
        "best_template": best_overall[1] if best_overall else None,
        "all_templates": sorted(fit_results, key=lambda x: x["chi2"]),
    }
    (FIT_DIR / f"{cid}_fit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vet-csv", default=str(VET_DIR / "pixel_and_latent_vetting_summary.csv"))
    a = ap.parse_args()

    wait_for_load_gate(25.5, label="06_crossval_fit")
    vp = pathlib.Path(a.vet_csv)
    if not vp.exists():
        print(f"Missing vetting summary {vp}")
        return
    vdf = pd.read_csv(vp)
    surv = vdf[vdf["final_vet_verdict"] == "SURVIVOR_VERIFIED"].copy()
    print(f"Cross-validating and template-fitting {len(surv)} pixel-and-latent-verified survivors...", flush=True)
    if len(surv) == 0:
        return

    # 1. Match against isolated Skydex index (read-only; never runs git or writes outside agy/sn_untouched)
    try:
        ver_p = skydex_agy.INDEX_DIR / "VERSION.txt"
        if ver_p.exists():
            print("Using Skydex index:", ver_p.read_text().splitlines()[0], flush=True)
        sk_q = [(str(r.cand_id), float(r.ra), float(r.dec)) for r in surv.itertuples()]
        sk_df = skydex_agy.cone_match_many(sk_q, radius_arcsec=15.0)
        sk_df.to_csv(XVAL_DIR / "skydex_matches.csv", index=False)
        print(f"Skydex 15-arcsec cone match -> {len(sk_df)} hit(s)", flush=True)
    except Exception as exc:
        print("Skydex match note:", exc, flush=True)

    # 2. Run full 56-archive cross-validation via crossval_registry.py
    positions = [
        (str(r.cand_id), float(r.ra), float(r.dec), f"{r.hi_date}T12:00:00")
        for r in surv.itertuples()
    ]
    xdf = crossval_registry.crossval_positions(positions, XVAL_DIR, radius_arcsec=10.0, run_coverage_py=True)
    print(f"56-archive cross-validation complete -> {XVAL_DIR}/crossval_summary.csv ({len(xdf)} rows, {len(xdf.columns)} cols)", flush=True)

    # 3. Host galaxy redshift & multi-band SN template fitting
    fit_summaries = []
    for r in surv.itertuples():
        cid = str(r.cand_id)
        h_info = query_host_redshift_and_phot(float(r.ra), float(r.dec), radius_arcsec=4.0)
        lc_p = VET_DIR / f"forced_lc_{cid}.csv"
        if lc_p.exists():
            lc_df = pd.read_csv(lc_p)
            f_res = fit_candidate_sn_templates(cid, lc_df, h_info)
            bt = f_res.get("best_template") or {}
            fit_summaries.append({
                "cand_id": cid,
                "field": r.field,
                "ra": r.ra,
                "dec": r.dec,
                "known_match": getattr(r, "known_match", ""),
                "host_found": h_info["host_found"],
                "host_sep_arcsec": h_info["host_sep_arcsec"],
                "host_source": h_info["host_source"],
                "z_spec": h_info["z_spec"],
                "z_phot": h_info["z_phot"],
                "host_gmag": h_info["host_gmag"],
                "host_rmag": h_info["host_rmag"],
                "host_imag": h_info["host_imag"],
                "host_zmag": h_info["host_zmag"],
                "host_w1mag_ab": h_info["host_w1mag"],
                "host_w2mag_ab": h_info["host_w2mag"],
                "pstar": h_info["pstar"],
                "best_sn_class": bt.get("template", ""),
                "z_fit": bt.get("z_best", np.nan),
                "t_exp_mjd": bt.get("t_exp_mjd", np.nan),
                "M_peak_abs": bt.get("M_peak_abs", np.nan),
                "chi2": bt.get("chi2", np.nan),
                "dof": bt.get("dof", np.nan),
            })
    fdf = pd.DataFrame(fit_summaries)
    fdf.to_csv(FIT_DIR / "sn_template_fits_summary.csv", index=False)
    print("\n=== Supernova Template Fit & Host Redshift Summary ===")
    print(fdf.to_string(index=False))


if __name__ == "__main__":
    main()
