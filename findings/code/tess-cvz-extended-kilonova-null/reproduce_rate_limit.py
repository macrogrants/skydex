#!/usr/bin/env python3
"""Reproduce exact MWEG-weighted exposure and 95% CL kilonova rate limit from summary.json."""
import json
from pathlib import Path

d = json.loads((Path(__file__).parent / "summary.json").read_text(encoding="utf-8"))
print(f"Galaxies: {d['n_galaxies']} | Valid sectors: {d['n_sectors_ok']}/{d['n_sectors_attempted']}")
print(f"Total baseline: {d['total_gal_yr']:.2f} gal-yr ({d['total_mweg_yr']:.2f} MWEG-yr)")
print(f"AT 2017gfo-weighted effective exposure: {d['eff_at2017gfo_gal_yr']:.2f} gal-yr ({d['eff_at2017gfo_mweg_yr']:.2f} MWEG-yr)")
r_mweg = 3.00 / d["eff_at2017gfo_mweg_yr"]
print(f"95% CL rate limit (N=0): < {r_mweg:.3f} MWEG^-1 yr^-1 (< {r_mweg * 1.16e7:,.0f} Gpc^-3 yr^-1)")
print(f"Positive control SN 2018fhw: T={d['positive_control_sn2018fhw']['peak_T_mag']}, SNR=+{d['positive_control_sn2018fhw']['peak_4hr_snr']}s, monopole={d['positive_control_sn2018fhw']['monopole_ratio']}x")
print(f"Artifact funnel: {d['triggers_total']} raw -> {d['triggers_total']-d['killed_multi_galaxy_coincidence']} unique -> {d['killed_strap_glint']+d['killed_pointing_dipole']} final -> {d['vetted_kilonova_survivors']} vetted")
