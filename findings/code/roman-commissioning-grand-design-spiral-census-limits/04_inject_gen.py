"""Blind synthetic injections for muse_spiral (RULES.md frozen plan): 18 stamps,
6 smooth, 6 grand-design 2-arm, 3 multi-arm (m=3), 3 flocculent.
Shuffled blind codes INJ-01..18 (seed 20261213); truth.csv sealed until classified.
Model: exponential disk + central bulge, optional azimuthal logarithmic-spiral
modulation or random clump blobs, Gaussian PSF sigma 0.18arcsec, noise sigma=1
with peak/noise 25-50. Second filter = same model x0.85, independent noise.
usage: 04_inject_gen.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
os.makedirs("work/muse_spiral/inject/stamps",exist_ok=True); os.makedirs("work/muse_spiral/inject/sheets",exist_ok=True)
rng=np.random.default_rng(20261213)
H=90; yy,xx=np.mgrid[0:181,0:181]; dx=(xx-H)*0.055; dy=(yy-H)*0.055; r=np.hypot(dx,dy); th=np.arctan2(dy,dx)
kinds=list(rng.permutation(["smooth"]*6+["grand_design_2arm"]*6+["multi_arm"]*3+["flocculent"]*3))  # code number carries no kind information
truth=[]
def smoothstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def make(kind,rng):
    rs=float(rng.uniform(0.65,1.25))  # arcsec exponential scale
    peak=float(rng.uniform(30,55))
    img=peak*np.exp(-r/rs)+0.55*peak*np.exp(-(r**2)/(2*0.22**2))
    pitch=float(np.radians(rng.uniform(14,26))); th0=float(rng.uniform(0,2*np.pi))
    if kind in ("grand_design_2arm","multi_arm"):
        m=2 if kind=="grand_design_2arm" else 3
        A=float(rng.uniform(0.50,0.80)) if m==2 else float(rng.uniform(0.40,0.60))
        env=smoothstep(0.25,0.7,r)* (1-smoothstep(2.6*rs,3.4*rs,r))
        phase=m*(th-th0-np.log(np.maximum(r,0.05)/0.55)/np.tan(pitch))
        factor=np.clip(1+A*env*np.cos(phase),0.12,None)
        img=img*factor
    elif kind=="flocculent":
        for _ in range(int(rng.integers(12,19))):
            rr=float(rng.uniform(0.7*rs,2.8*rs)); aa=float(rng.uniform(0,2*np.pi))
            cx,cy=rr*np.cos(aa),rr*np.sin(aa); sg=float(rng.uniform(0.10,0.22)); amp=float(rng.uniform(0.25,0.65))*peak*np.exp(-rr/rs)
            img=img+amp*np.exp(-(((dx-cx)**2+(dy-cy)**2)/(2*sg**2)))
    img=gaussian_filter(img,0.18/0.055,mode="constant")
    img=img*(peak/max(img.max(),1e-9))*0.9
    return img
for pos,kind in enumerate(kinds):
    code="INJ-%02d"%(pos+1)
    img=make(kind,rng)
    a=img+rng.normal(0,1.0,img.shape)
    b=0.85*img+rng.normal(0,1.0,img.shape)
    np.savez_compressed("work/muse_spiral/inject/stamps/%s.npz"%code,s_f158=a.astype("f4"),n_f158=np.array(3),s_f106=b.astype("f4"),n_f106=np.array(3))
    truth.append(dict(code=code,true_kind=kind))
truth=pd.DataFrame(truth)
truth.to_csv("work/muse_spiral/inject/truth_sealed.csv",index=False)
codes=truth.code.tolist()  # presentation in code order; kinds already shuffled onto codes
def show(ax,arr,title):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((H,H),0.4/0.055,fill=False,color="tab:red",lw=0.8))
    ax.set_title(title,fontsize=10); ax.set_xticks([]); ax.set_yticks([])
for si in range(0,18,4):
    chunk=codes[si:si+4]
    fig,axes=plt.subplots(2,4,figsize=(16,8))
    for j,code in enumerate(chunk):
        z=np.load("work/muse_spiral/inject/stamps/%s.npz"%code)
        show(axes[j//2,(j%2)*2],z["s_f158"],"%s F158"%code)
        show(axes[j//2,(j%2)*2+1],z["s_f106"],"F106")
    for ax in axes.flat[len(chunk)*2:]: ax.axis("off")
    fig.suptitle("muse_spiral injection blind sheet %d"%(si//4+1),fontsize=11); fig.tight_layout()
    fig.savefig("work/muse_spiral/inject/sheets/inj_sheet_%02d.png"%(si//4+1),dpi=110); plt.close(fig)
print("injections written; truth sealed at work/muse_spiral/inject/truth_sealed.csv (do not open until classified)")
