"""Latent-image (persistence) predecessor test (AGENTS_COMMON.md, 2026-12-12 04:30 UTC) for every Roman exposure used in the
draft entry: for each (target, exposure) row of the given 22_phot.py outputs, look at the same detector pixel in the one or two
exposures taken just before on that detector (sheetlib.latent_check: saturated pixels or a peak more than 1500 DN/s above the
median there = flagged).  Usage: 34_latent_all.py <out.csv> <phot.csv>:<id1,id2,...> [...]"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
import sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romancut as rc, sheetlib as sl

rows = []
for arg in sys.argv[2:]:
    f, ids = arg.split(":"); P = pd.read_csv(f)
    for t in P[P.id.isin(ids.split(","))].dropna(subset=["ab"]).itertuples():
        w, _m = rc.wcs(int(t.prog), t.exp, int(t.det), t.filt)
        ra, dec = rc.pix2sky(w, t.xdet, t.ydet)
        for r in sl.latent_check(int(t.prog), t.exp, int(t.det), t.filt, float(ra), float(dec)):
            rows.append(dict(id=t.id, exp=t.exp, det=int(t.det), filt=t.filt, **r))
        print(t.id, t.exp, "done", flush=True)
R = pd.DataFrame(rows); R.to_csv(sys.argv[1], index=False)
print(R.to_string(index=False))
print("flagged predecessors:", int((R.flagged == True).sum()), "of", len(R), "; unreadable:", int(R.flagged.isna().sum()))
