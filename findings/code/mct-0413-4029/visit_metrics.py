"""Visit-level light-curve metrics from Gaia DR4 transits, shared by quoted_numbers.py (targets) and controls_reduce.py (controls).

Input: a table with columns time_tcb_d (days since 2010-01-01 TCB), g_flux and g_flux_error of one star.
Transits with g_flux > 0 and g_flux_error / g_flux < 0.05 are grouped into visits (a gap of more than 1 day starts a
new visit); a visit's flux is the mean of its transits' fluxes and its time the mean of their times.
  A    = level(2016.0-2017.0) - level(2014.6-2015.9)    level = median of visit magnitudes (>= 5 / >= 3 visits)
  S    = level(2018.95-2020.1) - level(2017.5-2018.85)  the step across the Gaia refocus of 3 December 2018 (2018.92)
  D100 = deepest sustained fade: over every window of 100-250 days holding >= 4 visits, the median magnitude of the
         window minus the median of all visits outside it, kept only if >= 5 x its standard error (visit scatter
         from the point-to-point differences, floor 0.002 mag); 0 if none. Calendar-free.
Positive = fainter. Needs at least 15 visits.
"""
import numpy as np
import pandas as pd


def visits(d):
    d = d[(d.g_flux > 0) & (d.g_flux_error / d.g_flux < 0.05)].sort_values('time_tcb_d')
    t = d.time_tcb_d.values
    if len(t) < 5:
        return None
    vid = np.concatenate([[0], np.cumsum(np.diff(t) > 1.0)])
    g = d.assign(vid=vid).groupby('vid')
    v = pd.DataFrame({'t': g.time_tcb_d.mean(), 'f': g.g_flux.mean(), 'n': g.size()})
    v['yr'] = 2010.0 + v.t / 365.25
    v['m'] = -2.5 * np.log10(v.f)
    return v.reset_index(drop=True)


def level(v, a, b, nmin=3):
    s = v[(v.yr >= a) & (v.yr < b)].m
    return (np.median(s), len(s)) if len(s) >= nmin else (np.nan, len(s))


def d100(v, lo=100, hi=250, nmin=4, zmin=5):
    m = v.m.values
    t = v.t.values
    n = len(m)
    sc = 1.4826 * np.median(np.abs(np.diff(m) - np.median(np.diff(m)))) / np.sqrt(2)
    sc = max(sc, 0.002)
    best = (0.0, np.nan, np.nan, 0)
    for i in range(n):
        for j in range(i + nmin - 1, n):
            span = t[j] - t[i]
            if span > hi:
                break
            if span < lo:
                continue
            w = m[i:j + 1]
            out = np.concatenate([m[:i], m[j + 1:]])
            if len(out) < 8:
                continue
            dep = np.median(w) - np.median(out)
            if dep / (1.2533 * sc / np.sqrt(len(w))) >= zmin and dep > best[0]:
                best = (dep, v.yr[i], v.yr[j], len(w))
    return best, sc


def metrics(d):
    v = visits(d)
    if v is None or len(v) < 15:
        return None
    b, nb = level(v, 2014.6, 2015.9, 5)
    a, na = level(v, 2016.0, 2017.0)
    p0, n0 = level(v, 2017.5, 2018.85)
    p1, n1 = level(v, 2018.95, 2020.1)
    (dep, t0, t1, nw), sc = d100(v)
    return dict(n_visits=len(v), A=a - b, S=p1 - p0, D100=dep, D100_from=t0, D100_to=t1, D100_n_visits=nw, visit_scatter=sc,
                G_dr4=-2.5 * np.log10(np.median(v.f)) + 25.6874)


# ---- shared by quoted_numbers.py and make_figure.py: Gaia visit offsets against a pre-fade baseline ----------------------
BASELINE = (2014.5, 2015.95)          # pre-fade baseline window of every star (decimal year); the earliest fade starts at 2016.0
BASELINE_MCT_FADE2 = (2017.5, 2018.85)  # MCT 0413: the quiet level just before its second fade


def visits_full(d):
    """Like visits() but also with the visit's first/last transit time and the formal magnitude error."""
    d = d[(d.g_flux > 0) & (d.g_flux_error / d.g_flux < 0.05)].sort_values('time_tcb_d')
    t = d.time_tcb_d.values
    vid = np.concatenate([[0], np.cumsum(np.diff(t) > 1.0)])
    g = d.assign(vid=vid).groupby('vid')
    v = pd.DataFrame({'t': g.time_tcb_d.mean(), 't_first': g.time_tcb_d.min(), 't_last': g.time_tcb_d.max(), 'f': g.g_flux.mean(),
                      'n': g.size(), 'ef': np.sqrt(g.g_flux_error.apply(lambda x: np.sum(x.values ** 2))) / g.size()})
    v['yr'] = 2010.0 + v.t / 365.25
    v['m'] = -2.5 * np.log10(v.f)
    v['em'] = 1.0857 * v.ef / v.f
    return v.reset_index(drop=True)


def offsets(v, base=BASELINE):
    """Visit offsets (mag, positive = fainter) against the median visit magnitude inside `base`; returns (v with off, baseline info)."""
    b = v[(v.yr >= base[0]) & (v.yr < base[1])].m
    mb = float(np.median(b))
    sd = float(1.4826 * np.median(np.abs(b - mb)))
    return v.assign(off=v.m - mb), dict(n=int(len(b)), median_mag=mb, robust_sd=sd)
