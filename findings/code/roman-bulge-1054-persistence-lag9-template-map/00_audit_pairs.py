import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag9mapsbulge/"; os.makedirs(W,exist_ok=True)
S=pd.read_csv(ROOT+"/work/muse_bulgepersistence/seqs.csv",dtype={"pred_exp":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ4_exp":str})
E=pd.read_csv(ROOT+"/data/index/exposures_1054.csv",dtype={"exp":str}).sort_values("mjd_mid").reset_index(drop=True)
em={r.exp:r for r in E.itertuples()}
eidx={e:i for i,e in enumerate(E.exp)}
def shift(a,b):
    if not isinstance(a,str) or not isinstance(b,str) or a not in em or b not in em: return np.nan
    ra1,dec1=em[a].ra_ref,em[a].dec_ref; ra2,dec2=em[b].ra_ref,em[b].dec_ref
    return float(np.hypot((ra2-ra1)*np.cos(np.deg2rad(dec1)),dec2-dec1)*3600)
rows=[]
for r in S[S["sample"]=="A"].itertuples():
    p=em[r.pred_exp]; i=eidx[r.pred_exp]
    for k,col in ((1,"succ1_exp"),(2,"succ2_exp"),(3,"succ3_exp"),(4,"succ4_exp")):
        assert str(E.exp[i+k])==str(getattr(r,col)), (r.quad_id,k,E.exp[i+k],getattr(r,col))
    se=str(E.exp[i+9]) if i+9 < len(E) else ""
    s=em.get(se) if se else None
    s7=em.get(str(E.exp[i+8])) if i+8 < len(E) else None
    dt=(s.mjd_mid-p.mjd_mid)*1440.0 if s is not None else np.nan
    gap89=((s.mjd_mid-s7.mjd_mid)*1440.0 if (s is not None and s7 is not None) else np.nan)
    ok=bool(s is not None and str(s.filt).lower()==str(r.filt).lower() and abs(s.exptime-p.exptime)<=0.02*p.exptime and dt<17 and gap89<5 and shift(r.pred_exp,se)>60)
    rows.append(dict(quad_id=r.quad_id,filt=r.filt,lag=9,pred_exp=r.pred_exp,succ4_exp=str(r.succ4_exp),succ_exp=se,
        succ_filt=(str(s.filt).lower() if s is not None else ""),succ5_exp=(str(E.exp[i+5]) if i+5 < len(E) else ""),succ6_exp=(str(E.exp[i+6]) if i+6 < len(E) else ""),succ7_exp=(str(E.exp[i+7]) if i+7 < len(E) else ""),succ8_exp=(str(E.exp[i+8]) if i+8 < len(E) else ""),exptime_pred=p.exptime,
        exptime_succ=(s.exptime if s is not None else np.nan),dt_min=dt,gap_succ8_to_succ9_min=gap89,
        cum_shift_as=shift(r.pred_exp,se),pass_audit=ok))
D=pd.DataFrame(rows); D.to_csv(W+"pair_audit.csv",index=False)
print(D.to_string(index=False))
print("pass by lag:",D.groupby("lag")["pass_audit"].sum().to_dict(),"of",len(D),"per lag")
