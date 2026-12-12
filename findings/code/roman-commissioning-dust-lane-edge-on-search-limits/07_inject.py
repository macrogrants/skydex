import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(13579)
os.makedirs("work/muse_dustlane/inject3",exist_ok=True)
N=181; yy,xx=np.mgrid[0:N,0:N]; cx=cy=90
truth=[]
for i in range(12):
    lane = i%2==0  # 6 lane, 6 no-lane alternating by construction index
    pa=np.radians(rng.uniform(0,180)); length=rng.uniform(38,62)  # px semi-ish scale
    scale=rng.uniform(14,22)  # along-axis exp scale px
    amp=rng.uniform(800,1600)
    x=(xx-cx)*np.cos(pa)+(yy-cy)*np.sin(pa)
    y=-(xx-cx)*np.sin(pa)+(yy-cy)*np.cos(pa)
    model=amp*np.exp(-np.abs(x)/scale)*(1/np.cosh(y/7.0))**2
    # central bulge
    model+=0.35*amp*np.exp(-(x**2+y**2)/(2*6**2))
    if lane:
        depth=rng.uniform(0.75,0.90)
        model*= (1-depth*np.exp(-y**2/(2*2.5**2))*np.exp(-x**2/(2*(length*0.75)**2)))
    model=gaussian_filter(model,1.4)
    noise=rng.normal(0,55,size=(N,N))
    stamp=model+noise
    code="INJ-%02d"%(i+1)
    truth.append(dict(code=code,lane=bool(lane),pa_deg=float(np.degrees(pa)),depth=float(depth) if lane else 0.0,amp=float(amp)))
    np.savez_compressed("work/muse_dustlane/inject3/%s.npz"%code,s_f158=stamp.astype("f4"))
order=rng.permutation(12)
# blind sheet: shuffled codes relabelled B-01.. in sheet order, mapping kept secret in file not opened until classified
rows=[]
fig,axes=plt.subplots(3,8,figsize=(20,7.5))
for j,sidx in enumerate(order):
    code=truth[sidx]["code"]; z=np.load("work/muse_dustlane/inject3/%s.npz"%code)["s_f158"]
    ax=axes[j//4,(j%4)*2]; ax2=axes[j//4,(j%4)*2+1]
    sg=1.4826*np.median(np.abs(z-np.median(z)))
    ax.imshow(z,origin="lower",cmap="gray_r",vmin=-2*sg,vmax=10*sg,interpolation="nearest"); ax.set_title("B-%02d F158"%(j+1),fontsize=9); ax.set_xticks([]);ax.set_yticks([])
    im=np.arcsinh(np.clip(z,-5*sg,None)/(3*sg))
    ax2.imshow(im,origin="lower",cmap="gray_r",vmin=-0.7,vmax=2.6,interpolation="nearest"); ax2.set_title("B-%02d asinh"%(j+1),fontsize=9); ax2.set_xticks([]);ax2.set_yticks([])
    rows.append(dict(blind="B-%02d"%(j+1),code=code,lane=truth[sidx]["lane"],pa_deg=truth[sidx]["pa_deg"],depth=truth[sidx]["depth"]))
fig.suptitle("muse_dustlane injection blind sheet B-01..B-12")
fig.tight_layout(); fig.savefig("work/muse_dustlane/inject3/blind.png",dpi=100)
pd.DataFrame(rows).to_csv("work/muse_dustlane/inject3/truth_secret.csv",index=False)
print("done")
