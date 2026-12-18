import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import numpy as np, pandas as pd
W="work/muse_eclipticwidebin"
p=pd.read_parquet(f"{W}/pairs_all.parquet")
summ=pd.read_csv(f"{W}/summary_counts.csv")
zmap={}
for _,r in summ[summ.tier=="A"].iterrows():
    zmap[r.stratum]=(float(r.C1_z),float(r.C2_z))
p["min_plx_snr"]=np.minimum(p.plx_snr1,p.plx_snr2); p["dmu_over_sig"]=p.dmu/p.sig_vec
p["zC1_A"]=[zmap.get(s,(np.nan,np.nan))[0] for s in p.stratum_name]
p["zC2_A"]=[zmap.get(s,(np.nan,np.nan))[1] for s in p.stratum_name]
p["U_label_precheck"]=np.where((p.zC1_A>=3)&(p.zC2_A>=3),"U1-eligible","U2")
p.to_parquet(f"{W}/pairs_all.parquet",index=False)
cand=p[(p.tier=="A")&(p.min_plx_snr>=5)].copy()
cand=cand.sort_values(["min_plx_snr","dmu_over_sig","sep"],ascending=[False,True,True]).reset_index(drop=True)
used=set(); head_idx=[]
for idx,r in cand.iterrows():
    if r.sid1 in used or r.sid2 in used: continue
    used.add(r.sid1); used.add(r.sid2); head_idx.append(idx)
    if len(head_idx)>=30: break
head=cand.loc[head_idx].copy(); head["rank"]=np.arange(1,len(head)+1)
head.to_csv(f"{W}/headline_candidates.csv",index=False)
print(f"TierA total {int((p.tier=='A').sum())} TierA minSNR>=5 {len(cand)} headline shown {len(head)}")
print(summ.to_string(index=False))
if len(head):
    print(head[["rank","subfield1","stratum_name","U_label_precheck","sep","dmu","min_plx_snr","plx1","plx2","zC1_A","zC2_A","sid1","sid2"]].to_string(index=False))
print("DONE03")
