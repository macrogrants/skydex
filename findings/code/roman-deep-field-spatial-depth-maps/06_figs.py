import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
# Figures from depth_table_scope.csv only. Assertions compare plotted counts to uniformity.csv.
# v2 (2026-12-12): layout fix only after viewing v1 (colorbar overlap, strip label misalignment). No data/recipe change.
T=pd.read_csv("work/muse_depthmaps/depth_table_scope.csv",dtype={"prog":str})
U=pd.read_csv("work/muse_depthmaps/uniformity.csv",dtype={"prog":str})
fields=[("1049","COSMOS"),("1062","EDFS"),("1084","PFAC")]
filts_by={p:sorted(T[T.prog==p].filt.unique()) for p,_ in fields}
maxf=6
fig=plt.figure(figsize=(19,10.5))
gs=GridSpec(3,maxf+1,width_ratios=[1]*maxf+[0.08],hspace=0.45,wspace=0.35)
for ri,(prog,label) in enumerate(fields):
    sub=T[(T.prog==prog)&(T.mag5_psf.notna())]
    lo,hi=np.quantile(sub.mag5_psf,[0.02,0.98])
    sc=None
    print(prog,"colour clip",float(lo),float(hi),"n",len(sub),flush=True)
    for ci in range(maxf):
        ax=fig.add_subplot(gs[ri,ci])
        if ci>=len(filts_by[prog]):
            ax.axis("off"); continue
        filt=filts_by[prog][ci]
        g=T[(T.prog==prog)&(T.filt==filt)]; v=g[g.mag5_psf.notna()]
        u=U[(U.prog==prog)&(U.filt==filt)]
        assert len(u)==1 and int(u.n_valid.iloc[0])==len(v), (prog,filt,len(v))
        inv=g[g.mag5_psf.isna()&g.ra_med.notna()]
        sc=ax.scatter(v.ra_med,v.dec_med,c=v.mag5_psf,s=3,cmap="viridis",vmin=lo,vmax=hi,linewidths=0)
        if len(inv): ax.scatter(inv.ra_med,inv.dec_med,marker="x",s=8,c="red",linewidths=0.5)
        ax.set_title(f"{prog} {filt.upper()} n={len(v)} med={v.mag5_psf.median():.2f}",fontsize=9)
        ax.set_xlabel("RA deg",fontsize=8); ax.set_ylabel("Dec deg",fontsize=8); ax.tick_params(labelsize=7)
        print(" panel",prog,filt,"plotted",len(v),"invalid x",len(inv),"mag5 range",float(v.mag5_psf.min()),float(v.mag5_psf.max()),flush=True)
    cax=fig.add_subplot(gs[ri,maxf])
    cb=fig.colorbar(sc,cax=cax); cb.set_label(f"{prog} mag5 psf\n(clip {lo:.2f}-{hi:.2f})",fontsize=8); cb.ax.tick_params(labelsize=7)
fig.suptitle("Roman deep-field per-cell 5-sigma point-source depth (psf, per-visit SNR5-10 median over visits)\nred x = scope cell with no valid depth (cache rows present)",fontsize=12)
fig.savefig("work/muse_depthmaps/depth_maps.png",dpi=110,bbox_inches="tight"); plt.close(fig)
# Uniformity strips: sequential x, one label per group
groups=[]
for prog,_ in fields:
    for filt in filts_by[prog]: groups.append((prog,filt))
fig2,ax=plt.subplots(figsize=(15,6))
rng=np.random.RandomState(7)
for x,(prog,filt) in enumerate(groups):
    v=T[(T.prog==prog)&(T.filt==filt)&(T.mag5_psf.notna())]
    u=U[(U.prog==prog)&(U.filt==filt)].iloc[0]
    assert int(u.n_valid)==len(v)
    ax.scatter(x+rng.normal(0,0.07,len(v)),v.mag5_psf,s=4,alpha=0.35)
    ax.plot([x,x],[u.p10,u.p90],color="black",lw=0.8)
    ax.errorbar(x,u["median"],yerr=[[u["median"]-u.p25],[u.p75-u["median"]]],color="black",lw=2,capsize=3)
    ax.plot(x,u["median"],"o",color="red",ms=4)
    print(" strip",prog,filt,"x",x,"n",len(v),flush=True)
ax.set_xticks(range(len(groups))); ax.set_xticklabels([f"{p}\n{f.upper()}" for p,f in groups],fontsize=8)
ax.set_ylabel("cell mag5 (AB, psf point source)")
ax.set_title("Per-cell depth uniformity per field/filter: points=cells, red median, thick bar=IQR, thin line=p10-p90\n(single 1084 F158 point at 22.91 is recipe-failure outlier cell 270p72x60y34, see text)")
fig2.tight_layout(); fig2.savefig("work/muse_depthmaps/uniformity.png",dpi=110); plt.close(fig2)
from PIL import Image
for f in ["work/muse_depthmaps/depth_maps.png","work/muse_depthmaps/uniformity.png"]:
    a=np.asarray(Image.open(f).convert("L"),dtype=float)
    print(f,"shape",a.shape,"std",float(a.std()),flush=True); assert a.std()>5
for name,q in [("depth_maps",55),("uniformity",80)]:
    Image.open(f"work/muse_depthmaps/{name}.png").convert("RGB").save(f"work/muse_depthmaps/{name}.webp",quality=q,method=6)
    print(name+".webp bytes",os.path.getsize(f"work/muse_depthmaps/{name}.webp"),flush=True)
    assert os.path.getsize(f"work/muse_depthmaps/{name}.webp")<150000
print("done",flush=True)
