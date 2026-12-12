import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from scipy.spatial import cKDTree
ROOT="the project root"; W=ROOT+"/work/muse_persistence/"
def measure(data,x,y,njy,tree):
    ix,iy=int(round(x)),int(round(y))
    ys,xs=np.mgrid[iy-16:iy+17,ix-16:ix+17]; rr=np.hypot(xs-ix,ys-iy); ann=(rr>=10)&(rr<16)
    excl=np.zeros(ann.shape,bool)
    for j in tree.query_ball_point([x,y],19.0):
        cx,cy=tree.data[j]; excl|=np.hypot(xs-cx,ys-cy)<3.0
    vals=data[iy-16:iy+17,ix-16:ix+17][ann&~excl].astype(float); vals=vals[np.isfinite(vals)]
    med=np.median(vals)
    for _ in range(2):
        mad=np.median(np.abs(vals-med)); vals=vals[np.abs(vals-med)<3*max(1.4826*mad,1e-9)]; med=np.median(vals)
    sig=1.4826*np.median(np.abs(vals-med)); sky=float(med)
    m=np.hypot(xs-x,ys-y)<=1.818
    s=np.nansum(data[iy-16:iy+17,ix-16:ix+17][m]-sky); npix=int(m.sum())
    return float(s*njy), float(sig*np.sqrt(npix+npix*npix/max(len(vals),1))*njy)
# one image not in main sample first key reuse: 1084 f184 wfi02 _0004 (timing test image, no targets read from it before)
key="roman/public/1084/L2/r0108402001001001001_0004_wfi02_f184_cal.asdf"
arr,meta=read_cal(key,names=("data",),nchunk=3); data=arr["data"].astype(float); njy=float(meta["njy_per_pix"])
t=pd.read_parquet(ROOT+"/work/transients/cat/1084/r0108402001001001001_0004_f184.parquet",columns=["det","x_psf","y_psf"])
t=t[(t.det==2)&np.isfinite(t.x_psf)&np.isfinite(t.y_psf)]; cxy=np.c_[t.x_psf,t.y_psf]; tree=cKDTree(cxy)
dd,_=tree.query(cxy,k=2); cand=cxy[(dd[:,1]>30)&(cxy[:,0]>100)&(cxy[:,0]<3988)&(cxy[:,1]>100)&(cxy[:,1]<3988)]
rows=[]; rng=np.random.default_rng(11)
for trial in range(12):
    cx,cy=cand[rng.integers(len(cand))]; ix,iy=int(round(cx)),int(round(cy))
    raw=data[iy-10:iy+11,ix-10:ix+11].copy(); sky0=np.nanmedian(raw); stamp=np.where(np.isfinite(raw),raw-sky0,0.0)
    yy,xx=np.mgrid[iy-10:iy+11,ix-10:ix+11]; m=np.hypot(xx-cx,yy-cy)<=1.818; base=float(np.sum(stamp[m])*njy)
    if not np.isfinite(base) or base<=0: continue
    for attempt in range(200):
        px,py=rng.uniform(60,4028,2)
        if tree.query([px,py],k=1)[0]>=30: break
    scale=float(rng.uniform(0.1,1.5)); inj=data.copy(); jx,jy=int(round(px)),int(round(py))
    inj[jy-10:jy+11,jx-10:jx+11]+=stamp*scale
    f,e=measure(inj,float(px),float(py),njy,tree)
    rows.append(dict(trial=trial,x=float(px),y=float(py),scale=scale,expected_nJy=base*scale,measured_nJy=f,err_nJy=e,ratio=f/(base*scale)))
R=pd.DataFrame(rows); R.to_csv(W+"planted_proof2.csv",index=False)
print(R.to_string()); print("median ratio %.3f 16-84 %.3f %.3f n=%d pull median %.2f"%(R.ratio.median(),*np.percentile(R.ratio,[16,84]),len(R),np.median((R.measured_nJy-R.expected_nJy)/R.err_nJy)))
