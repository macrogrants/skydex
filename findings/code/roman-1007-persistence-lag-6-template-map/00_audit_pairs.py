import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag6maps1007/"; BW=ROOT+"/work/muse_1007persistence/"
os.makedirs(W,exist_ok=True)
E=pd.read_csv(BW+"exposures_1007_full.csv").sort_values("mjd_mid").reset_index(drop=True)
S=pd.read_csv(BW+"seqs.csv",dtype={"pred_exp":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ4_exp":str})
by={str(r.exp):i for i,r in enumerate(E.itertuples())}
def centre_shift_as(r1,r2):
    dra=(float(r1.ra_ref)-float(r2.ra_ref))*3600*np.cos(np.radians(float(r1.dec_ref)))
    ddec=(float(r1.dec_ref)-float(r2.dec_ref))*3600
    return float(np.hypot(dra,ddec))
rows=[]
for s in S.itertuples():
    i=by[str(s.pred_exp)]; pred=E.iloc[i]
    lag=6
    succ=E.iloc[i+lag]; s1=E.iloc[i+1]; s2=E.iloc[i+2]; s3=E.iloc[i+3]; s4=E.iloc[i+4]; s5=E.iloc[i+5]
    rows.append(dict(batch=str(s.sample),quad_id=str(s.quad_id),lag=lag,
        pred_exp=str(s.pred_exp),succ_exp=str(succ.exp),succ1_exp=str(s1.exp),succ2_exp=str(s2.exp),succ3_exp=str(s3.exp),succ4_exp=str(s4.exp),succ5_exp=str(s5.exp),
        succ1_filt=str(s1.filt),succ2_filt=str(s2.filt),succ3_filt=str(s3.filt),succ4_filt=str(s4.filt),succ5_filt=str(s5.filt),
        pred_filt=str(pred.filt),succ_filt=str(succ.filt),
        pred_visit=str(pred.visit),succ_visit=str(succ.visit),succ1_visit=str(s1.visit),succ4_visit=str(s4.visit),succ5_visit=str(s5.visit),
        repeat=int(succ["repeat"]),exptime_pred=float(pred.exptime),exptime_succ=float(succ.exptime),exptime_succ1=float(s1.exptime),
        dt_min=float((float(succ.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt1_min=float((float(s1.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt2_min=float((float(s2.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt3_min=float((float(s3.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt4_min=float((float(s4.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt5_min=float((float(s5.mjd_mid)-float(pred.mjd_mid))*1440.0),
        shift_pred_succ_as=centre_shift_as(pred,succ),shift_pred_succ1_as=centre_shift_as(pred,s1),
        shift_succ1_succ_as=centre_shift_as(s1,succ),shift_succ4_succ_as=centre_shift_as(s4,succ),shift_succ5_succ_as=centre_shift_as(s5,succ),shift1_as_published=float(s.shift1_as),
        same_visit_as_succ1=bool(str(succ.visit)==str(s1.visit)),
        same_visit_as_succ4=bool(str(succ.visit)==str(s4.visit)),
        same_visit_as_succ5=bool(str(succ.visit)==str(s5.visit)),
        same_filt_as_succ5=bool(str(succ.filt)==str(s5.filt)),
        same_filt_as_succ1=bool(str(succ.filt)==str(s1.filt)),
        same_filt_as_succ4=bool(str(succ.filt)==str(s4.filt)),
        same_exptime_as_succ1=bool(abs(float(succ.exptime)-float(s1.exptime))<1e-6),
        seq_succ4_exp=str(s.succ4_exp) if pd.notna(s.succ4_exp) else "",
        seq_succ4_match=bool(str(s.succ4_exp)==str(s4.exp)) if pd.notna(s.succ4_exp) else False,
        quality_pred=str(pred.quality),quality_succ=str(succ.quality)))
D=pd.DataFrame(rows); D.to_csv(W+"pair_audit.csv",index=False)
print(D.groupby(["batch","lag"]).agg(n=("quad_id","size"),dt_min=("dt_min","min"),dt_max=("dt_min","max"),
      shift=("shift_pred_succ_as","min"),shift2=("shift_pred_succ_as","max"),s1shift=("shift_succ1_succ_as","min"),s1shift2=("shift_succ1_succ_as","max"),rep_min=("repeat","min"),rep_max=("repeat","max")).to_string())
print("all same filt/exptime as succ1:",bool(D.same_filt_as_succ1.all() and D.same_exptime_as_succ1.all()))
print("all repeat==2:",bool((D.repeat==2).all()))
print("any same visit as succ1 (expect False):",bool(D.same_visit_as_succ1.any()))
print("any same visit as succ4 (expect False):",bool(D.same_visit_as_succ4.any()))
print("all same visit/filt as succ5 (lag-5 successor, pred+5):",bool(D.same_visit_as_succ5.all() and D.same_filt_as_succ5.all()),"max jitter succ5-succ arcsec",float(D.shift_succ5_succ_as.max()))
print(D[D.batch=="C"][["quad_id","lag","pred_exp","succ_exp","pred_filt","succ_filt","dt_min","shift_pred_succ_as"]].to_string())
print("seq succ4 (pred+4) match where populated:", D[D.seq_succ4_exp!=""].seq_succ4_match.all(), "n populated", int((D.seq_succ4_exp!="").sum()))
with open(W+"pair_audit.txt","w") as f:
    f.write(D.groupby(["batch","lag"]).agg(n=("quad_id","size"),dt_min=("dt_min","min"),dt_max=("dt_min","max"),
      shift_min=("shift_pred_succ_as","min"),shift_max=("shift_pred_succ_as","max"),succ1shift_min=("shift_succ1_succ_as","min"),succ1shift_max=("shift_succ1_succ_as","max"),repeat_min=("repeat","min"),repeat_max=("repeat","max")).to_string()+"\n")
    f.write("all same filt/exptime as succ1: %s\n"%(bool(D.same_filt_as_succ1.all() and D.same_exptime_as_succ1.all())))
    f.write("all repeat==2: %s\n"%bool((D.repeat==2).all()))
    f.write("any same visit as succ1: %s (lag6 successor is repeat 2 of the following visit, not of the lag-1 successor visit)\n"%bool(D.same_visit_as_succ1.any()))
    f.write("any same visit as succ4: %s\n"%bool(D.same_visit_as_succ4.any()))
    f.write("all same visit/filt as succ5 (pred+5): %s; max jitter succ5-succ %.3f arcsec\n"%(bool(D.same_visit_as_succ5.all() and D.same_filt_as_succ5.all()),float(D.shift_succ5_succ_as.max())))
    f.write("seq succ4 (pred+4) match where populated: %s (n=%d)\n"%(bool(D[D.seq_succ4_exp!=""].seq_succ4_match.all()), int((D.seq_succ4_exp!="").sum())))
