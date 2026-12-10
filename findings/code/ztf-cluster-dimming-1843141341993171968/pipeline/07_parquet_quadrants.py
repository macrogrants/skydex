#!/usr/bin/env python3
"""Field-star control + injection test on ZTF DR24 bulk light-curve files (one parquet per field/CCD/quadrant/filter).
For each (field, ccd, qid) in the list, read the g and r files (needed columns only), pair r and g objects within
1.5 arcsec, and run exactly the same pre-filter + dipsearch on every pair with 13 <= median r <= 18, for members and
non-members alike.  A fixed-seed random subset of non-member pairs also gets a synthetic dip injected into ALL
epochs before the pre-filter (so injections pass through the whole pipeline).
Usage: 07_parquet_quadrants.py <quadrant_list.csv> <member_pairs.csv> <out_dir> [inj_frac=0.05]"""
import sys, os, time, json, numpy as np, pandas as pd, fsspec, pyarrow.parquet as pq
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dipsearch as D
ql,mp,od=sys.argv[1:4]; INJ=float(sys.argv[4]) if len(sys.argv)>4 else 0.05
os.makedirs(od,exist_ok=True)
memb=set(pd.read_csv(mp).oid_r.values)
import aiohttp
H={"User-Agent":"astro-research-script/1.0"}; fs=fsspec.filesystem("https",headers=H,client_kwargs={"timeout":aiohttp.ClientTimeout(total=None,sock_connect=60,sock_read=180)})
COLS=["objectid","objra","objdec","nepochs","hmjd","mag","catflags"]
def log(*a): print(time.strftime("%Y-%m-%d %H:%M:%S"),*a,flush=True)
def load(field,ccd,q,b):
    u=f"https://irsa.ipac.caltech.edu/data/ZTF/lc/lc_dr24/{field//1000}/field{field:06d}/ztf_{field:06d}_z{b}_c{ccd:02d}_q{q}_dr24.parquet"
    for att in range(4):
        try:
            with fs.open(u,block_size=8*1024*1024,cache_type="readahead") as f:
                t=pq.read_table(f,columns=COLS,pre_buffer=False,use_threads=False)   # one connection, sequential ranges
            out={c:t[c].combine_chunks() for c in COLS}
            off=out["hmjd"].offsets.to_numpy()
            return dict(oid=out["objectid"].to_numpy(),ra=out["objra"].to_numpy(),dec=out["objdec"].to_numpy(),off=off,
                        t=out["hmjd"].values.to_numpy(),m=out["mag"].values.to_numpy(),f=out["catflags"].values.to_numpy())
        except FileNotFoundError: return None
        except Exception as e: log("load err",u,repr(e)[:150]); time.sleep(20*(att+1))
    return "ERR"
Q=pd.read_csv(ql)
for x in Q.itertuples():
    tag=f"{x.field:06d}_c{x.ccdid:02d}_q{x.qid}"; fn=f"{od}/{tag}.json"
    if os.path.exists(fn): continue
    if os.path.exists(od+"/STOP"): log("STOP seen"); break
    t0=time.time(); R=load(x.field,x.ccdid,x.qid,"r"); G=load(x.field,x.ccdid,x.qid,"g")
    if R is None or G is None or R=="ERR" or G=="ERR": log(tag,"missing/failed file",type(R).__name__,type(G).__name__); continue
    t1=time.time()
    cd=np.cos(np.deg2rad(np.median(R["dec"])))
    tr=cKDTree(np.c_[G["ra"]*cd,G["dec"]]); dist,idx=tr.query(np.c_[R["ra"]*cd,R["dec"]],distance_upper_bound=1.5/3600)
    rng=np.random.default_rng(x.field*1000+x.ccdid*10+x.qid)
    rows=[];ev=[];inj=[]
    for i in np.nonzero(np.isfinite(dist))[0]:
        j=idx[i]; a,b=R["off"][i],R["off"][i+1]; c,d=G["off"][j],G["off"][j+1]
        fr=R["f"][a:b]; fg=G["f"][c:d]; kr=(fr&32768)==0; kg=(fg&32768)==0   # same server-side mask as the API path
        if kr.sum()<D.MIN_N_R or kg.sum()<D.MIN_N_G: continue
        tR=R["t"][a:b][kr]; mR=R["m"][a:b][kr].astype(float); cR=fr[kr]==0
        tG=G["t"][c:d][kg]; mG=G["m"][c:d][kg].astype(float); cG=fg[kg]==0
        if cR.sum()<D.MIN_N_R or cG.sum()<D.MIN_N_G: continue
        med=float(np.median(mR))
        if not (13<=med<=18): continue
        ism=int(R["oid"][i]) in memb
        def run(mR_,mG_):
            a1,a2,a3=D.prefilter_stats(mR_); b1,b2,b3=D.prefilter_stats(mG_)
            rd,ru=D.prefilter_pass(a1,a2,a3); gd,gu=D.prefilter_pass(b1,b2,b3)
            pd_,pu_=rd and gd, ru and gu
            ed=D.search_pair(tR[cR],mR_[cR],tG[cG],mG_[cG],1) if pd_ else []
            eu=D.search_pair(tR[cR],mR_[cR],tG[cG],mG_[cG],-1) if pu_ else []
            return pd_,pu_,ed or [],eu or []
        pd_,pu_,ed,eu=run(mR,mG)
        rows.append((int(R["oid"][i]),int(G["oid"][j]),round(med,3),int(cR.sum()),int(cG.sum()),ism,int(pd_),int(pu_),len(ed),len(eu)))
        for s,E in (("dn",ed),("up",eu)):
            for e in E: ev.append(dict(oid_r=int(R["oid"][i]),oid_g=int(G["oid"][j]),ra=float(R["ra"][i]),dec=float(R["dec"][i]),member=ism,sign=s,**e))
        if (not ism) and not ed and rng.random()<INJ:
            depth=float(np.exp(rng.uniform(np.log(0.2),np.log(2.0)))); fwhm=float(np.exp(rng.uniform(np.log(5),np.log(300))))
            tc=float(rng.uniform(tR.min(),tR.max())); sg=fwhm/2.355
            p2,_,e2,_=run(mR+depth*np.exp(-0.5*((tR-tc)/sg)**2),mG+1.35*depth*np.exp(-0.5*((tG-tc)/sg)**2))
            hit=any((e["t0"]<=tc+fwhm) and (e["t1"]>=tc-fwhm) for e in e2)
            inj.append((round(med,3),round(depth,3),round(fwhm,1),round(tc,1),int(p2),int(hit)))
    json.dump(dict(tag=tag,field=int(x.field),ccd=int(x.ccdid),qid=int(x.qid),n_r=len(R["oid"]),n_g=len(G["oid"]),
                   cols=["oid_r","oid_g","med_r","n_r","n_g","member","pre_dn","pre_up","n_ev_dn","n_ev_up"],rows=rows,events=ev,
                   inj_cols=["med_r","depth_r","fwhm","tc","pre_dn","recovered"],inj=inj),open(fn+".tmp","w"))
    os.rename(fn+".tmp",fn)
    r=np.array([[q[5],q[6],q[7],q[8]>0,q[9]>0] for q in rows]) if rows else np.zeros((0,5))
    log(tag,"pairs",len(rows),"members",int(r[:,0].sum()),"pre_dn",int(r[:,1].sum()),"pre_up",int(r[:,2].sum()),"ev_dn",int(r[:,3].sum()),"ev_up",int(r[:,4].sum()),
        "inj",len(inj),"rec",sum(q[5] for q in inj),"dl_s",round(t1-t0),"cpu_s",round(time.time()-t1))
log("list done")
