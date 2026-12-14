import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag4mapskep/"
os.makedirs(W,exist_ok=True)
# Header/keys-only geometry audit. No successor pixel stamp is read here.
E=pd.read_csv(ROOT+"/work/transients/followup/CT1_third_roman_visits.csv")
E=E[E.prog.astype(str)=="1087"].sort_values("mjd_mid").reset_index(drop=True)
idx={str(e):i for i,e in enumerate(E.exp.astype(str))}
dtprev=pd.to_datetime(E.start).diff().dt.total_seconds()/60.0
def shift_arcsec(a,b):
    return float(np.hypot((E.ra_ref[b]-E.ra_ref[a])*np.cos(np.radians(E.dec_ref[a])),E.dec_ref[b]-E.dec_ref[a])*3600.0)
Q=pd.read_csv(ROOT+"/work/muse_keppersistence/quads.csv",dtype={"prog":str})
ql=list(Q.itertuples())
keys=set()
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1087/L2/"): keys.add(line.split("\t")[0])
rows=[]
for qi,q in enumerate(ql):
    i=idx[str(q.pred_exp)]
    dets=[int(x) for x in str(q.dets).split(",")]
    if i+4>=len(E):
        rows.append(dict(quad_id=q.quad_id,pred_exp=str(q.pred_exp),succ4_exp="",E_index=i,pass_lag4=False,note="no i+4"))
        continue
    succ4=str(E.exp[i+4]); filt4=str(E.filt[i+4]); expt4=float(E.exptime[i+4]); expt0=float(E.exptime[i])
    steps=[float(dtprev[i+k]) for k in (1,2,3,4)]
    cumshift=shift_arcsec(i,i+4); stepshift4=shift_arcsec(i+3,i+4)
    block_present=sum(1 for d in dets if f"roman/public/1087/L2/{succ4}_wfi{d:02d}_{filt4}_cal.asdf" in keys)
    all18=sum(1 for d in range(1,19) if f"roman/public/1087/L2/{succ4}_wfi{d:02d}_{filt4}_cal.asdf" in keys)
    ok=(filt4==str(E.filt[i])) and abs(expt4-expt0)<=0.02*expt0 and all(0<s<15 for s in steps) and cumshift>60 and block_present==len(dets)
    # Alternative literal reading: next quadruple IN quads.csv with the same detector block (qi+3).
    alt_id=""; alt_diff=np.nan; alt_elapsed_h=np.nan; alt_pred=""
    if qi+3<len(ql):
        q3=ql[qi+3]; alt_id=str(q3.quad_id); alt_pred=str(q3.pred_exp)
        alt_diff=idx[alt_pred]-i
        alt_elapsed_h=(pd.to_datetime(q3.start)-pd.to_datetime(q.start)).total_seconds()/3600.0
    rows.append(dict(quad_id=q.quad_id,pred_exp=str(q.pred_exp),succ1_exp=idx.get(str(q.succ1_exp),np.nan) and str(q.succ1_exp),
        succ4_exp=succ4,E_index=i,filt_pred=str(E.filt[i]),filt_succ4=filt4,exptime_pred=expt0,exptime_succ4=expt4,
        step1_gap_min=steps[0],step2_gap_min=steps[1],step3_gap_min=steps[2],step4_gap_min=steps[3],
        dt4_min=float(sum(steps)),cum_shift_pred_succ4_arcsec=cumshift,step4_shift_arcsec=stepshift4,
        dets_block=",".join(map(str,dets)),block_L2_present=block_present,all18_L2_present=all18,
        pass_lag4=bool(ok),alt_sameblock_quad=alt_id,alt_pred_exp=alt_pred,alt_Eindex_diff=alt_diff,alt_elapsed_h=alt_elapsed_h))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit_lag4.csv",index=False)
print(A[["quad_id","E_index","succ4_exp","filt_succ4","dt4_min","cum_shift_pred_succ4_arcsec","step4_shift_arcsec","block_L2_present","all18_L2_present","pass_lag4","alt_sameblock_quad","alt_Eindex_diff","alt_elapsed_h"]].to_string())
print("PASS",int(A.pass_lag4.sum()),"/",len(A))
print("dt4 range %.2f-%.2f min; cumshift range %.0f-%.0f arcsec"%(A.dt4_min.min(),A.dt4_min.max(),A.cum_shift_pred_succ4_arcsec.min(),A.cum_shift_pred_succ4_arcsec.max()))
print("alt same-block quadruple in quads.csv: E-index diff %s, elapsed h %s"%(A.alt_Eindex_diff.dropna().min(),A.alt_elapsed_h.dropna().min()))
print("DONE audit")
