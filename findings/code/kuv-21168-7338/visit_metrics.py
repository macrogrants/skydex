"""Shared helpers for the Gaia DR4 light curve of KUV 21168+7338: transit quality mask, visits, dates.

Used by fetch_gaia_dr4.py (quality columns), quoted_numbers.py and make_figure.py. Dependencies: numpy, pandas.

Quality mask of a transit (column g_ok of gaia_dr4_epoch.csv; qmask holds the bits of the vetoes that fired):
  G flux, flux/error and magnitude finite, flux/error > 0, g_n_obs > 0                       (bit 1 = no flux)
  at least 3 CCD transits (g_n_obs >= 3)                                                       (bit 2)
  transit_proc_flags & 0xF800 == 0 (no anomalous-sample, centroid or attitude problem)          (bit 4)
  none of the ten G CCDs (SM, AF1-AF9) has phot_ccd_proc_flags bit 4 (calibration replaced)     (bit 8)
  none of the ten G CCDs has bit 8 (observation affected by a satellite event)                  (bit 16)
BP / RP magnitudes are blanked when the band flux is missing, the band CCD has bit 3 or 5 (no calibration) or bit 13 (truncation not
recoverable), or xp_ccd_info_flags & 3 != 0 (saturation or hot column).
Visits: usable transits at most 0.5 day apart form one visit. Time of a visit = mean of its transit times (days since 2010-01-01 TCB).
Sign convention everywhere: offset in magnitudes, POSITIVE = FAINTER.
"""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

PROC_ANOMALOUS_MASK = 0xF800
VISIT_GAP_D = 0.5


def _matrix(col, width):
    return np.vstack([np.asarray(x, dtype=np.int64) for x in col]).reshape(-1, width)


def quality_flags(raw):
    """raw: DataFrame with the archive columns (list-valued phot_ccd_proc_flags[12] and xp_ccd_info_flags[2]).
    Returns a DataFrame with g_ok, qmask, and the band magnitudes with rejected values set to NaN (bp_mag_ok, rp_mag_ok)."""
    A = _matrix(raw["phot_ccd_proc_flags"], 12)
    X = _matrix(raw["xp_ccd_info_flags"], 2)
    tp = raw["transit_proc_flags"].to_numpy(np.int64)
    bit = lambda M, b: ((M >> b) & 1).astype(bool)
    f, foe, m, n = (raw[c].to_numpy(float) for c in ("g_flux", "g_flux_over_error", "g_mag", "g_n_obs"))
    ok_flux = np.isfinite(f) & np.isfinite(foe) & np.isfinite(m) & (n > 0) & (foe > 0)
    q = np.where(~ok_flux, 1, 0) | np.where(ok_flux & (n < 3), 2, 0) | np.where((tp & PROC_ANOMALOUS_MASK) > 0, 4, 0)
    q = q | np.where(bit(A[:, :10], 4).any(1), 8, 0) | np.where(bit(A[:, :10], 8).any(1), 16, 0)
    out = {"qmask": q.astype(int), "g_ok": (q == 0).astype(int)}
    for k, band in enumerate(("bp", "rp")):
        fl, fo, mg = (raw[f"{band}_{c}"].to_numpy(float) for c in ("flux", "flux_over_error", "mag"))
        rej = ~(np.isfinite(fl) & np.isfinite(fo) & np.isfinite(mg) & (fo > 0))
        rej |= bit(A[:, 10 + k], 3) | bit(A[:, 10 + k], 5) | bit(A[:, 10 + k], 13)
        rej |= (X[:, k] & 3) > 0
        out[f"{band}_rej"] = rej
    return pd.DataFrame(out, index=raw.index)


def visits(d):
    """Group the usable transits (g_ok) of the star into visits. Columns: t, t_first, t_last, yr, mjd, n, m (mean G of the transits)."""
    d = d[d.g_ok == 1].sort_values("time_tcb_d")
    t = d.time_tcb_d.to_numpy()
    d = d.assign(vid=np.concatenate([[0], np.cumsum(np.diff(t) > VISIT_GAP_D)]))
    g = d.groupby("vid")
    v = pd.DataFrame({"t": g.time_tcb_d.mean(), "t_first": g.time_tcb_d.min(), "t_last": g.time_tcb_d.max(), "n": g.size(), "m": g.g_mag.mean(),
                      "bp": g.bp_mag.mean(), "rp": g.rp_mag.mean()})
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
