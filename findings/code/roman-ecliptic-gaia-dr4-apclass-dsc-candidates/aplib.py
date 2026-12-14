import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib
OUT = pathlib.Path("work/muse_gaiadr4eclipticapclass")
XP = pathlib.Path("work/muse_gaiadr4eclipticxp")
ECL = pathlib.Path("work/muse_gaiadr4ecliptic")

def pick(df, names, default=None):
    for n in names:
        if n in df.columns:
            return df[n]
    return pd.Series(default, index=df.index) if default is not None else None

def stratum(nn):
    nn = np.asarray(nn, float)
    return np.where(nn < 3, "nn2-3", np.where(nn < 5, "nn3-5", "nn5+"))

def group(field):
    f = np.asarray(field, dtype=str)
    return np.where(np.char.startswith(f, "s1020"), "1020",
           np.where(f == "1083_orion", "1083_orion", "1083_303"))

def tiers(df):
    # frozen bulgeapclass tier definitions on ps/pg/pq columns
    ps = pd.to_numeric(df["ps"], errors="coerce").values
    pg = pd.to_numeric(df["pg"], errors="coerce").values
    pq = pd.to_numeric(df["pq"], errors="coerce").values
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
    ap.columns = [c.lower() for c in ap.columns]
    for c in ("ps", "pg", "pq"):
        ap[c] = pd.to_numeric(ap[c], errors="coerce")
    return ap.drop_duplicates("source_id")

def sph(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]

def epoch_year(mjd):
    # decimal year of an MJD (scalar), astropy if present else linear approx
    try:
        from astropy.time import Time
        return float(Time(float(mjd), format="mjd").decimalyear)
    except Exception:
        return 2017.5 + (float(mjd) - 57142.5) / 365.25
