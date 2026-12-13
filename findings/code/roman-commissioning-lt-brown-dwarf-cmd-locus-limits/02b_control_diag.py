import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
OUT="work/muse_bdseq/results"
def inbox(c1,c2,c3,c4):
    return (c1>=1.50)&(c2>=-0.80)&(c2<=1.30)&(c3>=-1.30)&(c3<=0.90)&(c4>=-1.80)&(c4<=0.80)
rows=[]
for prog in (1062,1084):
    g=pd.read_csv(f"{OUT}/gaia_controls_{prog}.csv")
    for lab,sub in g.groupby("sample"):
        c1=sub.m_f087_roman.values-sub.m_f158_roman.values; c2=sub.m_f106_roman.values-sub.m_f158_roman.values
        c3=sub.m_f129_roman.values-sub.m_f158_roman.values; c4=sub.m_f158_roman.values-sub.m_f184_roman.values
        fin=np.isfinite(c1)&np.isfinite(c2)&np.isfinite(c3)&np.isfinite(c4)
        bb=inbox(c1,c2,c3,c4)
        bright=int((sub.m_f158_roman.values<18).sum())
        print(f"{prog} {lab} matched={len(sub)} finite_colours={int(fin.sum())} inbox_finite={int((bb&fin).sum())} m158_lt18={bright} C1_med={np.nanmedian(c1):.2f} C2_med={np.nanmedian(c2):.2f} C3_med={np.nanmedian(c3):.2f} C4_med={np.nanmedian(c4):.2f}",flush=True)
        rows.append(dict(prog=prog,sample=lab,matched=len(sub),finite_colours=int(fin.sum()),inbox_finite=int((bb&fin).sum()),m158_lt18=bright))
        if lab=="ultracool_MG14" and len(sub):
            print(pd.DataFrame(dict(ra=sub.ra26.values,dec=sub.dec26.values,m158=sub.m_f158_roman.values,C1=c1,C2=c2,C3=c3,C4=c4,BP_RP=sub.bp_rp.values,MG=sub.MG.values,plx=sub.parallax.values)).to_string(index=False),flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/control_diag.csv",index=False)
print("DONE02b")
