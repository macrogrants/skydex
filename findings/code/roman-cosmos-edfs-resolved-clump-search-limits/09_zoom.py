import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings, numpy as np, pandas as pd, matplotlib
warnings.simplefilter("ignore"); matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0,"code/muse_streams"); sys.path.insert(0,"code/highz")
import l3io, cellwcs
prog,ra,dec,R,cell=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
meta=pd.concat([pd.read_csv(f,dtype=str) for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv")],ignore_index=True)
m=meta[(meta.cell==cell)&(meta.filt.str.lower()=="f158")]
keys=sorted(set(m.key.str.replace("/L4/","/L3/").str.replace("_cat.parquet","_coadd.asdf")))
img=None
for k in keys:
    t=l3io.read_array(k,"data")
    if np.isfinite(t).mean()>0.5: img=t; print("key",k,float(np.isfinite(t).mean())); break
samp=pd.read_parquet(f"work/muse_satclumps/samples/{prog}_point.parquet")
sub=samp[samp.cell==cell]
px,py=cellwcs.sky2pix(prog,cell,sub.ra.values,sub.dec.values)
cxp,cyp=cellwcs.sky2pix(prog,cell,np.array([ra]),np.array([dec])); cxp,cyp=float(cxp[0]),float(cyp[0])
half=int((R+70)/0.11); x0,x1=int(cxp-half),int(cxp+half); y0,y1=int(cyp-half),int(cyp+half)
ox,oy=max(x0,0),max(y0,0); cut=img[oy:y1,ox:x1].astype("f8")
med=np.nanmedian(cut); mad=np.nanmedian(np.abs(cut-med))*1.4826; p99=np.nanpercentile(cut,99)
scale=max(3*mad,(p99-med)/5,1e-30); disp=np.arcsinh(np.clip((cut-med)/scale,-2,10))
fig,ax=plt.subplots(figsize=(8,8))
ax.imshow(disp,origin="lower",cmap="gray_r",vmin=-1,vmax=3)
sl=sub.slice.values
ax.scatter((px-ox)[sl==1],(py-oy)[sl==1],s=120,facecolors="none",edgecolors="red",lw=1.2)
ax.scatter((px-ox)[sl==0],(py-oy)[sl==0],s=50,facecolors="none",edgecolors="cyan",lw=0.8)
ax.add_patch(plt.Circle((cxp-ox,cyp-oy),R/0.11,fill=False,color="yellow",lw=2))
ax.set_title(f"{prog} zoom ra={ra:.5f} dec={dec:.5f} R={R:.0f} cell {cell} +-{(R+70):.0f}arcsec")
fig.tight_layout(); fig.savefig(f"work/muse_satclumps/pixel/figs/{prog}_zoom_{cell}.png",dpi=100); plt.close(fig)
print("done",flush=True)
