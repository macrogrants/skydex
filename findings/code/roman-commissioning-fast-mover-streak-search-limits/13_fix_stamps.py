import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
# Regenerate ONLY the six montage stamp images (see HANDOFF coordinator note 2026-12-12).
# Downloads L2 for the 4 distinct exp-detectors behind idx 30,31,32,33,34,0, extracts the
# same 101x101 stamps at catalogue x_psf/y_psf, renders with percentile stretch 5-99.5
# (viridis), rebuilds fig_stamps.png montage with identical panel titles, copies to the
# staging dir. Does NOT read/write pixel_results.csv measurements or change any verdict.
import sys; sys.path.insert(0,"code"); sys.path.insert(0,"code/muse_streaks")
import numpy as np, pandas as pd, asdf, shutil
from s3util import get
from pixlib import get_stamp
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
W="work/muse_streaks"
def stats(p):
    a=np.asarray(Image.open(p).convert("RGB")).astype(float)
    return dict(shape=a.shape,mean=float(a.mean()),white_frac=float((a>250).all(axis=2).mean()),nonwhite_frac=float((~((a>250).all(axis=2))).mean()),finite_frac=float(np.isfinite(a).mean()),vmin=float(a.min()),vmax=float(a.max()))
print("BEFORE fig_stamps",stats(f"{W}/fig_stamps.png"))
R=pd.read_csv(f"{W}/pixel_results.csv")
top=R.sort_values("score",ascending=False).head(6).copy()
print("montage idx order",top["idx"].tolist())
def download_l2(prog,exp,filt,det):
    fl=str(filt).lower(); key=f"roman/public/{int(prog)}/L2/{exp}_wfi{int(det):02d}_{fl}_cal.asdf"; dest=f"{W}/pixels/tmp/fix_{exp}_wfi{int(det):02d}_{fl}_cal.asdf"
    get(key,dest)
    with asdf.open(dest) as af: data=np.asarray(af["roman"]["data"])
    os.remove(dest); return data
stamps={}
for (prog,exp,filt,det),g in top.groupby(["prog","exp","filt","det"]):
    print("group",prog,exp,filt,det,"n=",len(g),flush=True)
    data=download_l2(prog,exp,filt,det)
    for _,row in g.iterrows():
        idx=int(row["idx"]); stamp,xi,yi=get_stamp(data,float(row["x_psf"]),float(row["y_psf"]),50)
        fin=np.isfinite(stamp)
        print(f"idx {idx} stamp finite_frac={fin.mean():.3f} min={np.nanmin(stamp):.3f} max={np.nanmax(stamp):.3f} median={np.nanmedian(stamp):.3f}")
        stamps[idx]=stamp
        lo=np.nanpercentile(stamp,5); hi=np.nanpercentile(stamp,99.5)
        fig,ax=plt.subplots(figsize=(3,3))
        ax.imshow(np.nan_to_num(stamp),origin="lower",vmin=lo,vmax=(hi if hi>lo else lo+1),cmap="viridis")
        ax.set_title(str(idx),fontsize=7); ax.axis("off")
        fig.tight_layout(pad=0.2); fig.savefig(f"{W}/pixels/stamps/stamp_{idx:03d}.png",dpi=60); plt.close(fig)
        print(f"  rendered stamp_{idx:03d}.png",stats(f"{W}/pixels/stamps/stamp_{idx:03d}.png"))
    del data
# montage identical layout/titles to 11_summary.py
fig,axes=plt.subplots(2,3,figsize=(7,4.5))
for ax,(_,r) in zip(axes.flat,top.reset_index(drop=True).iterrows()):
    ii=int(r["idx"])
    ax.imshow(plt.imread(f"{W}/pixels/stamps/stamp_{ii:03d}.png"))
    ax.set_title("idx %d ax=%.1f L=%.1f"%(ii,float(r["axis"]),float(r["length4_arcsec"])),fontsize=7); ax.axis("off")
fig.tight_layout(); fig.savefig(f"{W}/fig_stamps.png",dpi=100); plt.close(fig)
# compress under the 150 KB image limit: resize to width 560 + 128-colour palette (PIL)
_im=Image.open(f"{W}/fig_stamps.png").convert("RGB")
_q=_im.resize((560,int(_im.height*560/_im.width))).convert("P",palette=Image.ADAPTIVE,colors=128)
_q.save(f"{W}/fig_stamps.png",optimize=True)
print("AFTER fig_stamps",stats(f"{W}/fig_stamps.png"))
shutil.copy(f"{W}/fig_stamps.png","skydex/muse_streaks/roman-commissioning-fast-mover-streak-search-limits/fig_stamps.png")
print("copied to staging dir")
# per-panel structure check on montage quadrants (approx): nonwhite fraction per sixth
a=np.asarray(Image.open(f"{W}/fig_stamps.png").convert("RGB")).astype(float)
h,w=a.shape[:2]
for i in range(6):
    r0=(i//3)*h//2; c0=(i%3)*w//3
    panel=a[r0:r0+h//2,c0:c0+w//3]
    print(f"panel {i} idx={int(top.iloc[i]['idx'])} nonwhite_frac={float((~((panel>250).all(axis=2))).mean()):.3f} mean={panel.mean():.1f}")
