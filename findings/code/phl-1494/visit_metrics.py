"""Shared helpers for the Gaia DR4 light curve: transit quality mask, visits, offsets, dates.

Used by fetch_gaia_dr4.py (quality columns), quoted_numbers.py, make_figure.py and controls_reduce.py.
Dependencies: numpy, pandas.

Quality mask of a transit (all must hold for the G flux to be used; columns g_ok, bp_ok, rp_ok of gaia_dr4_epoch.csv):
  G   flux, flux/error and magnitude finite, flux/error > 0, at least 3 CCD transits (g_n_obs >= 3),
      transit_proc_flags & 0xF800 == 0 (no anomalous-sample, centroid or attitude problem),
      and none of the ten G CCDs (SM, AF1-AF9) has phot_ccd_proc_flags bit 4 (calibration replaced) or bit 8 (satellite event).
  BP / RP  flux, flux/error and magnitude finite, flux/error > 0, band CCD without bit 3 or 5 (no calibration) or bit 13
      (truncation not recoverable), and xp_ccd_info_flags & 3 == 0 (no saturation or hot column).
Visits: usable transits at most 1 day apart form one visit. Time = mean of the transit times (days since 2010-01-01 TCB).
Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
"""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

PROC_ANOMALOUS_MASK = 0xF800
DR4_ZERO_POINT = 25.6237


def _matrix(col, width):
    return np.vstack([np.asarray(x, dtype=np.int64) for x in col]).reshape(-1, width)


def g_quality(raw):
    """G part of the mask only (boolean array), see the module docstring."""
    A = _matrix(raw["phot_ccd_proc_flags"], 12)
    tp = raw["transit_proc_flags"].to_numpy(np.int64)
    bit = lambda M, b: ((M >> b) & 1).astype(bool)
    f, foe, m, n = (raw[c].to_numpy(float) for c in ("g_flux", "g_flux_over_error", "g_mag", "g_n_obs"))
    ok = np.isfinite(f) & np.isfinite(foe) & np.isfinite(m) & (foe > 0) & (n >= 3)
    ok &= (tp & PROC_ANOMALOUS_MASK) == 0
    return ok & ~(bit(A[:, :10], 4).any(1) | bit(A[:, :10], 8).any(1))


def quality_flags(raw):
    """raw: DataFrame with the archive columns (list-valued phot_ccd_proc_flags[12] and xp_ccd_info_flags[2]). Returns g_ok, bp_ok, rp_ok."""
    A = _matrix(raw["phot_ccd_proc_flags"], 12)
    X = _matrix(raw["xp_ccd_info_flags"], 2)
    bit = lambda M, b: ((M >> b) & 1).astype(bool)
    g_ok = g_quality(raw)
    out = {"g_ok": g_ok}
    for k, band in enumerate(("bp", "rp")):
        fl, fo, mg = (raw[f"{band}_{c}"].to_numpy(float) for c in ("flux", "flux_over_error", "mag"))
        ok = np.isfinite(fl) & np.isfinite(fo) & np.isfinite(mg) & (fo > 0)
        ok &= ~(bit(A[:, 10 + k], 3) | bit(A[:, 10 + k], 5) | bit(A[:, 10 + k], 13))
        ok &= (X[:, k] & 3) == 0
        out[f"{band}_ok"] = ok
    return pd.DataFrame(out, index=raw.index)


def visits(d):
    """Group the usable transits (g_ok) of one star into visits; visit magnitude = mean of the transit g_mag values.
    Columns: t, t_first, t_last, yr, n, m, em (formal error of the mean, mag)."""
    d = d[d.g_ok].sort_values("time_tcb_d")
    t = d.time_tcb_d.to_numpy()
    d = d.assign(vid=np.concatenate([[0], np.cumsum(np.diff(t) > 1.0)]), e=1.0857 / d.g_flux_over_error)
    g = d.groupby("vid")
    v = pd.DataFrame({"t": g.time_tcb_d.mean(), "t_first": g.time_tcb_d.min(), "t_last": g.time_tcb_d.max(), "n": g.size(),
                      "m": g.g_mag.mean(),
                      "em": np.sqrt(g.e.apply(lambda x: float(np.sum(x.to_numpy() ** 2)))) / g.size()})
    v["yr"] = 2010.0 + v.t / 365.25
    return v.reset_index(drop=True)


def jd_date(jd):
    return (datetime(2000, 1, 1, 12) + timedelta(days=float(jd) - 2451545.0)).strftime("%Y-%m-%d")


def tcb_date(t):
    """UTC calendar date of a time in days since 2010-01-01 TCB (the TCB-UTC difference of about a minute is ignored)."""
    return jd_date(2455197.5 + t)


def mjd_date(m):
    """UTC calendar date of a modified Julian date."""
    return jd_date(float(m) + 2400000.5)
