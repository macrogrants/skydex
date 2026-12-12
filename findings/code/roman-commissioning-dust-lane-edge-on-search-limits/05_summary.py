"""Final classifications (visual, from blind sheets + zooms; recorded here) + summary counts.
usage: 05_summary.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
E="edgeon_nolane"; N="not_edgeon"; A="artefact_blend"; C="dustlane_clear"
cls={}
for code in ["DL-1049-01","DL-1049-02","DL-1049-03","DL-1049-04","DL-1049-06","DL-1049-07","DL-1049-08","DL-1049-09","DL-1049-10","DL-1049-11","DL-1049-13","DL-1049-14","DL-1049-16","DL-1049-17","DL-1049-18","DL-1049-19","DL-1049-20","DL-1049-21","DL-1049-23","DL-1049-25","DL-1049-26","DL-1049-27","DL-1049-29","DL-1049-30"]:
    cls[code]=(E,"edge-on disk, no dark lane splitting the disk at asinh or faint-linear stretch in F158 or second filter (zoom)")
cls["DL-1049-05"]=(N,"pair: elongated galaxy NW plus round compact SE, separated")
for c in ["DL-1049-12","DL-1049-22","DL-1049-24","DL-1049-28"]: cls[c]=(A,"bright-star spikes/trail dominate at centre; no clean edge-on disk")
cls["DL-1049-15"]=(A,"edge-on-like disk with compact companion overlapping its SE tip (blend)")
for code,note in {
 "DL-1062-01":(E,"edge-on disk below separated round companion, no lane (zoom)"),
 "DL-1062-03":(E,"small edge-on disk, no lane (zoom)"),
 "DL-1062-06":(E,"small edge-on disk, no lane (zoom)"),
 "DL-1062-07":(E,"edge-on disk, compact neighbour beyond SE tip separated, no lane (zoom)"),
 "DL-1062-10":(N,"clumpy pair of compact blobs, not a single edge-on disk (zoom)"),
 "DL-1062-11":(E,"long edge-on disk, round neighbour SW separated, no lane (zoom)"),
 "DL-1062-14":(E,"thick edge-on disk, no lane (zoom)"),
 "DL-1062-16":(E,"small edge-on disk, no lane (zoom)"),
 "DL-1062-20":(E,"thick horizontal edge-on disk, no lane (zoom)"),
 "DL-1062-27":(E,"edge-on disk, no lane (zoom)"),
 "DL-1062-28":(E,"small faint edge-on disk, no lane (zoom)"),
 "DL-1062-29":(E,"edge-on disk, no lane (zoom)"),
 "DL-1062-08":(N,"pair alignment: vertical elongated source above, round below, centre between"),
 "DL-1062-15":(N,"bent pair of two elongated sources meeting at centre (zoom)"),
 "DL-1062-18":(N,"clumpy diagonal pair (zoom)"),
 "DL-1062-22":(N,"curved clumpy elongated source with knots (zoom)"),
 "DL-1062-23":(N,"centre between an edge-on-like source W and a clump E"),
 "DL-1062-24":(N,"pair of blobs, catalogue centre between them"),
 "DL-1062-26":(N,"small round/clumpy pair, not edge-on"),
}.items(): cls[code]=note
for c in ["DL-1062-02","DL-1062-04","DL-1062-05","DL-1062-09","DL-1062-12","DL-1062-13","DL-1062-17","DL-1062-19","DL-1062-21","DL-1062-25","DL-1062-30"]:
    cls[c]=(A,"artefact/blend: bright-star spikes/trail, or catalogue centre in the gap between unrelated sources")
for i in range(1,31):
    cls["DL-1084-%02d"%i]=(A,"bright-star trail/spike through or at centre (1084 catalogue segments along trails); no clean edge-on disk in F158 or F106")
assert len(cls)==90, len(cls)
T=pd.read_csv("work/muse_dustlane/targets.csv")
P=pd.read_csv("work/muse_dustlane/pixstats.csv")
M=T.merge(P,on=["code"],suffixes=("","_pix"))
M["class"]=[cls[c][0] for c in M.code]; M["comment"]=[cls[c][1] for c in M.code]
M["prog"]=M.code.str.split("-").str[1]
M.to_csv("work/muse_dustlane/classifications.csv",index=False)
lines=[]
def wilson(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96; den=1+z*z/n; c=(p+z*z/n)/(2*n); h=z*np.sqrt(p*(1-p)/n+z*z/n**2)/den
    return max(0,c-h),min(1,c+h)
lines.append("muse_dustlane summary (2026-12-12)")
for prog in ["1049","1062","1084"]:
    for kind in ["top","control"]:
        g=M[(M.prog==prog)&(M.kind==kind)]
        vc=g["class"].value_counts().to_dict()
        lines.append("%s %s n=%d clear=%d edgeon_nolane=%d not_edgeon=%d artefact=%d"%(
            prog,kind,len(g),vc.get(C,0),vc.get(E,0),vc.get(N,0),vc.get(A,0)))
tc=(M[M.kind=="top"]["class"]==C).sum(); cc=(M[M.kind=="control"]["class"]==C).sum()
lines.append("dustlane_clear: top %d/60, controls %d/30"%(tc,cc))
for k,n,lab in [(tc,60,"top"),(cc,30,"control")]:
    lo,hi=wilson(int(k),n); lines.append("%s clear rate %.1f%% (95%% Wilson CI %.1f-%.1f%%)"%(lab,100*k/n,100*lo,100*hi))
lines.append("mirror max |A-A_mirror| = %.3g (pass if <1e-6)"%M.A_mirror_err.max())
ed=M[M["class"]==E]
lines.append("edgeon_nolane lane_depth: median %.3f, max %.3f (%s)"%(ed.lane_depth.median(),ed.lane_depth.max(),ed.loc[ed.lane_depth.idxmax(),"code"]))
allc=M.sort_values("lane_depth",ascending=False)
lines.append("top lane_depth overall: "+"; ".join("%s(%s,%.2f)"%(r["code"],r["class"],r["lane_depth"]) for _,r in allc.head(8).iterrows()))
lines.append("mergers overlap (<=10arcsec vs clear.csv): top %d, controls %d"%(int(M[(M.kind=='top')].is_mergers_overlap.sum()) if 'is_mergers_overlap' in M else -1,int(M[(M.kind=='control')].is_mergers_overlap.sum()) if 'is_mergers_overlap' in M else -1))
lines.append("filters per stamp: 1049 F158+F062 (no F106), 1062 F158+F106+F062 some, 1084 F158+F106; nvis ranges in pixstats.csv")
for v in ["v1","v2","v3"]:
    s=pd.read_csv("work/muse_dustlane/inject_%s_scored.csv"%v)
    lines.append("injection %s: lane TP=%d/%d FP=%d/%d"%(v,int(((s.call_clear==1)&s.lane).sum()),int(s.lane.sum()),int(((s.call_clear==1)&~s.lane).sum()),int((~s.lane).sum())))
lines.append("PA/length: no dustlane_clear case, so no PA/length recorded (all edge-on cases have lane_pa_stamp/lane_depth in pixstats.csv as characterisation).")
open("work/muse_dustlane/summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
