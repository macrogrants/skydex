import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
EE=dict(f062=0.80,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
PROGS={"1062":["work/highz/master/1062_0.parquet","work/highz/master/1062_1.parquet"],
"1084":[f"work/highz/master/1084_{i}.parquet" for i in range(4)],
"1049":["work/muse_compactgal/master/1049_0.parquet"]}
def mee(f,e,filt):
    f=np.asarray(f,float); return np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)/EE[filt]),np.nan)
os.makedirs("work/muse_redextended/figures",exist_ok=True)
summ=json.load(open("work/muse_redextended/results/selection_summary.json"))
rng=np.random.default_rng(20261212)
# size-mag plane, all fields
fig,axes=plt.subplots(1,3,figsize=(13,4),sharey=True)
for ax,prog in zip(axes,["1062","1084","1049"]):
    D=pd.concat([pd.read_parquet(p,columns=["f2_f158","e2_f158","r50_f158","ext_f158"]) for p in PROGS[prog]],ignore_index=True)
    m=np.where(D.f2_f158>0,31.4-2.5*np.log10(np.where(D.f2_f158>0,D.f2_f158,np.nan)),np.nan)
    sn=np.where(D.e2_f158>0,D.f2_f158/np.where(D.e2_f158>0,D.e2_f158,1),np.nan)
    sel=(sn>=8)&(m>=19)&(m<=24.5)&np.isfinite(D.r50_f158)
    idx=np.where(sel)[0]; sub=rng.choice(idx,size=min(25000,len(idx)),replace=False)
    st=sel&(D.ext_f158<0.10); idxs=np.where(st)[0]; subs=rng.choice(idxs,size=min(8000,len(idxs)),replace=False) if len(idxs) else idxs
    ax.scatter(m[sub],np.clip(D.r50_f158.to_numpy(float)[sub],0.01,5),s=1,alpha=0.25,c="0.6",label="parent subsample")
    if len(subs): ax.scatter(m[subs],np.clip(D.r50_f158.to_numpy(float)[subs],0.01,5),s=2,alpha=0.5,c="tab:blue",label="stars ext<0.1")
    ax.axhline(0.45,color="r",ls="--",label="redextended floor 0.45\"")
    ax.axhline(0.30,color="g",ls=":",label="compactgal ceiling 0.30\"")
    try:
        P=pd.read_csv(f"work/muse_redextended/results/passers_{prog}.csv")
        if len(P): ax.scatter(P.m158_ap,P.r50_f158,s=45,marker="x",c="k",label=f"passers ({len(P)})")
    except Exception: pass
    ax.set_xlim(19,24.5); ax.set_ylim(0.02,3); ax.set_yscale("log"); ax.set_xlabel("m158_ap"); ax.set_title(f"Program {prog}"); ax.grid(alpha=0.3); ax.legend(fontsize=6)
axes[0].set_ylabel("r50_f158 (arcsec)"); fig.tight_layout(); fig.savefig("work/muse_redextended/figures/size_mag.png",dpi=110); plt.close(fig)
# colour-colour 1062+1084
fig,axes=plt.subplots(1,2,figsize=(11,4.5))
for ax,prog in zip(axes,["1062","1084"]):
    cols=["f2_f106","e2_f106","f2_f129","e2_f129","f2_f158","e2_f158","f2_f184","e2_f184","ext_f158","r50_f158"]
    D=pd.concat([pd.read_parquet(p,columns=cols) for p in PROGS[prog]],ignore_index=True)
    def snof(fc,ec):
        e=D[ec].to_numpy(float); v=D[fc].to_numpy(float); return np.where(e>0,v/np.where(e>0,e,1),np.nan)
    m158=mee(D.f2_f158,D.e2_f158,"f158"); c1=mee(D.f2_f129,D.e2_f129,"f129")-m158; c2=m158-mee(D.f2_f184,D.e2_f184,"f184")
    sel=(snof("f2_f129","e2_f129")>=5)&(snof("f2_f158","e2_f158")>=8)&(snof("f2_f184","e2_f184")>=8)&np.isfinite(c1)&np.isfinite(c2)
    idx=np.where(sel)[0]; sub=rng.choice(idx,size=min(30000,len(idx)),replace=False)
    ax.scatter(c1[sub],c2[sub],s=1,alpha=0.3,c="0.65")
    P=pd.read_csv(f"work/muse_redextended/results/passers_{prog}.csv")
    if len(P): ax.scatter(P.c129_158,P.c158_184,s=55,marker="x",c="r",label=f"redextended passers ({len(P)})")
    ax.axhline(0.80,color="r",ls="--"); ax.axvline(0.50,color="r",ls="--")
    ax.set_xlim(-1,2.5); ax.set_ylim(-1,2.5); ax.set_xlabel("F129-F158 (EE-corr)"); ax.set_ylabel("F158-F184 (EE-corr)"); ax.set_title(f"{prog} colour-colour"); ax.grid(alpha=0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig("work/muse_redextended/figures/colour_colour.png",dpi=110); plt.close(fig)
print("figures done")
