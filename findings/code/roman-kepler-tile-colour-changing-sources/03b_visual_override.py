import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd
RES="work/muse_kepcolvar/results"
V=pd.read_csv(RES+"/pixel_vet.csv")
V.to_csv(RES+"/pixel_vet_auto.csv",index=False)
notes={8034:"visual override FAIL: second source within ~1 arcsec in E2 stamps (double/blend morphology); automated checks passed"}
V["visual_note"]=""
for lab,note in notes.items():
    m=V.lab==lab
    V.loc[m,"verdict"]="FAIL"
    V.loc[m,"fail_reasons"]=(V.loc[m,"fail_reasons"].astype(str).str.strip(";")+"|"+note)
    V.loc[m,"visual_note"]=note
V.to_csv(RES+"/pixel_vet.csv",index=False)
print(V[V.verdict=="PASS"][["lab","Dcat","Dpix"]].to_string(index=False))
print("PASS after override:",int((V.verdict=="PASS").sum()))
