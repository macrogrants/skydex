"""Light-curve loading, detrending and search statistics shared by the search and vetting scripts.
The search is sign-symmetric by construction: the control is the same code run on -flux."""
import io, numpy as np, requests, warnings
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares
from scipy.ndimage import median_filter
warnings.filterwarnings("ignore")
UA = {"User-Agent": "python-requests (tess-eb-search)"}
BASE = "https://archive.stsci.edu/hlsps/"
DURS = np.array([0.06, 0.10, 0.16, 0.25, 0.35])      # trial box durations, days
PMIN, PMAX = 0.6, 30.0
EDGE = 0.3      # days trimmed at each end of every continuous segment
WIN = 1.0       # running-median window, days
BIN = 0.5 / 24  # common cadence after binning, days

def url_of(datauri):
    return BASE + datauri.split("mast:HLSP/")[1]

def fetch(sess, datauri, tries=3):
    for i in range(tries):
        try:
            r = sess.get(url_of(datauri), headers=UA, timeout=60)
            if r.status_code == 200:
                return r.content
            if r.status_code == 404:
                return None
        except Exception:
            pass
    return None

def read_lc(raw):
    """Return (time BTJD, raw flux normalised to median 1, flux column name) for QLP / TESS-SPOC / SPOC files."""
    with fits.open(io.BytesIO(raw)) as h:
        d = h[1].data; cols = d.columns.names
        t = np.array(d["TIME"], float)
        q = np.array(d["QUALITY"]) if "QUALITY" in cols else np.zeros(len(t), int)
        for c in ("SAP_FLUX", "PDCSAP_FLUX", "KSPSAP_FLUX", "DET_FLUX"):
            if c in cols:
                f = np.array(d[c], float); break
        else:
            return None
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    t, f = t[ok], f[ok]
    if len(t) < 100: return None
    med = np.nanmedian(f)
    if not med > 0: return None
    return t, f / med, c

def detrend(t, f):
    """Split at gaps > 0.5 d, trim segment edges, divide by a running median, bin to 30 min.
    Returns time, fractional residual."""
    T, Y = [], []
    brk = np.where(np.diff(t) > 0.5)[0] + 1
    for ts, fs in zip(np.split(t, brk), np.split(f, brk)):
        if len(ts) < 50 or ts[-1] - ts[0] < 3 * EDGE: continue
        dt = np.median(np.diff(ts))
        w = int(round(WIN / dt)) | 1
        tr = median_filter(fs, size=w, mode="nearest")
        y = fs / tr - 1.0
        k = (ts > ts[0] + EDGE) & (ts < ts[-1] - EDGE)
        ts, y = ts[k], y[k]
        if dt < 0.8 * BIN:                      # bin faster cadences to 30 min
            b = np.floor((ts - ts[0]) / BIN).astype(int)
            u, inv, cnt = np.unique(b, return_inverse=True, return_counts=True)
            ts = np.bincount(inv, ts) / cnt; y = np.bincount(inv, y) / cnt
        T.append(ts); Y.append(y)
    if not T: return np.array([]), np.array([])
    return np.concatenate(T), np.concatenate(Y)

def robust_sigma(y):
    return 1.4826 * np.median(np.abs(y - np.median(y)))

def n_events(t, t0, P, dur):
    """Number of distinct eclipse epochs with >= 2 points inside the box."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    inn = np.abs(ph) < 0.5 * dur
    ep = np.round((t[inn] - t0) / P).astype(int)
    u, c = np.unique(ep, return_counts=True)
    return int(np.sum(c >= 2))

def bls_peak(t, y, sig, periods):
    bls = BoxLeastSquares(t, y, dy=np.full(len(t), sig))
    durs = DURS[DURS < 0.5 * periods.min()] if periods.min() < 2 * DURS.max() else DURS
    r = bls.power(periods, durs, objective="likelihood")
    i = int(np.argmax(r.power))
    pw = r.power
    sde = float((pw[i] - np.median(pw)) / (1.4826 * np.median(np.abs(pw - np.median(pw))) + 1e-30)) if len(pw) > 20 else 0.0
    P, t0, du = float(r.period[i]), float(r.transit_time[i]), float(r.duration[i])
    return dict(P=P, t0=t0, dur=du, depth=float(r.depth[i]), snr=float(r.depth_snr[i]), sde=sde,
                ntr=n_events(t, t0, P, du))

def period_grid(span, pmin=PMIN, pmax=PMAX, ff=3.0):
    pmax = min(pmax, span / 2.0)
    if pmax <= pmin: return None
    df = ff * DURS.min() / span ** 2
    return 1.0 / np.arange(1.0 / pmax, 1.0 / pmin, df)[::-1]

def chunks(t, maxspan=60.0):
    """Group the time series into runs of contiguous data no longer than maxspan days (about two sectors)."""
    out = []; s = 0
    for i in range(1, len(t) + 1):
        if i == len(t) or t[i] - t[i - 1] > 5.0 or t[i] - t[s] > maxspan:
            if i - s > 300: out.append(slice(s, i))
            s = i
    return out

def gaia_grid(Pg, Perr, span, dur=0.1, nmax=400):
    """Periods around the Gaia period (+-3 sigma, floor 0.2 per cent), fine enough that the phase drift
    across the data span stays under dur/4 per step."""
    half = max(3 * (Perr if np.isfinite(Perr) and Perr > 0 else 0), 0.002 * Pg)
    step = max(0.25 * dur * Pg / max(span, Pg), 2 * half / nmax)
    return np.arange(Pg - half, Pg + half + step, step)

def search_one(t, y, Pg=None, Perr=np.nan, nchunk=2):
    """Blind chunked BLS plus a fold near the Gaia period, half and double. One sign only."""
    sig = robust_sigma(y)
    best = None
    ch = sorted(chunks(t), key=lambda s: -(s.stop - s.start))[:nchunk]
    for s in ch:
        tt, yy = t[s], y[s]
        g = period_grid(tt[-1] - tt[0])
        if g is None: continue
        r = bls_peak(tt, yy, sig, g)
        if best is None or r["snr"] > best["snr"]: best = r
    gbest = None
    if Pg is not None and len(t) > 300:
        span = t[-1] - t[0]
        for fac in (0.5, 1.0, 2.0):
            P0 = Pg * fac
            if P0 < PMIN or P0 > span: continue
            r = bls_peak(t, y, sig, gaia_grid(P0, Perr * fac, span))
            r["fac"] = fac
            if gbest is None or r["snr"] > gbest["snr"]: gbest = r
    # isolated dips: runs of >= 3 consecutive 30-min points below -4 sigma
    low = y < -4 * sig
    run = 0; ev = []
    for i in range(len(y)):
        if low[i] and (run == 0 or t[i] - t[i - 1] < 0.05): run += 1
        else:
            if run >= 3: ev.append((float(t[i - 1 - run // 2]), float(y[i - run:i].min())))
            run = 1 if low[i] else 0
    if run >= 3: ev.append((float(t[len(y) - 1 - run // 2]), float(y[len(y) - run:].min())))
    return dict(sig=float(sig), bls=best, gaia=gbest, ndip=len(ev), dips=ev[:20])
