"""Transit machinery for occulter-shapes: Kepler long-cadence light curves, local detrending, per-event timing, folded sphere fit
(batman, quadratic limb darkening), shape templates on the residuals and a per-star null from pseudo-transits injected into the star's own
out-of-transit data. numpy / scipy / batman only (astropy for FITS)."""
from __future__ import annotations

import io
import os
import time
import urllib.request
import warnings
from pathlib import Path

import numpy as np

warnings.simplefilter("ignore")
LC = Path(os.environ.get("OS_DATA", Path.home() / "data/occulter-shapes")) / "lc"
CACHE = Path(os.environ.get("KEPLER_CACHE", Path.home() / "data/prime-signals/kepler/lc_cache"))       # read-only: Q5-Q8 PDCSAP light curves of 275 stars
EXPT = 29.4244 / 1440.0                                           # long cadence exposure (d)
STAMP = {1: "2009166043257", 2: "2009259160929", 3: "2009350155506", 4: "2010078095331", 5: "2010174085026", 6: "2010265121752",
         7: "2010355172524", 8: "2011073133259", 9: "2011177032512", 10: "2011271113734", 11: "2012004120508", 12: "2012088054726",
         13: "2012179063303", 14: "2012277125453", 15: "2013011073258", 16: "2013098041711", 17: "2013131215648"}


# ------------------------------------------------------------------ data
def url(k, q):
    return f"https://stpubdata.s3.amazonaws.com/kepler/public/lightcurves/{k // 100000:04d}/{k:09d}/kplr{k:09d}-{STAMP[q]}_llc.fits"


def fetch_star(k, quarters=range(1, 18), retries=3):
    """Stream every quarter of one star (PDCSAP, quality 0), normalise each quarter by its median; saved to LC/<kepid>.npz (float64 t, float32 f)."""
    f = LC / f"{k}.npz"
    if f.exists():
        d = np.load(f)
        return d["t"], d["f"].astype(float), d["q"]
    from astropy.io import fits
    T, F, Q = [], [], []
    ra = dec = float("nan")
    for q in quarters:
        b = None
        for a in range(retries):
            try:
                with urllib.request.urlopen(url(k, q), timeout=40) as r:
                    b = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    break
            except Exception:
                time.sleep(1 + a)
        if b is None:
            continue
        try:
            with fits.open(io.BytesIO(b), memmap=False) as h:
                if not np.isfinite(ra):
                    ra, dec = float(h[0].header.get("RA_OBJ", "nan")), float(h[0].header.get("DEC_OBJ", "nan"))
                d = h[1].data
                t, fl, qual = np.array(d["TIME"], float), np.array(d["PDCSAP_FLUX"], float), np.array(d["SAP_QUALITY"], int)
        except Exception:
            continue
        m = np.isfinite(t) & np.isfinite(fl) & (qual == 0)
        if m.sum() < 100:
            continue
        T.append(t[m]); F.append(fl[m] / np.median(fl[m])); Q.append(np.full(m.sum(), q, np.int8))
    if not T:
        return None
    t, fl, q = np.concatenate(T), np.concatenate(F), np.concatenate(Q)
    LC.mkdir(parents=True, exist_ok=True)
    np.savez(f, t=t, f=fl.astype(np.float32), q=q, radec=np.array([ra, dec]))
    return t, fl, q


def radec(k):
    """(ra, dec) deg from the FITS header saved with the star's light curve, or (None, None)."""
    f = LC / f"{k}.npz"
    if not f.exists():
        return None, None
    d = np.load(f)
    if "radec" not in d.files or not np.all(np.isfinite(d["radec"])):
        return None, None
    return float(d["radec"][0]), float(d["radec"][1])


def load_cache_star(kid):
    """Q5-Q8 light curve from the prime-signals cache (read only)."""
    d = np.load(CACHE / f"{kid}.npz")
    T, F, Q = [], [], []
    for q in (5, 6, 7, 8):
        if f"t{q}" in d.files:
            t, f = d[f"t{q}"].astype(float), d[f"f{q}"].astype(float)
            T.append(t); F.append(f / np.median(f)); Q.append(np.full(len(t), q, np.int8))
    return np.concatenate(T), np.concatenate(F), np.concatenate(Q)


# ------------------------------------------------------------------ model
_bat = {}


def model(x, rp, a, b, q1, q2, per, supersample=7):
    """Folded batman light curve at times x (days from mid-transit), quadratic LD from Kipping (q1, q2)."""
    import batman
    p = batman.TransitParams()
    p.t0, p.per, p.rp, p.a = 0.0, per, rp, a
    inc = np.degrees(np.arccos(np.clip(b / a, 0, 1)))
    p.inc, p.ecc, p.w = inc, 0.0, 90.0
    u1 = 2 * np.sqrt(q1) * q2
    u2 = np.sqrt(q1) * (1 - 2 * q2)
    p.u, p.limb_dark = [u1, u2], "quadratic"
    m = batman.TransitModel(p, np.asarray(x, float), supersample_factor=supersample, exp_time=EXPT)
    return m.light_curve(p)


def t14(per, a, rp, b):
    inc = np.arccos(b / a)
    arg = np.sqrt(max((1 + rp) ** 2 - b**2, 0)) / (a * np.sin(inc))
    return per / np.pi * np.arcsin(min(arg, 1.0))


# ------------------------------------------------------------------ events and detrending
def events(t, f, per, t0, dur, win=2.0, min_side=6):
    """Per-event windows around the ephemeris: poly-2 baseline fitted to the out-of-transit part (|dt| in (0.75 dur, win*dur+0.15 d)),
    flux divided by it. Returns a list of dicts {tc, x, y} with x = t - tc."""
    out = []
    n0 = int(np.floor((t.min() - t0) / per)); n1 = int(np.ceil((t.max() - t0) / per))
    half = win * dur + 0.15
    for n in range(n0, n1 + 1):
        tc = t0 + n * per
        m = np.abs(t - tc) < half
        if m.sum() < 20:
            continue
        x, y = t[m] - tc, f[m]
        oot = np.abs(x) > 0.75 * dur
        if (x[oot] < 0).sum() < min_side or (x[oot] > 0).sum() < min_side or (np.abs(x) < 0.5 * dur).sum() < 3:
            continue
        # coverage of the transit itself: at least 60% of the expected cadences
        if (np.abs(x) < 0.5 * dur).sum() < 0.6 * dur / EXPT:
            continue
        c = np.polyfit(x[oot], y[oot], 2)
        base = np.polyval(c, x)
        out.append({"tc": tc, "x": x, "y": y / base})
    return out


def fold(evs, shifts=None):
    xs, ys, ids = [], [], []
    for i, e in enumerate(evs):
        s = 0.0 if shifts is None else shifts[i]
        xs.append(e["x"] - s); ys.append(e["y"]); ids.append(np.full(len(e["x"]), i))
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(ids)


def _resid(theta, x, y, sig, per):
    rp, a, b, q1, q2, off = theta
    return (y - model(x - off, rp, a, b, q1, q2, per)) / sig


def fit_sphere(x, y, sig, per, dur, depth, starts=None):
    """Least-squares sphere fit to a folded light curve. Free: rp, a/R*, b, q1, q2, timing offset. Returns (theta, chi2, dof)."""
    from scipy.optimize import least_squares
    rp0 = np.sqrt(max(depth, 1e-5))
    best = None
    for b0 in (0.1, 0.5, 0.8):
        a0 = float(np.clip(per / (np.pi * dur) * np.sqrt(max((1 + rp0) ** 2 - b0**2, 0.05)), 1.5, 380.0))     # inside the bounds (single-event mode has per = 2000 d)
        th0 = [rp0, a0, b0, 0.4, 0.3, 0.0]
        try:
            r = least_squares(_resid, th0, args=(x, y, sig, per), bounds=([0.003, 1.2, 0.0, 0.0, 0.0, -0.1], [0.5, 400.0, 1.2, 1.0, 1.0, 0.1]), x_scale=[0.01, 1, 0.1, 0.2, 0.2, 0.005], max_nfev=60)
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    if best is None:
        return None
    return best.x, float(2 * best.cost), int(len(x) - 6)


def ttv_shifts(evs, theta, per, sig, grid=np.linspace(-0.5, 0.5, 21)):
    """Per-event timing shift (units of the fitted t14 / 2), chi2 scan against the fitted sphere; 0 for events with no significant gain."""
    rp, a, b, q1, q2, off = theta
    d = t14(per, a, rp, b)
    sh = np.zeros(len(evs))
    for i, e in enumerate(evs):
        c = [np.sum(((e["y"] - model(e["x"] - off - s * d, rp, a, b, q1, q2, per)) / sig) ** 2) for s in grid]
        j = int(np.argmin(c))
        if c[len(grid) // 2] - c[j] > 9:
            sh[i] = grid[j] * d
    return sh


# ------------------------------------------------------------------ templates and statistic
NB = 48        # residual bins across |x| < 1.2 * t14


def templates(theta, per):
    """Shape templates (even/odd functions of x, in units of t14) built on the fitted sphere: triangle, box, ingress/egress excess,
    ingress/egress asymmetry. Returned as (edges, {name: array over bins}), each unit-normalised and zero-mean."""
    rp, a, b, q1, q2, off = theta
    d = t14(per, a, rp, b)
    edges = np.linspace(-1.2 * d, 1.2 * d, NB + 1)
    xc = 0.5 * (edges[1:] + edges[:-1])
    m = model(xc, rp, a, b, q1, q2, per, supersample=3)
    depth = 1 - m.min()
    tri = 1 - depth * np.clip(1 - np.abs(xc) / (0.5 * d), 0, None)
    box = 1 - depth * (np.abs(xc) < 0.5 * d)
    g = np.abs(np.gradient(m, xc))
    ie = g / (g.max() + 1e-30)
    asym = np.where(xc < 0, 1.0, -1.0) * ie
    T = {"triangle": tri - m, "box": box - m, "ie_excess": ie, "ie_asym": asym}
    out = {}
    for k, v in T.items():
        v = v - v.mean()
        out[k] = v / (np.linalg.norm(v) + 1e-30)
    return edges, out


def shape_scores(x, y, sig, theta, per):
    """Matched-filter scores of the residuals against the templates, (S_t = sum w r / sigma_b) with binned residuals; returns dict name -> S."""
    edges, T = templates(theta, per)
    rp, a, b, q1, q2, off = theta
    r = y - model(x - off, rp, a, b, q1, q2, per)
    idx = np.digitize(x - off, edges) - 1
    ok = (idx >= 0) & (idx < NB)
    cnt = np.bincount(idx[ok], minlength=NB).astype(float)
    sm = np.bincount(idx[ok], weights=r[ok], minlength=NB)
    mean = np.divide(sm, cnt, out=np.zeros(NB), where=cnt > 0)
    err = sig / np.sqrt(np.maximum(cnt, 1))
    wgt = np.where(cnt > 0, 1.0 / err**2, 0.0)
    out = {}
    for k, w in T.items():
        num = np.sum(w * mean * wgt)
        den = np.sqrt(np.sum(w**2 * wgt) + 1e-30)
        out[k] = float(num / den)
    return out


def analyse(t, f, per, t0, dur, depth, sig=None, ttv=True):
    """Detrend, fold, fit the sphere, refit after per-event timing, return dict(theta, chi2, dof, scores, x, y, sig, n_events)."""
    evs = events(t, f, per, t0, dur)
    if len(evs) < 1:
        return None
    x, y, ids = fold(evs)
    if sig is None:
        oot = np.abs(x) > 0.75 * dur
        sig = 1.4826 * np.median(np.abs(y[oot] - np.median(y[oot]))) if oot.sum() > 20 else np.std(y)
    fit = fit_sphere(x, y, sig, per, dur, depth)
    if fit is None:
        return None
    theta, chi2, dof = fit
    if ttv and len(evs) >= 3:
        sh = ttv_shifts(evs, theta, per, sig)
        if np.any(sh != 0):
            x, y, ids = fold(evs, sh)
            fit2 = fit_sphere(x, y, sig, per, dur, depth)
            if fit2 is not None:
                theta, chi2, dof = fit2
    return {"theta": theta, "chi2": chi2, "dof": dof, "scores": shape_scores(x, y, sig, theta, per), "x": x, "y": y, "sig": sig, "n_events": len(evs)}
