import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build the PN parent sample from the EXISTING muse_lmcbe matched catalogue for
# 1006 pointing visit 01001001 idx 047 (read-only reuse; provenance in RULES).
# Calibration only: locus percentiles + SIMBAD-matched control colours/stages.
# NO colour box is applied in this script (box frozen in RULES.md afterwards).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"
SRC=f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet"
S=pd.read_parquet(SRC)
print("sample rows",len(S),"cols",list(S.columns),flush=True)
print("in1018 counts",S.in1018.value_counts(dropna=False).to_dict(),flush=True)
print("ext_f146 value counts",S.ext_f146.value_counts(dropna=False).head().to_dict(),flush=True)
print("sharp_f146 percentiles",np.nanpercentile(S.sharp_f146,[1,5,50,95,99]).round(3),flush=True)
FILTS=["f062","f087","f106","f129","f146","f158","f184","f213"]
for f in FILTS:
    S[f"m_{f}"]=31.4-2.5*np.log10(np.where(S[f"f_{f}"]>0,S[f"f_{f}"],np.nan))
    S[f"sn_{f}"]=S[f"f_{f}"]/S[f"e_{f}"]
def C(a,b): return S[f"m_{a}"]-S[f"m_{b}"]
S["c062_158"]=C("f062","f158"); S["c087_158"]=C("f087","f158"); S["c106_158"]=C("f106","f158")
S["c129_158"]=C("f129","f158"); S["c158_184"]=C("f158","f184"); S["c158_213"]=C("f158","f213")
for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f158","f184"),("f158","f213")]:
    S[f"ec{a[1:]}_{b[1:]}"]=1.0857*np.sqrt((S[f"e_{a}"]/S[f"f_{a}"])**2+(S[f"e_{b}"]/S[f"f_{b}"])**2)
par=(S.in1018==True)&(S.sn_f146>=10)&(S.sn_f158>=10)&(S.sn_f062>=5)&(S.sn_f087>=5)&(S.sn_f106>=5)&(S.sn_f129>=5)&(S.sn_f184>=5)&(S.sn_f213>=5)&(S.sharp_f146>=0.2)&(S.sharp_f146<=1.6)&(S.m_f158>=17.5)&(S.m_f158<=23)
S["in_parent"]=par
P=S[par].copy(); print("parent rows",len(P),"of",len(S),flush=True)
cols=["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213"]
qs=[0.01,0.05,0.16,0.5,0.84,0.95,0.99]
rows=[]
for c in cols:
    v=P[c].dropna(); row=dict(colour=c,n=len(v))
    for q in qs: row[f"p{int(q*1000):03d}"]=float(v.quantile(q))
    rows.append(row); print(c,{k:round(row[k],3) for k in row if k.startswith("p")},flush=True)
pd.DataFrame(rows).to_csv(f"{W}/locus_percentiles.csv",index=False)
keep=["ra","dec","det","x_psf","y_psf","sharp_f146","ext_f146","r50_f146","in1018","in_parent"]+[f"f_{f}" for f in FILTS]+[f"e_{f}" for f in FILTS]+[f"m_{f}" for f in FILTS]+[f"sn_{f}" for f in FILTS]+cols+[c for c in S.columns if c.startswith("ec")]
P[keep].to_parquet(f"{W}/parent_all.parquet",index=False)
print("wrote parent_all.parquet reduced cols",len(keep),flush=True)
sim=pd.read_csv(f"{W}/simbad_cone045.csv"); print("cone rows",len(sim),sim.otype.value_counts().to_dict(),flush=True)
pts=np.c_[S.ra.to_numpy()*np.cos(np.radians(S.dec.to_numpy())),S.dec.to_numpy()]*3600
tree=cKDTree(pts)
qpts=np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600
sd,si=tree.query(qpts,k=1); sim["sep_as"]=sd; sim["sidx"]=si
m=sim[sim.sep_as<1.0].copy(); hit=S.iloc[m.sidx.values].reset_index(drop=True)
for c in cols+["m_f062","m_f087","m_f106","m_f129","m_f146","m_f158","m_f184","m_f213","sn_f062","sn_f158","sn_f184","sn_f213","in1018","in_parent","det","sharp_f146","ext_f146","r50_f146","ec062_158","ec158_213","ec158_184"]:
    m[c]=hit[c].to_numpy() if c in hit else np.nan
m.to_csv(f"{W}/simbad_matched.csv",index=False)
print("SIMBAD matched <1as:",len(m),"by otype",m.otype.value_counts().to_dict(),flush=True)
for ot in ["PN","HII","Be*","Em*","WR"]:
    sub=m[m.otype==ot]
    if len(sub):
        print(f"== {ot} n={len(sub)} in1018={int((sub.in1018==True).sum())} in_parent={int((sub.in_parent==True).sum())}",flush=True)
        print(sub[["main_id","sep_as","in1018","in_parent","m_f158","c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","sharp_f146","ext_f146","r50_f146"]].to_string(),flush=True)
print("done parent + controls calibration (no box applied)")
