import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calio
ROOT="the project root"; W=ROOT+"/work/muse_lmccrosstalk/"
yy,xx=np.mgrid[-18:19,-18:19]; rr=np.hypot(xx,yy)
APIDX=np.where((rr<=1.818).ravel())[0]; ANNIDX=np.where(((rr>=10)&(rr<=16)).ravel())[0]; NAP=int((rr<=1.818).sum())
def apflux(img,x,y):
    v=img[y-18:y+19,x-18:x+19].ravel().astype(float)
    skyv=v[ANNIDX]; skyv=skyv[np.isfinite(skyv)]
    sky=float(np.median(skyv))
    return float(v[APIDX].sum()-sky*NAP)
EX=pd.read_csv(W+"exposures.csv",dtype={"prog":str,"exp":str,"filt":str}); AG=pd.read_csv(W+"aggressors.csv",dtype={"prog":str,"exp":str,"filt":str})
e=EX.iloc[0]; prog=str(e.prog); exp=str(e.exp); filt=str(e.filt)
sub=AG[(AG.prog==prog)&(AG.exp==exp)].sort_values("kron",ascending=False)
a=sub.iloc[0]; adet=int(a.det); ax=int(round(float(a.x))); ay=int(round(float(a.y)))
print("aggressor",prog,exp,filt,"det",adet,"x,y",ax,ay,"kron",float(a.kron),flush=True)
def read_det(det):
    key=f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
    arr,meta=calio.read_cal(key,names=("data",),nchunk=4)
    return arr["data"].astype(np.float64)*meta["njy_per_pix"]
aimg=read_det(adet)
fagg=apflux(aimg,ax,ay)
stamp_box=aimg[ay-10:ay+11,ax-10:ax+11].copy()
skyv=aimg[ay-18:ay+19,ax-18:ax+19].ravel()[ANNIDX]; stamp=stamp_box-float(np.median(skyv[np.isfinite(skyv)]))
print("fagg_L2",fagg,flush=True)
rng=np.random.default_rng(20261214)
victims=[d for d in (adet+1,adet+5,adet+11) if 1<=d<=18] or [1]
if adet in victims: victims.remove(adet)
rows=[]
for vdet in victims:
    vimg0=read_det(vdet)
    tree=cKDTree(np.load(f"{W}catxy/{prog}_{exp}_{filt}_wfi{vdet:02d}.npy"))
    centres=[]
    tries=0
    while len(centres)<4 and tries<5000:
        tries+=1
        px=int(rng.integers(80,4000)); py=int(rng.integers(80,4000))
        d,_=tree.query([px,py])
        if d<=15: continue
        if any((px-cx)**2+(py-cy)**2<80**2 for cx,cy in centres): continue
        if not (20<=px+37<=4067 and 20<=px-29<=4067 and 20<=py-29<=4067 and 20<=py+41<=4067): continue
        centres.append((px,py))
    for coeff in (5e-5,2e-4,1e-3):
        for (px,py) in centres:
            img=vimg0.copy()
            img[py-10:py+11,px-10:px+11]+=stamp*coeff
            fc=apflux(img,px,py); f1=apflux(img,px+37,py-29); f2=apflux(img,px-29,py+41)
            fcorr=fc-0.5*(f1+f2); rec=fcorr/fagg if fagg>0 else np.nan
            rows.append(dict(victim_det=int(vdet),planted_c=coeff,px=px,py=py,f_centre=float(fc),f_shift1=float(f1),f_shift2=float(f2),f_corr=float(fcorr),fagg=float(fagg),recovered_c=float(rec),ratio=float(rec/coeff)))
            print("plant vdet",vdet,"c",coeff,"at",px,py,"ratio",round(float(rec/coeff),3),flush=True)
R=pd.DataFrame(rows); R.to_csv(W+"planted.csv",index=False)
lines=[f"Planted injection recovery (aggressor {exp} {filt} wfi{adet:02d} at {ax},{ay}; fagg_L2={fagg:.3g} nJy; plants n={len(R)})"]
for c,g in R.groupby("planted_c"):
    lines.append(f"  c={c:g}: n={len(g)} median ratio={g.ratio.median():.3f} min={g.ratio.min():.3f} max={g.ratio.max():.3f} median recovered_c={g.recovered_c.median():.3g}")
open(W+"planted.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines),flush=True)
print("DONE planted",flush=True)
