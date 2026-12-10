"""Step 6: per-candidate vetting. For each row of an input CSV (tic, source_id, ra, dec, P, t0, dur):
  * all QLP sectors (cap NQ) -> refined ephemeris, depth, odd/even, split-half, per-epoch consistency, secondary
  * SPOC-family light curves (TESS-SPOC FFI and/or SPOC 2-min) -> the same box measured in an independent reduction
  * TESSCut difference image (out-of-eclipse minus in-eclipse) -> where on the sky the dimming happens
Usage: 06_vet.py cands.csv out.csv [nthreads] [diff]"""
import sys, os, csv, json, glob, time, collections, numpy as np, requests, warnings
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lc
from astropy.timeseries import BoxLeastSquares
warnings.filterwarnings("ignore")
NQ, NS = 24, 16
SIGN = -1.0 if os.environ.get("INVERT") == "1" else 1.0     # INVERT=1: vet the sign-flipped control hits the same way
PIX = 21.0

def box_depth(t, y, P, t0, dur, sel=None):
    """Depth of the box relative to the local out-of-box level (0.75-2.5 durations either side), and its error."""
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    ep = np.round((t - t0) / P).astype(int)
    inn = np.abs(ph) < 0.4 * dur
    out = (np.abs(ph) > 0.75 * dur) & (np.abs(ph) < 2.5 * dur)
    if sel is not None:
        k = sel(ep); inn &= k; out &= k
    if inn.sum() < 3 or out.sum() < 6: return np.nan, np.nan, 0
    d = np.mean(y[out]) - np.mean(y[inn])
    s = lc.robust_sigma(y[out])
    e = s * np.sqrt(1.0 / inn.sum() + 1.0 / out.sum())
    return float(d), float(e), int(len(np.unique(ep[inn])))

def epoch_depths(t, y, P, t0, dur):
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P
    ep = np.round((t - t0) / P).astype(int)
    res = []
    for e in np.unique(ep[np.abs(ph) < 0.4 * dur]):
        k = ep == e
        inn = k & (np.abs(ph) < 0.4 * dur); out = k & (np.abs(ph) > 0.75 * dur) & (np.abs(ph) < 2.5 * dur)
        if inn.sum() < 2 or out.sum() < 4: continue
        d = np.mean(y[out]) - np.mean(y[inn]); s = lc.robust_sigma(y[out]) * np.sqrt(1.0 / inn.sum() + 1.0 / out.sum())
        res.append((int(e), float(d), float(max(s, 1e-6))))
    return res

def load(sess, uris, cap):
    uris = sorted(uris)[:cap]
    with ThreadPoolExecutor(3) as ex:
        raws = list(ex.map(lambda u: lc.fetch(sess, u[1]), uris))
    T, Y, S, R = [], [], [], []
    for (s, u), raw in zip(uris, raws):
        if raw is None: continue
        r = lc.read_lc(raw)
        if r is None: continue
        t, y = lc.detrend(r[0], r[1])
        if len(t) < 100: continue
        T.append(t); Y.append(y); S.append(s); R.append((s, float(t[0]), float(t[-1])))
    if not T: return np.array([]), np.array([]), [], []
    t = np.concatenate(T); y = SIGN * np.concatenate(Y); o = np.argsort(t)
    return t[o], y[o], S, R

def refine(t, y, P, t0, dur):
    """Fine BLS within +-1 per cent of P on the whole data set."""
    span = t[-1] - t[0]
    step = 0.1 * dur * P / max(span, P)
    grid = np.arange(P * 0.99, P * 1.01, max(step, P * 2e-6))
    if len(grid) > 40000: grid = np.linspace(P * 0.99, P * 1.01, 40000)
    sig = lc.robust_sigma(y)
    bls = BoxLeastSquares(t, y, dy=np.full(len(t), sig))
    durs = np.unique(np.clip(np.array([0.6, 0.8, 1.0, 1.3, 1.7]) * dur, 0.04, 0.45 * P))
    r = bls.power(grid, durs, objective="likelihood"); i = int(np.argmax(r.power))
    return float(r.period[i]), float(r.transit_time[i]), float(r.duration[i]), float(r.depth_snr[i])

def secondary(t, y, P, t0, dur):
    """Deepest box of the same duration at any other phase (0.15..0.85)."""
    best = (0.0, np.nan, np.nan)
    for ph in np.arange(0.15, 0.851, max(0.25 * dur / P, 0.002)):
        d, e, n = box_depth(t, y, P, t0 + ph * P, dur)
        if n >= 2 and np.isfinite(d) and d / e > best[0]: best = (d / e, d, ph)
    return best

def diffimage(ra, dec, sector, P, t0, dur, tic, outdir):
    from astroquery.mast import Tesscut
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    from astropy.wcs import WCS
    d = os.path.join(outdir, str(tic)); os.makedirs(d, exist_ok=True)
    ex = glob.glob(os.path.join(d, f"tess-s{sector:04d}-*_astrocut.fits"))
    if not ex:
        man = Tesscut.download_cutouts(coordinates=SkyCoord(ra, dec, unit="deg"), size=15, sector=sector, path=d)
        ex = [str(man["Local Path"][0])]
    with fits.open(ex[0]) as h:
        D = h[1].data; w = WCS(h[2].header); t = np.array(D["TIME"], float); F = np.array(D["FLUX"], float); q = np.array(D["QUALITY"])
        x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]
    ok = (q == 0) & np.isfinite(t) & np.isfinite(F).all(axis=(1, 2))
    t, F = t[ok], F[ok]
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P; ep = np.round((t - t0) / P).astype(int)
    inn = np.abs(ph) < 0.3 * dur
    pre = (ph < -0.75 * dur) & (ph > -2.0 * dur); post = (ph > 0.75 * dur) & (ph < 2.0 * dur)
    # use only epochs that have in-eclipse frames and both shoulders
    good = [e for e in np.unique(ep[inn]) if (pre & (ep == e)).sum() >= 2 and (post & (ep == e)).sum() >= 2]
    k = np.isin(ep, good)
    if not good or (inn & k).sum() < 2: return dict(di_status="no_usable_epoch")
    diff = 0.5 * (np.mean(F[pre & k], axis=0) + np.mean(F[post & k], axis=0)) - np.mean(F[inn & k], axis=0)
    null = np.mean(F[pre & k], axis=0) - np.mean(F[post & k], axis=0)
    noise = 1.4826 * np.median(np.abs(null - np.median(null))) + 1e-9
    sub = diff[3:12, 3:12]; yi, xi = np.unravel_index(np.argmax(sub), sub.shape); yi += 3; xi += 3
    yy, xx = np.mgrid[yi - 2:yi + 3, xi - 2:xi + 3]; s = np.clip(diff[yi - 2:yi + 3, xi - 2:xi + 3], 0, None)
    cx, cy = float((s * xx).sum() / s.sum()), float((s * yy).sum() / s.sum())
    off = float(np.hypot(cx - x0, cy - y0))
    # simple 3x3 aperture light curve on the target pixel = third reduction
    xi0, yi0 = int(round(x0)), int(round(y0))
    ap = F[:, yi0 - 1:yi0 + 2, xi0 - 1:xi0 + 2].sum(axis=(1, 2))
    bkg = np.median(np.concatenate([F[:, :2, :].reshape(len(t), -1), F[:, -2:, :].reshape(len(t), -1)], axis=1), axis=1)
    apf = ap - 9 * bkg
    tt, yy2 = lc.detrend(t, apf / np.median(apf))
    d3, e3, n3 = box_depth(tt, yy2, P, t0, dur) if len(tt) > 50 else (np.nan, np.nan, 0)
    np.save(os.path.join(d, f"diff_s{sector:04d}.npy"), np.array([diff, null, np.mean(F[(pre | post) & k], axis=0)]))
    return dict(di_status="ok", di_sector=sector, di_epochs=len(good), di_n_in=int((inn & k).sum()), di_off_pix=round(off, 2), di_off_arcsec=round(off * PIX, 1),
                di_peak_snr=round(float(diff[yi, xi] / noise), 1), di_peak_at_target=int(abs(xi - x0) <= 1.0 and abs(yi - y0) <= 1.0),
                cut_depth=d3, cut_err=e3)

def vet(c, prod, outdir="tesscut"):
    sess = requests.Session()
    tic = c["tic"]; P, t0, dur = float(c["P"]), float(c["t0"]), float(c["dur"])
    o = dict(tic=tic, source_id=c["source_id"], P_in=P)
    try:
        t, y, sq, rng = load(sess, prod[tic]["QLP"], NQ)
        o["qlp_sectors"] = " ".join(map(str, sq))
        if len(t) < 300: o["status"] = "no_qlp"; return o
        P, t0, dur, snr = refine(t, y, P, t0, dur)
        # the blind BLS can lock onto a sub-multiple: test P x (1,2,3,4) at every epoch offset and keep the
        # shortest period at which >= 80 per cent of measurable epochs show a > 3 sigma dip
        o["P_bls"] = P; o["P_mult"] = 1
        e0 = epoch_depths(t, y, P, t0, dur)
        f0 = np.mean([x[1] / x[2] > 3 for x in e0]) if e0 else 0
        if f0 < 0.8:
            pick = None
            for m in (2, 3, 4):
                for j in range(m):
                    ee_ = epoch_depths(t, y, m * P, t0 + j * P, dur)
                    if len(ee_) < 2: continue
                    f = np.mean([x[1] / x[2] > 3 for x in ee_])
                    if f >= 0.8 and (pick is None or len(ee_) > pick[2]) and (pick is None or m == pick[0]): pick = (m, j, len(ee_))
                if pick: break
            if pick: P, t0 = pick[0] * P, t0 + pick[1] * P; o["P_mult"] = pick[0]
        d, e, n = box_depth(t, y, P, t0, dur)
        do, eo, no = box_depth(t, y, P, t0, dur, lambda ep: ep % 2 == 1)
        de, ee, ne = box_depth(t, y, P, t0, dur, lambda ep: ep % 2 == 0)
        eps = epoch_depths(t, y, P, t0, dur)
        med = np.median([x[0] for x in eps]) if eps else 0
        d1, e1, n1 = box_depth(t, y, P, t0, dur, lambda ep: ep <= med)
        d2, e2, n2 = box_depth(t, y, P, t0, dur, lambda ep: ep > med)
        ssnr, sd, sph = secondary(t, y, P, t0, dur)
        o.update(P=P, t0=t0, dur=dur, bls_snr=snr, depth=d, depth_err=e, n_epochs=n, depth_odd=do, err_odd=eo, n_odd=no, depth_even=de, err_even=ee, n_even=ne,
                 depth_h1=d1, err_h1=e1, n_h1=n1, depth_h2=d2, err_h2=e2, n_h2=n2,
                 n_ep_meas=len(eps), n_ep_3sig=int(sum(1 for x in eps if x[1] / x[2] > 3)), sec_snr=ssnr, sec_depth=sd, sec_phase=sph,
                 sigma_30min=lc.robust_sigma(y), t_first=float(t[0]), t_last=float(t[-1]))
        uris = prod[tic]["TESS-SPOC"] + prod[tic]["SPOC"]
        ts, ys, ss, _ = load(sess, uris, NS) if uris else (np.array([]), np.array([]), [], [])
        o["spoc_sectors"] = " ".join(map(str, sorted(set(ss))))
        if len(ts) > 200:
            dS, eS, nS = box_depth(ts, ys, P, t0, dur)
            o.update(spoc_depth=dS, spoc_err=eS, spoc_epochs=nS)
        # sector with the most measured eclipse epochs, for the difference image
        ep_t = [t0 + x[0] * P for x in eps]
        cnt = sorted(((sum(1 for x in ep_t if a <= x <= b), -s_) for s_, a, b in rng), reverse=True)
        o["di_sector_pick"] = -cnt[0][1] if cnt else ""
        o["status"] = "ok"
    except Exception as ex:
        o["status"] = "error"; o["err"] = repr(ex)[:200]
    return o

if __name__ == "__main__":
    cands = list(csv.DictReader(open(sys.argv[1])))
    want = {c["tic"] for c in cands}
    prod = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(open("products.csv")):
        if r["tic"] in want: prod[r["tic"]][r["provenance"]].append((int(r["sector"]), r["uri"]))
    nth = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    if len(sys.argv) > 4 and sys.argv[4] == "diff":
        # difference-image mode: input rows are vetted rows (need ra, dec, P, t0, dur, di_sector_pick)
        def run(c):
            o = dict(tic=c["tic"])
            for k in range(2):
                try:
                    o.update(diffimage(float(c["ra"]), float(c["dec"]), int(float(c["di_sector_pick"])), float(c["P"]), float(c["t0"]), float(c["dur"]), c["tic"], "tesscut")); break
                except Exception as ex:
                    o["di_status"] = "error " + repr(ex)[:120]; time.sleep(5)
            return o
        with ThreadPoolExecutor(nth) as ex:
            res = list(ex.map(run, cands))
    else:
        with ThreadPoolExecutor(nth) as ex:
            res = list(ex.map(lambda c: vet(c, prod), cands))
    keys = []
    for r in res:
        for k in r:
            if k not in keys: keys.append(k)
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=keys); w.writeheader(); w.writerows(res)
    print("vetted", len(res), collections.Counter(r.get("status") for r in res))
