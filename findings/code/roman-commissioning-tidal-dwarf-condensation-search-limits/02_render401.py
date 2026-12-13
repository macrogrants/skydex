"""Render 401x401 px (22.06 arcsec) parent-centred F158 (+F106 where covering)
L3 coadd stamps for the 15 parents, PR741 procedure (up to 3 visits,
median-subtracted, inverse-variance combined), sequential 1 worker.
Cell/x/y from work/muse_mergers/classifications.csv (legacy_code).
Outputs work/muse_tidaldwarfs/stamps401/<parent_id>.npz, render_log.csv"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_tidaldwarfs")
import photlib as P
HALF=200; MAXVIS=3
PA=pd.read_csv("work/muse_tidaldwarfs/parents.csv",dtype={"prog":str})
CL=pd.read_csv("work/muse_mergers/classifications.csv")
clmap={r.code:r for r in CL.itertuples()}
def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    PS=0.055/3600.0
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    m["family"]=fam; return m[m.family=="L"]
def meta_map(prog,cells_index):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells_index)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}
cells_by_prog={p:load_cells(p) for p in ["1049","1062","1084"]}
meta_by_prog={p:meta_map(p,cells_by_prog[p].index) for p in cells_by_prog}
cat_cache={}
def visits_for(prog,cell,x,y,filt):
    ck=(prog,cell)
    if ck not in cat_cache:
        d=pd.read_parquet("work/highz/cat/%s/%s.parquet"%(prog,cell),columns=["x_centroid","y_centroid","visit","filt"])
        d["visit"]=d.visit.astype(str); d["filt"]=d.filt.astype(str).str.lower(); cat_cache[ck]=d
    d=cat_cache[ck]; d=d[d.filt==filt]
    if len(d)==0: return []
    dist=np.hypot(d.x_centroid.values-x,d.y_centroid.values-y); ok=d[dist<=9.0]; out=[]
    for v in sorted(ok.visit.unique()):
        mm=meta_by_prog[prog].get((cell,v,filt))
        if mm is not None: out.append((str(v),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)))
    out.sort(key=lambda t:-t[1]); return out[:MAXVIS]
def cut_one(key,x,y):
    try:
        xi,yi=int(round(x)),int(round(y)); arr,ya=P.read_rows(key,yi-HALF,yi+HALF)
        st=np.full((2*HALF+1,2*HALF+1),np.nan,"f4"); xa,xb=max(0,xi-HALF),min(P.NX-1,xi+HALF)
        st[ya-(yi-HALF):ya-(yi-HALF)+arr.shape[0],xa-(xi-HALF):xb-(xi-HALF)+1]=arr[:,xa:xb+1]
        return st
    except Exception as e:
        print("cut fail",key,repr(e)[:120],flush=True); return None
def combine(cuts):
    arrs=[c-np.nanmedian(c) for c in cuts if c is not None and np.isfinite(c).mean()>0.5]
    if not arrs: return None,0
    cube=np.array(arrs); sig=np.array([1.4826*np.nanmedian(np.abs(a)) for a in arrs])
    sig[sig<=0]=np.nanmedian(sig[sig>0]) if np.any(sig>0) else 1.0
    w=(1.0/sig**2)[:,None,None]*np.isfinite(cube)
    with np.errstate(invalid="ignore",divide="ignore"):
        out=np.nansum(cube*w,axis=0)/np.where(w.sum(axis=0)>0,w.sum(axis=0),np.nan)
    return out.astype("f4"),len(arrs)
rows=[]
for r in PA.itertuples():
    leg=r.legacy_code; c=clmap[leg]; prog=str(r.prog); cell=str(c.cell); x=float(c.x); y=float(c.y)
    jobs=[]; labels=[]
    for filt in ("f158","f106"):
        vs=visits_for(prog,cell,x,y,filt)
        if not vs:
            cand=[(str(vv),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)) for (cc,vv,ff),mm in meta_by_prog[prog].items() if cc==cell and ff==filt]
            cand.sort(key=lambda t:-t[1]); vs=cand[:MAXVIS]
        for v,ex,key in vs: jobs.append((key,x,y)); labels.append(filt)
    cuts=[cut_one(k,xx,yy) for k,xx,yy in jobs]
    per={}
    for filt,cu in zip(labels,cuts):
        if cu is not None: per.setdefault(filt,[]).append(cu)
    out={}; nvis={}
    for filt,cs in per.items():
        comb,n=combine(cs)
        if comb is not None: out["s_"+filt]=comb; out["n_"+filt]=np.array(n); nvis[filt]=n
    if "s_f158" not in out:
        rows.append(dict(parent_id=r.parent_id,prog=prog,status="NO_STAMP",cell=cell,nvis158=0,nvis106=0)); print(r.parent_id,"NO_STAMP",flush=True); continue
    np.savez_compressed("work/muse_tidaldwarfs/stamps401/%s.npz"%r.parent_id,**out)
    rows.append(dict(parent_id=r.parent_id,prog=prog,status="OK",cell=cell,x=x,y=y,nvis158=nvis.get("f158",0),nvis106=nvis.get("f106",0)))
    print(r.parent_id,prog,"n158",nvis.get("f158",0),"n106",nvis.get("f106",0),flush=True)
pd.DataFrame(rows).to_csv("work/muse_tidaldwarfs/render_log.csv",index=False)
print(pd.DataFrame(rows).status.value_counts().to_dict())
