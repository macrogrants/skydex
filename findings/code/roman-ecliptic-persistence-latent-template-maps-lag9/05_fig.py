import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsecliptic/"; D=W+"figs/"; os.makedirs(D,exist_ok=True)
T=pd.read_csv(W+"templates_table.csv"); RAD=pd.read_csv(W+"radial_table.csv"); DEC=pd.read_csv(W+"decay_table.csv")
S=json.load(open(W+"summary.json")); L1=json.load(open(ROOT+"/work/muse_eclipticpersistencemap/summary.json"))
L23=json.load(open(ROOT+"/work/muse_lag2mapsecliptic/summary.json"))
L4=json.load(open(ROOT+"/work/muse_lag4mapsecliptic/summary.json")); L5=json.load(open(ROOT+"/work/muse_lag5mapsecliptic/summary.json")); L6=json.load(open(ROOT+"/work/muse_lag6mapsecliptic/summary.json"))
import os as _os
L7=json.load(open(ROOT+"/work/muse_lag7mapsecliptic/summary.json")) if _os.path.exists(ROOT+"/work/muse_lag7mapsecliptic/summary.json") else {}
L8=json.load(open(ROOT+"/work/muse_lag8mapsecliptic/summary.json")) if _os.path.exists(ROOT+"/work/muse_lag8mapsecliptic/summary.json") else {}
M=np.load(W+"template_maps.npz")
SAMP=["S120","S294","S307","S307Q"]
def save(fig,name):
    for dpi in (170,140,115,95,80):
        fig.savefig(D+name,dpi=dpi); sz=os.path.getsize(D+name)
        if sz<=150000: print(name,sz,"dpi",dpi); break
    plt.close(fig)
def crop(a): return a[5:36,5:36]
def get(lag,es,smp,kind,level="overall",group=None):
    g=group or ("all_%s"%es)
    k="lag%d|%s|%s|%s|%s|%s"%(lag,level,g,es,smp,kind)
    return M[k] if k in M else np.full((41,41),np.nan)
base=np.abs(np.concatenate([crop(get(9,es,"primary","signal_med")).ravel() for es in SAMP if np.isfinite(get(9,es,"primary","signal_med")).any()]))
vmax=float(np.nanmax(base)) if len(base) and np.isfinite(base).any() else 1.0
if not np.isfinite(vmax) or vmax<=0: vmax=1.0
# FIG1 maps: primary mean + nullpop mean rows, four sample columns; S307/S307Q no lag-9 coverage
fig=plt.figure(figsize=(11,6)); gs=fig.add_gridspec(2,4,width_ratios=[1,1,1,1])
rowspec=[("primary","lag-9 primary MEAN\nsat AB16-18"),("nullpop","lag-9 nullpop MEAN\nunsat AB19-21")]
for ri,(smp,lab) in enumerate(rowspec):
    for ci,es in enumerate(SAMP):
        ax=fig.add_subplot(gs[ri,ci])
        if es in ("S307","S307Q"):
            ax.text(0.5,0.5,"no lag-9\ncoverage\n(different\nfilter; audit\n0/7)",ha="center",va="center",fontsize=10,transform=ax.transAxes)
            ax.set_title("%s %s"%(es,lab),fontsize=9); ax.set_xlim(-15,15); ax.set_ylim(-15,15)
            continue
        mp=get(9,es,smp,"signal_mean")
        im=ax.imshow(crop(mp),origin="lower",cmap="RdBu_r",vmin=-vmax,vmax=vmax,extent=[-15,15,-15,15],interpolation="nearest")
        ax.set_title("%s %s"%(es,lab),fontsize=9); ax.set_xlabel("dx (px)")
        if ci==0: ax.set_ylabel("dy (px)")
fig.suptitle("Ecliptic 1020/1083 lag-9 latent template maps by sample (never pooled); S307/S307Q no lag-9 coverage; 1083 stare excluded",fontsize=11)
fig.tight_layout(); save(fig,"fig1_maps.png")
# FIG2 per-detector primary
fig,axs=plt.subplots(1,4,figsize=(13,3.6),sharex=True,sharey=True)
for ci,es in enumerate(SAMP):
    ax=axs[ci]
    qq=T[(T.level=="det_pooled")&(T.lag==9)&(T.esample==es)&(T["sample"]=="primary")].sort_values("group")
    if len(qq):
        x=np.array([int(g[3:]) for g in qq.group]); y=qq.A02_mean_nJy.to_numpy(float); e=qq.A02_mean_sigma.to_numpy(float)
        ax.errorbar(x,y,yerr=e,fmt="o-",capsize=2,ms=4,label="%s primary"%es)
    ax.axhline(0,color="k",lw=0.8); ax.set_title("lag9 %s primary per-detector A02"%es,fontsize=9)
    ax.set_xlabel("detector"); ax.set_xticks(range(1,19))
    if ci==0: ax.set_ylabel("mean A02 (nJy)")
fig.suptitle("Per-detector lag-9 template amplitudes, ecliptic by exposure-time class/sample (never pooled)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.90]); save(fig,"fig2_detectors.png")
# FIG2b crowding
fig,ax=plt.subplots(figsize=(10,4.2))
cp=T[T.level.str.startswith("crowd_primary")].copy()
cp["lab"]=[("lag%d %s:%s"%(r.lag,r.esample,r.group)) for r in cp.itertuples()]
y=np.arange(len(cp))
ax.errorbar(cp.A02_mean_nJy.to_numpy(float),y,xerr=cp.A02_mean_sigma.to_numpy(float),fmt="o",capsize=3,ms=4,color="#257de0")
ax.axvline(0,color="k",lw=0.8)
ax.set_yticks(y); ax.set_yticklabels(cp.lab,fontsize=8); ax.set_xlabel("primary mean A02 (nJy)")
ax.set_title("Crowding splits at lag 9 by sample (symclean3_9 vs not; density at the sample median)")
fig.tight_layout(); save(fig,"fig2b_crowding.png")
# FIG3 radial
fig,axs=plt.subplots(1,4,figsize=(13,3.6),sharex=True,sharey=True)
for ci,es in enumerate(SAMP):
    ax=axs[ci]
    ctr=[0.5,1.5,2.5,4,6.5,10,16]
    for smp,lab,sty in (("primary","primary signal","-"),("nullpop","nullpop signal","-")):
        q=RAD[(RAD.level=="overall")&(RAD.lag==9)&(RAD.esample==es)&(RAD["sample"]==smp)].sort_values("rlo")
        if len(q): ax.plot(ctr,q.signal_mean.to_numpy(float),sty+"o",ms=4,label=lab)
    q=RAD[(RAD.level=="overall")&(RAD.lag==9)&(RAD.esample==es)&(RAD["sample"]=="primary")].sort_values("rlo")
    if len(q): ax.plot(ctr,q.ctrl_mean.to_numpy(float),"k:o",ms=3,label="primary control")
    ax.axhline(0,color="k",lw=0.8); ax.set_xscale("log"); ax.set_title("lag9 %s radial"%es,fontsize=9)
    ax.set_xlabel("radius (px)"); ax.set_ylabel("nJy/px")
    if ci==0: ax.legend(fontsize=7)
fig.suptitle("Radial profiles per sample of the ecliptic lag-9 template maps (mean stack)",fontsize=11)
fig.tight_layout(rect=[0,0,1,0.90]); save(fig,"fig3_radial.png")
# FIG4 decay diagnostic
fig,ax=plt.subplots(figsize=(10,5.4))
xs=[]; ys=[]; es_=[]; labs=[]
for ci,es in enumerate(SAMP):
    pts=[(1,(L1.get(es,{}) or {}).get("primary",{}).get("A02_mean"),(L1.get(es,{}) or {}).get("primary",{}).get("sigma"))]
    for lag in (2,3):
        cur=((L23.get("lag%d"%lag,{}).get(es,{}) or {}).get("primary") or {})
        pts.append((lag,cur.get("A02_mean"),cur.get("sigma")))
    cur4=((L4.get("lag4",{}).get(es,{}) or {}).get("primary") or {})
    pts.append((4,cur4.get("A02_mean"),cur4.get("sigma")))
    cur5=((L5.get("lag5",{}).get(es,{}) or {}).get("primary") or {})
    pts.append((5,cur5.get("A02_mean"),cur5.get("sigma")))
    cur6=((L6.get("lag6",{}).get(es,{}) or {}).get("primary") or {})
    pts.append((6,cur6.get("A02_mean"),cur6.get("sigma")))
    cur7=((L7.get("lag7",{}).get(es,{}) or {}).get("primary") or {})
    if cur7.get("A02_mean") is not None: pts.append((7,cur7.get("A02_mean"),cur7.get("sigma")))
    cur8=((L8.get("lag8",{}).get(es,{}) or {}).get("primary") or {})
    if cur8.get("A02_mean") is not None: pts.append((8,cur8.get("A02_mean"),cur8.get("sigma")))
    cur=((S.get("lag9",{}).get(es,{}) or {}).get("primary") or {})
    pts.append((9,cur.get("A02_mean"),cur.get("sigma")))
    for lag,v,e in pts:
        if v is None or not np.isfinite(v): continue
        xs.append(lag+ci*0.18-0.27); ys.append(v); es_.append(e if e is not None and np.isfinite(e) else 0.0)
        labs.append("%s lag%d"%(es,lag))
ax.errorbar(xs,ys,yerr=es_,fmt="o",capsize=3,ms=6)
for x,y,l in zip(xs,ys,labs): ax.annotate(l,(x,y),fontsize=8,xytext=(3,4),textcoords="offset points")
ax.axhline(0,color="k",lw=0.8); ax.set_xticks([1,2,3,4,5,6,7,8,9]); ax.set_xticklabels(["lag 1\n(published map)","lag 2\n(lag2maps)","lag 3\n(lag2maps)","lag 4\n(lag4maps)","lag 5\n(lag5maps)","lag 6\n(lag6maps)","lag 7\n(lag7maps)","lag 8\n(lag8maps)","lag 9\n(this task)"])
ax.set_ylabel("primary mean A02 (nJy)"); ax.set_title("Ecliptic primary template A02 by sample and lag (separate points per class; no pooled decay law fitted)")
fig.tight_layout(); save(fig,"fig4_decay.png")
print("figs done; vmax",vmax)
