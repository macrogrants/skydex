"""Period measurement for the periodic variables of the M13 search (used by 10_candidates.py).

Light curves: the detrended primary-flux residuals of 03_search.py (work/m13/search/{det}_d{date}_lc.npz),
converted to fractional changes of the star's own flux (r / dil).
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
SEARCH = os.path.join(WORK, "search")
_CACHE = {}


def load_lc(det, date, sid):
    """-> mjd, y (fractional flux change of the star), per-point sigma (same units), or None."""
    key = (det, int(date))
    if key not in _CACHE:
        L = np.load(os.path.join(SEARCH, f"{det}_d{int(date)}_lc.npz"))
        _CACHE[key] = dict(sid=L["sid"], r=L["r"], dil=L["dil"], sigma=L["sigma"], mjd=L["mjd"], bad=L["bad"])
        if len(_CACHE) > 6: _CACHE.pop(next(iter(_CACHE)))
    L = _CACHE[key]
    k = np.where(L["sid"] == int(sid))[0]
    if not len(k): return None
    k = k[0]
    y = L["r"][k].astype("f8") / max(float(L["dil"][k]), 1e-6)
    y[L["bad"]] = np.nan
    return L["mjd"].astype("f8"), y, float(L["sigma"][k]) / max(float(L["dil"][k]), 1e-6)


def design(t, f, nharm, blocks=None):
    cols = []
    if blocks is None: cols.append(np.ones(len(t)))
    else:
        for b in np.unique(blocks): cols.append((blocks == b).astype("f8"))
    for h in range(1, nharm + 1):
        cols += [np.cos(2 * np.pi * h * f * t), np.sin(2 * np.pi * h * f * t)]
    return np.c_[tuple(cols)]


def chi2_at(t, y, f, nharm=1, blocks=None):
    A = design(t, f, nharm, blocks)
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return float(((y - A @ c) ** 2).sum()), c


def clip(t, y, nsig=6.0):
    g = np.isfinite(y); m = np.nanmedian(y[g]); s = 1.4826 * np.nanmedian(np.abs(y[g] - m)) + 1e-12
    g &= np.abs(y - m) < nsig * s + 3 * np.nanpercentile(np.abs(y[g] - m), 99)   # keep real large-amplitude variation
    return t[g], y[g] - np.median(y[g])


def scan(t, y, f0, half, step, nharm=1, blocks=None):
    fs = np.arange(max(0.05, f0 - half), f0 + half + step, step)
    c2 = np.array([chi2_at(t, y, f, nharm, blocks)[0] for f in fs])
    return fs, c2


def single_date(t, y, f0, T):
    """Frequency (c/d) from one date: least-squares sinusoid within +-1.2/T of f0.  Uncertainty: half-width of the
    delta chi2 = 1 interval after scaling chi2 to a reduced chi2 of 1 (parabola through the minimum)."""
    fs, c2 = scan(t, y, f0, 1.2 / T, 0.01 / T)
    k = int(np.argmin(c2)); s2 = c2[k] / max(len(t) - 3, 1)
    lo = max(k - 8, 0); hi = min(k + 9, len(fs))
    p = np.polyfit(fs[lo:hi] - fs[k], c2[lo:hi], 2)
    fbest = fs[k] - p[1] / (2 * p[0]) if p[0] > 0 else fs[k]
    ef = np.sqrt(s2 / p[0]) if p[0] > 0 else np.nan
    c2b, c = chi2_at(t, y, fbest)
    amp = float(np.hypot(c[-2], c[-1]))
    A = design(t, fbest, 1); cov = np.linalg.inv(A.T @ A) * s2
    return dict(f=float(fbest), e_f=float(ef), amp=amp, e_amp=float(np.sqrt(0.5 * (cov[-1, -1] + cov[-2, -2]))), rms=float(np.sqrt(s2)), n=len(t),
                dchi2=float(((y - y.mean()) ** 2).sum() - c2b) / s2)


def joint(t0, y0, t1, y1, f0, e_f0):
    """Coherent sinusoid over both dates (separate mean per date).  The 33-day gap gives aliases spaced by
    1/gap; all aliases within +-4 sigma of the single-date weighted mean are scanned.  Returns the best alias,
    its formal error, and the chi2 penalty of the next-best alias (delta chi2 in units of the reduced chi2)."""
    t = np.r_[t0, t1]; y = np.r_[y0, y1]; blocks = np.r_[np.zeros(len(t0), int), np.ones(len(t1), int)]
    tref = t.mean(); t = t - tref
    gap = (t1.mean() - t0.mean())
    half = max(4 * e_f0, 2.0 / gap); step = 1.0 / (40 * (t.max() - t.min()))
    fs, c2 = scan(t, y, f0, half, step, 1, blocks)
    k = int(np.argmin(c2)); s2 = c2[k] / max(len(t) - 4, 1)
    lo = max(k - 4, 0); hi = min(k + 5, len(fs))
    p = np.polyfit(fs[lo:hi] - fs[k], c2[lo:hi], 2)
    fbest = fs[k] - p[1] / (2 * p[0]) if p[0] > 0 else fs[k]
    ef = np.sqrt(s2 / p[0]) if p[0] > 0 else np.nan
    # next-best alias: local minima at least 0.5/gap away
    far = np.abs(fs - fs[k]) > 0.5 / gap
    d2 = (c2[far].min() - c2[k]) / s2 if far.any() else np.nan
    f2 = fs[far][int(np.argmin(c2[far]))] if far.any() else np.nan
    # amplitude consistency between the dates: fit each date separately at fbest
    return dict(f=float(fbest), e_f=float(ef), alias_spacing=float(1.0 / gap), next_alias_f=float(f2), next_alias_dchi2=float(d2), n_alias_scanned=int(round(2 * half * gap)),
                rms=float(np.sqrt(s2)))


def shape(t, y, f, blocks=None):
    """Harmonic content at f and a test of the doubled period (unequal alternate minima)."""
    c1, k1 = chi2_at(t, y, f, 1, blocks); c2_, k2 = chi2_at(t, y, f, 2, blocks); c3, k3 = chi2_at(t, y, f, 3, blocks)
    nb = 1 if blocks is None else len(np.unique(blocks))
    s2 = c3 / max(len(t) - nb - 6, 1)
    a1 = np.hypot(k2[nb], k2[nb + 1]); a2 = np.hypot(k2[nb + 2], k2[nb + 3])
    phi21 = float(np.mod(np.arctan2(-k2[nb + 3], k2[nb + 2]) - 2 * np.arctan2(-k2[nb + 1], k2[nb]), 2 * np.pi))
    # doubled period: model with f/2, f (and 3f/2, 2f) ; significance of the odd (f/2, 3f/2) terms
    A_even = design(t, f, 2, blocks)
    A_odd = np.c_[A_even, np.cos(np.pi * f * t), np.sin(np.pi * f * t), np.cos(3 * np.pi * f * t), np.sin(3 * np.pi * f * t)]
    ce, *_ = np.linalg.lstsq(A_even, y, rcond=None); co, *_ = np.linalg.lstsq(A_odd, y, rcond=None)
    d_odd = (((y - A_even @ ce) ** 2).sum() - ((y - A_odd @ co) ** 2).sum()) / s2
    # peak-to-peak of the 3-harmonic model, skewness of the folded curve (dips negative)
    ph = np.linspace(0, 1, 200, endpoint=False) / f
    m = design(ph, f, 3)[:, 1:] @ k3[nb:]
    rise = float(((np.argmax(m) - np.argmin(m)) % 200) / 200.0)          # phase from minimum to maximum
    res = y - design(t, f, 3, blocks) @ k3
    return dict(R21=float(a2 / max(a1, 1e-12)), phi21=phi21, dchi2_h2=float((c1 - c2_) / s2), dchi2_h3=float((c2_ - c3) / s2), dchi2_halfF=float(d_odd),
                ptp=float(m.max() - m.min()), rise_frac=rise, model_skew=float(((m - m.mean()) ** 3).mean() / max(((m - m.mean()) ** 2).mean() ** 1.5, 1e-18)),
                rms_res=float(np.sqrt((res ** 2).mean())))


def classify(P_h, sh, two_p):
    """Light-curve shape class from the measured quantities only (not a physical classification)."""
    if two_p: return "double-wave at 2P (unequal alternate minima: eclipsing or ellipsoidal)"
    if sh["dchi2_h2"] < 25 and sh["dchi2_h3"] < 25:
        return "sinusoidal, P<2.5 h (pulsator-like; a contact binary would have twice this period)" if P_h < 2.5 else "sinusoidal"
    if sh["rise_frac"] < 0.4 and sh["dchi2_h2"] >= 25: return "asymmetric, fast rise (pulsator-like sawtooth)"
    if sh["model_skew"] < -0.5: return "dip-dominated (eclipse-like)"
    if sh["model_skew"] > 0.5: return "peak-dominated"
    return "non-sinusoidal"
