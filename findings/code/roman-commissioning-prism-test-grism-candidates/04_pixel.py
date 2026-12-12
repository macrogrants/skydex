import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, glob, numpy as np, pandas as pd
# Pixel check in 2-D prism cutouts (RULES P3/P5): knot offset from trace (px) and cmag at knot rows.
# usage: 04_pixel.py <table.csv cid,lam_peak_col> <lam_col> <out.csv>
T = pd.read_csv(sys.argv[1]); lamcol = sys.argv[2]
rows = []
for r in T.itertuples():
    cid = r.cid; lam0 = float(getattr(r, lamcol))
    files = sorted(glob.glob("work/muse_prism/spec/ext/PRISM/%s__*.npz" % cid))
    profs = []; cmags = []; offs = []
    for f in files:
        z = np.load(f, allow_pickle=False)
        if "cut" not in z.files: continue
        lam = z["lam"]; cut = z["cut"].astype(np.float64)
        sel = np.abs(lam - lam0) <= 20
        if sel.sum() < 2: continue
        profs.append(np.nanmedian(cut[sel], axis=0)); cmags.append(float(np.nanmin(z["cmag"][sel])))
    if not profs:
        rows.append(dict(cid=cid, lam_peak=lam0, n_ext=0, knot_offset_px=np.nan, cmag_knot=np.nan)); continue
    prof = np.nanmedian(np.array(profs), axis=0)
    sm = np.convolve(np.nan_to_num(prof), np.ones(3) / 3, mode="same")
    j = int(np.argmax(sm)); offs.append(j - 20)
    rows.append(dict(cid=cid, lam_peak=lam0, n_ext=len(profs), knot_offset_px=float(j - 20), cmag_knot=min(cmags), prof_peak=float(sm[j])))
R = pd.DataFrame(rows); R.to_csv(sys.argv[3], index=False); print(R.to_string(index=False))
