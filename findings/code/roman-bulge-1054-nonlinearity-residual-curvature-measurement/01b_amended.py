import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json
import numpy as np, pandas as pd

# Amendment A1 secondary within-baseline analysis (see RULES.md Amendment A1).
# Frozen 01_measure results stand unchanged; everything here is labelled AMENDED.
W = "work/muse_bulgenonlin"
head = pd.read_csv(f"{W}/headline_rows.csv")
tierb = pd.read_csv(f"{W}/tierb_rows.csv")
filters = sorted(head.filt.unique())
x0 = {f: float(np.median(head.loc[head.filt == f, "m_pred"])) for f in filters}
head["xc"] = head.apply(lambda r: r.m_pred - x0[r.filt], axis=1)
tierb["xc"] = tierb.apply(lambda r: r.m_pred - x0[r.filt], axis=1) if len(tierb) else tierb.assign(xc=np.nan)

def robust_lsq(X, y, iters=3, nsig=4.0):
    keep = np.ones(len(y), bool); coef = np.full(X.shape[1], np.nan)
    for _ in range(iters):
        if keep.sum() <= X.shape[1] + 2:
            break
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X @ coef
        s = 1.4826 * np.median(np.abs(r[keep] - np.median(r[keep])))
        if not np.isfinite(s) or s <= 0:
            break
        keep = np.abs(r - np.median(r[keep])) <= nsig * s
    return coef, keep, y - X @ coef

def design_stack(df):
    cols = []
    for f in filters:
        m = (df.filt.values == f).astype(float)
        cols.append(m); cols.append(m * df.xc.values)
    cols.append(df.xc.values ** 2)
    return np.column_stack(cols)

def stacked_gamma(df, ycol="delta"):
    df = df[np.isfinite(df[ycol].values) & np.isfinite(df.xc.values)]
    X = design_stack(df); y = df[ycol].values
    coef, keep, resid = robust_lsq(X, y)
    gamma = float(coef[-1])
    se = np.nan
    if keep.sum() > X.shape[1]:
        s2 = float(np.sum(resid[keep] ** 2) / (keep.sum() - X.shape[1]))
        try:
            cov = s2 * np.linalg.pinv(X[keep].T @ X[keep]); se = float(np.sqrt(cov[-1, -1]))
        except np.linalg.LinAlgError:
            pass
    return dict(n=int(len(y)), nkeep=int(keep.sum()), gamma=gamma, se_gamma=se,
                rms=float(np.sqrt(np.mean(resid[keep] ** 2))) if keep.sum() else np.nan,
                span=float(df.m_pred.max() - df.m_pred.min()) if len(df) else np.nan)

def boot_stacked(df, ycol="delta", nboot=200, seed=20261214):
    sid = df.source_id.values
    uniq, inv = np.unique(sid, return_inverse=True)
    groups = [np.where(inv == i)[0] for i in range(len(uniq))]
    rng = np.random.default_rng(seed); gs = []
    Xall = design_stack(df); yall = df[ycol].values
    for _ in range(nboot):
        pick = rng.integers(0, len(uniq), len(uniq))
        idx = np.concatenate([groups[i] for i in pick])
        coef, *_ = np.linalg.lstsq(Xall[idx], yall[idx], rcond=None)
        gs.append(float(coef[-1]))
    gs = np.array(gs)
    return (float(np.std(gs, ddof=1)) if len(gs) > 1 else np.nan), int(len(gs))

# per-filter amended gamma (pivot = filter median), span>=1.0 and n>=100 law rule
rows = []
for f in filters:
    g = head[head.filt == f]
    span = float(g.m_pred.max() - g.m_pred.min())
    X = np.column_stack([np.ones(len(g)), g.xc.values, g.xc.values ** 2])
    coef, keep, resid = robust_lsq(X, g.delta.values)
    r = dict(filt=f, n=int(len(g)), n_src=int(g.source_id.nunique()), span=span, pivot=float(x0[f]),
             alpha=float(coef[0]), beta=float(coef[1]), gamma=float(coef[2]),
             rms=float(np.sqrt(np.mean(resid[keep] ** 2))), in_law=bool(len(g) >= 100 and span >= 1.0))
    # bootstrap over sources (unclipped LS on resamples) if in law
    if r["in_law"]:
        sid = g.source_id.values; uniq, inv = np.unique(sid, return_inverse=True)
        groups = [np.where(inv == i)[0] for i in range(len(uniq))]
        rng = np.random.default_rng(20261214); gs = []
        for _ in range(200):
            pick = rng.integers(0, len(uniq), len(uniq))
            idx = np.concatenate([groups[i] for i in pick])
            c2, *_ = np.linalg.lstsq(X[idx], g.delta.values[idx], rcond=None)
            gs.append(float(c2[2]))
        r["gamma_boot_se"] = float(np.std(gs, ddof=1)); r["nboot"] = int(len(gs))
    else:
        r["gamma_boot_se"] = np.nan; r["nboot"] = 0
    rows.append(r)
gf = pd.DataFrame(rows); gf.to_csv(f"{W}/amended_gamma_filter.csv", index=False)
print(gf.to_string(index=False), flush=True)

# stacked common gamma, pooled + TierB control
common = stacked_gamma(head)
se_c, nb_c = boot_stacked(head)
common.update(dict(gamma_boot_se=se_c, nboot=nb_c))
tb = stacked_gamma(tierb) if len(tierb) else dict(n=0, gamma=np.nan, se_gamma=np.nan, rms=np.nan, span=np.nan, nkeep=0)
print("stacked common:", common, "tierB:", tb, flush=True)

# per-detector stacked gamma with bootstrap; per-subfield analytic; quadrants analytic
det_rows = []
for det, g in head.groupby("det"):
    r = stacked_gamma(g)
    small = bool(r["n"] < 100)
    bse, nb = (np.nan, 0)
    if not small:
        bse, nb = boot_stacked(g)
    r.update(dict(det=int(det), gamma_boot_se=bse, nboot=nb, small=small))
    det_rows.append(r)
gd = pd.DataFrame(det_rows); gd.to_csv(f"{W}/amended_gamma_detector.csv", index=False)
sub_rows = []
for s, g in head.groupby("subfield"):
    r = stacked_gamma(g); r.update(dict(subfield=int(s), small=bool(r["n"] < 100))); sub_rows.append(r)
gsub = pd.DataFrame(sub_rows); gsub.to_csv(f"{W}/amended_gamma_subfield.csv", index=False)
q_rows = []
for (det, q), g in head.groupby(["det", "quadrant"]):
    r = stacked_gamma(g); r.update(dict(det=int(det), quadrant=int(q), small=bool(r["n"] < 100))); q_rows.append(r)
gq = pd.DataFrame(q_rows); gq.to_csv(f"{W}/amended_gamma_quadrant.csv", index=False)
print(gd.to_string(index=False)); print(gsub.to_string(index=False))

# planted P3 through the stacked fit
prows = []
for g_inj in (0.020, -0.020, 0.0):
    tmp = head.copy(); tmp["delta_p"] = tmp.delta.values + g_inj * tmp.xc.values ** 2
    r = stacked_gamma(tmp, ycol="delta_p")
    r.update(dict(g_inj=g_inj, gamma_diff=r["gamma"] - common["gamma"],
                  pass_tol=max(0.005, 0.25 * abs(g_inj)) if g_inj != 0 else 0.0))
    r["passed"] = bool(abs(r["gamma_diff"] - g_inj) <= r["pass_tol"]) if g_inj != 0 else bool(r["gamma_diff"] == 0.0)
    prows.append(r)
plant = pd.DataFrame(prows); plant.to_csv(f"{W}/amended_planted.csv", index=False)
print(plant.to_string(index=False))

summ = dict(amended_common={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in common.items()},
            amended_tierB={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in tb.items()},
            amended_pivots={str(k): float(v) for k, v in x0.items()},
            amended_per_filter={str(r.filt): dict(n=int(r.n), gamma=float(r.gamma),
                boot_se=(float(r.gamma_boot_se) if np.isfinite(r.gamma_boot_se) else None),
                span=float(r.span), in_law=bool(r.in_law)) for r in gf.itertuples()},
            amended_per_detector={str(int(r.det)): dict(n=int(r.n), gamma=float(r.gamma),
                boot_se=(float(r.gamma_boot_se) if np.isfinite(r.gamma_boot_se) else None)) for r in gd.itertuples()},
            amended_per_subfield={str(int(r.subfield)): dict(n=int(r.n), gamma=float(r.gamma), se=float(r.se_gamma)) for r in gsub.itertuples()},
            amended_planted_pass=bool(plant[plant.g_inj != 0]["passed"].all()),
            amended_planted=[dict(g_inj=float(r.g_inj), gamma=float(r.gamma), gamma_diff=float(r.gamma_diff), passed=bool(r.passed)) for r in plant.itertuples()],
            amended_n_quadrant_ok=int((~gq.small).sum()), amended_n_quadrant=int(len(gq)))
with open(f"{W}/amended_summary.json", "w") as f:
    json.dump(summ, f, indent=1, default=str)
with open(f"{W}/amended_summary.txt", "w") as f:
    f.write("AMENDED (A1) secondary within-baseline results; frozen 01 results stand as primary.\n")
    f.write(gf.to_string(index=False) + "\n"); f.write(str(common) + "\n"); f.write(str(tb) + "\n")
    f.write(gd.to_string(index=False) + "\n"); f.write(gsub.to_string(index=False) + "\n"); f.write(plant.to_string(index=False) + "\n")
print("DONE 01b_amended")
