
"""Single-dip (exocomet-style) search for TESS light curves.
Steps: quality==0 PDCSAP -> 30-min bins -> divide 2.5-d running median ->
prewhiten periodic signals (Lomb-Scargle, P < 5 d) -> drop flares (>5 MAD up)
and 1 d next to gaps -> moving-average search for the single most significant
dip (widths 0.1-2.5 d; noise = robust scatter of window means) -> symmetric vs
skew-Gaussian fit (positive skew = fast ingress, slow egress) -> repeat check
(second-best dip after masking the first).
"""
import numpy as np
from astropy.io import fits
from astropy.timeseries import LombScargle
from scipy.optimize import curve_fit
from scipy.special import ndtr
import pandas as pd

WIDTHS = np.array([0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5])
DT = 1/48
ASYM_MIN_SNR = 6.0

def load_lc(path):
    with fits.open(path, memmap=False) as h:
        d = h[1].data; hdr = h[0].header
        t = np.array(d["TIME"], float); f = np.array(d["PDCSAP_FLUX"], float); q = np.array(d["QUALITY"])
        meta = dict(tic=hdr.get("TICID"), sector=hdr.get("SECTOR"), tmag=hdr.get("TESSMAG"), teff=hdr.get("TEFF"),
                    rad=hdr.get("RADIUS"), cam=hdr.get("CAMERA"), ccd=hdr.get("CCD"))
        dumps = t[(q & 32) > 0]
    m = np.isfinite(t) & np.isfinite(f) & (q == 0)
    if m.sum() < 50: return t[m], f[m], meta, dumps
    return t[m], f[m]/np.nanmedian(f[m]), meta, dumps

def bin_lc(t, f, dt=DT):
    edges = np.arange(t.min(), t.max()+dt, dt)
    idx = np.digitize(t, edges)
    cnt = np.bincount(idx); s = np.bincount(idx, f); st = np.bincount(idx, t)
    ok = cnt > 0
    return st[ok]/cnt[ok], s[ok]/cnt[ok]

def running_median(t, f, win=2.5):
    s = pd.Series(f, index=pd.to_timedelta(t, unit="D"))
    return s.rolling(pd.Timedelta(days=win), center=True, min_periods=1).median().to_numpy()

def edge_mask(t, gap=0.5, pad=1.0):
    dt = np.diff(t)
    starts = np.concatenate([[t[0]], t[1:][dt > gap]]); ends = np.concatenate([t[:-1][dt > gap], [t[-1]]])
    m = np.ones(len(t), bool)
    for s in starts: m &= ~((t >= s) & (t < s+pad))
    for e in ends: m &= ~((t > e-pad) & (t <= e))
    return m

def prewhiten(t, r, fitmask=None, nmax=8, fap=1e-4, pmin=0.042, pmax=5.0):
    """Remove up to nmax significant sinusoids (periods pmin-pmax d), fitted only on points where
    fitmask is True (so a candidate dip is not absorbed), subtracted everywhere."""
    if fitmask is None: fitmask = np.ones(len(t), bool)
    y = r.copy(); n = 0; p_top = np.nan; amp = 0.0
    fmin, fmax = 1/pmax, 1/pmin
    for _ in range(nmax):
        ls = LombScargle(t[fitmask], y[fitmask])
        fr, pw = ls.autopower(minimum_frequency=fmin, maximum_frequency=fmax, samples_per_peak=5)
        i = np.argmax(pw)
        if ls.false_alarm_probability(pw[i], minimum_frequency=fmin, maximum_frequency=fmax) > fap: break
        model = ls.model(t, fr[i])
        if n == 0: p_top = 1/fr[i]; amp = 0.5*(model.max()-model.min())
        y = y - model + np.mean(model[fitmask]); n += 1
    return y, n, p_top, amp

def prepare(t, f):
    tb, fb = bin_lc(t, f)
    r0 = fb/running_median(tb, fb)
    em = edge_mask(tb)
    mad0 = 1.4826*np.median(np.abs(r0-np.median(r0)))
    k0 = (r0 < 1+5*mad0) & em
    ev0 = dip_search(tb[k0], r0[k0])                 # strongest dip before removing variability
    fitmask = np.ones(len(tb), bool)
    if ev0 is not None:
        fitmask &= np.abs(tb-ev0["tc"]) > max(ev0["width"], 0.5)   # protect it from the sinusoid fit
    r, nsin, ptop, amp = prewhiten(tb, r0, fitmask)
    mad = 1.4826*np.median(np.abs(r-np.median(r)))
    keep = (r < 1+5*mad) & em
    return tb[keep], r[keep], dict(n_sin=nsin, p_top=ptop, amp_top=amp, mad=mad)

def dip_search(t, r, widths=WIDTHS, min_cov=0.7):
    cs = np.concatenate([[0], np.cumsum(r-1)])
    best = None
    for w in widths:
        lo = np.searchsorted(t, t-w/2); hi = np.searchsorted(t, t+w/2)
        n = hi-lo; ok = n >= min_cov*w/DT
        if ok.sum() < 20: continue
        mm = (cs[hi]-cs[lo])[ok]/n[ok]
        s = 1.4826*np.median(np.abs(mm-np.median(mm)))
        if not s > 0: continue
        snr = -(mm-np.median(mm))/s
        i = np.argmax(snr)
        if best is None or snr[i] > best["snr"]:
            best = dict(snr=float(snr[i]), width=float(w), tc=float(t[ok][i]), depth=float(-mm[i]+np.median(mm)))
    return best

def _sym(t, a, mu, s, c): return c - a*np.exp(-0.5*((t-mu)/s)**2)
def _skw(t, a, mu, s, k, c):
    z = (t-mu)/s; p = np.exp(-0.5*z*z)*ndtr(k*z)      # skew-normal shape (unnormalised)
    pm = p.max()
    return c - a*p/pm if pm > 0 else np.full_like(t, c)

def asym(t, r, ev, mad):
    w = ev["width"]; m = np.abs(t-ev["tc"]) < max(3*w, 1.0)
    tt, rr = t[m], r[m]
    out = dict(skew=np.nan, dchi2=np.nan)
    if len(tt) < 15: return out
    try:
        p1, _ = curve_fit(_sym, tt, rr, p0=[ev["depth"], ev["tc"], w/3, 1], maxfev=5000)
        c1 = np.sum(((rr-_sym(tt, *p1))/mad)**2)
    except Exception: return out
    best = None
    for k0 in (-3, 3):
        try:
            p2, _ = curve_fit(_skw, tt, rr, p0=[ev["depth"], ev["tc"], w/2, k0, 1], maxfev=8000)
            c2 = np.sum(((rr-_skw(tt, *p2))/mad)**2)
            if best is None or c2 < best[1]: best = (p2, c2)
        except Exception: pass
    if best is None: return out
    return dict(skew=float(best[0][3]), dchi2=float(c1-best[1]))

def analyse(path):
    t, f, meta, dumps = load_lc(path)
    if len(t) < 500: return dict(meta, error="too few points")
    tb, r, info = prepare(t, f)
    ev = dip_search(tb, r)
    if ev is None: return dict(meta, error="no search")
    if ev["snr"] >= ASYM_MIN_SNR: ev.update(asym(tb, r, ev, info["mad"]))   # shape fit only for candidates
    else: ev.update(skew=np.nan, dchi2=np.nan)
    keep = np.abs(tb-ev["tc"]) > max(ev["width"], 0.3)
    ev2 = dip_search(tb[keep], r[keep])
    ev["rep_snr"] = ev2["snr"]/ev["snr"] if ev2 else np.nan
    ev["dist_dump"] = float(np.min(np.abs(dumps-ev["tc"]))) if len(dumps) else np.inf
    ev.update(info); ev.update(meta)
    return ev
