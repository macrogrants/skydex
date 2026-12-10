#!/usr/bin/env python3
"""Apply the pre-filter to the ztf_objects_dr24 cross-match and write the queue of (g,r) object pairs to fetch.
Usage: 03_build_targets.py <xmatch_dir> <out_targets.csv> <out_summary.json>"""
import pandas as pd, numpy as np, glob, sys, json
sys.path.insert(0,"scripts"); import dipsearch as D
xd,out,summ=sys.argv[1:4]
d=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(xd+"/chunk_*.csv"))],ignore_index=True)
d=d[d.filtercode.isin(["zg","zr"])].drop_duplicates("oid")
d["smad"]=1.4826*d.medianabsdev
thr=np.maximum(D.DEPTH,D.PRE_NSIG*d.smad)
d["p_dn"]=(d.maxmag-d.medianmag)>=thr; d["p_up"]=(d.medianmag-d.minmag)>=thr
r=d[(d.filtercode=="zr")&(d.ngoodobsrel>=D.MIN_N_R)]; g=d[(d.filtercode=="zg")&(d.ngoodobsrel>=D.MIN_N_G)]
p=r.merge(g,on=["sid","field"],suffixes=("_r","_g"))
S=dict(n_matched_any=int(d.sid.nunique()),n_with_gr_pair=int(p.sid.nunique()),n_pairs=int(len(p)))
p["dn"]=p.p_dn_r&p.p_dn_g; p["up"]=p.p_up_r&p.p_up_g
S["n_stars_prefilter_dn"]=int(p[p.dn].sid.nunique()); S["n_stars_prefilter_up"]=int(p[p.up].sid.nunique())
t=p[p.dn|p.up][["sid","field","oid_r","oid_g","ccdid_r","qid_r","ngoodobsrel_r","ngoodobsrel_g","medianmag_r","medianmag_g","dn","up"]]
S["n_pairs_to_fetch"]=int(len(t)); S["n_stars_to_fetch"]=int(t.sid.nunique()); S["n_oids_to_fetch"]=int(len(set(t.oid_r)|set(t.oid_g)))
t.to_csv(out,index=False); p[["sid","field","oid_r","oid_g","ccdid_r","qid_r","ngoodobsrel_r","ngoodobsrel_g","medianmag_r","medianmag_g","dn","up"]].to_csv(out.replace(".csv","_allpairs.csv"),index=False)
json.dump(S,open(summ,"w"),indent=1); print(S)
