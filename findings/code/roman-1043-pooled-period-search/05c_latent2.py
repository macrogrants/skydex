import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Latent check v2 (supersedes 05b: within-visit predecessors are the source itself).
For each finalist: (a) detections on >=10 dates over 77 d in both filters cannot be a
1-2-exposure latent (stated from finalists table). (b) Catalogue test: in the window
[0.01, 0.15] d BEFORE the source's first-ever detection, on the same detector and within
3 px of the pixel it occupies at first detection, any OTHER source (different sid) with
AB<17.5? Only F062/F158 cache predecessors are searchable; other-filter predecessors
are recorded NOT IN CACHE."""
import sys, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
W = "work/muse_1043deepvar"
fin = pd.read_csv(f"{W}/finalists_L1L4.csv"); cap = fin[fin.pixel_cap]
cl = pd.read_parquet(f"{W}/clusters.parquet")
rows = []
for r in cap.itertuples():
    sub = cl[cl.sid == r.sid].sort_values("mjd_mid")
    b = sub.iloc[0]; det = int(b.det)
    win = cl[(cl.det == det) & (cl.mjd_mid >= b.mjd_mid - 0.15) & (cl.mjd_mid <= b.mjd_mid - 0.01) & (cl.sid != r.sid)]
    near = win[(np.abs(win.x_psf - b.x_psf) <= 3) & (np.abs(win.y_psf - b.y_psf) <= 3)] if len(win) else win
    bright = near[near.psf_flux > 10 ** ((31.4 - 17.5) / 2.5)] if len(near) else near
    rows.append(dict(sid=int(r.sid), rank=int(r.rank), first_date=str(b.date), first_exp=str(b.exp), first_det=det,
                     first_filt=str(b.filt), x=float(b.x_psf), y=float(b.y_psf),
                     n_other_near3px_prevvisit=int(len(near)), n_other_bright=int(len(bright)),
                     brightest_prev_flux=(float(near.psf_flux.max()) if len(near) else 0.0),
                     n_dates_finalist=int(r.n_dates)))
out = pd.DataFrame(rows); out.to_csv(f"{W}/latent_check2.csv", index=False); print(out.to_string())
