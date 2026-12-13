"""Summary counts: class fractions (Wilson 95%), per field/kind, moment characterisation, overlaps.
Reads targets.csv, classifications.csv (visual, recorded from sheet/zoom viewing), pixstats.csv.
usage: 05_summary.py -> work/muse_barredgalaxies/summary.txt"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
def wilson(k,n):
    if n==0: return (np.nan,np.nan,np.nan)
    z=1.959964; p=k/n; den=1+z*z/n; c=(p+z*z/(2*n))/den; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return p,max(0,c-h),min(1,c+h)
T=pd.read_csv("work/muse_barredgalaxies/targets.csv"); C=pd.read_csv("work/muse_barredgalaxies/classifications.csv")
P=pd.read_csv("work/muse_barredgalaxies/pixstats.csv")
D=T.merge(C,on="code",how="left").merge(P,on="code",how="left",suffixes=("","_pix"))
lines=[]
def w(s=""): lines.append(s); print(s,flush=True)
w("muse_barredgalaxies summary (2026-12-12)")
w("targets %d classified %d"%(len(T),D.visual_class.notna().sum()))
try:
    B=json.load(open("work/muse_barredgalaxies/build_summary.json"))
    for b in B: w("parent prog %s: mergers %d -> barredgalaxies %d"%(b["prog"],b["mergers_parent"],b["barredgalaxies_parent"]))
except Exception as e: w("build summary unreadable: %r"%e)
w("\nClass counts by prog x kind:")
ct=pd.crosstab([D.prog,D.kind],D.visual_class,margins=False)
w(ct.to_string())
w("\nClass counts pooled:")
w(D.visual_class.value_counts(dropna=False).to_string())
for kind in ("top","control"):
    sub=D[D.kind==kind]; k=int((sub.visual_class=="bar_clear").sum()); n=int(sub.visual_class.notna().sum())
    p,lo,hi=wilson(k,n); w("bar_clear %s: %d/%d = %.3f (Wilson95 %.3f-%.3f)"%(kind,k,n,p,lo,hi))
    k2=int((sub.visual_class=="bar_weak").sum()); w("  bar_weak %s: %d/%d"%(kind,k2,n))
for prog in ("1049","1062","1084"):
    for kind in ("top","control"):
        sub=D[(D.prog.astype(str)==prog)&(D.kind==kind)]; k=int((sub.visual_class=="bar_clear").sum()); n=int(sub.visual_class.notna().sum())
        p,lo,hi=wilson(k,n); w("bar_clear %s/%s: %d/%d (%.3f-%.3f)"%(prog,kind,k,n,lo,hi))
w("\nTrail flags: artefact_blend by prog/kind:")
w(pd.crosstab([D.prog,D.kind],D.visual_class).to_string() if len(D) else "")
if "trail_flag" in D: w("trail_flag=1 total %d"%int(pd.to_numeric(D.trail_flag,errors="coerce").fillna(0).sum()))
w("\nPixstats render status:"); 
try: w(P.status.value_counts().to_string()); w("mirror max err A: %s"%P.A_mirror_err.max())
except Exception as e: w(str(e))
w("\nClear/weak cases:")
cols=[c for c in ["code","prog","kind","ra","dec","m158","ellipticity","semimajor","r50","visual_class","pa_bar_deg","bar_length_arcsec","single_filter","trail_flag","e_in","pa_in","e_out","pa_out","pa_diff","nvis158","second_filt"] if c in D.columns]
sub=D[D.visual_class.isin(["bar_clear","bar_weak"])]
w(sub[cols].to_string(index=False) if len(sub) else "(none)")
w("\nOverlaps in committed set (10 arcsec): mergers_clear/dustlane/barfrac target positions:")
for c in ["is_mergers_overlap","is_dustlane_overlap","is_barfrac_overlap"]:
    if c in D: w("%s: %d/%d"%(c,int(D[c].sum()) if D[c].dtype==bool else int(pd.to_numeric(D[c],errors="coerce").fillna(0).sum()),len(D)))
D.to_csv("work/muse_barredgalaxies/classified_joined.csv",index=False)
open("work/muse_barredgalaxies/summary.txt","w").write("\n".join(lines)+"\n")
print("wrote summary.txt")
