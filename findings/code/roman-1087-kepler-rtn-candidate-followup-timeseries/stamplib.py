import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import numpy as np

# Frozen stamp estimator (work/muse_rtnkep/RULES.md): continuous sig =
# (SCI - median of finite 8 neighbours)/ERR; seed = valid & 3x3 local max
# & sig>=10. DQ read afterwards, never used in seed/state definitions.

OFFS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]

def stamp_extract(sci, err, dq, ys, xs):
    ys = np.asarray(ys); xs = np.asarray(xs)
    n = len(ys)
    centre = sci[ys, xs].astype(np.float64)
    ec = err[ys, xs].astype(np.float64)
    dq64 = dq[ys, xs].astype(np.uint64)
    neigh = np.full((8, n), np.nan)
    for i, (dy, dx) in enumerate(OFFS):
        neigh[i] = sci[ys+dy, xs+dx]
    return stamp_from_neigh(centre, ec, dq64, neigh, ys, xs, sci.shape)

def stamp_from_neigh(centre, ec, dq64, neigh, ys, xs, shape):
    ys = np.asarray(ys); xs = np.asarray(xs)
    centre = np.asarray(centre, dtype=np.float64); ec = np.asarray(ec, dtype=np.float64)
    dq64 = np.asarray(dq64, dtype=np.uint64)
    finite_n = np.isfinite(neigh)
    nfin = finite_n.sum(axis=0)
    with np.errstate(invalid='ignore'):
        neigh_med = np.nanmedian(np.where(finite_n, neigh, np.nan), axis=0)
        neigh_max = np.nanmax(np.where(finite_n, neigh, -np.inf), axis=0)
    valid = (np.isfinite(centre) & np.isfinite(ec) & (ec > 0)
             & (ys >= 2) & (ys <= shape[0]-3) & (xs >= 2) & (xs <= shape[1]-3)
             & (nfin >= 5))
    with np.errstate(invalid='ignore', divide='ignore'):
        sig = (centre - neigh_med) / ec
        exc = centre - neigh_med
    localmax = valid & (centre >= neigh_max - 1e-9)
    seed = localmax & valid & (sig >= 10.0)
    sig = np.where(valid, sig, np.nan)
    exc = np.where(valid, exc, np.nan)
    return dict(sig=sig.astype(np.float32), exc=exc.astype(np.float32),
                sci_c=centre.astype(np.float32), err_c=ec.astype(np.float32),
                valid=valid, localmax=localmax, seed=seed, nfin=nfin.astype(np.int32),
                hot=((dq64 & 2048) != 0), warm=((dq64 & 4096) != 0),
                dnu=((dq64 & 1) != 0))

def pixel_summary(sig, seed):
    """sig, seed: 1-D arrays over chronological stamps (sig nan = invalid).
    Returns the frozen per-pixel estimators of RULES.md."""
    ok = np.isfinite(sig)
    n = int(ok.sum())
    if n == 0:
        return dict(n_meas=0, frac_seed=np.nan, frac_sig10=np.nan, frac_low=np.nan,
                    median_sig=np.nan, p10_sig=np.nan, p90_sig=np.nan, iqr_sig=np.nan,
                    transitions=0, cls="no-valid")
    s = sig[ok].astype(np.float64); sd = seed[ok]
    med = float(np.median(s)); p10, p90 = np.percentile(s, [10, 90])
    q1, q3 = np.percentile(s, [25, 75])
    fseed = float(sd.mean()); flow = float((s < 5).mean())
    state = 0; trans = 0
    for si, di in zip(s, sd):
        cur = 1 if di else (2 if si < 5 else 0)
        if cur:
            if state and cur != state: trans += 1
            state = cur
    if fseed >= 0.75: cls = "persistent-high"
    elif 0.15 <= fseed <= 0.85 and flow >= 0.20 and (p90 - p10) >= 15: cls = "two-state-flip"
    elif fseed == 0: cls = "never-seed"
    elif fseed < 0.15: cls = "rare-seed"
    elif 5 <= med < 20: cls = "near-threshold"
    else: cls = "other-intermediate"
    return dict(n_meas=n, frac_seed=fseed, frac_sig10=float((s >= 10).mean()),
                frac_low=flow, median_sig=med, p10_sig=float(p10), p90_sig=float(p90),
                iqr_sig=float(q3-q1), transitions=int(trans), cls=cls)
