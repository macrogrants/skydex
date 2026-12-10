#!/usr/bin/env python3
"""Select the member sample from Hunt & Reffert (2023), VizieR J/A+A/673/A114.
Inputs (downloaded 2026-12-09 from VizieR mirrors with asu-tsv):
  data/hr23_clusters.tsv      full clusters table
  data/hr23_members_sel.tsv   members with Prob>=0.7, 13<=Gmag<=18, DE_ICRS>-28
Selection (fixed before any light curve was pulled):
  cluster: Type == "o" (open cluster; moving groups and globulars excluded),
           7.477 <= logAge50 <= 8.477 (30-300 Myr), CST >= 5 sigma
  member : Prob >= 0.7, 13 <= Gmag <= 18, Dec > -28 deg
"""
import pandas as pd, numpy as np, sys
def rd(p):
    rows=[l.rstrip("\n").split("\t") for l in open(p) if not l.startswith("#") and l.strip()]
    hdr=rows[0]; body=[r for r in rows[3:] if len(r)==len(hdr)]
    return pd.DataFrame(body,columns=hdr).apply(lambda c:c.str.strip())
cl=rd("data/hr23_clusters.tsv"); mb=rd("data/hr23_members_sel.tsv")
for c in ["logAge50","CST","dist50","r50","rt","RA_ICRS","DE_ICRS","N"]: cl[c]=pd.to_numeric(cl[c],errors="coerce")
for c in ["Prob","RA_ICRS","DE_ICRS","Gmag","BP-RP","Plx","pmRA","pmDE","RUWE"]: mb[c]=pd.to_numeric(mb[c],errors="coerce")
print("clusters",len(cl),"types",cl.Type.value_counts().to_dict())
print("members rows",len(mb),"clusters in members",mb.ID.nunique())
sel=cl[(cl.Type=="o")&(cl.logAge50>=np.log10(30e6))&(cl.logAge50<=np.log10(300e6))&(cl.CST>=5)]
print("clusters selected",len(sel))
m=mb.merge(sel[["ID","logAge50","dist50","CST","r50","rt"]],on="ID",suffixes=("","_cl"))
m=m[(m.Prob>=0.7)&(m.Gmag>=13)&(m.Gmag<=18)&(m.DE_ICRS>-28)]
m=m.drop_duplicates("GaiaDR3")
print("members selected",len(m),"in",m.ID.nunique(),"clusters")
print(m.Gmag.describe())
m.to_csv("data/sample_members.csv",index=False)
sel.merge(m.groupby("ID").size().rename("n_sel").reset_index(),on="ID")[["Name","ID","RA_ICRS","DE_ICRS","r50","rt","dist50","logAge50","CST","N","n_sel"]].to_csv("data/sample_clusters.csv",index=False)
