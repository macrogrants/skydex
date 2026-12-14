import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapsm13/"
P=pd.read_csv(ROOT+"/work/muse_m13persistence/pairs.csv",dtype=str)
E=pd.read_csv(ROOT+"/data/index/exposures_1055.csv").sort_values("mjd_mid").reset_index(drop=True)
eidx={str(e):i for i,e in enumerate(E.exp)}
def shift_arcsec(ra1,dec1,ra2,dec2):
    return float(np.hypot((ra2-ra1)*np.cos(np.radians(dec1)), dec2-dec1)*3600.0)
rows=[]; xchk=[]
for r in P.itertuples():
    p=eidx[str(r.pred_exp)]
    pr=E.iloc[p]
    pra, pdec = float(pr.ra_ref), float(pr.dec_ref)
    pstart=pd.to_datetime(pr.start); pfilt=str(pr.filt); pexp=float(pr.exptime)
    for lag in range(1,10):
        j=p+lag
        if j>=len(E):
            rows.append(dict(block=r.block,pred_id=r.pred_id,pred_exp=str(r.pred_exp),lag=lag,succ_exp=None,
                filt=None,exptime=np.nan,sep_arcsec=np.nan,dt_s=np.nan,step_gap_max_s=np.nan,
                exp_sequence_ok=False,ok=False))
            continue
        s=E.iloc[j]
        sep=shift_arcsec(pra,pdec,float(s.ra_ref),float(s.dec_ref))
        dt=(pd.to_datetime(s.start)-pstart).total_seconds()
        gaps=[(pd.to_datetime(E.start.iloc[k])-pd.to_datetime(E.start.iloc[k-1])).total_seconds() for k in range(p+1,j+1)]
        filt=str(s.filt); expt=float(s.exptime)
        ok=bool(filt=="F146" and pfilt=="F146" and abs(expt-pexp)<=0.02*pexp and sep>10.0
                and 0<dt<5400 and all(0<g<900 for g in gaps))
        rows.append(dict(block=r.block,pred_id=r.pred_id,pred_exp=str(r.pred_exp),lag=lag,succ_exp=str(s.exp),
            filt=filt,exptime=expt,sep_arcsec=sep,dt_s=dt,step_gap_max_s=float(max(gaps)) if gaps else np.nan,
            exp_sequence_ok=True,ok=ok))
        if lag<=3:
            xchk.append((lag, sep-float(getattr(r,"sep%d_arcsec"%lag)), dt-float(getattr(r,"dt%d_s"%lag)),
                         str(s.exp)==str(getattr(r,"succ%d_exp"%lag))))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit.csv",index=False)
xc=pd.DataFrame(xchk,columns=["lag","sep_diff","dt_diff","exp_match"])
print("cross-check vs PR1419 pairs.csv lags1-3 (computed minus published):")
print(xc.groupby("lag").agg(sep_diff_maxabs=("sep_diff",lambda s: float(np.max(np.abs(s)))),
      dt_diff_maxabs=("dt_diff",lambda s: float(np.max(np.abs(s)))), exp_match=("exp_match","all")).to_string())
pd.set_option("display.width",250)
print(A.to_string())
print("\nok by lag (same filter F146, exptime within 2%, cum sep>10 arcsec, dt<90 min, every step gap<15 min):")
print(A.groupby("lag")["ok"].agg(["sum","count"]).to_string())
print("\nlag4 detail:")
print(A[A.lag==4][["block","pred_id","pred_exp","succ_exp","filt","exptime","sep_arcsec","dt_s","step_gap_max_s","ok"]].to_string())
