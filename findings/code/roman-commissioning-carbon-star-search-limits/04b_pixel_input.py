"""Apply frozen pixel contingency: per field >250 passers => top 250 by summed
required-colour significance among SN158>=20. No truncation if <=250."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd
D=pd.read_csv("work/muse_carbonstars/candidates_carbon.csv",dtype={"prog":str})
def sig(r):
    s=0.0
    for a,b in [("f087","f158"),("f106","f158"),("f062","f158")]:
        if f"m_{a}" in r and f"me_{a}" in r:
            ce=np.sqrt(r[f"me_{a}"]**2+r["me_f158"]**2); c=r[f"m_{a}"]-r[f"m_f158"]
            if np.isfinite(c) and np.isfinite(ce) and ce>0: s+=abs(c)/ce
    return s
D["colour_sig"]=D.apply(sig,axis=1)
out=[]; log=[]
for prog,g in D.groupby("prog"):
    log.append(f"{prog}: {len(g)} frozen passers")
    if len(g)>250:
        gg=g[g.sn_f158>=20].nlargest(250,"colour_sig")
        log.append(f"  >250: pixel subset top250 by colour_sig among sn_f158>=20 ({len(gg)} rows)")
        out.append(gg)
    else: out.append(g)
O=pd.concat(out,ignore_index=True) if out else D
O.to_csv("work/muse_carbonstars/pixel_input_carbon.csv",index=False)
open("work/muse_carbonstars/pixel_input_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log)); print("pixel input rows",len(O))
