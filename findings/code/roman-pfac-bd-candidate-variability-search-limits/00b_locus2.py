import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
s=pd.read_csv("./work/muse_bddvar/results/locus_colours.csv")
s["c087_106"]=s.m_f087-s.m_f106; s["c106_129"]=s.m_f106-s.m_f129; s["c129_158"]=s.m_f129-s.m_f158
def show(mask,label,cols=["rid","ra","dec","m_f087","m_f106","m_f129","m_f158","m_f184","c087_106","c106_129","c129_158","c158_184","c087_184"]):
    print(f"\n{label}: N={int(mask.sum())}")
    if mask.sum(): print(s[mask].sort_values("c087_184",ascending=False)[cols].to_string(index=False))
show(s.c087_106>=1.4,"F087-F106>=1.4 (ucd V1 inverse)")
show((s.c087_106>=1.4)&(s.c129_158<-0.1)&(s.c106_129>0)&(s.c106_129<1.2),"T-like ucd stageA colours")
show((s.c087_106>=1.0)&(s.c087_184>=1.5),"087-106>=1.0 & 087-184>=1.5")
show((s.c087_106>=1.25)&(s.c106_129>=0.35),"L-like 087-106>=1.25 & 106-129>=0.35")
show(s.c087_106>=1.0,"087-106>=1.0")
show(s.c087_106>=0.8,"087-106>=0.8")
for thr in [0.6,0.8,1.0,1.2,1.4]:
    print(f"c087_106>{thr}: {int((s.c087_106>thr).sum())}  c087_184>1.5 & c087_106>{thr}: {int(((s.c087_184>1.5)&(s.c087_106>thr)).sum())}")
# SED smoothness: max adjacent jump
adj=np.abs(np.diff(s[["m_f087","m_f106","m_f129","m_f158","m_f184"]].values,axis=1))
s["max_adj_jump"]=np.nanmax(adj,axis=1)
show((s.c087_184>=1.5)&(s.max_adj_jump<2.0),"087-184>=1.5 & max_adj_jump<2")
print(s[s.c087_184>=1.5][["rid","max_adj_jump","c087_106"]].to_string(index=False))
