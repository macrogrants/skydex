#!/usr/bin/env python3
"""Reproduce all zero-trailing 7-to-8-band classifications, shuffled null controls,
and summary statistics from the bundled Roman commissioning tables."""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import pathlib
import sys
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from taxonomy_lib import FILTS_8, classify_spectrum

def main():
    df = pd.read_csv(HERE / "zero_trailing_asteroids_16.csv")
    print(f"Loaded {len(df)} zero-trailing (trail <= 0.22 arcsec) Roman asteroids.")
    n_t1, n_t2 = 0, 0
    for row in df.to_dict(orient="records"):
        R = {f: row[f"R_{f}"] for f in FILTS_8 if pd.notna(row.get(f"R_{f}"))}
        Re = {f: row[f"Re_{f}"] for f in FILTS_8 if pd.notna(row.get(f"Re_{f}"))}
        pv = row["p_V"] if pd.notna(row.get("p_V")) else None
        cl = classify_spectrum(R, Re, p_V=pv)
        assert cl["m_tier"] == row["m_tier"], f"Mismatch for {row['name']}: {cl['m_tier']} vs {row['m_tier']}"
        if cl["m_tier"] == "TIER1_ALBEDO_CONFIRMED":
            n_t1 += 1
        elif cl["m_tier"] == "TIER2_SPEC_NO_PV":
            n_t2 += 1
    print(f"Verified pre-registered RULES.md classifications: Tier-1 M={n_t1}, Tier-2 Xk/M={n_t2}")

    rng = np.random.default_rng(20261213)
    s1, s2 = [], []
    for _ in range(200):
        c1, c2 = 0, 0
        for row in df.to_dict(orient="records"):
            avail = [f for f in FILTS_8 if pd.notna(row.get(f"R_{f}"))]
            vals = [row[f"R_{f}"] for f in avail]
            errs = [row[f"Re_{f}"] for f in avail]
            perm = rng.permutation(len(avail))
            Rs = {avail[k]: vals[perm[k]] for k in range(len(avail))}
            Res = {avail[k]: errs[perm[k]] for k in range(len(avail))}
            if "f062" in Rs and Rs["f062"] > 0:
                n0 = Rs["f062"]
                Rs = {k: v / n0 for k, v in Rs.items()}
                Res = {k: v / n0 for k, v in Res.items()}
            pv = row["p_V"] if pd.notna(row.get("p_V")) else None
            cls = classify_spectrum(Rs, Res, p_V=pv)
            if cls["m_tier"] == "TIER1_ALBEDO_CONFIRMED": c1 += 1
            elif cls["m_tier"] == "TIER2_SPEC_NO_PV": c2 += 1
        s1.append(c1); s2.append(c2)
    print(f"200 wavelength-shuffled permutations: Tier-1={np.mean(s1):.3f}+/-{np.std(s1):.3f}, Tier-2={np.mean(s2):.3f}+/-{np.std(s2):.3f}")

if __name__ == "__main__":
    main()
