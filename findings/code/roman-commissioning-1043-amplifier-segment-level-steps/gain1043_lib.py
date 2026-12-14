"""muse_1043gain shared library: frozen Stage-A pipeline (RULES.md 2026-12-14T15:56Z).

Read-only reuse of work/muse_1043skyflat grids (this field's published
sky-flat sample, PR1484); identical conventions to muse_1043skyflat
03_analyze.py (plane on stored G, u=(128j+64-2043.5)/2043.5). The group
pipeline is the muse_kepgain/muse_deepgain Stage-A estimator followed
verbatim per my frozen RULES, plus the frozen epoch-stability statistics
(r_cross_min, r_within_median from epoch/date step vectors built with the
same subset-step machinery). 01_census.py / 02_planted_grid.py call the
SAME group_pipeline. Seed base 20261214 (includes the realisation index
per muse_bulgegain Amendment M1).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.filterwarnings("ignore", message="Mean of empty slice")
warnings.filterwarnings("ignore", message="All-NaN slice encountered")
import numpy as np

SEED = 20261214
UU = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
VV = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
Ug, Vg = np.meshgrid(UU, VV)  # block (row i, col j): u = Ug[i, j] = UU[j], v = Vg[i]
TT = (np.arange(32) - 15.5) / 15.5  # cubic basis along the profile axis
MIN_BLOCKS_PER_LINE = 16   # column/row valid in a frame iff >= 16 valid blocks
MIN_VALID_LINES = 20      # frame usable on an axis iff >= 20 valid lines
MIN_BOUND = 24            # group measurable iff >= 24/31 boundaries valid
MIN_COMMON_R = 8          # min common boundaries for a correlation
N_SHUF = 20
KSG = "work/muse_1043skyflat/grids"
EPOCHS = ["E1", "E2", "E3"]


def plane_fit(G):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.nan, np.nan, np.nan
    A = np.column_stack([np.ones(len(xs)), Ug[ys, xs], Vg[ys, xs]])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def fgrid(G):
    """Exactly muse_kepskyflat 03_analyze.fgrid (== muse_skyflat fgrid)."""
    a, bx, by = plane_fit(G)
    if not np.isfinite(a) or a == 0:
        return np.full_like(G, np.nan)
    return (G - (a + bx * Ug + by * Vg)) / a


def frame_profile(f, axis):
    """Profile along `axis` ('col': mean over rows per column j; 'row': mean
    over columns per row i). Returns (profile[32], valid[32] bool, n_lines)."""
    sub = f if axis == "col" else f.T
    fin = np.isfinite(sub)
    cnt = fin.sum(axis=0)
    with np.errstate(invalid="ignore"):
        prof = np.where(cnt > 0, np.nanmean(np.where(fin, sub, np.nan), axis=0), np.nan)
    valid = cnt >= MIN_BLOCKS_PER_LINE
    return prof, valid, int(valid.sum())


def cubic_fit(prof, valid):
    """OLS cubic in t over valid lines. Returns model values on all lines."""
    idx = np.where(valid)[0]
    if len(idx) < 8:
        return None
    A = np.column_stack([np.ones(len(idx)), TT[idx], TT[idx] ** 2, TT[idx] ** 3])
    coef, *_ = np.linalg.lstsq(A, prof[idx], rcond=None)
    return coef[0] + coef[1] * TT + coef[2] * TT ** 2 + coef[3] * TT ** 3


def steps_from_L(L, valid):
    """SL(c) = L(c+1) - L(c) for c = 0..30 where both lines valid."""
    vb = valid[:-1] & valid[1:]
    SL = np.full(31, np.nan)
    SL[vb] = L[1:][vb] - L[:-1][vb]
    return SL, vb


def pear(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < MIN_COMMON_R:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def _half_SL(dprof, dvalid, dates_sub):
    """Steps from a subset of dates (own validity, own cubic).
    dates_sub: list of date keys (strings)."""
    if not len(dates_sub):
        return np.full(31, np.nan)
    hv = np.all(np.array([dvalid[d] for d in dates_sub]), axis=0)
    if hv.sum() < 8:
        return np.full(31, np.nan)
    Ph = np.full(32, np.nan)
    Ph[hv] = np.array([dprof[d] for d in dates_sub]).mean(axis=0)[hv]
    mh = cubic_fit(Ph, hv)
    if mh is None:
        return np.full(31, np.nan)
    return steps_from_L(Ph - mh, hv)[0]


def group_pipeline(date_frames, axis="col", date_epoch=None):
    """Frozen per-(prog,filt,det) pipeline on one axis (muse_kepgain
    Stage-A estimator, RULES 'Stage A estimator', plus epoch stats).

    date_frames: dict date -> list of f grids (32x32, fractional post-plane).
    date_epoch: optional dict date -> epoch string ("E1"/"E2"/"E3"); when
    given, epoch step vectors / r_cross / r_within are computed and
    measurability additionally requires usable dates in all 3 epochs.
    Returns a dict with the frozen statistics (NaN where unmeasurable).
    """
    out = dict(n_dates=0, measurable=False, n_bound=0, stepRMS=np.nan,
               stepRMS_raw=np.nan, r_split=np.nan, SE=np.full(31, np.nan),
               SL=np.full(31, np.nan), valid_b=np.zeros(31, bool),
               L=np.full(32, np.nan), valid_lines=np.zeros(32, bool),
               rawSL=np.full(31, np.nan), Pbar=np.full(32, np.nan),
               SLd=None, dates_used=[], SL_early=np.full(31, np.nan),
               SL_late=np.full(31, np.nan), SL_perdate=None,
               n_epochs=0, epochs_used=[], SL_epoch={}, r_cross={},
               r_within={}, r_cross_min=np.nan, r_within_median=np.nan)
    dates = sorted(date_frames.keys())
    dprof, dvalid, dframes = {}, {}, {}
    for d in dates:
        frames = date_frames[d]
        plist, vlist = [], []
        for f in frames:
            p, v, n = frame_profile(f, axis)
            if n >= MIN_VALID_LINES:
                plist.append(p)
                vlist.append(v)
        if not plist:
            continue
        P = np.array(plist)
        V = np.array(vlist)
        dprof[d] = P.mean(axis=0)
        dvalid[d] = V.any(axis=0)
        dframes[d] = len(plist)
    used = sorted(dprof.keys())
    n_dates = len(used)
    out["n_dates"] = n_dates
    out["dates_used"] = used
    out["frames_per_date"] = dframes
    if n_dates < 2:
        return out
    # cross-date-valid lines
    cv = np.all(np.array([dvalid[d] for d in used]), axis=0)
    if cv.sum() < 8:
        return out
    # date-mean profile on cross-date-valid lines
    Pbar = np.full(32, np.nan)
    Pbar[cv] = np.array([dprof[d] for d in used]).mean(axis=0)[cv]
    out["Pbar"] = Pbar
    out["valid_lines"] = cv
    # cubic on the date-mean profile
    m = cubic_fit(Pbar, cv)
    if m is None:
        return out
    L = Pbar - m
    out["L"] = L
    SL, vb = steps_from_L(L, cv)
    out["SL"], out["valid_b"] = SL, vb
    out["n_bound"] = int(vb.sum())
    if out["n_bound"] < MIN_BOUND:
        return out
    out["stepRMS"] = rms(SL)
    # raw steps (no cubic)
    SLraw, _ = steps_from_L(Pbar, cv)
    out["rawSL"] = SLraw
    out["stepRMS_raw"] = rms(SLraw)
    # epoch presence (frozen measurability: usable dates in all 3 epochs)
    if date_epoch is not None:
        eps_used = [e for e in EPOCHS if any(date_epoch.get(d) == e for d in used)]
        out["n_epochs"] = len(eps_used)
        out["epochs_used"] = eps_used
        if len(eps_used) < 3:
            return out
    out["measurable"] = True
    # per-date L on cross-date-valid lines (own cubic per date)
    Ld = np.full((n_dates, 32), np.nan)
    for i, d in enumerate(used):
        md = cubic_fit(dprof[d], dvalid[d])
        if md is None:
            continue
        Ld[i, cv] = dprof[d][cv] - md[cv]
    SLd = Ld[:, 1:] - Ld[:, :-1]
    with np.errstate(invalid="ignore"):
        sd = np.nanstd(SLd[:, vb], axis=0, ddof=1)
    out["SE"][vb] = sd / np.sqrt(n_dates)
    out["SLd"] = SLd
    # visit split (sorted dates; early = first ceil(n/2); with this sample's
    # 3 dates = epoch A dates vs epoch B date, RULES 'Stage A estimator')
    ne = (n_dates + 1) // 2
    out["SL_early"] = _half_SL(dprof, dvalid, used[:ne])
    out["SL_late"] = _half_SL(dprof, dvalid, used[ne:])
    out["r_split"] = pear(out["SL_early"], out["SL_late"])
    # per-date step vectors (within-epoch rs + finalist reporting)
    out["SL_perdate"] = {d: _half_SL(dprof, dvalid, [d]) for d in used}
    # ---- epoch stability statistics (frozen RULES; kepgain gate-2 numbers)
    if date_epoch is not None:
        ep_dates = {e: [d for d in used if date_epoch.get(d) == e] for e in out["epochs_used"]}
        for e, ds in ep_dates.items():
            out["SL_epoch"][e] = _half_SL(dprof, dvalid, ds)
        rc = {}
        eps = out["epochs_used"]
        for i in range(len(eps)):
            for j in range(i + 1, len(eps)):
                rc[f"{eps[i]}{eps[j]}"] = pear(out["SL_epoch"][eps[i]],
                                               out["SL_epoch"][eps[j]])
        out["r_cross"] = rc
        vals = [v for v in rc.values() if np.isfinite(v)]
        out["r_cross_min"] = float(np.min(vals)) if vals else np.nan
        rw = {}
        for e, ds in ep_dates.items():
            if len(ds) >= 2:
                if len(ds) == 2:
                    rw[e] = pear(out["SL_perdate"][ds[0]], out["SL_perdate"][ds[1]])
                else:
                    ne2 = (len(ds) + 1) // 2
                    rw[e] = pear(_half_SL(dprof, dvalid, ds[:ne2]),
                                 _half_SL(dprof, dvalid, ds[ne2:]))
            else:
                rw[e] = np.nan
        out["r_within"] = rw
        wvals = [v for v in rw.values() if np.isfinite(v)]
        out["r_within_median"] = float(np.median(wvals)) if wvals else np.nan
    return out


def load_group_frames(frames, key="G"):
    """frames: list of row dicts for one group (any order). Returns
    (date_frames_f, date_frames_G, G_list) with G_list aligned to the input
    records order (for shuffle seeds)."""
    df_f, df_G, G_list = {}, {}, []
    for r in frames:
        exp, det = r["exp"], r["det"]
        fl = str(r["filt"]).lower()
        z = np.load(f"{KSG}/{exp}_{det}_{fl}.npz")
        G = z[key]
        G_list.append(G)
        df_G.setdefault(r["date"], []).append(G)
        df_f.setdefault(r["date"], []).append(fgrid(G))
    return df_f, df_G, G_list


def shuffled_f(G, seed):
    """C1: permute kept values among kept positions; plane refit (fgrid)."""
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.full_like(G, np.nan)
    rng = np.random.default_rng(seed)
    vals = G[ys, xs]
    perm = rng.permutation(len(vals))
    Gs = np.full_like(G, np.nan)
    Gs[ys, xs] = vals[perm]
    return fgrid(Gs)
