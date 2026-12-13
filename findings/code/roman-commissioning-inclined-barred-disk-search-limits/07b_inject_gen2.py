"""Blind synthetic injection stamps for the visual bar classifier (RULES.md injection plan).
12 synthetics (6 barred inclined disk, 6 unbarred), same 181x181/0.055 arcsec format, Gaussian PSF
sigma 0.18/2.355 arcsec, noise matched to typical stamp robust scatter. Shuffled blind codes INJ-01..12
(seed 20261212); truth written to inject2_truth.csv only AFTER sheets are classified (scored by 08_inject_score.py).
usage: 07_inject_gen.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
os.makedirs("work/muse_barredgalaxies/inject2",exist_ok=True); os.makedirs("work/muse_barredgalaxies/inject2_sheets",exist_ok=True)
rng=np.random.default_rng(20261213)
HALF=90; yy,xx=np.mgrid[0:181,0:181]; E=-(xx-HALF)*0.055; N=(yy-HALF)*0.055
def make(barred, pa_disk_deg, pa_bar_deg, bar_len, bar_frac, incl_e):
    # disk: exponential in elliptical radius, axis ratio b/a=1-incl_e, PA_disk E of N
    th=np.radians(pa_disk_deg); # unit vectors: major (sin,cos) in (E,N); minor (cos,-sin)
    uM=E*np.sin(th)+N*np.cos(th); uM2=E*np.cos(th)-N*np.sin(th)  # wait: components along major/minor
    # u_major coord = E*sin(pa)+N*cos(pa); u_minor = E*cos(pa)-N*sin(pa)
    umaj=E*np.sin(th)+N*np.cos(th); umin=E*np.cos(th)-N*np.sin(th)
    q=1-incl_e; rell=np.sqrt(umaj**2+(umin/max(q,0.2))**2)
    disk=np.exp(-rell/0.9)
    bulge=np.exp(-(E**2+N**2)/(2*0.28**2))*0.45
    img=disk+bulge
    if barred:
        tb=np.radians(pa_bar_deg); bM=E*np.sin(tb)+N*np.cos(tb); bm=E*np.cos(tb)-N*np.sin(tb)
        half=bar_len/2
        bar=np.exp(-(bm/0.13)**2) * (np.abs(bM)<=half) * (0.5+0.5*np.cos(np.pi*bM/max(half,1e-6)))
        # soften bar ends by smoothing later; amplitude scaled
        img=img+bar_frac*bar*3.0
    img=gaussian_filter(img,sigma=(0.18/2.355)/0.055)
    img=img/img.max()
    peak=rng.uniform(3000,9000)
    noise_sig=rng.uniform(12,22)
    arr=img*peak+rng.normal(0,noise_sig,img.shape)
    return arr.astype("f4")
truth=[]
cases=[]
for i in range(6):
    cases.append(dict(barred=1,pa_disk=float(rng.uniform(0,180)),pa_bar=float(rng.uniform(0,180)),bar_len=float(rng.uniform(1.4,2.2)),bar_frac=float(rng.uniform(0.5,0.85)),incl_e=float(rng.uniform(0.35,0.55))))
for i in range(6):
    cases.append(dict(barred=0,pa_disk=float(rng.uniform(0,180)),pa_bar=np.nan,bar_len=np.nan,bar_frac=0.0,incl_e=float(rng.uniform(0.35,0.55))))
order=rng.permutation(12)
for j,idx in enumerate(order):
    c=cases[idx]; code="INJ2-%02d"%(j+1)
    arr=make(c["barred"],c["pa_disk"],c["pa_bar"] if np.isfinite(c["pa_bar"]) else 0,c["bar_len"] if np.isfinite(c["bar_len"]) else 1.0,c["bar_frac"],c["incl_e"])
    np.savez_compressed("work/muse_barredgalaxies/inject2/%s.npz"%code,s_f158=arr,n_f158=np.array(3))
    truth.append(dict(code=code,**c))
    print(code,"barred",c["barred"],"pa_disk %.0f pa_bar %s len %s"%(c["pa_disk"],("%.0f"%c["pa_bar"]) if np.isfinite(c["pa_bar"]) else "-",("%.2f"%c["bar_len"]) if np.isfinite(c["bar_len"]) else "-"),flush=True)
pd.DataFrame(truth).to_csv("work/muse_barredgalaxies/inject2_truth.csv",index=False)
codes=[t["code"] for t in truth]
def show(ax,arr,title):
    sg=1.4826*np.nanmedian(np.abs(arr-np.nanmedian(arr)))
    ax.imshow(arr,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest")
    ax.add_patch(plt.Circle((HALF,HALF),0.4/0.055,fill=False,color="tab:red",lw=0.8))
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([])
for si in range(0,12,6):
    chunk=codes[si:si+6]; fig,axes=plt.subplots(2,6,figsize=(15,6.4))
    for j,code in enumerate(chunk):
        z=np.load("work/muse_barredgalaxies/inject2/%s.npz"%code)
        show(axes[j//3,(j%3)*2],z["s_f158"],"%s F158 (synthetic)"%code); axes[j//3,(j%3)*2+1].axis("off"); axes[j//3,(j%3)*2+1].set_title("%s no second filter"%code,fontsize=9)
    fig.suptitle("muse_barredgalaxies BLIND INJECTION sheet %d (N up E left)"%(si//6+1),fontsize=10)
    fig.tight_layout(); fig.savefig("work/muse_barredgalaxies/inject2_sheets/inject2_sheet_%02d.png"%(si//6+1),dpi=100); plt.close(fig)
print("injections done")
