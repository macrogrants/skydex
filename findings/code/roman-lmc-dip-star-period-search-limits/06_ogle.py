#!/usr/bin/env python
import os,sys,re
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="."; W=f"{ROOT}/work/muse_lmcdipperiods"
U=pd.read_csv(f"{W}/stars_unified.csv"); R=pd.read_csv(f"{W}/bls_results.csv"); real=R[R.kind=="real"].set_index("name")
# OGLE4 ecl_ecl.dat parse whitespace: name Imag Vmag Period Epoch depthP depthS
ogle={}
with open(f"{ROOT}/work/lmcvar/ext/ogle4/ecl_ecl.dat") as f:
 for line in f:
  p=line.split()
  if len(p)>=6 and p[0].startswith("OGLE-"):
   try: ogle[p[0]]=float(p[3])
   except: pass
print("ogle ecl rows",len(ogle))
# xm_OGLE4 for positions (lmcvar-built)
xm=pd.read_parquet(f"{ROOT}/work/lmcvar/sel/xm_OGLE4.parquet")
print("xm_OGLE4",xm.shape, xm.vtype.value_counts(dropna=False).head(10).to_dict() if "vtype" in xm else "")
# eclipse_events known strings for B stars
E=pd.read_csv(f"{ROOT}/work/lmcvar/catalogue/eclipse_events.csv")
def unit(ra,dec):
 ra,dec=np.radians(ra),np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
# cone to xm ecl rows period present
xme=xm[xm.vtype.astype(str).str.startswith("ecl")&xm.period.notna()].copy() if "vtype" in xm else xm.iloc[0:0]
print("xm ecl",len(xme))
rows=[]
xmap={}
if len(xme):
 tr=cKDTree(unit(xme.ra.values,xme.dec.values))
 d,j=tr.query(unit(U.ra.values,U.dec.values))
 for i in range(len(U)):
  if d[i]<np.sin(np.radians(0.5/3600)):
   r=xme.iloc[j[i]]; xmap[U.name[i]]=(r["name"],float(r.period),float(np.degrees(np.arcsin(min(d[i],1)))*3600))
print("cone xm matches",len(xmap))
for e in E.itertuples():
 nm=None
 k=str(e.known) if isinstance(e.known,str) else ""
 m=re.search(r"(OGLE-LMC-ECL-\d+)",k)
 if m: nm=m.group(1)
 P_ogle=ogle.get(nm,np.nan) if nm else np.nan
 inx=xmap.get(e.id)
 rows.append(dict(name=e.id,known_str=k,ogle_name=nm,ogle_period=P_ogle,xm_name=(inx[0] if inx else ""),xm_period=(inx[1] if inx else np.nan),xm_sep=(inx[2] if inx else np.nan)))
O=pd.DataFrame(rows)
# Aonly cone
for e in U[U.source=="Aonly"].itertuples():
 inx=xmap.get(e.name)
 O=pd.concat([O,pd.DataFrame([dict(name=e.name,known_str="",ogle_name=(inx[0] if inx else ""),ogle_period=(inx[1] if inx else np.nan),xm_name=(inx[0] if inx else ""),xm_period=(inx[1] if inx else np.nan),xm_sep=(inx[2] if inx else np.nan))])],ignore_index=True)
O["P_ogle_use"]=O.ogle_period.fillna(O.xm_period)
O=O.merge(real[["P","power","SNR_fold","passer","n_conf","n_contra"]].reset_index().rename(columns={"P":"P_bls"}),on="name",how="left")
O["ratio"]=O.P_bls/O.P_ogle_use
O["agree1"]=np.abs(O.ratio-1)<0.02; O["agree2"]=np.abs(O.ratio-2)<0.02; O["agree_half"]=np.abs(O.ratio-0.5)<0.02
O.to_csv(f"{W}/ogle_disposition.csv",index=False)
m=O[O.P_ogle_use.notna()]
print("B stars with OGLE period (xmatch or cone):",len(m))
print("agree within2%:",int(m.agree1.sum()),"2x:",int(m.agree2.sum()),"0.5x:",int(m.agree_half.sum()),"passer among matched:",int(m.passer.sum()),"passer+agree:",int((m.passer&m.agree1).sum()))
print(m[["name","ogle_name","P_ogle_use","P_bls","ratio","power","passer"]].head(30).to_string())
# known blank counts
print("eclipse_events known blank",int(E.known.isna().sum()),"nonblank",int(E.known.notna().sum()))
