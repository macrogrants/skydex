import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib
OUT = pathlib.Path("work/muse_bulgeapclass")
XP = pathlib.Path("work/muse_bulgegaia4xp")
FIELD_RA = np.array([266.61, 267.55, 267.79, 268.03, 268.27, 268.50])
FIELD_DEC = np.array([-29.20, -30.13, -29.77, -29.42, -29.07, -28.72])
def subfield(ra, dec):
    ra = np.asarray(ra, float); dec = np.asarray(dec, float)
    d = np.hypot((ra[:, None] - FIELD_RA[None]) * np.cos(np.radians(FIELD_DEC[None])),
                 dec[:, None] - FIELD_DEC[None])
    return d.argmin(1).astype(int)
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
def load_apclass():
    ap = pd.read_csv(XP / "apclass_matched.csv", dtype={"source_id": str})
    ap = ap.rename(columns={"classprob_dsc_combmod_star": "ps",
                            "classprob_dsc_combmod_galaxy": "pg",
                            "classprob_dsc_combmod_quasar": "pq"})
    return ap.drop_duplicates("source_id")
