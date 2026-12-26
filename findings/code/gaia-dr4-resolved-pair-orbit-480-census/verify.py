#!/usr/bin/env python3
"""Deterministic verification of the Gaia DR4 ResolvedPairOrbit mass-ratio audit."""
import os
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact, mannwhitneyu

HERE = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(next(os.path.join(HERE, n) for n in ("table_rpo_476_nonwd_audit.csv", "rpo_476_nonwd_master.csv") if os.path.exists(os.path.join(HERE, n))), dtype={"sid1": str, "sid2": str})
assert len(df) == 476, f"Expected 476 non-WD pairs, got {len(df)}"

# 1. Pure M_G mass-ratio anomaly vs Gaia DR4 Triple (NssMultipleOrbits or TripleMAO)
ct = pd.crosstab(df["is_q_anom"], df["has_triple_flag"])
or_val, p_fish = fisher_exact(ct)
n_anom = int(df["is_q_anom"].sum())
n_unflagged = int((df["is_q_anom"] & ~df["has_triple_flag"]).sum())
assert n_anom == 37, f"Expected 37 anomalies, got {n_anom}"
assert n_unflagged == 30, f"Expected 30 unflagged anomalies, got {n_unflagged}"
assert abs(or_val - 5.79215686) < 0.02, f"Unexpected OR: {or_val}"
assert abs(p_fish - 1.265e-3) < 5e-5, f"Unexpected Fisher p: {p_fish}"

# 2. Independent astrometric jitter ratio test (zero shared variables with q_dyn or M_G)
vj = df[(df["mass_ratio_error"] < 0.1) & (df["astrometric_jitter_primary"] > 0) & (df["astrometric_jitter_secondary"] > 0)].copy()
vj["jit_rat"] = vj["astrometric_jitter_secondary"] / vj["astrometric_jitter_primary"]
b_ov = vj[(vj["q_rel_mg"] > 1.25) & (vj["q_sig_mg"] >= 5)]
norm = vj[(vj["q_rel_mg"] >= 0.85) & (vj["q_rel_mg"] <= 1.15)]
a_ov = vj[(vj["q_rel_mg"] < 0.78) & (vj["q_sig_mg"] <= -5)]
p_bn = mannwhitneyu(b_ov["jit_rat"], norm["jit_rat"], alternative="greater").pvalue
p_ba = mannwhitneyu(b_ov["jit_rat"], a_ov["jit_rat"], alternative="greater").pvalue
assert len(b_ov) == 14 and len(a_ov) == 23
assert abs(b_ov["jit_rat"].median() - 2.554) < 0.01
assert p_bn < 0.01 and p_ba < 0.005

# 3. Verify 3 flagship PhotPipe-clean on-MS dark-companion candidates
for sid, q_exp, d_exp in [
    ("4890157064949852672", 1.4797, 35.6),
    ("5145993320283137536", 0.5656, 63.3),
    ("1049972826445574144", 1.3789, 63.1),
]:
    row = df[(df["sid1"] == sid) | (df["sid2"] == sid)].iloc[0]
    assert row["phot_g_mag_primary_origin"] == "PhotPipe"
    assert row["phot_g_mag_secondary_origin"] == "PhotPipe"
    assert abs(row["mass_ratio"] - q_exp) < 1e-3
    assert abs(row["d_pc"] - d_exp) < 0.2

print(f"PASS: N=476 non-WD pairs | {n_anom} >=5sig anomalies ({n_unflagged} unflagged) | "
      f"Triple OR={or_val:.2f} (p={p_fish:.3e}) | Jitter B/A med={b_ov['jit_rat'].median():.3f} vs norm {norm['jit_rat'].median():.3f} "
      f"(p_BN={p_bn:.3e}, p_BA={p_ba:.3e}) | 3 Tier-1 PhotPipe dark-companion candidates verified.")
