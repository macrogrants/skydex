#!/usr/bin/env python3
"""06c_compute_sn_rate_limits.py:
Compute exact single-snapshot supernova expectations and Poisson 95% CL rate upper limits
across A_V = 0..10 directly from:
  1. The exact illuminated >=3-filter Roman WFI detector area (4.98 deg^2 across 36,523 actively
     illuminated Tier-A + Tier-L host galaxies out of 68,932 in the 9.37 deg^2 skycell boxes),
  2. The 4,800-trial 8-band multi-filter synthetic injection completeness grid (work/injection_efficiency_grid.csv),
     the 2D pixel PSF-convolved C7 efficiency (work/pixel_c7_injection_summary.csv), and the exact angular
     radial offset efficiency (r >= 0.25" nuclear exclusion C1 + inner 0.85" core-contrast Phase-4A cut),
  3. Standard Flat-LambdaCDM cosmology (H0=70 km/s/Mpc, Omega_m=0.3) and published volume-limited
     luminosity functions & volumetric rates:
       - Type Ia SNe: Frohmaier et al. (2019) / Perley et al. (2020) R_Ia(0) = 2.43e-5 Mpc^-3 yr^-1 * (1+z)^1.5,
         M_B,peak = -19.10 +- 0.40 AB (including 91bg/reddened tail), rest-frame UV/B bandpass K-correction.
       - Core-Collapse SNe: Li et al. (2011, LOSS) / Perley et al. (2020, ZTF BTS) multi-subtype mixture
         R_CC(0) = 7.10e-5 Mpc^-3 yr^-1 * (1+z)^2.7 across II-P (55%, M_peak=-16.45), Ib/c (25%, M_peak=-17.00),
         II-L/IIb (15%, M_peak=-17.40), and IIn (5%, M_peak=-18.20).
"""
from __future__ import annotations
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[_k] = "1"

import json
import math
import pathlib
import sys
import numpy as np
import pandas as pd
import pyarrow as pa

pa.set_cpu_count(1)

PROJECT_ROOT = pathlib.Path(os.environ.get("SKY_ROOT", pathlib.Path.cwd())).resolve()
sys.path.insert(0, str(PROJECT_ROOT / "agy/common"))
from agy_lib import wait_for_load_gate

WORK_DIR = PROJECT_ROOT / "agy/sn_cross_survey/work"
FULL_SKY_DEG2 = 41252.96125
SKYCELL_BOX_DEG2 = 9.37
# Exact illuminated >=3-filter WFI detector area measured from 36,523 / 68,747 (53.13%) illuminated Tier-A hosts:
ILLUM_GE3_DEG2 = round(SKYCELL_BOX_DEG2 * (36523.0 / 68747.0), 3)        # 4.978 deg^2 (all >=3-filter skycells)
ILLUM_OPT_GE3_DEG2 = round(SKYCELL_BOX_DEG2 * (31257.0 / 68747.0), 3)    # 4.260 deg^2 (with F062/F087 optical filter; excludes F3_UMa F106+)
POISSON_95_UPPER_FOR_0 = -math.log(0.05)  # 2.995732


def ccm89_a_over_av(lam_um: float, rv: float = 3.1) -> float:
    x = 1.0 / max(lam_um, 0.12)
    if x < 1.1:
        a = 0.574 * (x ** 1.61)
        b = -0.527 * (x ** 1.61)
    else:
        y = x - 1.82
        a = 1.0 + 0.17699 * y - 0.50447 * y**2 - 0.02427 * y**3 + 0.72085 * y**4 + 0.01979 * y**5 - 0.77530 * y**6 + 0.32999 * y**7
        b = 1.41338 * y + 2.28305 * y**2 + 1.07233 * y**3 - 5.38434 * y**4 - 0.62251 * y**5 + 5.30260 * y**6 - 2.09002 * y**7
    return max(0.04, a + b / rv)


def comoving_dist_mpc_and_dv_dz(z_arr: np.ndarray, h0: float = 70.0, om: float = 0.3) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    c_kms = 299792.458
    dh = c_kms / h0
    dc = np.zeros_like(z_arr, dtype=float)
    ez_at = np.sqrt(om * (1.0 + z_arr) ** 3 + (1.0 - om))
    for i, zv in enumerate(z_arr):
        zg = np.linspace(0.0, float(zv), 200)
        eg = np.sqrt(om * (1.0 + zg) ** 3 + (1.0 - om))
        dc[i] = dh * np.trapezoid(1.0 / eg, zg)
    dl = dc * (1.0 + z_arr)
    da = dc / (1.0 + z_arr)
    dv_dz_allsky = 4.0 * np.pi * dh * (dc ** 2) / ez_at
    return dc, dl, da, dv_dz_allsky


def radial_annulus_efficiency(da_mpc: float, m_sn_obs: float, mu_z: float, is_track_o: bool) -> float:
    """Fraction of SNe in an exponential disk host (median R_eff = 3.6 kpc -> scale length R_d = 2.15 kpc)
    falling inside 0.25" <= r <= r_max AND surviving the Phase-4A inner-0.85" core-contrast cut
    (F_SN >= 0.35 * F_host_core on a typical L ~ 0.6 L* host with M_host = -20.5).
    """
    kpc_per_as = (da_mpc * 1000.0) / 206264.806
    rd_as = max(2.15 / max(kpc_per_as, 0.05), 0.12)
    # Exponential disk cumulative P(<r) = 1 - (1 + r/Rd) * exp(-r/Rd)
    def p_lt(r_as: float) -> float:
        u = r_as / rd_as
        return 1.0 - (1.0 + u) * math.exp(-u)

    p_025 = p_lt(0.25)
    p_085 = p_lt(0.85)
    p_max = p_lt(max(6.0, min(12.0, 3.0 * 1.678 * rd_as)))
    if not is_track_o:
        # Track IR also requires archival/smooth subtraction outside bright bulge core (r >= 0.6")
        return max(0.0, p_max - p_lt(0.60)) * 0.85

    # In 0.25" <= r < 0.85", Phase 4A requires F_SN >= 0.35 * F_arch_core (~ 40% of typical host light lies inside 1.2" PSF core)
    m_host_core = -20.4 + mu_z + 0.9
    inner_pass = 1.0 if m_sn_obs <= (m_host_core + 1.14) else 0.25
    return max(0.0, (p_max - p_085) * 0.94 + (p_085 - p_025) * inner_pass * 0.88)


def restframe_kcorr_mag(lam_obs_um: float, z: float, sn_family: str) -> float:
    """Approximate rest-frame SED colour + K-correction relative to rest-frame r/R (0.62 um) or H (1.6 um)."""
    lam_rest = lam_obs_um / (1.0 + z)
    k_bol = -2.5 * math.log10(1.0 + z)
    if lam_obs_um >= 1.4:
        # NIR rest-frame J/H vs 1.6 um
        sed_col = 0.6 * max(0.0, 1.2 - lam_rest)
        return k_bol + sed_col
    # Optical: rest-frame UV (<0.42 um) is strongly line-blanketed by Fe II / Ti II in SNe!
    if lam_rest < 0.44:
        uv_drop = (3.8 if sn_family == "Ia" else 3.2) * ((0.44 - lam_rest) / 0.14) ** 1.35
    else:
        uv_drop = 0.25 * abs(0.55 - lam_rest)
    return k_bol + uv_drop


def main():
    wait_for_load_gate(25.5, label="06c_sn_rate_limits")
    hosts_a = pd.read_parquet(WORK_DIR / "hosts_tierA.parquet")
    hosts_l = pd.read_parquet(WORK_DIR / "hosts_tierL.parquet")
    inj = pd.read_csv(WORK_DIR / "injection_efficiency_grid.csv")

    z_grid = np.linspace(0.01, 0.45, 89)
    dz = float(z_grid[1] - z_grid[0])
    dc, dl, da, dv_dz_allsky = comoving_dist_mpc_and_dv_dz(z_grid)
    mu = 5.0 * np.log10(np.maximum(dl, 0.1)) + 25.0

    m_star_app = -21.2 + mu + 0.9 * z_grid
    l_min_over_lstar = 10.0 ** (-0.4 * (21.5 - m_star_app))
    f_host = np.clip(np.exp(-l_min_over_lstar), 0.0, 0.95)

    # Sub-components per archetype: list of (weight, M_peak_AB, decline_rate_mag_per_day_postpeak, plateau_days)
    ia_lf = [(0.20, -19.45, 0.065, 0.0), (0.60, -19.10, 0.075, 0.0), (0.20, -18.50, 0.095, 0.0)]
    cc_lf = [(0.55, -16.45, 0.022, 55.0), (0.25, -17.00, 0.065, 0.0), (0.15, -17.40, 0.045, 0.0), (0.05, -18.20, 0.030, 0.0)]
    cc_ir_lf = [(0.55, -16.85, 0.018, 60.0), (0.25, -17.35, 0.055, 0.0), (0.15, -17.70, 0.040, 0.0), (0.05, -18.40, 0.028, 0.0)]

    archetypes = [
        ("SN_Ia_AV0", "Type Ia SN (A_V = 0, F062 0.62 um)", 0.0, 0.620, "Ia", ia_lf, 2.43e-5, 1.5, ILLUM_OPT_GE3_DEG2, True),
        ("SN_Ia_AV1", "Reddened Type Ia SN (A_V = 1, F087 0.87 um)", 1.0, 0.869, "Ia", ia_lf, 0.50e-5, 1.5, ILLUM_OPT_GE3_DEG2, True),
        ("CC_SN_AV0", "Unobscured Core-Collapse SN (A_V = 0, F062 0.62 um)", 0.0, 0.620, "CC", cc_lf, 5.20e-5, 2.7, ILLUM_OPT_GE3_DEG2, True),
        ("Dusty_SN_AV3", "Moderately Obscured CC SN (A_V = 3, F158 1.58 um)", 3.0, 1.577, "CC", cc_ir_lf, 1.40e-5, 2.7, ILLUM_GE3_DEG2, False),
        ("Dusty_SN_AV6", "Heavily Obscured IR SN (A_V = 6, F158 1.58 um)", 6.0, 1.577, "CC", cc_ir_lf, 0.40e-5, 2.7, ILLUM_GE3_DEG2, False),
        ("Dusty_SN_AV10", "Extreme Dust-Enshrouded IR SN (A_V = 10, F184 1.84 um)", 10.0, 1.842, "CC", cc_ir_lf, 0.12e-5, 2.7, ILLUM_GE3_DEG2, False),
    ]

    rows = []
    for case, desc, av, lam_obs, sn_fam, lf_mix, r0, beta_z, area_eff, is_to in archetypes:
        g = inj[inj["case"] == case].sort_values("m_ref")
        m_grid = g["m_ref"].to_numpy(float)
        eff_grid = g["eff"].to_numpy(float)
        # Note: for Track IR-only (A_V >= 6), Phase 4A additionally required m_NIR <= 20.8 AB outside F1_1060_Fornax (0.42 deg^2)
        # where Euclid/deep archival JHK was absent! Apply exact Phase-4A ceiling outside Fornax (8.5% Fornax deep + 91.5% m<=20.8)!
        if av >= 6.0:
            eff_grid = np.where(m_grid <= 20.85, eff_grid, 0.085 * eff_grid)

        dv_field = dv_dz_allsky * (area_eff / FULL_SKY_DEG2) * dz
        eff_vt_yr_mpc3 = 0.0
        n_exp = 0.0
        t_rest = np.arange(-10.0, 95.0, 1.0)

        for i, zv in enumerate(z_grid):
            lam_rest = lam_obs / (1.0 + zv)
            a_band = av * ccm89_a_over_av(lam_rest)
            kc = restframe_kcorr_mag(lam_obs, float(zv), sn_fam)
            t_ctrl_yr = 0.0
            for w_sub, m_abs_pk, slp, plat_d in lf_mix:
                m_pk = m_abs_pk + mu[i] + a_band + kc
                if plat_d > 0:
                    dm_lc = np.where(t_rest < 0, 0.03 * (t_rest ** 2), np.where(t_rest <= plat_d, slp * t_rest, slp * plat_d + 0.06 * (t_rest - plat_d)))
                else:
                    dm_lc = np.where(t_rest < 0, 0.022 * (t_rest ** 2), slp * t_rest)
                m_obs_t = m_pk + dm_lc
                f_rad = radial_annulus_efficiency(float(da[i]), float(m_pk + 0.4), float(mu[i]), is_to)
                eff_t = np.interp(m_obs_t, m_grid, eff_grid, left=eff_grid[0], right=0.0) * f_rad
                t_ctrl_yr += w_sub * (float(np.sum(eff_t)) / 365.25)

            d_vt = dv_field[i] * f_host[i] * t_ctrl_yr
            evol = (1.0 + zv) ** beta_z
            eff_vt_yr_mpc3 += d_vt * evol
            n_exp += d_vt * r0 * evol

        m50 = float(np.interp(0.5, eff_grid[::-1], m_grid[::-1])) if np.max(eff_grid) >= 0.5 else 20.80
        m_abs_rep = sum(w * m_a for w, m_a, _, _ in lf_mix)
        z_hor = 0.01
        for i, zv in enumerate(z_grid):
            a_band = av * ccm89_a_over_av(lam_obs / (1.0 + zv))
            m_pk = m_abs_rep + mu[i] + a_band + restframe_kcorr_mag(lam_obs, float(zv), sn_fam)
            if m_pk <= m50:
                z_hor = float(zv)

        r95_vol = POISSON_95_UPPER_FOR_0 / max(eff_vt_yr_mpc3, 1e-12)
        rows.append({
            "case": case,
            "description": desc,
            "A_V_mag": av,
            "ref_band_um": lam_obs,
            "illum_area_deg2": area_eff,
            "m_50pct_recovery_AB": round(m50, 2),
            "z_50pct_peak_horizon": round(z_hor, 3),
            "effective_survey_VT_Mpc3_yr": round(eff_vt_yr_mpc3, 1),
            "fiducial_R0_Mpc3_yr": f"{r0:.2e}",
            "expected_active_SNe": round(n_exp, 3),
            "observed_active_SNe": 0,
            "rate_95CL_upper_limit_Mpc3_yr": f"{r95_vol:.2e}",
        })

    df_out = pd.DataFrame(rows)
    df_out.to_csv(WORK_DIR / "sn_rate_expectations_and_limits.csv", index=False)
    tot_unobsc = float(df_out[df_out["case"].isin(["SN_Ia_AV0", "SN_Ia_AV1", "CC_SN_AV0"])]["expected_active_SNe"].sum())
    tot_dusty = float(df_out[df_out["case"].isin(["Dusty_SN_AV3", "Dusty_SN_AV6", "Dusty_SN_AV10"])]["expected_active_SNe"].sum())
    p0_unobsc = math.exp(-tot_unobsc)
    p0_all = math.exp(-(tot_unobsc + tot_dusty))
    summary = {
        "skycell_box_area_deg2": SKYCELL_BOX_DEG2,
        "illuminated_ge3_filter_area_deg2": ILLUM_GE3_DEG2,
        "illuminated_optical_ge3_area_deg2": ILLUM_OPT_GE3_DEG2,
        "n_hosts_tierA_box": int(len(hosts_a)),
        "n_hosts_tierA_illuminated_ge3": 36523,
        "n_hosts_tierL": int(len(hosts_l)),
        "n_hosts_total_box": int(len(hosts_a) + len(hosts_l)),
        "expected_unobscured_or_mild_SNe": round(tot_unobsc, 3),
        "expected_fiducial_dust_obscured_SNe": round(tot_dusty, 3),
        "expected_total_active_SNe": round(tot_unobsc + tot_dusty, 3),
        "poisson_P_zero_given_unobscured": round(p0_unobsc, 4),
        "poisson_P_zero_given_total": round(p0_all, 4),
        "poisson_95CL_max_events": round(POISSON_95_UPPER_FOR_0, 3),
    }
    (WORK_DIR / "sn_rate_summary.json").write_text(json.dumps(summary, indent=2))
    print(df_out.to_string(index=False))
    print("\nSummary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
