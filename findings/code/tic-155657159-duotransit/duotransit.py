
"""Pair one-off transit-like dips on the same star in two sectors (duotransit candidates)."""
import numpy as np, pandas as pd

def pair(a1, a2, s1, s2, snr_min=7.0, rep_max=0.6, depth_ratio_max=1.6):
    k = ["tic","tc","width","depth","snr","rep_snr","skew","dchi2","dist_dump","cam","ccd","tmag","teff","rad"]
    x = a1[a1["error"].isna()][k].merge(a2[a2["error"].isna()][k], on="tic", suffixes=(f"_{s1}", f"_{s2}"))
    ok = ((x[f"snr_{s1}"] >= snr_min) & (x[f"snr_{s2}"] >= snr_min) &
          (x[f"rep_snr_{s1}"] < rep_max) & (x[f"rep_snr_{s2}"] < rep_max) &
          (x[f"depth_{s1}"] < 0.05) & (x[f"depth_{s2}"] < 0.05) &
          (x[f"width_{s1}"] <= 0.75) & (x[f"width_{s2}"] <= 0.75) &
          (x[f"dist_dump_{s1}"] > 0.3) & (x[f"dist_dump_{s2}"] > 0.3))
    x = x[ok].copy()
    r = x[f"depth_{s1}"]/x[f"depth_{s2}"]
    x = x[(r < depth_ratio_max) & (r > 1/depth_ratio_max)]
    wr = x[f"width_{s1}"]/x[f"width_{s2}"]
    x = x[(wr <= 2.5) & (wr >= 1/2.5)].copy()
    x["dT"] = x[f"tc_{s2}"] - x[f"tc_{s1}"]
    return x

def chance_pairs(a1, a2, s1, s2, n_shuffle=20, **kw):
    """How many pairs appear when one sector's results are shuffled between stars (same TIC overlap)."""
    rng = np.random.default_rng(0); counts = []
    b = a2.copy()
    cols = [c for c in b.columns if c not in ("tic","ra","dec")]
    for _ in range(n_shuffle):
        perm = rng.permutation(len(b)); bb = b.copy(); bb[cols] = b[cols].values[perm]
        counts.append(len(pair(a1, bb, s1, s2, **kw)))
    return np.array(counts)
