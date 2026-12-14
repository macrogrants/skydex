import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"
os.makedirs(W,exist_ok=True)
Q=pd.read_csv(EW+"quads.csv",dtype={"prog":str,"pred_exp":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ2_filt":str,"succ3_filt":str})
E=pd.read_csv(EW+"exposures_full.csv",dtype={"prog":str,"exp":str,"filt":str})
E["start_dt"]=pd.to_datetime(E["start"])
em={(str(r.prog),str(r.exp)):r for r in E.itertuples()}
def shift_arcsec(a,b):
    ra1,dec1=np.radians(float(a.ra_ref)),np.radians(float(a.dec_ref))
    ra2,dec2=np.radians(float(b.ra_ref)),np.radians(float(b.dec_ref))
    return float(np.degrees(np.arccos(np.clip(np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2),-1,1)))*3600.0)
rows=[]
for r in Q.itertuples():
    pred=em.get((str(r.prog),str(r.pred_exp)))
    for lag,sexp,sfilt in ((2,r.succ2_exp,r.succ2_filt),(3,r.succ3_exp,r.succ3_filt)):
        if sexp is None or (isinstance(sexp,float) and np.isnan(sexp)) or str(sexp)=="" or str(sexp)=="nan":
            rows.append(dict(sample=r.sample,item_id=r.item_id,prog=r.prog,filt=r.filt,pred_exp=r.pred_exp,lag=lag,succ_exp="",succ_filt="",
                             pred_filt=r.pred_filt,exptime_pred=float(r.exptime),exptime_succ=np.nan,dt_min=np.nan,cum_shift_arcsec=np.nan,
                             same_filter=False,exptime_ok=False,pass_frozen=False,reason="no successor"))
            continue
        se=str(sexp); sf=str(sfilt)
        s=em.get((str(r.prog),se))
        if pred is None or s is None:
            rows.append(dict(sample=r.sample,item_id=r.item_id,prog=r.prog,filt=r.filt,pred_exp=r.pred_exp,lag=lag,succ_exp=se,succ_filt=sf,
                             pred_filt=r.pred_filt,exptime_pred=float(r.exptime),exptime_succ=np.nan,dt_min=np.nan,cum_shift_arcsec=np.nan,
                             same_filter=bool(sf==str(r.pred_filt)),exptime_ok=False,pass_frozen=False,reason="exposure not in header index"))
            continue
        dt=(s.start_dt-pred.start_dt).total_seconds()/60.0
        cs=shift_arcsec(pred,s)
        samef=bool(sf==str(r.pred_filt)==str(s.filt))
        exok=bool(abs(float(s.exptime)/float(pred.exptime)-1.0)<=0.02 and abs(float(s.exptime)-float(r.exptime))<=0.02*float(r.exptime))
        ok=bool(samef and exok and cs>60.0 and dt>0)
        rows.append(dict(sample=r.sample,item_id=r.item_id,prog=r.prog,filt=r.filt,pred_exp=r.pred_exp,lag=lag,succ_exp=se,succ_filt=sf,
                         pred_filt=r.pred_filt,exptime_pred=float(pred.exptime),exptime_succ=float(s.exptime),dt_min=float(dt),cum_shift_arcsec=float(cs),
                         same_filter=samef,exptime_ok=exok,pass_frozen=ok,reason="" if ok else "fail filt/exptime/shift/dt"))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit.csv",index=False)
print(A.groupby(["sample","lag"])["pass_frozen"].agg(["sum","count"]).to_string())
print("\nnon-pass rows:")
print(A[~A.pass_frozen].to_string())
print("\npass ranges per (sample,lag):")
print(A[A.pass_frozen].groupby(["sample","lag"])[["dt_min","cum_shift_arcsec","exptime_succ"]].agg(["min","max"]).to_string())
print("\nunique succ exposures per (sample,lag):")
print(A.groupby(["sample","lag"])["succ_exp"].nunique().to_string())
