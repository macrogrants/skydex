import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Stacks, limits, bump candidates, injections summary, figures. Per RULES_2026-12-12.md.
Inputs profiles.csv/injections.csv. Outputs stacks.csv, limits.csv, candidates.csv, injections_summary.txt, figures."""
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT="work/muse_ghostcensus"; M="median"; EDGES=np.array([3,5,8,12,18,27,40,60],float); RC=np.sqrt(EDGES[:-1]*EDGES[1:])
def ab_sb(s): return np.where(np.asarray(s)>0,-2.5*np.log10(np.maximum(s,1e-30)*1e6/4.254517e10/3631.0),np.nan)
P=pd.read_csv(OUT+"/profiles.csv")
# per-cell background ref: median control median in bin 6
refs={}
for cid,g in P[P.kind=="control"].groupby("cell_id"): refs[cid]=float(g[g.bin==6][M].median())
P["ref"]=P.cell_id.map(refs); P["excess"]=P[M]-P.ref
# control sigma per cell+bin
csig={}
for (cid,b),g in P[P.kind=="control"].groupby(["cell_id","bin"]):
    v=g[M].values; csig[(cid,b)]=1.4826*np.nanmedian(np.abs(v-np.nanmedian(v)))
pooled_sig={b:1.4826*np.nanmedian(np.abs(P[(P.kind=="control")&(P.bin==b)][M].values-np.nanmedian(P[(P.kind=="control")&(P.bin==b)][M].values))) for b in range(7)}
P["csig"]=[csig.get((r.cell_id,r.bin),pooled_sig[r.bin]) for r in P.itertuples()]
P["csig"]=[s if (np.isfinite(s) and s>0) else pooled_sig[r.bin] for s,r in zip(P.csig,P.itertuples())]
P["z_vs_ctrl"]=P.excess/P.csig
stars=P[P.kind=="star"].copy()
# bump test per star+cell_id series (interior bins 1..5): log-log interp of total median vs r between neighbours
bump={}
for keys,g in stars.groupby(["cell_id","idx"]):
    g=g.sort_values("bin"); med=g[M].values; exc=g.excess.values; sig=g.csig.values
    for i in range(1,6):
        if med[i-1]<=0 or med[i+1]<=0 or med[i]<=0: bump[(keys,i)]=(np.nan,np.nan); continue
        pred_log=np.interp(np.log(RC[i]),[np.log(RC[i-1]),np.log(RC[i+1])],[np.log(med[i-1]),np.log(med[i+1])])
        pred=(np.exp(pred_log)-refs[keys[0]])
        # sigma of bump approx: sqrt(sig_i^2 + (0.5*sig neighbours)^2)
        bs=np.sqrt(sig[i]**2+(0.5*sig[i-1])**2+(0.5*sig[i+1])**2)
        bump[(keys,i)]=(exc[i]-pred,(exc[i]-pred)/bs if bs>0 else np.nan)
stars["bump_excess"]=[bump.get(((r.cell_id,r.idx),r.bin),(np.nan,np.nan))[0] for r in stars.itertuples()]
stars["bump_z"]=[bump.get(((r.cell_id,r.idx),r.bin),(np.nan,np.nan))[1] for r in stars.itertuples()]
cand=stars[(stars.z_vs_ctrl>=5)&(stars.bump_z>=3)].copy()
cand.to_csv(OUT+"/candidates_raw.csv",index=False)
stars.to_csv(OUT+"/star_bins.csv",index=False)
# stacks per prog+filt and pooled
rows=[]
def stack(df,label):
    for b in range(7):
        v=df[df.bin==b].excess.values; v=v[np.isfinite(v)]
        if len(v)==0: continue
        med=np.median(v); mad=1.4826*np.nanmedian(np.abs(v-np.nanmedian(v))); se=mad/np.sqrt(max(len(v),1))
        # control scatter pooled for this subset cells
        cv=P[(P.kind=="control")&(P.bin==b)&(P.cell_id.isin(df.cell_id.unique()))].excess.values
        cs=1.4826*np.nanmedian(np.abs(cv-np.nanmedian(cv)))/np.sqrt(max(len(df.cell_id.unique()),1)) if len(cv) else np.nan
        sig=max(se,cs) if np.isfinite(cs) else se
        lim=(med+1.645*sig) if med>0 else 1.645*sig
        rows.append(dict(group=label,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],rc=RC[b],n_stars=len(v),stack_excess_mjysr=med,sigma_mjysr=sig,excess_mu=ab_sb(med) if med>0 else np.nan,limit95_mjysr=lim,limit95_mu=ab_sb(lim) if lim>0 else np.nan,ctrl_median_excess=float(np.nanmedian(cv)) if len(cv) else np.nan))
for (prog,filt),g in stars.groupby(["prog","filt"]): stack(g,f"{prog}_{filt}")
stack(stars,"pooled_all")
for filt,g in stars.groupby("filt"): stack(g,f"all_{filt}")
S=pd.DataFrame(rows); S.to_csv(OUT+"/stacks.csv",index=False)
# injections
try:
    I=pd.read_csv(OUT+"/injections.csv"); lines=[]
    for mu,g in I.groupby("mu_in"):
        lines.append(f"mu_in={mu}: n={len(g)} frac_12_18 median={g.frac_12_18.median():.3f} frac_18_27 median={g.frac_18_27.median():.3f} add={g.add_mjysr.iloc[0]:.4g} MJy/sr")
    open(OUT+"/injections_summary.txt","w").write("\n".join(lines)+"\n")
except Exception as e: open(OUT+"/injections_summary.txt","w").write(f"FAILED {e}\n")
# figures
fig,axs=plt.subplots(1,2,figsize=(11,4.2))
for lab,g in S.groupby("group"):
    if lab=="pooled_all" or lab.startswith("all_"):
        gg=g.sort_values("bin"); axs[0].errorbar(gg.rc,gg.limit95_mu,yerr=0,marker="o",label=lab)
        axs[1].plot(gg.rc,gg.stack_excess_mjysr/np.maximum(gg.sigma_mjysr,1e-30),marker="o",label=lab)
axs[0].set_xscale("log"); axs[0].set_xlabel("annulus centre (arcsec)"); axs[0].set_ylabel("95% upper limit (AB mag/arcsec2)"); axs[0].invert_yaxis(); axs[0].legend(fontsize=8); axs[0].set_title("Ghost/ring excess 95% limits (fainter = larger mag)")
axs[1].axhline(0,color="k",lw=1); axs[1].axhline(5,color="r",ls="--",lw=1); axs[1].set_xscale("log"); axs[1].set_xlabel("annulus centre (arcsec)"); axs[1].set_ylabel("stack excess / sigma"); axs[1].legend(fontsize=8); axs[1].set_title("Stacked excess vs controls")
fig.tight_layout(); fig.savefig(OUT+"/stack_limits.png",dpi=110); plt.close(fig)
# per-star profile figure (pooled stars thin, median thick per filt)
fig,ax=plt.subplots(figsize=(8,4.5))
for filt,g in stars.groupby("filt"):
    piv=g.groupby("bin").excess.median(); ax.plot(RC,piv.values,marker="o",label=filt)
ax.set_yscale("symlog",linthresh=1e-4); ax.set_xscale("log"); ax.set_xlabel("annulus (arcsec)"); ax.set_ylabel("median excess (MJy/sr)"); ax.legend(); ax.set_title("Bright-star median radial excess per filter")
fig.tight_layout(); fig.savefig(OUT+"/star_profiles.png",dpi=110); plt.close(fig)
print("stars rows",len(stars),"candidates_raw",len(cand),flush=True)
print(S.to_string(index=False))
print("cand:\n",cand[["cell_id","idx","filt","bin","rlo","rhi","z_vs_ctrl","bump_z","ra","dec"]].to_string(index=False) if len(cand) else "none")
