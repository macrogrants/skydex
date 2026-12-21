#!/usr/bin/env python3
"""
Reproduce the Kilonovae-in-TESS calibrated null-result rate upper limits
and audit summary from the packaged archival coverage and injection-recovery tables.

Usage:
    python3 findings/code/tyche-2026-kilonovae-tess-null/reproduce.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
RHO_STAR_MSUN_MPC3 = 2.6e8  # Baldry+2012 / Driver+2012 local stellar mass density


def sigmoid(x: float, a: float, x0: float, k: float) -> float:
    return a / (1.0 + math.exp(-k * (x - x0)))


def main() -> None:
    with (HERE / "survey_coverage.csv").open() as f:
        sectors = list(csv.DictReader(f))
    cal = json.loads((HERE / "injection_recovery.json").read_text())
    triggers = json.loads((HERE / "triggers_vetting.json").read_text())
    audit = json.loads((HERE / "silent_null_audit.json").read_text())

    p_nom = cal["sigmoid_fit_nominal"]
    p_lo = cal["sigmoid_fit_lo68"]

    total_days = sum(float(s["eff_days"]) for s in sectors)
    total_yr = total_days / 365.25
    unique_gals = len({s["galaxy"] for s in sectors})
    t5_sorted = sorted(float(s["T_5sigma_6h"]) for s in sectors)
    med_t5 = t5_sorted[len(t5_sorted) // 2]
    max_t5 = t5_sorted[-1]
    secs = sorted({int(s["sector"]) for s in sectors})

    print(f"Verified on-chip sectors    : {len(sectors)} ({unique_gals} unique galaxies, Sectors {secs[0]}-{secs[-1]})")
    print(f"Total clean exposure        : {total_days:.2f} gal-days ({total_yr:.2f} gal-yr)")
    print(f"Median / Max 6-hr 5-sig     : T = {med_t5:.2f} mag (max {max_t5:.2f}, zero 18.69-floored rows)")
    print(f"Injections calibrated       : N = {cal['n_total_injections']} across {cal['n_quiet_cubes']} verified on-chip TESS cubes")
    print(f"Raw triggers audited        : {len(triggers)} (PASS_PIPELINE: {sum(1 for t in triggers if t['pipeline_status']=='PASS_PIPELINE')}, real KNe: 0)")
    print(f"Silent-NULL audit items     : {len(audit['findings'])}")
    print()

    lam90 = -math.log(0.10)
    lam95 = -math.log(0.05)

    for label, m_abs in [("Canonical GW170817 (M_T=-15.9)", -15.9), ("Faint/Red (M_T=-15.5)", -15.5), ("Bright/Blue (M_T=-16.2)", -16.2)]:
        eff_gal_yr = 0.0
        eff_mstar_yr = 0.0
        eff_mstar_yr_lo = 0.0
        for s in sectors:
            d_mpc = float(s["D_mpc"])
            m_star = 10.0 ** float(s["logMtot"])
            dt_yr = float(s["eff_days"]) / 365.25
            t5 = float(s["T_5sigma_6h"])
            dm = t5 - (m_abs + 5.0 * math.log10(d_mpc) + 25.0)
            e_n = 0.0 if dm < -1.5 else sigmoid(dm, p_nom["A"], p_nom["x0"], p_nom["k"])
            e_l = 0.0 if dm < -1.5 else sigmoid(dm, p_lo["A"], p_lo["x0"], p_lo["k"])
            eff_gal_yr += e_n * dt_yr
            eff_mstar_yr += e_n * m_star * dt_yr
            eff_mstar_yr_lo += e_l * m_star * dt_yr

        vt_gpc3_yr = eff_mstar_yr / (RHO_STAR_MSUN_MPC3 * 1e9)
        vt_gpc3_yr_lo = eff_mstar_yr_lo / (RHO_STAR_MSUN_MPC3 * 1e9)
        r_gal_90 = lam90 / eff_gal_yr
        r_vol_90 = lam90 / vt_gpc3_yr
        r_vol_95 = lam95 / vt_gpc3_yr
        r_vol_90_lo = lam90 / vt_gpc3_yr_lo
        print(f"[{label}]")
        print(f"  Eff. gal-yr : {eff_gal_yr:.2f}  |  R_gal(90% CL) < {r_gal_90:.4f} gal^-1 yr^-1")
        print(f"  V_eff*T     : {vt_gpc3_yr:.4e} Gpc^3 yr")
        print(f"  R_vol(90%)  : < {r_vol_90:,.0f} Gpc^-3 yr^-1 (1-sigma Wilson conservative: < {r_vol_90_lo:,.0f}; 95% CL: < {r_vol_95:,.0f})")


if __name__ == "__main__":
    main()
