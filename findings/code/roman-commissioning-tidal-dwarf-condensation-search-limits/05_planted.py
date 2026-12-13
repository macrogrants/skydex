import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
PX=0.055; H=200; rng=np.random.default_rng(20261212)
PA=pd.read_csv("work/muse_tidaldwarfs/parents.csv")
def box3(a):
    p=np.pad(a,1,mode="edge"); out=np.zeros_like(a)
    for dy in range(3):
        for dx in range(3): out+=p[dy:dy+a.shape[0],dx:dx+a.shape[1]]
    return out/9.0
jobs=[]
for pid in PA.parent_id:
    for k in range(20):
        u=float(rng.uniform(2.5,10.0)*rng.choice([-1,1])); v=float(rng.uniform(-1.5,1.5))
        for mag in (22.0,23.0,24.0): jobs.append((pid,u,v,mag))
jobs=jobs[:600]
rows=[]
for pid,u,v,mag in jobs:
    par=PA[PA.parent_id==pid].iloc[0]
    z=np.load("work/muse_tidaldwarfs/stamps401/%s.npz"%pid); st=z["s_f158"].astype(float)
    yy,xx=np.mgrid[0:st.shape[0],0:st.shape[1]]; rad=np.hypot((xx-H)*PX,(yy-H)*PX)
    outer=st[(rad>=8)&(rad<=11)]; outer=outer[np.isfinite(outer)]; bg=float(np.median(outer))
    sig=float(1.4826*np.median(np.abs(outer-np.median(outer))))
    E=u*par.axis_E+v*(-par.axis_N); N=u*par.axis_N+v*par.axis_E
    cx=H-E/PX; cy=H+N/PX
    flux=10**((31.4-mag)/2.5)
    gauss=flux/(2*np.pi*(0.25/PX)**2)*np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*(0.25/PX)**2))
    I=np.where(np.isfinite(st-bg),st-bg,0.0)+gauss
    Ism=box3(I); m=np.hypot(xx-cx,yy-cy)*PX<=0.30
    pk=float(Ism[m].max()); peak_snr=pk/(sig/3.0) if sig>0 else np.nan
    mm=np.hypot(xx-cx,yy-cy)*PX<=0.60; ann=(np.hypot(xx-cx,yy-cy)*PX>=1.5)&(np.hypot(xx-cx,yy-cy)*PX<=2.5)
    b=float(np.median(I[ann])); f06=float(I[mm].sum()-b*mm.sum())
    sums=[]
    for gy in range(int(cy-40),int(cy+41),11):
        for gx in range(int(cx-40),int(cx+41),11):
            if np.hypot(gx-cx,gy-cy)*PX<1.0 or np.hypot(gx-H,gy-H)*PX<2.0: continue
            mm2=np.hypot(xx-gx,yy-gy)*PX<=0.60; sums.append(float(I[mm2].sum()-b*mm2.sum()))
    s06=float(1.4826*np.median(np.abs(np.array(sums)-np.median(sums)))) if len(sums)>=10 else np.nan
    ap_snr=f06/s06 if s06 and s06>0 else np.nan
    rows.append(dict(parent_id=pid,u=u,v=v,mag_inj=mag,peak_snr=float(peak_snr),ap06_snr=float(ap_snr),detected=bool(peak_snr>=8 and ap_snr>=8)))
D=pd.DataFrame(rows); D.to_csv("work/muse_tidaldwarfs/planted.csv",index=False)
lines=["planted n=%d (cap 600 seeded order)"%len(D)]
for mag,sub in D.groupby("mag_inj"):
    lines.append("mag %.1f n=%d detected %d = %.3f median peakSNR %.1f median ap06SNR %.1f"%(mag,len(sub),int(sub.detected.sum()),float(sub.detected.mean()),float(sub.peak_snr.median()),float(sub.ap06_snr.median())))
open("work/muse_tidaldwarfs/planted_summary.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
