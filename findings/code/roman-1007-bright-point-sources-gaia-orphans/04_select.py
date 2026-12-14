import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen gates G1-G7 + cap40 (RULES), strata orphan rates real vs 4 shifts,
# sensitivities 0.5/2.0as, faint control stratum.
import json, numpy as np, pandas as pd
OUT="work/muse_1007orphan"
R=pd.read_parquet(f"{OUT}/match_real.parquet"); log=json.load(open(f"{OUT}/match_log.json"))
def stratum(mag,parent):
    if parent=="faint": return "F20-21.5"
    if mag<=18: return "S1<=18"
    if mag<=19: return "S2 18-19"
    if mag<=19.5: return "S3 19-19.5"
    return "S4 19.5-20"
R["stratum"]=[stratum(m,p) for m,p in zip(R.mag,R.parent)]
R["dr3_match1"]=R.dr3_dprop<=1.0; R["dr4_match1"]=R.dr4_dprop<=1.0
R["orphan1"]=~R.dr3_match1&~R.dr4_match1
R["orphan05"]=~((R.dr3_dprop<=0.5)|(R.dr4_dprop<=0.5))
R["orphan2"]=~((R.dr3_dprop<=2.0)|(R.dr4_dprop<=2.0))
R["nd_min"]=np.minimum(R.dr3_dprop,R.dr4_dprop); R["cat_min"]=np.minimum(R.dr3_dcat,R.dr4_dcat)
order=["S1<=18","S2 18-19","S3 19-19.5","S4 19.5-20","F20-21.5"]
rows=[]
for s in order:
    sub=R[R.stratum==s]
    rows.append(dict(stratum=s,n=len(sub),dr3_match1=int(sub.dr3_match1.sum()),dr4_match1=int(sub.dr4_match1.sum()),
        either_match1=int((sub.dr3_match1|sub.dr4_match1).sum()),match_le03=int(((sub.dr3_dprop<=0.3)|(sub.dr4_dprop<=0.3)).sum()),
        orphan1=int(sub.orphan1.sum()),orphan05=int(sub.orphan05.sum()),orphan2=int(sub.orphan2.sum()),
        orphan_rate1=float(sub.orphan1.mean()) if len(sub) else np.nan,
        coverage_edge_n=int(sub.coverage_edge.sum()) if "coverage_edge" in sub else 0))
real=pd.DataFrame(rows)
shiftrows=[]
for sh in ("dec_p30","dec_m30","ra_p30","ra_m30"):
    Mx=pd.read_parquet(f"{OUT}/match_shift_{sh}.parquet")
    Mx["mag"]=R.mag.values[:len(Mx)]; Mx["parent"]=R.parent.values[:len(Mx)]
    Mx["stratum"]=[stratum(m,p) for m,p in zip(Mx.mag,Mx.parent)]
    Mx["orphan1"]=~((Mx.dr3_dprop<=1.0)|(Mx.dr4_dprop<=1.0))
    for s in order:
        sub=Mx[Mx.stratum==s]
        shiftrows.append(dict(shift=sh,stratum=s,n=len(sub),orphan1=int(sub.orphan1.sum()),
            orphan_rate1=float(sub.orphan1.mean()) if len(sub) else np.nan,
            either_match1=int(((sub.dr3_dprop<=1.0)|(sub.dr4_dprop<=1.0)).sum())))
shifts=pd.DataFrame(shiftrows)
real.to_csv(f"{OUT}/rates_real.csv",index=False); shifts.to_csv(f"{OUT}/rates_shifts.csv",index=False)
print(real.to_string(index=False)); print(shifts.to_string(index=False))
B=R[(R.parent=="bright")&R.orphan1].copy()
B["G2_far"]=B.nd_min>2.0
B["G3_nopm"]=B.cat_min>1.0
B["G4_nn"]=B.nn_arcsec>=2.0
B["G5_repeat"]=(B.n_exp>=3)&(B.n_first>=1)
B["G6_sharp"]=B.sharp_med.between(0.3,1.3)
B["G7_coverage"]=~B.coverage_edge
B["eligible"]=B.G2_far&B.G3_nopm&B.G4_nn&B.G5_repeat&B.G6_sharp&B.G7_coverage
B=B.sort_values(["mag","rid"])
B.to_csv(f"{OUT}/orphans_bright.csv",index=False)
R[(R.parent=="faint")].to_csv(f"{OUT}/orphans_faint.csv",index=False)
cap=B[B.eligible].head(40).copy(); cap.to_csv(f"{OUT}/finalists_pixel.csv",index=False)
summary=dict(match_log=log,
  bright_parents=int((R.parent=="bright").sum()),faint_parents=int((R.parent=="faint").sum()),
  bright_orphan1=int(((R.parent=="bright")&R.orphan1).sum()),
  bright_orphan05=int(((R.parent=="bright")&R.orphan05).sum()),
  bright_orphan2=int(((R.parent=="bright")&R.orphan2).sum()),
  gate_counts={g:int(B[g].sum()) for g in ("G2_far","G3_nopm","G4_nn","G5_repeat","G6_sharp","G7_coverage")},
  eligible=int(B.eligible.sum()),cap_n=int(len(cap)),
  g5_fail_orphans=int((((R.parent=="bright")&R.orphan1)&~((R.n_exp>=3)&(R.n_first>=1))).sum()),
  coverage_edge_bright_orphans=int((((R.parent=="bright")&R.orphan1)&R.coverage_edge).sum()))
json.dump(summary,open(f"{OUT}/select_summary.json","w"),indent=2)
print(json.dumps(summary,indent=2))
print("CAP:\n",cap[["rid","ra","dec","mag","stratum","n_det","n_exp","n_first","nn_arcsec","nd_min","cat_min"]].to_string(index=False) if len(cap) else "(none)")
