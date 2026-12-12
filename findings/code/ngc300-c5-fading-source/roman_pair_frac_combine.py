import json, glob, numpy as np
from scipy.stats import beta
import os
KS = [k for k in range(8) if os.path.exists(f"roman_pair_frac_f062_k{k}.json")]; print("frames used (0-based):", KS)
R = [json.load(open(f"roman_pair_frac_f062_k{k}.json")) for k in KS]
pred = np.array([r["pred"] for r in R])
def comb(F, E): F, E = np.array(F), np.array(E); return np.nansum(F/E**2, 0)/np.nansum(1/E**2, 0)
# express everything as fraction of per-frame prediction, then combine with weights from errors scaled likewise
tf = np.array([r["target"][0]/r["pred"] for r in R]); te = np.array([r["target"][1]/r["pred"] for r in R]); t0 = comb(tf, te)
print(f"same-group frac per frame: {[round(r['same_group_frac'],3) for r in R]}")
print(f"c5 measured, as fraction of unchanged prediction (combined): {t0:.4f}")
for fr in R[0]["grid"]:
    a = np.array([r["grid"][fr] for r in R])  # frames x ctrl x 2
    c = comb(a[:, :, 0]/pred[:, None], a[:, :, 1]/pred[:, None]); c = c[np.isfinite(c)]; n = len(c); k = int((c <= t0).sum())
    ub = beta.ppf(0.95, k+1, n-k) if k < n else 1.0
    print(f"inj frac {float(fr):.2f}: rec median {np.median(c):+.4f} [16-84 {np.percentile(c,16):+.4f},{np.percentile(c,84):+.4f}]  k(rec<=c5)={k}/{n}  rank (k+1)/(n+1)={(k+1)/(n+1):.4f}  95% upper on frac {ub:.4f}  -> drop >= {-2.5*np.log10(float(fr)) if float(fr)>0 else float('nan'):.2f} mag")
