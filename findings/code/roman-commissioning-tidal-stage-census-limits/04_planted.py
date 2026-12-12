"""Planted tests frozen in RULES: (a) synthetic S1/S2/S3 stamps x20 each through C_pix;
(b) rotated-copy disturbance of legacy final-S0 stamps. usage: 04_planted.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
src=open("code/muse_tidalstage/03_classify.py").read().split("S=pd.read_csv")[0]
ns={}; exec(src,ns); pix_features=ns["pix_features"]
HALF=90; PX=0.055
def gauss(stamp,cy,cx,amp,fwhm_px,elong=None,ang=0.0):
    yy,xx=np.mgrid[0:181,0:181]
    if elong is None:
        s=fwhm_px/2.3548; amp_=amp*np.exp(-(((xx-cx)**2+(yy-cy)**2)/(2*s*s)))
    else:
        ca,sa=np.cos(ang),np.sin(ang); u=(xx-cx)*ca+(yy-cy)*sa; v=-(xx-cx)*sa+(yy-cy)*ca
        amp_=amp*np.exp(-(u**2/(2*elong**2)+v**2/(2*(fwhm_px/2.3548)**2)))
    return stamp+amp_
def tail(stamp,cy,cx,amp,scale_px,ang):
    yy,xx=np.mgrid[0:181,0:181]; ca,sa=np.cos(ang),np.sin(ang)
    u=(xx-cx)*ca+(yy-cy)*sa; v=-(xx-cx)*sa+(yy-cy)*ca
    m=(u>0)&(np.hypot(xx-cx,yy-cy)>4)
    add=np.where(m, amp*np.exp(-u/scale_px)*np.exp(-(v**2)/(2*6.0**2)), 0.0)
    return stamp+add
# noise level: median legacy stamp outer sigma
D=pd.read_csv("work/muse_tidalstage/stages.csv",dtype={"prog":str})
sigs=[]
for p in D.stamp.head(200):
    if os.path.exists(p):
        a=np.load(p)["s_f158"]; yy,xx=np.mgrid[0:181,0:181]; r=np.hypot(xx-HALF,yy-HALF)*PX
        o=a[(r>=3)&(r<=4.9)]; o=o[np.isfinite(o)]; sigs.append(1.4826*np.median(np.abs(o-np.median(o))))
sigma=float(np.median(sigs)) if sigs else 1.0
rng=np.random.default_rng(20261213)
rows=[]
for trial in range(20):
    ang=float(rng.uniform(0,np.pi)); dx=int(round(1.2/PX*np.cos(ang)/2)); dy=int(round(1.2/PX*np.sin(ang)/2))
    base=rng.normal(0,sigma,(181,181)).astype("f4")
    amp0=50*sigma
    # S1
    s1=gauss(base.copy(),HALF,HALF,amp0,0.18/PX); s1=gauss(s1,HALF+2*dy,HALF+2*dx,0.6*amp0,0.18/PX)
    _,c=pix_features(s1); rows.append(dict(kind="synthetic_S1",expected="S1",got=c,trial=trial))
    # S2 with bridge
    s2=gauss(base.copy(),HALF,HALF,amp0,0.18/PX); s2=gauss(s2,HALF+2*dy,HALF+2*dx,0.6*amp0,0.18/PX)
    mx,my=HALF+dx,HALF+dy; s2=gauss(s2,my,mx,0.4*0.6*amp0,0.18/PX,elong=0.6/PX,ang=ang)
    _,c=pix_features(s2); rows.append(dict(kind="synthetic_S2",expected="S2",got=c,trial=trial))
    # S3 single + tail 30% approx: tail amp chosen so integrated tail ~43% of core (30% total)
    s3=gauss(base.copy(),HALF,HALF,amp0,0.18/PX); s3=tail(s3,HALF,HALF,0.35*amp0,0.8/PX,ang)
    _,c=pix_features(s3); rows.append(dict(kind="synthetic_S3",expected="S3",got=c,trial=trial))
    # S0 control
    s0=gauss(base.copy(),HALF,HALF,amp0,0.35/PX)
    _,c=pix_features(s0); rows.append(dict(kind="synthetic_S0",expected="S0",got=c,trial=trial))
P=pd.DataFrame(rows); P.to_csv("work/muse_tidalstage/planted_synthetic.csv",index=False)
# (b) rotated copy on legacy final S0
rows2=[]
s0rows=D[(D.final=="S0")&(D.origin=="legacy")]
for r in s0rows.itertuples():
    a=np.load(r.stamp)["s_f158"].astype(float)
    yy,xx=np.mgrid[0:181,0:181]; rr=np.hypot(xx-HALF,yy-HALF)*PX
    bg=np.nanmedian(a[(rr>=3)&(rr<=4.9)]); base=np.where(np.isfinite(a-bg),np.clip(a-bg,0,None),0.0)
    add=np.roll(0.35*base[::-1,::-1],14,axis=1); add[:,:14]=0
    _,c=pix_features(base+add)
    _,c0=pix_features(base)
    rows2.append(dict(ts_code=r.ts_code,before=c0,after=c,left_S0=(c!="S0")))
Q=pd.DataFrame(rows2); Q.to_csv("work/muse_tidalstage/planted_rotated.csv",index=False)
lines=[f"median legacy outer sigma={sigma:.4g} (stamp units)"]
for k,g in P.groupby("kind"):
    lines.append(f"{k}: recovered {int((g.got==g.expected).sum())}/{len(g)} got={g.got.value_counts().to_dict()}")
lines.append(f"rotated-copy on legacy final-S0 (n={len(Q)}): left S0 in {int(Q.left_S0.sum()) if len(Q) else 0}, after={Q.after.value_counts().to_dict() if len(Q) else {}}")
open("work/muse_tidalstage/planted_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
