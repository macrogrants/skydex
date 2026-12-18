import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""Pair audit for program 1043 lag-7 tile-step successors: exposure times,
filters, exposure times and catalogue astrometric displacements only.
No successor pixel flux (no L2 stamp) is read in this script."""
import sys, time, math, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
ROOT="the project root"; PW=ROOT+"/work/muse_1043persistence/"; W=ROOT+"/work/muse_lag7maps1043/"
os.makedirs(W,exist_ok=True)
CACHE=ROOT+"/work/muse_1043deepvar/cache/catcompact/"
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return float(os.getloadavg()[0])
def gate():
    L=load1()
    if L>=48.0: print("ABORT load>=48",L,flush=True); sys.exit(3)
    while L>=40.0:
        print("GATE WAIT",L,flush=True); time.sleep(15); L=load1()
I=pd.read_csv(PW+"inventory.csv",dtype={"exp":str,"filt":str,"start":str}).sort_values("start").reset_index(drop=True)
I["main"]=(np.hypot((I.med_ra-294.35)*np.cos(np.radians(46.45)),I.med_dec-46.45)<0.35)
M=I[I.main].reset_index(drop=True)
print("main exposures",len(M),"of",len(I),flush=True)
pos={str(e):i for i,e in enumerate(M.exp)}
P=pd.read_csv(PW+"pairs.csv",dtype=str)
_cache={}
def loadxy(exp,filt,det):
    k=(str(exp),str(filt),int(det))
    if k in _cache: return _cache[k]
    f="%s%s_%s.parquet"%(CACHE,str(exp),str(filt))
    t=pq.read_table(f,columns=["ra_psf","dec_psf","x_psf","y_psf","det"])
    m=t.column("det").to_numpy()==det
    ra=t.column("ra_psf").to_numpy()[m]; dec=t.column("dec_psf").to_numpy()[m]
    x=t.column("x_psf").to_numpy()[m]; y=t.column("y_psf").to_numpy()[m]
    ok=np.isfinite(ra)&np.isfinite(dec)&np.isfinite(x)&np.isfinite(y)
    out=(ra[ok],dec[ok],x[ok],y[ok]); _cache[k]=out; return out
COSD=math.cos(math.radians(46.45))
def det_disp(exp_a,filt_a,exp_b,filt_b,det):
    ra0,dec0,x0,y0=loadxy(exp_a,filt_a,det); ra1,dec1,x1,y1=loadxy(exp_b,filt_b,det)
    if len(ra0)==0 or len(ra1)==0: return np.nan,np.nan,0
    tr=cKDTree(np.c_[ra1*COSD,dec1]); d,j=tr.query(np.c_[ra0*COSD,dec0],distance_upper_bound=0.5/3600.0)
    hit=np.isfinite(d)
    if hit.sum()<20: return np.nan,np.nan,int(hit.sum())
    dx=x1[j[hit]]-x0[hit]; dy=y1[j[hit]]-y0[hit]
    return float(np.median(dx)),float(np.median(dy)),int(hit.sum())
rows=[]
for r in P.itertuples():
    dets=[int(x) for x in str(r.dets).strip('"').split(",") if x.strip()]
    i0=pos[str(r.succ1_exp)]; filt=str(r.succ1_filt)
    # successor repeats are consecutive rows in the F062/F158-only main inventory;
    # lag 7 is the 7th consecutive row (lag>=5 filters recorded, not asserted)
    seq=[i0,i0+1,i0+2,i0+3,i0+4,i0+5,i0+6]
    assert seq[-1]<len(M), (r.pair_id,seq)
    assert all(str(M.filt.iloc[s])==filt for s in seq[:4]), (r.pair_id,[str(M.exp.iloc[s]) for s in seq],[str(M.filt.iloc[s]) for s in seq])
    succ={k:str(M.exp.iloc[seq[k-1]]) for k in range(1,8)}
    succf={k:str(M.filt.iloc[seq[k-1]]) for k in range(1,8)}
    assert succ[1]==str(r.succ1_exp)
    if str(r.samp)=="A":
        assert succ[2]==str(r.succ2_exp), (r.pair_id,succ[2],r.succ2_exp)
    pred_i=pos[str(r.pred_exp)]
    t_pred=pd.to_datetime(M.start.iloc[pred_i]); t1=pd.to_datetime(M.start.iloc[seq[0]])
    for lag in (7,):
        gate()
        si=seq[lag-1]; srow=M.iloc[si]; prow=M.iloc[pred_i]
        sfilt=succf[lag]
        dt_succ=(pd.to_datetime(srow.start)-pd.to_datetime(M.start.iloc[seq[lag-2]])).total_seconds()/60.0
        disps=[]; stepdisps=[]
        for det in dets:
            dx,dy,nm=det_disp(str(r.pred_exp),str(r.pred_filt),succ[lag],sfilt,det)
            if np.isfinite(dx): disps.append((det,dx,dy,float(np.hypot(dx,dy)),nm))
            sx,sy,_=det_disp(succ[1],filt,succ[lag],sfilt,det)
            if np.isfinite(sx): stepdisps.append(float(np.hypot(sx,sy)))
        dvals=np.array([d[3] for d in disps]) if disps else np.array([])
        stepmed=float(np.median(stepdisps)) if stepdisps else np.nan
        cacheok=bool(os.path.exists("%s%s_%s.parquet"%(CACHE,succ[lag],sfilt)))
        expeq=bool(float(srow.exptime_meta)==float(prow.exptime_meta))
        dispok=bool(len(dvals) and float(dvals.min())>=20.0)
        passok=bool(expeq and dispok and np.isfinite(stepmed) and stepmed<=2.0 and cacheok)
        rows.append(dict(samp=str(r.samp),pair_id=str(r.pair_id),epoch_block=str(r.epoch_block),
            pred_exp=str(r.pred_exp),pred_filt=str(r.pred_filt),succ1_exp=succ[1],succ_filt=sfilt,
            succ1_filt=filt,
            lag=lag,succ_exp=succ[lag],succ2_exp=succ[2],succ3_exp=succ[3],succ4_exp=succ[4],succ5_exp=succ[5],succ6_exp=succ[6],
            succ2_filt=succf[2],succ3_filt=succf[3],succ4_filt=succf[4],succ5_filt=succf[5],succ6_filt=succf[6],succ7_filt=succf[7],
            succ_start=str(srow.start),
            exptime_pred=float(prow.exptime_meta),exptime_succ=float(srow.exptime_meta),exptime_equal=expeq,
            dt_from_pred_min=float((pd.to_datetime(srow.start)-t_pred).total_seconds()/60.0),
            dt_from_succ1_min=float((pd.to_datetime(srow.start)-t1).total_seconds()/60.0),
            dt_step_min=float(dt_succ),
            n_det_sampled=len(dets),det_disp_min_px=float(dvals.min()) if len(dvals) else np.nan,
            det_disp_median_px=float(np.median(dvals)) if len(dvals) else np.nan,
            det_disp_max_px=float(dvals.max()) if len(dvals) else np.nan,
            step_disp_median_px=stepmed,
            step_disp_max_px=float(max(stepdisps)) if stepdisps else np.nan,
            compact_cache_exists=cacheok,pass_audit=passok))
        print(rows[-1],flush=True)
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit.csv",index=False)
pd.set_option("display.width",250)
print(A[["samp","pair_id","lag","succ_exp","dt_from_pred_min","dt_step_min","det_disp_min_px","det_disp_median_px","step_disp_median_px","compact_cache_exists"]].to_string())
print("\nper-detector detail saved in pair_audit.csv (summary cols); all lags ok if det_disp_min>=20 and step small")
