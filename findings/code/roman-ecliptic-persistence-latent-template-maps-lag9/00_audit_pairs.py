import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsecliptic/"; EW=ROOT+"/work/muse_eclipticpersistence/"
os.makedirs(W,exist_ok=True)
Q=pd.read_csv(EW+"quads.csv",dtype={"prog":str,"pred_exp":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ2_filt":str,"succ3_filt":str})
E=pd.read_csv(EW+"exposures_full.csv",dtype={"prog":str,"exp":str,"filt":str})
E["start_dt"]=pd.to_datetime(E["start"])
def shift_arcsec(a,b):
    ra1,dec1=np.radians(float(a.ra_ref)),np.radians(float(a.dec_ref))
    ra2,dec2=np.radians(float(b.ra_ref)),np.radians(float(b.dec_ref))
    return float(np.degrees(np.arccos(np.clip(np.sin(dec1)*np.sin(dec2)+np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2),-1,1)))*3600.0)
# consecutive program sequences (time-sorted), per program
seq={}; pos={}
for prog,g in E.sort_values("start_dt").groupby(E["prog"].astype(str)):
    g=g.reset_index(drop=True); seq[str(prog)]=g; pos[str(prog)]={str(e):i for i,e in enumerate(g["exp"].astype(str))}
rows=[]; mism=0; checked=0
for r in Q.itertuples():
    prog=str(r.prog); S=seq[prog]; p=pos[prog].get(str(r.pred_exp))
    if p is None:
        rows.append(dict(sample=r.sample,item_id=r.item_id,prog=prog,filt=r.filt,pred_exp=r.pred_exp,lag=9,succ_exp="",succ_filt="",nonexp=None,pred_filt=r.pred_filt,exptime_pred=float(r.exptime),exptime_succ=np.nan,dt_min=np.nan,cum_shift_arcsec=np.nan,step_gap_max_min=np.nan,same_filter=False,exptime_ok=False,pass_frozen=False,reason="pred not in header index",succ1_exp=r.succ1_exp,succ2_exp=r.succ2_exp,succ3_exp=r.succ3_exp,succ1_filt=r.succ1_filt,succ2_filt=r.succ2_filt,succ3_filt=r.succ3_filt))
        continue
    pred=S.iloc[p]
    # verify PR1417 succ1-3 are exactly pred+1..3 where recorded (sequence check, headers only)
    for lag,qexp in ((1,r.succ1_exp),(2,r.succ2_exp),(3,r.succ3_exp)):
        if qexp is None or (isinstance(qexp,float) and np.isnan(qexp)) or str(qexp) in ("","nan"): continue
        checked+=1
        if p+lag>=len(S) or str(S["exp"].iloc[p+lag])!=str(qexp): mism+=1
    j=p+9
    if j>=len(S):
        rows.append(dict(sample=r.sample,item_id=r.item_id,prog=prog,filt=r.filt,pred_exp=r.pred_exp,lag=9,succ_exp="",succ_filt="",pred_filt=r.pred_filt,exptime_pred=float(r.exptime),exptime_succ=np.nan,dt_min=np.nan,cum_shift_arcsec=np.nan,step_gap_max_min=np.nan,same_filter=False,exptime_ok=False,pass_frozen=False,reason="no lag-9 exposure in sequence",succ1_exp=r.succ1_exp,succ2_exp=r.succ2_exp,succ3_exp=r.succ3_exp,succ1_filt=r.succ1_filt,succ2_filt=r.succ2_filt,succ3_filt=r.succ3_filt))
        continue
    s=S.iloc[j]
    gaps=[(S["start_dt"].iloc[k]-S["start_dt"].iloc[k-1]).total_seconds()/60.0 for k in range(p+1,j+1)]
    dt=(s["start_dt"]-pred["start_dt"]).total_seconds()/60.0
    cs=shift_arcsec(pred,s)
    samef=bool(str(s["filt"])==str(r.pred_filt))
    exok=bool(abs(float(s["exptime"])/float(pred["exptime"])-1.0)<=0.02)
    ok=bool(samef and exok and cs>60.0 and 0<dt<90.0 and all(0<g<15.0 for g in gaps))
    seq_exps=[str(S["exp"].iloc[p+L]) if p+L<len(S) else "" for L in (1,2,3,4,5,6,7,8)]
    seq_filts=[str(S["filt"].iloc[p+L]) if p+L<len(S) else "" for L in (1,2,3,4,5,6,7,8)]
    rows.append(dict(sample=r.sample,item_id=r.item_id,prog=prog,filt=r.filt,pred_exp=r.pred_exp,lag=9,succ_exp=str(s["exp"]),succ_filt=str(s["filt"]),pred_filt=r.pred_filt,exptime_pred=float(pred["exptime"]),exptime_succ=float(s["exptime"]),dt_min=float(dt),cum_shift_arcsec=float(cs),step_gap_max_min=float(max(gaps)),same_filter=samef,exptime_ok=exok,pass_frozen=ok,reason="" if ok else "fail filt/exptime/shift/dt/gap",succ1_exp=seq_exps[0],succ2_exp=seq_exps[1],succ3_exp=seq_exps[2],succ1_filt=seq_filts[0],succ2_filt=seq_filts[1],succ3_filt=seq_filts[2],succ4_exp=seq_exps[3],succ4_filt=seq_filts[3],succ5_exp=seq_exps[4],succ5_filt=seq_filts[4],succ6_exp=seq_exps[5],succ6_filt=seq_filts[5],succ7_exp=seq_exps[6],succ7_filt=seq_filts[6],succ8_exp=seq_exps[7],succ8_filt=seq_filts[7]))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit.csv",index=False)
A.to_csv(W+"succ_seq.csv",index=False)
print("sequence checks succ1-3 vs pred+1..3: checked",checked,"mismatches",mism)
print(A.groupby(["sample","lag"])["pass_frozen"].agg(["sum","count"]).to_string())
print("\nnon-pass rows:")
print(A[~A.pass_frozen].to_string())
print("\npass rows:")
print(A[A.pass_frozen].to_string())
print("\npass ranges per sample:")
if A["pass_frozen"].any():
    print(A[A.pass_frozen].groupby(["sample"])[["dt_min","cum_shift_arcsec","exptime_succ","step_gap_max_min"]].agg(["min","max"]).to_string())
    print("\nunique succ exposures per sample (pass):")
    print(A[A.pass_frozen].groupby(["sample"])["succ_exp"].nunique().to_string())
