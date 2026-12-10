#!/usr/bin/env python3
"""Comparison sample: Gaia DR3 sources in the same cluster fields that are NOT in the Hunt & Reffert (2023)
member list (any probability), matched to the members in number and G magnitude (0.5 mag bins) per cluster.
Cone per cluster: centre (RA_ICRS, DE_ICRS), radius = clip(2*r50, 0.05, 1.0) deg.  Gaia query thinned with
MOD(random_index, K)=0 server-side (K=16), then sampled client-side with a fixed seed."""
import pandas as pd, numpy as np, sys, os, time
from astroquery.gaia import Gaia
from astropy.table import Table
cl=pd.read_csv("data/sample_clusters.csv"); mem=pd.read_csv("data/sample_members.csv")
allm=set(np.loadtxt("data/hr23_all_member_ids.txt",dtype=np.int64))
cl["rad"]=np.clip(2*cl.r50,0.05,1.0)
os.makedirs("data/nm_raw",exist_ok=True)
CH=40
Gaia.ROW_LIMIT=-1
for i in range(0,len(cl),CH):
    fn=f"data/nm_raw/gaia_{i:05d}.csv"
    if os.path.exists(fn): continue
    c=cl.iloc[i:i+CH]
    up=Table({"cid":c.ID.values.astype("int32"),"cra":c.RA_ICRS.values,"cdec":c.DE_ICRS.values,"crad":c.rad.values})
    q=("SELECT u.cid,g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.bp_rp,g.parallax,g.pmra,g.pmdec FROM tap_upload.up AS u JOIN gaiadr3.gaia_source AS g "
       "ON 1=CONTAINS(POINT(\x27ICRS\x27,g.ra,g.dec),CIRCLE(\x27ICRS\x27,u.cra,u.cdec,u.crad)) "
       "WHERE g.phot_g_mean_mag BETWEEN 13 AND 18 AND MOD(g.random_index,16)=0")
    for att in range(4):
        try:
            t0=time.time(); j=Gaia.launch_job_async(q,upload_resource=up,upload_table_name="up",verbose=False); r=j.get_results().to_pandas()
            assert len(r)<50000, "possible truncation"; r.to_csv(fn,index=False); print(time.strftime("%H:%M:%S"),"chunk",i,"rows",len(r),"t",round(time.time()-t0),flush=True); break
        except Exception as e: print("chunk",i,"err",repr(e)[:300],flush=True); time.sleep(30)
import glob
g=pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/nm_raw/gaia_*.csv"))],ignore_index=True)
g.columns=[c.lower() for c in g.columns]
print("gaia rows",len(g)); g=g[~g.source_id.isin(allm)]; print("after removing HR23 members",len(g))
rng=np.random.default_rng(20261209); out=[]; used=set()
mem["gb"]=np.floor(mem.Gmag*2).astype(int); g["gb"]=np.floor(g.phot_g_mean_mag*2).astype(int)
need=mem.groupby(["ID","gb"]).size()
gg={k:v for k,v in g.groupby(["cid","gb"])}
short=0
for (cid,gb),n in need.items():
    v=gg.get((cid,gb))
    if v is None: short+=n; continue
    v=v[~v.source_id.isin(used)]
    k=min(n,len(v)); short+=n-k
    if k:
        s=v.iloc[rng.choice(len(v),k,replace=False)]; used.update(s.source_id.values); out.append(s)
o=pd.concat(out,ignore_index=True)
o=o.rename(columns={"source_id":"GaiaDR3","ra":"RA_ICRS","dec":"DE_ICRS","phot_g_mean_mag":"Gmag","cid":"ID"}).drop_duplicates("GaiaDR3")
o.to_csv("data/sample_nonmembers.csv",index=False); print("nonmember sample",len(o),"shortfall",short,"clusters",o.ID.nunique())
