import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_photrepeat/results"; W="work/muse_photrepeat"
pm=pd.read_csv(R+"/pairs_by_prog_mag.csv")
pf=pd.read_csv(R+"/pairs_by_prog_filter.csv")
pd_=pd.read_csv(R+"/pairs_by_prog_det.csv")
ctrl=pd.read_csv(R+"/controls.csv")
pm["prog"]=pm["prog"].astype(str); pf["prog"]=pf["prog"].astype(str)

chi=pd.read_csv(R+"/group_chi2_by_prog_mag_rawrows.csv")
# pooled chi by prog x mag (1018 rows summed via sum_chi2/sum_dof when present)
chi_rows=[]
for (prog,mb),g in chi.groupby(["prog","magbin"]):
    if "sum_chi2" in g and g.sum_chi2.notna().all():
        pooled=float(np.sqrt(g.sum_chi2.sum()/g.sum_dof.sum())); sc=float(g.sum_chi2.sum()); sd=float(g.sum_dof.sum())
    else:
        pooled=float(np.sqrt(np.average(g.pooled_sqrt_chi2dof.values**2, weights=g.n_groups.values))); sc=np.nan; sd=np.nan
    chi_rows.append(dict(prog=prog,magbin=mb,n_groups=int(g.n_groups.sum()),n_stars=int(g.n_stars.sum()),
        pooled_sqrt_chi2dof=pooled, median_chi2dof=float(np.average(g.median_chi2dof.values, weights=g.n_groups.values)),
        frac_chi2dof_gt3=float(np.average(g.frac_chi2dof_gt3.values, weights=g.n_groups.values))))
chi_pool=pd.DataFrame(chi_rows); chi_pool.to_csv(R+"/group_chi2_by_prog_mag.csv",index=False)
# primary >=17 subset from mag table
order=["17-18","18-20","20-22","22-24","24-26","26-28"]
prim=pm[pm.magbin.isin(order)].copy(); prim.to_csv(R+"/primary_by_prog_mag_ge17.csv",index=False)
# inflation recommendations: coarse regimes
def getk(df, prog=None, filt=None, magbin=None):
    x=df
    if prog is not None: x=x[x.prog==prog]
    if filt is not None: x=x[x.filt==filt]
    if magbin is not None: x=x[x.magbin==magbin]
    if len(x)==0: return np.nan,0
    r=x.iloc[0]; return float(r["robust_z_corr"]) if pd.notna(r.get("robust_z_corr",np.nan)) else float(r.get("robust_sigma_z_corr",np.nan)), int(r.get("n_pairs",r.get("n_z_corr",0)))
# column names from summarize(): robust_z_corr etc? check actual
print("pm cols", list(pm.columns))
def kof(row):
    for c in ["robust_z_corr","robust_sigma_z_corr"]:
        if c in row and pd.notna(row[c]): return float(row[c])
    return np.nan
infl=[]
for prog in ["1062","1084","1018"]:
    for mb in order:
        x=pm[(pm.prog==prog)&(pm.magbin==mb)]
        if len(x): infl.append(dict(regime="mag",prog=prog,magbin=mb,filt="",k_corr=kof(x.iloc[0]),k2=kof(x.iloc[0])**2,n_pairs=int(x.iloc[0].n_pairs)))
    x=pf[pf.prog==prog]
    for _,r in x.iterrows():
        infl.append(dict(regime="filter_allmag_ge?no_alldetected",prog=prog,magbin="",filt=r.filt,k_corr=kof(r),k2=kof(r)**2,n_pairs=int(r.n_pairs)))
infl=pd.DataFrame(infl); infl.to_csv(R+"/inflation_by_regime.csv",index=False)
# figure
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
centers={"17-18":17.5,"18-20":19,"20-22":21,"22-24":23,"24-26":25,"26-28":27,"15-16":15.5,"16-17":16.5}
for prog,color,marker in [("1062","tab:blue","o"),("1084","tab:orange","s"),("1018","tab:green","^")]:
    x=pm[pm.prog==prog]
    xs=[]; ys=[]; xsb=[]; ysb=[]
    for _,r in x.iterrows():
        cx=centers.get(r.magbin, np.nan)
        if r.magbin in order: xs.append(cx); ys.append(kof(r))
        else: xsb.append(cx); ysb.append(kof(r))
    axes[0].plot(xs,ys,marker=marker,color=color,label=prog+" (>=17)")
    if xsb: axes[0].plot(xsb,ysb,marker=marker,mfc="none",color=color,label=prog+" (<17 saturation)")
axes[0].axhline(1.0,color="k",lw=1); axes[0].set_xlabel("AB mag (group median, that filter)"); axes[0].set_ylabel("robust scatter / reported error  k")
axes[0].set_title("Photrepeat: consecutive-pair robust sigma_z (offset-corrected) vs mag"); axes[0].legend(fontsize=7); axes[0].grid(alpha=0.3)
# filter panel, mag>=17? pf table is all magnitudes incl bright; note in title
for prog,color,marker in [("1062","tab:blue","o"),("1084","tab:orange","s")]:
    x=pf[pf.prog==prog].sort_values("filt")
    axes[1].plot(x.filt.values,[kof(r) for _,r in x.iterrows()],marker=marker,color=color,label=prog)
x18=pf[pf.prog=="1018"]
if len(x18): axes[1].plot(x18.filt.values,[kof(r) for _,r in x18.iterrows()],marker="^",color="tab:green",label="1018")
axes[1].axhline(1.0,color="k",lw=1); axes[1].set_xlabel("filter"); axes[1].set_ylabel("k (all mags in pair table)"); axes[1].set_title("k by filter (see tables for mag>=17)"); axes[1].legend(fontsize=7); axes[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(W+"/fig_scatter_vs_mag_filter.png",dpi=150); plt.close(fig)
# tables.txt bundle (no local paths)
lines=[]
lines.append("muse_photrepeat MEASUREMENT TABLES (2026-12-13)")
lines.append("Primary estimator: consecutive repeat pairs, same star/filter/detector/visit; robust sigma_z, offset-corrected. k=1 means reported psf_flux_err describes repeat scatter.")
for fn in ["pairs_by_prog_mag.csv","pairs_by_prog_filter.csv","pairs_by_prog_det.csv","group_chi2_by_prog_mag.csv","inflation_by_regime.csv","controls.csv"]:
    lines.append("### "+fn)
    lines.append(open(R+"/"+fn).read().rstrip())
open(W+"/results/tables.txt","w").write(chr(10).join(lines)+chr(10))
# plain summary
det=pm[pm.magbin.isin(["15-16","16-17"])]
summ=[]
summ.append("PRIMARY (mag>=17) robust k_corr by prog x mag:")
for _,r in prim.iterrows(): summ.append("%s %s k_corr=%.3f k_raw=%.3f n=%d med=%.3f rms=%.3f frac>5=%.4f med_fe=%.4f" % (r.prog,r.magbin,kof(r),float(r.get("robust_z_raw",np.nan)),int(r.n_pairs),r.get("med_z_corr",np.nan),r.get("rms_z_corr",np.nan),r.get("frac_gt5_z_corr",np.nan),r.get("med_fe",np.nan)))
summ.append("BRIGHT <17 (saturation regime, excluded from primary):")
for _,r in det.iterrows(): summ.append("%s %s k=%.3f n=%d rms=%.3f frac>5=%.4f" % (r.prog,r.magbin,kof(r),int(r.n_pairs),r.get("rms_z_corr",np.nan),r.get("frac_gt5_z_corr",np.nan)))
summ.append("FILTER (all mags, from pairs_by_prog_filter):")
for _,r in pf.iterrows(): summ.append("%s %s k=%.3f n=%d" % (r.prog,r.filt,kof(r),int(r.n_pairs)))
summ.append("CONTROLS:")
for _,r in ctrl.iterrows(): summ.append("%s %s %s k=%.3f n=%d rms=%.3f frac>5=%.4f" % (r.control,r.prog,r.coarse,r.robust_sigma,int(r.n),r.rms,r.frac_gt5))
summ.append("GROUP CHI2 pooled sqrt(chi2/dof) by prog x mag:")
for _,r in chi_pool.iterrows(): summ.append("%s %s pooled=%.3f median=%.3f frac>3=%.4f ngroups=%d" % (r.prog,r.magbin,r.pooled_sqrt_chi2dof,r.median_chi2dof,r.frac_chi2dof_gt3,int(r.n_groups)))
open(R+"/summary.txt","w").write(chr(10).join(summ)+chr(10))
print(chr(10).join(summ))
print("DONE figs_summary")
