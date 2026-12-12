"""Lyman-alpha-break detection from stacked spectra (robust residual vs red median).
For each candidate and each z in [7.5, 10] (step 0.5), compute the residual of the
blue-of-break window against the red-of-break median, scored in sigma.
Outputs: work/spec/break.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
Z = np.arange(7.5, 10.01, 0.5)
def mad_sig(a):
    m = np.nanmedian(a); return 1.4826 * np.nanmedian(np.abs(a - m)) if np.isfinite(m) else np.nan
if __name__ == "__main__":
    C = pd.read_csv("./candidates.csv")
    rows = []
    for r in C.itertuples():
        f = "spec/stack/%s.npz" % r.cid
        if not os.path.exists(f): continue
        z = np.load(f, allow_pickle=False)
        lam = z["lam"]; flux = z["flux"]; sigma = z["sigma"]
        for zbrk in Z:
            brk = 0.1216 * (1 + zbrk) * 1000.0
            win = (lam >= brk - 80) & (lam <= brk - 5) & np.isfinite(flux)
            red = (lam >= brk + 100) & (lam <= 1900) & np.isfinite(flux)
            if win.sum() < 4 or red.sum() < 8: continue
            blue = flux[win]; rw = flux[red]
            cont_red = np.nanmedian(rw)
            if not (np.isfinite(cont_red) and cont_red > 0): continue
            blue = blue[blue > 0]   # only positive blue flux points
            if len(blue) < 4: continue
            ratio = np.nanmedian(blue) / cont_red
            sig_frac = (blue - np.nanmedian(rw)) / np.nanmedian(np.abs(blue - np.nanmedian(blue)))
            sn = (cont_red - np.nanmedian(blue)) / max(mad_sig(blue), 1e-30)
            sn_red = np.nanmedian(rw) / max(mad_sig(rw), 1e-30)
            rows.append(dict(cid=r.cid, z=zbrk, brk_nm=brk, ratio=ratio, sn_blue_deficit=sn, sigma_red=np.nanmedian(sigma[red]),
                             slope_proxy=cont_red, n_blue=len(blue), n_red=red.sum()))
    R = pd.DataFrame(rows)
    R.to_csv("spec/break.csv", index=False)
    if len(R):
        print("candidates with break detection (sn_blue_deficit >= 3):", (R.sn_blue_deficit >= 3.0).sum())
        print(R.groupby("cid").sn_blue_deficit.apply(lambda s: s.max()).sort_values().head(20).to_string())
