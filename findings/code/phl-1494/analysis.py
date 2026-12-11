"""Shared functions of quoted_numbers.py and make_figure.py (PHL 1494 = WD J0315-1645, Gaia DR4 5106303390063163008).
Reads only the CSV files in this folder. Dependencies: numpy, pandas. Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
Each instrument is measured against its OWN level in a quiet reference period, so the offsets of different instruments are not on one zero point.
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SID = 5106303390063163008
REF = (2016.5, 2018.2)       # Gaia reference window (decimal years)
DROP = (2018.5, 2019.0)      # Gaia window after the fade
LATE = (2019.3, 2020.1)
WIDE = (2015.6, 2018.2)
ZTF_BASE = [2021, 2022, 2023, 2024]      # ZTF reference seasons (a season runs from 1 July... see season() below)


def csv(name):
    return pd.read_csv(os.path.join(HERE, name))


def yr_tcb(t):
    """Decimal year of a time in days since 2010-01-01 TCB."""
    return 2010 + np.asarray(t) / 365.25


def year_mjd(mjd):
    return 2000.0 + (np.asarray(mjd) - 51544.5) / 365.25


def gaia_visits(d, band="g", gap=1.0):
    """Visit = usable transits at most `gap` days apart. Visit level = MEDIAN of the transit magnitudes (no clipping).
    Columns: y (decimal year of the mean time), m (median mag), n (transits)."""
    d = d[d[band + "_ok"].astype(bool)].sort_values("time_tcb_d")
    if len(d) == 0:
        return pd.DataFrame(columns=["y", "m", "n"])
    col = {"g": "g_mag", "bp": "bp_mag", "rp": "rp_mag"}[band]
    vid = (d.time_tcb_d.diff() > gap).cumsum().values
    g = d.assign(v=vid).groupby("v")
    return pd.DataFrame({"y": yr_tcb(g.time_tcb_d.mean()), "m": g[col].median(), "n": g[col].size()}).reset_index(drop=True)


def window(v, w):
    return v[(v.y >= w[0]) & (v.y < w[1])].m.values


def change(v, w1, w0=REF, nboot=0, rng=None):
    """Median level of window w1 minus median level of window w0 (visit medians). Error: bootstrap over visits when nboot > 0,
    else the asymptotic 1.2533 * sqrt(sd_a^2/n_a + sd_b^2/n_b). Returns delta, error, n(w1), n(w0)."""
    a, b = window(v, w1), window(v, w0)
    if len(a) < 3 or len(b) < 5:
        return np.nan, np.nan, len(a), len(b)
    d = float(np.median(a) - np.median(b))
    if nboot:
        e = float(np.std([np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(nboot)]))
    else:
        e = float(1.2533 * np.hypot(a.std(ddof=1) / np.sqrt(len(a)), b.std(ddof=1) / np.sqrt(len(b))))
    return d, e, len(a), len(b)


# ------------------------------------------------------------------ ZTF
def ztf_season(mjd):
    """ZTF season label = floor(decimal year - 0.5): season 2025 runs from mid-2025 to mid-2026 (the 2025 data are Aug-Oct 2025)."""
    return np.floor(year_mjd(mjd) - 0.5).astype(int)


def ztf_nightly(z):
    """z: ztf_target_epochs.csv rows of one band. One value per night: mean of the 'diff' column (target minus comparison-star ensemble)."""
    n = z.assign(night=np.floor(z.mjd).astype(int)).groupby("night").agg(mjd=("mjd", "mean"), season=("season", "first"),
                                                                           diff=("diff", "mean"), n=("diff", "size"))
    return n.reset_index()


def ztf_season_levels(nightly, rng, nboot=2000):
    """Median of the nightly values of each season minus the median over the reference seasons 2021-2024; error = bootstrap over nights."""
    b = nightly[nightly.season.isin(ZTF_BASE)]["diff"].median()
    out = {}
    for s, x in nightly.groupby("season"):
        v = x["diff"].values
        bs = [np.median(rng.choice(v, len(v))) for _ in range(nboot)]
        out[int(s)] = (float(np.median(v) - b), float(np.std(bs)), int(len(v)))
    return out


# ------------------------------------------------------------------ SkyMapper g
def skymapper_offsets(sm):
    """sm: skymapper_epochs.csv. Per image: each star's magnitude minus its own median over the images, then the median of the
    other stars' values is the image zero point (leave-one-out for the comparison stars; all comparison stars for the target).
    Returns (table of per-image offsets for every star, set of comparison ids). Offsets are mags, positive = fainter."""
    P = sm.pivot_table(index="object_id", columns="image_id", values="mag_psf", aggfunc="first")
    E = sm.pivot_table(index="object_id", columns="image_id", values="e_mag_psf", aggfunc="first")
    Y = sm.groupby("image_id").yr.first()
    X = sm.groupby("image_id").exp_time.first()
    R = P.sub(P.median(axis=1), axis=0)
    tid = int(sm[sm.is_target == 1].object_id.iloc[0])
    cand = [o for o in R.index if o != tid]
    return R, E, Y, X, tid, cand


def skymapper_change(sm, pre_same_exptime=False):
    R, E, Y, X, tid, cand = skymapper_offsets(sm)
    fade = [i for i in R.columns if 2018.5 < Y[i] < 2019.2]
    pre = [i for i in R.columns if Y[i] < 2016.5]
    if pre_same_exptime:
        pre = [i for i in pre if X[i] == X[fade[0]]]

    def one(o):
        zp = R.loc[[c for c in cand if c != o]].median(axis=0)
        v = R.loc[o] - zp
        return float(v[fade].mean() - v[pre].mean())

    tc = one(tid)
    nul = np.array([one(o) for o in cand])
    err = np.array([E.loc[o, fade].median() for o in cand])
    terr = float(E.loc[tid, fade].median())
    sim = np.abs(err - terr) < 0.01
    return dict(target=tc, n_fade=len(fade), n_pre=len(pre), n_comp=len(cand), null_median=float(np.median(nul)),
                null_robust_sd=float(1.4826 * np.median(abs(nul - np.median(nul)))),
                n_null_ge_target=int((nul - np.median(nul) >= tc - np.median(nul)).sum()),
                n_similar_err=int(sim.sum()), n_similar_ge_target=int((nul[sim] - np.median(nul) >= tc - np.median(nul)).sum()),
                fade_years=[float(Y[i]) for i in fade]), R, Y, X, tid, cand, pre, fade
