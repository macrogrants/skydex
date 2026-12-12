import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
os.makedirs("work/muse_ringgal/inject",exist_ok=True)
HALF=90; PS=0.055
rng=np.random.default_rng(98765)
yy,xx=np.mgrid[0:181,0:181]; x=(xx-HALF)*PS; y=(yy-HALF)*PS
def make(kind,seed):
    r=np.random.default_rng(seed)
    pa=r.uniform(0,np.pi); ell=r.uniform(0,0.3); q=1-ell
    xr=np.cos(pa)*x+np.sin(pa)*y; yr=-np.sin(pa)*x+np.cos(pa)*y
    re=np.sqrt(xr**2+(yr/q)**2)
    if kind=="ring":
        Rr=r.uniform(0.6,1.1); wr=r.uniform(0.12,0.25)
        img=250*np.exp(-re/r.uniform(0.35,0.55)) + r.uniform(700,1100)*np.exp(-0.5*((re-Rr)/wr)**2)
    else:
        img=1000*np.exp(-re/r.uniform(0.5,0.9))
    img=gaussian_filter(img,0.18/PS/2.355)
    img=img+r.normal(0,7.0,img.shape)
    return img
rows=[]
truth=[]
for i in range(12):
    kind="ring" if i<6 else "smooth"
    rows.append((kind,1000+i))
order=rng.permutation(12)
imgs={}
for pos,idx in enumerate(order):
    kind,seed=rows[idx]; code="SYN-%02d"%(pos+1)
    imgs[code]=make(kind,seed); truth.append(dict(code=code,kind=kind,seed=seed))
pd.DataFrame(truth).to_csv("work/muse_ringgal/inject_truth_secret.csv",index=False)
def show(ax,arr,title):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((HALF,HALF),0.4/PS,fill=False,color="tab:red",lw=0.8))
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
codes=[t["code"] for t in truth]
for si in range(0,12,6):
    fig,axes=plt.subplots(2,3,figsize=(12,8))
    for j,code in enumerate(codes[si:si+6]):
        show(axes.flat[j],imgs[code],"%s Fsyn"%(code))
    fig.suptitle("muse_ringgal blind injection sheet %d"%(si//6+1),fontsize=10)
    fig.tight_layout(); fig.savefig("work/muse_ringgal/inject/sheet_syn_%02d.png"%(si//6+1),dpi=110); plt.close(fig)
print("made blind injection sheets; truth sealed in inject_truth_secret.csv (do not open before classifying SYN codes)")
