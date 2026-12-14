import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); W=ROOT+"/work/muse_m13crosstalk/"; SK=ROOT+"/skydex/muse_m13crosstalk/assets/"
os.makedirs(SK,exist_ok=True)
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
S=json.load(open(W+"summary.json"))
F=S["families"]
def gv(d,k):
    if not d: return np.nan
    v=d.get(k); return float(v) if v is not None else np.nan
fig,axs=plt.subplots(2,2,figsize=(10,7))
ax=axs[0,0]
labs=["intra_primary","intra_alt","inter_primary","inter_mx","inter_my","inter_mxy"]
y=np.arange(len(labs))
for i,lab in enumerate(labs):
    g=F[lab]["fit"]; b=gv(g,"b"); se=gv(g,"se_boot")
    ax.errorbar(b,i,xerr=se,fmt="o",ms=4,capsize=2,label=lab)
    dg=F[lab].get("diag")
    if dg: ax.plot(gv(dg,"b"),i-0.22,marker="s",ms=3,mfc="none",label="diag ctrl" if i==0 else None)
    rw=F[lab].get("row")
    if rw: ax.plot(gv(rw,"b"),i+0.22,marker="^",ms=3,mfc="none",label="row ctrl" if i==0 else None)
ax.axvline(0,color="k",lw=0.8); ax.set_yticks(y); ax.set_yticklabels(labs); ax.invert_yaxis()
ax.set_xlabel("coefficient b (victim nJy per aggressor nJy)"); ax.set_title("Pooled family coefficients (clean) + controls")
ax.legend(fontsize=7,loc="best"); ax.grid(alpha=0.3)
# B binned medians
V=pd.read_csv(W+"victim_rows.csv")
ax=axs[0,1]
for fam,kind,mark in (("intra_primary","centre","o"),("intra_primary","diagA","s"),("inter_primary","centre","^")):
    d=V[(V.family==fam)&(V.kind==kind)&(V.clean)&(V.ndq==0)]
    if len(d)<50: continue
    bins=np.logspace(np.log10(max(d.agg_flux02.min(),1e3)),np.log10(d.agg_flux02.max()),9)
    d=d.assign(bin=pd.cut(d.agg_flux02,bins))
    g=d.groupby("bin",observed=True).agg(x=("agg_flux02","median"),y=("flux02","median"),n=("flux02","size"))
    ax.plot(g.x,g.y,mark,ms=4,label=f"{fam} {kind} (n={len(d)})")
b=gv(F["intra_primary"]["fit"],"b")
xs=np.array([1e5,3e6]); ax.plot(xs,b*xs,"k--",lw=1,label="primary fit")
ax.set_xscale("log"); ax.set_xlabel("aggressor aperture flux (nJy)"); ax.set_ylabel("median victim flux (nJy)")
ax.set_title("Binned medians vs aggressor flux"); ax.legend(fontsize=7); ax.grid(alpha=0.3,which="both"); ax.ticklabel_format(style="sci",axis="y",scilimits=(0,0))
# C relsep
ax=axs[1,0]
rel=S["splits"]["intra_by_relsep"]
x=np.array([int(k) for k in rel.keys()]); yv=np.array([gv(rel[k],"b") for k in rel.keys()]); ev=np.array([gv(rel[k],"se_boot") for k in rel.keys()])
o=np.argsort(x); ax.errorbar(x[o],yv[o],yerr=ev[o],fmt="o-",ms=3,capsize=2)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("|segment separation|"); ax.set_ylabel("coefficient")
ax.set_title("Intra-primary by relative segment separation"); ax.grid(alpha=0.3)
# D inter by victim detector
ax=axs[1,1]
dv=S["splits"]["inter_by_detvic"]
x=np.array([int(k) for k in dv.keys()]); yv=np.array([gv(dv[k],"b") for k in dv.keys()]); ev=np.array([gv(dv[k],"se_boot") for k in dv.keys()])
o=np.argsort(x); ax.errorbar(x[o],yv[o],yerr=ev[o],fmt="o-",ms=3,capsize=2)
ax.axhline(0,color="k",lw=0.8); ax.set_xlabel("victim detector"); ax.set_ylabel("coefficient"); ax.set_xticks(range(1,19))
ax.set_title("Inter-primary by victim detector"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(SK+"crosstalk_m13.png",dpi=95); plt.close(fig)
print("wrote main figure",flush=True)
# --- stamp figure: strongest clean intra-primary victims ---
d=V[(V.family=="intra_primary")&(V.kind=="centre")&(V.clean)&(V.ndq==0)].copy()
d["snr"]=d.flux02/d.err02.replace(0,np.nan)
top=d[d.agg_flux02>1000].sort_values("flux02",ascending=False).head(6)
print("stamp victims:\n",top[["agg_id","exp","det_agg","seg_agg","seg_vic","x","y","agg_x","agg_y","flux02","err02","agg_flux02"]].to_string(index=False),flush=True)
fig,axs=plt.subplots(6,2,figsize=(7,10))
cache={}
for i,r in enumerate(top.itertuples()):
    gate()
    exp=str(r.exp); det=int(r.det_agg)
    if (exp,det) not in cache:
        arr,meta=read_cal(f"roman/public/1055/L2/{exp}_wfi{det:02d}_f146_cal.asdf",names=("data",),nchunk=3)
        cache[(exp,det)]=(arr["data"].astype(float)*float(meta["njy_per_pix"]))
    img=cache[(exp,det)]
    for j,(cx,cy,ttl) in enumerate([(float(r.agg_x),float(r.agg_y),"aggressor"),(float(r.x),float(r.y),"victim (primary map)")]):
        ix,iy=int(round(cx)),int(round(cy))
        st=img[iy-14:iy+15,ix-14:ix+15]
        ax=axs[i,j]; vmin,vmax=np.nanpercentile(st,[2,99.5])
        if j==1: vmin,vmax=(-abs(vmax)*0.2-1,abs(vmax))
        ax.imshow(st,vmin=vmin,vmax=vmax,cmap="viridis",origin="lower"); ax.plot([14],[14],"+",color="cyan",ms=8)
        ax.set_xticks([]); ax.set_yticks([])
        if i==0: ax.set_title(ttl,fontsize=9)
        if j==1: ax.set_title(f"victim {r.flux02:.0f}+/-{r.err02:.0f} nJy; agg {r.agg_flux02:.3g} nJy; ratio {(r.flux02/r.agg_flux02 if r.agg_flux02 else float("nan")):.2e}",fontsize=8)
fig.suptitle("Strongest clean intra-primary victims (diagnostics)",fontsize=11)
fig.tight_layout(); fig.savefig(SK+"crosstalk_stamps.png",dpi=85); plt.close(fig)
print("wrote stamp figure; cache images",len(cache),flush=True)
for f in ("crosstalk_m13.png","crosstalk_stamps.png"):
    print(f,os.path.getsize(SK+f),flush=True)
