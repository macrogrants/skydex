import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, background, SPX, SIGMAS
from scipy import ndimage
rng=np.random.default_rng(20261212)
KEYS={}
for prog,B in BLOCKS.items():
    for cell in B["cells"]:
        p=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"
        if os.path.exists(p):
            z=np.load(p); KEYS[(prog,cell)]=(z["sb"].astype(np.float32),z["w"].astype(np.float32))
def smooth_sn(resid,w):
    out={}; edge=np.zeros_like(w,bool); edge[:30,:]=edge[-30:,:]=True; edge[:,:30]=edge[:,-30:]=True
    for sig in SIGMAS:
        sp=sig/SPX; den=ndimage.gaussian_filter(w,sp,mode="constant"); num=ndimage.gaussian_filter(resid*w,sp,mode="constant")
        sm=np.where(den>0.05,num/np.maximum(den,1e-12),0.0); vals=sm[(w>=0.5)&(~edge)]
        med=np.median(vals); ssn=1.4826*np.median(np.abs(vals-med)); out[sig]=sm/ssn if ssn>0 else sm*0
    return out
def model_sb(shape,x0,y0,Re,mu_e,ba,pa):
    mean_e=10**((31.4-mu_e)/2.5); I0=mean_e/0.5284
    yy,xx=np.mgrid[0:shape[0],0:shape[1]]
    dx=(xx-x0)*SPX; dy=(yy-y0)*SPX
    ca,sa=np.cos(pa),np.sin(pa); u=dx*ca+dy*sa; v=-dx*sa+dy*ca
    r=np.sqrt(u**2+(v/ba)**2)
    return (I0*np.exp(-r/Re)).astype(np.float32)
def free_pos(w,Re):
    rad=int(np.ceil(Re/SPX)); size=2*rad+1
    meanw=ndimage.uniform_filter(w,size=size,mode="constant")
    ok=(meanw>=0.8)&(w>=0.5)
    ok[:55,:]=False; ok[-55:,:]=False; ok[:,:55]=False; ok[:,-55:]=False
    ys,xs=np.where(ok)
    if len(xs)==0: return None
    j=rng.integers(len(xs)); return float(xs[j]),float(ys[j])
RES=[]; t0=time.time()
for prog,B in BLOCKS.items():
    cells=[c for c in B["cells"] if (prog,c) in KEYS]
    for Re in (2,4,8,16):
        for mu in (24,25,26,27,28):
            for trial in range(5):
                done=False
                for attempt in range(20):
                    cell=cells[rng.integers(len(cells))]; sb,w=KEYS[(prog,cell)]
                    pos=free_pos(w,Re)
                    if pos is None: continue
                    x0,y0=pos; ba=0.7; pa=float(rng.uniform(0,np.pi))
                    inj=sb+model_sb(sb.shape,x0,y0,Re,mu,ba,pa)
                    bg,resid,_=background(inj,w); sns=smooth_sn(resid,w)
                    tol=max(3.0,0.5*Re); rad=int(np.ceil(tol/SPX)); xi,yi=int(round(x0)),int(round(y0))
                    yy,xx=np.mgrid[max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1]
                    disk=((xx-x0)**2+(yy-y0)**2)<=(tol/SPX)**2
                    diskmax=0.0
                    for sig in SIGMAS:
                        sub=sns[sig][max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1]
                        if sub.shape==disk.shape and disk.any(): diskmax=max(diskmax,float(sub[disk].max()))
                    sn_at=max(float(sns[sig][yi,xi]) for sig in SIGMAS)
                    RES.append(dict(prog=prog,cell=cell,Re=Re,mu_e=mu,trial=trial,x=x0,y=y0,pa=pa,max_sn_nearpeak=diskmax,sn_at_input=sn_at,rec5=bool(diskmax>=5),rec6=bool(diskmax>=6),rec7=bool(diskmax>=7)))
                    done=True; break
                if not done:
                    RES.append(dict(prog=prog,cell="",Re=Re,mu_e=mu,trial=trial,x=np.nan,y=np.nan,pa=np.nan,max_sn_nearpeak=0.0,sn_at_input=np.nan,rec5=False,rec6=False,rec7=False))
            print(prog,Re,mu,"done elapsed",round(time.time()-t0,1),flush=True)
df=pd.DataFrame(RES); df.to_csv("work/muse_smoothdwarfs/results/injections.csv",index=False)
print(df.groupby(["Re","mu_e"])[["rec5","rec6","rec7"]].mean().round(2).to_string())
