import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "work/muse_gaiadr4kepapclass")
RAW = os.path.join(WORK, "raw")
os.makedirs(RAW, exist_ok=True)
os.makedirs(WORK, exist_ok=True)

def stamp():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def sep_as(ra1, dec1, ra2, dec2):
    import numpy as np
    return np.hypot((np.asarray(ra1, float) - np.asarray(ra2, float)) * 3600 *
                    np.cos(np.radians((np.asarray(dec1, float) + np.asarray(dec2, float)) / 2)),
                    (np.asarray(dec1, float) - np.asarray(dec2, float)) * 3600)
