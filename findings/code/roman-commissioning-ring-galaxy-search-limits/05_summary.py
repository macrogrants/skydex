import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# visual_classes.csv (code,class,comment) recorded from blind sheets/zooms BEFORE kinds unblinded in this script merge.
V=pd.read_csv("work/muse_ringgal/visual_classes.csv")
T=pd.read_csv("work/muse_ringgal/targets.csv")
P=pd.read_csv("work/muse_ringgal/pixstats.csv")
M=T.merge(P,on=["code"],suffixes=("","_pix")).merge(V,on="code",how="left")
assert M["class"].notna().all(), M[M["class"].isna()]
M["prog"]=M.code.str.split("-").str[1]
M.to_csv("work/muse_ringgal/classifications.csv",index=False)
M[M["class"].isin(["ring_clear","resonance_ring","collisional_candidate"])][["code","ra","dec"]].to_csv("work/muse_ringgal/ringlike.csv",index=False)
def wilson(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/n)/(2*n); h=z*np.sqrt(p*(1-p)/n+z*z/n**2)/den
    return max(0,c-h),min(1,c+h)
lines=["muse_ringgal summary (2026-12-12)"]
CLASSES=["ring_clear","resonance_ring","collisional_candidate","spiral_or_disk","artefact_blend"]
for prog in ["1049","1062","1084"]:
    for kind in ["top","control"]:
        g=M[(M.prog==prog)&(M.kind==kind)]; vc=g["class"].value_counts().to_dict()
        lines.append("%s %s n=%d %s"%(prog,kind,len(g)," ".join("%s=%d"%(c,vc.get(c,0)) for c in CLASSES)))
for cls in ["ring_clear","resonance_ring","collisional_candidate"]:
    tc=int(((M.kind=="top")&(M["class"]==cls)).sum()); cc=int(((M.kind=="control")&(M["class"]==cls)).sum())
    lines.append("%s: top %d/45, controls %d/45"%(cls,tc,cc))
    for k,n,lab in [(tc,45,"top"),(cc,45,"control")]:
        lo,hi=wilson(k,n); lines.append("%s %s rate %.1f%% (95%% Wilson CI %.1f-%.1f%%)"%(cls,lab,100*k/n,100*lo,100*hi))
lines.append("ring-like (clear+resonance+collisional): top %d/45, controls %d/45"%(
    int(((M.kind=="top")&M["class"].isin(["ring_clear","resonance_ring","collisional_candidate"])).sum()),
    int(((M.kind=="control")&M["class"].isin(["ring_clear","resonance_ring","collisional_candidate"])).sum())))
ok=M[M.status=="OK"] if "status" in M else M
lines.append("mirror max |A-A_mirror| = %.3g (pass if <1e-6)"%ok.A_mirror_err.max() if "A_mirror_err" in ok else "mirror: not in pixstats")
lines.append("render failures: %s"%({str(k):int(v) for k,v in M.status.value_counts().to_dict().items()} if "status" in M else "n/a"))
lines.append("mergers overlap (<=10arcsec): top %d, controls %d"%(int(M[M.kind=="top"].is_mergers_overlap.sum()),int(M[M.kind=="control"].is_mergers_overlap.sum())))
try:
    s=pd.read_csv("work/muse_ringgal/inject_scored.csv")
    tp=int(((s.call_clear==1)&(s.kind=="ring")).sum()); fp=int(((s.call_clear==1)&(s.kind=="smooth")).sum())
    lines.append("injection v1 (FAILED design, saturated blobs): ring TP=%d/6 FP=%d/6"%(tp,fp))
except Exception as e: lines.append("injection v1: not scored (%s)"%e)
try:
    s2=pd.read_csv("work/muse_ringgal/inject2_scored.csv")
    tp2=int(((s2.call_clear==1)&(s2.kind=="ring")).sum()); fp2=int(((s2.call_clear==1)&(s2.kind=="smooth")).sum())
    lines.append("injection v2: ring TP=%d/6 FP=%d/6"%(tp2,fp2))
except Exception as e: lines.append("injection v2: not scored (%s)"%e)
# highest ringiness per class for characterisation
if "ringiness" in M:
    lines.append("top ringiness overall: "+"; ".join("%s(%s,%s,%.2f@%.2f)"%(r.code,r.kind,r["class"],r.ringiness,r.ring_peak_r) for _,r in M.sort_values("ringiness",ascending=False).head(10).iterrows()))
open("work/muse_ringgal/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
