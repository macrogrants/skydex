"""Render F158/F106 stamps for the 30 NEW tidalstage controls only.
Same procedure as muse_mergers 02_stamps.py (copied cell/visit logic; A2 fallback),
sequential (1 worker, no download threads). npz to work/muse_tidalstage/stamps/.
usage: 02_render_new.py"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, glob, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_tidalstage")
import photlib as P
PROGS=["1049","1062","1084"]; HALF=90; MAXVIS=3
PS=0.055/3600.0
def load_cells(prog):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates("cell").set_index("cell")[["ra_ref","dec_ref","x_ref","y_ref","ra_c","dec_c"]].astype(float)
    a0,d0=np.radians(m.ra_ref),np.radians(m.dec_ref); a,d=np.radians(m.ra_c),np.radians(m.dec_c)
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.degrees(np.cos(d)*np.sin(a-a0)/cosc)/PS
    fam=np.where(abs(m.x_ref.values-xi.values-2499.5)<3,"L",np.where(abs(m.x_ref.values+xi.values-2499.5)<3,"R","?"))
    m["family"]=fam; return m[m.family=="L"]
def sky2pix(C,cell,ra,dec):
    c=C.loc[cell]; a0,d0=np.radians(c.ra_ref),np.radians(c.dec_ref)
    a,d=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    cosc=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
    xi=np.cos(d)*np.sin(a-a0)/cosc; eta=(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/cosc
    return float(c.x_ref-np.degrees(xi)/PS), float(c.y_ref+np.degrees(eta)/PS)
def find_cell(C,ra,dec):
    d2=((C.ra_c-ra)*np.cos(np.radians(dec)))**2+(C.dec_c-dec)**2
    for cell in d2.nsmallest(6).index:
        x,y=sky2pix(C,cell,ra,dec)
        if 100<=x<4900 and 100<=y<4900: return cell,x,y
    return None
def meta_map(prog,cells_index):
    m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in sorted(glob.glob("work/highz/cat/%s/meta_*.csv"%prog))],ignore_index=True)
    m=m.drop_duplicates(["cell","visit","filt"]); m=m[m.cell.isin(cells_index)]
    m["ckey"]=m.key.str.replace("/L4/","/L3/",regex=False).str.replace("_cat.parquet","_coadd.asdf",regex=False)
    m["filt"]=m.filt.astype(str).str.lower(); m["visit"]=m.visit.astype(str)
    return {(r.cell,r.visit,r.filt):r for r in m.itertuples()}
def cut_one(key,x,y):
    try:
        xi,yi=int(round(x)),int(round(y))
        arr,ya=P.read_rows(key, yi-HALF, yi+HALF)
        st=np.full((2*HALF+1,2*HALF+1),np.nan,"f4")
        xa,xb=max(0,xi-HALF),min(P.NX-1,xi+HALF)
        st[ya-(yi-HALF):ya-(yi-HALF)+arr.shape[0], xa-(xi-HALF):xb-(xi-HALF)+1]=arr[:,xa:xb+1]
        return st
    except Exception as e:
        print("cut fail",key,repr(e)[:100],flush=True); return None
def combine(cuts):
    arrs=[c-np.nanmedian(c) for c in cuts if c is not None and np.isfinite(c).mean()>0.5]
    if not arrs: return None,0
    cube=np.array(arrs); sig=np.array([1.4826*np.nanmedian(np.abs(a)) for a in arrs])
    sig[sig<=0]=np.nanmedian(sig[sig>0]) if np.any(sig>0) else 1.0
    w=(1.0/sig**2)[:,None,None]*np.isfinite(cube)
    with np.errstate(invalid="ignore",divide="ignore"):
        out=np.nansum(cube*w,axis=0)/np.where(w.sum(axis=0)>0,w.sum(axis=0),np.nan)
    return out.astype("f4"),len(arrs)
NT=pd.read_csv("work/muse_tidalstage/new_targets.csv")
cells_by_prog={p:load_cells(p) for p in PROGS}
meta_by_prog={p:meta_map(p,cells_by_prog[p].index) for p in PROGS}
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
        m=meta_by_prog[prog].get((cell,v,filt))
        if m is not None: out.append((str(v),float(m.exptime) if pd.notna(m.exptime) else 0.0,str(m.ckey)))
    out.sort(key=lambda t:-t[1]); return out[:MAXVIS]
rows=[]
for t in NT.to_dict("records"):
    prog=str(t["prog"])
    rep_ok=isinstance(t.get("rep_cell"),str) and t["rep_cell"] not in ("nan","") and pd.notna(t.get("rep_x"))
    if rep_ok: cell,x,y=t["rep_cell"],float(t["rep_x"]),float(t["rep_y"]); how="rep"
    else:
        fc=find_cell(cells_by_prog[prog],float(t["ra"]),float(t["dec"]))
        if fc is None:
            rows.append(dict(ts_code=t["ts_code"],prog=prog,status="NO_CELL",nvis158=0,nvis106=0)); continue
        cell,x,y=fc; how="find_cell"
    jobs=[]; labels=[]
    for filt in ("f158","f106"):
        vs=visits_for(prog,cell,x,y,filt)
        if not vs:
            cand=[(str(vv),float(mm.exptime) if pd.notna(mm.exptime) else 0.0,str(mm.ckey)) for (cc,vv,ff),mm in meta_by_prog[prog].items() if cc==cell and ff==filt]
            cand.sort(key=lambda tt:-tt[1]); vs=cand[:MAXVIS]
        for v,ex,key in vs: jobs.append((key,x,y)); labels.append((filt,v))
    cuts=[cut_one(k,xx,yy) for k,xx,yy in jobs]
    per={}
    for (filt,v),c in zip(labels,cuts):
        if c is not None: per.setdefault(filt,[]).append(c)
    out={}; nvis={}
    for filt,cs in per.items():
        comb,n=combine(cs)
        if comb is not None: out["s_"+filt]=comb; out["n_"+filt]=np.array(n); nvis[filt]=n
    if "s_f158" not in out:
        rows.append(dict(ts_code=t["ts_code"],prog=prog,status="NO_STAMP",rep_how=how,cell=cell,nvis158=0,nvis106=0)); continue
    np.savez_compressed("work/muse_tidalstage/stamps/%s.npz"%t["ts_code"],**out)
    rows.append(dict(ts_code=t["ts_code"],prog=prog,status="OK",rep_how=how,cell=cell,x=x,y=y,nvis158=nvis.get("f158",0),nvis106=nvis.get("f106",0)))
    print(t["ts_code"],prog,how,"n158",nvis.get("f158",0),"n106",nvis.get("f106",0),flush=True)
R=pd.DataFrame(rows); R.to_csv("work/muse_tidalstage/render_log.csv",index=False)
print(R.status.value_counts().to_dict() if len(R) else "empty")
