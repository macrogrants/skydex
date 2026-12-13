import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Frozen screen (RULES 2026-12-13 + Amendment A1): Track S = bycatch-A cuts verbatim;
Track H prefilter H1/H2. Reads work/bulge/varindex only. Writes screen.csv + summary01.txt."""
import glob, numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
WORK=os.path.join(ROOT,"work","muse_bulgevarnew")
fs=sorted(glob.glob(os.path.join(ROOT,"work","bulge","varindex","f?_n2_wfi??.csv")))
cols=["unit","star","in_sample","sin_P","sin_amp","sin_dchi","sin_rchi","point_dchi","ra","dec","mag","sig","nbad","nvis","vchi2","vrange"]
D=pd.concat([pd.read_csv(f,usecols=cols) for f in fs],ignore_index=True)
T99=float(np.nanpercentile(D.vchi2,99)); T999=float(np.nanpercentile(D.vchi2,99.9))
S=(D.sin_dchi>=300)&(D.sin_rchi<=2.5)&((D.sin_dchi-D.point_dchi)>=100)&(D.sin_P<=6.0)&(D.sin_amp>=0.02)&(D.nvis==10)&(D.nbad<=2)
H1=(D.vchi2>T999)&(D.vrange>=0.05)&((D.sin_dchi-D.point_dchi)>=50)
H2=(D.sin_dchi>=150)&(D.sin_dchi<300)&((D.sin_dchi-D.point_dchi)>=50)&(D.sin_amp>=0.02)&(D.sin_rchi<=3.0)
Hpre=(H1|H2)&(D.nvis==10)&(D.nbad<=2)
D["trackS"]=S; D["trackHpre"]=Hpre
out=D[S|Hpre].copy()
out["track"]=["S" if s else "H" for s in out.trackS]
out.to_csv(os.path.join(WORK,"screen.csv"),index=False)
lines=[]
def P(s):
    print(s,flush=True); lines.append(str(s))
P(f"varindex stars={len(D)} units={D.unit.nunique()}")
P(f"vchi2 T99={T99:.3f} T999={T999:.3f}")
P(f"TrackS pass={int(S.sum())} TrackHpre pass={int(Hpre.sum())} (H1={int((H1&(D.nvis==10)&(D.nbad<=2)).sum())} H2={int((H2&(D.nvis==10)&(D.nbad<=2)).sum())}) union={int((S|Hpre).sum())} both={int((S&Hpre).sum())}")
for lab,m in (("S",S),("Hpre",Hpre),("union",S|Hpre)):
    sub=D[m]
    P(f"{lab}: SATRISK mag<17.5={int((sub.mag<17.5).sum())} CLEAN mag>=17.5={int((sub.mag>=17.5).sum())} mag<16={int((sub.mag<16).sum())} units={sub.unit.nunique()}")
P("screen.csv rows=%d"%len(out))
open(os.path.join(WORK,"summary01.txt"),"w").write("\n".join(lines)+"\n")
