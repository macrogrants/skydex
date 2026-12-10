#!/usr/bin/env python3
"""NEOWISE-R single-exposure photometry (IRSA TAP, neowiser_p1bs_psd) within 3 arcsec, binned per visit (~6 months apart).
Independent-survey look at a ZTF event.  Usage: 12_neowise.py <label> <ra> <dec> <t0> <t1> [outdir=vet]"""
import sys, io, requests, pandas as pd, numpy as np
lab,ra,dec,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); od=sys.argv[6] if len(sys.argv)>6 else "vet"
q=(f"SELECT ra,dec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,w1rchi2,qual_frame,cc_flags,saa_sep,moon_masked FROM neowiser_p1bs_psd "
   f"WHERE CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{3/3600}))=1")
r=requests.post("https://irsa.ipac.caltech.edu/TAP/sync",data={"QUERY":q,"FORMAT":"csv"},headers={"User-Agent":"astro-research-script/1.0"},timeout=600); r.raise_for_status()
d=pd.read_csv(io.StringIO(r.text)); d.to_csv(f"{od}/{lab}_neowise_raw.csv",index=False)
d=d[(d.qual_frame>0)&d.w1mpro.notna()&d.w1sigmpro.notna()].sort_values("mjd")
d["visit"]=(d.mjd.diff().fillna(0)>30).cumsum()
v=d.groupby("visit").agg(mjd=("mjd","mean"),mjd_min=("mjd","min"),mjd_max=("mjd","max"),n=("w1mpro","size"),w1=("w1mpro","median"),w1_sd=("w1mpro","std"),w2=("w2mpro","median")).reset_index()
v["w1_err"]=v.w1_sd/np.sqrt(v.n); v["in_event"]=(v.mjd_max>=t0)&(v.mjd_min<=t1)
b=v[~v.in_event].w1.median(); v["dW1"]=v.w1-b; v["dW2"]=v.w2-v[~v.in_event].w2.median()
v.to_csv(f"{od}/{lab}_neowise_visits.csv",index=False); print(len(d),"exposures"); print(v.round(3).to_string())
