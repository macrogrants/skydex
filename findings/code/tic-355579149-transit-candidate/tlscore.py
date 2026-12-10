"""Transit pass: Transit Least Squares (real and mirrored flux) plus a single-event box search on every dwarf light curve.
Consumes lc/chunk_NNNNN.npz and meta/chunk_NNNNN.csv; writes tls/chunk_NNNNN.csv. Resumable.
Usage: 20_tls.py <n_chunks> <n_workers>"""
import sys, os, csv, time, io, contextlib, warnings
import numpy as np
from multiprocessing import Pool
import core
warnings.filterwarnings("ignore")
RMAX = 1.5
def single(tb, fb):
    """Deepest lone box. Returns dict or None."""
    dt = 600.0 / 86400.0
    sig = 1.4826 * np.median(np.abs(np.diff(fb))) / np.sqrt(2)
    if not sig > 0: return None
    n = int(round((tb[-1] - tb[0]) / dt)) + 1
    g = np.full(n, np.nan); idx = np.round((tb - tb[0]) / dt).astype(int); g[idx] = fb - 1.0
    ok = np.isfinite(g).astype(float); v = np.where(np.isfinite(g), g, 0.0)
    cs = np.concatenate([[0], np.cumsum(v)]); cn = np.concatenate([[0], np.cumsum(ok)])
    # distance (in samples) to the nearest long gap or edge
    gap = np.ones(n, bool); run = 0; bad = np.zeros(n, bool)
    isn = ~np.isfinite(g); i = 0
    while i < n:
        if isn[i]:
            j = i
            while j < n and isn[j]: j += 1
            if (j - i) * dt > 0.5: bad[i:j] = True
            i = j
        else: i += 1
    bad[0] = bad[-1] = True
    bi = np.where(bad)[0]
    best = None; cands = []
    for w_d in (0.1, 0.2, 0.3):
        w = int(round(w_d / dt)); 
        if n < 5 * w: continue
        s = cs[w:] - cs[:-w]; c = cn[w:] - cn[:-w]              # box starting at i, length w
        m = np.where(c > 0, s / np.maximum(c, 1), 0.0)
        snr = -m * np.sqrt(np.maximum(c, 1)) / sig
        valid = c >= 0.8 * w
        st = np.arange(len(s))
        # flanks
        lf = np.full(len(s), np.nan); rf = np.full(len(s), np.nan); lc_ = np.zeros(len(s)); rc_ = np.zeros(len(s))
        lf[w:] = m[:-w]; lc_[w:] = c[:-w]; rf[:-w] = m[w:]; rc_[:-w] = c[w:]
        valid &= (lc_ >= 0.8 * w) & (rc_ >= 0.8 * w)
        fl_sig = sig / np.sqrt(0.8 * w)
        valid &= (np.abs(lf) < 2 * fl_sig) & (np.abs(rf) < 2 * fl_sig)
        cen = st + w // 2
        d2 = np.min(np.abs(cen[:, None] - bi[None, :]), axis=1) if len(bi) < 200 else np.full(len(cen), 1e9)
        valid &= d2 * dt >= 0.75
        if not valid.any(): continue
        sn = np.where(valid, snr, -np.inf); i = int(np.argmax(sn))
        cands.append((float(sn[i]), w_d, i, float(-m[i] + 0.5 * (lf[i] + rf[i])), snr, w))
    if not cands: return None
    sn, w_d, i, depth, snr, w = max(cands)
    # second, non-overlapping box of the same width (any validity)
    far = np.abs(np.arange(len(snr)) - i) > 3 * w
    sn2 = float(np.nanmax(np.where(far, snr, -np.inf))) if far.any() else 0.0
    return dict(se_snr=sn, se_width=w_d, se_t=float(tb[0] + (i + w / 2) * dt), se_depth=depth, se_snr2=sn2)
def tls_one(tb, fb, R, sign):
    from transitleastsquares import transitleastsquares as TLS
    f = fb if sign > 0 else 2.0 - fb
    with contextlib.redirect_stdout(io.StringIO()):
        r = TLS(tb, f).power(period_min=0.6, period_max=8.9, R_star=float(R), M_star=float(np.clip(R, 0.1, 1.5)), R_star_min=0.1, R_star_max=3.0, M_star_min=0.05, M_star_max=3.0,
                             oversampling_factor=3, duration_grid_step=1.1, use_threads=1, show_progress_bar=False, n_transits_min=3)
    P, t0, dur = float(r.period), float(r.T0), float(r.duration)
    depth = 1.0 - float(r.depth)
    td = np.array(r.transit_depths, float); td = 1.0 - td[np.isfinite(td)]
    ph = ((tb - t0 + 0.5 * P) % P) / P - 0.5
    sec = np.abs(np.abs(ph) - 0.5) * P < 0.5 * dur; oot = (np.abs(ph) * P > dur) & ~sec
    sig = 1.4826 * np.median(np.abs(f[oot] - np.median(f[oot]))) if oot.sum() > 20 else np.nan
    dsec = float(np.median(f[oot]) - np.mean(f[sec])) / (sig / np.sqrt(sec.sum())) if sec.sum() >= 3 else np.nan
    return dict(P=P, t0=t0, dur=dur, depth=depth, sde=float(r.SDE), snr=float(r.snr), ntr=int(len(td)), oe=float(r.odd_even_mismatch),
                sec_sigma=dsec, min_tr=float(td.min()) if len(td) else np.nan, mean_tr=float(td.mean()) if len(td) else np.nan, dur_ratio=dur / (0.0757 * P ** (1 / 3) * R ** (2 / 3)))
def work(k):
    import pandas as pd
    mf = "meta/chunk_%05d.csv" % k; out = "tls/chunk_%05d.csv" % k
    if os.path.getsize(mf) == 0:
        open(out, "w").write("tic,status\n"); return k, 0, 0
    m = pd.read_csv(mf); z = np.load("lc/chunk_%05d.npz" % k); rows = []
    for tic, R in zip(m.tic, m.rad):
        row = dict(tic=int(tic), status="ok")
        if not (np.isfinite(R) and 0 < R <= RMAX): row["status"] = "not_dwarf" if np.isfinite(R) else "no_radius"; rows.append(row); continue
        try:
            c = core.clean(z["%d_t" % tic], z["%d_det" % tic])
            if c is None: row["status"] = "short"; rows.append(row); continue
            tb, fb = core.binlc(c[0], c[1])
            for tag, sign in (("", 1), ("inv_", -1)):
                row.update({tag + a: b for a, b in tls_one(tb, fb, R, sign).items()})
                s = single(tb, fb if sign > 0 else 2.0 - fb)
                if s: row.update({tag + a: b for a, b in s.items()})
        except Exception as e:
            row["status"] = "err:" + repr(e)[:80]
        rows.append(row)
    keys = []
    for r in rows:
        for a in r:
            if a not in keys: keys.append(a)
    with open(out + ".tmp", "w") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
    os.rename(out + ".tmp", out)
    return k, len(rows), sum(r["status"] == "ok" for r in rows)
def feed(n):
    for k in range(n):
        if os.path.exists("tls/chunk_%05d.csv" % k): continue
        fn = "lc/chunk_%05d.npz" % k; nx = "lc/chunk_%05d.npz" % (k + 1)
        while not (os.path.exists(fn) and (os.path.exists(nx) or os.path.exists("DOWNLOAD_DONE"))):
            if os.path.exists("DOWNLOAD_DONE") and not os.path.exists(fn): break
            time.sleep(10)
        if os.path.exists(fn) and os.path.exists("meta/chunk_%05d.csv" % k): yield k
if __name__ == "__main__":
    n, nw = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs("tls", exist_ok=True); os.nice(10); t0 = time.time(); tot = 0
    with Pool(nw) as p:
        for k, nr, nok in p.imap(work, feed(n)):
            tot += nok; print("chunk %d rows=%d searched=%d  total searched %d  %.0f s" % (k, nr, nok, tot, time.time() - t0), flush=True)
    open("TLS_DONE", "w").write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())); print("done", flush=True)
