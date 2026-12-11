"""Shared helpers for the TESS exomoon / Trojan search (code/exomoon). Run from the project root."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, math
import numpy as np
import pandas as pd
from scipy.ndimage import median_filter

W = "work/exomoon"
G = 6.674e-11; MSUN = 1.989e30; RSUN = 6.957e8; ME = 5.972e24; RE = 6.371e6; AU = 1.496e11; DAY = 86400.0
BJD0 = 2457000.0

_cat = None
def catalogue():
    global _cat
    if _cat is None: _cat = pd.read_csv(W + "/cat/predicted.csv")
    return _cat

def load_lc(tic):
    """PDCSAP, quality 0, finite; per-sector median normalised to zero mean (f = flux/median - 1)."""
    z = np.load("%s/lc/%s.npz" % (W, tic), allow_pickle=False)
    ok = (z["q"] == 0) & np.isfinite(z["f"]) & np.isfinite(z["t"]) & (z["f"] > 0)
    t = z["t"][ok]; f = z["f"][ok].astype("f8"); fe = z["fe"][ok].astype("f8"); sec = z["sec"][ok]
    sap = z["sap"][ok].astype("f8"); cx = z["cx"][ok].astype("f8"); cy = z["cy"][ok].astype("f8")
    o = np.argsort(t, kind="stable"); t, f, fe, sec, sap, cx, cy = t[o], f[o], fe[o], sec[o], sap[o], cx[o], cy[o]
    for s in np.unique(sec):
        m = sec == s; med = np.median(f[m]); f[m] = f[m] / med - 1.0; fe[m] = fe[m] / med
        ms = np.nanmedian(sap[m]); sap[m] = sap[m] / ms - 1.0
        cx[m] -= np.nanmedian(cx[m]); cy[m] -= np.nanmedian(cy[m])
    return dict(t=t, f=f, fe=fe, sec=sec, sap=sap, cx=cx, cy=cy, meta=json.loads(str(z["meta"])))

def planets_of(tic):
    c = catalogue(); return c[c.tic == int(tic)]

def phase_dt(t, t0, P):
    """Time from the nearest transit centre (days), t0 in BTJD."""
    return (t - t0 + 0.5 * P) % P - 0.5 * P

def transit_mask(t, rows, scale=1.3, pad=0.02):
    m = np.zeros(t.size, bool)
    for r in rows:
        m |= np.abs(phase_dt(t, r["t0b"], r["P"])) < 0.5 * r["T14_h"] / 24.0 * scale + pad
    return m

def d0_days(T14_h, k, b):
    """Duration of the transit of a point-like body sharing the planet's impact parameter."""
    b = min(abs(b), 0.95)
    return T14_h / 24.0 * math.sqrt(max(1 - b * b, 0.05) / max((1 + k) ** 2 - b * b, 0.05))

def refine_ephemeris(t, f, P, t0b, T14_d, Perr=None, maxsteps=401):
    """Grid over (dt, dP) about the catalogue ephemeris, maximising the box in-transit S/N.
    Returns (P, t0 near mid-data, snr_best, snr_cat). t0b in BTJD."""
    tm = 0.5 * (t.min() + t.max()); n0 = round((tm - t0b) / P); tc = t0b + n0 * P
    span = 0.5 * (t.max() - t.min())
    wscan = max(T14_d, 0.05)
    if not (Perr and np.isfinite(Perr) and Perr > 0): Perr = 1e-5 * P
    dpmax = min(max(3 * Perr, 3e-5 * P), 3e-3 * P)
    # catalogue epoch error propagated to mid-data is covered by the dt scan up to wscan
    stepP = 0.1 * T14_d * P / max(span, 1.0)
    nP = int(min(maxsteps, 2 * math.ceil(dpmax / stepP) + 1)); nP += (nP + 1) % 2
    dPs = np.linspace(-dpmax, dpmax, nP) if nP > 1 else np.array([0.0])
    dts = np.arange(-wscan, wscan + 1e-9, T14_d / 12.0)
    sel = np.abs(phase_dt(t, tc, P)) < wscan + T14_d + dpmax * span / P
    ts, fs = t[sel], f[sel]
    sd = 1.4826 * np.median(np.abs(f - np.median(f))) or 1.0
    best = (-1e9, 0.0, 0.0); snr_cat = np.nan
    half = 0.4 * T14_d
    for dP in dPs:
        ph = phase_dt(ts, tc, P + dP)
        for dt in dts:
            m = np.abs(ph - dt) < half
            n = m.sum()
            if n < 5: continue
            s = -fs[m].sum() / (sd * math.sqrt(n))
            if s > best[0]: best = (s, dt, dP)
            if dP == 0 and abs(dt) < 1e-12: snr_cat = s
    return P + best[2], tc + best[1], best[0], snr_cat, tc

def flatten(t, f, sec, mask, win_d, binmin=10.0):
    """Running-median trend (width win_d) computed on binmin-minute means with masked points excluded and
    interpolated over; returns f - trend. Segments are split at gaps longer than 0.2 d."""
    out = np.full(f.size, np.nan)
    gap = np.where(np.diff(t) > 0.2)[0]
    edges = np.concatenate([[0], gap + 1, [t.size]])
    bw = binmin / 1440.0; k = int(round(win_d / bw)) | 1
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a < 20: continue
        tt, ff, mm = t[a:b], f[a:b], mask[a:b]
        nb = int((tt[-1] - tt[0]) / bw) + 1
        ib = ((tt - tt[0]) / bw).astype(int)
        good = ~mm
        cnt = np.bincount(ib[good], minlength=nb); sm = np.bincount(ib[good], weights=ff[good], minlength=nb)
        have = cnt > 0
        if have.sum() < 5: continue
        y = np.interp(np.arange(nb), np.where(have)[0], sm[have] / cnt[have])
        kk = min(k, (nb // 2) * 2 - 1) if nb > 3 else 1
        tr = median_filter(y, size=max(kk, 1), mode="reflect")
        out[a:b] = ff - np.interp((tt - tt[0]) / bw, np.arange(nb) + 0.5, tr)
    return out

def robust_sigma(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if x.size else np.nan

def ld_coeffs(teff):
    if not np.isfinite(teff): return (0.38, 0.24)
    if teff < 4000: return (0.25, 0.35)
    if teff < 5000: return (0.45, 0.20)
    if teff < 6000: return (0.38, 0.24)
    if teff < 7000: return (0.30, 0.25)
    return (0.22, 0.25)

def planet_rows(tic):
    rows = []
    for _, r in planets_of(tic).iterrows():
        d = r.to_dict(); d["t0b"] = d["t0"] - BJD0; rows.append(d)
    return rows


# ---------------------------------------------------------------- amendment 6 (2026-12-11): TESS-era ephemerides
_toi = None; _perr = None
def toi_table():
    """ExoFOP TOI table (public CSV, cached in cat/exofop_toi.csv)."""
    global _toi
    if _toi is None:
        _toi = pd.read_csv(W + "/cat/exofop_toi.csv")
    return _toi

def cat_perr(name):
    global _perr
    if _perr is None:
        c = pd.read_csv(W + "/cat/pscomppars_transit.csv"); _perr = dict(zip(c.pl_name, c.pl_orbpererr1))
    v = _perr.get(name, np.nan)
    return float(v) if v == v else np.nan

def rows_with_toi(tic):
    """Catalogue planets of the star, each with its matching TOI ephemeris if one exists (period within 2%), plus
    TOIs of the star that match no catalogued planet and are not dispositioned as false alarm / false positive
    (these are only masked, never searched)."""
    rows = [x for x in planet_rows(tic) if np.isfinite(x["t0b"])]
    T = toi_table(); T = T[T["TIC ID"] == int(tic)]
    used = set()
    for r in rows:
        r["Perr"] = cat_perr(r["pl_name"]); r["P_cat"], r["t0b_cat"] = r["P"], r["t0b"]
        if len(T):
            d = (T["Period (days)"] - r["P"]).abs() / r["P"]
            i = d.idxmin()
            if d[i] < 0.02 and np.isfinite(T.loc[i, "Epoch (BJD)"]):
                r["P_toi"] = float(T.loc[i, "Period (days)"]); r["t0b_toi"] = float(T.loc[i, "Epoch (BJD)"]) - BJD0
                r["Perr_toi"] = float(T.loc[i, "Period (days) err"]) if np.isfinite(T.loc[i, "Period (days) err"]) else np.nan
                r["toi"] = str(T.loc[i, "TOI"]); used.add(i)
    extra = []
    for i, q in T.iterrows():
        if i in used or str(q["TFOPWG Disposition"]) in ("FA", "FP"): continue
        if not (np.isfinite(q["Period (days)"]) and q["Period (days)"] > 0 and np.isfinite(q["Epoch (BJD)"])): continue
        dur = q["Duration (hours)"] if np.isfinite(q["Duration (hours)"]) else 3.0
        extra.append(dict(pl_name="TOI-%s" % q["TOI"], P=float(q["Period (days)"]), t0b=float(q["Epoch (BJD)"]) - BJD0, T14_h=float(dur), toi_only=True))
    return rows, extra

def refine_best(t, f, r, T14_d):
    """Try the catalogue ephemeris and, if present, the TOI ephemeris; grid-refine each; return the better fold.
    Returns dict(P, t0, snr, source, refined)."""
    cands = [("catalogue", r["P_cat"], r["t0b_cat"], r.get("Perr"))]
    if "P_toi" in r: cands.append(("TOI", r["P_toi"], r["t0b_toi"], r.get("Perr_toi")))
    best = None
    for src, P, t0b, pe in cands:
        Pf, t0f, snr, snr_c, tc = refine_ephemeris(t, f, P, t0b, T14_d, Perr=pe)
        if best is None or snr > best["snr"]: best = dict(P=Pf, t0=t0f, snr=float(snr), source=src, P0=P, tc=tc)
    if best["snr"] >= 7: best["refined"] = True
    else:
        # too shallow to refine: prefer the TOI ephemeris (derived from TESS data) if there is one
        src, P, t0b, pe = cands[-1]
        tm = 0.5 * (t.min() + t.max()); tc = t0b + round((tm - t0b) / P) * P
        best = dict(P=P, t0=tc, snr=best["snr"], source=src, P0=P, tc=tc, refined=False)
    return best
