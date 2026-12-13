import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import pandas as pd
p=pd.read_csv("work/muse_gaiadr4ucool/results/preliminary_passers.csv")
out=pd.DataFrame({"label":p.source_id.astype(str),"ra":p.romx_ra,"dec":p.romx_dec})
out.to_csv("work/muse_gaiadr4ucool/results/finalist_input.csv",index=False)
print(len(out))
