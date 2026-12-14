"""muse_m13gain shared library: frozen Stage-A pipeline (RULES.md 2026-12-14T15:18Z).

Read-only reuse of work/muse_m13skyflat grids (Amendment A1 crowded-core
mask, inherited); identical conventions to muse_m13skyflat 03_analyze.py
(plane on stored G, u=(128j+64-2043.5)/2043.5) and to the muse_deepgain
segment census (deepgain_lib.py), with the two frozen field adaptations:
(a) core-exclusion variant from the m13skyflat Core grids,
(b) secondary single-date groups run as pseudo-half "dates".
All functions are pure; 01_census.py and 02_planted_grid.py call the SAME
group_pipeline so planted runs go through the identical code path.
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
Ug, Vg = np.meshgrid(UU, VV)  # block (row i, col j): u = Ug[i, j] = UU[j], v = VV[i]
TT = (np.arange(32) - 15.5) / 15.5  # cubic basis along the profile axis
MIN_BLOCKS_PER_LINE = 16   # column/row valid in a frame iff >= 16 valid blocks
MIN_VALID_LINES = 20      # frame usable on an axis iff >= 20 valid lines
MIN_BOUND = 24            # group measurable iff >= 24/31 boundaries valid
MIN_COMMON_R = 8          # min common boundaries for a correlation
N_SHUF = 20
GRIDS = "work/muse_m13skyflat/grids"


def plane_fit(G):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.nan, np.nan, np.nan
    A = np.column_stack([np.ones(len(xs)), Ug[ys, xs], Vg[ys, xs]])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def fgrid(G):
    """Exactly muse_m13skyflat 03_analyze.fgrid."""
    a, bx, by = plane_fit(G)
    if not np.isfinite(a) or a == 0:
        return np.full_like(np.asarray(G, dtype=float), np.nan)
    return (G - (a + bx * Ug + by * Vg)) / a


def frame_profile(f, axis):
    """Profile along `axis` ('col': mean over rows per column j; 'row': mean
    over columns per row i). Returns (profile[32], valid[32] bool, n_lines)."""
    if axis == "col":
        sub = f
    else:
        sub = f.T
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
    """SL(c) = L(c+1) - L(c) for c = 0..30 where both lines valid.
    Returns (SL[31] with NaN, valid_b[31] bool)."""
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


def group_pipeline(date_frames, axis="col"):
    """Frozen per-(filt,det) pipeline on one axis (deepgain_lib.group_pipeline,
    plus dprof/dvalid returns for the epoch diagnostic).

    date_frames: dict date(or pseudo-half) -> list of f grids (32x32,
    fractional post-plane). Returns a dict with the frozen statistics.
    """
    out = dict(n_dates=0, measurable=False, n_bound=0, stepRMS=np.nan,
               stepRMS_raw=np.nan, r_split=np.nan, SE=np.full(31, np.nan),
               SL=np.full(31, np.nan), valid_b=np.zeros(31, bool),
               L=np.full(32, np.nan), valid_lines=np.zeros(32, bool),
               rawSL=np.full(31, np.nan), Pbar=np.full(32, np.nan),
               SLd=None, dates_used=[], SL_early=np.full(31, np.nan),
               SL_late=np.full(31, np.nan), dprof={}, dvalid={})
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
    out["dprof"], out["dvalid"], out["dframes"] = dprof, dvalid, dframes
    if n_dates < 2:
        return out
    cv = np.all(np.array([dvalid[d] for d in used]), axis=0)
    if cv.sum() < 8:
        return out
    Pbar = np.full(32, np.nan)
    Pbar[cv] = np.array([dprof[d] for d in used]).mean(axis=0)[cv]
    out["Pbar"] = Pbar
    out["valid_lines"] = cv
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
    SLraw, _ = steps_from_L(Pbar, cv)
    out["rawSL"] = SLraw
    out["stepRMS_raw"] = rms(SLraw)
    out["measurable"] = True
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
    out["dates_used"] = used
    # visit split (sorted dates; early = first ceil(n/2))
    ne = (n_dates + 1) // 2
    halves = [used[:ne], used[ne:]]
    SLh = []
    for h in halves:
        if not h:
            SLh.append(np.full(31, np.nan))
            continue
        hv = np.all(np.array([dvalid[d] for d in h]), axis=0)
        if hv.sum() < 8:
            SLh.append(np.full(31, np.nan))
            continue
        Ph = np.full(32, np.nan)
        Ph[hv] = np.array([dprof[d] for d in h]).mean(axis=0)[hv]
        mh = cubic_fit(Ph, hv)
        if mh is None:
            SLh.append(np.full(31, np.nan))
            continue
        SLh.append(steps_from_L(Ph - mh, hv)[0])
    out["r_split"] = pear(SLh[0], SLh[1])
    out["SL_early"], out["SL_late"] = SLh[0], SLh[1]
    return out


def halves_r(dprof, dvalid, half_a, half_b):
    """REPORTED diagnostic (r_epoch): Pearson of SL between two arbitrary
    date groups (own cubics), mirroring the frozen halves mechanics."""
    SLh = []
    for h in (half_a, half_b):
        h = [d for d in h if d in dprof]
        if not h:
            return np.nan
        hv = np.all(np.array([dvalid[d] for d in h]), axis=0)
        if hv.sum() < 8:
            return np.nan
        Ph = np.full(32, np.nan)
        Ph[hv] = np.array([dprof[d] for d in h]).mean(axis=0)[hv]
        mh = cubic_fit(Ph, hv)
        if mh is None:
            return np.nan
        SLh.append(steps_from_L(Ph - mh, hv)[0])
    return pear(SLh[0], SLh[1])


def load_frames():
    """Frozen frames loading rule (m13skyflat 03_analyze conventions):
    status OK, non-BADQ, dedupe (exp,det,filt) keep LAST, sorted by
    (filt,det,date,start,exp); global frame index gfi for shuffle seeds."""
    import pandas as pd
    f = pd.read_csv("work/muse_m13skyflat/frames.csv", dtype={"exp": str})
    f = f[f["status"] == "OK"].copy()
    f["badq_s"] = f["badq"].fillna("").astype(str).str.strip()
    f = f[f["badq_s"] != "BADQ"].copy()
    f = f.sort_values(["filt", "det", "date", "start", "exp"])
    f = f.drop_duplicates(subset=["exp", "det", "filt"], keep="last").reset_index(drop=True)
    f["gfi"] = np.arange(len(f))
    return f


def load_group_arrays(recs):
    """recs: list of row dicts for one group, in order. Returns
    (date_keys, G_list, f_list, fb_list, fc_list, gfi_list): primary f,
    bright fb (Gb), core-excluded fc (f with Core blocks NaN)."""
    date_keys, G_list, f_list, fb_list, fc_list, gfi_list = [], [], [], [], [], []
    for r in recs:
        fl = str(r["filt"]).lower()
        z = np.load(f"{GRIDS}/{r['exp']}_{r['det']}_{fl}.npz")
        G = z["G"]
        Gb = z["Gb"]
        Core = z["Core"]
        f = fgrid(G)
        fb = fgrid(Gb)
        fc = f.copy()
        fc[Core] = np.nan
        date_keys.append(str(r["date"]))
        G_list.append(G)
        f_list.append(f)
        fb_list.append(fb)
        fc_list.append(fc)
        gfi_list.append(int(r["gfi"]))
    return date_keys, G_list, f_list, fb_list, fc_list, gfi_list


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


def secondary_halves(recs):
    """Frozen secondary pseudo-halves: exposures of the single date sorted
    by start; half A = indices 0,2,4..., half B = indices 1,3,5..."""
    n = len(recs)
    return recs[0::2], recs[1::2]
