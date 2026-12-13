import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
M=pd.read_csv("work/muse_ringgalaxies/classifications.csv")
P=pd.read_csv("work/muse_ringgalaxies/pixstats.csv")
ok=P[P.status=="OK"]
lines=["muse_ringgalaxies summary (2026-12-12)"]
for prog in ["1049","1062","1084"]:
    for kind in ["top","control"]:
        g=M[(M.prog.astype(str)==prog)&(M.kind==kind)]
        vc=g["class"].value_counts().to_dict()
        lines.append("%s %s n=%d %s"%(prog,kind,len(g),vc))
for cls in ["clear_collisional","probable_collisional","resonance_or_spiral_ring"]:
    for kind in ["top","control"]:
        g=M[M.kind==kind]; k=int((g["class"]==cls).sum()); n=len(g)
        lines.append("%s %s: %d/%d"%(cls,kind,k,n))
lines.append("mirror max |A-A_mirror| = %.3g (pass if <1e-6)"%ok.A_mirror_err.max())
lines.append("render failures: %s"%P.status.value_counts().to_dict())
# dedupe vs ringgal inspected positions
def sep(ra1,dec1,ra2,dec2): return 3600*np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.radians(dec1)),dec1-dec2)
try:
    R=pd.read_csv("work/muse_ringgal/targets.csv"); RC=pd.read_csv("work/muse_ringgal/classifications.csv")
    rg=dict(zip(RC.code,RC["class"]))
    ov=[]
    for r in M.itertuples():
        d=np.min(sep(float(r.ra),float(r.dec),R.ra.values,R.dec.values)); j=int(np.argmin(sep(float(r.ra),float(r.dec),R.ra.values,R.dec.values)))
        if d<=10: ov.append((r.code,r.kind,r._4 if hasattr(r,'_4') else '',float(d),R.code.iloc[j],rg.get(R.code.iloc[j],"")))
    lines.append("ringgal overlap <=10arcsec: %d of %d inspected"%(len(ov),len(M)))
    for o in ov: lines.append(" overlap %s (%s) d=%.2f ringgal %s class=%s"%(o[0],o[1],o[3],o[4],o[5]))
except Exception as e:
    lines.append("ringgal overlap: NOT CHECKED (%s)"%e)
open("work/muse_ringgalaxies/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
