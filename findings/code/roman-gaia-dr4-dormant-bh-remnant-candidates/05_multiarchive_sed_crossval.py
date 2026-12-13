#!/usr/bin/env python3
"""05_multiarchive_sed_crossval.py: Cross-validate all Roman x Gaia DR4 survivors across:
  1. All 56 registered public astronomical archives (agy/common/crossval_registry.py)
  2. Live 560-finding Skydex index (agy/common/skydex_agy.py) + OpenAlex/arXiv + SIMBAD biblio
  3. Predecessor-exposure persistence check (agy/common/latent_check_agy.py) on both primary
     Roman detections and any close (<3.5") L4 neighbours
  4. Multi-band UV-to-Mid-IR (0.15 - 4.6 um) SED assembly & formal Delta_chi2 luminous-companion
     and equal-mass MS+MS hierarchical-triple exclusion fits (Gate V3).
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

import csv
import io
import json
import math
import pathlib
import subprocess
import urllib.parse
from typing import Any

import numpy as np
import pandas as pd
import requests
from scipy.optimize import minimize

from bh_lib import (
    GENERIC_UA,
    PM_MASS,
    PM_RAD,
    PM_TEFF,
    PROJECT_ROOT,
    WORK_DIR,
    ang_sep_arcsec,
    tap_adql_csv,
    wait_for_load_gate,
)

IRSA_TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
SKYMAPPER_TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
VIZIER_CFA = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"

# Pivot wavelengths (um) and CCM89/O'Donnell Rv=3.1 A_lambda / A_V ratios
BAND_META = {
    "GALEX_FUV": (0.1528, 2.58),
    "GALEX_NUV": (0.2310, 2.65),
    "SM_u": (0.350, 1.56),
    "SM_v": (0.384, 1.47),
    "PS1_g": (0.481, 1.19),
    "SM_g": (0.510, 1.12),
    "Gaia_BP": (0.511, 1.08),
    "Roman_f062": (0.620, 0.87),
    "PS1_r": (0.617, 0.88),
    "SM_r": (0.617, 0.88),
    "Gaia_G": (0.622, 0.83),
    "PS1_i": (0.752, 0.68),
    "Gaia_RP": (0.777, 0.63),
    "SM_i": (0.779, 0.64),
    "PS1_z": (0.866, 0.52),
    "Roman_f087": (0.869, 0.51),
    "SM_z": (0.916, 0.47),
    "PS1_y": (0.962, 0.43),
    "Roman_f106": (1.060, 0.36),
    "2MASS_J": (1.235, 0.282),
    "Roman_f129": (1.293, 0.260),
    "Roman_f146": (1.464, 0.210),
    "Roman_f158": (1.577, 0.185),
    "2MASS_H": (1.662, 0.175),
    "Roman_f184": (1.842, 0.145),
    "Roman_f213": (2.125, 0.117),
    "2MASS_Ks": (2.159, 0.114),
    "WISE_W1": (3.353, 0.056),
    "WISE_W2": (4.603, 0.043),
}

# Constants for exact Planck blackbody AB magnitude at distance d_pc for (Teff_K, R_Rsun)
H_PLANCK = 6.62607015e-27   # erg s
C_LIGHT = 2.99792458e10     # cm/s
K_BOLTZ = 1.380649e-16      # erg/K
RSUN_CM = 6.957e10
PC_CM = 3.08567758149e18


def synth_ab_mag_bb(lam_um: np.ndarray, teff_k: float, rad_rsun: float, dist_pc: float, av_mag: float, a_over_av: np.ndarray) -> np.ndarray:
    """Predicted extinguished AB magnitude of a spherical stellar photosphere (Teff, R) at dist_pc."""
    lam_cm = lam_um * 1e-4
    nu = C_LIGHT / lam_cm
    x = np.clip((H_PLANCK * nu) / (K_BOLTZ * max(teff_k, 300.0)), 1e-4, 500.0)
    b_nu = (2.0 * H_PLANCK * (nu ** 3) / (C_LIGHT ** 2)) / np.expm1(x)
    # Surface flux pi * B_nu diluted by (R / d)^2 (erg s^-1 cm^-2 Hz^-1)
    f_nu = math.pi * b_nu * ((rad_rsun * RSUN_CM) / (dist_pc * PC_CM)) ** 2
    ab0 = -2.5 * np.log10(np.maximum(f_nu, 1e-60)) - 48.60
    return ab0 + av_mag * a_over_av


def vizier_cone_first(sess: requests.Session, catalog: str, ra: float, dec: float, rad_as: float = 3.0) -> dict[str, str]:
    try:
        r = sess.get(
            VIZIER_CFA,
            params={"-source": catalog, "-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": f"{rad_as:.2f}", "-out.max": "3", "-out.add": "_r"},
            timeout=18,
        )
        if r.status_code != 200:
            return {}
        lines = [ln for ln in r.text.splitlines() if ln.strip() and not ln.startswith("#")]
        cleaned = []
        for idx, ln in enumerate(lines):
            if idx in (1, 2) and (set(ln.replace("\t", "").strip()) <= set("- ") or "arcsec" in ln or "deg" in ln or "[" in ln):
                continue
            cleaned.append(ln)
        if len(cleaned) >= 2 and set(cleaned[1].replace("\t", "").strip()) <= set("-"):
            cleaned.pop(1)
        if len(cleaned) <= 1:
            return {}
        rows = list(csv.DictReader(io.StringIO("\n".join(cleaned)), delimiter="\t"))
        return {k.strip(): (v or "").strip() for k, v in rows[0].items() if k} if rows else {}
    except Exception:
        return {}


def fetch_multiband_sed(sess: requests.Session, row: dict[str, Any], roman_l4: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Assemble UV-to-Mid-IR AB photometry across GALEX, SkyMapper/PS1, Gaia DR4, Roman WFI, 2MASS, and WISE."""
    ra = float(row["ra"])
    dec = float(row["dec"])
    pts: list[dict[str, Any]] = []

    def _add(band_key: str, mag_ab: Any, err_ab: Any, src: str) -> None:
        try:
            m = float(mag_ab)
            e = float(err_ab) if err_ab not in (None, "", "nan") else 0.03
        except Exception:
            return
        if not (math.isfinite(m) and 3.0 <= m <= 28.0):
            return
        e = max(float(e) if math.isfinite(e) else 0.03, 0.02)
        lam, a_rat = BAND_META[band_key]
        pts.append({"band": band_key, "lam_um": lam, "a_over_av": a_rat, "mag_ab": round(m, 4), "err_ab": round(e, 4), "survey": src})

    # 1. GALEX GR6+7
    gal = vizier_cone_first(sess, "II/335/galex_ais", ra, dec, 4.0)
    if gal:
        _add("GALEX_FUV", gal.get("FUVmag"), gal.get("e_FUVmag"), "GALEX AIS")
        _add("GALEX_NUV", gal.get("NUVmag"), gal.get("e_NUVmag"), "GALEX AIS")

    # 2. Pan-STARRS1 DR2 (Dec > -30) & SkyMapper DR4 (Dec < +15)
    if dec > -30.0:
        ps1 = vizier_cone_first(sess, "II/349/ps1", ra, dec, 2.5)
        if ps1:
            for b_ps, b_k in (("gmag", "PS1_g"), ("rmag", "PS1_r"), ("imag", "PS1_i"), ("zmag", "PS1_z"), ("ymag", "PS1_y")):
                _add(b_k, ps1.get(b_ps), ps1.get(f"e_{b_ps}"), "Pan-STARRS1")
    if dec < 15.0:
        try:
            sm_rows = tap_adql_csv(
                f"SELECT TOP 1 u_psf, e_u_psf, v_psf, e_v_psf, g_psf, e_g_psf, r_psf, e_r_psf, i_psf, e_i_psf, z_psf, e_z_psf "
                f"FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {2.5/3600.0:.6f}))",
                tap_url=SKYMAPPER_TAP, timeout=20, retries=2,
            )
            if sm_rows:
                sm = sm_rows[0]
                for c_sm, b_k in (("u_psf", "SM_u"), ("v_psf", "SM_v"), ("g_psf", "SM_g"), ("r_psf", "SM_r"), ("i_psf", "SM_i"), ("z_psf", "SM_z")):
                    _add(b_k, sm.get(c_sm), sm.get(f"e_{c_sm}"), "SkyMapper DR4")
        except Exception:
            pass

    # 3. Gaia DR4 (Vega -> AB: BP +0.020, G +0.100, RP +0.360)
    g_v = row.get("phot_g_mean_mag")
    bp_v = row.get("phot_bp_mean_mag")
    rp_v = row.get("phot_rp_mean_mag")
    if (bp_v is None or str(bp_v) in ("", "nan")) and pd.notna(g_v) and pd.notna(row.get("bp_rp")):
        # Fetch exact BP/RP from gaia_source if not populated
        gs = tap_adql_csv(f"SELECT phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag FROM gaiadr4.gaia_source WHERE source_id = {int(row['source_id'])}")
        if gs:
            g_v = gs[0].get("phot_g_mean_mag")
            bp_v = gs[0].get("phot_bp_mean_mag")
            rp_v = gs[0].get("phot_rp_mean_mag")
    if g_v not in (None, "", "nan") and pd.notna(g_v):
        _add("Gaia_G", float(g_v) + 0.100, 0.020, "Gaia DR4")
    if bp_v not in (None, "", "nan") and pd.notna(bp_v):
        _add("Gaia_BP", float(bp_v) + 0.020, 0.025, "Gaia DR4")
    if rp_v not in (None, "", "nan") and pd.notna(rp_v):
        _add("Gaia_RP", float(rp_v) + 0.360, 0.020, "Gaia DR4")

    # 4. Roman Space Telescope WFI L4 PSF photometry (native AB!)
    for filt, recs in sorted(roman_l4.items()):
        mags = [float(x["ab_psf"]) for x in recs if pd.notna(x.get("ab_psf"))]
        errs = [float(x["ab_err"]) for x in recs if pd.notna(x.get("ab_err"))]
        if mags:
            b_k = f"Roman_{filt}"
            if b_k in BAND_META:
                _add(b_k, float(np.median(mags)), max(float(np.median(errs)) if errs else 0.02, 0.02), "Roman WFI L4")

    # 5. 2MASS Point Source Catalog (Vega -> AB: J +0.91, H +1.39, Ks +1.85)
    try:
        tm_rows = tap_adql_csv(
            f"SELECT TOP 1 j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual FROM fp_psc "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {3.0/3600.0:.6f}))=1",
            tap_url=IRSA_TAP, timeout=25, retries=2,
        )
        if tm_rows:
            tm = tm_rows[0]
            if tm.get("j_m"):
                _add("2MASS_J", float(tm["j_m"]) + 0.91, tm.get("j_msigcom") or 0.035, "2MASS")
            if tm.get("h_m"):
                _add("2MASS_H", float(tm["h_m"]) + 1.39, tm.get("h_msigcom") or 0.035, "2MASS")
            if tm.get("k_m"):
                _add("2MASS_Ks", float(tm["k_m"]) + 1.85, tm.get("k_msigcom") or 0.040, "2MASS")
    except Exception:
        pass

    # 6. AllWISE (Vega -> AB: W1 +2.699, W2 +3.339)
    try:
        aw_rows = tap_adql_csv(
            f"SELECT TOP 1 w1mpro, w1sigmpro, w2mpro, w2sigmpro, cc_flags FROM allwise_p3as_psd "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {3.5/3600.0:.6f}))=1",
            tap_url=IRSA_TAP, timeout=25, retries=2,
        )
        if aw_rows:
            aw = aw_rows[0]
            if aw.get("w1mpro"):
                _add("WISE_W1", float(aw["w1mpro"]) + 2.699, aw.get("w1sigmpro") or 0.03, "AllWISE")
            if aw.get("w2mpro"):
                _add("WISE_W2", float(aw["w2mpro"]) + 3.339, aw.get("w2sigmpro") or 0.035, "AllWISE")
    except Exception:
        pass

    pts.sort(key=lambda x: x["lam_um"])
    return pts


def fit_sed_dark_vs_triple(sed_pts: list[dict[str, Any]], row: dict[str, Any]) -> dict[str, Any]:
    """Fit 1-component photosphere + dark companion (L2 = 0) vs:
      - Luminous single MS companion of mass M2
      - Equal-mass MS+MS inner binary of total mass M2 (0.5*M2 + 0.5*M2)
    """
    if len(sed_pts) < 4:
        return {"sed_fit_ok": False, "n_sed_bands": len(sed_pts)}

    lam = np.array([p["lam_um"] for p in sed_pts], dtype=float)
    a_rat = np.array([p["a_over_av"] for p in sed_pts], dtype=float)
    m_obs = np.array([p["mag_ab"] for p in sed_pts], dtype=float)
    # Include 0.06 mag model/blackbody systematic floor so multi-survey SEDs are not over-weighted by 2 mmag formal errors
    m_sig = np.hypot(np.array([p["err_ab"] for p in sed_pts], dtype=float), 0.06)

    plx_zp = max(float(row["parallax"]) + 0.025, 0.05)
    dist_pc = 1000.0 / plx_zp
    ag_cat = float(row.get("ag_gspphot") if pd.notna(row.get("ag_gspphot")) else (row.get("ag") if pd.notna(row.get("ag")) else 0.05))
    av_prior = max(0.0, ag_cat / 0.83)
    av_sig_prior = max(0.08, 0.20 * av_prior)

    teff_prior = float(row.get("teff_gspphot")) if pd.notna(row.get("teff_gspphot")) else np.nan
    m2_target = float(row.get("m2_dark_zp") or row.get("m2_lower") or row.get("m2") or 1.4)

    def _chi2_single(theta: np.ndarray) -> float:
        teff, lnr, av = float(theta[0]), float(theta[1]), float(theta[2])
        if not (2400.0 <= teff <= 35000.0 and -6.5 <= lnr <= 5.0 and 0.0 <= av <= 12.0):
            return 1e18
        mp = synth_ab_mag_bb(lam, teff, math.exp(lnr), dist_pc, av, a_rat)
        c2 = float(np.sum(((m_obs - mp) / m_sig) ** 2))
        c2 += ((av - av_prior) / av_sig_prior) ** 2
        if math.isfinite(teff_prior) and teff_prior > 2500:
            c2 += ((teff - teff_prior) / max(250.0, 0.06 * teff_prior)) ** 2
        return c2

    t0_init = teff_prior if (math.isfinite(teff_prior) and teff_prior > 2500) else 5500.0
    best_s = None
    for t_seed in (t0_init, 4500.0, 5800.0, 8500.0, 15000.0):
        for r_seed in (0.0, 1.5, 2.5):
            res = minimize(_chi2_single, np.array([t_seed, r_seed, av_prior]), method="Nelder-Mead", options={"maxiter": 2000})
            if best_s is None or res.fun < best_s.fun:
                best_s = res

    teff_1 = float(best_s.x[0])
    rad_1 = math.exp(float(best_s.x[1]))
    av_1 = float(best_s.x[2])
    m_pred_1 = synth_ab_mag_bb(lam, teff_1, rad_1, dist_pc, av_1, a_rat)
    chi2_phot_1 = float(np.sum(((m_obs - m_pred_1) / m_sig) ** 2))
    rms_1 = float(np.sqrt(np.mean((m_obs - m_pred_1) ** 2)))

    def _combined_mag(m1_arr: np.ndarray, m2_arr: np.ndarray, n_comp2: float = 1.0) -> np.ndarray:
        f_tot = (10.0 ** (-0.4 * m1_arr)) + n_comp2 * (10.0 ** (-0.4 * m2_arr))
        return -2.5 * np.log10(np.maximum(f_tot, 1e-60))

    # Model 2: Single MS companion of mass M2 added to fitted host
    m2_clamp = min(max(m2_target, 0.08), 15.0)
    if m2_clamp <= 2.5:
        t_ms1 = float(np.interp(m2_clamp, PM_MASS, PM_TEFF))
        r_ms1 = float(np.interp(m2_clamp, PM_MASS, PM_RAD))
    else:
        # Massive ZAMS B-type star scaling: Teff ~ 10000 * (M/2.5)^0.55, R ~ 2.6 * (M/2.5)^0.60
        t_ms1 = 10000.0 * ((m2_clamp / 2.5) ** 0.55)
        r_ms1 = 2.60 * ((m2_clamp / 2.5) ** 0.60)
    m_ms1 = synth_ab_mag_bb(lam, t_ms1, r_ms1, dist_pc, av_1, a_rat)
    m_tot_ms1 = _combined_mag(m_pred_1, m_ms1, 1.0)
    chi2_ms1 = float(np.sum(((m_obs - m_tot_ms1) / m_sig) ** 2))

    # Model 3: Equal-mass MS+MS inner binary (0.5*M2 + 0.5*M2) added to fitted host
    m_half = 0.5 * m2_clamp
    if m_half <= 2.5:
        t_tr = float(np.interp(m_half, PM_MASS, PM_TEFF))
        r_tr = float(np.interp(m_half, PM_MASS, PM_RAD))
    else:
        t_tr = 10000.0 * ((m_half / 2.5) ** 0.55)
        r_tr = 2.60 * ((m_half / 2.5) ** 0.60)
    m_tr_one = synth_ab_mag_bb(lam, t_tr, r_tr, dist_pc, av_1, a_rat)
    m_tot_tr_fixed = _combined_mag(m_pred_1, m_tr_one, 2.0)
    chi2_tr_fixed = float(np.sum(((m_obs - m_tot_tr_fixed) / m_sig) ** 2))

    # Also test freeing host (R1, Av) with Teff constrained within +-300 K spectroscopic/AP prior when adding twin inner binary
    def _chi2_tr_free(theta: np.ndarray) -> float:
        tf, lnr, av = float(theta[0]), float(theta[1]), float(theta[2])
        if not (2400.0 <= tf <= 35000.0 and -6.5 <= lnr <= 5.0 and 0.0 <= av <= 12.0):
            return 1e18
        mp1 = synth_ab_mag_bb(lam, tf, math.exp(lnr), dist_pc, av, a_rat)
        mp2 = synth_ab_mag_bb(lam, t_tr, r_tr, dist_pc, av, a_rat)
        mtot = _combined_mag(mp1, mp2, 2.0)
        c2 = float(np.sum(((m_obs - mtot) / m_sig) ** 2))
        c2 += ((av - av_prior) / av_sig_prior) ** 2
        t_anch = teff_prior if (math.isfinite(teff_prior) and teff_prior > 2500) else teff_1
        c2 += ((tf - t_anch) / max(250.0, 0.05 * t_anch)) ** 2
        return c2

    r_tr_free = minimize(_chi2_tr_free, np.array([teff_1, math.log(rad_1), av_1]), method="Nelder-Mead", options={"maxiter": 1500})
    chi2_tr_free = float(r_tr_free.fun)

    return {
        "sed_fit_ok": True,
        "n_sed_bands": len(sed_pts),
        "lam_min_um": round(float(lam.min()), 3),
        "lam_max_um": round(float(lam.max()), 3),
        "dist_zp_pc": round(dist_pc, 1),
        "teff_1_fit_k": round(teff_1, 1),
        "rad_1_fit_rsun": round(rad_1, 3),
        "av_fit_mag": round(av_1, 3),
        "chi2_dark_single": round(chi2_phot_1, 2),
        "rms_dark_single_mag": round(rms_1, 4),
        "m2_tested_msun": round(m2_clamp, 3),
        "dchi2_luminous_ms_fixed": round(chi2_ms1 - chi2_phot_1, 2),
        "dchi2_equal_triple_fixed": round(chi2_tr_fixed - chi2_phot_1, 2),
        "dchi2_equal_triple_free_host": round(chi2_tr_free - float(best_s.fun), 2),
        "triple_each_teff_k": round(t_tr, 0),
        "triple_each_rad_rsun": round(r_tr, 3),
        "model_dark_ab": [round(float(x), 4) for x in m_pred_1],
        "model_triple_fixed_ab": [round(float(x), 4) for x in m_tot_tr_fixed],
    }


def query_literature_and_simbad(sess: requests.Session, sid: int, ra: float, dec: float, extra_name: str = "") -> dict[str, Any]:
    """Query SIMBAD main_id/otype/biblio, spectroscopic catalogs (LAMOST/APOGEE/DESI), and OpenAlex exact-phrase search."""
    out: dict[str, Any] = {"simbad_hits": [], "openalex_hits": [], "spec_surveys": {}}
    try:
        s_rows = tap_adql_csv(
            f"SELECT TOP 5 main_id, otype, ra, dec, nbref, sp_type, rvz_radvel FROM basic "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {10.0/3600.0:.6f}))=1",
            tap_url=SIMBAD_TAP, timeout=18, retries=2,
        )
        for sr in s_rows:
            sep = float(ang_sep_arcsec(ra, dec, float(sr["ra"]), float(sr["dec"])))
            out["simbad_hits"].append({**sr, "sep_arcsec": round(sep, 2)})
    except Exception as exc:
        out["simbad_error"] = str(exc)[:80]

    # Check major public spectroscopic surveys (LAMOST DR7 LRS, APOGEE DR17, NOIRLab DESI DR1 zpix) within 2.5"
    for cat_code, tag in (("V/156/dr7lrs", "LAMOST_DR7"), ("III/286/catalog", "APOGEE_DR17")):
        hit = vizier_cone_first(sess, cat_code, ra, dec, 2.5)
        if hit:
            out["spec_surveys"][tag] = hit
    try:
        dl_rows = tap_adql_csv(
            f"SELECT TOP 3 targetid, survey, program, spectype, subtype, z, zerr, zwarn "
            f"FROM desi_dr1.zpix WHERE 't'=Q3C_RADIAL_QUERY(mean_fiber_ra, mean_fiber_dec, {ra:.6f}, {dec:.6f}, {2.5/3600.0:.6f})",
            tap_url="https://datalab.noirlab.edu/tap/sync", timeout=15, retries=1,
        )
        if dl_rows:
            out["spec_surveys"]["DESI_DR1_zpix"] = dl_rows
    except Exception:
        pass

    terms = [f"Gaia DR4 {sid}", f"Gaia DR3 {sid}"]
    if extra_name and extra_name not in ("", "nan", "None"):
        terms.insert(0, extra_name)
    for term in terms:
        try:
            r = sess.get(
                "https://api.openalex.org/works",
                params={"search": f'"{term}"', "per-page": "3", "select": "title,publication_year,doi"},
                timeout=12,
            )
            if r.status_code == 200:
                js = r.json()
                cnt = int(js.get("meta", {}).get("count") or 0)
                if cnt > 0:
                    out["openalex_hits"].append({"term": term, "count": cnt, "works": js.get("results", [])[:3]})
        except Exception:
            pass
    return out


def main() -> None:
    wait_for_load_gate(25.5, label="05_multiarchive_sed_crossval")
    sess = requests.Session()
    sess.headers["User-Agent"] = GENERIC_UA

    pix_dossiers_p = WORK_DIR / "roman_pixel_dossiers.json"
    pix_dossiers = json.loads(pix_dossiers_p.read_text()) if pix_dossiers_p.exists() else {}

    # Gather REAL survivors across Channels A, B, C, and top D
    targets: list[dict[str, Any]] = []
    seen: set[int] = set()
    for csv_name, ch_label, max_take in [
        ("channel_A_bh_hits.csv", "A_BH_CAT", 50),
        ("channel_B_class3_survivors.csv", "B_ASTRO_CLASS3", 50),
        ("channel_B_sb1_high_fm.csv", "B_SB1_HIGH_FM", 50),
        ("channel_C_accel_survivors.csv", "C_ACCEL_DARK", 50),
        ("channel_D_d3_vetted.csv", "D_ELLIPSOIDAL", 3),
    ]:
        p = WORK_DIR / csv_name
        if not p.exists() or p.stat().st_size < 10:
            continue
        df = pd.read_csv(p, dtype={"source_id": np.int64})
        if len(df) == 0:
            continue
        sub = df[df["sample"] == "REAL"].copy()
        if ch_label == "B_ASTRO_CLASS3":
            sub = sub[
                sub["shahaf_tier"].isin(["Tier-1-BH", "Tier-1-NS"])
                | ((sub["shahaf_tier"] == "Tier-1-WD") & ((sub["m2_dark_zp"] >= 1.25) | (sub["source_id"] == 4677316352822404864)))
            ].sort_values("m2_dark_zp", ascending=False)
        elif ch_label == "D_ELLIPSOIDAL" and "pass_D3" in sub.columns:
            sub = sub[sub["pass_D3"] == True].sort_values("q_min_1sigma_flux", ascending=False)
        for r in sub.head(max_take).to_dict(orient="records"):
            sid = int(r["source_id"])
            if sid not in seen:
                seen.add(sid)
                d = dict(r)
                d["_channel"] = ch_label
                targets.append(d)

    surv_csv = WORK_DIR / "survivors_for_crossval.csv"
    surv_rows = []
    latent_rows = []
    for t in targets:
        sid = int(t["source_id"])
        surv_rows.append({
            "id": f"gaia_dr4_{sid}",
            "source_id": sid,
            "channel": t["_channel"],
            "ra": float(t["ra_2026_eq"]),
            "dec": float(t["dec_2026_eq"]),
            "utc": "2026-10-15T00:00:00",
            "progs": t["progs"],
            "filts": t["filts"],
        })
        # Queue 1 reference-band primary detection per survivor for predecessor latent-image check
        pdos = pix_dossiers.get(str(sid), {})
        for filt, recs in sorted(pdos.get("l4_photometry", {}).items()):
            if recs:
                r0 = recs[0]
                latent_rows.append({
                    "id": f"primary_{sid}_{filt}",
                    "prog": r0["prog"],
                    "exp": r0["exp"],
                    "det": r0["det"],
                    "filt": filt,
                    "x": r0["x"],
                    "y": r0["y"],
                    "flux_nJy": round(10.0 ** ((31.4 - float(r0["ab_psf"])) / 2.5), 1) if pd.notna(r0.get("ab_psf")) else np.nan,
                })
                break

    pd.DataFrame(surv_rows).to_csv(surv_csv, index=False)

    # 1. Run 56-Archive Cross-Validator (agy/common/crossval_registry.py) if not already fresh
    py_exe = str(PROJECT_ROOT / ".venv" / "bin" / "python")
    cval_sum_p = WORK_DIR / "crossval" / "crossval_summary.csv"
    if not cval_sum_p.exists() or "--force-crossval" in os.sys.argv:
        print(f"[1/4] Running 56-archive cross-validation on {len(surv_rows)} survivor(s)...", flush=True)
        subprocess.run(
            [
                "nice", "-n", "19", "ionice", "-c3", py_exe,
                str(PROJECT_ROOT / "agy" / "common" / "crossval_registry.py"),
                "--csv", str(surv_csv),
                "--out", str(WORK_DIR / "crossval"),
                "--id-col", "id", "--ra-col", "ra", "--dec-col", "dec", "--radius", "15",
            ],
            cwd=str(PROJECT_ROOT),
            check=True,
        )
    else:
        print(f"[1/4] Reusing existing {cval_sum_p} ({len(pd.read_csv(cval_sum_p))} rows)...", flush=True)

    # 2. Run Skydex live novelty check (agy/common/skydex_agy.py)
    skydex_p = WORK_DIR / "skydex_matches.csv"
    if not skydex_p.exists() or "--force-crossval" in os.sys.argv:
        print("[2/4] Running Skydex live position match (radius=30\")...", flush=True)
        subprocess.run(
            [
                "nice", "-n", "19", "ionice", "-c3", py_exe,
                str(PROJECT_ROOT / "agy" / "common" / "skydex_agy.py"),
                "csv", str(surv_csv),
                "--id-col", "id", "--ra-col", "ra", "--dec-col", "dec",
                "--radius", "30", "--out", str(skydex_p),
            ],
            cwd=str(PROJECT_ROOT),
            check=True,
        )
    else:
        print(f"[2/4] Reusing existing {skydex_p}...", flush=True)

    # 3. Run predecessor latent-image persistence check (agy/common/latent_check_agy.py)
    nbr_lat_p = WORK_DIR / "close_neighbours_for_latent_check.csv"
    if nbr_lat_p.exists() and nbr_lat_p.stat().st_size > 10:
        nbr_df = pd.read_csv(nbr_lat_p)
        if len(nbr_df):
            # Take closest neighbour (<= 2.0") per (star, filter) outside crowded P1054 bulge spider shreds, capped at 30 rows
            nbr_df["star_key"] = nbr_df["id"].astype(str).str.extract(r"^(gaia_\d+)_")[0]
            nbr_df["sep_as"] = nbr_df["id"].astype(str).str.extract(r"_([\d.]+)as$")[0].astype(float)
            nbr_sub = nbr_df[(nbr_df["prog"] != 1054) & (nbr_df["sep_as"] <= 3.5)].sort_values("sep_as").drop_duplicates(subset=["star_key", "filt"]).head(35)
            latent_rows.extend(nbr_sub.drop(columns=["star_key", "sep_as"]).to_dict(orient="records"))
    if latent_rows:
        lat_in_p = WORK_DIR / "latent_check_input.csv"
        pd.DataFrame(latent_rows).to_csv(lat_in_p, index=False)
        print(f"[3/4] Running predecessor-exposure latent-image check on {len(latent_rows)} Roman detection(s)/neighbour(s)...", flush=True)
        subprocess.run(
            [
                "nice", "-n", "19", "ionice", "-c3", py_exe,
                str(PROJECT_ROOT / "agy" / "common" / "latent_check_agy.py"),
                "--in", str(lat_in_p),
                "--out", str(WORK_DIR / "latent_check_pairs.csv"),
            ],
            cwd=str(PROJECT_ROOT),
            check=True,
        )

    # 4. Assemble Multi-Band UV-to-MIR SEDs & Run Formal Triple-Exclusion Fits + Literature Checks
    print("[4/4] Building multi-band UV-to-MIR SEDs & formal triple-exclusion fits...", flush=True)
    sed_summary_rows = []
    sed_dossiers: dict[str, Any] = {}
    for t in targets:
        sid = int(t["source_id"])
        pdos = pix_dossiers.get(str(sid), {})
        roman_l4 = pdos.get("l4_photometry", {})
        sed_pts = fetch_multiband_sed(sess, t, roman_l4)
        sed_fit = fit_sed_dark_vs_triple(sed_pts, t)
        bh_name = str(t.get("gaia_black_hole_candidate_id") or t.get("gaia_black_hole_name") or "")
        lit = query_literature_and_simbad(sess, sid, float(t["ra"]), float(t["dec"]), extra_name=bh_name)

        sed_dossiers[str(sid)] = {
            "source_id": sid,
            "channel": t["_channel"],
            "sed_points": sed_pts,
            "sed_fit": sed_fit,
            "literature_and_simbad": lit,
        }
        sed_summary_rows.append({
            "source_id": sid,
            "channel": t["_channel"],
            "n_sed_bands": len(sed_pts),
            "teff_fit_k": sed_fit.get("teff_1_fit_k", np.nan),
            "rad_fit_rsun": sed_fit.get("rad_1_fit_rsun", np.nan),
            "av_fit_mag": sed_fit.get("av_fit_mag", np.nan),
            "rms_dark_mag": sed_fit.get("rms_dark_single_mag", np.nan),
            "m2_tested_msun": sed_fit.get("m2_tested_msun", np.nan),
            "dchi2_luminous_ms": sed_fit.get("dchi2_luminous_ms_fixed", np.nan),
            "dchi2_equal_triple_fixed": sed_fit.get("dchi2_equal_triple_fixed", np.nan),
            "dchi2_equal_triple_free": sed_fit.get("dchi2_equal_triple_free_host", np.nan),
            "n_simbad_15as": len(lit.get("simbad_hits", [])),
            "n_openalex_hits": len(lit.get("openalex_hits", [])),
        })
        print(
            f"  Gaia DR4 {sid}: {len(sed_pts):2d} SED bands | Teff={sed_fit.get('teff_1_fit_k')} K, R={sed_fit.get('rad_1_fit_rsun')} Rsun, Av={sed_fit.get('av_fit_mag')} | "
            f"RMS={sed_fit.get('rms_dark_single_mag')} mag | dchi2_MS={sed_fit.get('dchi2_luminous_ms_fixed')} | dchi2_triple={sed_fit.get('dchi2_equal_triple_fixed')} | "
            f"SIMBAD={len(lit.get('simbad_hits',[]))} OpenAlex={len(lit.get('openalex_hits',[]))}",
            flush=True,
        )

    pd.DataFrame(sed_summary_rows).to_csv(WORK_DIR / "sed_triple_exclusion_summary.csv", index=False)
    (WORK_DIR / "sed_and_lit_dossiers.json").write_text(json.dumps(sed_dossiers, indent=2, default=str))


if __name__ == "__main__":
    main()
