import os
os.environ.setdefault("OMP_NUM_THREADS","1")
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1")
os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
# Figure-only regeneration (2026-12-13 send-back fix). Reads existing pair tables only;
# writes only work/muse_photrepeat/fig_scatter_vs_mag_filter.png. No measurement rerun.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_photrepeat/results"; W="work/muse_photrepeat"
pm=pd.read_csv(R+"/pairs_by_prog_mag.csv"); pf=pd.read_csv(R+"/pairs_by_prog_filter.csv")
# ROOT CAUSE of blank figure: prog reads as int64 from CSV; old script compared to
# strings ("1062" etc.), selecting 0 rows for every series. Convert to str here.
pm["prog"]=pm["prog"].astype(str); pf["prog"]=pf["prog"].astype(str)
assert len(pm)>=20 and len(pf)>=10, "pair tables unexpectedly small"
centers={"15-16":15.5,"16-17":16.5,"17-18":17.5,"18-20":19.0,"20-22":21.0,"22-24":23.0,"24-26":25.0,"26-28":27.0}
order=["15-16","16-17","17-18","18-20","20-22","22-24","24-26","26-28"]
primary=["17-18","18-20","20-22","22-24","24-26","26-28"]
fig,axes=plt.subplots(1,2,figsize=(10,4.2))
series_info=[]
for prog,color,marker in [("1062","tab:blue","o"),("1084","tab:orange","s"),("1018","tab:green","^")]:
    x=pm[pm.prog==prog].copy()
    assert len(x)>=6, (prog,len(x))
    x["cx"]=x.magbin.map(centers)
    xp=x[x.magbin.isin(primary)].sort_values("cx"); xb=x[~x.magbin.isin(primary)].sort_values("cx")
    assert len(xp)>=4 and len(xb)>=1, (prog,len(xp),len(xb))
    axes[0].plot(xp.cx.values,xp.robust_z_corr.values,marker=marker,color=color,label=prog+" (>=17)")
    axes[0].plot(xb.cx.values,xb.robust_z_corr.values,marker=marker,mfc="none",color=color,label=prog+" (<17 saturation)")
    series_info.append((prog+"_mag_primary", xp.cx.values.tolist(), xp.robust_z_corr.values.tolist()))
    series_info.append((prog+"_mag_bright", xb.cx.values.tolist(), xb.robust_z_corr.values.tolist()))
    print("SERIES %s primary x=%s y=%s" % (prog, np.round(xp.cx.values,2).tolist(), np.round(xp.robust_z_corr.values,4).tolist()))
    print("SERIES %s bright   x=%s y=%s" % (prog, np.round(xb.cx.values,2).tolist(), np.round(xb.robust_z_corr.values,4).tolist()))
axes[0].axhline(1.0,color="k",lw=1)
axes[0].set_xlim(15,28); axes[0].set_ylim(0.5,20); axes[0].set_yscale("log")
axes[0].set_xlabel("AB mag (group median, that filter)"); axes[0].set_ylabel("robust scatter / reported error  k (log)")
axes[0].set_title("Photrepeat: consecutive-pair robust sigma_z (offset-corrected) vs mag")
axes[0].legend(fontsize=7); axes[0].grid(alpha=0.3,which="both")
# right panel: categorical filters
filters=["f062","f087","f106","f129","f146","f158","f184"]
fpos={f:i for i,f in enumerate(filters)}
offsets={"1062":-0.18,"1084":0.0,"1018":0.18}
for prog,color,marker in [("1062","tab:blue","o"),("1084","tab:orange","s"),("1018","tab:green","^")]:
    x=pf[pf.prog==prog].copy()
    assert len(x)>=1, prog
    xs=np.array([fpos[f]+offsets[prog] for f in x.filt.values],dtype=float)
    ys=x.robust_z_corr.values.astype(float)
    axes[1].plot(xs,ys,marker=marker,color=color,lw=1,label=prog)
    series_info.append((prog+"_filter", x.filt.values.tolist(), ys.tolist()))
    print("SERIES %s filter filt=%s y=%s" % (prog, x.filt.values.tolist(), np.round(ys,4).tolist()))
axes[1].axhline(1.0,color="k",lw=1)
axes[1].set_xticks(list(range(len(filters)))); axes[1].set_xticklabels(filters,rotation=30,ha="left")
axes[1].set_xlim(-0.6,len(filters)-0.4); axes[1].set_ylim(0.8,1.9)
axes[1].set_xlabel("filter"); axes[1].set_ylabel("k (all mags in pair table)")
axes[1].set_title("k by filter (see tables for mag>=17)"); axes[1].legend(fontsize=7); axes[1].grid(alpha=0.3)
# spot-checks vs known table values (assert before writing)
def kval(prog,mb):
    r=pm[(pm.prog==prog)&(pm.magbin==mb)]; assert len(r)==1, (prog,mb,len(r)); return float(r.robust_z_corr.iloc[0])
checks=[("1062","17-18",8.184142),("1084","17-18",6.081258),("1018","17-18",4.358489),("1062","20-22",1.364209),("1084","24-26",1.056548)]
for prog,mb,exp in checks:
    v=kval(prog,mb); print("SPOTCHECK %s %s k=%.6f expected~%.4f diff=%.2e" % (prog,mb,v,exp,abs(v-exp))); assert abs(v-exp)<1e-4
fig.tight_layout(); fig.savefig(W+"/fig_scatter_vs_mag_filter.png",dpi=150); plt.close(fig)
print("WROTE", W+"/fig_scatter_vs_mag_filter.png")
for name,xs,ys in series_info: print("PLOTTED %s n=%d x_range=%s..%s y_range=%.4f..%.4f" % (name,len(xs),min(xs),max(xs),min(ys),max(ys)))
