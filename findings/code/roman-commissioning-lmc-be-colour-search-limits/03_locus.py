import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Calibration ONLY (disclosed in RULES): stellar-locus colour percentiles of the
# bright point-like parent sample (no colour cut), and colours of SIMBAD-matched
# known Be*/Em* controls. No candidate box is applied in this script.
import numpy as np, pandas as pd, glob
from scipy.spatial import cKDTree
W="work/muse_lmcbe"
fn=sorted(glob.glob(f"{W}/sample_*.parquet"))[0]; print("sample",fn,flush=True)
S=pd.read_parquet(fn)
FILTS=["f062","f087","f106","f129","f146","f158","f184","f213"]
for f in FILTS:
    S[f"m_{f}"]=31.4-2.5*np.log10(np.where(S[f"f_{f}"]>0,S[f"f_{f}"],np.nan))
    S[f"sn_{f}"]=S[f"f_{f}"]/S[f"e_{f}"]
def C(a,b): return S[f"m_{a}"]-S[f"m_{b}"]
S["c062_158"]=C("f062","f158"); S["c087_158"]=C("f087","f158"); S["c106_158"]=C("f106","f158")
S["c129_158"]=C("f129","f158"); S["c158_184"]=C("f158","f184"); S["c158_213"]=C("f158","f213")
S["c146_213"]=C("f146","f213"); S["c106_184"]=C("f106","f184")
par=(S.in1018==True)&(S.sn_f146>=10)&(S.sn_f158>=10)&(S.sn_f062>=5)&(S.sn_f087>=5)&(S.sn_f106>=5)&(S.sn_f184>=5)&(S.sn_f213>=5)&(S.ext_f146<0.5)&(S.sharp_f146>=0.3)&(S.sharp_f146<=1.3)&(S.m_f158>=17.5)&(S.m_f158<=23)
P=S[par].copy(); print("parent rows",len(P),"of",len(S),flush=True)
cols=["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","c146_213","c106_184"]
qs=[0.01,0.05,0.16,0.5,0.84,0.95,0.99,0.999]
rows=[]
for c in cols:
    v=P[c].dropna(); row=dict(colour=c,n=len(v))
    for q in qs: row[f"p{int(q*1000):03d}"]=float(v.quantile(q))
    rows.append(row); print(c, {k:round(row[k],3) for k in row if k.startswith("p")},flush=True)
pd.DataFrame(rows).to_csv(f"{W}/locus_percentiles.csv",index=False)
P["mbin"]=pd.cut(P.m_f158,[17.5,19,20,21,22,23])
g=P.groupby("mbin",observed=True)[cols].median(); g.to_csv(f"{W}/locus_by_mag.csv")
print(g.round(3).to_string(),flush=True)
blue=P[P.c062_158<0.5]; print("blue (c062_158<0.5) rows",len(blue),flush=True)
rows2=[]
for c in cols:
    v=blue[c].dropna(); r=dict(colour=c,n=len(v))
    for q in qs: r[f"p{int(q*1000):03d}"]=float(v.quantile(q))
    rows2.append(r); print("BLUE",c,{k:round(r[k],3) for k in r if k.startswith("p")},flush=True)
pd.DataFrame(rows2).to_csv(f"{W}/locus_blue_percentiles.csv",index=False)
blue=blue.drop(columns=["mbin"],errors="ignore"); P=P.drop(columns=["mbin"],errors="ignore")
blue.to_parquet(f"{W}/parent_blue.parquet",index=False)
P.to_parquet(f"{W}/parent_all.parquet",index=False)
sim=pd.read_csv(f"{W}/simbad_cone045.csv")
pts=np.c_[S.ra.to_numpy()*np.cos(np.radians(S.dec.to_numpy())),S.dec.to_numpy()]*3600
tree=cKDTree(pts)
qpts=np.c_[sim.ra.to_numpy()*np.cos(np.radians(sim.dec.to_numpy())),sim.dec.to_numpy()]*3600
sd,si=tree.query(qpts,k=1)
sim["sep_as"]=sd; sim["sidx"]=si
m=sim[sim.sep_as<1.0].copy()
hit=S.iloc[m.sidx.values].reset_index(drop=True)
for c in cols+["m_f062","m_f087","m_f106","m_f129","m_f146","m_f158","m_f184","m_f213","sn_f062","sn_f158","sn_f184","sn_f213","in1018","det"]:
    m[c]=hit[c].to_numpy() if c in hit else np.nan
m.to_csv(f"{W}/simbad_matched.csv",index=False)
print("SIMBAD matched <1as:",len(m),"by otype",m.otype.value_counts().to_dict(),flush=True)
sub=m[m.otype.isin(["Be*","Em*"])]
print(sub[["main_id","otype","sp_type","sep_as","in1018","m_f158","c062_158","c087_158","c106_158","c158_184","c158_213"]].to_string(),flush=True)
print("done locus + controls calibration")
