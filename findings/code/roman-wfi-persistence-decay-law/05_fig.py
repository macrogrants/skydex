import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_persistence/"
T=pd.read_csv(W+"targets.csv",dtype={"prog":str}); M=pd.read_csv(W+"measurements.csv",dtype={"prog":str}); TR=pd.read_csv(W+"triples.csv",dtype={"prog":str})
A=M[M.kind=="target"].merge(T,left_on="target_row",right_index=True,suffixes=("","_t"))
f1=A[(A.lag==1)&(A["shift"]=="centre")][["target_row","flux02"]].rename(columns={"flux02":"f1c"})
A=A.merge(f1,on="target_row",how="left"); A["interv_bad"]=(A.lag>=2)&(A.f1c>0.005*A.kron)
C=A[(A.ndq==0)&(~A.interv_bad)&(~A.contam1.fillna(False))&np.isfinite(A.flux02)].copy()
cen=C[C["shift"]=="centre"]
bins=["-99-15","15-16","16-17","17-18","18-19","19-20","20-21"]
fig,axes=plt.subplots(1,3,figsize=(15,4.4))
ax=axes[0]
for sat,lab in [(True,"saturated"),(False,"not saturated")]:
    xs=[];ys=[];es=[]
    for b in bins:
        g=cen[(cen.lag==1)&(cen.ab_bin==b)&(cen.sat==sat)]
        if len(g)>=15: xs.append(np.median(g.ab)); ys.append(np.median(g.flux02)); es.append(1.4826*np.median(np.abs(g.flux02-np.median(g.flux02)))/np.sqrt(len(g)))
    ax.errorbar(xs,ys,yerr=es,marker="o",capsize=3,label=lab)
ax.set_yscale("log"); ax.set_ylim(1,300); ax.set_xlabel("predecessor AB (kron), bin median"); ax.set_ylabel("lag-1 latent flux, median (nJy, ap02 equiv.)"); ax.legend(); ax.grid(alpha=.3,which="both")
ax=axes[1]
for prog,lab in [("1084","1084 (297 s)"),("1049","1049 (60 s)")]:
    for lag,mk in [(1,"o"),(2,"s"),(3,"^")]:
        g=cen[(cen.prog==prog)&(cen.lag==lag)&(cen.sat==True)&(cen.ab>=16)&(cen.ab<18)]
        if len(g)>=20: ax.errorbar(lag,np.median(g.flux02),yerr=1.4826*np.median(np.abs(g.flux02-np.median(g.flux02)))/np.sqrt(len(g)),marker=mk,capsize=3,label="%s lag%d n=%d"%(lab,lag,len(g)))
ax.set_yscale("log"); ax.set_xticks([1,2,3]); ax.set_xlabel("exposure lag"); ax.set_ylabel("median latent flux (nJy), saturated AB 16-18"); ax.legend(fontsize=8); ax.grid(alpha=.3,which="both")
ax=axes[2]
dets=[];med=[];err=[]
for det,g0 in cen.groupby("det"):
    g=g0[(g0.lag==1)&(g0.sat==True)&(g0.ab>=16)&(g0.ab<18)]
    if len(g)>=10: dets.append(det); med.append(np.median(g.flux02/g.kron)); err.append(1.4826*np.median(np.abs(g.flux02/g.kron-np.median(g.flux02/g.kron)))/np.sqrt(len(g)))
ax.errorbar(dets,med,yerr=err,marker="o",capsize=2,linestyle="none")
ax.axhline(1.2e-4,color="k",lw=1,label="AGENTS_COMMON 1.2e-4 (AB~17-18 sat)")
ax.set_yscale("log"); ax.set_xlabel("detector"); ax.set_ylabel("lag-1 median F_lat/kron, saturated AB 16-18"); ax.legend(fontsize=8); ax.grid(alpha=.3,which="both")
fig.tight_layout(); fig.savefig(W+"persistence_law.png",dpi=130); print("fig done")
# headline text file
lines=[]
def P(s): lines.append(s)
P("HEADLINE LAW (from 03_fit.py primary + 04_extra.py supplementary medians)")
P("Sample: 12 triples (1084 x8, 1049 x4), %d targets, %d centre measurements clean (ndq=0, contam cuts)"%(len(T),len(cen)))
P("Positive controls: 12/12 recovered >3sigma, median measured/catalogue ap02 = 1.051")
P("Planted proof (02b): median recovered/expected = 1.000 (16-84%: 0.952-1.068, n=12)")
for b in bins:
    for sat in (True,False):
        g=cen[(cen.lag==1)&(cen.ab_bin==b)&(cen.sat==sat)]
        if len(g)>=15:
            P("lag1 ABbin %s sat=%s n=%d medFlux=%.1f nJy medRatio=%.3e medKron=%.3e"%(b,sat,len(g),np.median(g.flux02),np.median(g.flux02/g.kron),np.median(g.kron)))
for prog in ("1084","1049"):
    for lag in (1,2,3):
        g=cen[(cen.prog==prog)&(cen.lag==lag)&(cen.sat==True)&(cen.ab>=16)&(cen.ab<18)]
        if len(g)>=20: P("%s sat16-18 lag%d n=%d medFlux=%.1f medRatio=%.3e"%(prog,lag,len(g),np.median(g.flux02),np.median(g.flux02/g.kron)))
open(W+"summary_headline.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
