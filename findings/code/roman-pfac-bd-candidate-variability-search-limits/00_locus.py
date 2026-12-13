import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT="."
s=pd.read_csv(f"{ROOT}/work/muse_deepvar/results/sample.csv")
def mag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
for f in ["f087","f106","f129","f158","f184"]:
    s["m_"+f]=mag(s["f_"+f].values)
# colours: positive = red (faint in blue)
s["c087_184"]=s.m_f087-s.m_f184
s["c087_158"]=s.m_f087-s.m_f158
s["c106_184"]=s.m_f106-s.m_f184
s["c129_184"]=s.m_f129-s.m_f184
s["c158_184"]=s.m_f158-s.m_f184
s["c087_129"]=s.m_f087-s.m_f129
s["c106_158"]=s.m_f106-s.m_f158
cols=["m_f087","m_f106","m_f129","m_f158","m_f184","c087_184","c087_158","c106_184","c129_184","c158_184","c087_129","c106_158"]
print(s[cols].describe(percentiles=[.01,.05,.25,.5,.75,.9,.95,.98,.99,.995]).T.to_string())
print("\nfinite counts")
print(s[cols].count().to_string())
print("\nnrow per filt medians")
print(s[[c for c in s.columns if c.startswith("nrow_")]].describe().T.to_string())
# flux positivity / detection in each filter: median flux >0 ?
for f in ["f087","f106","f129","f158","f184"]:
    print(f, "flux>0 frac", float((s["f_"+f]>0).mean()), "nrow>=5 frac", float((s["nrow_"+f]>=5).mean()))
# 2D counts for candidate boxes (colour/mag only)
def count(mask,label):
    print(f"{label}: N={int(mask.sum())} ({mask.mean()*100:.2f}%)")
    if mask.sum():
        sub=s[mask]
        print("  m158 med %.2f range %.2f-%.2f; c087_184 med %.2f"%(sub.m_f158.median(),sub.m_f158.min(),sub.m_f158.max(),sub.c087_184.median()))
for thr in [1.5,2.0,2.5,3.0,3.5]:
    count(s.c087_184>thr, f"c087_184>{thr}")
for thr in [1.0,1.5,2.0]:
    count(s.c158_184>thr, f"c158_184>{thr}")
for thr in [1.5,2.0,2.5]:
    count(s.c106_184>thr, f"c106_184>{thr}")
# stars detected in all 5?
all5 = (s[["nrow_f087","nrow_f106","nrow_f129","nrow_f158","nrow_f184"]]>=5).all(axis=1)
print("all5 nrow>=5", int(all5.sum()))
for thr in [2.0,2.5,3.0]:
    count(all5 & (s.c087_184>thr), f"all5 & c087_184>{thr}")
# distribution by m158 bins of reddest
print("\nreddest 40 by c087_184 (colour/mag only)")
print(s.sort_values("c087_184",ascending=False)[["rid","ra","dec","m_f087","m_f106","m_f129","m_f158","m_f184","c087_184","c158_184","ext_f158","nn"]].head(40).to_string(index=False))
s.to_csv(f"{ROOT}/work/muse_bddvar/results/locus_colours.csv",index=False)
# coverage from deepvar lc_coverage
cov=pd.read_csv(f"{ROOT}/work/muse_deepvar/results/lc_coverage.csv")
print("\ncoverage join: searchable in sample", int(cov.searchable.sum()), "of", len(cov))
print(cov.describe().T.to_string())
