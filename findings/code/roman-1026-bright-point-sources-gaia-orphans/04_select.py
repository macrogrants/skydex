import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen gates G1-G5 + cap40 ranking (RULES.md), orphan rates real vs
# 4 shifts, sensitivities 0.5/2.0", faint control stratum.
# NOTE: orphan_primary uses only catalogues actually fetched; if DR4 was
# not fetched the summary records gaia_dr4_checked=False and the draft
# must say so (orphans are then DR3-only statements).
import json, numpy as np, pandas as pd

OUT="work/muse_1026orphan"
R=pd.read_parquet(f"{OUT}/match_real.parquet"); log=json.load(open(f"{OUT}/match_log.json"))
dr4_checked=isinstance(log.get("dr4"),dict)
cats=["dr3"]+(["dr4"] if dr4_checked else [])
def either(df,r,colfn):
    m=np.zeros(len(df),bool)
    for c in cats: m|= (df[f"{c}_dprop"].values<=r)
    return m
R["match1"]=either(R,1.0,None); R["orphan1"]=~R.match1
R["orphan05"]=~either(R,0.5,None); R["orphan2"]=~either(R,2.0,None)
R["nd_min"]=np.min(np.column_stack([R[f"{c}_dprop"].values for c in cats]),axis=1)
R["cat_min"]=np.min(np.column_stack([R[f"{c}_dcat"].values for c in cats]),axis=1)
order=["S1<=18","S2 18-19","S3 19-19.5","S4 19.5-20","F20-21.5"]
rows=[]
for s in order:
    sub=R[R.stratum==s]
    rows.append(dict(stratum=s,n=len(sub),orphan1=int(sub.orphan1.sum()),
        orphan05=int(sub.orphan05.sum()),orphan2=int(sub.orphan2.sum()),
        orphan_rate1=float(sub.orphan1.mean()) if len(sub) else np.nan,
        matched_le03=int((sub.nd_min<=0.3).sum())))
real=pd.DataFrame(rows)
shiftrows=[]
for sh in ("dec_p30","dec_m30","ra_p30","ra_m30"):
    Mx=pd.read_parquet(f"{OUT}/match_shift_{sh}.parquet")
    m=np.zeros(len(Mx),bool)
    for c in cats: m|=(Mx[f"{c}_dprop"].values<=1.0)
    Mx["orphan1"]=~m
    for s in order:
        sub=Mx[Mx.stratum==s]
        shiftrows.append(dict(shift=sh,stratum=s,n=len(sub),orphan1=int(sub.orphan1.sum()),
            orphan_rate1=float(sub.orphan1.mean()) if len(sub) else np.nan))
shifts=pd.DataFrame(shiftrows)
real.to_csv(f"{OUT}/rates_real.csv",index=False); shifts.to_csv(f"{OUT}/rates_shifts.csv",index=False)
print(real.to_string(index=False)); print(shifts.to_string(index=False))

B=R[(R.parent=="bright")&R.orphan1].copy()
B["G2_far"]=B.nd_min>2.0
B["G3_nopm"]=B.cat_min>1.0
B["G4_nn"]=B.nn_arcsec>=2.0
B["G5_sharp"]=B.sharpness.between(0.3,1.3)
B["eligible"]=B.G2_far&B.G3_nopm&B.G4_nn&B.G5_sharp
B=B.sort_values(["mag","rid"])
B.to_csv(f"{OUT}/orphans_bright.csv",index=False)
cap=B[B.eligible].head(40).copy(); cap.to_csv(f"{OUT}/finalists_pixel.csv",index=False)
summary=dict(match_log=log,gaia_dr3_checked=True,gaia_dr4_checked=dr4_checked,
    bright_parents=int((R.parent=="bright").sum()),faint_parents=int((R.parent=="faint").sum()),
    bright_orphan1=int(((R.parent=="bright")&R.orphan1).sum()),
    bright_orphan05=int(((R.parent=="bright")&R.orphan05).sum()),
    bright_orphan2=int(((R.parent=="bright")&R.orphan2).sum()),
    faint_orphan1=int(((R.parent=="faint")&R.orphan1).sum()),
    gate_counts={g:int(B[g].sum()) for g in ("G2_far","G3_nopm","G4_nn","G5_sharp")},
    eligible=int(B.eligible.sum()),cap_n=int(len(cap)))
json.dump(summary,open(f"{OUT}/select_summary.json","w"),indent=2)
print(json.dumps(summary,indent=2))
print("CAP:\n",cap[["rid","ra","dec","mag","stratum","det","sharpness","nn_arcsec","nd_min","cat_min"]].to_string(index=False) if len(cap) else "(none)")
