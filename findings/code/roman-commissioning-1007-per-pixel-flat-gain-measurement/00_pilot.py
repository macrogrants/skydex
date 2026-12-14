import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_1007flatpix")
import numpy as np, pandas as pd
import pixlib
W="work/muse_1007flatpix"
man=pd.read_csv(f"{W}/sample.csv",dtype={"exp":str})
r=man.sort_values("start").iloc[0]; exp=str(r["exp"]); filt=str(r["filt"]); det="wfi01"
a=pixlib.measure_frame_full(exp,det,filt=filt)
b=pixlib.measure_frame_full(exp,det,filt=filt)
same_u=bool(np.array_equal(a["usable"],b["usable"]))
same_ub=bool(np.array_equal(a["usable_b"],b["usable_b"]))
m=np.isfinite(a["f"])&np.isfinite(b["f"])
maxd=float(np.max(np.abs(a["f"][m]-b["f"][m]))) if m.any() else float("nan")
maxG=float(np.nanmax(np.abs(a["G"]-b["G"]))) if np.isfinite(a["G"]).any() else float("nan")
fr=pd.read_csv("work/muse_1007skyflat/frames_new.csv",dtype={"exp":str})
row=fr[(fr.exp==exp)&(fr.det==det)&(fr.filt==filt)]
rel=[]; nb_ok=False
if len(row)==1:
    pub=row.iloc[0]
    for mine,published in ((a["plane"][0],float(pub["plane_a_njy_as2"])),(a["plane"][1],float(pub["bx_njy_as2"])),(a["plane"][2],float(pub["by_njy_as2"]))):
        rel.append(abs(mine-published)/max(abs(published),1e-30))
    nb_ok=int(a["nblocks"])==int(pub["nblocks"])
plane_ok=len(rel)==3 and max(rel)<1e-6 and nb_ok
ok=same_u and same_ub and a["nblocks"]>=100 and maxd==0.0 and maxG==0.0 and plane_ok
maxrel=max(rel) if rel else float("nan")
lines=[]
lines.append("pilot "+exp+" "+filt+" "+det+" shape="+str(a["shape"])+" nblocks="+str(a["nblocks"])+" frac0=%.4f"%a["frac0"])
lines.append("same_usable=%s same_usable_bright=%s maxabs_df=%s maxabs_dG=%s"%(same_u,same_ub,maxd,maxG))
lines.append("plane mine a=%.10g bx=%.10g by=%.10g vs muse_1007skyflat max_rel=%.3g nblocks_match=%s plane_identity=%s"%(a["plane"][0],a["plane"][1],a["plane"][2],maxrel,nb_ok,plane_ok))
lines.append("status="+("PASS" if ok else "FAIL"))
open(f"{W}/pilot_report.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
if not ok:
    raise SystemExit("pilot FAIL")
