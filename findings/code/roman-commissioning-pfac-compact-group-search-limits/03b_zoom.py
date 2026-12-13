import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_compactgroups"); import photlib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Q=pd.read_csv("work/muse_compactgroups/pixel_quant.csv")
firstcell={}
for si in Q.sysidx.unique(): firstcell[int(si)]=Q[Q.sysidx==si].iloc[0].cell
sel=[]
for r in Q.itertuples():
    edge=(r.x<350) or (r.x>4650) or (r.y<350) or (r.y>4650)
    cross=(firstcell.get(int(r.sysidx))!=r.cell)
    q=Q[Q.sysidx==int(r.sysidx)]; same=q[q.cell==firstcell.get(int(r.sysidx))]
    xs=same.x.values; ys=same.y.values
    half=int(np.clip(max(xs.max()-xs.min(),ys.max()-ys.min())/2+25,45,150)) if len(xs) else 150
    cxm=float(xs.mean()) if len(xs) else float(r.x); cym=float(ys.mean()) if len(ys) else float(r.y)
    outside=cross or (abs(float(r.x)-cxm)>half) or (abs(float(r.y)-cym)>half)
    if edge or cross or outside: sel.append(r)
print("zoom members",len(sel),"of",len(Q))
for r in sel: print(int(r.sysidx),int(r.sid),r.cell,f"x={r.x:.0f} y={r.y:.0f}",f"off={r.peak_offset_px} snr={r.aperture_snr_r5:.1f}")
os.makedirs("work/muse_compactgroups/stamps",exist_ok=True)
n=len(sel); ncols=6; nrows=int(np.ceil(max(n,1)/ncols))
fig,axes=plt.subplots(nrows,ncols,figsize=(18,3*nrows)); axes=np.array(axes).ravel()
for ax,r in zip(axes,sel):
    try:
        cut,x0,y0=photlib.cutout(r.l3key,float(r.x),float(r.y),35)
        v=np.nanpercentile(cut,[1,99.5]); ax.imshow(cut,vmin=v[0],vmax=v[1],cmap="viridis",origin="lower")
        ax.plot([float(r.x)-x0],[float(r.y)-y0],"r+",ms=9)
        ax.set_title(f"grp{int(r.sysidx)} sid{int(r.sid)} off{r.peak_offset_px:.1f}px",fontsize=7)
    except Exception as e: ax.set_title(f"grp{int(r.sysidx)} sid{int(r.sid)} FAIL {e}",fontsize=7)
    ax.set_xticks([]); ax.set_yticks([])
for ax in axes[len(sel):]: ax.axis("off")
fig.tight_layout(); fig.savefig("work/muse_compactgroups/stamps/zoom_edge.png",dpi=110); plt.close(fig)
pd.DataFrame([dict(sysidx=int(r.sysidx),sid=int(r.sid),cell=r.cell,x=float(r.x),y=float(r.y)) for r in sel]).to_csv("work/muse_compactgroups/zoom_edge_members.csv",index=False)
print("saved zoom_edge.png")
