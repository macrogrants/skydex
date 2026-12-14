import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Differential logR vs Gaia-predicted mag per (detector,date): bins, k slope, q; controls C1-C8; planted P1/P2.
import numpy as np, pandas as pd, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin")
RNG = np.random.default_rng(20261214)
FREF_MP = 20.5
BIN_EDGES = [17,18,19,20,21,22]
def mad_sig(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(1.4826*np.median(np.abs(x-np.median(x)))) if len(x) else np.nan
def clipped_ols(X, y, iters=3, nsig=3.0):
    keep = np.isfinite(y) & np.isfinite(X).all(1)
    coef = None
    for _ in range(iters):
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X@coef; s = mad_sig(r[keep]); med = np.median(r[keep])
        if not np.isfinite(s) or s == 0: break
        keep = np.isfinite(y) & (np.abs(r-med) <= nsig*s)
    coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
    r = y - X@coef
    dof = max(int(keep.sum()) - X.shape[1], 1)
    s2 = float(np.sum(r[keep]**2)/dof)
    try:
        cov = s2*np.linalg.inv(X[keep].T@X[keep]); se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.full(X.shape[1], np.nan)
    return coef, se, keep
def design_k(groups, x):
    """group intercepts + single x column. groups: array of group ids (strings)."""
    ug = sorted(set(groups)); gi = {g:i for i,g in enumerate(ug)}
    idx = np.array([gi[g] for g in groups])
    X = np.zeros((len(x), len(ug)+1))
    X[np.arange(len(x)), idx] = 1.0; X[:, -1] = x
    return X, ug
def k_fit(df, logr_col="logR"):
    """pooled common-k with per-(det,date) intercepts; returns k, se."""
    if len(df) < 10: return np.nan, np.nan, 0
    x = df.x.values.astype(float); y = df[logr_col].values.astype(float)
    grp = (df.det.values.astype(str) + "_d" + df.date.values.astype(str))
    X, ug = design_k(grp, x)
    coef, se, keep = clipped_ols(X, y)
    return float(-coef[-1]), float(se[-1]), int(keep.sum())  # frozen k: logR = alpha - k*x
def k_fit_simple(df):
    """single intercept + x (per-group fits)."""
    if len(df) < 10: return np.nan, np.nan
    X = np.column_stack([np.ones(len(df)), df.x.values.astype(float)])
    coef, se, keep = clipped_ols(X, df.logR.values.astype(float))
    return float(-coef[1]), float(se[1])  # frozen k: logR = alpha - k*x
def q_fit(df):
    if len(df) < 20: return np.nan, np.nan, np.nan, np.nan
    t = df.mp.values.astype(float) - 20.0
    X = np.column_stack([np.ones(len(df)), t, t**2])
    coef, se, keep = clipped_ols(X, df.dm.values.astype(float))
    return float(coef[1]), float(coef[2]), float(se[2]), int(keep.sum())

U = pd.read_parquet(os.path.join(W, "units_fit.parquet"))
L = pd.read_parquet(os.path.join(W, "units_loose_fit.parquet"))
# headline measurement sample: tier + colour guard + fit domain
HL = U[U.tier_headline & U.colour_guard].copy()
HL["logR"] = -0.4*(HL.m_f146.values - HL.mp.values)
HL["dm"] = HL.m_f146.values - HL.mp.values
for sfx, col in [("A","mp_A"),("B","mp_B"),("C","mp_C")]:
    HL[f"logR_{sfx}"] = -0.4*(HL.m_f146.values - HL[col].values)
    HL[f"dm_{sfx}"] = HL.m_f146.values - HL[col].values
HL["Fpred"] = 10**((31.4-HL.mp.values)/2.5)
FREF = 10**((31.4-FREF_MP)/2.5)
HL["x"] = HL.Fpred.values/FREF
HL["grp"] = HL.det.values.astype(str) + "_d" + HL.date.values.astype(str)
fitdom = (HL.mp.values>=17.0)&(HL.mp.values<21.5)
F = HL[fitdom].copy()
print(f"headline colour-guard n={len(HL)} fit-domain n={len(F)}", flush=True)
print(F.groupby("date").size().to_dict(), flush=True)

# ---- binned medians (primary sample HL incl diagnostic bin [21,22); reference [20,21))
def binned(df, groupcols, label):
    rows = []
    keys = [()] if not groupcols else list(df.groupby(groupcols).groups.keys())
    if not groupcols: keys = [()]
    for key in keys:
        keyt = key if isinstance(key, tuple) else (key,)
        if not groupcols: sub = df
        else:
            sub = df
            for c, v in zip(groupcols, keyt):
                sub = sub[sub[c]==v]
        ref = sub[(sub.mp>=20)&(sub.mp<21)]
        refmed = float(np.median(ref.logR)) if len(ref) else np.nan
        for lo, hi in zip(BIN_EDGES[:-1], BIN_EDGES[1:]):
            b = sub[(sub.mp>=lo)&(sub.mp<hi)]
            med = float(np.median(b.logR)) if len(b) else np.nan
            rows.append(dict(label=label, group="_".join(map(str,keyt)) if groupcols else "all",
                             bin_lo=lo, bin_hi=hi, n=int(len(b)), med_logR=med,
                             dlogR=(med-refmed) if (len(b) and np.isfinite(refmed)) else np.nan,
                             sig_med=(mad_sig(b.logR.values)/np.sqrt(len(b))) if len(b) else np.nan,
                             med_dm=float(np.median(b.dm)) if len(b) else np.nan))
    return pd.DataFrame(rows)
b_all = binned(HL, [], "pooled_all_dates")
b_date = binned(HL, ["date"], "per_date")
b_grp = binned(HL, ["grp"], "per_det_date")
pd.concat([b_all, b_date, b_grp]).to_csv(os.path.join(W, "bins.csv"), index=False)
print(b_all.to_string(), flush=True); print(b_date.to_string(), flush=True)

# ---- measurable groups + per-group k/q
grow = []
for gname, sub in F.groupby("grp"):
    nb = sum(int(((sub.mp>=lo)&(sub.mp<hi)).sum()>=10) for lo,hi in zip(BIN_EDGES[:-1],BIN_EDGES[1:]) if lo<21)
    span = float(np.percentile(sub.mp,90)-np.percentile(sub.mp,10)) if len(sub)>=10 else np.nan
    meas = bool(len(sub)>=100 and nb>=3 and span>=1.5)
    k, kse = k_fit_simple(sub)
    beta, q, qse, nk = q_fit(sub)
    grow.append(dict(grp=gname, det=str(sub.det.iloc[0]), date=int(sub.date.iloc[0]), n=int(len(sub)),
                     nbins_ge10=int(nb), span_p90p10=span, measurable=meas, k=k, k_se=kse,
                     beta=beta, q=q, q_se=qse))
G = pd.DataFrame(grow)
G.to_csv(os.path.join(W, "k_per_group.csv"), index=False)
print(G.to_string(), flush=True)

# ---- pooled k/q (per-group intercepts), per date and overall
pool = {}
for lab, sub in [("all", F), ("date0", F[F.date==0]), ("date1", F[F.date==1])]:
    k, kse, nk = k_fit(sub)
    beta, q, qse, nq = q_fit(sub)
    # pooled q with group intercepts on dm
    t = sub.mp.values-20.0
    grp = sub.grp.values
    ug = sorted(set(grp)); gi = {g:i for i,g in enumerate(ug)}; idx = np.array([gi[g] for g in grp])
    X = np.zeros((len(sub), len(ug)+2)); X[np.arange(len(sub)), idx]=1.0; X[:,len(ug)]=t; X[:,len(ug)+1]=t**2
    coef, se, keep = clipped_ols(X, sub.dm.values.astype(float))
    pool[lab] = dict(k=k, k_se=kse, n=int(len(sub)), beta_g=float(coef[len(ug)]), q_g=float(coef[len(ug)+1]), q_g_se=float(se[len(ug)+1]))
    print(f"pooled {lab}: k={k:+.6f}+-{kse:.6f} q(group-int)={coef[len(ug)+1]:+.5f}+-{se[len(ug)+1]:.5f} n={len(sub)}", flush=True)

# amplitude A (dm bright minus faint), pooled per date
amps = {}
for lab, sub in [("all", HL), ("date0", HL[HL.date==0]), ("date1", HL[HL.date==1])]:
    br = sub[(sub.mp>=17)&(sub.mp<19)]; fa = sub[(sub.mp>=20)&(sub.mp<21)]
    A = float(np.median(br.dm)-np.median(fa.dm)) if len(br) and len(fa) else np.nan
    amps[lab] = dict(A=A, n_bright=int(len(br)), n_faint=int(len(fa)))
    print(f"A {lab} = {A:+.4f} mag (n_br={len(br)} n_fa={len(fa)})", flush=True)

# ---- C1 permutation of logR within (grp x colour-tertile), x fixed
F = F.copy()
terc = pd.qcut(F.bp_rp, 3, labels=[0,1,2]).astype(int)
F["cterc"] = terc.values
strata = {}
for key, idx in F.groupby(["grp","cterc"]).groups.items():
    strata[key] = np.array(list(idx))
pos = {idx:i for i, idx in enumerate(F.index.values)}
strata_pos = {k: np.array([pos[i] for i in v]) for k, v in strata.items()}
logr0 = F.logR.values.copy()
perm_k_all, perm_k_d0, perm_k_d1, perm_maxgrp = [], [], [], []
meas_grps = G[G.measurable].grp.tolist()
real_maxgrp = float(np.nanmax(np.abs(G[G.measurable].k.values))) if meas_grps else np.nan
for rep in range(200):
    lp = logr0.copy()
    for ii in strata_pos.values():
        if len(ii) > 1: lp[ii] = RNG.permutation(lp[ii])
    tmp = F.assign(logR=lp)
    ka, _, _ = k_fit(tmp); k0, _, _ = k_fit(tmp[tmp.date==0]); k1, _, _ = k_fit(tmp[tmp.date==1])
    perm_k_all.append(ka); perm_k_d0.append(k0); perm_k_d1.append(k1)
    if meas_grps:
        ks = []
        for gname in meas_grps:
            s2 = tmp[tmp.grp==gname]
            kk, _ = k_fit_simple(s2); ks.append(abs(kk))
        perm_maxgrp.append(float(np.nanmax(ks)))
perm = dict(sd_all=float(np.std(perm_k_all)), sd_d0=float(np.std(perm_k_d0)), sd_d1=float(np.std(perm_k_d1)),
            p99_all=float(np.percentile(np.abs(perm_k_all),99)), p99_d0=float(np.percentile(np.abs(perm_k_d0),99)),
            p99_d1=float(np.percentile(np.abs(perm_k_d1),99)),
            exceed_all=float(np.mean(np.abs(perm_k_all)>=abs(pool["all"]["k"]))),
            exceed_maxgrp=float(np.mean(np.array(perm_maxgrp)>=real_maxgrp)) if perm_maxgrp else np.nan,
            real_maxgrp=real_maxgrp, n_meas=len(meas_grps))
print("C1 perm:", perm, flush=True)

# ---- C2 colour split
medc = float(np.median(F.bp_rp))
csplit = {}
for lab, sub in [("blue", F[F.bp_rp<medc]), ("red", F[F.bp_rp>=medc])]:
    k, kse, _ = k_fit(sub); csplit[lab] = dict(k=k, k_se=kse, n=int(len(sub)))
    print(f"C2 {lab}: k={k:+.6f}+-{kse:.6f} n={len(sub)}", flush=True)
csplit["diff_se"] = float(np.hypot(csplit["blue"]["k_se"], csplit["red"]["k_se"]))
csplit["diff"] = float(csplit["red"]["k"]-csplit["blue"]["k"])

# ---- C3 anchor self-null + transform sensitivities
anc = F[F.G.values>=19.5]
ka, ksea, _ = k_fit(anc)
sens = dict(anchor_k=ka, anchor_k_se=ksea, anchor_n=int(len(anc)))
for sfx in ["A","B","C"]:
    col = f"logR_{sfx}"
    # x under sensitivity mp
    Fs = F.copy(); Fs["logR"] = Fs[col].values
    mp_s = Fs[f"mp_{sfx}"].values
    Fs["x"] = (10**((31.4-mp_s)/2.5))/FREF
    kk, ks, _ = k_fit(Fs)
    sens[f"k_{sfx}"] = kk; sens[f"k_{sfx}_se"] = ks
    print(f"C3 sensitivity {sfx}: k={kk:+.6f}+-{ks:.6f}", flush=True)
print(f"C3 anchor self-null k={ka:+.6f}+-{ksea:.6f} n={len(anc)}", flush=True)

# ---- C4 detector-label permutation (dispersion of per-group k)
real_disp = float(np.nanstd(G[G.measurable].k.values)) if meas_grps else np.nan
disp_perm = []
for rep in range(200):
    tmp = F.copy()
    newdet = tmp.det.values.copy()
    for date in (0,1):
        ii = np.where(tmp.date.values==date)[0]
        newdet[ii] = RNG.permutation(newdet[ii])
    tmp["det"] = newdet; tmp["grp"] = tmp.det.values.astype(str)+"_d"+tmp.date.values.astype(str)
    ks = []
    for gname, s2 in tmp.groupby("grp"):
        if len(s2) >= 30:
            kk, _ = k_fit_simple(s2); ks.append(kk)
    ks = [v for v in ks if np.isfinite(v)]
    if len(ks) >= 5: disp_perm.append(float(np.std(ks)))
c4 = dict(real_disp=real_disp, perm_median=float(np.median(disp_perm)) if disp_perm else np.nan,
          perm_p95=float(np.percentile(disp_perm,95)) if disp_perm else np.nan, n_perm=len(disp_perm))
print("C4:", c4, flush=True)

# ---- C5 tiers
def tier_k(df_units, tiercol, usetier):
    sub = df_units[df_units[usetier] & df_units.colour_guard].copy()
    sub["logR"] = -0.4*(sub.m_f146.values-sub.mp.values)
    sub["Fpred"] = 10**((31.4-sub.mp.values)/2.5); sub["x"] = sub.Fpred.values/FREF
    sub = sub[(sub.mp>=17.0)&(sub.mp<21.5)]
    sub["grp"] = sub.det.values.astype(str)+"_d"+sub.date.values.astype(str)
    k, kse, _ = k_fit(sub)
    return dict(k=k, k_se=kse, n=int(len(sub)))
tiers = {}
tiers["headline"] = dict(k=pool["all"]["k"], k_se=pool["all"]["k_se"], n=pool["all"]["n"])
tiers["T2_nn15"] = tier_k(U, "tier_T2_nn15", "tier_T2_nn15")
tiers["T3_sep05"] = tier_k(U, "tier_T3_sep05", "tier_T3_sep05")
tiers["T5_nogiso"] = tier_k(U, "tier_T5_nogiso", "tier_T5_nogiso")
tiers["T4_loose"] = tier_k(L, "tier_T4_loose", "tier_T4_loose")
for lab, v in tiers.items(): print(f"C5 {lab}: k={v['k']:+.6f}+-{v['k_se']:.6f} n={v['n']}", flush=True)

# ---- C6 radial strata (headline + T2)
rad = {}
for lab, dfu, mcol in [("headline", U, "tier_headline"), ("T2", U, "tier_T2_nn15")]:
    for rlab, lo, hi in [("r<5",0,5),("5-15",5,15),(">=15",15,1e9)]:
        sub = dfu[dfu[mcol] & dfu.colour_guard & (dfu.r_arcmin.values>=lo)&(dfu.r_arcmin.values<hi)].copy()
        sub["logR"] = -0.4*(sub.m_f146.values-sub.mp.values)
        sub["x"] = (10**((31.4-sub.mp.values)/2.5))/FREF
        sub = sub[(sub.mp>=17.0)&(sub.mp<21.5)]
        sub["grp"] = sub.det.values.astype(str)+"_d"+sub.date.values.astype(str)
        if len(sub)>=30:
            k, kse, _ = k_fit(sub)
        else:
            k, kse = np.nan, np.nan
        rad[f"{lab}_{rlab}"] = dict(k=k, k_se=kse, n=int(len(sub)))
        print(f"C6 {lab} {rlab}: k={k} n={len(sub)}", flush=True)

# ---- C7 aperture diagnostic
aprows = []
for lo, hi in zip(BIN_EDGES[:-1], BIN_EDGES[1:]):
    b = HL[(HL.mp>=lo)&(HL.mp<hi)]
    ratio = b.med_ap02.values/np.where(b.med_psf.values>0, b.med_psf.values, np.nan)
    aprows.append(dict(bin_lo=lo, bin_hi=hi, n=int(len(b)), med_ap02_psf=float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else np.nan))
AP = pd.DataFrame(aprows); AP.to_csv(os.path.join(W, "aperture_diag.csv"), index=False)
print("C7:\n", AP.to_string(), flush=True)

# ---- C8 gid parity split-half
halves = {}
for lab, sub in [("even", F[F.gid.values%2==0]), ("odd", F[F.gid.values%2==1])]:
    k, kse, _ = k_fit(sub); halves[lab] = dict(k=k, k_se=kse, n=int(len(sub)))
    print(f"C8 {lab}: k={k:+.6f}+-{kse:.6f} n={len(sub)}", flush=True)

# ---- Planted P1/P2
kreal, kreal_se, _ = k_fit(F)
Fz = F.copy(); Fz["logR"] = Fz.logR.values - 0.0
kz, kzse, _ = k_fit(Fz)
Fp = F.copy(); Fp["logR"] = Fp.logR.values - 0.005*Fp.x.values
kp, kpse, _ = k_fit(Fp)
incr = kp - kreal
planted = dict(k_real=kreal, k_real_se=kreal_se, k_null=kz, incr=incr, incr_se=kpse,
               pass_incr=bool(abs(incr-0.005) <= 0.30*0.005), pass_null=bool(abs(kz-kreal) < 1e-12))
print(f"Planted: k_real={kreal:+.6f} null={kz:+.6f} planted={kp:+.6f} incr={incr:+.6f} (inj 0.005) PASS={planted['pass_incr']}", flush=True)

controls = pd.DataFrame([
    dict(control="C1_perm_sd_all", value=perm["sd_all"]), dict(control="C1_p99abs_all", value=perm["p99_all"]),
    dict(control="C1_exceed_all", value=perm["exceed_all"]), dict(control="C1_real_maxgrp_k", value=perm["real_maxgrp"]),
    dict(control="C1_exceed_maxgrp", value=perm["exceed_maxgrp"]),
    dict(control="C2_blue_k", value=csplit["blue"]["k"]), dict(control="C2_red_k", value=csplit["red"]["k"]),
    dict(control="C3_anchor_k", value=sens["anchor_k"]), dict(control="C3_k_A", value=sens.get("k_A", np.nan)),
    dict(control="C3_k_B", value=sens.get("k_B", np.nan)), dict(control="C3_k_C", value=sens.get("k_C", np.nan)),
    dict(control="C4_real_disp", value=c4["real_disp"]), dict(control="C4_perm_median_disp", value=c4["perm_median"]),
    dict(control="C5_T2_k", value=tiers["T2_nn15"]["k"]), dict(control="C5_T3_k", value=tiers["T3_sep05"]["k"]),
    dict(control="C5_T4_k", value=tiers["T4_loose"]["k"]), dict(control="C5_T5_k", value=tiers["T5_nogiso"]["k"]),
    dict(control="C8_even_k", value=halves["even"]["k"]), dict(control="C8_odd_k", value=halves["odd"]["k"]),
    dict(control="P1_incr", value=incr), dict(control="P1_pass", value=int(planted["pass_incr"])),
])
controls.to_csv(os.path.join(W, "controls.csv"), index=False)
summary = dict(pool=pool, amps=amps, perm=perm, colour=csplit, sens={k: (float(v) if isinstance(v,(int,float,np.floating)) else v) for k,v in sens.items()},
               c4=c4, tiers=tiers, rad=rad, halves=halves, planted=planted,
               n_measurable=int(G.measurable.sum()), n_groups=int(len(G)),
               colour_median=medc, aperture=aprows)
json.dump(summary, open(os.path.join(W, "summary.json"), "w"), indent=1, default=float)
with open(os.path.join(W, "summary_numbers.txt"), "w") as fh:
    fh.write(json.dumps(summary, indent=1, default=float))
print("DONE measure", flush=True)
