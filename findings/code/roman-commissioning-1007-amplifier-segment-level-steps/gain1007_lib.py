"""muse_1007gain shared library: frozen Stage-A pipeline (RULES.md
2026-12-14T15:57Z).

Read-only reuse of work/muse_1007skyflat grids (this field's published
sky-flat sample); identical conventions to muse_1007skyflat 03_analyze.py
(plane on stored G, u=(128j+64-2043.5)/2043.5). The group pipeline is the
muse_kepgain Stage-A estimator (kepgain_lib.py, which follows muse_deepgain)
followed verbatim per my frozen RULES, with kepgain's "dates" replaced by
this program's 4 selected POINTINGS (the independent-pointing unit of the
single night; see RULES 'Stage A estimator'). All functions are pure and
01_census.py / 02_planted_grid.py call the SAME group_pipeline so planted
runs go through the identical code path. Seed base 20261214 (includes the
realisation index per muse_bulgegain Amendment M1).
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
KSG = "work/muse_1007skyflat/grids"


def plane_fit(G):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.nan, np.nan, np.nan
    A = np.column_stack([np.ones(len(xs)), Ug[ys, xs], Vg[ys, xs]])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def fgrid(G):
    """Exactly muse_1007skyflat 03_analyze.fgrid (== muse_skyflat fgrid)."""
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


def _half_SL(dprof, dvalid, units_sub):
    """Steps from a subset of units (pointings; own validity, own cubic).
    units_sub: list of unit keys (strings, zero-padded pointing ids)."""
    if not len(units_sub):
        return np.full(31, np.nan)
    hv = np.all(np.array([dvalid[d] for d in units_sub]), axis=0)
    if hv.sum() < 8:
        return np.full(31, np.nan)
    Ph = np.full(32, np.nan)
    Ph[hv] = np.array([dprof[d] for d in units_sub]).mean(axis=0)[hv]
    mh = cubic_fit(Ph, hv)
    if mh is None:
        return np.full(31, np.nan)
    return steps_from_L(Ph - mh, hv)[0]


def group_pipeline(unit_frames, axis="col"):
    """Frozen per-(prog,filt,det) pipeline on one axis (muse_kepgain
    Stage-A estimator, RULES 'Stage A estimator').

    unit_frames: dict unit_key -> list of f grids (32x32, fractional
    post-plane). Unit keys are zero-padded pointing ids ("p00", "p05",
    "p11", "p16") so sorted order = chronological pointing order.
    Returns a dict with the frozen statistics (NaN where unmeasurable).
    """
    out = dict(n_units=0, measurable=False, n_bound=0, stepRMS=np.nan,
               stepRMS_raw=np.nan, r_split=np.nan, SE=np.full(31, np.nan),
               SL=np.full(31, np.nan), valid_b=np.zeros(31, bool),
               L=np.full(32, np.nan), valid_lines=np.zeros(32, bool),
               rawSL=np.full(31, np.nan), Pbar=np.full(32, np.nan),
               SLd=None, units_used=[], SL_early=np.full(31, np.nan),
               SL_late=np.full(31, np.nan), SL_perunit=None)
    dates = sorted(unit_frames.keys())
    dprof, dvalid, dframes = {}, {}, {}
    for d in dates:
        frames = unit_frames[d]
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
    n_units = len(used)
    out["n_units"] = n_units
    out["units_used"] = used
    out["frames_per_unit"] = dframes
    if n_units < 2:
        return out
    # cross-unit-valid lines
    cv = np.all(np.array([dvalid[d] for d in used]), axis=0)
    if cv.sum() < 8:
        return out
    # unit-mean profile on cross-unit-valid lines
    Pbar = np.full(32, np.nan)
    Pbar[cv] = np.array([dprof[d] for d in used]).mean(axis=0)[cv]
    out["Pbar"] = Pbar
    out["valid_lines"] = cv
    # cubic on the unit-mean profile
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
    out["measurable"] = True
    # per-unit L on cross-unit-valid lines (own cubic per unit)
    Ld = np.full((n_units, 32), np.nan)
    for i, d in enumerate(used):
        md = cubic_fit(dprof[d], dvalid[d])
        if md is None:
            continue
        Ld[i, cv] = dprof[d][cv] - md[cv]
    SLd = Ld[:, 1:] - Ld[:, :-1]
    with np.errstate(invalid="ignore"):
        sd = np.nanstd(SLd[:, vb], axis=0, ddof=1)
    out["SE"][vb] = sd / np.sqrt(n_units)
    out["SLd"] = SLd
    # pointing split (sorted units; early = first ceil(n/2) = pointing_idx
    # [0,5] here, late = [11,16]; RULES 'Stage A estimator' PRIMARY SPLIT)
    ne = (n_units + 1) // 2
    out["SL_early"] = _half_SL(dprof, dvalid, used[:ne])
    out["SL_late"] = _half_SL(dprof, dvalid, used[ne:])
    out["r_split"] = pear(out["SL_early"], out["SL_late"])
    # per-unit step vectors (finalist reporting)
    out["SL_perunit"] = {d: _half_SL(dprof, dvalid, [d]) for d in used}
    return out


def unit_key(r):
    """Pointing unit key for a frames_new.csv record (zero-padded so sorted
    order = pointing order)."""
    return f"p{int(r['pointing_idx']):02d}"


def load_group_frames(frames, key="G"):
    """frames: list of row dicts for one group (any order). Returns
    (unit_frames_f, unit_frames_G, G_list) with G_list aligned to the input
    records order (for shuffle seeds). Grids are the muse_1007skyflat
    stores named <exp>_<det>_<filtlower>.npz under KSG."""
    df_f, df_G, G_list = {}, {}, []
    for r in frames:
        exp, det, filt = r["exp"], r["det"], str(r["filt"])
        z = np.load(f"{KSG}/{exp}_{det}_{filt.lower()}.npz")
        G = z[key]
        G_list.append(G)
        uk = unit_key(r)
        df_G.setdefault(uk, []).append(G)
        df_f.setdefault(uk, []).append(fgrid(G))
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
