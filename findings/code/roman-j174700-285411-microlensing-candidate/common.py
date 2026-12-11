"""Shared definitions for the program-1054 bulge time-series search.
Run everything from the project root with .venv/bin/python."""
import os, sys, numpy as np, pandas as pd
ROOT = "the project root"
sys.path.insert(0, os.path.join(ROOT, "code"))
WORK = os.path.join(ROOT, "work/bulge")
CAT = os.path.join(WORK, "cat")          # compact per-exposure catalogs
LC = os.path.join(WORK, "lc")            # light-curve matrices per field/night/detector
TMP = os.path.join(WORK, "tmp")
for d in (WORK, CAT, LC, TMP):
    os.makedirs(d, exist_ok=True)
DETS = ["wfi%02d" % i for i in range(1, 19)]
# field centres (wfi01 reference positions on night 2), index 0..5
FIELD_RA = np.array([266.61, 267.55, 267.79, 268.03, 268.27, 268.50])
FIELD_DEC = np.array([-29.20, -30.13, -29.77, -29.42, -29.07, -28.72])


def exposures(filt="F146"):
    """Exposure table with field index (0..5) and night (1 = 09-15, 2 = 09-29/30)."""
    d = pd.read_csv(os.path.join(ROOT, "data/index/exposures_1054.csv"))
    d = d[d.filt == filt].copy()
    dd = np.hypot((d.ra_ref.values[:, None] - FIELD_RA[None]) * np.cos(np.radians(-29.4)),
                  d.dec_ref.values[:, None] - FIELD_DEC[None])
    d["field"] = dd.argmin(1)
    d["fdist"] = dd.min(1)
    d["night"] = np.where(d.mjd_mid < 61305, 1, 2)
    return d.sort_values("mjd_mid").reset_index(drop=True)


def abmag(f_njy):
    with np.errstate(all="ignore"):
        return -2.5 * np.log10(f_njy * 1e-9 / 3631.0)


# Version of the short-event selection: 2 = amended after the injection-recovery test (see cuts.json "amendments"),
# 1 = the cuts exactly as pre-registered.  BULGE_V=1 reproduces the version-1 products in *_v1 directories.
VER = int(os.environ.get("BULGE_V", "2"))
VSFX = "" if VER == 2 else "_v1"
