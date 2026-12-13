import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R
ROOT=R.ROOT; OUT=os.path.join(R.WORK,"results")
D=pd.read_parquet(os.path.join(OUT,"pool_scored.parquet"))
og=pd.read_csv(os.path.join(ROOT,"work/lmc/results/ogle_match.csv"))
og=og[(og.date==1)&(og.cls=="rrlyr")].copy()
print("OGLE RRL rows dateB",len(og),"c1(searched)",int(og.c1.sum()))
# nn for all ogle from s1 stars
nnrows=[]
for di in range(1,19):
    det="wfi%02d"%di
    s=pd.read_parquet(os.path.join(R.S1,det+"_d1_stars.parquet"),columns=["det","sid","nn","mag","searched"])
    nnrows.append(s)
nnall=pd.concat(nnrows)
og=og.merge(nnall,on=["det","sid"],how="left",suffixes=("","_s1"))
# in HB pool?
poolkey=set(zip(D.det.values,D.sid.values))
og["in_HBpool"]=[(d,s) in poolkey for d,s in zip(og.det.values,og.sid.values)]
m=og.merge(D[["det","sid","Z","A1","p2p","P_ref","f_ref","cat_pass","base_pass","phase_cov","ret"]],on=["det","sid"],how="left")
T_B=0.88357073
m["period_ok"]=np.abs(m.f_ref.values-1/m.period.values)<=0.6/T_B
m["period_ok_harm"]=m.period_ok| (np.abs(m.f_ref.values-2/m.period.values)<=0.6/T_B)
def crowdbin(nn):
    return np.where(nn<1.5,"dense nn<1.5as","sparse nn>=1.5as")
m["crowd"]=crowdbin(m.nn.values)
rows=[]
searched=m[m.c1]
for lab,g in [("all on searched",searched)]+[(f"subtype {k}",v) for k,v in searched.groupby("subtype")]+[(f"crowd {k}",v) for k,v in searched.groupby("crowd")]+[(f"{a}/{b}",v) for (a,b),v in searched.groupby(["subtype","crowd"])]:
    rows.append(dict(sample=lab,n=len(g),n_inHB=int(g.in_HBpool.sum()),frac_inHB=float(g.in_HBpool.mean()),
                     n_catpass=int((g.cat_pass==True).sum()),frac_catpass_overall=float((g.cat_pass==True).mean()),
                     n_periodok=int((g.period_ok==True).sum()),frac_period_overall=float((g.period_ok==True).mean()),
                     denom_inHB=int(g.in_HBpool.sum())))
r=pd.DataFrame(rows); r.to_csv(os.path.join(OUT,"ogle_recovery.csv"),index=False)
print(r.round(3).to_string(index=False))
m.to_csv(os.path.join(OUT,"ogle_matched.csv"),index=False)
# lmcvar overlap
cat=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/sel/catalogue_periodic.parquet"),columns=["det","sid","cls","Ph","p2p","mag","name"])
cand=pd.read_csv(os.path.join(OUT,"catalogue_passers.csv")) if os.path.exists(os.path.join(OUT,"catalogue_passers.csv")) else pd.DataFrame(columns=["det","sid"])
ov=cand.merge(cat,on=["det","sid"],how="left",suffixes=("","_lmcvar"))
ov.to_csv(os.path.join(OUT,"passers_lmcvar_overlap.csv"),index=False)
print("passers",len(cand),"in lmcvar catalogue",int(ov.cls.notna().sum()), ov.cls.value_counts(dropna=False).to_dict() if len(ov) else "")
# injection summary
try:
    inj=pd.read_csv(os.path.join(OUT,"injections.csv"))
    inj["Pbin"]=pd.cut(inj.P_inj,[0.2,0.35,0.5,0.7,0.9])
    inj["ppbin"]=pd.cut(inj.pp_inj,[0,0.15,0.3,0.61])
    inj["crowd"]=crowdbin(inj.nn.values)
    s1=inj.groupby(["Pbin","ppbin"],observed=True).recovered.agg(["size","sum","mean"]).reset_index()
    s2=inj.groupby(["typ","Pbin"],observed=True).recovered.agg(["size","sum","mean"]).reset_index()
    s3=inj.groupby(["crowd"],observed=True).recovered.agg(["size","sum","mean"]).reset_index()
    s4=inj.groupby(["crowd","Pbin"],observed=True).recovered.agg(["size","sum","mean"]).reset_index()
    s1.to_csv(os.path.join(OUT,"inj_by_P_pp.csv"),index=False); s2.to_csv(os.path.join(OUT,"inj_by_typ_P.csv"),index=False)
    s3.to_csv(os.path.join(OUT,"inj_by_crowd.csv"),index=False); s4.to_csv(os.path.join(OUT,"inj_by_crowd_P.csv"),index=False)
    print(s1.round(3).to_string(index=False)); print(s3.round(3).to_string(index=False))
except Exception as e: print("inj summary err",e)
# slow_variables overlap (diagnostic pool provenance)
try:
    sv=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/sel/slow_variables.parquet"),columns=["det","sid"])
    print("passers in slow_variables:", int(cand.merge(sv,on=["det","sid"],how="inner").shape[0]) if len(cand) else 0)
except Exception as e: print(e)
