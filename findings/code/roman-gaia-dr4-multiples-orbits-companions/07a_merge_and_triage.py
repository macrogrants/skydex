#!/usr/bin/env python3
"""Step 7a: Deduplicate Stage B PSF-subtracted novel detections against gaiadr4.gaia_source,
compute empirical displaced-sky P_chance for every Stage B candidate, merge with clean Stage A
candidates, and compute dynamical acceleration consistency (a_obs vs G*M/a_proj^2).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import io
import math
import numpy as np
import pandas as pd
import requests

import sys
sys.path.insert(0, "./code")
from mult_lib import WORK_DIR, GAIA_TAP, GENERIC_UA, ang_sep_arcsec


def tap_query(adql: str, timeout: int = 120) -> pd.DataFrame:
    r = requests.post(
        GAIA_TAP,
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        headers={"User-Agent": GENERIC_UA},
        timeout=timeout,
    )
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def main():
    hosts = pd.read_csv(WORK_DIR / "hosts_on_detectors.csv").set_index("source_id")
    dB = pd.read_csv(WORK_DIR / "stageB_psf_detections.csv")
    ctrl = pd.read_parquet(WORK_DIR / "stageA_displaced_controls.parquet")
    hp = pd.read_parquet(WORK_DIR / "stageA_host_pixels.parquet")

    # Filter Stage B novel discovery peaks (clean non-spike OR SNR>=12, point-source FWHM)
    novB = dB[
        (dB["sample"] == "novel_discovery")
        & ((~dB["on_spike"]) | (dB["snr_med"] >= 12.0))
        & (dB["fwhm_ratio"].fillna(1.0).between(0.55, 2.1))
        & (dB["comp_ab"].notna())
    ].copy().reset_index(drop=True)

    print(f"Stage B clean novel peaks (with valid comp_ab): {len(novB)} around {novB['source_id'].nunique()} hosts")

    # Deduplicate Stage B peaks against gaiadr4.gaia_source within 0.6"
    u_sids = novB["source_id"].unique().tolist()
    g_nbs = []
    for b0 in range(0, len(u_sids), 15):
        batch = u_sids[b0:b0 + 15]
        conds = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {float(hosts.loc[s, 'ra_2017p5']):.6f}, {float(hosts.loc[s, 'dec_2017p5']):.6f}, 0.0014))"
            for s in batch
        )
        q = f"SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE {conds}"
        df_b = tap_query(q)
        if len(df_b):
            g_nbs.append(df_b)
    g_nb = pd.concat(g_nbs, ignore_index=True).drop_duplicates("source_id") if g_nbs else pd.DataFrame()
    if len(g_nb):
        dt = 9.25
        g_nb["ra_2026"] = g_nb["ra"] + (g_nb["pmra"].fillna(0) * dt / 3600000.0) / np.cos(np.radians(g_nb["dec"]))
        g_nb["dec_2026"] = g_nb["dec"] + (g_nb["pmdec"].fillna(0) * dt / 3600000.0)

    in_gaia = []
    p_chances = []
    a_proj_list = []
    abs_ab_list = []
    m_min_dyn_list = []
    accel_list = []
    det_filts_list = []

    # Physical constants: G = 6.6743e-11, Msun = 1.9885e30, AU = 1.4959787e11 m
    # 1 mas/yr^2 at d_pc: a_phys = (a_mas_yr2 * 1e-3 * d_pc * AU) / (365.25*86400)^2
    SEC_PER_YR = 365.25 * 86400.0
    AU_M = 1.4959787e11
    G_MSUN = 6.6743e-11 * 1.9885e30

    for r in novB.itertuples(index=False):
        sid = int(r.source_id)
        hm = hosts.loc[sid]
        # Gaia source check
        is_g = False
        if len(g_nb):
            sub = g_nb[g_nb["source_id"] != sid]
            if len(sub):
                s1 = ang_sep_arcsec(r.comp_ra, r.comp_dec, sub["ra"].values, sub["dec"].values)
                s2 = ang_sep_arcsec(r.comp_ra, r.comp_dec, sub["ra_2026"].values, sub["dec_2026"].values)
                if float(np.min(np.minimum(s1, s2))) <= 0.65:
                    is_g = True
        in_gaia.append(is_g)

        # Empirical P_chance from Stage A 20x displaced controls
        c_sub = ctrl[ctrl["source_id"] == sid]
        n_ctrl_exp = max(1, hp[hp["source_id"] == sid]["exp"].nunique()) * 20
        if len(c_sub):
            n_bg = int((c_sub["comp_ab"] <= float(r.comp_ab) + 0.5).sum())
            sigma_bg = n_bg / (n_ctrl_exp * math.pi * (3.5**2 - 0.15**2))
        else:
            sigma_bg = 0.0
        pc = 1.0 - math.exp(-math.pi * (float(r.sep_arcsec) ** 2) * sigma_bg)
        p_chances.append(round(pc, 5))

        d_pc = float(hm["dist_pc"]) if math.isfinite(hm["dist_pc"]) else np.nan
        a_proj = float(r.sep_arcsec) * d_pc if math.isfinite(d_pc) else np.nan
        abs_ab = float(r.comp_ab) - 5.0 * math.log10(d_pc / 10.0) if (math.isfinite(d_pc) and d_pc > 0) else np.nan
        a_tot = float(hm["accel_tot"]) if math.isfinite(hm["accel_tot"]) else np.nan

        # Minimum companion mass M_dyn_min (Msun) needed to produce observed Gaia DR4 astrometric
        # acceleration a_tot (mas/yr^2) at projected separation a_proj (AU):
        # a_phys = G * M_comp / r^2  =>  M_comp >= a_phys * a_proj^2 / G (assuming f_flux ~ 0, sin i = 1)
        if math.isfinite(a_tot) and a_tot > 0 and math.isfinite(a_proj) and a_proj > 0:
            a_phys = (a_tot * 1e-3 * d_pc * AU_M) / (SEC_PER_YR ** 2)
            m_min = a_phys * ((a_proj * AU_M) ** 2) / G_MSUN
        else:
            m_min = np.nan

        a_proj_list.append(round(a_proj, 1) if math.isfinite(a_proj) else np.nan)
        abs_ab_list.append(round(abs_ab, 2) if math.isfinite(abs_ab) else np.nan)
        m_min_dyn_list.append(round(m_min, 3) if math.isfinite(m_min) else np.nan)
        accel_list.append(round(a_tot, 3) if math.isfinite(a_tot) else np.nan)
        det_filts_list.append(str(hm["det_filts"]))

    novB["in_gaia_source"] = in_gaia
    novB["p_chance"] = p_chances
    novB["a_proj_au"] = a_proj_list
    novB["comp_abs_ab"] = abs_ab_list
    novB["accel_tot"] = accel_list
    novB["m_min_dyn_msun"] = m_min_dyn_list
    novB["host_det_filts"] = det_filts_list

    cleanB = novB[~novB["in_gaia_source"]].sort_values(["p_chance", "sep_arcsec"]).reset_index(drop=True)
    cleanB.to_csv(WORK_DIR / "stageB_gaia_unresolved_candidates.csv", index=False)

    print(f"\n=== STAGE B TRULY GAIA-UNRESOLVED CANDIDATES ===")
    print(f"Total not in gaia_source: {len(cleanB)} (removed {sum(in_gaia)} already in gaia_source)")
    print(f"  with P_chance < 0.05: {(cleanB['p_chance'] < 0.05).sum()}")
    print(f"  with P_chance < 0.01: {(cleanB['p_chance'] < 0.01).sum()}")
    cols = ["source_id", "catalogs", "filt", "host_g", "dist_pc", "pm_tot", "significance", "sep_arcsec", "pa_deg", "a_proj_au", "snr_med", "comp_ab", "comp_abs_ab", "dmag", "fwhm_ratio", "p_chance", "m_min_dyn_msun", "host_det_filts", "prog"]
    print(cleanB[cleanB["p_chance"] < 0.15][cols].to_string(index=False))


if __name__ == "__main__":
    main()
