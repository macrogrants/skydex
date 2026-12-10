"""Light-curve handling and transit statistics for the K/M-dwarf search. Sign-symmetric: the control is the same
code on -flux."""
import io, numpy as np, requests, warnings
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter
warnings.filterwarnings("ignore")
UA = {"User-Agent": "python-requests (tess-search)"}
DURS = np.array([0.02, 0.03, 0.045, 0.07, 0.10, 0.15])
PMIN = 0.6; EDGE = 0.3; WIN = 1.0; BIN = 10.0 / 1440
import json, os
MASK = json.load(open("sysmask.json"))["windows"] if os.path.exists("sysmask.json") else None   # per-camera bad-time windows (02_sysmask.py)

def url(tic, sector):
    s = "%016d" % int(tic)
    return "https://archive.stsci.edu/hlsps/qlp/s%04d/%s/%s/%s/%s/hlsp_qlp_tess_ffi_s%04d-%s_tess_v01_llc.fits" % (sector, s[0:4], s[4:8], s[8:12], s[12:16], sector, s)

def fetch(sess, u, tries=3):
    for i in range(tries):
        try:
            r = sess.get(u, headers=UA, timeout=60)
            if r.status_code == 200: return r.content
            if r.status_code == 404: return None
        except Exception: pass
    return None

def read_lc(raw):
    with fits.open(io.BytesIO(raw)) as h:
        d = h[1].data; cols = d.columns.names; cam = str(h[0].header.get("CAMERA", ""))
        t = np.array(d["TIME"], float); q = np.array(d["QUALITY"]) if "QUALITY" in cols else np.zeros(len(t), int)
        for c in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX", "DET_FLUX"):
            if c in cols: f = np.array(d[c], float); break
        else: return None
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    if MASK is not None:
        for a, b in MASK.get(cam, []): ok &= ~((t >= a) & (t < b))
    t, f = t[ok], f[ok]
    if len(t) < 100: return None
    med = np.nanmedian(f)
    if not med > 0: return None
    return t, f / med

def detrend(t, f):
    T, Y = [], []
    brk = np.where(np.diff(t) > 0.5)[0] + 1
    for ts, fs in zip(np.split(t, brk), np.split(f, brk)):
        if len(ts) < 50 or ts[-1] - ts[0] < 3 * EDGE: continue
        dt = np.median(np.diff(ts)); w = int(round(WIN / dt)) | 1
        y = fs / median_filter(fs, size=w, mode="nearest") - 1.0
        k = (ts > ts[0] + EDGE) & (ts < ts[-1] - EDGE); ts, y = ts[k], y[k]
        if dt < 0.8 * BIN:
            b = np.floor((ts - ts[0]) / BIN).astype(int); u, inv, cnt = np.unique(b, return_inverse=True, return_counts=True)
            ts = np.bincount(inv, ts) / cnt; y = np.bincount(inv, y) / cnt
        T.append(ts); Y.append(y)
    if not T: return np.array([]), np.array([])
    return np.concatenate(T), np.concatenate(Y)

def rsig(y): return 1.4826 * np.median(np.abs(y - np.median(y)))

def box(t, y, P, t0, dur, sel=None):
    """Depth of the box against the 2.5-duration shoulders. Returns depth, error, n in box."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    k = np.ones(len(t), bool) if sel is None else sel
    inn = k & (np.abs(ph) < 0.4 * dur); out = k & (np.abs(ph) > 0.75 * dur) & (np.abs(ph) < 2.5 * dur)
    if inn.sum() < 2 or out.sum() < 4: return np.nan, np.nan, int(inn.sum())
    d = np.mean(y[out]) - np.mean(y[inn]); e = rsig(y[out]) * np.sqrt(1.0 / inn.sum() + 1.0 / out.sum())
    return float(d), float(max(e, 1e-7)), int(inn.sum())

def stats(t, y, sig):
    """Coarse BLS, refine, and every statistic the criteria need. One sign."""
    span = t[-1] - t[0]
    if span < 4 * PMIN: return None
    per = 1.0 / np.arange(2.0 / span, 1.0 / PMIN, 2.0 * 0.045 / span ** 2)[::-1]
    bls = BoxLeastSquares(t, y, dy=np.full(len(t), sig))
    r = bls.power(per, DURS, objective="likelihood"); i = int(np.argmax(r.power)); pw = r.power
    sde = float((pw[i] - np.median(pw)) / (1.4826 * np.median(np.abs(pw - np.median(pw))) + 1e-30))
    P, dur = float(r.period[i]), float(r.duration[i])
    g = np.arange(P * 0.995, P * 1.005, max(0.1 * dur * P / span, P * 2e-6))
    r2 = bls.power(g, np.unique(np.clip(np.array([0.7, 1.0, 1.4]) * dur, 0.015, 0.2)), objective="likelihood"); j = int(np.argmax(r2.power))
    P, t0, dur = float(r2.period[j]), float(r2.transit_time[j]), float(r2.duration[j])
    o = dict(P=P, t0=t0, dur=dur, sde=sde, depth_bls=float(r2.depth[j]), snr_bls=float(r2.depth_snr[j]))
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P; ep = np.round((t - t0) / P).astype(int)
    d, e, n = box(t, y, P, t0, dur); o.update(depth=d, err=e, snr=(d / e if e == e else 0.0), nin=n)
    inn = np.abs(ph) < 0.5 * dur
    u, c = np.unique(ep[inn], return_counts=True); o["nep3"] = int(np.sum(c >= 3))
    eps = []
    for x in u:
        dd, ee, nn = box(t, y, P, t0, dur, ep == x)
        if dd == dd: eps.append((int(x), dd, ee))
    o["nep_meas"] = len(eps)
    if eps:
        s2 = np.array([(a / b) ** 2 if a > 0 else 0 for _, a, b in eps])
        o["frac_ep_1p5"] = float(np.mean([a / b > 1.5 for _, a, b in eps])); o["max_share"] = float(s2.max() / s2.sum()) if s2.sum() > 0 else 1.0
    for nm, par in (("odd", 1), ("even", 0)):
        dd, ee, nn = box(t, y, P, t0, dur, (ep % 2) == par); o["d_" + nm], o["e_" + nm] = dd, ee
    best = (0.0, np.nan, np.nan)
    for p2 in np.arange(0.2, 0.801, max(0.25 * dur / P, 0.002)):
        dd, ee, nn = box(t, y, P, t0 + p2 * P, dur)
        if nn >= 2 and dd == dd and dd / ee > best[0]: best = (dd / ee, dd, float(p2))
    o["sec_snr"], o["sec_depth"], o["sec_phase"] = best
    w = dur / P; oot = np.abs(ph / P) > 1.25 * w; nb = 50; b = np.floor((ph / P + 0.5) * nb).astype(int).clip(0, nb - 1)
    med = [np.median(y[oot & (b == k)]) for k in range(nb) if np.sum(oot & (b == k)) >= 5]
    a = float(np.percentile(med, 95) - np.percentile(med, 5)) if len(med) >= 10 else np.nan
    o["oot_range"] = a; o["shape"] = float(d / a) if a > 0 and d == d else np.nan
    return o
