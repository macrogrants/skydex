# Adapted 2026-12-14 from code/muse_lag7maps1061/00_audit_pairs.py (method template, lag 7 -> lag 8 audit extension; headers only).
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; OUT=ROOT+"/work/muse_lag8maps1061/"
E=pd.read_csv(ROOT+"/data/index/exposures_1061.csv").sort_values("mjd_mid").reset_index(drop=True)
E["filtl"]=E.filt.astype(str).str.lower()
idx={str(e):i for i,e in enumerate(E.exp)}
Q=pd.read_csv(ROOT+"/work/muse_1061persistence/quads.csv",dtype={"prog":str})
Q=Q[(Q["sample"]=="A")].reset_index(drop=True)
def shift(i,j):
    return float(np.hypot((E.ra_ref[j]-E.ra_ref[i])*np.cos(np.radians(E.dec_ref[i])),(E.dec_ref[j]-E.dec_ref[i]))*3600.0)
def gapmin(i,j):
    return float((E.mjd_mid[j]-E.mjd_mid[i])*1440.0)
rows=[]
for r in Q.itertuples():
    p=idx[str(r.pred_exp)]
    # verify consecutive sequence matches quads.csv
    seq=[str(E.exp[p+k]) for k in range(5)]
    assert seq[1]==str(r.succ1_exp) and seq[2]==str(r.succ2_exp) and seq[3]==str(r.succ3_exp), (r.quad_id,seq)
    for lag in (1,2,3,4,5,6,7,8):
        j=p+lag
        cum=shift(p,j); dt=gapmin(p,j)
        step_gaps=[gapmin(p+k-1,p+k) for k in range(1,lag+1)]
        samef=all(str(E.filtl[p+k])==str(E.filtl[p]) for k in range(1,lag+1))
        eqx=all(abs(float(E.exptime[p+k])-float(E.exptime[p]))<=0.02*float(E.exptime[p]) for k in range(1,lag+1))
        ok=bool(samef and eqx and cum>60 and all(0<g<15 for g in step_gaps))
        rows.append(dict(prog="1061",pair_id=str(r.quad_id),filt=str(E.filtl[p]),lag=int(lag),pred_exp=str(E.exp[p]),succ_exp=str(E.exp[j]),
            succ_filt=str(E.filtl[j]),exptime_pred=float(E.exptime[p]),exptime_succ=float(E.exptime[j]),
            cum_shift_arcsec=cum,dt_from_pred_min=dt,max_step_gap_min=float(max(step_gaps)),ok=ok,
            reason="" if ok else "samef=%s eqx=%s cum=%s gaps=%s"%(samef,eqx,cum>60,step_gaps)))
A=pd.DataFrame(rows); A.to_csv(OUT+"pair_audit.csv",index=False)
pd.set_option("display.width",250)
print(A.to_string())
print("\nSUMMARY by lag (frozen rule: same filter, equal exptime within 2%, cum shift >60 arcsec, every step gap <15 min):")
print(A.groupby("lag")["ok"].agg(["sum","count"]).to_string())
print("\nlag2 dt range %.2f-%.2f min, cum shift %.1f-%.1f arcsec"%(A[A.lag==2].dt_from_pred_min.min(),A[A.lag==2].dt_from_pred_min.max(),A[A.lag==2].cum_shift_arcsec.min(),A[A.lag==2].cum_shift_arcsec.max()))
print("lag3 dt range %.2f-%.2f min, cum shift %.1f-%.1f arcsec"%(A[A.lag==3].dt_from_pred_min.min(),A[A.lag==3].dt_from_pred_min.max(),A[A.lag==3].cum_shift_arcsec.min(),A[A.lag==3].cum_shift_arcsec.max()))
print("lag5 dt range %.2f-%.2f min, cum shift %.1f-%.1f arcsec"%(A[A.lag==5].dt_from_pred_min.min(),A[A.lag==5].dt_from_pred_min.max(),A[A.lag==5].cum_shift_arcsec.min(),A[A.lag==5].cum_shift_arcsec.max()))
print("lag4 dt range %.2f-%.2f min, cum shift %.1f-%.1f arcsec"%(A[A.lag==4].dt_from_pred_min.min(),A[A.lag==4].dt_from_pred_min.max(),A[A.lag==4].cum_shift_arcsec.min(),A[A.lag==4].cum_shift_arcsec.max()))
print(A[A.lag==4][["pair_id","filt","succ_exp","cum_shift_arcsec","dt_from_pred_min","max_step_gap_min","ok"]].to_string(index=False))
print(A[A.lag==5][["pair_id","filt","succ_exp","cum_shift_arcsec","dt_from_pred_min","max_step_gap_min","ok"]].to_string(index=False))
print("lag7 dt range %.2f-%.2f min OKsum=%d cum %.1f-%.1f"%(A[A.lag==7].dt_from_pred_min.min(),A[A.lag==7].dt_from_pred_min.max(),int(A[A.lag==7].ok.sum()),A[A.lag==7].cum_shift_arcsec.min(),A[A.lag==7].cum_shift_arcsec.max()))
print(A[A.lag==7][["pair_id","filt","succ_exp","cum_shift_arcsec","dt_from_pred_min","max_step_gap_min","ok"]].to_string(index=False))
print("lag8 dt range %.2f-%.2f min OKsum=%d cum %.1f-%.1f"%(A[A.lag==8].dt_from_pred_min.min(),A[A.lag==8].dt_from_pred_min.max(),int(A[A.lag==8].ok.sum()),A[A.lag==8].cum_shift_arcsec.min(),A[A.lag==8].cum_shift_arcsec.max()))
print(A[A.lag==8][["pair_id","filt","succ_exp","succ_filt","cum_shift_arcsec","dt_from_pred_min","max_step_gap_min","ok","reason"]].to_string(index=False))
