#!/usr/bin/env python3
"""Deterministic verification of F000153 (Gaia DR4 NearestStarsDynamics 359-star audit)."""
import os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(next(os.path.join(HERE, n) for n in ("table_nsd_359_audit.csv", "nsd_359_audit_master.csv") if os.path.exists(os.path.join(HERE, n))), dtype={"source_id": str})
assert len(df) == 359, f"Expected 359 stars, got {len(df)}"

sing = df[df["multiplicity"] == 1]
assert len(sing) == 201

# 1. Precise single-star astrometric vs spectroscopic RV validation
s_val = sing[sing["rv_spect"].notna() & (sing["rv_spect"].abs() < 300) & sing["rv_astrom"].notna() & (sing["rv_astrom_error"] > 0)]
s_prec = s_val[s_val["rv_astrom_error"] < 20]
rho, pval = spearmanr(s_prec["rv_true_spec"], s_prec["rv_astrom"])
assert len(s_prec) == 78 and abs(rho - 0.8445) < 0.002 and pval < 1e-20
assert abs(s_prec["rv_diff"].median() - 0.25) < 0.05
assert int((s_val["rv_z"].abs() > 3).sum()) == 14

# 2. Trap 1: L 788-34 corrupted DACE RV (-1485.68 km/s) -> 43.56 sigma fake acceleration
l788 = df[df["common_name"] == "L 788-34"].iloc[0]
assert abs(l788["rv_spect"] - (-1485.6844)) < 0.01
assert abs(l788["accel_tan_snr"] - 43.564) < 0.05
assert l788["vec_sum_tan"] < 0.02 and l788["accel_tan"] / l788["vec_sum_tan"] > 22.0

# 3. Trap 2: 6 single stars with rv_spect=NaN & accel_tan_snr >= 3 (5 WDs + UPM J0815-2344)
nan_hi = sing[sing["rv_spect"].isna() & (sing["accel_tan_snr"] >= 3.0)]
assert len(nan_hi) == 6
upm = nan_hi[nan_hi["common_name"] == "UPM J0815-2344"].iloc[0]
assert upm["rv_astrom"] > 1000.0

# 4. Trap 3: EV Lac negative error sentinel (-0.001)
evlac = df[df["common_name"] == "EV Lac"].iloc[0]
assert evlac["rv_astrom_error"] < 0

print(f"PASS: N=359 stars (201 single) | Precise RV rho={rho:.4f} (p={pval:.2e}, N=78, med=+0.25 km/s) | "
      f"Trap 1 L 788-34 (43.6sig -> vec_sum={l788['vec_sum_tan']:.4f} mas/yr^2) | "
      f"Trap 2 6 NaN-RV stars (5 WDs + UPM J0815) | Trap 3 EV Lac negative error sentinel verified.")
