import os, time
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); LC=os.path.join(ROOT,"work/lmc/lc"); OUT=os.path.join(ROOT,"work/muse_lmcmira")
BAD=(1<<1)|(1<<12)
def mag(f):
    with np.errstate(all="ignore"): return 31.4-2.5*np.log10(f)
def stats(det,date):
    ref=pd.read_parquet(os.path.join(LC,"%s_d%d_ref.parquet"%(det,date)))
    psf=np.load(os.path.join(LC,"%s_d%d_psf.npy"%(det,date)),mmap_mode="r"); ap=np.load(os.path.join(LC,"%s_d%d_ap02.npy"%(det,date)),mmap_mode="r")
    pf=np.load(os.path.join(LC,"%s_d%d_pflag.npy"%(det,date)),mmap_mode="r"); fl=np.load(os.path.join(LC,"%s_d%d_iflag.npy"%(det,date)),mmap_mode="r")
    n=len(ref); med=np.full(n,np.nan); medap=np.full(n,np.nan); nval=np.zeros(n,np.int32); sat=np.full(n,np.nan)
    for s0 in range(0,n,20000):
        sl=slice(s0,min(n,s0+20000)); F=np.array(psf[sl],dtype="f8"); A=np.array(ap[sl],dtype="f8"); P=np.array(pf[sl]); I=np.array(fl[sl])
        bad=(~np.isfinite(F))|(F<=0)|((P&BAD)!=0)|((I&1)!=0); sat[sl]=(((I>>1)&1)!=0).mean(axis=1)
        Fm=np.where(bad,np.nan,F); Am=np.where(bad|(~np.isfinite(A))|(A<=0),np.nan,A)
        with np.errstate(all="ignore"): med[sl]=np.nanmedian(Fm,axis=1); medap[sl]=np.nanmedian(Am,axis=1)
        nval[sl]=np.isfinite(Fm).sum(axis=1); del F,A,P,I,Fm,Am
    return pd.DataFrame(dict(det=det,sid=ref.sid.values,ra=ref.ra.values,dec=ref.dec.values,x=ref.x_psf.values,y=ref.y_psf.values,nn=ref.nn_distance.values,sharp=ref.sharpness.values,ext=ref.is_extended.values,mag=mag(med).astype("f4"),magap=mag(medap).astype("f4"),nval=nval,sat=sat.astype("f4")))
for date in [0,1]:
    od=os.path.join(OUT,"epochs_d%d"%date); os.makedirs(od,exist_ok=True)
    for i in range(1,19):
        det="wfi%02d"%i; pf=os.path.join(od,det+".parquet")
        if os.path.exists(pf): print(det,date,"exists",flush=True); continue
        t0=time.time(); df=stats(det,date); df.to_parquet(pf); print(det,date,len(df),"%.1fs"%(time.time()-t0),flush=True)
print("DONE02c")
