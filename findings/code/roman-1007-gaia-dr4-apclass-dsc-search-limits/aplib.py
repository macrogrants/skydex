import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib
OUT = pathlib.Path("work/muse_gaiadr41007apclass")
SIB = pathlib.Path("work/muse_gaiadr41007xp")
def stratum(nn):
    nn = np.asarray(nn, float)
    return np.where(nn < 3, "nn2-3", np.where(nn < 5, "nn3-5", "nn5+"))
def tiers(df):
    ps = df["ps"].values; pg = df["pg"].values; pq = df["pq"].values
    has = np.isfinite(pq) & np.isfinite(pg)
    t = np.full(len(df), "NO_APCLASS", dtype=object)
    t[has] = "OTHER"
    t[has & (pq >= 0.5) & (pq < 0.9) & (pg < 0.9)] = "MID-QSO"
    t[has & (pg >= 0.5) & (pg < 0.9) & (pq < 0.9)] = "MID-GALAXY"
    t[has & (pq >= 0.9) & (pg <= 0.1)] = "HIGH-QSO"
    t[has & (pg >= 0.9) & (pq <= 0.1)] = "HIGH-GALAXY"
    t[has & (pq >= 0.9) & (pg >= 0.9)] = "AMBIG-DOUBLE"
    return t
def tier_counts(q):
    q1 = q[q.sep_lt1] if "sep_lt1" in q else q
    return dict(unique_matched=len(q), unique_sep_lt1=len(q1),
                apclass_present=int(q.pq.notna().sum()), apclass_present_sep_lt1=int(q1.pq.notna().sum()),
                HIGH_QSO=int((q1.tier == "HIGH-QSO").sum()), HIGH_GALAXY=int((q1.tier == "HIGH-GALAXY").sum()),
                MID_QSO=int((q1.tier == "MID-QSO").sum()), MID_GALAXY=int((q1.tier == "MID-GALAXY").sum()),
                HIGH_STAR=int((q1.ps >= 0.9).sum()), AMBIG_DOUBLE=int((q1.tier == "AMBIG-DOUBLE").sum()),
                HIGH_QSO_all=int((q.tier == "HIGH-QSO").sum()), HIGH_GALAXY_all=int((q.tier == "HIGH-GALAXY").sum()))
def sph(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
