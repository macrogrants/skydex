import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_lmcreadnoise"
frames = pd.read_csv(f"{W}/frames.csv", dtype={"exp": str, "det": str})
bands = pd.read_csv(f"{W}/bands.csv", dtype={"exp": str, "det": str})
sample = pd.read_csv(f"{W}/sample.csv", dtype={"exp": str})
good = frames[(frames["status"]=="OK") & (frames["badq"].fillna("")!="BADQ")].copy()
print("frames", len(frames), "good", len(good), flush=True)
assert len(good) > 50, "too few good frames"

def medmad(s):
    s = pd.to_numeric(s, errors="coerce").dropna()
    if len(s) == 0: return np.nan, np.nan, 0
    med = float(np.median(s)); mad = float(1.4826*np.median(np.abs(s-med)))
    return med, mad, len(s)

COLS = ("median_sb","sigma_global_sb","sigma_hp_sb","sigma_blockmed_sb",
        "sigma_diff1_row_sb","sigma_diff1_col_sb","sigma_diff2_row_sb","sigma_diff2_col_sb",
        "rho1_row","rho1_col","rho2_row","rho2_col","rho_fromdiff1_row","rho_fromdiff1_col",
        "sigma_hp_core_sb","sigma_global_core_sb","rho1_row_core","rho1_col_core","sigma_diff1_row_core_sb","sigma_diff1_col_core_sb",
        "err_med_sb","varpois_sig_sb","implied_excess_sigma_sb","frac_base","frac_base_core","nblocks_kept","nblocks_kept_core")

# ---- per (program,filter) ----
rows = []
for (prog, filt), g in good.groupby(["prog","filt"]):
    r = dict(prog=int(prog), filt=filt, nframes=len(g))
    r["exptime_med"], _, _ = medmad(g["exptime"])
    r["exptime_nunique"] = int(g["exptime"].nunique())
    for col in COLS:
        if col in g.columns:
            m, mad, n = medmad(g[col]); r[col+"_med"] = m; r[col+"_mad"] = mad
    ratio, _, _ = medmad(g["err_med_sb"] / g["sigma_global_sb"]); r["err_over_sigma_global_med"] = ratio
    ratio2, _, _ = medmad(g["sigma_hp_sb"] / g["sigma_global_sb"]); r["sigma_hp_over_global_med"] = ratio2
    ratio3, _, _ = medmad(g["sigma_hp_core_sb"] / g["sigma_hp_sb"]); r["sigma_hp_core_over_primary_med"] = ratio3
    r["sigma_diff_over_hp_row_med"], _, _ = medmad(g["sigma_diff1_row_sb"] / g["sigma_hp_sb"])
    r["sigma_diff_over_hp_col_med"], _, _ = medmad(g["sigma_diff1_col_sb"] / g["sigma_hp_sb"])
    rows.append(r)
by_g = pd.DataFrame(rows).sort_values(["prog","filt"])
by_g.to_csv(f"{W}/summary_by_prog_filter.csv", index=False)
print(by_g[["prog","filt","nframes","exptime_med","median_sb_med","sigma_hp_sb_med","rho1_row_med","rho1_col_med"]].to_string(index=False))

# ---- tier split per (program,filter,tier) ----
rows = []
for (prog, filt, tier), g in good.groupby(["prog","filt","tier"]):
    r = dict(prog=int(prog), filt=filt, tier=tier, nframes=len(g))
    for col in ("sigma_hp_sb","sigma_hp_core_sb","rho1_row","rho1_col","rho1_row_core","sigma_diff1_row_sb","median_sb","sigma_global_sb","err_med_sb"):
        m, mad, n = medmad(g[col]); r[col+"_med"] = m; r[col+"_mad"] = mad
    rows.append(r)
pd.DataFrame(rows).sort_values(["prog","filt","tier"]).to_csv(f"{W}/summary_tier_split.csv", index=False)

# ---- pooled controls + core rung ----
ctrl = []
for colset, label in [(["shuf_rho1_row","shuf_rho1_col"], "shuffle_rho"),
                      (["synth_rho1_row","synth_rho1_col"], "synth_rho")]:
    vals = pd.concat([pd.to_numeric(good[c], errors="coerce") for c in colset]).dropna()
    ctrl.append(dict(control=label, median=float(np.median(vals)), mad=float(1.4826*np.median(np.abs(vals-np.median(vals)))),
                     p95_abs=float(np.percentile(np.abs(vals), 95)), n=int(len(vals))))
exprs = [("real_rho1_row", good["rho1_row"]), ("real_rho1_col", good["rho1_col"]),
         ("core_rho1_row", good.get("rho1_row_core")), ("core_rho1_col", good.get("rho1_col_core")),
         ("synth_sigma_diff_over_hp_row", good["synth_sigma_diff1_row_sb"]/good["synth_sigma_hp_sb"]),
         ("synth_sigma_diff_over_hp_col", good["synth_sigma_diff1_col_sb"]/good["synth_sigma_hp_sb"]),
         ("shuf_sigma_diff_over_hp_row", good["shuf_sigma_diff1_row_sb"]/good["shuf_sigma_hp_sb"]),
         ("err_over_sigma_global", good["err_med_sb"]/good["sigma_global_sb"]),
         ("sigma_hp_over_global", good["sigma_hp_sb"]/good["sigma_global_sb"]),
         ("sigma_hp_core_over_primary", good["sigma_hp_core_sb"]/good["sigma_hp_sb"]),
         ("persist_ok_frac", good["persist_ok"].astype(float))]
for label, expr in exprs:
    if expr is None: continue
    m, mad, n = medmad(expr)
    ctrl.append(dict(control=label, median=m, mad=mad, p95_abs=np.nan, n=n))
controls = pd.DataFrame(ctrl)
controls.to_csv(f"{W}/summary_controls.csv", index=False)
print(controls.to_string(index=False))

# ---- per-detector (within-exposure normalised) + permutation null ----
g = good.copy()
exp_med = g.groupby(["prog","exp"])["sigma_hp_sb"].transform("median")
g["sigma_hp_norm"] = g["sigma_hp_sb"] / exp_med
rng = np.random.default_rng(20261214)
def det_spread(df, valcol):
    meds = df.groupby("det")[valcol].median()
    return float(np.std(meds.to_numpy(dtype=float))) if len(meds) > 2 else np.nan, meds
spread_obs, det_meds = det_spread(g, "sigma_hp_norm")
spread_rho_obs, det_rho_meds = det_spread(g, "rho1_row")
null_spreads = []; null_rho = []
gg = g[["prog","filt","tier","det","sigma_hp_norm","rho1_row"]].copy()
for rep in range(999):
    perm = gg.copy()
    perm["det"] = perm.groupby(["prog","filt","tier"])["det"].transform(lambda s: rng.permutation(s.to_numpy()))
    s1, _ = det_spread(perm, "sigma_hp_norm"); null_spreads.append(s1)
    s2, _ = det_spread(perm, "rho1_row"); null_rho.append(s2)
null_spreads = np.array(null_spreads); null_rho = np.array(null_rho)
p99 = float(np.percentile(null_spreads, 99)); p99_rho = float(np.percentile(null_rho, 99))
rows = []
for det in sorted(g["det"].unique()):
    sub = g[g["det"]==det]
    m, mad, n = medmad(sub["sigma_hp_norm"])
    mr, madr, _ = medmad(sub["rho1_row"])
    fb, _, _ = medmad(sub["frac_base"]); nb, _, _ = medmad(sub["nblocks_kept"])
    anomalous = bool(n >= 5 and abs(m - 1.0) > 0.10 and spread_obs > p99)
    rows.append(dict(det=det, nframes=n, sigma_hp_norm_med=m, sigma_hp_norm_mad=mad,
                     rho1_row_med=mr, rho1_row_mad=madr,
                     frac_base_med=fb, nblocks_kept_med=nb,
                     spread_obs_sigma_norm=spread_obs, perm_p99_sigma_norm=p99,
                     spread_obs_rho=spread_rho_obs, perm_p99_rho=p99_rho,
                     anomalous=anomalous))
det_table = pd.DataFrame(rows).sort_values("det")
det_table.to_csv(f"{W}/summary_per_detector.csv", index=False)
print(det_table.to_string(index=False))
print(f"PERM sigma spread obs={spread_obs:.5g} p99={p99:.5g}; rho spread obs={spread_rho_obs:.5g} p99={p99_rho:.5g}")

# ---- 1018 epoch stability (E1, E2, D1, D2) ----
g18 = g[g["prog"]==1018].copy()
assert set(g18["tier"].unique()) <= {"epochA","epochB"}, g18["tier"].unique()
erows = []
for tier, sub in g18.groupby("tier"):
    r = dict(tier=tier, nframes=len(sub), nexp=int(sub["exp"].nunique()))
    for col in ("sigma_hp_sb","sigma_global_sb","sigma_hp_core_sb","sigma_diff1_row_sb","sigma_diff1_col_sb",
                "rho1_row","rho1_col","rho2_row","rho2_col","err_med_sb","varpois_sig_sb",
                "implied_excess_sigma_sb","median_sb","frac_base","nblocks_kept"):
        m, mad, n = medmad(sub[col]); r[col+"_med"] = m; r[col+"_mad"] = mad
    erows.append(r)
epoch_table = pd.DataFrame(erows).sort_values("tier")
epoch_table.to_csv(f"{W}/summary_epoch1018.csv", index=False)
ratios = {}
if len(epoch_table) == 2:
    a = epoch_table[epoch_table["tier"]=="epochA"].iloc[0]; b = epoch_table[epoch_table["tier"]=="epochB"].iloc[0]
    for col in ("sigma_hp_sb_med","sigma_global_sb_med","sigma_hp_core_sb_med","median_sb_med",
                "sigma_diff1_row_sb_med","rho1_row_med","rho1_col_med","err_med_sb_med","implied_excess_sigma_sb_med"):
        ratios["epochB_over_epochA_"+col] = float(b[col]/a[col]) if pd.notna(a[col]) and a[col] != 0 else np.nan
pd.DataFrame([ratios]).to_csv(f"{W}/summary_epoch1018_ratios.csv", index=False)
print(epoch_table.to_string(index=False)); print("epoch ratios", ratios)

rng2 = np.random.default_rng(20261214)
er = []
for det in sorted(g18["det"].unique()):
    sub = g18[g18["det"]==det]
    ma = sub[sub["tier"]=="epochA"]; mb = sub[sub["tier"]=="epochB"]
    meda, mada, na = medmad(ma["sigma_hp_norm"]); medb, madb, nb = medmad(mb["sigma_hp_norm"])
    ratio = float(medb/meda) if np.isfinite(meda) and meda != 0 and np.isfinite(medb) else np.nan
    obs_stat = float(abs(np.log10(ratio))) if np.isfinite(ratio) and ratio > 0 else np.nan
    null_stats = []
    if na >= 3 and nb >= 3:
        vals = sub["sigma_hp_norm"].to_numpy(dtype=float); labs = (sub["tier"]=="epochB").to_numpy()
        for rep in range(999):
            pl = rng2.permutation(labs)
            va = vals[~pl]; vb = vals[pl]
            if len(va) == 0 or len(vb) == 0: continue
            ra = float(np.median(vb)/np.median(va)) if np.median(va) != 0 else np.nan
            if np.isfinite(ra) and ra > 0: null_stats.append(abs(np.log10(ra)))
    p99d = float(np.percentile(null_stats, 99)) if null_stats else np.nan
    diff = float(medb - meda) if np.isfinite(meda) and np.isfinite(medb) else np.nan
    er.append(dict(det=det, n_epochA=na, n_epochB=nb,
                   norm_epochA_med=meda, norm_epochA_mad=mada,
                   norm_epochB_med=medb, norm_epochB_mad=madb,
                   norm_epochB_minus_epochA=diff,
                   norm_ratio_B_over_A=ratio, abslog10_ratio=obs_stat,
                   perm_p99_abslog10=p99d,
                   epoch_unstable_E2=bool(np.isfinite(diff) and abs(diff) > 0.10),
                   date_unstable_D1=bool(np.isfinite(ratio) and (ratio < 0.9 or ratio > 1.1) and np.isfinite(obs_stat) and np.isfinite(p99d) and obs_stat > p99d)))
det_epoch = pd.DataFrame(er).sort_values("det")
det_epoch.to_csv(f"{W}/summary_per_detector_epoch1018.csv", index=False)
print(det_epoch.to_string(index=False))
print("epoch-unstable E2:", det_epoch[det_epoch["epoch_unstable_E2"]]["det"].tolist())
print("date-unstable D1:", det_epoch[det_epoch["date_unstable_D1"]]["det"].tolist())
print("paired norm diff median:", float(np.median(det_epoch["norm_epochB_minus_epochA"])),
      "n positive:", int((det_epoch["norm_epochB_minus_epochA"]>0).sum()), "of", len(det_epoch))

# D2 within-epoch trend (descriptive)
samp18 = sample[sample["prog"]==1018][["exp","det","epoch_index"]].drop_duplicates(["exp","det"])
g18m = g18.merge(samp18, on=["exp","det"], how="left")
trows = []
for tier, sub in g18m.groupby("tier"):
    per = sub.groupby(["exp","epoch_index"]).agg(sigma_hp_med=("sigma_hp_sb","median"), level_med=("median_sb","median")).reset_index()
    def pear(a, b):
        a = np.asarray(a, float); b = np.asarray(b, float); ok = np.isfinite(a) & np.isfinite(b)
        return (float(np.corrcoef(a[ok], b[ok])[0,1]), int(ok.sum())) if ok.sum() >= 3 else (np.nan, int(ok.sum()))
    r1, n1 = pear(per["epoch_index"], per["sigma_hp_med"]); r2, n2 = pear(per["epoch_index"], per["level_med"])
    trows.append(dict(tier=tier, nexp=len(per), r_index_sigma_hp=r1, r_index_level=r2))
trend = pd.DataFrame(trows)
trend.to_csv(f"{W}/summary_trend1018.csv", index=False)
print(trend.to_string(index=False))

# ---- bands summary (pooled and by program) ----
bkeys = set(zip(good["prog"], good["exp"], good["det"]))
bands["fkey"] = list(zip(bands["prog"], bands["exp"], bands["det"]))
bg = bands[bands["fkey"].isin(bkeys)].copy()
merge = good[["prog","exp","det","sigma_hp_sb"]].rename(columns={"sigma_hp_sb": "frame_sigma_hp"})
bg = bg.merge(merge, on=["prog","exp","det"], how="inner")
bg["sigma_ratio"] = bg["sigma_hp_sb"] / bg["frame_sigma_hp"]
def band_rows(df, extra):
    out = []
    for keys, sub in df.groupby(extra + ["axis", "band"]):
        if not isinstance(keys, tuple): keys = (keys,)
        r = dict(zip(extra + ["axis", "band"], list(keys)))
        for col in ("sigma_ratio","rho1_row","rho1_col","sigma_diff1_row_sb","sigma_diff1_col_sb"):
            m, mad, n = medmad(sub[col]); r[col+"_med"] = m; r[col+"_mad"] = mad; r["n"] = n
        out.append(r)
    return out
pd.DataFrame(band_rows(bg, [])).sort_values(["axis","band"]).to_csv(f"{W}/summary_bands.csv", index=False)
pd.DataFrame(band_rows(bg, ["prog"])).sort_values(["prog","axis","band"]).to_csv(f"{W}/summary_bands_by_prog.csv", index=False)

# ---- frame anomalies (frozen robust z>5 within prog/filter/tier) ----
anom = []
for col in ("sigma_hp_sb", "rho1_row"):
    for (prog, filt, tier), sub in good.groupby(["prog","filt","tier"]):
        vals = sub[col].dropna()
        if len(vals) < 5: continue
        med = float(np.median(vals)); mad = float(1.4826*np.median(np.abs(vals-med)))
        if mad <= 0 or not np.isfinite(mad): continue
        z = (sub[col] - med) / mad
        hit = sub[np.abs(z) > 5]
        for _, r in hit.iterrows():
            anom.append(dict(prog=int(prog), filt=filt, tier=tier, exp=r["exp"], det=r["det"],
                             quantity=col, value=float(r[col]), group_median=med, group_mad=mad, robust_z=float(z.loc[r.name])))
anom_df = pd.DataFrame(anom)
anom_df.to_csv(f"{W}/anomalies_frames_robustz5.csv", index=False)
print(f"frame anomalies robustz>5: {len(anom_df)}")

# ---- scaling (descriptive, over (program,filter) group medians) ----
def pearson(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 4: return np.nan, int(ok.sum())
    return float(np.corrcoef(a[ok], b[ok])[0, 1]), int(ok.sum())
scale_rows = []
for label, ycol in [("sigma_hp", "sigma_hp_sb_med"), ("sigma_diff1_row", "sigma_diff1_row_sb_med"),
                    ("rho1_row", "rho1_row_med"), ("err_med", "err_med_sb_med")]:
    for xlabel, xvals in [("exptime", by_g["exptime_med"]),
                          ("median_level", by_g["median_sb_med"]),
                          ("sqrt_level_over_exptime", np.sqrt(by_g["median_sb_med"]/by_g["exptime_med"])),
                          ("sqrt_level", np.sqrt(by_g["median_sb_med"]))]:
        r, n = pearson(xvals, by_g[ycol])
        scale_rows.append(dict(y=label, x=xlabel, pearson_r=r, ngroups=n))
scaling = pd.DataFrame(scale_rows)
scaling.to_csv(f"{W}/summary_scaling.csv", index=False)
print(scaling.to_string(index=False))

def save_fig(fig, path):
    dpi = 130
    while True:
        fig.savefig(path, dpi=dpi)
        sz = os.path.getsize(path)
        if sz <= 145000 or dpi <= 70:
            print(path, sz, "dpi", dpi); break
        dpi -= 20
    plt.close(fig)

FCOLORS = {"F062":"#d1495b","F087":"#e08214","F106":"#2ca25f","F129":"#257de0",
           "F146":"#6a3d9a","F158":"#1b9e77","F184":"#b2182b","F213":"#386cb0"}

# Fig1: A per-detector pooled normalised sigma; B rho scatter by group; C err vs global
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
ax = axes[0]
x = np.arange(len(det_table))
ax.errorbar(x, det_table["sigma_hp_norm_med"], yerr=det_table["sigma_hp_norm_mad"], fmt="o", ms=3, lw=0.8, capsize=2)
ax.axhline(1.0, color="gray", lw=0.8)
for _, r in det_table[det_table["anomalous"]].iterrows():
    ax.annotate(r["det"], (list(det_table["det"]).index(r["det"]), r["sigma_hp_norm_med"]), fontsize=6, xytext=(2, 4), textcoords="offset points")
ax.set_xticks(x[::2]); ax.set_xticklabels(det_table["det"][::2], rotation=60, fontsize=7)
ax.set_ylabel("sigma_hp / exposure median"); ax.set_title("A per-detector normalised sigma_hp"); ax.grid(True, alpha=0.25)
ax = axes[1]
for (prog, filt), sub in good.groupby(["prog","filt"]):
    mk = "s" if int(prog) == 1018 else "o"
    ax.scatter(sub["rho1_row"], sub["rho1_col"], s=14, alpha=0.65, label=f"{int(prog)} {filt}", marker=mk, color=FCOLORS.get(filt))
lo_b = float(min(good["rho1_row"].min(), good["rho1_col"].min()) * 0.9 - 0.02)
hi_b = float(max(good["rho1_row"].max(), good["rho1_col"].max()) * 1.05 + 0.02)
lims = [lo_b, hi_b]
ax.plot(lims, lims, color="gray", lw=0.8); ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_xlabel("lag-1 rho row"); ax.set_ylabel("lag-1 rho col"); ax.set_title("B per-frame lag-1 correlation"); ax.grid(True, alpha=0.25); ax.legend(fontsize=6, title="prog filter (s=1018)", ncol=2)
ax = axes[2]
for (prog, filt), sub in good.groupby(["prog","filt"]):
    mk = "s" if int(prog) == 1018 else "o"
    ax.scatter(sub["sigma_global_sb"], sub["err_med_sb"], s=14, alpha=0.65, label=f"{int(prog)} {filt}", marker=mk, color=FCOLORS.get(filt))
lo = min(good["sigma_global_sb"].min(), good["err_med_sb"].min())*0.8; hi = max(good["sigma_global_sb"].max(), good["err_med_sb"].max())*1.25
ax.plot([lo, hi], [lo, hi], color="gray", lw=0.8); ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("global robust sigma (nJy/arcsec^2)"); ax.set_ylabel("median err (same units)"); ax.set_title("C pipeline err vs measured sigma"); ax.grid(True, which="both", alpha=0.25)
fig.suptitle("LMC 1018/1006: per-detector sigma, lag-1 rho (row vs col), pipeline err check")
fig.tight_layout(rect=[0,0,1,0.92])
save_fig(fig, f"{W}/readnoise_fig1.png")

# Fig2: A 1018 epoch stability per detector; B/C per-group medians
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=False)
ax = axes[0]
ax.scatter(det_epoch["norm_epochA_med"], det_epoch["norm_epochB_med"], s=22, alpha=0.8)
lim = [float(min(det_epoch["norm_epochA_med"].min(), det_epoch["norm_epochB_med"].min())*0.97),
       float(max(det_epoch["norm_epochA_med"].max(), det_epoch["norm_epochB_med"].max())*1.03)]
ax.plot(lim, lim, color="gray", lw=0.8); ax.set_xlim(lim); ax.set_ylim(lim)
for _, r in det_epoch[det_epoch["epoch_unstable_E2"] | det_epoch["date_unstable_D1"]].iterrows():
    ax.annotate(r["det"], (r["norm_epochA_med"], r["norm_epochB_med"]), fontsize=6, xytext=(2, 3), textcoords="offset points")
ax.set_xlabel("1018 epochA normalised sigma_hp median"); ax.set_ylabel("epochB normalised sigma_hp median")
ax.set_title("A 1018 epoch stability per detector"); ax.grid(True, alpha=0.25)
glab = [f"{int(r.prog)} {r.filt}" for r in by_g.itertuples()]
xf = np.arange(len(by_g))
for j, (col, ylab, title) in enumerate([
        ("sigma_hp_sb_med", "median sigma_hp (nJy/arcsec^2)", "B sigma_hp by program/filter"),
        ("rho1_row_med", "median lag-1 rho row", "C lag-1 rho row by program/filter")], start=1):
    ax = axes[j]
    ax.plot(xf, by_g[col], marker="o", ms=5, lw=0.0, color="#386cb0")
    ax.set_xticks(xf); ax.set_xticklabels(glab, rotation=45, fontsize=7)
    ax.set_ylabel(ylab); ax.set_title(title); ax.grid(True, which="both", alpha=0.25)
    if j == 2: ax.axhline(0.0, color="gray", lw=0.8)
fig.suptitle("LMC 1018/1006: 1018 epoch stability (A) and per-program/filter medians (B-C)")
fig.tight_layout(rect=[0,0,1,0.92])
save_fig(fig, f"{W}/readnoise_fig2.png")
print("SUMMARY_DONE")
