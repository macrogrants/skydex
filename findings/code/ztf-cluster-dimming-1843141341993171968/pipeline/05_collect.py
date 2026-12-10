#!/usr/bin/env python3
"""Collect API-search results for one queue stem into flat event tables.
Usage: 05_collect.py <out_dir/stem> <prefix>  -> <prefix>_pairs.csv, <prefix>_events.csv"""
import json, glob, sys, pandas as pd
d,pre=sys.argv[1],sys.argv[2]
P=[];E=[]
for f in sorted(glob.glob(d+"/res_*.json")):
    for r in json.load(open(f)):
        P.append(dict(sid=r["sid"],field=r["field"],oid_r=r["oid_r"],oid_g=r["oid_g"],n_r=r["n_r"],n_g=r["n_g"],
                      searched_dn=r["dn"] is not None,searched_up=r["up"] is not None,n_ev_dn=len(r["dn"] or []),n_ev_up=len(r["up"] or [])))
        for s in ("dn","up"):
            for e in (r[s] or []): E.append(dict(sid=r["sid"],field=r["field"],oid_r=r["oid_r"],oid_g=r["oid_g"],sign=s,**e))
P=pd.DataFrame(P); E=pd.DataFrame(E); P.to_csv(pre+"_pairs.csv",index=False); E.to_csv(pre+"_events.csv",index=False)
print("pairs",len(P),"stars",P.sid.nunique(),"| stars with dn event",P[P.n_ev_dn>0].sid.nunique(),"| stars with up event",P[P.n_ev_up>0].sid.nunique())
