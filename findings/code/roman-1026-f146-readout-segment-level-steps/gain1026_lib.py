"""muse_1026gain shared library: frozen single-frame Stage-A pipeline
(RULES.md 2026-12-14T15:58Z). Read-only reuse of the muse_1026skyflat
grids (Amendment A1 mask), identical plane/profile conventions to
muse_1026skyflat 03_analyze.py and muse_kepgain kepgain_lib (which
follows muse_deepgain). Single-frame adaptation: the cross-date
group_pipeline is replaced by a per-frame pipeline with within-frame
row-half / even-odd-row splits (RULES 'Stage A estimator'). Pure
functions; 01_census.py and 02_planted_grid.py call the SAME
single_pipeline so planted runs go through the identical code path."""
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
MIN_BLOCKS_FULL = 16    # full column valid iff >=16/32 finite blocks
MIN_BLOCKS_HALF = 8     # half column valid iff >=8/16 finite blocks in the half
MIN_BOUND = 24          # measurable iff >=24/31 boundaries valid
MIN_COMMON_R = 8
N_SHUF = 200
EXP = "r0102601001001001001_0001"
GRIDS = "work/muse_1026skyflat/grids"
DET_ORDER = [f"wfi{d:02d}" for d in range(1, 19)]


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
        return np.full_like(np.asarray(G, dtype=float), np.nan)
    return (G - (a + bx * Ug + by * Vg)) / a


def profile(f, axis="col", rows=None, min_blocks=MIN_BLOCKS_FULL):
    """Mean profile along axis. For axis='col', average over `rows`
    (default all 32 block rows) giving P(j), j=0..31.
    For axis='row', average over all columns giving R(i)."""
    if axis == "col":
        sub = f[rows, :] if rows is not None else f
    else:
        sub = f.T
    fin = np.isfinite(sub)
    cnt = fin.sum(axis=0)
    with np.errstate(invalid="ignore"):
        prof = np.where(cnt > 0, np.nanmean(np.where(fin, sub, np.nan), axis=0), np.nan)
    valid = cnt >= min_blocks
    return prof, valid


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


def L_and_steps(prof, valid):
    m = cubic_fit(prof, valid)
    if m is None:
        return np.full(32, np.nan), np.full(31, np.nan), np.zeros(31, bool)
    L = prof - m
    SL, vb = steps_from_L(L, valid)
    return L, SL, vb


def pear(a, b):
    a = np.asarray(a, float).ravel(); b = np.asarray(b, float).ravel()
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < MIN_COMMON_R:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def rms(a):
    a = np.asarray(a, float)
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 4 else np.nan


def single_pipeline(f, need_row=True):
    """Frozen per-frame pipeline on a fractional post-plane 32x32 f grid.
    Returns full/half/parity step vectors and RMS values."""
    out = {}
    P, vP = profile(f, "col")
    L, SL, vb = L_and_steps(P, vP)
    out.update(P=P, valid=vP, L=L, SL=SL, valid_b=vb, n_bound=int(vb.sum()),
               stepRMS=rms(SL), measurable=bool(vb.sum() >= MIN_BOUND))
    SLraw, _ = steps_from_L(P, vP)
    out["rawSL"] = SLraw; out["stepRMS_raw"] = rms(SLraw)
    # row-axis control (no segment boundaries along y)
    R, vR = profile(f, "row")
    RL, RSL, rvb = L_and_steps(R, vR)
    out.update(R=R, valid_r=vR, rowSL=RSL, valid_rb=rvb, rowStepRMS=rms(RSL))
    # within-frame row-half split (the frozen reproducibility substitute)
    for tag, rows in (("top", np.arange(0, 16)), ("bot", np.arange(16, 32)),
                      ("even", np.arange(0, 32, 2)), ("odd", np.arange(1, 32, 2))):
        Ph, vh = profile(f, "col", rows=rows, min_blocks=MIN_BLOCKS_HALF)
        Lh, SLh, vbh = L_and_steps(Ph, vh)
        out[f"P_{tag}"] = Ph; out[f"SL_{tag}"] = SLh; out[f"valid_{tag}"] = vh
    out["r_rowhalf"] = pear(out["SL_top"], out["SL_bot"])
    out["r_rowpar"] = pear(out["SL_even"], out["SL_odd"])
    # half-split pseudo-SE per boundary: |SL_top - SL_bot|/2 where both finite
    d = out["SL_top"] - out["SL_bot"]
    out["pseudoSE"] = np.where(np.isfinite(d), np.abs(d) / 2.0, np.nan)
    if not need_row:
        pass
    return out


def load_det(det, key="G"):
    z = np.load(f"{GRIDS}/{EXP}_{det}_f146.npz")
    return z[key]


def shuffled_f(G, seed):
    ys, xs = np.where(np.isfinite(G))
    if len(ys) < 50:
        return np.full_like(np.asarray(G, dtype=float), np.nan)
    rng = np.random.default_rng(seed)
    vals = G[ys, xs]
    perm = rng.permutation(len(vals))
    Gs = np.full_like(np.asarray(G, dtype=float), np.nan)
    Gs[ys, xs] = vals[perm]
    return fgrid(Gs)
