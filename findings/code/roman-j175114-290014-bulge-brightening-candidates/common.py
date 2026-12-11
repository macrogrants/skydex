"""Shared definitions for the multi-date bulge search (program 1054), agent directory bulge2.
Run everything from the project root with .venv/bin/python.  Reads (never writes) work/bulge/."""
import os, sys, glob, numpy as np, pandas as pd
ROOT = os.environ.get("SKY_ROOT", os.getcwd())   # the project root
sys.path.insert(0, os.path.join(ROOT, "code"))
OLD = os.path.join(ROOT, "work/bulge")            # earlier agent's products (read only)
WORK = os.path.join(ROOT, "work/bulge2")
CAT = os.path.join(WORK, "cat"); TMP = os.path.join(WORK, "tmp"); EXT = os.path.join(WORK, "ext")
for d in (WORK, CAT, TMP, EXT):
    os.makedirs(d, exist_ok=True)
DETS = ["wfi%02d" % i for i in range(1, 19)]
C0 = np.cos(np.radians(-29.3))
# observing epochs (label -> MJD range); every exposure of program 1054 falls in one of them
EPOCHS = {"E1": (61298.5, 61299.5), "E2": (61312.5, 61313.5), "E3": (61320.5, 61321.5), "E4": (61324.5, 61325.5), "E5": (61332.5, 61333.5)}
EP_DATE = {"E1": "2026-09-15/16", "E2": "2026-09-29/30", "E3": "2026-10-07/08", "E4": "2026-10-12", "E5": "2026-10-19/20"}


def epoch_of(mjd):
    mjd = np.atleast_1d(mjd); out = np.full(len(mjd), "", dtype="U2")
    for k, (a, b) in EPOCHS.items():
        out[(mjd >= a) & (mjd < b)] = k
    return out


def exposures():
    d = pd.read_csv(os.path.join(ROOT, "data/index/exposures_1054.csv"))
    d["ep"] = epoch_of(d.mjd_mid.values)
    return d.sort_values("mjd_mid").reset_index(drop=True)


def catpath(exp, det, filt):
    """Compact per-exposure catalogue: earlier agent's copy if present, else ours."""
    stem = f"{exp}_{det}_{filt.lower()}"
    for base in (os.path.join(OLD, "cat"), CAT):
        p = os.path.join(base, filt.lower(), stem + ".npz")
        if os.path.exists(p):
            return p
    return None


def abmag(f_njy):
    with np.errstate(all="ignore"):
        return 31.4 - 2.5 * np.log10(f_njy)


def pspl_A(u0, t0, tE, t):
    uu = np.sqrt(u0 ** 2 + ((np.asarray(t, float) - t0) / tE) ** 2)
    return (uu ** 2 + 2) / (uu * np.sqrt(uu ** 2 + 4))
