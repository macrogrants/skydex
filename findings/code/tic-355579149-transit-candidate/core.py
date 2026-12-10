"""Search core: box-least-squares on the QLP detrended flux and Lomb-Scargle on the systematics-removed flux.
All numbers that enter the selection are produced here. Thresholds live in CRITERIA.txt and 03_select.py."""
import numpy as np
from astropy.timeseries import BoxLeastSquares, LombScargle
BIN = 600.0 / 86400.0            # 10-minute bins for the search
PMIN, PMAX, NF = 0.25, 13.0, 12000
DURS = np.array([0.03, 0.06, 0.12, 0.24])
FREQ = np.linspace(1 / PMAX, 1 / PMIN, NF)
PER = 1 / FREQ
LS_FREQ = np.linspace(1 / 13.0, 1 / 0.05, 8000)
def binlc(t, f, width=BIN):
    k = np.floor((t - t[0]) / width).astype(int)
    u, inv, cnt = np.unique(k, return_inverse=True, return_counts=True)
    return np.bincount(inv, t) / cnt, np.bincount(inv, f) / cnt
def clean(t, f, sign=1):
    """Normalise to median 1, drop non-finite points and >6-MAD upward outliers. sign=-1 mirrors the flux about its median (control)."""
    m = np.isfinite(t) & np.isfinite(f)
    t, f = t[m], f[m].astype(float)
    if len(t) < 500: return None
    med = np.median(f)
    if not np.isfinite(med) or med <= 0: return None
    f = f / med
    if sign < 0: f = 2.0 - f
    mad = 1.4826 * np.median(np.abs(f - 1))
    if not mad > 0: return None
    k = f < 1 + 6 * mad
    return t[k], f[k], mad
def bls_one(t, f):
    """Returns dict of BLS statistics for dips in (t, f)."""
    tb, fb = binlc(t, f)
    dy = 1.4826 * np.median(np.abs(np.diff(fb))) / np.sqrt(2)   # white-noise error per 10-min bin from point-to-point scatter
    if not dy > 0: return None
    bls = BoxLeastSquares(tb, fb, dy=np.full(len(tb), dy))
    r = bls.power(PER, DURS, objective="snr")
    pw = r.power
    ok = np.isfinite(pw)
    if ok.sum() < 100: return None
    i = int(np.nanargmax(pw))
    # SDE on the SNR periodogram, with a running-median trend removed (window 301 periods)
    from scipy.ndimage import median_filter
    tr = median_filter(np.where(ok, pw, 0), 301, mode="nearest")
    res = pw - tr
    sde = (res[i] - np.nanmedian(res)) / (1.4826 * np.nanmedian(np.abs(res - np.nanmedian(res))) + 1e-12)
    P, dur, t0, depth, dsnr = float(PER[i]), float(r.duration[i]), float(r.transit_time[i]), float(r.depth[i]), float(r.depth_snr[i])
    # per-event bookkeeping on the binned light curve
    ph = ((tb - t0 + 0.5 * P) % P) / P - 0.5
    ep = np.round((tb - t0) / P).astype(int)
    intr = np.abs(ph) * P < 0.5 * dur
    oot = (np.abs(ph) * P > dur) & (np.abs(np.abs(ph) - 0.5) * P > dur)
    base = np.median(fb[oot]) if oot.sum() > 20 else 1.0
    sig = 1.4826 * np.median(np.abs(fb[oot] - base)) if oot.sum() > 20 else np.nan
    evs = [e for e in np.unique(ep[intr]) if (intr & (ep == e)).sum() >= 3]
    dep = {int(e): float(base - np.mean(fb[intr & (ep == e)])) for e in evs}
    err = {int(e): float(sig / np.sqrt((intr & (ep == e)).sum())) for e in evs}
    odd = [e for e in evs if e % 2]; even = [e for e in evs if not e % 2]
    def wm(es):
        if not es: return np.nan, np.nan
        w = np.array([1 / err[e] ** 2 for e in es]); d = np.array([dep[e] for e in es])
        return float((w * d).sum() / w.sum()), float(1 / np.sqrt(w.sum()))
    do, eo = wm(odd); de, ee = wm(even)
    tmid = 0.5 * (tb[0] + tb[-1])
    d1, e1 = wm([e for e in evs if t0 + e * P < tmid]); d2, e2 = wm([e for e in evs if t0 + e * P >= tmid])
    # secondary at phase 0.5
    sec = np.abs(np.abs(ph) - 0.5) * P < 0.5 * dur
    dsec = float(base - np.mean(fb[sec])) if sec.sum() >= 3 else np.nan
    esec = float(sig / np.sqrt(sec.sum())) if sec.sum() >= 3 else np.nan
    return dict(P=P, dur=dur, t0=t0, depth=depth, dsnr=dsnr, sde=float(sde), nev=len(evs), sig=float(sig),
                d_odd=do, e_odd=eo, d_even=de, e_even=ee, d_h1=d1, e_h1=e1, d_h2=d2, e_h2=e2, d_sec=dsec, e_sec=esec,
                min_ev_depth=float(min(dep.values())) if dep else np.nan)
def ls_one(t, f):
    """Lomb-Scargle on 10-min bins after removing a per-orbit linear trend; plus the peak in each half of the sector."""
    tb, fb = binlc(t, f)
    gap = np.argmax(np.diff(tb)); halves = [np.arange(len(tb)) <= gap, np.arange(len(tb)) > gap]
    if min(h.sum() for h in halves) < 200: halves = [tb < np.median(tb), tb >= np.median(tb)]
    fb = fb.copy()
    for h in halves:
        fb[h] -= np.polyval(np.polyfit(tb[h] - tb[h].mean(), fb[h], 1), tb[h] - tb[h].mean()) - 1
    ls = LombScargle(tb, fb)
    pw = ls.power(LS_FREQ, method="fast")
    i = int(np.argmax(pw)); fbest = LS_FREQ[i]
    th = ls.model_parameters(fbest)
    amp = float(np.hypot(th[1], th[2]))
    hp = []
    for h in halves:
        m = LS_FREQ > 1.5 / (tb[h][-1] - tb[h][0])
        ph_ = LombScargle(tb[h], fb[h]).power(LS_FREQ[m], method="fast")
        hp.append((float(1 / LS_FREQ[m][np.argmax(ph_)]), float(ph_.max())))
    return dict(ls_P=float(1 / fbest), ls_pow=float(pw[i]), ls_amp=amp, ls_P1=hp[0][0], ls_pow1=hp[0][1], ls_P2=hp[1][0], ls_pow2=hp[1][1],
                rms=float(np.std(fb)))
