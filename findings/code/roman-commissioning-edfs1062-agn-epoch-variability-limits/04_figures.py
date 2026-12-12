import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="."; W=ROOT+"/work/muse_agnexpoch"; FIG=W+"/figs"; os.makedirs(FIG,exist_ok=True)
ren=pd.read_csv(W+"/renorm_factors.csv")
A=pd.read_csv(W+"/filter_tests.csv")
# Fig1: raw star log-ratio median/scatter per filter = the systematics the renorm removes
fig,ax=plt.subplots(figsize=(7,4))
x=np.arange(len(ren))
ax.errorbar(x,np.log10(ren.R.values),yerr=ren.floor_logscatter.values/np.log(10),fmt="o",capsize=3)
ax.axhline(0,color="k",lw=1); ax.set_xticks(x); ax.set_xticklabels(ren.filt)
ax.set_ylabel("log10(epoch1/epoch0) ensemble stars")
ax.set_title("EDFS 1062 per-filter epoch flux scale (stars only) + scatter")
fig.tight_layout(); fig.savefig(FIG+"/renorm_factors.png",dpi=130); plt.close(fig)
# Fig2: frac distribution stars vs agn (renormalised), per all filters pooled
fig,ax=plt.subplots(figsize=(7,4))
for s,lab in [("star","ensemble stars"),("agn","catalogue AGN"),("dwarf","disc dwarfs")]:
    v=A[A["sample"]==s].frac.values; v=v[np.isfinite(v)]
    if len(v): ax.hist(np.clip(v,-1,1),bins=40,alpha=0.45,label="%s n=%d"%(lab,len(v)))
ax.axvline(0,color="k",lw=1); ax.axvline(0.15,color="r",ls="--"); ax.axvline(-0.15,color="r",ls="--")
ax.set_xlabel("renormalised fractional change epoch1-epoch0"); ax.set_ylabel("filter tests")
ax.legend(); ax.set_title("Fractional change after ensemble renormalisation")
fig.tight_layout(); fig.savefig(FIG+"/frac_hist.png",dpi=130); plt.close(fig)
# Fig3: screen pass rate per filter by sample
fr=pd.read_csv(W+"/filter_screen_rates.csv")
fig,ax=plt.subplots(figsize=(7,4))
filts=sorted(fr.filt.unique()); xx=np.arange(len(filts)); wdt=0.25
for i,s in enumerate(["star","agn","dwarf"]):
    sub=fr[fr["sample"]==s].set_index("filt").reindex(filts)
    rate=(sub["sum"]/sub["count"]).values
    ax.bar(xx+(i-1)*wdt,rate,width=wdt,label=s)
ax.set_xticks(xx); ax.set_xticklabels(filts); ax.set_ylabel("screen pass fraction")
ax.set_title("Per-filter screen pass rate (|frac|>=15% and >=5 sigma incl. floor)")
ax.legend(); fig.tight_layout(); fig.savefig(FIG+"/screen_rates.png",dpi=130); plt.close(fig)
print("FIGS DONE",os.listdir(FIG))
