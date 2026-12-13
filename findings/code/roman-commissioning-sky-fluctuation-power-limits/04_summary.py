import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

W = "work/muse_diffusebg"
frames = pd.read_csv(f"{W}/frames.csv", dtype={"exp": str, "det": str})
scales = pd.read_csv(f"{W}/scales.csv", dtype={"exp": str, "det": str})
good = frames[(frames["status"]=="OK") & (frames["badq"].fillna("")!="BADQ")].copy()
print(f"frames total={len(frames)} good={len(good)} badq={int((frames['badq'].fillna('')=='BADQ').sum())} errors={int((frames['status']!='OK').sum())}")
gkeys = set(zip(good["prog"].astype(int), good["exp"], good["det"]))
scales["fkey"] = list(zip(scales["prog"].astype(int), scales["exp"], scales["det"]))
gs = scales[scales["fkey"].isin(gkeys)].copy()
print(f"scale rows good={len(gs)} modes={sorted(gs['mode'].unique())}")

def medmad(s):
    s = pd.to_numeric(s, errors="coerce").dropna()
    if len(s) == 0:
        return np.nan, np.nan, 0
    med = float(np.median(s))
    mad = float(1.4826*np.median(np.abs(s-med)))
    return med, mad, len(s)

rows = []
for (prog, filt, mode, B), g in gs.groupby(["prog","filt","mode","B"]):
    r = dict(prog=int(prog), filt=filt, mode=mode, B=int(B), arcsec=float(B)*0.1092)
    for col in ("detrend_std","detrend_robust","raw_std","white_std","excess_var","meancov","nblocks"):
        m, mad, n = medmad(g[col]); r[col+"_med"] = m; r[col+"_mad"] = mad; r["nframes"] = n
    r["excess_std_from_medvar"] = float(np.sqrt(max(r["excess_var_med"], 0.0))) if np.isfinite(r["excess_var_med"]) else np.nan
    rows.append(r)
summ = pd.DataFrame(rows).sort_values(["prog","filt","mode","B"])
summ.to_csv(f"{W}/summary_by_prog_filter_scale.csv", index=False)

# wide real-vs-null table per prog/filter/B
wide = []
for (prog, filt, B), g in gs.groupby(["prog","filt","B"]):
    r = dict(prog=int(prog), filt=filt, B=int(B), arcsec=float(B)*0.1092)
    for mode in ("real","shuffle","synth","rotmask","crosstime"):
        gg = g[g["mode"]==mode]
        m, mad, n = medmad(gg["detrend_std"]); r[mode+"_detrend_med"] = m; r[mode+"_n"] = n
        m2, _, _ = medmad(gg["excess_var"]); r[mode+"_excess_var_med"] = m2
    gr = g[g["mode"]=="real"]
    m, mad, n = medmad(gr["white_std"]); r["white_med"] = m
    m, mad, n = medmad(gr["detrend_robust"]); r["real_detrend_robust_med"] = m
    wide.append(r)
wide = pd.DataFrame(wide).sort_values(["prog","filt","B"])
wide.to_csv(f"{W}/summary_wide_real_vs_nulls.csv", index=False)

# tier split (real only)
rows = []
for (prog, filt, tier, B), g in gs[gs["mode"]=="real"].groupby(["prog","filt","tier","B"]):
    m, mad, n = medmad(g["detrend_std"])
    mw, _, _ = medmad(g["white_std"])
    rows.append(dict(prog=int(prog), filt=filt, tier=tier, B=int(B), arcsec=float(B)*0.1092,
                     detrend_med=m, detrend_mad=mad, white_med=mw, nframes=n))
pd.DataFrame(rows).to_csv(f"{W}/summary_tier_split.csv", index=False)

# pooled real medians per scale (all good frames)
rows = []
for B, g in gs[gs["mode"]=="real"].groupby("B"):
    m, mad, n = medmad(g["detrend_std"]); mw, _, _ = medmad(g["white_std"]); me, _, _ = medmad(g["excess_var"])
    rows.append(dict(B=int(B), arcsec=float(B)*0.1092, detrend_med=m, detrend_mad=mad, white_med=mw,
                     excess_var_med=me, excess_std_medvar=float(np.sqrt(max(me,0.0))) if np.isfinite(me) else np.nan, nframes=n))
pooled = pd.DataFrame(rows).sort_values("B")
pooled.to_csv(f"{W}/summary_pooled.csv", index=False)
print(pooled.to_string(index=False))

# per-frame scalar summary by prog/filter
rows = []
for (prog, filt), g in good.groupby(["prog","filt"]):
    r = dict(prog=int(prog), filt=filt, nframes=len(g))
    for col in ("median_sb","sigma_pix_sb","frac_base","clip_frac"):
        m, mad, n = medmad(g[col]); r[col+"_med"] = m; r[col+"_mad"] = mad
    r["persist_ok_frac"] = float((g["persist_ok"]==True).mean()) if len(g) else np.nan
    r["npersist_pix_added_med"] = float(np.median(g["npersist_pix_added"])) if len(g) else np.nan
    r["persist_nsrc_med"] = float(np.median(g["persist_nsrc"])) if len(g) else np.nan
    rows.append(r)
pd.DataFrame(rows).sort_values(["prog","filt"]).to_csv(f"{W}/summary_frames_by_prog_filter.csv", index=False)

# Ratios real vs nulls at B>=8 summary for the entry/outcome text
rat = []
for _, r in wide.iterrows():
    if r["B"] < 8 or not np.isfinite(r["real_detrend_med"]):
        continue
    nulls = [r[c] for c in ("shuffle_detrend_med","synth_detrend_med","rotmask_detrend_med","crosstime_detrend_med") if c in r and np.isfinite(r[c])]
    if nulls:
        rat.append(dict(prog=r["prog"], filt=r["filt"], B=r["B"], arcsec=r["arcsec"],
                        real=r["real_detrend_med"], white=r["white_med"],
                        max_null=float(np.max(nulls)), ratio_real_over_maxnull=float(r["real_detrend_med"]/np.max(nulls)),
                        ratio_real_over_white=float(r["real_detrend_med"]/r["white_med"]) if r["white_med"] else np.nan))
rat = pd.DataFrame(rat)
rat.to_csv(f"{W}/ratios_real_vs_nulls_Bge8.csv", index=False)
if len(rat):
    print("\nratios B>=8 max real/white:", rat["ratio_real_over_white"].max(), "max real/maxnull:", rat["ratio_real_over_maxnull"].max())
    print(rat.sort_values("ratio_real_over_maxnull", ascending=False).head(12).to_string(index=False))

# Figures
filters_all = sorted(gs["filt"].unique())
progs = sorted(gs["prog"].unique())
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, prog in zip(axes, progs):
    gp = summ[(summ["prog"]==prog)]
    for filt in filters_all:
        g = gp[(gp["filt"]==filt) & (gp["mode"]=="real")].sort_values("B")
        if len(g)==0: continue
        ax.plot(g["arcsec"], g["detrend_std_med"], marker="o", ms=3, lw=1.2, label=filt)
        ax.plot(g["arcsec"], g["white_std_med"], lw=0.8, ls=":", alpha=0.7)
    # synth null pooled over filters for this prog
    gsy = gs[(gs["prog"]==prog) & (gs["mode"]=="synth")]
    xs=[]; ys=[]
    for B, g in gsy.groupby("B"):
        m,_,_ = medmad(g["detrend_std"]); xs.append(float(B)*0.1092); ys.append(m)
    o = np.argsort(xs); ax.plot(np.array(xs)[o], np.array(ys)[o], color="black", ls="--", lw=1.0, label="synth")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("block width (arcsec)"); ax.grid(True, which="both", alpha=0.25)
    ax.set_title(f"program {int(prog)}")
axes[0].set_ylabel("detrended block std (nJy/arcsec$^2$)")
axes[0].legend(fontsize=7, ncol=2, title="filter (dotted=white)")
fig.suptitle("Diffusebg: real detrended fluctuation std vs scale (solid) with white-noise expectation (dotted)")
fig.tight_layout(rect=[0,0,1,0.92])
fig1 = f"{W}/diffusebg_fig1.png"; fig.savefig(fig1, dpi=105); plt.close(fig)
print("fig1 bytes", os.path.getsize(fig1))

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
for ax, prog in zip(axes, progs):
    for filt in filters_all:
        g = wide[(wide["prog"]==prog) & (wide["filt"]==filt)].sort_values("B")
        if len(g)==0: continue
        ex = np.sqrt(np.maximum(g["real_excess_var_med"].to_numpy(dtype=float), 0.0))
        ax.plot(g["arcsec"], ex, marker="o", ms=3, lw=1.2, label=filt)
    ax.axhline(0.0, color="gray", lw=0.8)
    ax.set_xscale("log"); ax.set_xlabel("block width (arcsec)"); ax.grid(True, which="both", alpha=0.25)
    ax.set_title(f"program {int(prog)}")
axes[0].set_ylabel("excess std from median excess var (nJy/arcsec$^2$)")
axes[0].legend(fontsize=7, ncol=2)
fig.suptitle("Diffusebg: median excess fluctuation std vs scale (detrended std minus white expectation, in variance)")
fig.tight_layout(rect=[0,0,1,0.92])
fig2 = f"{W}/diffusebg_fig2.png"; fig.savefig(fig2, dpi=130); plt.close(fig)
print("fig2 bytes", os.path.getsize(fig2))
print("SUMMARY_DONE")
