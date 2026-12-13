import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(k,"1")
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R="work/muse_starflat/results"; W="work/muse_starflat"
P8=pd.read_csv(f"{R}/pooled_maps8.csv"); P4=pd.read_csv(f"{R}/pooled_maps4.csv")
BS=pd.read_csv(f"{R}/block_summary.csv"); SH=pd.read_csv(f"{R}/shuffle_summary.csv")
SP=pd.read_csv(f"{R}/split_pooled_maps.csv"); EC=pd.read_csv(f"{R}/epoch_corr.csv")
planted=json.load(open(f"{R}/planted.json"))

# dedup pooled map summary (one row per prog,filt,det)
def dedup(P):
    return P.groupby(["prog","filt","det"],observed=True).first().reset_index()
M8=dedup(P8); M4=dedup(P4)
# split-half corr per prog,filt
split_rows=[]
for (prog,filt),g in SP.groupby(["prog","filt"],observed=True):
    h0=g[g.half==0]; h1=g[g.half==1]
    m=h0.merge(h1,on=["prog","filt","det","bin"],suffixes=("_0","_1"))
    m=m[(m.n_cross_0>=5)&(m.n_cross_1>=5)]
    if len(m)>=10:
        corr=float(np.corrcoef(m.S_0,m.S_1)[0,1])
        rmsd=float(np.sqrt(np.mean((m.S_0-m.S_1)**2)))
        split_rows.append(dict(prog=int(prog),filt=filt,ncell=len(m),corr=corr,rms_half0=float(np.sqrt(np.mean(m.S_0**2))),rms_half1=float(np.sqrt(np.mean(m.S_1**2))),rms_diff=rmsd))
SD=pd.DataFrame(split_rows)
split_corr={(r.prog,r.filt):r.corr for r in SD.itertuples()}
# shuffle median RMS per prog,filt,det
SHm=SH.groupby(["prog","filt","det"],observed=True)["RMS"].median().rename("shuffle_med_RMS").reset_index()
M8=M8.merge(SHm,on=["prog","filt","det"],how="left")
M8["split_corr_pf"]=[split_corr.get((int(r.prog),r.filt),np.nan) for r in M8.itertuples()]
M8["flag1"]=M8.measurable&(M8.RMS>0.005)
M8["flag2"]=M8.flag1&(M8.RMS>2*M8.shuffle_med_RMS)
M8["flag"]=M8.flag2&(M8.split_corr_pf>=0.5)
M8.to_csv(f"{R}/pooled_summary8.csv",index=False)
M4.to_csv(f"{R}/pooled_summary4.csv",index=False)
SD.to_csv(f"{R}/split_summary.csv",index=False)

# epoch corr median per prog,filt
ECs=EC.groupby(["prog","filt"],observed=True)["corr"].median().rename("epoch_corr_median").reset_index() if len(EC) else pd.DataFrame()
ECs.to_csv(f"{R}/epoch_corr_summary.csv",index=False)

# ensemble + LOO per prog (measurable maps)
ens_rows=[]; loo_rows=[]
for prog,g in M8.groupby("prog"):
    gm=g[g.measurable=="True"] if g.measurable.dtype==object else g[g.measurable==True]
    if len(gm)==0: gm=g.iloc[0:0]
    ens=float(np.sqrt(np.mean(gm.RMS**2))) if len(gm) else np.nan
    loo=[]
    for det,gg in gm.groupby("det"):
        rest=gm[gm.det!=det]
        if len(rest): loo.append((int(det),float(np.sqrt(np.mean(rest.RMS**2)))))
    loo_rows += [dict(prog=int(prog),left_out_det=d,ens_RMS_without=v) for d,v in loo]
    ens_rows.append(dict(prog=int(prog),n_maps_total=len(g),n_measurable=len(gm),n_flag=int(M8[(M8.prog==prog)].flag.sum()) if len(M8) else 0,
        n_flag1=int(M8[(M8.prog==prog)].flag1.sum()) if len(M8) else 0,n_flag12=int(M8[(M8.prog==prog)].flag2.sum()) if len(M8) else 0,
        ens_RMS=ens,median_RMS=float(gm.RMS.median()) if len(gm) else np.nan,max_RMS=float(gm.RMS.max()) if len(gm) else np.nan,
        median_plane_pp=float(gm.plane_pp.median()) if len(gm) else np.nan,max_plane_pp=float(gm.plane_pp.max()) if len(gm) else np.nan,
        median_postplane_RMS=float(gm.postplane_RMS.median()) if len(gm) else np.nan,
        median_shuffle_RMS=float(gm.shuffle_med_RMS.median()) if len(gm) else np.nan,
        loo_min=float(np.min([v for _,v in loo])) if loo else np.nan,loo_max=float(np.max([v for _,v in loo])) if loo else np.nan,
        median_RMS_4x4=float(M4[(M4.prog==prog)].RMS.median()) if len(M4) else np.nan,
        median_plane_pp_4x4=float(M4[(M4.prog==prog)].plane_pp.median()) if len(M4) else np.nan))
ENS=pd.DataFrame(ens_rows); ENS.to_csv(f"{R}/ensemble_summary.csv",index=False)
pd.DataFrame(loo_rows).to_csv(f"{R}/leave_one_detector.csv",index=False)

# ---- figures ----
# fig1 maps per prog (filters combined inverse-variance)
progs=sorted(P8.prog.unique().tolist())
# combined per prog,det,bin
comb=[]
for (prog,det,b),g in P8.groupby(["prog","det","bin"],observed=True):
    w=1/g.SE.to_numpy(float)**2
    comb.append(dict(prog=int(prog),det=int(det),bin=int(b),xb=int(g.xb.iloc[0]),yb=int(g.yb.iloc[0]),
                     S=float(np.sum(g.S.to_numpy(float)*w)/np.sum(w)),n_cross=int(g.n_cross.sum())))
C=pd.DataFrame(comb)
vmax=float(np.nanpercentile(np.abs(C.S),99)) if len(C) else 0.01
vmax=max(vmax,0.002)
fig,axes=plt.subplots(9,6,figsize=(11,9.5))
for i,prog in enumerate(progs):
    for d in range(1,19):
        ax=axes[i*3+(d-1)//6,(d-1)%6]
        g=C[(C.prog==prog)&(C.det==d)]
        if len(g):
            img=np.full((8,8),np.nan)
            for _,r in g.iterrows(): img[int(r.xb),int(r.yb)]=r.S
            ax.imshow(img.T,vmin=-vmax,vmax=vmax,cmap="RdBu_r",origin="lower")
        ax.set_title(f"WFI{d:02d}",fontsize=8); ax.set_xticks([]); ax.set_yticks([])
    axes[i*3,0].set_ylabel(f"P{prog}",fontsize=10)
fig.suptitle(f"Pooled star-flat residual S (mag), filters combined, common scale +/-{vmax:.4f} mag per detector bin (8x8)")
fig.tight_layout(rect=[0,0,1,0.94])
fig.savefig(f"{W}/fig_maps.png",dpi=130); plt.close(fig)

# fig2 RMS vs gradient + real vs shuffle
fig,axs=plt.subplots(1,2,figsize=(11,4.6))
gm=M8[(M8.measurable==True)|(M8.measurable=="True")]
for prog,gg in gm.groupby("prog"):
    axs[0].scatter(gg.plane_pp,gg.RMS,s=28,label=f"P{prog} (n={len(gg)})",alpha=0.8)
axs[0].axhline(0.005,color="k",ls="--",lw=1); axs[0].axvline(0.01,color="gray",ls=":",lw=1)
axs[0].set_xlabel("Gradient plane peak-to-peak (mag)"); axs[0].set_ylabel("Pooled map RMS_S (mag)")
axs[0].set_title("Residual amplitude per (prog,filt,det) map"); axs[0].legend(fontsize=8); axs[0].grid(alpha=0.3)
for prog,gg in gm.groupby("prog"):
    axs[1].scatter(gg.shuffle_med_RMS,gg.RMS,s=28,label=f"P{prog}",alpha=0.8)
lim=max(gm.RMS.max(),gm.shuffle_med_RMS.max())*1.15 if len(gm) else 0.01
axs[1].plot([0,lim],[0,lim],"k--",lw=1); axs[1].plot([0,lim],[0,2*lim],"r:",lw=1)
axs[1].set_xlim(0,lim); axs[1].set_ylim(0,lim)
axs[1].set_xlabel("Position-shuffle median RMS (mag)"); axs[1].set_ylabel("Real RMS_S (mag)")
axs[1].set_title("Real vs shuffled (red dotted = 2x)"); axs[1].legend(fontsize=8); axs[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig(f"{W}/fig_rms_gradient.png",dpi=130); plt.close(fig)

# fig3 split half
fig,axs=plt.subplots(1,3,figsize=(11,4.2),sharex=True,sharey=True)
for ax,prog in zip(axs,progs):
    g=SP[SP.prog==prog]
    h0=g[g.half==0]; h1=g[g.half==1]
    m=h0.merge(h1,on=["prog","filt","det","bin"],suffixes=("_0","_1"))
    m=m[(m.n_cross_0>=5)&(m.n_cross_1>=5)]
    ax.scatter(m.S_0,m.S_1,s=6,alpha=0.5)
    lim=max(np.percentile(np.abs(m.S_0),99),np.percentile(np.abs(m.S_1),99)) if len(m) else 0.01
    ax.plot([-lim,lim],[-lim,lim],"k--",lw=1)
    cc=split_corr
    corrs=[v for (p,f),v in cc.items() if p==prog]
    medc=float(np.median(corrs)) if corrs else np.nan
    ax.set_title(f"P{prog} median split corr {medc:.2f} (n={len(m)})",fontsize=9)
    ax.grid(alpha=0.3)
axs[0].set_ylabel("Half 1 S (mag)")
for ax in axs: ax.set_xlabel("Half 0 S (mag)")
fig.suptitle("Split-half star maps: pooled S in lab-parity halves")
fig.tight_layout(); fig.savefig(f"{W}/fig_split_half.png",dpi=130); plt.close(fig)

# summary text + tables bundle
lines=[]
lines.append("MUSE_STARFLAT SUMMARY (from 01_measure outputs; see tables below)")
lines.append(f"blocks: {len(BS)}  prog/epoch/filt rows in block_summary.csv")
lines.append(ENS.to_string(index=False))
lines.append("\nSplit-half per prog/filt:"); lines.append(SD.to_string(index=False))
lines.append("\nEpoch corr median per prog/filt:"); lines.append(ECs.to_string(index=False) if len(ECs) else "(none)")
lines.append("\nPlanted:"); lines.append(json.dumps(planted,indent=2))
lines.append("\nBlock summary:"); lines.append(BS.to_string(index=False))
lines.append("\nPooled 8x8 measurable maps (prog filt det RMS plane_pp postplane_RMS shuffle_med split_corr flag):")
cols=["prog","filt","det","RMS","plane_pp","postplane_RMS","shuffle_med_RMS","split_corr_pf","flag","measurable","median_ncross"]
lines.append(gm[cols].to_string(index=False) if len(gm) else "(none measurable)")
open(f"{R}/summary.txt","w").write("\n".join(lines)+"\n")

def chunk(name,df,maxrows=400):
    s=f"\n### {name}\n"
    s+=df.head(maxrows).to_csv(index=False)
    if len(df)>maxrows: s+=f"... truncated at {maxrows} of {len(df)} rows (full table rebuilt by 01_measure.py)\n"
    return s
tab=""
tab+=chunk("ensemble_summary.csv",ENS)
tab+=chunk("pooled_summary8.csv (measurable maps only flagged in summary.txt; this bundle lists all pooled det/filt maps)",M8.sort_values(["prog","filt","det"]))
tab+=chunk("pooled_summary4.csv",M4.sort_values(["prog","filt","det"]))
tab+=chunk("block_summary.csv",BS)
tab+=chunk("split_summary.csv",SD)
tab+=chunk("epoch_corr_summary.csv",ECs)
tab+=chunk("leave_one_detector.csv",pd.DataFrame(loo_rows))
tab+=chunk("shuffle_summary.csv (10 reps per prog/filt/det)",SH)
tab+="\n### planted.json\n"+json.dumps(planted,indent=2)+"\n"
tab+=chunk("measure_log_tail.txt (first lines in work bundle log)",pd.DataFrame({"note":["see work/muse_starflat/measure_run.log in the full work bundle; entry reproduce runs 01_measure.py"]}))
open(f"{R}/tables.txt","w").write(tab)
for f in ["fig_maps.png","fig_rms_gradient.png","fig_split_half.png"]:
    from PIL import Image
    im=Image.open(f"{W}/{f}"); a=np.asarray(im.convert("L"))
    print(f, im.size, os.path.getsize(f"{W}/{f}"), "nonwhite_frac", float((a<250).mean()))
print("\n".join(lines[:20]))
