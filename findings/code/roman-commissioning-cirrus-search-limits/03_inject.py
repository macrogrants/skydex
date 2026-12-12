import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS, background_large, detect, dedup, SPX
from scipy import ndimage
rng=np.random.default_rng(20261212)
# load all cell sb/w
DATA={}
for prog,B in BLOCKS.items():
    for cell in B["cells"]:
        p=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"
        if os.path.exists(p):
            z=np.load(p); DATA[(prog,cell)]=(z["sb"].astype(np.float32),z["w"].astype(np.float32))
def filament(shape,x0,y0,L,sigw,mu_peak,pa):
    peak=10**((31.4-mu_peak)/2.5)
    yy,xx=np.mgrid[0:shape[0],0:shape[1]]
    dx=(xx-x0)*SPX; dy=(yy-y0)*SPX
    u=dx*np.cos(pa)+dy*np.sin(pa); v=-dx*np.sin(pa)+dy*np.cos(pa)
    taper=1.0/(1.0+np.exp((np.abs(u)-L/2.0)/max(sigw,1.0)))
    return (peak*np.exp(-v**2/(2*sigw**2))*taper).astype(np.float32)
def free_pos(w,L,sigw):
    rad_as=max(sigw,L/4.0); size=int(2*np.ceil(rad_as/SPX))+1
    meanw=ndimage.uniform_filter(w,size=size,mode="constant")
    ok=(meanw>=0.8)&(w>=0.5); ok[:110,:]=False; ok[-110:,:]=False; ok[:,:110]=False; ok[:,-110:]=False
    ys,xs=np.where(ok)
    if len(xs)==0: return None
    j=rng.integers(len(xs)); return float(xs[j]),float(ys[j])
def dist_to_segment(x,y,x0,y0,L,pa):
    # centre in spx; segment endpoints +-L/2 arcsec along pa (arcsec->spx)
    ux,uy=np.cos(pa),np.sin(pa); hx=(L/2/SPX)*ux; hy=(L/2/SPX)*uy
    ax,ay=x0-hx,y0-hy; bx,by=x0+hx,y0+hy
    vx,vy=bx-ax,by-ay; wx,wy=x-ax,y-ay; c1=vx*wx+vy*wy; c2=vx*vx+vy*vy
    t=0.0 if c2==0 else max(0.0,min(1.0,c1/c2)); px,py=ax+t*vx,ay+t*vy
    return float(np.hypot(x-px,y-py)*SPX)
rows=[]
for prog,B in BLOCKS.items():
    cells=[c for c in B["cells"] if (prog,c) in DATA]
    for mu in (25,26,27,28,29):
        for sigw in (3.0,8.0,20.0):
            for L in (60.0,120.0,240.0):
                for trial in range(3):
                    done=False
                    for attempt in range(60):
                        cell=str(rng.choice(cells)); sb,w=DATA[(prog,cell)]; pos=free_pos(w,L,sigw)
                        if pos is None: continue
                        x0,y0=pos; pa=float(rng.uniform(0,np.pi))
                        inj=filament(sb.shape,x0,y0,L,sigw,float(mu),pa)
                        bg,resid,_rn=background_large(sb+inj,w)
                        kernels,peaks=detect(resid,w)
                        rec={}
                        for th,lab in ((5,"rec5"),(6,"rec6"),(7,"rec7")):
                            ok=False; best=0.0
                            for p in dedup(peaks,th):
                                d=dist_to_segment(p["x"],p["y"],x0,y0,L,pa)
                                if d<=15.0: ok=True; best=max(best,p["sn"])
                            rec[lab]=bool(ok); rec[lab+"_sn"]=float(best)
                        rows.append(dict(prog=prog,cell=cell,trial=trial,mu_peak=mu,sigw=sigw,L=L,x_sp=x0,y_sp=y0,pa_rad=pa,**rec))
                        done=True; break
                    if not done:
                        rows.append(dict(prog=prog,cell=cell,trial=trial,mu_peak=mu,sigw=sigw,L=L,x_sp=np.nan,y_sp=np.nan,pa_rad=np.nan,rec5=False,rec6=False,rec7=False,rec5_sn=0.0,rec6_sn=0.0,rec7_sn=0.0,status="no_position"))
                print(prog,mu,sigw,L,"rows",len(rows),flush=True)
df=pd.DataFrame(rows); df.to_csv("work/muse_cirrus/results/injections.csv",index=False)
print(df.groupby(["mu_peak"])[["rec5","rec6","rec7"]].mean().round(3).to_string())
print("n trials",len(df),"pooled per config (both fields)",len(df)/45)
