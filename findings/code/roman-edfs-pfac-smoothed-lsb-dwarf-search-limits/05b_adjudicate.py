import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
pix=pd.read_csv("work/muse_smoothdwarfs/results/pixel_classifications.csv",dtype={"prog":str})
pix["class_op05"]=pix["class_op"]
sf=pd.read_csv("work/muse_smoothdwarfs/results/second_filter.csv",dtype={"prog":str}) if os.path.exists("work/muse_smoothdwarfs/results/second_filter.csv") else pd.DataFrame()
sfmap=dict(zip(sf.sid,sf.C5_pass)) if len(sf) else {}
changed=[]
for i,r in pix.iterrows():
    if r.class_op!="D": continue
    core = (r.nat_r0_055>=1000) and (r.nat_r055_1<=0.05*r.nat_r0_055) and (r.nat_r1_3<=0.05*r.nat_r0_055)
    if core:
        new="G" if sfmap.get(r.sid,False) else "A"
        pix.loc[i,"class_op"]=new; changed.append((r.sid,"D",new,float(r.nat_r0_055),float(r.nat_r1_3)))
pix.to_csv("work/muse_smoothdwarfs/results/pixel_classifications.csv",index=False)
print("changed:",changed)
print(pix.class_op.value_counts().to_string())
