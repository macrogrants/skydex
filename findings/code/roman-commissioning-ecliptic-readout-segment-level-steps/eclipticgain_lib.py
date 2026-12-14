"""muse_eclipticgain shared library: frozen Stage-A pipeline (RULES.md
2026-12-14T15:57Z). Read-only reuse of work/muse_eclipticskyflat grids;
identical conventions to muse_eclipticskyflat 03_analyze.py. The group
pipeline is the muse_kepgain Stage-A estimator followed verbatim, keyed
by unit_id (epoch units for P1020_T307, strip units for the single-date
classes) instead of calendar dates. Seed 20261214 + 1000*realisation +
gfi (realisation index present, muse_bulgegain Amendment M1 lesson).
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
Ug, Vg = np.meshgrid(UU, VV)
TT = (np.arange(32) - 15.5) / 15.5
MIN_BLOCKS_PER_LINE = 16
MIN_VALID_LINES = 20
MIN_BOUND = 24
MIN_COMMON_R = 8
N_SHUF = 20
ESG = "work/muse_eclipticskyflat/grids"


def plane_fit(G):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.nan, np.nan, np.nan
    A = np.column_stack([np.ones(len(xs)), Ug[ys, xs], Vg[ys, xs]])
    coef, *_ = np.linalg.lstsq(A, G[ys, xs], rcond=None)
    return float(coef[0]), float(coef[1]), float(coef[2])


def fgrid(G):
    a, bx, by = plane_fit(G)
    if not np.isfinite(a) or a == 0:
        return np.full_like(G, np.nan)
    return (G - (a + bx * Ug + by * Vg)) / a


def frame_profile(f, axis):
    sub = f if axis == "col" else f.T
    fin = np.isfinite(sub)
    cnt = fin.sum(axis=0)
    with np.errstate(invalid="ignore"):
        prof = np.where(cnt > 0, np.nanmean(np.where(fin, sub, np.nan), axis=0), np.nan)
    valid = cnt >= MIN_BLOCKS_PER_LINE
    return prof, valid, int(valid.sum())


def cubic_fit(prof, valid):
    idx = np.where(valid)[0]
    if len(idx) < 8:
        return None
    A = np.column_stack([np.ones(len(idx)), TT[idx], TT[idx] ** 2, TT[idx] ** 3])
    coef, *_ = np.linalg.lstsq(A, prof[idx], rcond=None)
    return coef[0] + coef[1] * TT + coef[2] * TT ** 2 + coef[3] * TT ** 3


def steps_from_L(L, valid):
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
    """Frozen per-group pipeline on one axis. unit_frames: dict
    unit_id -> list of f grids. Unit order = sorted unit_id (epoch
    units sort chronologically; strip units s1<s5<s9 / s1<s4<s7)."""
    out = dict(n_units=0, measurable=False, n_bound=0, stepRMS=np.nan,
               stepRMS_raw=np.nan, r_split=np.nan, SE=np.full(31, np.nan),
               SL=np.full(31, np.nan), valid_b=np.zeros(31, bool),
               L=np.full(32, np.nan), valid_lines=np.zeros(32, bool),
               rawSL=np.full(31, np.nan), Pbar=np.full(32, np.nan),
               SLd=None, units_used=[], SL_early=np.full(31, np.nan),
               SL_late=np.full(31, np.nan), SL_perunit=None)
    units = sorted(unit_frames.keys())
    dprof, dvalid, dframes = {}, {}, {}
    for u in units:
        plist, vlist = [], []
        for f in unit_frames[u]:
            p, v, n = frame_profile(f, axis)
            if n >= MIN_VALID_LINES:
                plist.append(p)
                vlist.append(v)
        if not plist:
            continue
        P = np.array(plist)
        V = np.array(vlist)
        dprof[u] = P.mean(axis=0)
        dvalid[u] = V.any(axis=0)
        dframes[u] = len(plist)
    used = sorted(dprof.keys())
    n_units = len(used)
    out["n_units"] = n_units
    out["units_used"] = used
    out["frames_per_unit"] = dframes
    if n_units < 2:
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
    ne = (n_units + 1) // 2
    out["SL_early"] = _half_SL(dprof, dvalid, used[:ne])
    out["SL_late"] = _half_SL(dprof, dvalid, used[ne:])
    out["r_split"] = pear(out["SL_early"], out["SL_late"])
    out["SL_perunit"] = {d: _half_SL(dprof, dvalid, [d]) for d in used}
    return out


def load_group_frames(records, key="G"):
    """records: row dicts for one group. Returns (unit_f, unit_G, G_list)
    with G_list aligned to records order (for shuffle seeds)."""
    df_f, df_G, G_list = {}, {}, []
    for r in records:
        exp, det, filt = r["exp"], r["det"], str(r["filt"]).lower()
        z = np.load(f"{ESG}/{exp}_{det}_{filt}.npz")
        G = z[key]
        G_list.append(G)
        df_G.setdefault(r["unit_id"], []).append(G)
        df_f.setdefault(r["unit_id"], []).append(fgrid(G))
    return df_f, df_G, G_list


def shuffled_f(G, seed):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.full_like(G, np.nan)
    rng = np.random.default_rng(seed)
    vals = G[ys, xs]
    perm = rng.permutation(len(vals))
    Gs = np.full_like(G, np.nan)
    Gs[ys, xs] = vals[perm]
    return fgrid(Gs)


def load_frames_ok():
    import pandas as pd
    fr = pd.read_csv("work/muse_eclipticskyflat/frames_new.csv", dtype={"exp": str})
    fr = fr[fr["status"] == "OK"].copy()
    fr["badq_s"] = fr["badq"].fillna("").astype(str).str.strip()
    fr = fr[fr["badq_s"] != "BADQ"]
    fr = fr.sort_values(["prog", "texp_class", "filt", "det", "unit_id", "exp"]).reset_index(drop=True)
    fr["gfi"] = np.arange(len(fr))
    return fr
