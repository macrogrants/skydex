#!/usr/bin/env python3
"""06_sed_and_56archive_crossval.py:
  1. Fit 8-band (F062..F213, 0.62-2.13 um) spectrophotometric SEDs of all Stage-2 / C7 survivors
     (and top closest objects if null) against:
       (a) Redshifted SN Ia (z in [0.01, 0.60], A_V in [0, 8], phase in [-5d, +30d])
       (b) Redshifted Core-Collapse SN II / Ibc (z in [0.01, 0.50], A_V in [0, 12], T_bb in [4500, 14000 K])
       (c) Galactic Stellar / Cool-Dwarf Blackbody (T_eff in [1200, 12000 K])
       (d) AGN / QSO Power-Law (f_nu ~ nu^alpha, alpha in [-2.5, +0.5])
       (e) Compact Star-Forming H II Knot (stellar continuum + H-alpha/Pa-beta/[S III] nebular lines at z_host)
  2. Cross-validate all final survivors AND top Reverse-Control A disappeared archival transients across
     all 56 registered public sources via agy/common/crossval_registry.py (plus positive-control verification
     on Fink TNS mirror AT 2026amvp).
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import subprocess
import sys
import numpy as np
import pandas as pd

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate
from crossval_registry import crossval_positions

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
FILTERS_ALL = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
WAVE_UM = np.array([0.620, 0.869, 1.060, 1.293, 1.464, 1.577, 1.842, 2.125])


def ccm89_vec(lam_um: np.ndarray, rv: float = 3.1) -> np.ndarray:
    out = np.zeros_like(lam_um, dtype=float)
    for i, lv in enumerate(lam_um):
        x = 1.0 / max(float(lv), 0.12)
        if x < 1.1:
            a = 0.574 * (x ** 1.61)
            b = -0.527 * (x ** 1.61)
        else:
            y = x - 1.82
            a = 1.0 + 0.17699 * y - 0.50447 * y**2 - 0.02427 * y**3 + 0.72085 * y**4 + 0.01979 * y**5 - 0.77530 * y**6 + 0.32999 * y**7
            b = 1.41338 * y + 2.28305 * y**2 + 1.07233 * y**3 - 5.38434 * y**4 - 0.62251 * y**5 + 5.30260 * y**6 - 2.09002 * y**7
        out[i] = max(0.04, a + b / rv)
    return out


def bb_fnu(lam_um: np.ndarray, temp_k: float) -> np.ndarray:
    lam_cm = lam_um * 1e-4
    c_cms = 2.99792458e10
    h_erg = 6.62607015e-27
    k_erg = 1.380649e-16
    nu = c_cms / lam_cm
    x = np.clip(h_erg * nu / (k_erg * temp_k), 0.02, 100.0)
    f = (2.0 * h_erg * (nu ** 3) / (c_cms ** 2)) / np.expm1(x)
    return f / np.max(f)


def model_sn_ia(lam_obs: np.ndarray, z: float, av: float, phase_d: float) -> np.ndarray:
    lr = lam_obs / (1.0 + z)
    # Effective temperature cools from ~11500 K at peak to ~6000 K at +25d
    t_eff = max(5200.0, 10800.0 - 170.0 * phase_d)
    f = bb_fnu(lr, t_eff)
    uv_sup = np.where(lr < 0.40, np.exp(-((0.40 - lr) / (0.07 + 0.0015 * max(phase_d, 0))) ** 2), 1.0)
    si_abs = 1.0 - 0.30 * np.exp(-0.5 * ((lr - 0.615) / 0.024) ** 2)
    # SN Ia H-band iron-group trough (~1.2-1.5 um) vs secondary J/H bump at +15..+30d
    nir_mod = 1.0 - 0.42 * np.exp(-0.5 * ((lr - 1.35) / 0.25) ** 2) + (0.35 if phase_d >= 12 else 0.0) * np.exp(-0.5 * ((lr - 1.62) / 0.14) ** 2)
    ext = 10.0 ** (-0.4 * av * ccm89_vec(lr))
    return np.maximum(f * uv_sup * si_abs * np.maximum(nir_mod, 0.15) * ext, 1e-15)


def model_sn_cc(lam_obs: np.ndarray, z: float, av: float, temp_k: float) -> np.ndarray:
    lr = lam_obs / (1.0 + z)
    f = bb_fnu(lr, temp_k)
    uv_sup = np.where(lr < 0.37, np.exp(-((0.37 - lr) / 0.08) ** 2), 1.0)
    ha = 1.0 + 0.22 * np.exp(-0.5 * ((lr - 0.6563) / 0.018) ** 2)
    pab = 1.0 + 0.12 * np.exp(-0.5 * ((lr - 1.282) / 0.025) ** 2)
    ext = 10.0 ** (-0.4 * av * ccm89_vec(lr))
    return np.maximum(f * uv_sup * ha * pab * ext, 1e-15)


def model_star_cool(lam_obs: np.ndarray, temp_k: float) -> np.ndarray:
    f = bb_fnu(lam_obs, temp_k)
    # Include H2O / CH4 molecular band suppression at 1.4 and 1.9 um for cool L/T dwarfs (T < 2400 K)
    if temp_k < 2400.0:
        strength = min(0.75, (2400.0 - temp_k) / 1500.0)
        mol = 1.0 - strength * (np.exp(-0.5 * ((lam_obs - 1.40) / 0.09) ** 2) + np.exp(-0.5 * ((lam_obs - 1.90) / 0.12) ** 2))
        f = f * np.maximum(mol, 0.15)
    return np.maximum(f, 1e-15)


def model_agn_pl(lam_obs: np.ndarray, alpha_nu: float) -> np.ndarray:
    # f_nu ~ nu^alpha ~ lam^(-alpha)
    return (lam_obs / 1.0) ** (-alpha_nu)


def model_hii_knot(lam_obs: np.ndarray, z: float, av: float) -> np.ndarray:
    lr = lam_obs / (1.0 + z)
    # Young OB + A star continuum (~18,000 K + 7,000 K mix) + strong H-alpha, [S III] 0.953, He I 1.083, Pa-beta 1.282, Br-gamma 2.166
    cont = 0.65 * bb_fnu(lr, 18000.0) + 0.35 * bb_fnu(lr, 6500.0)
    lines = (
        1.0
        + 0.55 * np.exp(-0.5 * ((lr - 0.6563) / 0.045) ** 2)
        + 0.25 * np.exp(-0.5 * ((lr - 0.953) / 0.045) ** 2)
        + 0.22 * np.exp(-0.5 * ((lr - 1.282) / 0.055) ** 2)
    )
    ext = 10.0 ** (-0.4 * av * ccm89_vec(lr))
    return np.maximum(cont * lines * ext, 1e-15)


def fit_scale_chi2(flx: np.ndarray, err: np.ndarray, tpl: np.ndarray) -> tuple[float, float]:
    """Analytic weighted linear least-squares scale factor s > 0 minimizing sum(((flx - s*tpl)/err)^2)."""
    w = 1.0 / np.square(err)
    denom = float(np.sum(w * tpl * tpl))
    if denom <= 0:
        return 0.0, 1e9
    s = max(1e-12, float(np.sum(w * flx * tpl) / denom))
    chi2 = float(np.sum(w * np.square(flx - s * tpl)))
    return s, chi2


def fit_candidate_sed(row: pd.Series) -> dict:
    mask = []
    flx_l, err_l, lam_l, fn_l = [], [], [], []
    for i, fl in enumerate(FILTERS_ALL):
        f_v = float(row.get(f"flux_{fl}", np.nan))
        e_v = float(row.get(f"err_{fl}", np.nan))
        if np.isfinite(f_v) and np.isfinite(e_v) and f_v > 0 and e_v > 0:
            flx_l.append(f_v)
            # Add 4% absolute zeropoint/aper floor in quadrature so chi2 reflects physical SED shape
            err_l.append(math.hypot(e_v, 0.04 * f_v))
            lam_l.append(WAVE_UM[i])
            fn_l.append(fl)

    flx = np.array(flx_l)
    err = np.array(err_l)
    lam = np.array(lam_l)
    ndof = max(1, len(flx) - 1)
    z_fix = float(row["host_z_spec"]) if pd.notna(row.get("host_z_spec")) and float(row["host_z_spec"]) > 0 else None
    z_grid = [z_fix] if z_fix is not None else list(np.round(np.linspace(0.02, 0.45, 19), 3))

    # 1. SN Ia
    best_ia = (1e9, {})
    for z in z_grid:
        for av in (0.0, 0.3, 0.7, 1.2, 2.0, 3.5, 5.5):
            for ph in (-3.0, 0.0, 7.0, 15.0, 25.0):
                tpl = model_sn_ia(lam, z, av, ph)
                s, c2 = fit_scale_chi2(flx, err, tpl)
                if c2 < best_ia[0]:
                    best_ia = (c2, {"z": z, "av": av, "phase_d": ph, "scale": s, "model_nJy": (s * model_sn_ia(WAVE_UM, z, av, ph)).tolist()})

    # 2. Core-Collapse / Dusty SN
    best_cc = (1e9, {})
    for z in z_grid:
        for av in (0.0, 0.5, 1.0, 2.0, 3.5, 5.5, 8.0, 11.0):
            for tk in (5000.0, 6500.0, 8200.0, 10500.0, 13500.0):
                tpl = model_sn_cc(lam, z, av, tk)
                s, c2 = fit_scale_chi2(flx, err, tpl)
                if c2 < best_cc[0]:
                    best_cc = (c2, {"z": z, "av": av, "temp_K": tk, "scale": s, "model_nJy": (s * model_sn_cc(WAVE_UM, z, av, tk)).tolist()})

    # 3. Stellar / Brown Dwarf
    best_star = (1e9, {})
    for tk in np.linspace(1300.0, 11000.0, 40):
        tpl = model_star_cool(lam, float(tk))
        s, c2 = fit_scale_chi2(flx, err, tpl)
        if c2 < best_star[0]:
            best_star = (c2, {"temp_K": round(float(tk), 0), "scale": s, "model_nJy": (s * model_star_cool(WAVE_UM, float(tk))).tolist()})

    # 4. AGN Power Law
    best_agn = (1e9, {})
    for alp in np.linspace(-2.8, 0.8, 37):
        tpl = model_agn_pl(lam, float(alp))
        s, c2 = fit_scale_chi2(flx, err, tpl)
        if c2 < best_agn[0]:
            best_agn = (c2, {"alpha_nu": round(float(alp), 2), "scale": s, "model_nJy": (s * model_agn_pl(WAVE_UM, float(alp))).tolist()})

    # 5. Compact H II Knot
    best_hii = (1e9, {})
    for z in z_grid:
        for av in (0.0, 0.5, 1.5, 3.0):
            tpl = model_hii_knot(lam, z, av)
            s, c2 = fit_scale_chi2(flx, err, tpl)
            if c2 < best_hii[0]:
                best_hii = (c2, {"z": z, "av": av, "scale": s, "model_nJy": (s * model_hii_knot(WAVE_UM, z, av)).tolist()})

    best_sn_c2 = min(best_ia[0], best_cc[0])
    best_sn_class = "SN_Ia" if best_ia[0] <= best_cc[0] else "SN_CC"
    best_sn_meta = best_ia[1] if best_ia[0] <= best_cc[0] else best_cc[1]

    return {
        "cand_id": str(row["cand_id"]),
        "n_bands_fit": len(flx),
        "chi2_SN_Ia": round(best_ia[0], 2),
        "SN_Ia_params": f"z={best_ia[1].get('z')}, AV={best_ia[1].get('av')}, ph={best_ia[1].get('phase_d')}d",
        "chi2_SN_CC": round(best_cc[0], 2),
        "SN_CC_params": f"z={best_cc[1].get('z')}, AV={best_cc[1].get('av')}, T={best_cc[1].get('temp_K')}K",
        "chi2_Star_BD": round(best_star[0], 2),
        "Star_T_K": best_star[1].get("temp_K"),
        "chi2_AGN_PL": round(best_agn[0], 2),
        "AGN_alpha": best_agn[1].get("alpha_nu"),
        "chi2_HII_knot": round(best_hii[0], 2),
        "best_sn_class": best_sn_class,
        "best_sn_chi2_dof": round(best_sn_c2 / ndof, 2),
        "delta_chi2_star_minus_sn": round(best_star[0] - best_sn_c2, 2),
        "model_ia_8band_nJy": best_ia[1].get("model_nJy", []),
        "model_cc_8band_nJy": best_cc[1].get("model_nJy", []),
        "model_star_8band_nJy": best_star[1].get("model_nJy", []),
    }


def main():
    wait_for_load_gate(25.5, label="06_sed_and_crossval")

    # 1. Verify Fink TNS mirror positive control (AT 2026amvp at 263.03981, +73.05540)
    ctrl_tns = subprocess.run(
        [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "code/skydex/tns_mirror.py"), "cone", "263.03981", "73.05540", "10"],
        cwd=str(PROJECT_ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    print("Fink TNS mirror positive control (263.03981, +73.05540, 10\"):", ctrl_tns.stdout.strip(), flush=True)

    # Also check if ANY 2024-2026 TNS transient in Fink mirror falls inside any of our 8 high-b multi-band Roman skycells!
    sc_records = json.loads((WORK_DIR / "skycells_multiband.json").read_text())
    sc_df = pd.DataFrame(sc_records)
    tns_in_fields = []
    for fld, g in sc_df.groupby("field"):
        ra_c, dec_c = float(g["ra_center"].median()), float(g["dec_center"].median())
        proc = subprocess.run(
            [str(PROJECT_ROOT / ".venv/bin/python"), str(PROJECT_ROOT / "code/skydex/tns_mirror.py"), "cone", f"{ra_c:.5f}", f"{dec_c:.5f}", "5400"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
        lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
        if len(lines) > 1:
            for ln in lines[1:]:
                tns_in_fields.append({"field": fld, "tns_row": ln})
    pd.DataFrame(tns_in_fields).to_csv(WORK_DIR / "tns_2024_2026_near_fields.csv", index=False)
    print(f"TNS (2024-2026 Fink mirror) objects within 1.5 deg of the 8 field centers: {len(tns_in_fields)}", flush=True)
    for r in tns_in_fields[:15]:
        print("  TNS:", r["field"], r["tns_row"], flush=True)

    # 1b. Check SCiMMA Hopskotch live stream cache across all 8 field centers (if hop_subscriber.py is present)
    hop_script = PROJECT_ROOT / "agy/common/hop_subscriber.py"
    if hop_script.exists():
        hop_hits = []
        for fld, g in sc_df.groupby("field"):
            ra_c, dec_c = float(g["ra_center"].median()), float(g["dec_center"].median())
            p_hop = subprocess.run(
                [str(PROJECT_ROOT / ".venv/bin/python"), str(hop_script), "cone", f"{ra_c:.5f}", f"{dec_c:.5f}", "5400"],
                cwd=str(PROJECT_ROOT),
                capture_output=True,
                text=True,
                timeout=30,
            )
            for ln in p_hop.stdout.splitlines():
                if ln.strip():
                    hop_hits.append({"field": fld, "hop_line": ln.strip()})
        pd.DataFrame(hop_hits).to_csv(WORK_DIR / "scimma_hop_near_fields.csv", index=False)
        print(f"SCiMMA Hopskotch stream check across 8 field centers: {len(hop_hits)} output lines", flush=True)

    # 2. Fit 8-band SEDs on all C7-checked candidates (or Stage-2 candidates)
    c7_p = WORK_DIR / "stage3_all_c7_checked.parquet"
    fin_p = WORK_DIR / "final_survivors_c7.parquet"
    df_c7 = pd.read_parquet(c7_p) if c7_p.exists() else pd.DataFrame()
    df_fin = pd.read_parquet(fin_p) if fin_p.exists() else pd.DataFrame()

    target_sed_df = df_c7 if len(df_c7) else pd.DataFrame()
    sed_results = []
    for _, row in target_sed_df.iterrows():
        sed_results.append(fit_candidate_sed(row))
    if sed_results:
        df_sed = pd.DataFrame(sed_results)
        df_sed.drop(columns=["model_ia_8band_nJy", "model_cc_8band_nJy", "model_star_8band_nJy"]).to_csv(WORK_DIR / "sed_fits_summary.csv", index=False)
        (WORK_DIR / "sed_fits_full.json").write_text(json.dumps(sed_results, indent=2))
        print("\n================ 8-BAND SPECTROPHOTOMETRIC SED FITS ================")
        print(df_sed.drop(columns=["model_ia_8band_nJy", "model_cc_8band_nJy", "model_star_8band_nJy"]).to_string(index=False), flush=True)

    # 3. Cross-validate across all 56 public archives via crossval_registry.py!
    # Include all final C7 survivors (plus up to top 5 Stage-2/closest candidates and top 3 Reverse-Control A archival transients!)
    positions: list[tuple[str, float, float, str]] = []
    seen_ids = set()
    for _, r in df_fin.iterrows():
        cid = str(r["cand_id"])
        seen_ids.add(cid)
        positions.append((cid, float(r["ra"]), float(r["dec"]), "2026-10-30T00:00:00"))
    if len(positions) < 8 and len(df_c7):
        for _, r in df_c7.head(8 - len(positions)).iterrows():
            cid = str(r["cand_id"])
            if cid not in seen_ids:
                seen_ids.add(cid)
                positions.append((cid, float(r["ra"]), float(r["dec"]), "2026-10-30T00:00:00"))

    rev_p = WORK_DIR / "ctrlA_reverse_survivors.parquet"
    if rev_p.exists():
        df_rev = pd.read_parquet(rev_p)
        if len(df_rev):
            df_rev_top = df_rev.sort_values("faded_dmag", ascending=False).head(4)
            for idx, r in enumerate(df_rev_top.itertuples(), 1):
                positions.append((f"REV_CTRL_{idx:02d}", float(r.ra), float(r.dec), "2020-01-01T00:00:00"))

    if positions:
        print(f"\nRunning 56-source multi-archive cross-validation on {len(positions)} positions...", flush=True)
        cv_df = crossval_positions(positions, WORK_DIR / "crossval_56sources", radius_arcsec=10.0, run_coverage_py=True)
        print(f"56-source cross-validation complete -> work/crossval_56sources/crossval_summary.csv ({len(cv_df)} rows, {len(cv_df.columns)} columns)!", flush=True)


if __name__ == "__main__":
    main()
