import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, re, numpy as np, pandas as pd
# Build latent_input.csv for 10_latent.py adaptation (RULES P3): one row per (cid, prism exposure)
# at the trace pixel of the line wavelength (peak if confirmed table given, else expected grism lam).
# usage: 07_latent_input.py <confirm_or_search.csv with cid + lam column> <lam_col> <out.csv>
T = pd.read_csv("work/muse_prism/confirmation18.csv") if len(sys.argv) < 2 else pd.read_csv(sys.argv[1])
lamcol = sys.argv[2] if len(sys.argv) > 2 else "lam_grism"
out = sys.argv[3] if len(sys.argv) > 3 else "work/muse_prism/latent_input.csv"
rows = []
for r in T.itertuples():
    cid = r.cid; lam0 = float(getattr(r, lamcol)) if np.isfinite(getattr(r, lamcol, np.nan)) else float(r.lam_grism)
    for f in sorted(glob.glob("work/muse_prism/spec/ext/PRISM/%s__*.npz" % cid)):
        z = np.load(f, allow_pickle=False)
        exp = f.split("__")[1][:-4]
        lam = z["lam"]; j = int(np.argmin(np.abs(lam - lam0)))
        x = float(z["x0"]) + float(z["a"]) + float(z["b"]) * float(z["t"][j]); y = float(z["y0"]) + float(z["t"][j])
        det = int(re.search(r"_wfi(\d\d)_", exp).group(1))
        rows.append(dict(cid=cid, exposure=exp, detector="WFI%02d" % det, x0=round(x, 1), y0=round(y, 1),
                         start=str(z["start"]), element="prism"))
R = pd.DataFrame(rows); R.to_csv(out, index=False)
print("latent input rows:", len(R)); print(R.groupby("cid").size().to_string() if len(R) else "none")
