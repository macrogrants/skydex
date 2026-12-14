import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsecliptic/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); DEC=pd.read_csv(W+"decay_table.csv")
S=json.load(open(W+"summary.json")); L1=json.load(open(ROOT+"/work/muse_eclipticpersistencemap/summary.json"))
M=np.load(W+"template_maps.npz")
SAMP=["S120","S294","S307","S307Q"]
def save(fig,name):
    for dpi in (170,140,115,95,80,65,55,45):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def get(lag,es,smp,kind,level="overall",group=None):
    g=group or ("all_%s"%es)
    k="lag%d|%s|%s|%s|%s|%s"%(lag,level,g,es,smp,kind)
    return M[k] if k in M else np.full((41,41),np.nan)
base=np.abs(np.concatenate([crop(get(lag,es,"primary","signal_med")).ravel() for lag in (2,3) for es in SAMP if np.isfinite(get(lag,es,"primary","signal_med")).any()]))
vmax=float(np.nanmax(base)) if len(base) and np.isfinite(base).any() else 1.0
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
# FIG1 maps: rows lag2 primary mean, lag2 nullpop mean, lag3 primary mean, lag3 nullpop mean
fig=plt.figure(figsize=(11,11)); gs=fig.add_gridspec(4,5,width_ratios=[1,1,1,1,0.06])
rowspec=[(2,"primary","signal_mean","lag-2 primary MEAN\nsat AB16-18"),(2,"nullpop","signal_mean","lag-2 nullpop MEAN\nunsat AB19-21"),
         (3,"primary","signal_mean","lag-3 primary MEAN\nsat AB16-18"),(3,"nullpop","signal_mean","lag-3 nullpop MEAN\nunsat AB19-21")]
for ri,(lag,smp,kind,lab) in enumerate(rowspec):
    for ci,es in enumerate(SAMP):
        ax=fig.add_subplot(gs[ri,ci])
        if lag==3 and es=="S307":
            ax.text(0.5,0.5,"no lag-3\ncoverage\n(S307 has\nlags 1-2 only)",ha="center",va="center",fontsize=10,transform=ax.transAxes)
            ax.set_title("%s %s"%(es,lab),fontsize=9); ax.set_xlim(-15,15); ax.set_ylim(-15,15)
            continue
        mp=get(lag,es,smp,kind)
        im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
        ax.set_title("%s %s"%(es,lab),fontsize=9); ax.set_xlabel("dx (px)")
        if ci==0: ax.set_ylabel("dy (px)")
cax=fig.add_subplot(gs[:,4]); fig.colorbar(im,cax=cax,label="nJy / pixel")
fig.suptitle("Ecliptic 1020/1083 lag-2 and lag-3 latent template maps by sample (never pooled across samples or lags); 1083 stare excluded",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector primary per (lag,sample)
fig,axs=plt.subplots(2,4,figsize=(13,6),sharex=True,sharey=True)
for ri,lag in enumerate((2,3)):
    for ci,es in enumerate(SAMP):
        ax=axs[ri][ci]
        qq=T[(T.level=="det_pooled")&(T.lag==lag)&(T.esample==es)&(T["sample"]=="primary")].sort_values("group")
        if len(qq):
            x=np.array([int(g[3:]) for g in qq.group]); y=qq.A02_mean_nJy.to_numpy(float); e=qq.A02_mean_sigma.to_numpy(float)
            ax.errorbar(x,y,yerr=e,fmt="o-",capsize=2,ms=4,label="%s primary"%es)
        ax.axhline(0,color="k",lw=0.8); ax.set_title("lag%d %s primary per-detector A02"%(lag,es),fontsize=9)
        ax.set_xlabel("detector"); ax.set_xticks(range(1,19))
        if ci==0: ax.set_ylabel("mean A02 (nJy)")
fig.suptitle("Per-detector lag-2/lag-3 template amplitudes, ecliptic by exposure-time class/sample and lag (never pooled)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.94]); save(fig,"fig2_detectors.png")
# FIG2b crowding
fig,ax=plt.subplots(figsize=(10,5.6))
cp=T[T.level.str.startswith("crowd_primary")].copy()
cp["lab"]=[("lag%d %s:%s"%(r.lag,r.esample,r.group)) for r in cp.itertuples()]
y=np.arange(len(cp))
ax.errorbar(cp.A02_mean_nJy.to_numpy(float),y,xerr=cp.A02_mean_sigma.to_numpy(float),fmt="o",capsize=3,ms=4,color="#257de0")
ax.axvline(0,color="k",lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(cp.lab,fontsize=8); ax.set_xlabel("primary mean A02 (nJy)")
ax.set_title("Crowding splits by lag and sample (symclean3_L vs not; density at the (lag,sample) median)")
fig.tight_layout(); save(fig,"fig2b_crowding.png")
# FIG3 radial
fig,axs=plt.subplots(2,4,figsize=(13,6),sharex=True,sharey=True)
for ri,lag in enumerate((2,3)):
    for ci,es in enumerate(SAMP):
        ax=axs[ri][ci]
        ctr=[0.5,1.5,2.5,4,6.5,10,16]
        for smp,lab,sty in (("primary","primary signal","-"),("nullpop","nullpop signal","-")):
            q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD.esample==es)&(RAD["sample"]==smp)].sort_values("rlo")
            if len(q): ax.plot(ctr,q.signal_mean.to_numpy(float),sty+"o",ms=4,label=lab)
        q=RAD[(RAD.level=="overall")&(RAD.lag==lag)&(RAD.esample==es)&(RAD["sample"]=="primary")].sort_values("rlo")
        if len(q): ax.plot(ctr,q.ctrl_mean.to_numpy(float),"k:o",ms=3,label="primary control")
        ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log"); ax.set_title("lag%d %s radial"%(lag,es),fontsize=9)
        ax.set_xlabel("radius (px)"); ax.set_ylabel("nJy/px")
        if ri==0 and ci==0: ax.legend(fontsize=7)
fig.suptitle("Radial profiles per (lag, sample) of the ecliptic lag-2/lag-3 template maps (mean stack)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.94]); save(fig,"fig3_radial.png")
# FIG4 decay diagnostic
fig,ax=plt.subplots(figsize=(10,5.4))
xs=[]; ys=[]; es_=[]; labs=[]
for ci,es in enumerate(SAMP):
    ref=L1.get(es,{}).get("primary",{})
    pts=[(1,ref.get("A02_mean"),ref.get("sigma"))]
    for lag in (2,3):
        cur=S.get("lag%d"%lag,{}).get(es,{}).get("primary")
        pts.append((lag,cur.get("A02_mean") if cur else None,cur.get("sigma") if cur else None))
    for lag,v,e in pts:
        if v is None or not np.isfinite(v): continue
        xs.append(lag+ci*0.18-0.27); ys.append(v); es_.append(e if e is not None and np.isfinite(e) else 0.0)
        labs.append("%s lag%d"%(es,lag))
ax.errorbar(xs,ys,yerr=es_,fmt="o",capsize=3,ms=6)
for x,y,l in zip(xs,ys,labs): ax.annotate(l,(x,y),fontsize=8,xytext=(3,4),textcoords="offset points")
ax.axhline(0,color="k",lw=0.8); ax.set_xticks([1,2,3]); ax.set_xticklabels(["lag 1\n(published map)","lag 2\n(this task)","lag 3\n(this task; S307 absent)"])
ax.set_ylabel("primary mean A02 (nJy)"); ax.set_title("Ecliptic primary template A02 by sample and lag (separate points per class; no pooled decay law fitted)")
fig.tight_layout(); save(fig,"fig4_decay.png")
print("figs done; vmax",vmax)
