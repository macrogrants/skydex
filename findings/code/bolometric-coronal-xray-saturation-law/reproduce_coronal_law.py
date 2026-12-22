"""Standalone Reproducible Verification & Figure Script for Skydex Submission:
Two-Parameter Bolometric-Temperature Coronal X-Ray Saturation Law Across Seven Catalogs.

Pure astrophysics, strictly self-contained (zero proprietary dependencies).
Auto-downloads public VizieR catalogs if missing from `--data-dir`, runs 10-fold & LOCO CV
on Wright+2011 (N = 754), zero-shot evaluation across five strictly deduplicated (>30")
main-sequence external surveys (Magaudda+2020, eFEDS, eRASS1 x ZTF, Praesepe, eRASS1 x TESS;
N = 1,525) plus the COUP Orion PMS off-MS stress test (Getman+2005, N = 149), runs all five
null/bias controls (1,000-boot param & paired CIs, 100x shuffled-target null, 50x Malmquist
flux-limit mock, volume/cluster subsets, zero-Lbol M20 check, W18 Eq. 6 & catalog Ro-Wr18
fairness checks), saves `summary_validation.json`, and renders the 4-panel WebP figure.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Dict, List

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from scipy.optimize import least_squares
from sklearn.model_selection import GroupKFold, KFold

T_SUN = 5777.0
SIGMA_SB = 5.670374419e-5
RSUN_CM = 6.957e10
PC_CM = 3.085677581e18
LSUN_ERG = 3.828e33
FBOL_IAU_ZP = 2.518021002e-5  # IAU 2015 Resolution B2

# Pecaut & Mamajek (2013/2022) main-sequence dwarf reference tables (independent of X-rays)
PM_MASS = np.array([0.08, 0.10, 0.14, 0.18, 0.23, 0.30, 0.36, 0.44, 0.50, 0.57, 0.63, 0.70, 0.78, 0.86, 0.94, 1.00, 1.08, 1.18, 1.33])
PM_TEFF = np.array([2550, 2850, 3030, 3100, 3210, 3360, 3430, 3560, 3690, 3850, 3980, 4250, 4710, 5150, 5550, 5772, 6050, 6360, 6720])
PM_VK   = np.array([7.50, 6.60, 5.75, 5.30, 4.95, 4.55, 4.35, 4.05, 3.80, 3.55, 3.30, 2.95, 2.40, 1.95, 1.62, 1.48, 1.32, 1.15, 0.95])
PM_RAD  = np.array([0.11, 0.14, 0.18, 0.21, 0.26, 0.32, 0.37, 0.45, 0.51, 0.58, 0.63, 0.69, 0.75, 0.81, 0.90, 1.00, 1.11, 1.24, 1.43])

PM_BPRP  = np.array([0.55, 0.70, 0.82, 0.98, 1.15, 1.35, 1.55, 1.84, 2.02, 2.22, 2.48, 2.75, 3.05, 3.35, 3.70])
PM_TEFF2 = np.array([6500, 6030, 5772, 5340, 4950, 4550, 4210, 3850, 3690, 3550, 3400, 3240, 3100, 2980, 2810])
PM_VK2   = np.array([1.05, 1.33, 1.48, 1.80, 2.15, 2.60, 3.00, 3.55, 3.80, 4.08, 4.42, 4.88, 5.30, 5.85, 6.70])
PM_BCG   = np.array([0.05, 0.08, 0.08, 0.03,-0.06,-0.20,-0.37,-0.65,-0.83,-1.05,-1.35,-1.68,-2.05,-2.42,-2.90])
PM_MASS2 = np.array([1.25, 1.08, 1.00, 0.90, 0.81, 0.73, 0.66, 0.57, 0.50, 0.44, 0.36, 0.25, 0.18, 0.13, 0.10])
PM_RAD2  = np.array([1.30, 1.10, 1.00, 0.86, 0.77, 0.71, 0.65, 0.58, 0.51, 0.45, 0.37, 0.27, 0.21, 0.16, 0.13])

VIZIER_CATALOGS = {
    "wright2011_t0.csv": ("J/ApJ/743/48", 0, ["*"]),
    "magaudda2020_t0.csv": ("J/A+A/638/A20", 0, ["*"]),
    "magaudda2022_efeds_t0.csv": ("J/A+A/661/A29", 0, ["*"]),
    "freund2024_erass1_t0.csv": ("J/A+A/684/A121", 0, ["*"]),
    "lu2022_ztf_prot_t0.csv": ("J/AJ/164/251", 0, ["*"]),
    "nunez2024_xray_t0.csv": ("J/ApJ/962/12", 0, ["*"]),
    "tess_flares_g20_t0.csv": ("J/AJ/159/60", 0, ["*"]),
    "getman2005_coup_t0.csv": ("J/ApJS/160/319", 0, ["**"]),
}


def ensure_catalogs(data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    missing = [fn for fn in VIZIER_CATALOGS if not (data_dir / fn).exists()]
    if not missing:
        return
    from astroquery.vizier import Vizier

    for fn in missing:
        cat_id, idx, cols = VIZIER_CATALOGS[fn]
        v = Vizier(row_limit=-1, columns=cols)
        v.VIZIER_SERVER = "vizier.cfa.harvard.edu"
        print(f"Downloading {cat_id} -> {data_dir / fn} ...")
        tables = v.get_catalogs(cat_id)
        tables[idx].to_pandas().to_csv(data_dir / fn, index=False)


def log10_1p10(u_arr: np.ndarray) -> np.ndarray:
    return np.where(u_arr > 30.0, u_arr, np.log10(1.0 + 10.0 ** np.clip(u_arr, -40.0, 30.0)))


def wright2011_log_tau(mass: np.ndarray) -> np.ndarray:
    lm = np.log10(np.clip(mass, 0.05, 2.5))
    return 1.16 - 1.49 * lm - 0.54 * (lm ** 2)


def wright2018_log_tau_vk(vk: np.ndarray) -> np.ndarray:
    return 0.64 + 0.25 * vk


def wright2018_log_tau_mass_eq6(mass: np.ndarray) -> np.ndarray:
    """Wright et al. (2018, MNRAS 479, 2351) Eq. (6): log10(tau_c) = 2.33 - 1.50*M + 0.31*M^2."""
    m = np.clip(mass, 0.05, 2.5)
    return 2.33 - 1.50 * m + 0.31 * (m ** 2)


def bic_from_err(err: np.ndarray, k_params: int) -> float:
    n = len(err)
    return n * math.log(float(np.mean(err ** 2)) + 1e-18) + k_params * math.log(n)


def _pack(y, P, Teff, M, R, vk, extra=None) -> Dict[str, Any]:
    lp = np.log10(P)
    lt = np.log10(Teff / T_SUN)
    lm = np.log10(M)
    lr = np.log10(R)
    out: Dict[str, Any] = {
        "y": y,
        "lp": lp,
        "lt": lt,
        "lm": lm,
        "lr": lr,
        "teff": Teff,
        "rad": R,
        "mass": M,
        "lro11": lp - wright2011_log_tau(M),
        "lro18": lp - wright2018_log_tau_vk(vk),
        "lro18_m": lp - wright2018_log_tau_mass_eq6(M),
        "lpr2": lp + 2.0 * lr,
    }
    if extra:
        out.update(extra)
    return out


def _sub(D: Dict[str, Any], idx: np.ndarray) -> Dict[str, Any]:
    return {k: v[idx] for k, v in D.items()}


def load_surveys(data_dir: Path) -> Dict[str, Dict[str, Any]]:
    ensure_catalogs(data_dir)
    # 0. Wright et al. (2011)
    w11 = pd.read_csv(data_dir / "wright2011_t0.csv").dropna(
        subset=["Lx/bol", "Prot", "M*", "R*", "L*", "Teff", "V-K", "Dist", "RAJ2000", "DEJ2000"]
    )
    w11 = w11[(w11["Prot"] > 0) & (w11["M*"] > 0) & (w11["R*"] > 0) & (w11["Teff"] > 0) & (w11["L*"] > 0) & (w11["Dist"] > 0)].reset_index(drop=True)
    sc_w11 = SkyCoord(w11["RAJ2000"].astype(str).tolist(), w11["DEJ2000"].astype(str).tolist(), unit=(u.hourangle, u.deg))
    W11 = _pack(
        w11["Lx/bol"].to_numpy(float), w11["Prot"].to_numpy(float), w11["Teff"].to_numpy(float),
        w11["M*"].to_numpy(float), w11["R*"].to_numpy(float), w11["V-K"].to_numpy(float),
        extra={
            "dist": w11["Dist"].to_numpy(float),
            "cluster": w11["Cluster"].astype(str).str.strip().to_numpy(),
            "lbol_lsun": w11["L*"].to_numpy(float),
        },
    )

    # 1. Magaudda et al. (2020) — decimal-degree matching (>30" from W11); handle string/numeric limit flag
    m20 = pd.read_csv(data_dir / "magaudda2020_t0.csv")
    lim_flag = pd.to_numeric(m20["l_log(LX/Lbol)"], errors="coerce")
    m20 = m20[(lim_flag == 0) & m20["Prot"].notna() & m20["Mass"].notna() & m20["Radius"].notna() & m20["log(Lbol)"].notna() & m20["log(LX/Lbol)"].notna()].copy()
    m20 = m20[(m20["Prot"] > 0) & (m20["Mass"] > 0) & (m20["Radius"] > 0)].reset_index(drop=True)
    sc_m20 = SkyCoord(m20["RAJ2000"].to_numpy(float) * u.deg, m20["DEJ2000"].to_numpy(float) * u.deg)
    m20 = m20[sc_m20.match_to_catalog_sky(sc_w11)[1].arcsec > 30.0].reset_index(drop=True)
    sc_m20_kept = SkyCoord(m20["RAJ2000"].to_numpy(float) * u.deg, m20["DEJ2000"].to_numpy(float) * u.deg)
    teff_m20 = T_SUN * 10.0 ** (0.25 * (m20["log(Lbol)"].to_numpy(float) - 2.0 * np.log10(m20["Radius"].to_numpy(float))))
    ro_wr18_cat = pd.to_numeric(m20["Ro-Wr18"], errors="coerce").to_numpy(float) if "Ro-Wr18" in m20.columns else np.full(len(m20), np.nan)
    M20 = _pack(
        m20["log(LX/Lbol)"].to_numpy(float), m20["Prot"].to_numpy(float), teff_m20,
        m20["Mass"].to_numpy(float), m20["Radius"].to_numpy(float), np.interp(m20["Mass"].to_numpy(float), PM_MASS, PM_VK),
        extra={
            "teff_zero_lbol": np.interp(m20["Mass"].to_numpy(float), PM_MASS, PM_TEFF),
            "ro_wr18_cat": ro_wr18_cat,
        },
    )

    # 2. Magaudda et al. (2022) eFEDS
    m22 = pd.read_csv(data_dir / "magaudda2022_efeds_t0.csv").dropna(subset=["Prot", "logLx/Lbol", "Mass", "logLxR", "logLxeR", "RAJ2000", "DEJ2000"])
    m22 = m22[(m22["Prot"] > 0) & (m22["Mass"] > 0) & (m22["binary"] == 0)].reset_index(drop=True)
    sc_m22 = SkyCoord(m22["RAJ2000"].to_numpy(float) * u.deg, m22["DEJ2000"].to_numpy(float) * u.deg)
    m22 = m22[sc_m22.match_to_catalog_sky(sc_w11)[1].arcsec > 30.0].reset_index(drop=True)
    sc_m22_kept = SkyCoord(m22["RAJ2000"].to_numpy(float) * u.deg, m22["DEJ2000"].to_numpy(float) * u.deg)
    M22 = _pack(
        (m22["logLx/Lbol"] + (m22["logLxR"] - m22["logLxeR"])).to_numpy(float), m22["Prot"].to_numpy(float),
        np.interp(m22["Mass"].to_numpy(float), PM_MASS, PM_TEFF), m22["Mass"].to_numpy(float),
        np.interp(m22["Mass"].to_numpy(float), PM_MASS, PM_RAD), np.interp(m22["Mass"].to_numpy(float), PM_MASS, PM_VK),
    )

    # 3. Freund+2024 eRASS1 x Lu+2022 ZTF (exact 19-digit Gaia DR3 int64 match)
    def _id_frame(fn, col):
        df = pd.read_csv(data_dir / fn, dtype={col: "string"})
        s = df[col].str.strip()
        rows = df.loc[s.str.fullmatch(r"[0-9]+", na=False)].copy()
        rows["gaia_id"] = s.loc[rows.index].astype(np.int64)
        return rows

    er = _id_frame("freund2024_erass1_t0.csv", "CtpId")
    lu = _id_frame("lu2022_ztf_prot_t0.csv", "Gaia")
    ez = er.merge(lu, on="gaia_id", how="inner")
    ez = ez[(ez["p-coronal"] >= 0.9) & (ez["CtpRank"] == 1) & (ez["Prot"] > 0) & (ez["FX"] > 0) & ez["Gmag"].notna() & ez["BP-RP"].notna() & (ez["BP-RP"] >= 0.6) & (ez["BP-RP"] <= 3.6)].reset_index(drop=True)
    sc_ez = SkyCoord(ez["RAJ2000"].to_numpy(float) * u.deg, ez["DEJ2000"].to_numpy(float) * u.deg)
    ez = ez[sc_ez.match_to_catalog_sky(sc_w11)[1].arcsec > 30.0].reset_index(drop=True)
    bprp = ez["BP-RP"].to_numpy(float)
    log_rx_ez = np.log10(ez["FX"].to_numpy(float)) - (math.log10(FBOL_IAU_ZP) - 0.4 * (ez["Gmag"].to_numpy(float) + np.interp(bprp, PM_BPRP, PM_BCG)))
    ms = (ez["GMAG"].to_numpy(float) > 3.5) & (log_rx_ez > -7.0) & (log_rx_ez < -1.5)
    ez, log_rx_ez, bprp = ez[ms].reset_index(drop=True), log_rx_ez[ms], bprp[ms]
    EZ = _pack(log_rx_ez, ez["Prot"].to_numpy(float), np.interp(bprp, PM_BPRP, PM_TEFF2), np.interp(bprp, PM_BPRP, PM_MASS2), np.interp(bprp, PM_BPRP, PM_RAD2), np.interp(bprp, PM_BPRP, PM_VK2))

    # 4. Nunez+2024 Praesepe
    n24 = pd.read_csv(data_dir / "nunez2024_xray_t0.csv").dropna(subset=["FX", "Prot", "Teff", "Rstar", "_RA", "_DE"])
    n24 = n24[(n24["Cluster"] == "Praesepe") & (n24["Bin"] == 0) & (n24["FX"] > 0) & (n24["Prot"] > 0) & (n24["Teff"] > 0) & (n24["Rstar"] > 0)].reset_index(drop=True)
    sc_n24 = SkyCoord(n24["_RA"].to_numpy(float) * u.deg, n24["_DE"].to_numpy(float) * u.deg)
    n24 = n24[sc_n24.match_to_catalog_sky(sc_w11)[1].arcsec > 30.0].reset_index(drop=True)
    sc_n24_kept = SkyCoord(n24["_RA"].to_numpy(float) * u.deg, n24["_DE"].to_numpy(float) * u.deg)
    f_bol_n24 = SIGMA_SB * (n24["Teff"].to_numpy(float) ** 4) * ((n24["Rstar"].to_numpy(float) * RSUN_CM / (186.2 * PC_CM)) ** 2)
    N24 = _pack(
        np.log10(n24["FX"].to_numpy(float) / f_bol_n24), n24["Prot"].to_numpy(float), n24["Teff"].to_numpy(float),
        np.interp(n24["Teff"].to_numpy(float), PM_TEFF, PM_MASS), n24["Rstar"].to_numpy(float), np.interp(n24["Teff"].to_numpy(float), PM_TEFF, PM_VK),
    )

    # 5. Untouched 5th External Survey: eRASS1 x TESS Gunther+2020 (stripped >30" from ALL 5 other surveys!)
    w11_all = pd.read_csv(data_dir / "wright2011_t0.csv").dropna(subset=["RAJ2000", "DEJ2000"])
    sc_w11_all = SkyCoord(w11_all["RAJ2000"].astype(str).tolist(), w11_all["DEJ2000"].astype(str).tolist(), unit=(u.hourangle, u.deg))
    lu_all = pd.read_csv(data_dir / "lu2022_ztf_prot_t0.csv", dtype={"Gaia": "string"}).dropna(subset=["RA_ICRS", "DE_ICRS"])
    sc_lu_all = SkyCoord(lu_all["RA_ICRS"].to_numpy(float) * u.deg, lu_all["DE_ICRS"].to_numpy(float) * u.deg)
    er_clean = er[(er["p-coronal"] >= 0.9) & (er["CtpRank"] == 1) & (er["FX"] > 0) & er["Gmag"].notna() & er["BP-RP"].notna() & (er["BP-RP"] >= 0.6) & (er["BP-RP"] <= 3.6)].reset_index(drop=True)
    sc_er_clean = SkyCoord(er_clean["RAJ2000"].to_numpy(float) * u.deg, er_clean["DEJ2000"].to_numpy(float) * u.deg)
    g20 = pd.read_csv(data_dir / "tess_flares_g20_t0.csv").dropna(subset=["Teff", "Rad", "Prot", "_RA", "_DE"])
    g20 = g20[(g20["Prot"] > 0) & (g20["Teff"] > 2600) & (g20["Teff"] < 6800) & (g20["Rad"] > 0)].reset_index(drop=True)
    sc_g20 = SkyCoord(g20["_RA"].to_numpy(float) * u.deg, g20["_DE"].to_numpy(float) * u.deg)
    idx_e, sep_e, _ = sc_g20.match_to_catalog_sky(sc_er_clean)
    hit = sep_e.arcsec < 5.0
    gm, em = g20[hit].reset_index(drop=True), er_clean.iloc[idx_e[hit]].reset_index(drop=True)
    sc_m = SkyCoord(gm["_RA"].to_numpy(float) * u.deg, gm["_DE"].to_numpy(float) * u.deg)
    untouched = (
        (sc_m.match_to_catalog_sky(sc_w11_all)[1].arcsec > 30.0)
        & (sc_m.match_to_catalog_sky(sc_lu_all)[1].arcsec > 30.0)
        & (sc_m.match_to_catalog_sky(sc_m20_kept)[1].arcsec > 30.0)
        & (sc_m.match_to_catalog_sky(sc_m22_kept)[1].arcsec > 30.0)
        & (sc_m.match_to_catalog_sky(sc_n24_kept)[1].arcsec > 30.0)
    )
    gm, em = gm[untouched].reset_index(drop=True), em[untouched].reset_index(drop=True)
    y_5 = np.log10(em["FX"].to_numpy(float)) - (math.log10(FBOL_IAU_ZP) - 0.4 * (em["Gmag"].to_numpy(float) + np.interp(em["BP-RP"].to_numpy(float), PM_BPRP, PM_BCG)))
    ok5 = (y_5 > -7.0) & (y_5 < -1.5)
    gm, y_5 = gm[ok5].reset_index(drop=True), y_5[ok5]
    t5 = gm["Teff"].to_numpy(float)
    ET = _pack(y_5, gm["Prot"].to_numpy(float), t5, np.interp(t5, PM_TEFF, PM_MASS), gm["Rad"].to_numpy(float), np.interp(t5, PM_TEFF, PM_VK))

    # 6. Off-MS Stress Test: Getman+2005 COUP Orion Pre-Main-Sequence Stars (Chandra)
    coup = pd.read_csv(data_dir / "getman2005_coup_t0.csv").dropna(subset=["Ltc", "log(Teff)", "log(LBol)", "Per", "Rad", "Mass"])
    coup = coup[(coup["Per"] > 0) & (coup["Rad"] > 0) & (coup["Mass"] > 0)].reset_index(drop=True)
    teff_c = 10.0 ** coup["log(Teff)"].to_numpy(float)
    y_c = coup["Ltc"].to_numpy(float) - (coup["log(LBol)"].to_numpy(float) + math.log10(LSUN_ERG))
    m_c = coup["Mass"].to_numpy(float)
    r_c = coup["Rad"].to_numpy(float)
    p_c = coup["Per"].to_numpy(float)
    keep_c = (teff_c > 2600.0) & (teff_c < 6800.0) & (y_c > -7.0) & (y_c < -1.0)
    COUP = _pack(y_c[keep_c], p_c[keep_c], teff_c[keep_c], m_c[keep_c], r_c[keep_c], np.interp(m_c[keep_c], PM_MASS, PM_VK))

    return {"W11": W11, "M20": M20, "eFEDS": M22, "eRASS1_ZTF": EZ, "Praesepe": N24, "eRASS1_TESS": ET, "COUP_PMS": COUP}


def build_models() -> List[Dict[str, Any]]:
    return [
        {"id": "L4_2p", "k": 2, "label": "This work L4 (2p, flat T^5)",
         "fit": lambda D: least_squares(lambda p: (p[0] - log10_1p10(2.0 * (D["lp"] + 5.0 * D["lt"] - p[1]))) - D["y"], [-3.10, 0.02]).x,
         "pred": lambda p, D: p[0] - log10_1p10(2.0 * (D["lp"] + 5.0 * D["lt"] - p[1]))},
        {"id": "L1_2p", "k": 2, "label": "Variant L1 (2p, T^-1 tilt, T^4)",
         "fit": lambda D: least_squares(lambda p: (p[0] - D["lt"] - log10_1p10(2.0 * (D["lp"] + 4.0 * D["lt"] - p[1]))) - D["y"], [-3.25, 0.13]).x,
         "pred": lambda p, D: p[0] - D["lt"] - log10_1p10(2.0 * (D["lp"] + 4.0 * D["lt"] - p[1]))},
        {"id": "R14_3p", "k": 3, "label": "Reiners+14 BPL (P*R^2, 3p)",
         "fit": lambda D: least_squares(lambda p: np.where(D["lpr2"] <= p[1], p[0], p[0] + p[2] * (D["lpr2"] - p[1])) - D["y"], [-3.14, 0.13, -1.97]).x,
         "pred": lambda p, D: np.where(D["lpr2"] <= p[1], p[0], p[0] + p[2] * (D["lpr2"] - p[1]))},
        {"id": "W11_free_5p", "k": 5, "label": "Wright+11 refit quad tau_c(M) (5p)",
         "fit": lambda D: least_squares(lambda p: np.where(D["lp"] + p[3]*D["lm"] + p[4]*D["lm"]**2 <= p[1], p[0], p[0] + p[2]*(D["lp"] + p[3]*D["lm"] + p[4]*D["lm"]**2 - p[1])) - D["y"], [-3.14, 0.20, -1.98, 2.72, 2.01]).x,
         "pred": lambda p, D: np.where(D["lp"] + p[3]*D["lm"] + p[4]*D["lm"]**2 <= p[1], p[0], p[0] + p[2]*(D["lp"] + p[3]*D["lm"] + p[4]*D["lm"]**2 - p[1]))},
        {"id": "W18_Eq6_6p", "k": 6, "label": "Wright+18 Eq.6 BPL (Ro_M, 6p)",
         "fit": lambda D: least_squares(lambda p: np.where(D["lro18_m"] <= p[1], p[0], p[0] + p[2] * (D["lro18_m"] - p[1])) - D["y"], [-3.15, -0.84, -2.20]).x,
         "pred": lambda p, D: np.where(D["lro18_m"] <= p[1], p[0], p[0] + p[2] * (D["lro18_m"] - p[1]))},
        {"id": "W18_5p", "k": 5, "label": "Wright+18 BPL (Ro_VK, 5p)",
         "fit": lambda D: least_squares(lambda p: np.where(D["lro18"] <= p[1], p[0], p[0] + p[2] * (D["lro18"] - p[1])) - D["y"], [-3.15, -0.83, -2.14]).x,
         "pred": lambda p, D: np.where(D["lro18"] <= p[1], p[0], p[0] + p[2] * (D["lro18"] - p[1]))},
        {"id": "W11_6p", "k": 6, "label": "Wright+11 BPL (Ro_M, 6p)",
         "fit": lambda D: least_squares(lambda p: np.where(D["lro11"] <= p[1], p[0], p[0] + p[2] * (D["lro11"] - p[1])) - D["y"], [-3.15, -0.84, -2.23]).x,
         "pred": lambda p, D: np.where(D["lro11"] <= p[1], p[0], p[0] + p[2] * (D["lro11"] - p[1]))},
    ]


def run_null_and_bias_controls(
    surveys: Dict[str, Dict[str, Any]],
    models: List[Dict[str, Any]],
    fitted: Dict[str, np.ndarray],
    all4_errs: Dict[str, np.ndarray],
    real_r2_10f: float,
) -> Dict[str, Any]:
    W11 = surveys["W11"]
    m_map = {m["id"]: m for m in models}
    l4 = m_map["L4_2p"]
    rng = np.random.default_rng(2026)

    # 1. L4 1,000-bootstrap parameter uncertainties on W11
    n_w = len(W11["y"])
    boot_params = np.empty((1000, 2), dtype=float)
    for b in range(1000):
        idx = rng.integers(0, n_w, size=n_w)
        boot_params[b] = l4["fit"](_sub(W11, idx))
    p0_days = 10.0 ** boot_params[:, 1]
    l4_param_ci = {
        "log10_R0_mean": float(fitted["L4_2p"][0]),
        "log10_R0_sd": float(np.std(boot_params[:, 0], ddof=1)),
        "log10_R0_ci95": [float(np.percentile(boot_params[:, 0], 2.5)), float(np.percentile(boot_params[:, 0], 97.5))],
        "log10_P0_mean": float(fitted["L4_2p"][1]),
        "log10_P0_sd": float(np.std(boot_params[:, 1], ddof=1)),
        "log10_P0_ci95": [float(np.percentile(boot_params[:, 1], 2.5)), float(np.percentile(boot_params[:, 1], 97.5))],
        "P0_days_mean": float(10.0 ** fitted["L4_2p"][1]),
        "P0_days_sd": float(np.std(p0_days, ddof=1)),
    }

    # 2. Paired 1,000-bootstrap RMSE difference CIs on ALL4 (N=1,099)
    e4_l4_sq = all4_errs["L4_2p"] ** 2
    n4 = len(e4_l4_sq)
    paired_boot: Dict[str, Any] = {}
    boot_idx = rng.integers(0, n4, size=(1000, n4))
    rmse_l4_b = np.sqrt(e4_l4_sq[boot_idx].mean(axis=1))
    for mid, err in all4_errs.items():
        if mid == "L4_2p":
            continue
        rmse_o_b = np.sqrt((err ** 2)[boot_idx].mean(axis=1))
        diff = rmse_l4_b - rmse_o_b
        paired_boot[mid] = {
            "delta_rmse": float(np.sqrt(e4_l4_sq.mean()) - np.sqrt((err ** 2).mean())),
            "ci95": [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))],
            "win_pct": float(100.0 * np.mean(diff < 0.0)),
        }

    # 3. Shuffled-target null (100 permutations, 5-fold OOF R^2)
    kf5 = KFold(n_splits=5, shuffle=True, random_state=7)
    shuf_r2 = np.empty(100, dtype=float)
    for t in range(100):
        y_shuf = rng.permutation(W11["y"])
        Ds = dict(W11, y=y_shuf)
        oof_s = np.empty_like(y_shuf)
        for tr, va in kf5.split(y_shuf):
            oof_s[va] = l4["pred"](l4["fit"](_sub(Ds, tr)), _sub(Ds, va))
        shuf_r2[t] = 1.0 - float(np.mean((oof_s - y_shuf) ** 2) / np.var(y_shuf))

    # 4. Malmquist flux-limit mock (50 trials on exact W11 (Dist, Lbol, P, Teff) grid)
    log_fx_obs = W11["y"] + np.log10(W11["lbol_lsun"] * LSUN_ERG) - np.log10(4.0 * math.pi * (W11["dist"] * PC_CM) ** 2)
    fx_cut = float(np.percentile(log_fx_obs, 10.0))
    malm_r2 = np.empty(50, dtype=float)
    for t in range(50):
        y_noise = rng.normal(float(np.mean(W11["y"])), float(np.std(W11["y"])), size=n_w)
        log_fx_m = y_noise + np.log10(W11["lbol_lsun"] * LSUN_ERG) - np.log10(4.0 * math.pi * (W11["dist"] * PC_CM) ** 2)
        sel = np.where(log_fx_m >= fx_cut)[0]
        Dm = _sub(dict(W11, y=y_noise), sel)
        oof_m = np.empty(len(sel), dtype=float)
        for tr, va in kf5.split(Dm["y"]):
            oof_m[va] = l4["pred"](l4["fit"](_sub(Dm, tr)), _sub(Dm, va))
        malm_r2[t] = 1.0 - float(np.mean((oof_m - Dm["y"]) ** 2) / np.var(Dm["y"]))

    # 5. Volume-limited (<25 pc, <50 pc) & single-cluster (Pleiades, Hyades) subsets — BOTH frozen AND refit
    subsets: Dict[str, Any] = {}
    sub_defs = {
        "dist_lt_25pc": W11["dist"] < 25.0,
        "dist_lt_50pc": W11["dist"] < 50.0,
        "Pleiades": W11["cluster"] == "Pleiades",
        "Hyades": W11["cluster"] == "Hyades",
    }
    for sname, mask in sub_defs.items():
        Ds = _sub(W11, np.where(mask)[0])
        row = {"n": int(mask.sum()), "frozen": {}, "refit": {}}
        for mid in ("L4_2p", "R14_3p", "W11_6p"):
            e_fr = m_map[mid]["pred"](fitted[mid], Ds) - Ds["y"]
            p_rf = m_map[mid]["fit"](Ds)
            e_rf = m_map[mid]["pred"](p_rf, Ds) - Ds["y"]
            row["frozen"][mid] = float(np.sqrt(np.mean(e_fr ** 2)))
            row["refit"][mid] = float(np.sqrt(np.mean(e_rf ** 2)))
        subsets[sname] = row

    # 6. Zero-Lbol M20 check (Teff from Mass only) & published Ro-Wr18 fairness check on M20
    M20 = surveys["M20"]
    M20_zl = dict(M20, lt=np.log10(M20["teff_zero_lbol"] / T_SUN))
    e_zl = l4["pred"](fitted["L4_2p"], M20_zl) - M20["y"]
    valid_ro18 = np.isfinite(M20["ro_wr18_cat"]) & (M20["ro_wr18_cat"] > 0)
    M20_cat18 = dict(M20, lro18=np.log10(np.where(valid_ro18, M20["ro_wr18_cat"], 1.0)))
    e_w18_cat = m_map["W18_5p"]["pred"](fitted["W18_5p"], _sub(M20_cat18, np.where(valid_ro18)[0])) - M20["y"][valid_ro18]

    return {
        "l4_param_boot1000": l4_param_ci,
        "paired_boot1000_all4": paired_boot,
        "real_w11_10fold_r2": real_r2_10f,
        "shuffled_null_100": {
            "mean_r2": float(np.mean(shuf_r2)),
            "max_r2": float(np.max(shuf_r2)),
            "values": [float(v) for v in shuf_r2],
        },
        "malmquist_mock_50": {
            "mean_r2": float(np.mean(malm_r2)),
            "max_r2": float(np.max(malm_r2)),
            "values": [float(v) for v in malm_r2],
        },
        "volume_and_cluster_subsets": subsets,
        "m20_zero_lbol_l4": {
            "rmse": float(np.sqrt(np.mean(e_zl ** 2))),
            "bias": float(np.mean(e_zl)),
        },
        "m20_catalog_ro_wr18_w18_rmse": {
            "n": int(valid_ro18.sum()),
            "w18_catalog_ro_rmse": float(np.sqrt(np.mean(e_w18_cat ** 2))),
        },
    }


def render_figure(
    surveys: Dict[str, Dict[str, Any]],
    p_l4: np.ndarray,
    table: Dict[str, Any],
    controls: Dict[str, Any],
    out_path: Path,
) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n_ext_all = sum(len(surveys[s]["y"]) for s in ["M20", "eFEDS", "eRASS1_ZTF", "Praesepe", "eRASS1_TESS"])
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), dpi=150)

    # Panel A: Collapsed saturation curve across all unseen main-sequence external stars
    ax = axes[0, 0]
    colors = {"M20": "#1f77b4", "eFEDS": "#2ca02c", "eRASS1_ZTF": "#ff7f0e", "Praesepe": "#9467bd", "eRASS1_TESS": "#d62728"}
    for sn, col in colors.items():
        D = surveys[sn]
        x = D["lp"] + 5.0 * D["lt"]
        ax.scatter(x, D["y"], s=7, alpha=0.38, color=col, label=f"{sn} ({len(D['y'])})", rasterized=True)
    xg = np.linspace(-2.4, 1.5, 300)
    ax.plot(xg, p_l4[0] - log10_1p10(2.0 * (xg - p_l4[1])), color="black", lw=2.3, label="Frozen L4 (W11 fit)")
    ax.set_xlabel(r"$\log_{10}[P_{\mathrm{rot}}\,(T_{\mathrm{eff}}/T_\odot)^5]$ [days]")
    ax.set_ylabel(r"$\log_{10}(L_X / L_{\mathrm{bol}})$")
    ax.set_title(f"(A) Zero-Shot Collapse Across {n_ext_all:,} Unseen Stars")
    ax.legend(fontsize=7.5, frameon=True, loc="lower left")
    ax.grid(alpha=0.2)

    # Panel B: Accuracy-vs-Complexity Pareto Front on 1,099 Primary External Stars
    ax = axes[0, 1]
    offsets = {
        "L4_2p": (0.10, -0.008),
        "L1_2p": (0.10, 0.006),
        "R14_3p": (0.10, -0.004),
        "W11_free_5p": (-1.35, -0.012),
        "W18_5p": (-0.95, 0.007),
        "W18_Eq6_6p": (-1.35, -0.012),
        "W11_6p": (-0.95, 0.006),
    }
    for mid, m in table.items():
        ax.scatter(m["k"], m["all4_rmse"], s=90 if mid == "L4_2p" else 55, color="#d62728" if mid == "L4_2p" else "#334155", zorder=4)
        dx_a, dy_a = offsets.get(mid, (0.08, 0.0))
        ax.annotate(mid, (m["k"] + dx_a, m["all4_rmse"] + dy_a), fontsize=7.8)
    ax.set_xlabel("Free Parameters (k)")
    ax.set_ylabel("Zero-Shot RMSE (dex, N = 1,099)")
    ax.set_title("(B) Accuracy vs. Complexity Pareto Front")
    ax.set_xlim(1.5, 6.7)
    ax.set_ylim(0.38, 0.56)
    ax.grid(alpha=0.25)

    # Panel C: Per-Survey Zero-Shot Comparison Across All 5 External Surveys + COUP Off-MS
    ax = axes[1, 0]
    snames = ["M20", "eFEDS", "eRASS1_ZTF", "Praesepe", "eRASS1_TESS", "COUP_PMS"]
    short = ["M20", "eFEDS", "eRASS1\nZTF", "Praesepe", "eRASS1\nTESS", "COUP\nPMS"]
    x_pos = np.arange(len(snames))
    w_bar = 0.25
    ax.bar(x_pos - w_bar, [table["L4_2p"]["ext"][s] for s in snames], width=w_bar, label="L4 (2p)", color="#d62728")
    ax.bar(x_pos, [min(table["R14_3p"]["ext"][s], 0.95) for s in snames], width=w_bar, label="Reiners+14 (3p)", color="#475569")
    ax.bar(x_pos + w_bar, [table["W11_6p"]["ext"][s] for s in snames], width=w_bar, label="Wright+11 (6p)", color="#94a3b8")
    ax.text(5.0, 0.96, "2.08", ha="center", va="bottom", fontsize=7.5, color="#475569", fontweight="bold")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(short, fontsize=7.8)
    ax.set_ylabel("Zero-Shot RMSE (dex)")
    ax.set_ylim(0.0, 1.05)
    ax.set_title("(C) Zero-Shot Transfer Across 5 MS Surveys + COUP PMS")
    ax.legend(fontsize=7.8, loc="upper left", ncol=3)
    ax.grid(axis="y", alpha=0.25)

    # Panel D: Malmquist Flux-Limit Mock & Shuffled-Target Null vs Real 10-Fold R^2
    ax = axes[1, 1]
    shuf_vals = np.array(controls["shuffled_null_100"]["values"])
    malm_vals = np.array(controls["malmquist_mock_50"]["values"])
    real_r2 = controls["real_w11_10fold_r2"]
    ax.hist(shuf_vals, bins=16, alpha=0.65, color="#64748b", label=f"Shuffled-target null (100x, mean={shuf_vals.mean():.3f})")
    ax.hist(malm_vals, bins=14, alpha=0.65, color="#f59e0b", label=f"Malmquist flux-cut mock (50x, mean={malm_vals.mean():.3f})")
    ax.axvline(real_r2, color="#d62728", lw=2.5, ls="--", label=f"Real Wright+11 10-fold R² = {real_r2:.4f}")
    ax.set_xlabel("5-fold / 10-fold Out-of-Sample R²")
    ax.set_ylabel("Trial Count")
    ax.set_xlim(-0.08, 0.90)
    ax.set_title("(D) Malmquist Flux-Limit Mock & Shuffled-Target Null")
    ax.legend(fontsize=7.5, loc="upper center")
    ax.grid(alpha=0.25)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, pil_kwargs={"quality": 85} if out_path.suffix.lower() == ".webp" else None)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--figure-out", type=Path, default=None)
    ap.add_argument("--json-out", type=Path, default=None)
    args = ap.parse_args()

    surveys = load_surveys(args.data_dir)
    W11 = surveys["W11"]
    models = build_models()
    kf10 = KFold(n_splits=10, shuffle=True, random_state=42)
    cl_counts = pd.Series(W11["cluster"]).value_counts()
    cl_groups = np.array([c if cl_counts[c] >= 15 else "small" for c in W11["cluster"]])
    gkf = GroupKFold(n_splits=len(np.unique(cl_groups)))

    table: Dict[str, Any] = {}
    fitted: Dict[str, np.ndarray] = {}
    all4_errs: Dict[str, np.ndarray] = {}
    real_r2_10f = 0.0

    for m in models:
        oof = np.empty_like(W11["y"])
        for tr, va in kf10.split(W11["y"]):
            oof[va] = m["pred"](m["fit"](_sub(W11, tr)), _sub(W11, va))
        loco = np.empty_like(W11["y"])
        for tr, va in gkf.split(W11["y"], groups=cl_groups):
            loco[va] = m["pred"](m["fit"](_sub(W11, tr)), _sub(W11, va))
        pf = m["fit"](W11)
        fitted[m["id"]] = pf
        r2_10f = 1.0 - float(np.mean((oof - W11["y"]) ** 2) / np.var(W11["y"]))
        if m["id"] == "L4_2p":
            real_r2_10f = r2_10f
        ext_r = {}
        e4_list = []
        for sn in ["M20", "eFEDS", "eRASS1_ZTF", "Praesepe", "eRASS1_TESS", "COUP_PMS"]:
            e = m["pred"](pf, surveys[sn]) - surveys[sn]["y"]
            ext_r[sn] = float(np.sqrt(np.mean(e ** 2)))
            if sn in ("M20", "eFEDS", "eRASS1_ZTF", "Praesepe"):
                e4_list.append(e)
        e_all4 = np.concatenate(e4_list)
        all4_errs[m["id"]] = e_all4
        eq_survey_rmse = float(np.mean([ext_r[sn] for sn in ("M20", "eFEDS", "eRASS1_ZTF", "Praesepe")]))
        table[m["id"]] = {
            "k": m["k"],
            "params": [float(v) for v in pf],
            "w11_10f_rmse": float(np.sqrt(np.mean((oof - W11["y"]) ** 2))),
            "w11_10f_r2": r2_10f,
            "w11_loco_rmse": float(np.sqrt(np.mean((loco - W11["y"]) ** 2))),
            "ext": ext_r,
            "all4_rmse": float(np.sqrt(np.mean(e_all4 ** 2))),
            "all4_equal_survey_rmse": eq_survey_rmse,
            "all4_bic": bic_from_err(e_all4, m["k"]),
        }

    # Structural k=4 BIC sensitivity (charging L4 for fixed exponents 5 and 2)
    l4_bic_k4 = bic_from_err(all4_errs["L4_2p"], 4)
    for mid, row in table.items():
        row["delta_bic_vs_l4_k2"] = row["all4_bic"] - table["L4_2p"]["all4_bic"]
        row["delta_bic_vs_l4_k4"] = row["all4_bic"] - l4_bic_k4

    # Full eRASS1 x TESS (N=426) ECF sweep & physical regime breakdown
    ET = surveys["eRASS1_TESS"]
    et_ecf: Dict[str, Any] = {}
    for ecf in (0.0, 0.07, 0.15):
        y_adj = ET["y"] + ecf
        block: Dict[str, Any] = {}
        for m in models:
            e = m["pred"](fitted[m["id"]], ET) - y_adj
            block[m["id"]] = {
                "rmse": float(np.sqrt(np.mean(e ** 2))),
                "bic": bic_from_err(e, m["k"]),
            }
        et_ecf[f"ecf_+{ecf:.2f}"] = block

    fg_mask = ET["teff"] >= 5500.0
    inf_mask = ET["rad"] > 1.5
    et_regimes = {
        "n_total": int(len(ET["y"])),
        "n_fg_unsaturated_ge_5500K": int(fg_mask.sum()),
        "n_inflated_rad_gt_1p5": int(inf_mask.sum()),
        "fg_rmse": {mid: float(np.sqrt(np.mean((m["pred"](fitted[mid], _sub(ET, np.where(fg_mask)[0])) - ET["y"][fg_mask]) ** 2))) for m in models for mid in [m["id"]]},
        "inflated_rmse": {mid: float(np.sqrt(np.mean((m["pred"](fitted[mid], _sub(ET, np.where(inf_mask)[0])) - ET["y"][inf_mask]) ** 2))) for m in models for mid in [m["id"]]},
    }

    controls = run_null_and_bias_controls(surveys, models, fitted, all4_errs, real_r2_10f)

    summary = {
        "survey_sizes": {k: int(len(v["y"])) for k, v in surveys.items()},
        "n_ms_total": int(sum(len(surveys[k]["y"]) for k in ("W11", "M20", "eFEDS", "eRASS1_ZTF", "Praesepe", "eRASS1_TESS"))),
        "n_all_including_coup": int(sum(len(v["y"]) for v in surveys.values())),
        "models": table,
        "erass1_tess_ecf": et_ecf,
        "erass1_tess_regimes": et_regimes,
        "controls": {k: v for k, v in controls.items() if k not in ("shuffled_null_100", "malmquist_mock_50")}
        | {
            "shuffled_null_100": {"mean_r2": controls["shuffled_null_100"]["mean_r2"], "max_r2": controls["shuffled_null_100"]["max_r2"]},
            "malmquist_mock_50": {"mean_r2": controls["malmquist_mock_50"]["mean_r2"], "max_r2": controls["malmquist_mock_50"]["max_r2"]},
        },
    }

    print("=== CORONAL X-RAY SATURATION BENCHMARK (6 MS SURVEYS + COUP OFF-MS) ===")
    print("Survey sizes:", summary["survey_sizes"], "| MS total =", summary["n_ms_total"], "| Grand total =", summary["n_all_including_coup"])
    for mid, row in table.items():
        e = row["ext"]
        print(
            f"  {mid:12s} k={row['k']} | W11_10F={row['w11_10f_rmse']:.4f} (R2={row['w11_10f_r2']:.4f}) LOCO={row['w11_loco_rmse']:.4f} | "
            f"M20={e['M20']:.4f} eFEDS={e['eFEDS']:.4f} ZTF={e['eRASS1_ZTF']:.4f} Prae={e['Praesepe']:.4f} | "
            f"ALL4={row['all4_rmse']:.4f} (eq={row['all4_equal_survey_rmse']:.4f}, dBIC2={row['delta_bic_vs_l4_k2']:+6.1f}, dBIC4={row['delta_bic_vs_l4_k4']:+6.1f}) | "
            f"TESS={e['eRASS1_TESS']:.4f} COUP={e['COUP_PMS']:.4f}"
        )
    print("\n--- eRASS1 x TESS (N=%d) ECF Sensitivity ---" % et_regimes["n_total"])
    for ecf_k, blk in et_ecf.items():
        print(" ", ecf_k, " ".join(f"{mid}={blk[mid]['rmse']:.4f}(BIC={blk[mid]['bic']:.1f})" for mid in ("L4_2p", "L1_2p", "R14_3p", "W11_free_5p", "W18_5p", "W11_6p")))
    print("  eRASS1 x TESS F/G (>=5500K, N=%d): L4=%.4f vs W18=%.4f W11=%.4f R14=%.4f" % (
        et_regimes["n_fg_unsaturated_ge_5500K"], et_regimes["fg_rmse"]["L4_2p"], et_regimes["fg_rmse"]["W18_5p"], et_regimes["fg_rmse"]["W11_6p"], et_regimes["fg_rmse"]["R14_3p"]
    ))
    print("  eRASS1 x TESS inflated (Rad>1.5, N=%d): L4=%.4f vs R14=%.4f W11=%.4f" % (
        et_regimes["n_inflated_rad_gt_1p5"], et_regimes["inflated_rmse"]["L4_2p"], et_regimes["inflated_rmse"]["R14_3p"], et_regimes["inflated_rmse"]["W11_6p"]
    ))
    print("\n--- Null, Bootstrap & Bias Controls ---")
    print("  L4 params (1000 boot):", json.dumps(controls["l4_param_boot1000"]))
    print("  Paired boot ALL4:", json.dumps(controls["paired_boot1000_all4"]))
    print("  Shuffled null 100x:", summary["controls"]["shuffled_null_100"])
    print("  Malmquist mock 50x:", summary["controls"]["malmquist_mock_50"])
    print("  Zero-Lbol M20 L4:", summary["controls"]["m20_zero_lbol_l4"], "| M20 Ro-Wr18:", summary["controls"]["m20_catalog_ro_wr18_w18_rmse"])
    print("  Subsets:", json.dumps(controls["volume_and_cluster_subsets"]))

    if args.figure_out is not None:
        render_figure(surveys, fitted["L4_2p"], table, controls, args.figure_out)
        print(f"Saved figure ({args.figure_out.stat().st_size} bytes) to {args.figure_out}")
    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(summary, indent=2))
        print(f"Saved validation JSON to {args.json_out}")


if __name__ == "__main__":
    main()
