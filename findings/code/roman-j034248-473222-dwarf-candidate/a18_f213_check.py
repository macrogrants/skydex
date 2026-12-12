"""Is the low F213 flux of N1433_r_0392 a property of the object or of the F213 images?  Compare F213 / F184 and F158 / F184
flux ratios of ordinary compact sources in the same cutouts (1 arcsec radius apertures, local annulus sky) with the ratio
of the candidate.  usage: a18_f213_check.py    output: work/dwarfgal/N1433/detail/N1433_r_0392_f213_check.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import glob, numpy as np, pandas as pd
from scipy import ndimage as ndi
D = "work/dwarfgal/N1433/detail"; CID = "N1433_r_0392"; L = []; J = {}
def load(f, ep): return np.load(glob.glob("%s/%s_cut_%s_%s*.npy" % (D, CID, f, ep))[0])
def ap(a, y, x, r=18, r1=30, r2=45):
    yy, xx = np.ogrid[:a.shape[0], :a.shape[1]]; d = np.hypot(yy - y, xx - x); return np.nansum(a[d < r]) - np.nanmedian(a[(d > r1) & (d < r2)]) * (d < r).sum()
P = pd.read_csv("%s/%s_phot.csv" % (D, CID), dtype={"visit": str})
for ep in ("03032", "05033"):
    a = {f: load(f, ep) for f in ("f158", "f184", "f213")}; n = min(x.shape[0] for x in a.values()); a = {k: v[:n, :n] for k, v in a.items()}
    s = ndi.gaussian_filter(np.nan_to_num(a["f158"]), 3); s = s - np.median(s); sig = 1.4826 * np.median(np.abs(s)); lab, nl = ndi.label(s > 25 * sig); pk = ndi.maximum_position(s, lab, range(1, nl + 1))
    rows = []
    for y, x in pk:
        if min(y, x) < 60 or max(y, x) > n - 60 or np.hypot(y - n / 2, x - n / 2) < 2.5 * 4.27 / 0.055: continue
        f = {k: ap(v, y, x) for k, v in a.items()}
        if f["f184"] > 0 and f["f158"] > 0: rows.append((f["f213"] / f["f184"], f["f158"] / f["f184"]))
    r = np.array(rows); p = P[P.visit.str.startswith(ep)].set_index("filt").flux_uJy_2re
    L.append("epoch %s: %d compact sources in the cutout; F213/F184 median %.2f (16-84%%: %.2f to %.2f); F158/F184 median %.2f; candidate F213/F184 = %.2f, F158/F184 = %.2f" % (ep, len(r), np.median(r[:, 0]), *np.percentile(r[:, 0], [16, 84]), np.median(r[:, 1]), p["f213"] / p["f184"], p["f158"] / p["f184"]))
    J[ep] = dict(n=len(r), comp_213_184=float(np.median(r[:, 0])), comp_158_184=float(np.median(r[:, 1])), cand_213_184=float(p["f213"] / p["f184"]), cand_158_184=float(p["f158"] / p["f184"]))
import json; json.dump(J, open("%s/%s_f213_check.json" % (D, CID), "w"), indent=1)
open("%s/%s_f213_check.txt" % (D, CID), "w").write("\n".join(L) + "\n"); print("\n".join(L))
