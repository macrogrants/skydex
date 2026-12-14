import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json
import numpy as np, pandas as pd

W = "work/muse_bulgenonlin"; os.makedirs(W, exist_ok=True)
SRC = "work/muse_bulgebrightflux/controls_calib.csv"
COLS = ["exp", "filt", "subfield", "kind_exp", "source_id", "G", "bp_rp", "sep_arcsec", "sep2_arcsec",
        "ambiguous", "tier", "nn_sig_px", "x_psf", "y_psf", "det", "psf_flux", "psf_flux_err", "kron_flux",
        "aper01_flux", "aper02_flux", "aper04_flux", "aper08_flux", "image_flags", "psf_flags",
        "sharpness", "is_extended", "nn_distance"]
d = pd.read_csv(SRC, usecols=COLS)
d["ambiguous"] = d["ambiguous"].astype(str).str.lower().isin(["true", "1"])
d["is_extended"] = d["is_extended"].astype(str).str.lower().isin(["true", "1"])
d["snr"] = d.psf_flux / d.psf_flux_err.where(d.psf_flux_err > 0)
d["quadrant"] = ((d.y_psf >= 2044).astype(int) * 2 + (d.x_psf >= 2044).astype(int))

def base_mask(df):
    return ((df.G >= 13.0) & (df.G < 17.5) & (df.sep_arcsec <= 0.5) & (~df.ambiguous) &
            (df.psf_flags == 0) & ((df.image_flags.astype(int) & 2) == 0) &
            (df.sharpness >= 0.4) & (df.sharpness <= 1.3) & (~df.is_extended) &
            np.isfinite(df.bp_rp) & np.isfinite(df.G) & np.isfinite(df.psf_flux) &
            (df.psf_flux > 0) & (df.snr > 20))

def robust_lsq(X, y, iters=3, nsig=4.0):
    X = np.asarray(X, float); y = np.asarray(y, float)
    keep = np.ones(len(y), bool)
    coef = np.full(X.shape[1], np.nan)
    for _ in range(iters):
        if keep.sum() <= X.shape[1] + 2:
            break
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X @ coef
        s = 1.4826 * np.median(np.abs(r[keep] - np.median(r[keep])))
        if not np.isfinite(s) or s <= 0:
            break
        keep = np.abs(r - np.median(r[keep])) <= nsig * s
    resid = y - X @ coef
    return coef, keep, resid

def design_transform(g, c):
    return np.column_stack([np.ones(len(g)), g, c, c * c])

def fit_gamma(mpred, delta, clip=True):
    m = np.isfinite(mpred) & np.isfinite(delta) & (mpred >= 13.0) & (mpred <= 22.0)
    x = mpred[m] - 18.0; y = np.asarray(delta)[m]
    n = len(y)
    if n < 10:
        return dict(n=int(n), alpha=np.nan, beta=np.nan, gamma=np.nan, se_gamma=np.nan, rms=np.nan, nclip=0, span=np.nan)
    X = np.column_stack([np.ones(n), x, x * x])
    if clip:
        coef, keep, resid = robust_lsq(X, y)
    else:
        coef, *_ = np.linalg.lstsq(X, y, rcond=None); keep = np.ones(n, bool); resid = y - X @ coef
    rk = resid[keep]; nk = int(keep.sum())
    rms = float(np.sqrt(np.mean(rk ** 2))) if nk else np.nan
    se = np.nan
    if nk > 3:
        s2 = float(np.sum(rk ** 2) / (nk - 3))
        try:
            cov = s2 * np.linalg.inv(X[keep].T @ X[keep]); se = float(np.sqrt(cov[2, 2]))
        except np.linalg.LinAlgError:
            se = np.nan
    return dict(n=n, nkeep=nk, nclip=int(n - nk), alpha=float(coef[0]), beta=float(coef[1]),
                gamma=float(coef[2]), se_gamma=se, rms=rms, span=float(mpred[m].max() - mpred[m].min()))

def bootstrap_gamma(mpred, delta, source_id, nboot=200, seed=20261214):
    m = np.isfinite(mpred) & np.isfinite(delta) & (mpred >= 13.0) & (mpred <= 22.0)
    mp = np.asarray(mpred)[m]; dl = np.asarray(delta)[m]; sid = np.asarray(source_id)[m]
    uniq, inv = np.unique(sid, return_inverse=True)
    groups = [np.where(inv == i)[0] for i in range(len(uniq))]
    rng = np.random.default_rng(seed)
    gs = []
    for _ in range(nboot):
        pick = rng.integers(0, len(uniq), len(uniq))
        idx = np.concatenate([groups[i] for i in pick])
        r = fit_gamma(mp[idx], dl[idx], clip=False)
        if np.isfinite(r["gamma"]):
            gs.append(r["gamma"])
    gs = np.array(gs)
    return (float(np.std(gs, ddof=1)) if len(gs) > 1 else np.nan), int(len(gs))

# ---- headline / TierB selection (frozen cuts) ----
bm = base_mask(d)
head_pre = d[bm & (d.tier == "A")].copy()
tierb_pre = d[bm & (d.tier == "B")].copy()
funnel = []
for name, dfm in [("pool_all", d), ("base_clean", d[bm]), ("tierA_pre", head_pre), ("tierB_pre", tierb_pre)]:
    funnel.append(dict(stage=name, n=int(len(dfm)), n_src=int(dfm.source_id.nunique()) if len(dfm) else 0))
    if len(dfm):
        for f, g in dfm.groupby("filt"):
            funnel.append(dict(stage=f"{name}:{f}", n=int(len(g)), n_src=int(g.source_id.nunique())))
pd.DataFrame(funnel).to_csv(f"{W}/sample_counts.csv", index=False)

# ---- reference fits per filter (psf and kron), faint subset G>=15 ----
cal_rows = []
coef_psf, coef_kron, colour_lo_hi, headline_filters = {}, {}, {}, []
for f in sorted(head_pre.filt.unique()):
    g = head_pre[head_pre.filt == f]
    ref = g[g.G >= 15.0]
    nref = len(ref)
    row = dict(filt=f, n_tierA_clean=int(len(g)), n_ref=int(nref))
    ok = nref >= 200
    row["headline_filter"] = bool(ok)
    if ok:
        headline_filters.append(f)
        lo, hi = np.quantile(ref.bp_rp.values, [0.01, 0.99])
        colour_lo_hi[f] = (float(lo), float(hi))
        X = design_transform(ref.G.values, ref.bp_rp.values)
        c, keep, resid = robust_lsq(X, np.log10(ref.psf_flux.values))
        coef_psf[f] = c
        row.update(dict(n_ref_keep=int(keep.sum()), a=float(c[0]), b_G=float(c[1]), c_col=float(c[2]), d_col2=float(c[3]),
                        rms_dex=float(np.sqrt(np.mean(resid[keep] ** 2))), colour_lo=float(lo), colour_hi=float(hi)))
        rk = ref[(ref.kron_flux > 0) & np.isfinite(ref.kron_flux)]
        ck, keepk, residk = robust_lsq(design_transform(rk.G.values, rk.bp_rp.values), np.log10(rk.kron_flux.values))
        coef_kron[f] = ck
        row.update(dict(kron_n_ref=int(len(rk)), kron_n_keep=int(keepk.sum()), kron_a=float(ck[0]), kron_b_G=float(ck[1]),
                        kron_c_col=float(ck[2]), kron_d_col2=float(ck[3]),
                        kron_rms_dex=float(np.sqrt(np.mean(residk[keepk] ** 2)))))
    cal_rows.append(row)
cal = pd.DataFrame(cal_rows); cal.to_csv(f"{W}/calibration.csv", index=False)
print(cal.to_string(index=False), flush=True)

def add_residuals(df, flux_col="psf_flux", coefs=None, gcol="G", ccol="bp_rp", suffix=""):
    df = df.copy()
    mp = np.full(len(df), np.nan); mo = np.full(len(df), np.nan)
    for f, c in coefs.items():
        m = (df.filt.values == f)
        if m.sum() == 0:
            continue
        lo, hi = colour_lo_hi[f]
        incol = (df[ccol].values >= lo) & (df[ccol].values <= hi)
        use = m & incol
        X = design_transform(df[gcol].values, df[ccol].values)
        mp[use] = 31.4 - 2.5 * (X[use] @ c)
        fl = df[flux_col].values
        good = use & np.isfinite(fl) & (fl > 0)
        mo[good] = 31.4 - 2.5 * np.log10(fl[good])
    df[f"m_pred{suffix}"] = mp; df[f"m_obs{suffix}"] = mo; df[f"delta{suffix}"] = mo - mp
    return df

head = head_pre[head_pre.filt.isin(headline_filters)].copy()
head = add_residuals(head, "psf_flux", coef_psf, suffix="")
head = add_residuals(head, "kron_flux", coef_kron, suffix="_kron")
n_before = len(head)
head["in_colour"] = np.isfinite(head.m_pred)
head_fit = head[head.in_colour & (head.m_pred >= 13.0) & (head.m_pred <= 22.0)].copy()
tierb = tierb_pre[tierb_pre.filt.isin(headline_filters)].copy()
tierb = add_residuals(tierb, "psf_flux", coef_psf, suffix="")
tierb_fit = tierb[np.isfinite(tierb.m_pred) & (tierb.m_pred >= 13.0) & (tierb.m_pred <= 22.0)].copy()
print(f"headline rows: tierA_clean={len(head_pre)} headline_filters={headline_filters} "
      f"after_colour_guard+mpred_range={len(head_fit)} tierB_fit={len(tierb_fit)}", flush=True)
head_fit.to_csv(f"{W}/headline_rows.csv", index=False)
tierb_fit.to_csv(f"{W}/tierb_rows.csv", index=False)

EDGES = np.array([13, 14.5, 15.5, 16.5, 17.5, 18.5, 19.5, 20.5, 22.0])
def bin_rows(df, group_cols, delta_col="delta", mpred_col="m_pred"):
    rows = []
    keys = [("pooled",)] if not group_cols else list(df.groupby(group_cols).groups.keys())
    if not group_cols:
        groups = [(("pooled",), df)]
    else:
        groups = []
        for k, idx in df.groupby(group_cols).groups.items():
            kk = k if isinstance(k, tuple) else (k,)
            groups.append((kk, df.loc[idx]))
    for kk, g in groups:
        rec = {c: v for c, v in zip(group_cols, kk)}
        if not group_cols:
            rec = {"group": "pooled"}
        for i in range(len(EDGES) - 1):
            m = (g[mpred_col].values >= EDGES[i]) & (g[mpred_col].values < EDGES[i + 1])
            vals = g[delta_col].values[m]; vals = vals[np.isfinite(vals)]
            med = float(np.median(vals)) if len(vals) else np.nan
            mad = float(1.4826 * np.median(np.abs(vals - med))) if len(vals) else np.nan
            r = dict(rec); r.update(dict(bin_lo=float(EDGES[i]), bin_hi=float(EDGES[i + 1]), n=int(len(vals)),
                                         median_delta=med, mad_delta=mad))
            rows.append(r)
    return pd.DataFrame(rows)

def gamma_table(df, group_cols, delta_col="delta", mpred_col="m_pred", boot=False, min_n=100, label=""):
    rows = []
    if not group_cols:
        groups = [((), df)]
    else:
        groups = [(k if isinstance(k, tuple) else (k,), g) for k, g in df.groupby(group_cols)]
    for kk, g in groups:
        r = fit_gamma(g[mpred_col].values, g[delta_col].values)
        rec = {c: v for c, v in zip(group_cols, kk)}
        if not group_cols:
            rec = {"group": label or "pooled"}
        rec.update(r)
        rec["small"] = bool(r["n"] < min_n or not (np.isfinite(r["span"]) and r["span"] >= 3.0))
        rec["gamma_boot_se"] = np.nan; rec["nboot"] = 0
        if boot and not rec["small"]:
            se, nb = bootstrap_gamma(g[mpred_col].values, g[delta_col].values, g.source_id.values)
            rec["gamma_boot_se"] = se; rec["nboot"] = nb
        rows.append(rec)
    return pd.DataFrame(rows)

plain = lambda df, **kw: gamma_table(df, **kw)
g_pooled = gamma_table(head_fit, [], boot=True, label="pooled")
g_filt = gamma_table(head_fit, ["filt"], boot=True)
g_det = gamma_table(head_fit, ["det"], boot=True)
g_sub = gamma_table(head_fit, ["subfield"], boot=False)
g_quad = gamma_table(head_fit, ["det", "quadrant"], boot=False)
g_fd = gamma_table(head_fit, ["filt", "det"], boot=False)
g_pooled.to_csv(f"{W}/gamma_pooled.csv", index=False)
g_filt.to_csv(f"{W}/gamma_filter.csv", index=False)
g_det.to_csv(f"{W}/gamma_detector.csv", index=False)
g_sub.to_csv(f"{W}/gamma_subfield.csv", index=False)
g_quad.to_csv(f"{W}/gamma_quadrant.csv", index=False)
g_fd.to_csv(f"{W}/gamma_filter_detector.csv", index=False)

bins_pooled = bin_rows(head_fit, [])
bins_filt = bin_rows(head_fit, ["filt"])
bins_det = bin_rows(head_fit, ["det"])
bins_sub = bin_rows(head_fit, ["subfield"])
bins_quad = bin_rows(head_fit, ["det", "quadrant"])
bins_pooled.to_csv(f"{W}/bins_pooled.csv", index=False)
bins_filt.to_csv(f"{W}/bins_filter.csv", index=False)
bins_det.to_csv(f"{W}/bins_detector.csv", index=False)
bins_sub.to_csv(f"{W}/bins_subfield.csv", index=False)
bins_quad.to_csv(f"{W}/bins_quadrant.csv", index=False)

# ---- controls ----
controls = []
def add_control(name, group, df, delta_col="delta", mpred_col="m_pred"):
    r = fit_gamma(df[mpred_col].values, df[delta_col].values)
    r.update(dict(control=name, group=str(group)))
    controls.append(r); return r

real_pooled = g_pooled.iloc[0].to_dict()
# C1 colour/G shuffle within filter
sh = head_fit.copy()
rng = np.random.default_rng(20261214)
pair = sh[["G", "bp_rp"]].values.copy()
for f in sh.filt.unique():
    m = np.where(sh.filt.values == f)[0]
    perm = rng.permutation(m)
    pair[m] = sh[["G", "bp_rp"]].values[perm]
sh["G_shuf"] = pair[:, 0]; sh["bp_shuf"] = pair[:, 1]
sh2 = add_residuals(sh, "psf_flux", coef_psf, gcol="G_shuf", ccol="bp_shuf", suffix="_shuf")
c1 = add_control("C1_gaia_shuffle", "pooled", sh2, delta_col="delta_shuf", mpred_col="m_pred_shuf")
# C2 detector shuffle dispersion
det_gammas_real = g_det.loc[~g_det.small, "gamma"].dropna().values
shuf_std = []
for s in range(20):
    r2 = np.random.default_rng(7000 + s)
    tmp = head_fit.copy(); tmp["det"] = r2.permutation(tmp.det.values)
    gt = gamma_table(tmp, ["det"], boot=False)
    v = gt.loc[~gt.small, "gamma"].dropna().values
    if len(v) >= 5:
        shuf_std.append(float(np.std(v, ddof=1)))
controls.append(dict(control="C2_detector_shuffle", group="across_detector_std", n=int(len(det_gammas_real)),
                     alpha=np.nan, beta=np.nan, gamma=float(np.std(det_gammas_real, ddof=1)) if len(det_gammas_real) > 1 else np.nan,
                     se_gamma=float(np.median(shuf_std)) if shuf_std else np.nan, rms=np.nan, nclip=0, span=np.nan,
                     note=f"shuffle_std_median={np.median(shuf_std) if shuf_std else np.nan:.6g} range=[{min(shuf_std) if shuf_std else np.nan:.6g},{max(shuf_std) if shuf_std else np.nan:.6g}] nshuf={len(shuf_std)}"))
# C3 TierB
add_control("C3_tierB", "pooled", tierb_fit)
for f, g in tierb_fit.groupby("filt"):
    add_control("C3_tierB", f, g)
# C4 split-half exposures
exps_sorted = sorted(head_fit.exp.unique())
for parity in (0, 1):
    sel = [e for i, e in enumerate(exps_sorted) if i % 2 == parity]
    add_control("C4_split_half_exposures", f"parity{parity}", head_fit[head_fit.exp.isin(sel)])
# C5 reference self-check
for f in headline_filters:
    add_control("C5_reference_only", f, head_fit[(head_fit.filt == f) & (head_fit.G >= 15.0)])
# C6 kron
add_control("C6_kron", "pooled", head_fit, delta_col="delta_kron", mpred_col="m_pred_kron")
for f, g in head_fit.groupby("filt"):
    add_control("C6_kron", f, g, delta_col="delta_kron", mpred_col="m_pred_kron")
for det, g in head_fit.groupby("det"):
    add_control("C6_kron", f"det{int(det)}", g, delta_col="delta_kron", mpred_col="m_pred_kron")
# C7 colour terciles (pooled headline edges)
qs = np.quantile(head_fit.bp_rp.values, [1/3, 2/3])
for i, (lo, hi) in enumerate([(-np.inf, qs[0]), (qs[0], qs[1]), (qs[1], np.inf)]):
    m = (head_fit.bp_rp.values >= lo) & (head_fit.bp_rp.values < hi if np.isfinite(hi) else True)
    add_control("C7_colour_tercile", f"tercile{i+1}", head_fit[m])
ctrl = pd.DataFrame(controls); ctrl.to_csv(f"{W}/controls.csv", index=False)

# ---- planted validation ----
plant_rows = []
x_all = head_fit.m_pred.values - 18.0
for g_inj in (0.020, -0.020, 0.0):
    fp = head_fit.psf_flux.values * 10 ** (-0.4 * g_inj * x_all ** 2)
    mp_obs = 31.4 - 2.5 * np.log10(fp)
    dl = mp_obs - head_fit.m_pred.values
    r = fit_gamma(head_fit.m_pred.values, dl)
    r.update(dict(g_inj=g_inj, group="pooled", gamma_diff=r["gamma"] - real_pooled["gamma"],
                  pass_tol=max(0.005, 0.25 * abs(g_inj)) if g_inj != 0 else 0.0))
    r["passed"] = bool(abs(r["gamma_diff"] - g_inj) <= r["pass_tol"]) if g_inj != 0 else bool(r["gamma_diff"] == 0.0)
    plant_rows.append(r)
    for f, g in head_fit.groupby("filt"):
        xf = g.m_pred.values - 18.0
        fpf = g.psf_flux.values * 10 ** (-0.4 * g_inj * xf ** 2)
        dl_f = (31.4 - 2.5 * np.log10(fpf)) - g.m_pred.values
        rf = fit_gamma(g.m_pred.values, dl_f)
        real_f = g_filt[g_filt.filt == f].iloc[0]
        rf.update(dict(g_inj=g_inj, group=f, gamma_diff=rf["gamma"] - float(real_f["gamma"]),
                       pass_tol=max(0.005, 0.25 * abs(g_inj)) if g_inj != 0 else 0.0))
        rf["passed"] = bool(abs(rf["gamma_diff"] - g_inj) <= rf["pass_tol"]) if g_inj != 0 else bool(rf["gamma_diff"] == 0.0)
        plant_rows.append(rf)
plant = pd.DataFrame(plant_rows); plant.to_csv(f"{W}/planted.csv", index=False)

summary = dict(
    headline_filters=headline_filters,
    n_pool=int(len(d)), n_tierA_pre=int(len(head_pre)), n_tierB_pre=int(len(tierb_pre)),
    n_headline_fit=int(len(head_fit)), n_tierB_fit=int(len(tierb_fit)),
    n_headline_src=int(head_fit.source_id.nunique()),
    n_exposures=int(head_fit.exp.nunique()),
    pooled={k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in real_pooled.items()},
    per_filter={str(r.filt): dict(n=int(r.n), gamma=float(r.gamma), boot_se=(float(r.gamma_boot_se) if np.isfinite(r.gamma_boot_se) else None),
                                  beta=float(r.beta), alpha=float(r.alpha), rms=float(r.rms), span=float(r.span))
                for r in g_filt.itertuples()},
    per_detector={str(int(r.det)): dict(n=int(r.n), gamma=float(r.gamma), boot_se=(float(r.gamma_boot_se) if np.isfinite(r.gamma_boot_se) else None),
                                        small=bool(r.small))
                  for r in g_det.itertuples()},
    per_subfield={str(int(r.subfield)): dict(n=int(r.n), gamma=float(r.gamma), se=(float(r.se_gamma) if np.isfinite(r.se_gamma) else None))
                  for r in g_sub.itertuples()},
    n_quadrant_ok=int((~g_quad.small).sum()), n_quadrant=int(len(g_quad)),
    calibration={str(r.filt): dict(n_ref=int(r.n_ref), headline=bool(r.headline_filter),
                                    rms_dex=(float(r.rms_dex) if hasattr(r, "rms_dex") and np.isfinite(r.rms_dex) else None))
                 for r in cal.itertuples()},
    c1=dict(gamma=float(c1["gamma"]), rms=float(c1["rms"])),
    planted_pass=bool(plant[plant.g_inj != 0]["passed"].all()) if len(plant) else False,
    planted_detail=[dict(g_inj=float(r.g_inj), group=str(r.group), gamma=float(r.gamma), gamma_diff=float(r.gamma_diff), ok=bool(r.passed))
                    for r in plant[plant.group == "pooled"].itertuples()],
)
with open(f"{W}/summary.json", "w") as f:
    json.dump(summary, f, indent=1, default=str)
with open(f"{W}/summary.txt", "w") as f:
    f.write(f"headline_filters={headline_filters} n_fit={len(head_fit)} n_src={summary['n_headline_src']} n_exp={summary['n_exposures']}\n")
    f.write(f"pooled gamma={real_pooled['gamma']:.6g} boot_se={real_pooled.get('gamma_boot_se')} beta={real_pooled['beta']:.6g} alpha={real_pooled['alpha']:.6g} rms={real_pooled['rms']:.6g}\n")
    f.write(g_filt.to_string(index=False) + "\n"); f.write(g_det.to_string(index=False) + "\n")
    f.write(g_sub.to_string(index=False) + "\n"); f.write(ctrl.to_string(index=False) + "\n"); f.write(plant.to_string(index=False) + "\n")
print(f"pooled gamma={real_pooled['gamma']:.6g} boot_se={real_pooled.get('gamma_boot_se')} n={len(head_fit)}")
print(g_filt.to_string(index=False))
print("planted pooled:\n", plant[plant.group == "pooled"].to_string(index=False))
print("DONE 01_measure")
