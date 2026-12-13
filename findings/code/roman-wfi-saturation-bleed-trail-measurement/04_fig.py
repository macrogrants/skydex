import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT="the project root"; W=ROOT+"/work/muse_satbleed/"; Sdir=ROOT+"/skydex/muse_satbleed/"
os.makedirs(Sdir,exist_ok=True)
M=pd.read_csv(W+"measurements.csv",dtype={"prog":str,"exp":str}); M=M[M.edge_fail==0].copy()
M["maskmax"]=M[["maskfrac_yp","maskfrac_ym","maskfrac_xp","maskfrac_xm"]].max(axis=1)
Q=M[M.maskmax<=0.30].copy()
sat17=Q[(Q.sat)&(Q.ab<17)]
axis=max(("yp","ym","xp","xm"),key=lambda d: float(np.median(sat17[f"len_{d}_20"])) if len(sat17) else 0)
print("axis",axis,"n_sat17",len(sat17),flush=True)
BINORD=["<15","15-16","16-17","17-18","18-19","19-20"]
# ---- Fig1 lengths/sums ----
fig,axs=plt.subplots(1,3,figsize=(11,3.6))
ax=axs[0]
for d,lab in [("yp","+y col"),("ym","-y col"),("xp","+x row"),("xm","-x row")]:
    xs=[];ys=[]
    for b in BINORD:
        g=Q[(Q.sat)&(Q.ab_bin==b)]
        if len(g)>=3: xs.append(float(np.median(g.ab))); ys.append(float(np.median(g[f"len_{d}_20"])))
    ax.plot(xs,ys,"o-",label=lab)
ax.set_xlabel("catalogue AB (kron), bin median"); ax.set_ylabel("median length_beyond8 @20sigma (px)")
ax.set_title("Pooled saturated: length by direction"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax=axs[1]
for prog,g0 in Q[Q.sat].groupby("prog"):
    xs=[];ys=[]
    for b in BINORD:
        g=g0[g0.ab_bin==b]
        if len(g)>=3: xs.append(float(np.median(g.ab))); ys.append(float(np.median(g[f"len_{axis}_20"])))
    ax.plot(xs,ys,"o-",label=f"{prog} ({axis})")
ax.set_xlabel("catalogue AB (kron), bin median"); ax.set_ylabel(f"median length_beyond8 @20 ({axis}, px)")
ax.set_title("Saturated length vs AB by programme"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
ax=axs[2]
for prog,g0 in Q[Q.sat].groupby("prog"):
    xs=[];ys=[]
    for b in BINORD:
        g=g0[g0.ab_bin==b]
        if len(g)>=3: xs.append(float(np.median(g.ab))); ys.append(float(np.median(g[f"sum_{axis}"])))
    ax.plot(xs,ys,"o-",label=f"{prog} sum {axis}")
ax.set_xlabel("catalogue AB (kron), bin median"); ax.set_ylabel(f"median corridor sum {axis} (nJy, L2 scale)")
ax.set_yscale("symlog",linthresh=1000); ax.set_title("Saturated trail luminosity vs AB"); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(Sdir+"fig_lengths.png",dpi=110); plt.close(fig)
print("fig_lengths bytes",os.path.getsize(Sdir+"fig_lengths.png"),flush=True)
# ---- Fig2 montage ----
mmap={int(r.target_id):r for r in M.itertuples()}
stamps=sorted([f for f in os.listdir(W+"stamps") if f.startswith("stamp_")])
print("stamps",len(stamps),flush=True)
ids=[int(s[6:11]) for s in stamps]
n=len(ids); ncol=3; nrow=int(np.ceil(n/ncol)) if n else 1
fig,axs=plt.subplots(nrow,ncol,figsize=(8,1.55*nrow))
axs=np.atleast_1d(axs).ravel()
for i,tid in enumerate(ids):
    ax=axs[i]; st=np.load(W+f"stamps/stamp_{tid:05d}.npy").astype(float)
    r=mmap.get(tid)
    sig=float(r.sigma_pix_njy) if r is not None else 1.0
    img=np.arcsinh(st/(5*max(sig,1e-9)))
    ax.imshow(img[100:421,:],origin="lower",aspect="auto",cmap="gray_r",vmin=-1,vmax=6)
    ax.axhline(160,color="red",lw=0.8); ax.set_xticks([]); ax.set_yticks([])
    lab=f"{r.prog} det{int(r.det)} AB{r.ab:.1f} {'SAT' if r.sat else 'unsat'} len{axis}={int(getattr(r,f'len_{axis}_20'))}" if r is not None else f"id{tid}"
    ax.set_title(lab,fontsize=7)
for j in range(n,len(axs)): axs[j].axis("off")
fig.suptitle("L2 stamps (81 cols x 321 rows shown of 521, asinh/5sigma, red=catalogue row); see entry text",fontsize=9)
fig.tight_layout(rect=[0,0,1,0.97]); fig.savefig(Sdir+"fig_montage.png",dpi=72); plt.close(fig)
from PIL import Image
_im=Image.open(Sdir+"fig_montage.png").convert("P",palette=Image.ADAPTIVE,colors=128)
_im.save(Sdir+"fig_montage.png",optimize=True)
print("fig_montage bytes",os.path.getsize(Sdir+"fig_montage.png"),flush=True)
