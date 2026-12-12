#!/usr/bin/env python
"""Step 18: what the Einstein-time range of the short-event search means for a source in M13 (order-of-magnitude, INFERRED, not measured).

Assumptions, all stated in the output:
  source distance 7.1 kpc (Harris catalogue value quoted by Deras et al. 2019); l = 59.0, b = +40.9 deg
  case F  foreground lens half-way to the cluster, transverse speed 200 km/s (halo-like; M13 itself moves at about 140 km/s across the sky)
  case C  lens inside the cluster 3 pc in front of the source, relative transverse speed 10 km/s (about sqrt(2) x 7 km/s dispersion)
  point-lens point-source events; the finite-source ratio rho = (source radius projected on the lens plane) / (Einstein radius) is given for
  source radii of 0.5 and 1.0 solar radii -- where rho > 1 the point-source efficiency of the search does not apply.
  reference optical depths: an isothermal halo (0.0079 Msun/pc3 locally, core 5 kpc, R0 8.5 kpc) made ENTIRELY of the lenses, and a stellar disc
  (0.04 Msun/pc3 locally, scale height 300 pc, scale length 3 kpc).
For each Einstein-time bin: lens mass in the two cases, rho, the optical depth that 3.0 expected events correspond to (tau = (pi/2) x rate x tE),
and the number of events the all-lens halo would have produced in the search (N = (2/pi) tau E / tE, E = efficiency-weighted star-hours).
Input: the last table of work/m13/results/efficiency.txt.  Output: work/m13/results/lens_scale.csv, lens_scale.txt"""
import os, re, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import WORK
RES = os.path.join(WORK, "results")
G = 6.674e-11; c = 2.998e8; MS = 1.989e30; PC = 3.0857e16; RS = 6.957e8; ME = 5.972e24; MJ = 1.898e27; MMOON = 7.342e22
DS = 7100.0; L, B = np.radians(59.0), np.radians(40.9)
txt = open(os.path.join(RES, "efficiency.txt")).read().split("Efficiency-weighted star-hours")[1].split("\n\n")[0].splitlines()[2:]
rows = []
for l in txt:
    p = l.split()
    if len(p) >= 8 and re.match(r"^[\d.]+-[\d.]+$", p[1]): rows.append((p[1], float(p[2]), float(p[4]), float(p[6]), float(p[7])))
T = pd.DataFrame(rows, columns=["tE_h", "eff_date0", "eff_date1", "eff_star_hours", "rate_per_star_per_yr_95"])
lo = T.tE_h.str.split("-").str[0].astype(float); hi = T.tE_h.str.split("-").str[1].astype(float); T["tE_mid_h"] = np.sqrt(lo * hi)
def mass(tE_h, v_kms, DL_pc, DLS_pc):
    rE = v_kms * 1e3 * tE_h * 3600.0; return rE, rE ** 2 * c ** 2 / (4 * G * (DL_pc * DLS_pc / (DL_pc + DLS_pc)) * PC) / MS
for tag, v, DL, DLS in (("F", 200.0, DS / 2, DS / 2), ("C", 10.0, DS - 3.0, 3.0)):
    rE, m = mass(T.tE_mid_h.values, v, DL, DLS)
    T[f"{tag}_mass_Msun"] = m; T[f"{tag}_mass_Mearth"] = m * MS / ME; T[f"{tag}_rE_km"] = rE / 1e3
    for R in (0.5, 1.0): T[f"{tag}_rho_R{R}"] = R * RS * (DL / DS) / rE
    T[f"{tag}_source_crossing_h_R0.5"] = 2 * 0.5 * RS * (DL / DS) / (v * 1e3) / 3600.0
T["tau_95"] = (np.pi / 2) * T.rate_per_star_per_yr_95 * T.tE_mid_h / 8766.0
# reference optical depths along the sight line
x = np.linspace(0, DS, 20001)[1:-1]; R0 = 8500.0
X = R0 - x * np.cos(B) * np.cos(L); Y = x * np.cos(B) * np.sin(L); Z = x * np.sin(B); Rg = np.hypot(X, Y)
halo = 0.0079 * (5000.0 ** 2 + R0 ** 2) / (5000.0 ** 2 + Rg ** 2 + Z ** 2); disc = 0.04 * np.exp(-(Rg - R0) / 3000.0 - np.abs(Z) / 300.0)
k = 4 * np.pi * G * MS / c ** 2 / PC                         # per (Msun/pc3 * pc2)
w = x * (DS - x) / DS; dx = x[1] - x[0]
tau_h = float(k * (halo * w).sum() * dx); tau_d = float(k * (disc * w).sum() * dx)
T["tau_95_over_all_lens_halo"] = T.tau_95 / tau_h
T["N_expected_all_lens_halo"] = (2 / np.pi) * tau_h * T.eff_star_hours / T.tE_mid_h
T.to_csv(os.path.join(RES, "lens_scale.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: f"{v:.3g}")
out = [__doc__.split("Input:")[0], f"reference optical depth to M13: halo made entirely of lenses {tau_h:.2e}; stellar disc {tau_d:.2e}", "",
       "Einstein time, efficiency-weighted exposure, 95 percent rate limit and the optical depth it corresponds to:",
       T[["tE_h", "tE_mid_h", "eff_star_hours", "rate_per_star_per_yr_95", "tau_95", "tau_95_over_all_lens_halo", "N_expected_all_lens_halo"]].to_string(index=False), "",
       "Case F (foreground lens half-way, 200 km/s):", T[["tE_h", "F_mass_Msun", "F_mass_Mearth", "F_rE_km", "F_rho_R0.5", "F_rho_R1.0", "F_source_crossing_h_R0.5"]].to_string(index=False), "",
       "Case C (lens in the cluster 3 pc in front, 10 km/s):", T[["tE_h", "C_mass_Msun", "C_mass_Mearth", "C_rE_km", "C_rho_R0.5", "C_rho_R1.0", "C_source_crossing_h_R0.5"]].to_string(index=False), "",
       f"for scale: Moon {MMOON / MS:.2e} Msun, Earth {ME / MS:.2e} Msun, Jupiter {MJ / MS:.2e} Msun"]
open(os.path.join(RES, "lens_scale.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out[1:]))
