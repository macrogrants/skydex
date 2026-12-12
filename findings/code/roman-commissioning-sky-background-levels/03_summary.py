import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "work/muse_skybg"
f = pd.read_csv(f"{OUT}/frames.csv", dtype={"exp": str})
# Amendment 3: apply per-frame conversion_megajanskys to all converted quantities
SB_COLS = ['med_njy_as2', 'sigma_njy_as2', 'p16_njy_as2', 'p84_njy_as2', 'plane_bx_njy_as2', 'plane_by_njy_as2', 'grad_mag_njy_as2', 'chk_bx_even_njy_as2', 'chk_bx_odd_njy_as2', 'chk_by_even_njy_as2', 'chk_by_odd_njy_as2', 'chk_dbx_njy_as2', 'chk_dby_njy_as2']
for _c in SB_COLS:
    if _c in f.columns:
        f[_c] = f[_c] * f["conversion_megajanskys"]
ok = f[(f["status"]=="OK") & (f["badq"].fillna("")!="BADQ")].copy()
n_badq = int(((f["status"]=="OK") & (f["badq"].fillna("")=="BADQ")).sum())
n_err = int((f["status"]!="OK").sum())
print(f"frames total={len(f)} ok_notBADQ={len(ok)} BADQ={n_badq} ERROR={n_err}")

def agg(g):
    med = g["med_njy_as2"]
    mad = float(np.median(np.abs(med - np.median(med)))) if len(med) else np.nan
    return pd.Series(dict(
        n_exp=g["exp"].nunique(), n_detframes=len(g),
        med_level=float(np.median(med)), mad_across_frames=mad,
        p16_level=float(np.percentile(med,16)), p84_level=float(np.percentile(med,84)),
        median_pixel_sigma=float(np.median(g["sigma_njy_as2"])),
        median_grad_mag=float(np.median(g["grad_mag_njy_as2"])),
        median_bx=float(np.median(g["plane_bx_njy_as2"])),
        median_by=float(np.median(g["plane_by_njy_as2"])),
        median_frac_usable0=float(np.median(g["frac_usable0"])),
        median_aper_resid=float(np.median(g["aper_bkg_med_njy_as2"])) if "aper_bkg_med_njy_as2" in g else np.nan,
    ))

by_pf = ok.groupby(["prog","filt"]).apply(agg, include_groups=False).reset_index()
by_pf.to_csv(f"{OUT}/summary_by_prog_filter.csv", index=False)

rows=[]
for (prog,filt,det), g in ok.groupby(["prog","filt","det"]):
    rows.append(dict(prog=prog, filt=filt, det=det, n_frames=len(g),
                     med_level=float(np.median(g["med_njy_as2"])),
                     min_level=float(np.min(g["med_njy_as2"])), max_level=float(np.max(g["med_njy_as2"])),
                     levels=";".join(f"{v:.4f}" for v in g["med_njy_as2"]),
                     median_grad_mag=float(np.median(g["grad_mag_njy_as2"]))))
by_pfd = pd.DataFrame(rows)
by_pfd.to_csv(f"{OUT}/summary_by_prog_filter_det.csv", index=False)

# control 1: detector scatter within exposure (earliest tier, 18 detectors)
det_rows=[]
for (prog,filt,exp), g in ok[ok["tier"]=="earliest"].groupby(["prog","filt","exp"]):
    m = float(np.median(g["med_njy_as2"]))
    mad = float(np.median(np.abs(g["med_njy_as2"]-m)))
    det_rows.append(dict(prog=prog,filt=filt,exp=exp,ndet=len(g),median_level=m,
                         mad_across_detectors=mad, frac_mad=mad/abs(m) if m!=0 else np.nan,
                         range_frac=float((g["med_njy_as2"].max()-g["med_njy_as2"].min())/abs(m)) if m!=0 else np.nan))
det_scatter = pd.DataFrame(det_rows)
det_scatter.to_csv(f"{OUT}/control_detector_scatter.csv", index=False)

# control 2: time split paired on subset detectors (mean level per tier per det)
ts_rows=[]
for (prog,filt,det), g in ok.groupby(["prog","filt","det"]):
    e = g[g["tier"]=="earliest"]["med_njy_as2"]; l = g[g["tier"]=="latest"]["med_njy_as2"]
    if len(e) and len(l):
        ts_rows.append(dict(prog=prog,filt=filt,det=det,n_early=len(e),n_late=len(l),
                            early_level=float(np.mean(e)), late_level=float(np.mean(l)),
                            diff=float(np.mean(l)-np.mean(e)),
                            frac_diff=float((np.mean(l)-np.mean(e))/abs(np.mean(e))) if np.mean(e)!=0 else np.nan))
tsplit = pd.DataFrame(ts_rows)
tsplit.to_csv(f"{OUT}/control_time_split.csv", index=False)

# control 3: checkerboard slope consistency
chk = dict(median_abs_dbx=float(np.median(np.abs(ok["chk_dbx_njy_as2"]))),
           median_abs_dby=float(np.median(np.abs(ok["chk_dby_njy_as2"]))),
           median_grad_mag=float(np.median(ok["grad_mag_njy_as2"])),
           frac_frames_grad_gt_2mad_chk=float(np.mean(ok["grad_mag_njy_as2"] > 2*np.hypot(np.abs(ok["chk_dbx_njy_as2"]), np.abs(ok["chk_dby_njy_as2"])))))

# aper_bkg validation
_res = ok["aper_bkg_med_njy_as2"].dropna()
aper = dict(n=len(_res), median=float(np.median(_res)),
            p16=float(np.percentile(_res,16)), p84=float(np.percentile(_res,84)))

# outliers within prog/filter: robust z of frame medians
out_rows=[]
for (prog,filt), g in ok.groupby(["prog","filt"]):
    m = float(np.median(g["med_njy_as2"])); mad = float(np.median(np.abs(g["med_njy_as2"]-m)))
    sig = 1.4826*mad
    if sig <= 0: continue
    gg = g.assign(z=(g["med_njy_as2"]-m)/sig)
    for _, r in gg[np.abs(gg["z"])>5].iterrows():
        out_rows.append(dict(prog=prog,filt=filt,exp=r["exp"],det=r["det"],tier=r["tier"],
                             med_njy_as2=float(r["med_njy_as2"]), group_median=m, robust_z=float(r["z"]),
                             mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"])))
outliers = pd.DataFrame(out_rows)
outliers.to_csv(f"{OUT}/outliers_robustz_gt5.csv", index=False)

# Amendment 2 supplementary crowded-field (bbox-only) pass, summarised separately
crowd_n = 0; crowd_med = float("nan"); crowd_ts = float("nan")
if os.path.exists(f"{OUT}/frames_crowded.csv"):
    cf = pd.read_csv(f"{OUT}/frames_crowded.csv", dtype={"exp": str})
    for _c in SB_COLS:
        if _c in cf.columns:
            cf[_c] = cf[_c] * cf["conversion_megajanskys"]
    cok = cf[(cf["status"]=="OK") & (cf["badq"].fillna("")!="BADQ")].copy()
    crowd_n = len(cok)
    if crowd_n:
        crowd_med = float(np.median(cok["med_njy_as2"]))
        cok.groupby(["prog","filt"]).apply(agg, include_groups=False).reset_index().to_csv(f"{OUT}/summary_crowded1018.csv", index=False)
        diffs = []
        for det, g in cok.groupby("det"):
            e = g[g["tier"]=="earliest"]["med_njy_as2"]; l = g[g["tier"]=="latest"]["med_njy_as2"]
            if len(e) and len(l):
                diffs.append((np.mean(l)-np.mean(e))/abs(np.mean(e)))
        if diffs:
            crowd_ts = float(np.median(diffs))

with open(f"{OUT}/controls_summary.txt","w") as fh:
    fh.write(f"frames total {len(f)} used {len(ok)} BADQ {n_badq} ERROR {n_err}\n")
    fh.write(f"detector scatter within earliest exposures: median MAD/median = {det_scatter['frac_mad'].median():.4f}, "
             f"median full range/median = {det_scatter['range_frac'].median():.4f} (n exposures {len(det_scatter)})\n")
    if len(tsplit):
        fh.write(f"time split paired (subset dets): n pairs {len(tsplit)}, median frac diff {tsplit['frac_diff'].median():.4f}, "
                 f"MAD of frac diff {np.median(np.abs(tsplit['frac_diff']-tsplit['frac_diff'].median())):.4f}, "
                 f"p16/p84 frac diff {tsplit['frac_diff'].quantile(0.16):.4f}/{tsplit['frac_diff'].quantile(0.84):.4f}\n")
        fh.write("per prog/filter time-split median frac diff:\n")
        fh.write(tsplit.groupby(['prog','filt'])['frac_diff'].median().to_string()+"\n")
    fh.write(f"checkerboard: median |dbx| {chk['median_abs_dbx']:.4g} nJy/as2, median |dby| {chk['median_abs_dby']:.4g}, "
             f"median grad mag {chk['median_grad_mag']:.4g}, frac grad>2*chk {chk['frac_frames_grad_gt_2mad_chk']:.3f}\n")
    fh.write(f"catalogue background residual (aper_bkg on subtracted image): n={aper['n']}, median {aper['median']:.3f} nJy/arcsec2, p16 {aper['p16']:.3f}, p84 {aper['p84']:.3f}" + chr(10))
    fh.write(f"crowded supplementary pass (Amendment 2, bbox-only mask, excluded from primary aggregates): n={crowd_n} frames, median level {crowd_med:.4g} nJy/arcsec2, median paired earliest-to-latest fractional change {crowd_ts:.4f}" + chr(10))
    fh.write(f"outliers |robust z|>5 within prog/filter: {len(outliers)} frames\n")

# ---- figure ----
progs = sorted(ok["prog"].unique())
cmap = plt.get_cmap("tab10")
fig, axes = plt.subplots(2,2, figsize=(11,8))
ax = axes[0,0]
for prog in progs:
    g = ok[ok["prog"]==prog]
    ax.scatter(g["mjd_mid"], g["med_njy_as2"], s=14, alpha=0.7, label=f"{prog}")
ax.set_xlabel("MJD (mid-exposure)"); ax.set_ylabel("sky median [nJy/arcsec^2]")
ax.set_title("A. Level vs time (all filters/detectors)"); ax.legend(ncol=4, fontsize=8, title="program")
ax = axes[0,1]
for i, prog in enumerate(progs):
    g = ok[ok["prog"]==prog]
    filts = sorted(g["filt"].unique())
    for j, fl in enumerate(filts):
        gg = g[g["filt"]==fl]["med_njy_as2"]
        ax.scatter(np.full(len(gg), i*10+j) + np.random.default_rng(prog*100+j).normal(0,0.3,len(gg)),
                   gg, s=16, alpha=0.7)
    ax.text(i*10+ (len(filts)-1)/2, ax.get_ylim()[1] if len(ax.get_ylim()) else 0, "", ha="center")
ax.set_xticks([i*10 for i in range(len(progs))]); ax.set_xticklabels([str(p) for p in progs])
ax.set_xlabel("program (points jittered within filter groups, left-to-right = filter order in index)")
ax.set_ylabel("sky median [nJy/arcsec^2]"); ax.set_title("B. Level by program / filter")
ax = axes[1,0]
# normalised detector level: frame med / median over detectors of same exposure - 1
ok2 = ok.copy()
ok2["exp_med"] = ok2.groupby(["prog","exp"])["med_njy_as2"].transform("median")
ok2["det_num"] = ok2["det"].str.replace("wfi","").astype(int)
ok2["rel"] = ok2["med_njy_as2"]/ok2["exp_med"] - 1
for prog in progs:
    g = ok2[ok2["prog"]==prog]
    ax.scatter(g["det_num"], 100*g["rel"], s=12, alpha=0.6, label=str(prog))
ax.set_xlabel("detector number"); ax.set_ylabel("[%] vs exposure median")
ax.set_title("C. Per-detector level relative to exposure median"); ax.legend(fontsize=8, ncol=4)
ax = axes[1,1]
for prog in progs:
    g = ok[ok["prog"]==prog]
    ax.scatter(g["med_njy_as2"], g["grad_mag_njy_as2"], s=12, alpha=0.6, label=str(prog))
ax.set_xlabel("sky median [nJy/arcsec^2]"); ax.set_ylabel("plane gradient magnitude [nJy/arcsec^2 per unit u/v]")
ax.set_title("D. Gradient magnitude vs level"); ax.legend(fontsize=8, ncol=4)
fig.tight_layout()
fig.savefig(f"{OUT}/skybg_figure.png", dpi=150)
print("wrote summaries and figure")
print(by_pf.to_string(index=False))
