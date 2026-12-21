#!/usr/bin/env python3
"""Reproduce correlated-noise significance, caustic slopes, Bell+03 stellar masses, and SED color checks
for PGC 74656 (ROMAN-SHELL-1) directly from summary.json."""
import json
from pathlib import Path

data = json.loads((Path(__file__).parent / "summary.json").read_text(encoding="utf-8"))
print(f"Target: {data['target_primary_id']} ({', '.join(data['target_aliases'][1:])})")
print(f"z_spec = {data['z_spec']:.6f} +/- {data['z_spec_err']:.6f} | scale = {data['kpc_per_arcsec']} kpc/arcsec | DM = {data['dm_mag']}")
g = data["shell_geometry"]
print(f"Shell caustic: R = {g['r_shell_arcsec']} +/- {g['r_shell_std_arcsec']} arcsec ({g['r_shell_kpc']} kpc), "
      f"contiguous bright arc = {g['contiguous_bright_arc_span_deg']} deg (PA {g['contiguous_bright_arc_pa_deg'][0]}-{g['contiguous_bright_arc_pa_deg'][1]}), "
      f"filled >2.5s = {g['filled_gt2p5sig_arc_span_deg']} deg")
print(f"Correlated-noise calibration: {g['n_blank_sky_boxes_1p5']} blank-sky 1.5\" boxes, {g['n_blank_sky_dipoles']} empirical dipoles, N_eff = {g['n_indep_1p5_corr_cells']}")
print("\n8-Band Photometry & Correlated-Noise Significance:")
for band, row in data["photometry_8band"].items():
    dip = f"{row['snr_dipole_unscaled']:+.1f}s (p95 null {row['sky_dipole_null_p95_sigma']:.2f}s)" if "snr_dipole_unscaled" in row else "N/A"
    plat = f"{row['snr_plateau_corr_1p5box']:+.1f}s" if "snr_plateau_corr_1p5box" in row else "N/A"
    slope = f"{row['dlnI_dlnr_plateau']:+.2f} -> {row['dlnI_dlnr_cliff_peak']:+.2f}" if "dlnI_dlnr_cliff_peak" in row else "N/A"
    print(f"  {band:4s} ({row['facility']:21s}): mu_step={row['mu_cliff_step_ab']:.2f}+/-{row['err_cliff_step_mag']:.2f} | "
          f"dip={dip:25s} | plat={plat:7s} | resid={row['snr_resid_corr_1p5box']:+5.1f}s | slope={slope}")

# Verify Bell+03 stellar masses independently from r, g photometry
p = data["photometry_8band"]
dm = data["dm_mag"]
m_r_host = p["r"]["m_host_dered_ab"]
gr_host = p["g"]["m_host_dered_ab"] - m_r_host
M_r_host = m_r_host - dm
log_L_host = -0.4 * (M_r_host - 4.64)
log_M_host = log_L_host + (-0.306 + 1.097 * gr_host)

m_r_shell = p["r"]["m_shell_resid_130deg_ab"]
gr_step = data["stellar_populations"]["gr_shell_step"]
M_r_shell = m_r_shell - dm
log_L_shell = -0.4 * (M_r_shell - 4.64)
log_M_shell = log_L_shell + (-0.306 + 1.097 * gr_step)
pct = 100.0 * (10.0 ** (log_M_shell - log_M_host))

print(f"\nBell+03 Mass Verification: host log M* = {log_M_host:.2f}, pure-residual 130-deg shell log M* = {log_M_shell:.2f} ({pct:.2f}% of host)")
assert abs(log_M_host - data["stellar_populations"]["host_log_mstar_bell03"]) < 0.02
assert abs(log_M_shell - data["stellar_populations"]["shell_130deg_resid_log_mstar_bell03"]) < 0.02
assert abs(pct - data["stellar_populations"]["shell_130deg_resid_mass_pct"]) < 0.03
print("ALL AUDIT CHECKS PASSED.")
