#!/usr/bin/env python3
"""Queue-fed batch job, same search as 04_api_search.py but reading ZTF DR24 light curves by object ID from the
SNAD ZTF DR mirror (db.ztf.snad.space, API v3, release dr24).  That mirror serves the DR24 detections with
catflags == 0, which is exactly the clean-epoch selection used here (checked point by point against the IRSA API on
34 object IDs: same counts, same magnitudes; times are HMJD instead of MJD, which does not change the night index).
Watches <queue_dir>/*.csv (columns sid,field,oid_r,oid_g,dn,up).  Runs until <queue_dir>/STOP exists.
Usage: 04b_snad_search.py <queue_dir> <out_dir> [workers=2] [pairs_per_batch=20] [min_interval_s=0.5]"""
import pandas as pd, numpy as np, requests, time, sys, os, glob, json, gzip, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dipsearch as D
qd,od=sys.argv[1],sys.argv[2]; NW=int(sys.argv[3]) if len(sys.argv)>3 else 2; PPB=int(sys.argv[4]) if len(sys.argv)>4 else 20; GAP=float(sys.argv[5]) if len(sys.argv)>5 else 0.5
URL="https://db.ztf.snad.space/api/v3/data/dr24/oid/full/json"; H={"User-Agent":"astro-research-script/1.0"}
loc=threading.local()
def log(*a): print(time.strftime("%Y-%m-%d %H:%M:%S"),*a,flush=True)
def fetch(oid):
    if not hasattr(loc,"s"): loc.s=requests.Session(); loc.s.headers.update(H)
    for att in range(5):
        try:
            t0=time.time(); r=loc.s.get(URL,params={"oid":oid},timeout=90)
            time.sleep(max(0,GAP-(time.time()-t0)))
            if r.status_code==200:
                j=r.json().get(str(oid))
                if j is None: return "absent"
                return np.array([(p["mjd"],p["mag"]) for p in j["lc"]]).reshape(-1,2)
            if r.status_code==404: return "absent"
            log("bad response",r.status_code,oid)
        except Exception as e: log("fetch error",oid,repr(e)[:120])
        time.sleep(10*(att+1))
    return None
def do_batch(args):
    stem,bi,rows=args; fn=f"{od}/{stem}/res_{bi:05d}.json"
    if os.path.exists(fn): return
    t0=time.time(); res=[]; raw={}
    for x in rows.itertuples():
        a=fetch(int(x.oid_r)); b=fetch(int(x.oid_g))
        if a is None or b is None: log(stem,"batch",bi,"FAILED fetch; batch left for retry"); return
        rec=dict(sid=int(x.sid),field=int(x.field),oid_r=int(x.oid_r),oid_g=int(x.oid_g),n_r=0 if isinstance(a,str) else len(a),n_g=0 if isinstance(b,str) else len(b),dn=None,up=None)
        if not isinstance(a,str) and not isinstance(b,str) and len(a) and len(b):
            raw[str(x.oid_r)]=a.round(5).tolist(); raw[str(x.oid_g)]=b.round(5).tolist()
            if x.dn: rec["dn"]=D.search_pair(a[:,0],a[:,1],b[:,0],b[:,1],1)
            if x.up: rec["up"]=D.search_pair(a[:,0],a[:,1],b[:,0],b[:,1],-1)
        res.append(rec)
    with gzip.open(f"{od}/{stem}/lc_{bi:05d}.json.gz","wt") as f: json.dump(raw,f)
    json.dump(res,open(fn+".tmp","w")); os.rename(fn+".tmp",fn)
    log(stem,"batch",bi,"pairs",len(rows),"hits_dn",sum(1 for r in res if r["dn"]),"hits_up",sum(1 for r in res if r["up"]),"absent",sum(1 for r in res if r["n_r"]==0 or r["n_g"]==0),"t",round(time.time()-t0,1))
log("start pid",os.getpid(),"workers",NW)
done=set()
while not os.path.exists(f"{qd}/STOP"):
    todo=[f for f in sorted(glob.glob(f"{qd}/*.csv")) if f not in done]
    if not todo: time.sleep(30); continue
    f=todo[0]; stem=os.path.basename(f)[:-4]; os.makedirs(f"{od}/{stem}",exist_ok=True)
    t=pd.read_csv(f); nb=(len(t)+PPB-1)//PPB; log("queue file",f,"pairs",len(t),"batches",nb)
    with ThreadPoolExecutor(NW) as ex: list(ex.map(do_batch,[(stem,i,t.iloc[i*PPB:(i+1)*PPB]) for i in range(nb)]))
    miss=[i for i in range(nb) if not os.path.exists(f"{od}/{stem}/res_{i:05d}.json")]
    log("queue file done",f,"missing batches",len(miss))
    if not miss: done.add(f)
    else: time.sleep(60)
log("STOP seen, exiting")
