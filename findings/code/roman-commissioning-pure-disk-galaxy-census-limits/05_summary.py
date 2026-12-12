"""Merge blind classifications with targets/pixstats; write summary.txt with class counts,
Wilson intervals, highlighted bulgeless_disk systems, mirror sanity.
classifications.csv (code,class,comment) is created by the inspector from the blind sheets.
usage: 05_summary.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
T=pd.read_csv("work/muse_expdisk/targets.csv"); X=pd.read_csv("work/muse_expdisk/pixstats.csv"); C=pd.read_csv("work/muse_expdisk/classifications.csv")
M=T.merge(X,on="code",how="left",suffixes=("","_x")).merge(C,on="code",how="left")
M.to_csv("work/muse_expdisk/classifications_full.csv",index=False)
def wilson(k,n):
    if n==0: return (float("nan"),float("nan"))
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0,c-h),min(1,c+h)
lines=[]
ok=M[M.status=="OK"]
lines.append("class counts (prog x kind):")
for (prog,kind),g in ok.groupby(["prog","kind"]):
    vc=g["class"].value_counts().to_dict(); lines.append("%s %s n=%d %s"%(prog,kind,len(g),vc))
for kind in ["ranked","control"]:
    g=ok[ok.kind==kind]; k=int((g["class"]=="bulgeless_disk").sum()); lo,hi=wilson(k,len(g))
    lines.append("%s bulgeless_disk %d/%d = %.3f [%.3f, %.3f]"%(kind,k,len(g),k/max(len(g),1),lo,hi))
    lines.append("%s Cpix16 median %.3f Cpix40 median %.3f A median %.3f"%(kind,g.Cpix16.median(),g.Cpix40.median(),g.A.median()))
if len(ok): lines.append("mirror max |A-Amirror| = %.3g"%ok.A_mirror_err.max())
lines.append("")
lines.append("HIGHLIGHTED bulgeless_disk (ranked subset first):")
hl=ok[ok["class"]=="bulgeless_disk"].sort_values(["kind","prog","code"],ascending=[True,True,True])
for r in hl.itertuples():
    lines.append("%s %s %s RA %.6f Dec %.6f m158 %.2f colour %s semimajor %.2f r50 %.2f ell %.2f C01 %.3f C02 %.3f Cpix16 %.3f Cpix40 %.3f A %.3f nvis158 %s nvissec %s | %s"%(r.code,r.prog,r.kind,r.ra,r.dec,r.m158,("%.2f"%r.colour) if pd.notna(r.colour) else "nan",r.semimajor,r.r50,r.ellipticity,r.C01,r.C02,r.Cpix16,r.Cpix40,r.A,r.nvis158,r.nvissec,r.comment if isinstance(r.comment,str) else ""))
lines.append("")
lines.append("ALL classified:")
for _,r in ok.sort_values("code").iterrows():
    lines.append("%s %s %s %s Cpix16=%.3f A=%.3f m158=%.2f semi=%.2f ell=%.2f"%(r["code"],r["prog"],r["kind"],r["class"],r["Cpix16"],r["A"],r["m158"],r["semimajor"],r["ellipticity"]))
open("work/muse_expdisk/summary.txt","w").write("\n".join(lines)+"\n"); print("\n".join(lines))
