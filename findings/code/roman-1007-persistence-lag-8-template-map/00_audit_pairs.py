import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_lag8maps1007/"; BW=ROOT+"/work/muse_1007persistence/"
os.makedirs(W,exist_ok=True)
E=pd.read_csv(BW+"exposures_1007_full.csv").sort_values("mjd_mid").reset_index(drop=True)
S=pd.read_csv(BW+"seqs.csv",dtype={"pred_exp":str,"succ1_exp":str,"succ2_exp":str,"succ3_exp":str,"succ4_exp":str})
by={str(r.exp):i for i,r in enumerate(E.itertuples())}
def centre_shift_as(r1,r2):
    dra=(float(r1.ra_ref)-float(r2.ra_ref))*3600*np.cos(np.radians(float(r1.dec_ref)))
    ddec=(float(r1.dec_ref)-float(r2.dec_ref))*3600
    return float(np.hypot(dra,ddec))
# Geometry audit over the whole 1007 inventory (headers only): repeats per visit
rep_counts=E["repeat"].value_counts().sort_index()
n_visits=E["visit"].nunique()
max_repeat=int(E["repeat"].max()); n_repeat8=int((E["repeat"]==8).sum()); n_repeat5=int((E["repeat"]==5).sum()); n_repeat6=int((E["repeat"]==6).sum()); n_repeat7=int((E["repeat"]==7).sum())
rows=[]
for s in S.itertuples():
    i=by[str(s.pred_exp)]; pred=E.iloc[i]
    lag=8
    succ=E.iloc[i+lag]; s1=E.iloc[i+1]; s2=E.iloc[i+2]; s3=E.iloc[i+3]; s4=E.iloc[i+4]; s5=E.iloc[i+5]; s6=E.iloc[i+6]; s7=E.iloc[i+7]
    rows.append(dict(batch=str(s.sample),quad_id=str(s.quad_id),lag=lag,
        pred_exp=str(s.pred_exp),succ_exp=str(succ.exp),succ1_exp=str(s1.exp),succ2_exp=str(s2.exp),succ3_exp=str(s3.exp),succ4_exp=str(s4.exp),succ5_exp=str(s5.exp),succ6_exp=str(s6.exp),succ7_exp=str(s7.exp),
        succ1_filt=str(s1.filt),succ2_filt=str(s2.filt),succ3_filt=str(s3.filt),succ4_filt=str(s4.filt),succ5_filt=str(s5.filt),succ6_filt=str(s6.filt),succ7_filt=str(s7.filt),
        pred_filt=str(pred.filt),succ_filt=str(succ.filt),
        pred_visit=str(pred.visit),succ_visit=str(succ.visit),succ1_visit=str(s1.visit),succ4_visit=str(s4.visit),succ5_visit=str(s5.visit),succ6_visit=str(s6.visit),succ7_visit=str(s7.visit),
        repeat=int(succ["repeat"]),exptime_pred=float(pred.exptime),exptime_succ=float(succ.exptime),exptime_succ1=float(s1.exptime),
        dt_min=float((float(succ.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt1_min=float((float(s1.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt2_min=float((float(s2.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt3_min=float((float(s3.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt4_min=float((float(s4.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt5_min=float((float(s5.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt6_min=float((float(s6.mjd_mid)-float(pred.mjd_mid))*1440.0),
        dt7_min=float((float(s7.mjd_mid)-float(pred.mjd_mid))*1440.0),
        shift_pred_succ_as=centre_shift_as(pred,succ),shift_pred_succ1_as=centre_shift_as(pred,s1),
        shift_succ1_succ_as=centre_shift_as(s1,succ),shift_succ4_succ_as=centre_shift_as(s4,succ),shift_succ5_succ_as=centre_shift_as(s5,succ),shift_succ6_succ_as=centre_shift_as(s6,succ),shift_succ7_succ_as=centre_shift_as(s7,succ),shift1_as_published=float(s.shift1_as),
        same_visit_as_succ1=bool(str(succ.visit)==str(s1.visit)),
        same_visit_as_succ4=bool(str(succ.visit)==str(s4.visit)),
        same_visit_as_succ5=bool(str(succ.visit)==str(s5.visit)),
        same_visit_as_succ6=bool(str(succ.visit)==str(s6.visit)),
        same_visit_as_succ7=bool(str(succ.visit)==str(s7.visit)),
        same_filt_as_succ5=bool(str(succ.filt)==str(s5.filt)),
        same_filt_as_succ6=bool(str(succ.filt)==str(s6.filt)),
        same_filt_as_succ7=bool(str(succ.filt)==str(s7.filt)),
        same_filt_as_succ1=bool(str(succ.filt)==str(s1.filt)),
        same_filt_as_succ4=bool(str(succ.filt)==str(s4.filt)),
        same_exptime_as_succ1=bool(abs(float(succ.exptime)-float(s1.exptime))<1e-6),
        succ8_is_pred_plus4=bool(str(succ.exp)==str(s4.exp)),
        seq_succ4_exp=str(s.succ4_exp) if pd.notna(s.succ4_exp) else "",
        seq_succ4_match=bool(str(s.succ4_exp)==str(s4.exp)) if pd.notna(s.succ4_exp) else False,
        quality_pred=str(pred.quality),quality_succ=str(succ.quality)))
D=pd.DataFrame(rows); D.to_csv(W+"pair_audit.csv",index=False)
print(D.groupby(["batch","lag"]).agg(n=("quad_id","size"),dt_min=("dt_min","min"),dt_max=("dt_min","max"),
      shift=("shift_pred_succ_as","min"),shift2=("shift_pred_succ_as","max"),s1shift=("shift_succ1_succ_as","min"),s1shift2=("shift_succ1_succ_as","max"),rep_min=("repeat","min"),rep_max=("repeat","max")).to_string())
print("all same filt/exptime as succ1:",bool(D.same_filt_as_succ1.all() and D.same_exptime_as_succ1.all()))
print("all repeat==4:",bool((D.repeat==4).all()), "repeat values", sorted(D.repeat.unique().tolist()))
print("any same visit as succ1 (expect False):",bool(D.same_visit_as_succ1.any()))
print("any same visit as succ4 (expect False):",bool(D.same_visit_as_succ4.any()))
print("all same visit/filt as succ5 (lag-5 successor, pred+5):",bool(D.same_visit_as_succ5.all() and D.same_filt_as_succ5.all()),"max jitter succ5-succ arcsec",float(D.shift_succ5_succ_as.max()))
print("all same visit/filt as succ6 (lag-6 successor, pred+6):",bool(D.same_visit_as_succ6.all() and D.same_filt_as_succ6.all()),"max jitter succ6-succ arcsec",float(D.shift_succ6_succ_as.max()))
print("all same visit/filt as succ7 (lag-7 successor, pred+7):",bool(D.same_visit_as_succ7.all() and D.same_filt_as_succ7.all()),"max jitter succ7-succ arcsec",float(D.shift_succ7_succ_as.max()))
print("succ8 equals pred+4 (repeat 4 of lag-1 successor visit) for any pair:",bool(D.succ8_is_pred_plus4.any()))
print("inventory: n_visits",n_visits,"max_repeat",max_repeat,"repeat counts",rep_counts.to_dict(),"n_repeat5/6/7/8",n_repeat5,n_repeat6,n_repeat7,n_repeat8)
print(D[D.batch=="C"][["quad_id","lag","pred_exp","succ_exp","pred_filt","succ_filt","dt_min","shift_pred_succ_as"]].to_string())
print("seq succ4 (pred+4) match where populated:", D[D.seq_succ4_exp!=""].seq_succ4_match.all(), "n populated", int((D.seq_succ4_exp!="").sum()))
with open(W+"pair_audit.txt","w") as f:
    f.write(D.groupby(["batch","lag"]).agg(n=("quad_id","size"),dt_min=("dt_min","min"),dt_max=("dt_min","max"),
      shift_min=("shift_pred_succ_as","min"),shift_max=("shift_pred_succ_as","max"),succ1shift_min=("shift_succ1_succ_as","min"),succ1shift_max=("shift_succ1_succ_as","max"),repeat_min=("repeat","min"),repeat_max=("repeat","max")).to_string()+"\n")
    f.write("all same filt/exptime as succ1: %s\n"%(bool(D.same_filt_as_succ1.all() and D.same_exptime_as_succ1.all())))
    f.write("all repeat==4: %s (repeat values %s)\n"%(bool((D.repeat==4).all()), sorted(D.repeat.unique().tolist())))
    f.write("any same visit as succ1: %s (lag8 successor is repeat 4 of the following visit, not of the lag-1 successor visit)\n"%bool(D.same_visit_as_succ1.any()))
    f.write("any same visit as succ4: %s\n"%bool(D.same_visit_as_succ4.any()))
    f.write("all same visit/filt as succ5 (pred+5): %s; max jitter succ5-succ %.3f arcsec\n"%(bool(D.same_visit_as_succ5.all() and D.same_filt_as_succ5.all()),float(D.shift_succ5_succ_as.max())))
    f.write("all same visit/filt as succ6 (pred+6): %s; max jitter succ6-succ %.3f arcsec\n"%(bool(D.same_visit_as_succ6.all() and D.same_filt_as_succ6.all()),float(D.shift_succ6_succ_as.max())))
    f.write("all same visit/filt as succ7 (pred+7): %s; max jitter succ7-succ %.3f arcsec\n"%(bool(D.same_visit_as_succ7.all() and D.same_filt_as_succ7.all()),float(D.shift_succ7_succ_as.max())))
    f.write("succ8 equals pred+4 (repeat 4 of lag-1 successor visit) for any pair: %s\n"%bool(D.succ8_is_pred_plus4.any()))
    f.write("inventory: n_visits %d max_repeat %d repeat counts %s n_repeat5 %d n_repeat6 %d n_repeat7 %d n_repeat8 %d\n"%(n_visits,max_repeat,rep_counts.to_dict(),n_repeat5,n_repeat6,n_repeat7,n_repeat8))
    f.write("seq succ4 (pred+4) match where populated: %s (n=%d)\n"%(bool(D[D.seq_succ4_exp!=""].seq_succ4_match.all()), int((D.seq_succ4_exp!="").sum())))
    f.write("ALTERNATIVES AUDITED (headers only, before freeze):\n")
    f.write(" A1 'repeat 8 of a visit': REJECTED - no exposure in the 1007 inventory has repeat 5, 6, 7 or 8 (max repeat %d over %d visits).\n"%(max_repeat,n_visits))
    f.write(" A2 'repeat 4 of the lag-1 successor visit': REJECTED - that exposure is pred+4, already the frozen lag-4 successor; succ8 equals pred+4 for %d of %d pairs and succ8 shares the lag-1 successor visit for %d of %d pairs.\n"%(int(D.succ8_is_pred_plus4.sum()),len(D),int(D.same_visit_as_succ1.sum()),len(D)))
    f.write(" A3 'eighth distinct pointing after the predecessor': REJECTED as a lag-8 definition - pred+8 shares its visit (and hence its pointing, jitter <=%.3f arcsec from pred+7) with pred+5, pred+6 and pred+7 for all %d pairs, so a distinct-pointing count would return the lag-5 pointing (second pointing change) and would not continue the inventory-step counting frozen for lags 5 (pred+5), 6 (pred+6) and 7 (pred+7).\n"%(float(D.shift_succ7_succ_as.max()),len(D)))
    f.write(" A4 'pred+8 crosses beyond the following visit': TESTED - same visit as pred+5 for %d of %d pairs, as pred+6 for %d of %d pairs and as pred+7 for %d of %d pairs; the adopted pred+8 definition below is used only with these audited counts stated, and any pair not sharing the following visit would be a different pointing stated per pair.\n"%(int(D.same_visit_as_succ5.sum()),len(D),int(D.same_visit_as_succ6.sum()),len(D),int(D.same_visit_as_succ7.sum()),len(D)))
    f.write(" ADOPTED (for freeze in RULES.md): lag-8 successor = exposure eight steps after the predecessor in inventory order (pred index +8), repeat 4 of the following visit for the audited pairs above.\n")
