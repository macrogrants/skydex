import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag8mapskep/"
os.makedirs(W,exist_ok=True)
# Header/keys-only geometry audit. No successor pixel stamp is read here.
# Lag 8 = eighth following exposure on the same detector (E index pred+8):
# the first exposure of the third consecutive quadruple block (pred+8..pred+11),
# i.e. the fifth exposure after the predecessor quadruple end (pred+3).
# Method template: muse_lag7mapskep/00_audit.py (lag 7 = pred+7, fourth exposure
# of the next block); identical pass rule with the ladder extended by one step.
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
    if i+8>=len(E):
        rows.append(dict(quad_id=q.quad_id,pred_exp=str(q.pred_exp),succ8_exp="",E_index=i,pass_lag8=False,note="no i+8"))
        continue
    succ4=str(E.exp[i+4]); succ5=str(E.exp[i+5]); succ6=str(E.exp[i+6]); succ7=str(E.exp[i+7]); succ8=str(E.exp[i+8])
    filt8=str(E.filt[i+8]); expt8=float(E.exptime[i+8]); expt0=float(E.exptime[i])
    steps=[float(dtprev[i+k]) for k in (1,2,3,4,5,6,7,8)]
    cumshift=shift_arcsec(i,i+8); stepshift8=shift_arcsec(i+7,i+8)
    block_present=sum(1 for d in dets if f"roman/public/1087/L2/{succ8}_wfi{d:02d}_{filt8}_cal.asdf" in keys)
    all18=sum(1 for d in range(1,19) if f"roman/public/1087/L2/{succ8}_wfi{d:02d}_{filt8}_cal.asdf" in keys)
    ok=(filt8==str(E.filt[i])) and abs(expt8-expt0)<=0.02*expt0 and all(0<s<15 for s in steps) and cumshift>60 and block_present==len(dets)
    # Note: rows of quads.csv are sampled quadruples spaced ~64 exposures apart;
    # the pred+4..pred+7 block after a quad is generally NOT a listed quad, and
    # succ8 (pred+8) is the first exposure after that block. Exactly as in the
    # lag-7 audit for pred+7.
    # REJECTED alternative: next quadruple IN quads.csv with the same detector
    # block (quad index +3, blocks rotate). Recorded, never used as lag 8.
    altB_id=""; altB_diff=np.nan; altB_elapsed_h=np.nan; altB_pred=""
    if qi+3<len(ql):
        q3=ql[qi+3]; altB_id=str(q3.quad_id); altB_pred=str(q3.pred_exp)
        altB_diff=idx[altB_pred]-i
        altB_elapsed_h=(pd.to_datetime(q3.start)-pd.to_datetime(q.start)).total_seconds()/3600.0
    # Alt REZERO (REJECTED, as in lag7 audit): re-zero lag at quadruple end
    # (quad end = pred+3): 8th exposure after quad end = pred+11 (lag11 in pred ladder).
    altR_exp=str(E.exp[i+11]) if i+11<len(E) else ""
    altR_elapsed=float((pd.to_datetime(E.start[i+11])-pd.to_datetime(E.start[i])).total_seconds()/60.0) if i+11<len(E) else np.nan
    altR_steps_ok=bool(all(0<float(dtprev[i+k])<15 for k in range(1,12))) if i+11<len(E) else False
    # Alt INCLUSIVE (REJECTED): inclusive counting pred as 1st => pred+7,
    # which is exactly the lag-7 product succ7.
    rows.append(dict(quad_id=q.quad_id,pred_exp=str(q.pred_exp),succ1_exp=str(q.succ1_exp),
        succ4_exp=succ4,succ5_exp=succ5,succ6_exp=succ6,succ7_exp=succ7,succ8_exp=succ8,E_index=i,filt_pred=str(E.filt[i]),filt_succ8=filt8,exptime_pred=expt0,exptime_succ8=expt8,
        step1_gap_min=steps[0],step2_gap_min=steps[1],step3_gap_min=steps[2],step4_gap_min=steps[3],step5_gap_min=steps[4],step6_gap_min=steps[5],step7_gap_min=steps[6],step8_gap_min=steps[7],
        dt8_min=float(sum(steps)),cum_shift_pred_succ8_arcsec=cumshift,step8_shift_arcsec=stepshift8,
        dets_block=",".join(map(str,dets)),block_L2_present=block_present,all18_L2_present=all18,
        pass_lag8=bool(ok),
        alt_sameblock_quad=altB_id,alt_pred_exp=altB_pred,alt_Eindex_diff=altB_diff,alt_elapsed_h=altB_elapsed_h,
        alt_rezero_exp=altR_exp,alt_rezero_Eindex_diff=11,alt_rezero_elapsed_min=altR_elapsed,alt_rezero_all_steps_lt15=altR_steps_ok,
        alt_inclusive_exp=succ7,alt_inclusive_Eindex_diff=7))
A=pd.DataFrame(rows); A.to_csv(W+"pair_audit_lag8.csv",index=False)
cols=["quad_id","E_index","succ8_exp","filt_succ8","dt8_min","cum_shift_pred_succ8_arcsec","step8_shift_arcsec","step8_gap_min","block_L2_present","all18_L2_present","pass_lag8","alt_Eindex_diff","alt_elapsed_h"]
cols=[c for c in cols if c in A.columns]
print(A[cols].to_string())
print("PASS",int(A.pass_lag8.sum()),"/",len(A))
Ap=A[A.pass_lag8.astype(bool)]
if len(Ap):
    print("dt8 range %.2f-%.2f min; cumshift range %.0f-%.0f arcsec"%(Ap.dt8_min.min(),Ap.dt8_min.max(),Ap.cum_shift_pred_succ8_arcsec.min(),Ap.cum_shift_pred_succ8_arcsec.max()))
else:
    print("NO PASSING LAG8 PAIRS")
for k in range(1,9):
    c="step%d_gap_min"%k
    if c in A: print(c,"range %.2f-%.2f"%(A[c].min(),A[c].max()),"n>=15",int((A[c]>=15).sum()))
print("alt same-block quadruple in quads.csv: E-index diff %s, elapsed h %s"%(A.alt_Eindex_diff.dropna().min(),A.alt_elapsed_h.dropna().min()))
print("alt rezero pred+11 elapsed min %.2f-%.2f all_steps_lt15=%s"%(A.alt_rezero_elapsed_min.min(),A.alt_rezero_elapsed_min.max(),A.alt_rezero_all_steps_lt15.tolist()))
print("DONE audit")
