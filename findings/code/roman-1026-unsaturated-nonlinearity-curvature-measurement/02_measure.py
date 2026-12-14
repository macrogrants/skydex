import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Calibration, estimators and controls per frozen RULES.md (1026nonlin, single F146 exposure)."""
import warnings; warnings.simplefilter("ignore")
import json
import numpy as np, pandas as pd

W = "work/muse_1026nonlin"
SEED0 = 1026000
EDGES = [13, 14, 15, 16, 17, 18, 19, 20, 21]
PIVOT = 19.5
DOM_LO, DOM_HI = 18.0, 21.0

U = pd.read_parquet(f"{W}/units_all.parquet")

def mad_sigma(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0: return np.nan
    return 1.4826 * np.median(np.abs(x - np.median(x)))

def fit_cal(df, magcol="mag_obs", cubic=False, iters=4):
    c = df.bp_rp.values.astype(float)
    y = (df[magcol].values - df.gaia_g.values).astype(float)
    cols = [np.ones_like(c), c, c ** 2] + ([c ** 3] if cubic else [])
    X = np.column_stack(cols)
    ok = np.isfinite(y)
    keep = ok.copy(); coef = None
    for _ in range(iters):
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        res = y - X @ coef
        s = mad_sigma(res[keep])
        if not np.isfinite(s) or s == 0: break
        nk = ok & (np.abs(res - np.median(res[keep])) <= 3.5 * s)
        if nk.sum() < 50: break
        if (nk == keep).all(): keep = nk; break
        keep = nk
    coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
    res = y[keep] - X[keep] @ coef
    return coef, keep, float(np.sqrt(np.mean(res ** 2))), float(mad_sigma(res))

def pred_mag(df, coef, gcol="gaia_g"):
    c = df.bp_rp.values.astype(float)
    X = np.column_stack([np.ones_like(c), c, c ** 2, c ** 3] if len(coef) == 4 else [np.ones_like(c), c, c ** 2])
    return df[gcol].values + X @ coef

def _clip(X, r, iters=3, nsig=3.0):
    keep = np.ones(len(r), bool); coef = None
    for _ in range(iters):
        coef, *_ = np.linalg.lstsq(X[keep], r[keep], rcond=None)
        res = r - X @ coef
        s = mad_sigma(res[keep])
        if not np.isfinite(s) or s == 0: break
        nk = np.abs(res - np.median(res[keep])) <= nsig * s
        if nk.sum() < 50 or (nk == keep).all(): break
        keep = nk
    coef, *_ = np.linalg.lstsq(X[keep], r[keep], rcond=None)
    return coef

def design_det(df):
    dets = sorted(set(df.det.values.astype(int)))
    di = {d: i for i, d in enumerate(dets)}
    D = np.zeros((len(df), len(dets)))
    D[np.arange(len(df)), [di[int(d)] for d in df.det.values]] = 1.0
    return D, dets

def qfit(df, rcol="r"):
    """Clipped OLS r = alpha_det + beta*x + q*x^2, x = mag_pred - PIVOT."""
    if len(df) < 20: return np.nan, np.nan, len(df)
    D, _ = design_det(df)
    x = df.mag_pred.values.astype(float) - PIVOT
    X = np.column_stack([D, x, x ** 2])
    coef = _clip(X, df[rcol].values.astype(float))
    return float(coef[-2]), float(coef[-1]), len(df)

def qfit_1det(df, rcol="r"):
    if len(df) < 20: return np.nan, np.nan, len(df)
    x = df.mag_pred.values.astype(float) - PIVOT
    X = np.column_stack([np.ones(len(df)), x, x ** 2])
    coef = _clip(X, df[rcol].values.astype(float))
    return float(coef[-2]), float(coef[-1]), len(df)

def kfit(df, rcol="logR"):
    """Secondary: logR = alpha_det - k*xF, xF = F_pred/F_pred(PIVOT). Clipped."""
    if len(df) < 20: return np.nan, len(df)
    D, _ = design_det(df)
    xF = 10 ** ((PIVOT - df.mag_pred.values.astype(float)) / 2.5)
    X = np.column_stack([D, xF])
    coef = _clip(X, df[rcol].values.astype(float))
    return float(-coef[-1]), len(df)

def in_dom(df):
    return df[(df.mag_pred.values >= DOM_LO) & (df.mag_pred.values < DOM_HI)].copy()

def binned(df, keys):
    out = []
    df = df[(df.mag_pred.values >= 13.0) & (df.mag_pred.values < 21.0)].copy()
    df["bidx"] = np.digitize(df.mag_pred.values, EDGES[1:-1], right=False)
    for k, sub in df.groupby(keys, observed=True):
        if not isinstance(k, tuple): k = (k,)
        ref = sub[sub.bidx.values == 6]["logR"].values  # [19,20)
        refmed = float(np.median(ref)) if len(ref) else np.nan
        refr = sub[sub.bidx.values == 6]["r"].values
        for bi in range(8):
            s = sub[sub.bidx.values == bi]
            if len(s) == 0: continue
            lr = s.logR.values
            med_lr = float(np.median(lr)); med_r = float(np.median(s.r.values))
            row = dict(zip(keys, k))
            row.update(bin_lo=EDGES[bi], bin_hi=EDGES[bi + 1], n=int(len(s)),
                       med_r=med_r, se_r=float(mad_sigma(s.r.values) / np.sqrt(len(s))) if len(s) > 1 else np.nan,
                       med_logR=med_lr, dlogR=float(med_lr - refmed) if np.isfinite(refmed) else np.nan,
                       dmed=float(med_r - float(np.median(refr))) if len(refr) else np.nan,
                       sep_med=float(np.median(s.sep.values)))
            out.append(row)
    return pd.DataFrame(out)

def amp_A(df):
    a = df[(df.mag_pred.values >= 18) & (df.mag_pred.values < 19)]["r"].values
    b = df[(df.mag_pred.values >= 19) & (df.mag_pred.values < 20)]["r"].values
    if len(a) == 0 or len(b) == 0: return np.nan
    return float(np.median(a) - np.median(b))

# ---- headline pool (before calibration colour range)
pool = U[(U.sep.values <= 0.10) & (U.isolated.values) & (U.satbit.values == 0) &
         (U.nonlinbit.values == 0) & (U.vari.values != "VARIABLE")].copy()
print("headline pool (sep.1, iso, sat0, nonlin0, nonvar)", len(pool), flush=True)
anch = pool[(pool.gaia_g.values >= 17.0) & (pool.gaia_g.values < 20.0)]
coef, keep, rms, mad = fit_cal(anch)
clo = float(anch.bp_rp.values[keep].min()); chi = float(anch.bp_rp.values[keep].max())
print("cal coef", coef, "n_anchor", len(anch), "inliers", int(keep.sum()), "rms", rms, "mad", mad, "colour", clo, chi, flush=True)
cal = pd.DataFrame([dict(filt="f146", a=coef[0], b=coef[1], c2=coef[2], n_anchor=int(len(anch)),
                         n_inlier=int(keep.sum()), rms=rms, mad=mad, colour_lo=clo, colour_hi=chi)])
cal.to_csv(f"{W}/calibration.csv", index=False)

H = pool[(pool.bp_rp.values >= clo) & (pool.bp_rp.values <= chi)].copy()
H["mag_pred"] = pred_mag(H, coef)
H["r"] = H.mag_obs.values - H.mag_pred.values
H["logR"] = -0.4 * H.r.values
H.to_parquet(f"{W}/units.parquet", index=False)
print("headline units", len(H), "sources", H.source_id.nunique(), "dets", sorted(set(H.det.values)), flush=True)

# ---- tiers: all sep<=0.10 units (isolated or not, incl satbit) with primary calibration
tier_sub = U[(U.sep.values <= 0.10)].copy()
tier_sub["mag_pred"] = pred_mag(tier_sub, coef)
tier_sub = tier_sub[(tier_sub.mag_pred.values >= 13.0) & (tier_sub.mag_pred.values < 21.0)]
tier_sub["bidx"] = np.digitize(tier_sub.mag_pred.values, EDGES[1:-1], right=False)
trows = []
for bi in range(8):
    s = tier_sub[tier_sub.bidx.values == bi]
    trows.append(dict(bin_lo=EDGES[bi], bin_hi=EDGES[bi + 1], n=int(len(s)),
                      n_sat0=int((s.satbit.values == 0).sum()), n_sat_pos=int((s.satbit.values > 0).sum()),
                      n_sat0_nonlin0_iso_nonvar=int(((s.satbit.values == 0) & (s.nonlinbit.values == 0) &
                                                    s.isolated.values & (s.vari.values != "VARIABLE")).sum())))
tiers = pd.DataFrame(trows); tiers.to_csv(f"{W}/tiers.csv", index=False)
print(tiers.to_string(), flush=True)

Hp = H.copy(); Hp["pool"] = 1
bins_pooled = binned(Hp, ["pool"]); bins_pooled.drop(columns=["pool"]).to_csv(f"{W}/bins_pooled.csv", index=False)
bins_perdet = binned(H, ["det"]); bins_perdet.to_csv(f"{W}/bins_perdet.csv", index=False)

# ---- pooled curvature + controls
d = in_dom(H)
beta, q, n = qfit(d)
A = amp_A(d)
kpool, _ = kfit(d)
print(f"pooled q={q:+.5f} beta={beta:+.5f} A={A:+.4f} k={kpool:+.6f} n_dom={n}", flush=True)

ctrl = []
def add(name, qq, note=""):
    ctrl.append(dict(ctrl=name, q=float(qq) if np.isfinite(qq) else np.nan, note=note))

# C1 permutation of r within det strata, 200 reps
qs = []
detv = d.det.values; rv = d.r.values.copy()
for i in range(200):
    rng = np.random.default_rng(SEED0 + i)
    rp = rv.copy()
    for dv in sorted(set(detv)):
        m = detv == dv
        rp[m] = rng.permutation(rv[m])
    qs.append(qfit(d.assign(r=rp))[1])
qs = np.array(qs)
qsd = float(qs.std(ddof=1)); qp99 = float(np.quantile(np.abs(qs), 0.99)); qexc = float(np.mean(np.abs(qs) >= abs(q)))
add("C1_perm_pooled", q, f"sd={qsd:.5f} p99abs={qp99:.5f} exceed={qexc:.3f}")
# C2 split-half (source_id>>7)&1
half = ((d.source_id.values.astype(np.int64) >> 7) & 1) == 0
for hn, m in [("h0", half), ("h1", ~half)]:
    add(f"C2_split_{hn}", qfit(d[m])[1] if m.sum() > 50 else np.nan, f"n={int(m.sum())}")
# C3a cubic-colour refit
coef3, keep3, _, _ = fit_cal(anch, cubic=True)
clo3 = float(anch.bp_rp.values[keep3].min()); chi3 = float(anch.bp_rp.values[keep3].max())
d3 = d[(d.bp_rp.values >= clo3) & (d.bp_rp.values <= chi3)].copy()
d3["r"] = d3.mag_obs.values - pred_mag(d3, coef3)
q_cubic = qfit(d3)[1]; add("C3a_cubic", q_cubic, f"n={len(d3)}")
d3_full = H[(H.bp_rp.values >= clo3) & (H.bp_rp.values <= chi3)].copy()
d3_full["r"] = d3_full.mag_obs.values - pred_mag(d3_full, coef3)
# C3b terciles
bp = d.bp_rp.values; t1, t2 = np.quantile(bp, [1/3, 2/3])
terc = {}
for name, m in [("blue", bp < t1), ("mid", (bp >= t1) & (bp < t2)), ("red", bp >= t2)]:
    qq = qfit(d[m])[1] if m.sum() > 50 else np.nan
    terc[name] = qq
    add(f"C3b_{name}", qq, f"n={int(m.sum())} edges={t1:.3f}/{t2:.3f}")
# C4 anchor G[18,20]
anch4 = pool[(pool.gaia_g.values >= 18.0)]
coef4, keep4, _, _ = fit_cal(anch4)
d4 = in_dom(H.copy()); d4["r"] = d4.mag_obs.values - pred_mag(d4, coef4)
deg = "identical anchor set to primary (all headline G>=18): degenerate sensitivity" if set(anch4.source_id.values) == set(anch.source_id.values) else ""
add("C4_anchor18", qfit(d4)[1], f"A={amp_A(d4):+.4f} n_anchor={len(anch4)} {deg}")
# C5 sep<=0.05 subset of headline; loose (0.10,0.50]
d5 = d[d.sep.values <= 0.05]
add("C5_sep005", qfit(d5)[1] if len(d5) > 50 else np.nan, f"n={len(d5)}")
subL = U[(U.sep.values > 0.10) & (U.sep.values <= 0.50) & (U.isolated.values) & (U.satbit.values == 0) &
         (U.nonlinbit.values == 0) & (U.vari.values != "VARIABLE")].copy()
if len(subL):
    subL["mag_pred"] = pred_mag(subL, coef)
    subL["r"] = subL.mag_obs.values - subL.mag_pred.values
    subL["logR"] = -0.4 * subL.r.values
    subL = subL[(subL.bp_rp.values >= clo) & (subL.bp_rp.values <= chi)]
    dL = in_dom(subL)
    add("C5_loose", qfit(dL)[1] if len(dL) > 50 else np.nan, f"n={len(dL)}")
else:
    add("C5_loose", np.nan, "n=0")
# C6 no isolation
pool6 = U[(U.sep.values <= 0.10) & (U.satbit.values == 0) & (U.nonlinbit.values == 0) & (U.vari.values != "VARIABLE")].copy()
pool6["mag_pred"] = pred_mag(pool6, coef); pool6["r"] = pool6.mag_obs.values - pool6.mag_pred.values
pool6["logR"] = -0.4 * pool6.r.values
pool6 = pool6[(pool6.bp_rp.values >= clo) & (pool6.bp_rp.values <= chi)]
d6 = in_dom(pool6)
add("C6_noiso", qfit(d6)[1] if len(d6) > 50 else np.nan, f"n={len(d6)}")
# C8 anchor-only
da = d[(d.gaia_g.values >= 17.0) & (d.gaia_g.values < 20.0)]
q_anchor = qfit(da)[1] if len(da) > 50 else np.nan
add("C8_anchor_only", q_anchor, f"n={len(da)}")
# C9b detector parity (labelled replacement; epoch NOT feasible, single exposure)
for hn, m in [("even", (d.det.values.astype(int) % 2) == 0), ("odd", (d.det.values.astype(int) % 2) == 1)]:
    add(f"C9b_detparity_{hn}", qfit(d[m])[1] if m.sum() > 50 else np.nan, f"n={int(m.sum())}")
# C10 aper08 second estimator
H["mag_aper08"] = 31.4 - 2.5 * np.log10(np.where(H.aper08_flux.values > 0, H.aper08_flux.values, np.nan))
anchA = H[(H.gaia_g.values >= 17.0) & np.isfinite(H.mag_aper08.values)]
coefA, keepA, rmsA, _ = fit_cal(anchA, magcol="mag_aper08")
dA = in_dom(H.copy()); dA["r"] = dA.mag_aper08.values - pred_mag(dA, coefA)
q_aper = qfit(dA)[1] if len(dA) > 50 else np.nan
add("C10_aper08", q_aper, f"coef={coefA} calRMS={rmsA:.4f} n={len(dA)}")
pd.DataFrame(ctrl).to_csv(f"{W}/controls.csv", index=False)

# C7 planted (+, -, 0) through identical fit
prows = []
for sign, sname in [(1.0, "pos"), (-1.0, "neg"), (0.0, "zero")]:
    delta = np.where(d.mag_pred.values < PIVOT, sign * 0.08 * ((PIVOT - d.mag_pred.values) / 1.5) ** 2, 0.0)
    dpl = d.copy(); dpl["r"] = d.r.values + delta
    q_pl = qfit(dpl)[1]
    dfit = d.copy(); dfit["r"] = delta
    q_fd = qfit(dfit)[1]
    incr = q_pl - q
    ok = bool(abs(incr - q_fd) <= 0.25 * abs(q_fd)) if (sname != "zero" and q_fd != 0) else bool(abs(incr) < 1e-12)
    prows.append(dict(sign=sname, q_real=q, q_planted=q_pl, increment=incr, q_plant_fit=q_fd, pass_band=ok))
    print("planted", sname, q_pl, incr, q_fd, ok, flush=True)
planted = pd.DataFrame(prows); planted.to_csv(f"{W}/planted.csv", index=False)

# pooled row
spread = float(np.quantile(d.mag_pred.values, 0.9) - np.quantile(d.mag_pred.values, 0.1)) if len(d) else 0.0
nb10 = int(sum(((d.mag_pred.values >= lo) & (d.mag_pred.values < hi)).sum() >= 10 for lo, hi in [(18, 19), (19, 20), (20, 21)]))
pooled = pd.DataFrame([dict(filt="f146", beta=beta, q=q, q_scramble_sd=qsd, q_scramble_p99abs=qp99,
                            exceed=qexc, A=A, k_pooled=kpool, n=n, n_det=int(d.det.nunique()),
                            dom_lo=DOM_LO, dom_hi=DOM_HI, spread=spread, nbins10=nb10,
                            measurable=bool(n >= 200 and nb10 >= 2))])
pooled.to_csv(f"{W}/curvature_pooled.csv", index=False)

# A4 diagnostic: linear faint [19,21) -> excess in [18,19)
diag_rows = []
faint = d[(d.mag_pred.values >= 19) & (d.mag_pred.values < 21)]
bright = d[(d.mag_pred.values >= 18) & (d.mag_pred.values < 19)]
def lin_excess(fdf, bdf):
    X = np.column_stack([design_det(fdf)[0], fdf.mag_pred.values - PIVOT])
    coefL, *_ = np.linalg.lstsq(X, fdf.r.values, rcond=None)
    dets_here = design_det(fdf)[1]
    Db, _ = design_det(bdf)  # column order may differ if dets subsets differ; rebuild aligned
    Dfull = np.zeros((len(bdf), len(dets_here)))
    di = {v: i for i, v in enumerate(dets_here)}
    okb = np.array([int(v) in di for v in bdf.det.values])
    Dfull[np.arange(len(bdf))[okb], [di[int(v)] for v in bdf.det.values[okb]]] = 1.0
    Xb = np.column_stack([Dfull, bdf.mag_pred.values - PIVOT])
    return float(np.median(bdf.r.values[okb] - (Xb @ coefL)[okb]))
if len(bright) >= 20 and len(faint) >= 50:
    exc = lin_excess(faint, bright)
    boots = []
    rng = np.random.default_rng(SEED0 + 999)
    for _ in range(200):
        fb = faint.iloc[rng.integers(0, len(faint), len(faint))]
        bb = bright.iloc[rng.integers(0, len(bright), len(bright))]
        try: boots.append(lin_excess(fb, bb))
        except Exception: pass
    diag_rows.append(dict(filt="f146", excess_18_19=exc, se=float(np.std(boots, ddof=1)) if boots else np.nan,
                          n_bright=int(len(bright)), n_faint=int(len(faint))))
else:
    diag_rows.append(dict(filt="f146", excess_18_19=np.nan, se=np.nan, n_bright=int(len(bright)), n_faint=int(len(faint))))
pd.DataFrame(diag_rows).to_csv(f"{W}/bright_excess_diag.csv", index=False)
print("diag", diag_rows, flush=True)

# per-detector cells
cell_rows = []
for det, sub in H.groupby("det"):
    dd_ = in_dom(sub)
    if len(dd_) < 30: continue
    bq, qq, nn = qfit_1det(dd_)
    bb = np.digitize(dd_.mag_pred.values, [19, 20], right=False)
    nb = int(sum((np.bincount(bb, minlength=3) >= 10)))
    sp = float(np.quantile(dd_.mag_pred.values, 0.9) - np.quantile(dd_.mag_pred.values, 0.1)) if len(dd_) else 0.0
    meas = bool(nn >= 100 and nb >= 2 and sp >= 1.0)
    sd = p99 = exc = np.nan
    if meas:
        qcs = []
        rv2 = dd_.r.values.copy()
        for i in range(200):
            rng = np.random.default_rng(SEED0 + i)
            qcs.append(qfit_1det(dd_.assign(r=rng.permutation(rv2)))[1])
        qcs = np.array(qcs); sd = float(qcs.std(ddof=1)); p99 = float(np.quantile(np.abs(qcs), 0.99)); exc = float(np.mean(np.abs(qcs) >= abs(qq)))
    hh = ((dd_.source_id.values.astype(np.int64) >> 7) & 1) == 0
    qh0 = qfit_1det(dd_[hh])[1] if hh.sum() > 30 else np.nan
    qh1 = qfit_1det(dd_[~hh])[1] if (~hh).sum() > 30 else np.nan
    kc_, _ = kfit(dd_) if len(dd_) >= 20 else (np.nan, 0)
    cell_rows.append(dict(det=int(det), beta=bq, q=qq, A=amp_A(dd_), k=kc_, n=nn, nbins10=nb, spread=sp,
                          measurable=meas, q_scramble_sd=sd, q_p99abs=p99, exceed=exc, q_half0=qh0, q_half1=qh1))
cells = pd.DataFrame(cell_rows)
if len(cells):
    cells["scr_pass"] = (cells.q.abs() > 3 * cells.q_scramble_sd) & (cells.q.abs() > cells.q_p99abs)
    cells["half_pass"] = (np.sign(cells.q_half0) == np.sign(cells.q_half1)) & (np.sign(cells.q) == np.sign(cells.q_half0))
    # cubic per-cell q
    qcub = []
    for det in cells.det.values:
        s3 = d3_full[(d3_full.det.values == det)]
        s3d = in_dom(s3)
        qcub.append(qfit_1det(s3d)[1] if len(s3d) >= 30 else np.nan)
    cells["q_cubic"] = qcub
    cells["cubic_pass"] = ((np.sign(cells.q_cubic) == np.sign(cells.q)) &
                           (cells.q_cubic.abs() >= 0.5 * cells.q.abs()) & (cells.q_cubic.abs() <= 2.0 * cells.q.abs()))
    cells["flag_signal"] = cells.measurable & cells.scr_pass.fillna(False) & cells.half_pass.fillna(False) & cells.cubic_pass.fillna(False)
cells.to_csv(f"{W}/curvature_perdet.csv", index=False)
print(cells.to_string() if len(cells) else "no cells", flush=True)

summ = []
summ.append(f"headline units {len(H)} from {H.source_id.nunique()} sources; detectors {sorted(set(H.det.values.astype(int)))}")
summ.append("calibration:\n" + cal.to_string(index=False))
summ.append("tiers:\n" + tiers.to_string(index=False))
summ.append("pooled:\n" + pooled.to_string(index=False))
summ.append("controls:\n" + pd.DataFrame(ctrl).to_string(index=False))
summ.append("planted:\n" + planted.to_string(index=False))
summ.append("diag:\n" + pd.DataFrame(diag_rows).to_string(index=False))
if len(cells):
    summ.append(f"measurable cells {int(cells.measurable.sum())}; flagged {int(cells.flag_signal.sum()) if 'flag_signal' in cells else 0}")
    summ.append("perdet:\n" + cells.to_string(index=False))
summ.append(f"A={A:+.4f} mag; terciles blue/mid/red = {terc.get('blue'):+.4f}/{terc.get('mid'):+.4f}/{terc.get('red'):+.4f}; anchor-only q={q_anchor:+.4f}")
open(f"{W}/summary_numbers.txt", "w").write("\n".join(summ) + "\n")
print("\n".join(summ))
print("DONE measure")
