#!/usr/bin/env python3
"""Queue-fed batch job: fetch ZTF DR light curves by object ID from the IRSA light-curve API and run dipsearch.
Watches <queue_dir>/*.csv (columns sid,field,oid_r,oid_g,dn,up); each file is processed in batches and its
results go to <out_dir>/<queue file stem>/.  Runs until a file named STOP appears in <queue_dir>.
Usage: 04_api_search.py <queue_dir> <out_dir> [workers=3] [pairs_per_request=10]"""
import pandas as pd, numpy as np, requests, io, time, sys, os, glob, json, gzip
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dipsearch as D
qd,od=sys.argv[1],sys.argv[2]; NW=int(sys.argv[3]) if len(sys.argv)>3 else 3; PPR=int(sys.argv[4]) if len(sys.argv)>4 else 10
URL="https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"; H={"User-Agent":"astro-research-script/1.0"}
def log(*a): print(time.strftime("%Y-%m-%d %H:%M:%S"),*a,flush=True)
def fetch(ids):
    for att in range(6):
        try:
            r=requests.post(URL,data=[("ID",str(i)) for i in ids]+[("FORMAT","csv"),("BAD_CATFLAGS_MASK","32768")],headers=H,timeout=600)
            if r.status_code==200 and r.text.startswith("oid,"): return r.text
            log("bad response",r.status_code,r.text[:120].replace("\n"," "))
        except Exception as e: log("fetch error",repr(e)[:150])
        time.sleep(15*(att+1))
    return None
def do_batch(args):
    stem,bi,rows=args
    bdir=f"{od}/{stem}"; fn=f"{bdir}/res_{bi:05d}.json"
    if os.path.exists(fn): return 0
    ids=sorted(set(rows.oid_r)|set(rows.oid_g)); t0=time.time()
    txt=fetch(ids)
    if txt is None:
        log(stem,"batch",bi,"FAILED (kept out of results; will retry on restart)"); return 0
    with gzip.open(f"{bdir}/lc_{bi:05d}.csv.gz","wt") as f: f.write(txt)
    lc=pd.read_csv(io.StringIO(txt),usecols=["oid","mjd","mag","magerr","catflags","filtercode"])
    lc=lc[lc.catflags==0]; G={k:v for k,v in lc.groupby("oid")}
    res=[]
    for x in rows.itertuples():
        a=G.get(x.oid_r); b=G.get(x.oid_g)
        rec=dict(sid=int(x.sid),field=int(x.field),oid_r=int(x.oid_r),oid_g=int(x.oid_g),n_r=0 if a is None else len(a),n_g=0 if b is None else len(b),dn=None,up=None)
        if a is not None and b is not None:
            if x.dn: rec["dn"]=D.search_pair(a.mjd.values,a.mag.values,b.mjd.values,b.mag.values,1)
            if x.up: rec["up"]=D.search_pair(a.mjd.values,a.mag.values,b.mjd.values,b.mag.values,-1)
        res.append(rec)
    json.dump(res,open(fn+".tmp","w")); os.rename(fn+".tmp",fn)
    nd=sum(1 for r in res if r["dn"]); nu=sum(1 for r in res if r["up"])
    log(stem,"batch",bi,"pairs",len(rows),"oids",len(ids),"rows",len(lc),"hits_dn",nd,"hits_up",nu,"t",round(time.time()-t0,1))
    return len(rows)
log("start pid",os.getpid(),"workers",NW)
done=set()
while not os.path.exists(f"{qd}/STOP"):
    todo=[f for f in sorted(glob.glob(f"{qd}/*.csv")) if f not in done]
    if not todo: time.sleep(30); continue
    f=todo[0]; stem=os.path.basename(f)[:-4]; os.makedirs(f"{od}/{stem}",exist_ok=True)
    t=pd.read_csv(f); nb=(len(t)+PPR-1)//PPR; log("queue file",f,"pairs",len(t),"batches",nb)
    with ThreadPoolExecutor(NW) as ex:
        list(ex.map(do_batch,[(stem,i,t.iloc[i*PPR:(i+1)*PPR]) for i in range(nb)]))
    miss=[i for i in range(nb) if not os.path.exists(f"{od}/{stem}/res_{i:05d}.json")]
    log("queue file done",f,"missing batches",len(miss))
    if not miss: done.add(f)
    else: time.sleep(60)
log("STOP seen, exiting")
