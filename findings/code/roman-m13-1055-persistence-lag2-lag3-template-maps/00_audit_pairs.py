import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag2mapsm13/"
P=pd.read_csv(ROOT+"/work/muse_m13persistence/pairs.csv",dtype=str)
E=pd.read_csv(ROOT+"/data/index/exposures_1055.csv").sort_values("mjd_mid").reset_index(drop=True)
eidx={str(e):i for i,e in enumerate(E.exp)}
rows=[]
for r in P.itertuples():
    p=eidx[str(r.pred_exp)]
    for lag in (1,2,3):
        se=getattr(r,"succ%d_exp"%lag); sep=float(getattr(r,"sep%d_arcsec"%lag)); dt=float(getattr(r,"dt%d_s"%lag))
        ok_exp = str(E.exp[p+lag])==str(se)
        filt=str(E.filt[p+lag]); expt=float(E.exptime[p+lag]); step_ok = (p+lag)-p==lag
        rows.append(dict(block=r.block,pred_id=r.pred_id,pred_exp=str(r.pred_exp),lag=lag,succ_exp=str(se),
            filt=filt,exptime=expt,sep_arcsec=sep,dt_s=dt,exp_sequence_ok=bool(ok_exp and step_ok),
            ok=bool(ok_exp and filt=="F146" and abs(expt-float(r.exptime))<=0.02*float(r.exptime) and sep>10.0)))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit.csv",index=False)
print(A.to_string())
print(A.groupby("lag")["ok"].agg(["sum","count"]).to_string())
