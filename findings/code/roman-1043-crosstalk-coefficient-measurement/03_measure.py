import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
# Forced L2 aperture photometry for crosstalk (frozen RULES.md).
# Header above the jobs-dict marker is reused by 05_planted.py.
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1043crosstalk")+os.sep
TARG=pd.read_csv(W+"targets.csv")
CATS=pd.read_csv(W+"cats.csv.gz")
SAMP=pd.read_csv(W+"exposures_sample.csv")
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return float(os.getloadavg()[0])
def gate():
    while True:
        L=load1()
        if L>=48.0:
            print("ABORT load>=48 at gate",L,flush=True); sys.exit(3)
        if L<40.0: return L
        print("GATE WAIT load",L,flush=True); time.sleep(15)
def measure(data,dq,x,y,njy,tree):
    H,Wd=data.shape
    if not (16<x<Wd-17 and 16<y<H-17):
        return dict(flux02=np.nan,err02=np.nan,flux04=np.nan,err04=np.nan,ndq=-1,sky=np.nan)
    ix,iy=int(round(x)),int(round(y))
    ys,xs=np.mgrid[iy-16:iy+17,ix-16:ix+17]
    rr=np.hypot(xs-ix,ys-iy); ann=(rr>=10)&(rr<16)
    excl=np.zeros(ann.shape,bool)
    if tree is not None and len(tree.data):
        for j in tree.query_ball_point([x,y],19.0):
            cx,cy=tree.data[j]; excl|=np.hypot(xs-cx,ys-cy)<3.0
    sub=data[iy-16:iy+17,ix-16:ix+17]
    vals=sub[ann&~excl].astype(float); vals=vals[np.isfinite(vals)]
    if len(vals)<50:
        return dict(flux02=np.nan,err02=np.nan,flux04=np.nan,err04=np.nan,ndq=-1,sky=np.nan)
    med=np.median(vals)
    for _ in range(2):
        mad=np.median(np.abs(vals-med)); keep=np.abs(vals-med)<3*max(1.4826*mad,1e-9); vals=vals[keep]; med=np.median(vals)
    sig=1.4826*np.median(np.abs(vals-med)); sky=float(np.mean(vals)); nann=len(vals)
    out={}
    for lab,r in (("02",1.818),("04",3.636)):
        m=np.hypot(xs-x,ys-y)<=r
        out["flux"+lab]=float(np.nansum(sub[m]-sky)*njy)
        out["err"+lab]=float(sig*np.sqrt(m.sum()+m.sum()**2/max(nann,1))*njy)
    m2=np.hypot(xs-x,ys-y)<=1.818
    out["ndq"]=int((dq[iy-16:iy+17,ix-16:ix+17][m2]!=0).sum()); out["sky"]=sky*njy
    return out
def nearinfo(tree,aper04,aper04_err,x,y):
    if tree is None or len(tree.data)==0: return np.nan,np.nan,np.nan,0
    d,j=tree.query([x,y]); n3=len(tree.query_ball_point([x,y],3.0))
    return float(d),float(aper04[j]),float(aper04_err[j]),int(n3)
MAPS=[("same",lambda x,y:(x,y)),("xmirror",lambda x,y:(4087-x,y)),("ymirror",lambda x,y:(x,4087-y)),("both",lambda x,y:(4087-x,4087-y))]
SHIFTS=[("A",(37,-29)),("B",(-29,41))]
# jobs-dict marker
jobs={}
def add(key,row): jobs.setdefault(key,[]).append(row)
for r in TARG.itertuples():
    add((r.exp,r.filt,int(r.src_det)),dict(kind="src",uid=int(r.uid),x=float(r.x),y=float(r.y)))
    for vdet in range(1,19):
        if vdet==int(r.src_det): continue
        for mname,mf in MAPS:
            cx,cy=mf(float(r.x),float(r.y))
            if not (64<=cx<=4024 and 64<=cy<=4024): continue
            pts={"C":(cx,cy)}
            ok=True
            for slab,(dx,dy) in SHIFTS:
                px,py=cx+dx,cy+dy
                if not (24<=px<=4064 and 24<=py<=4064): ok=False; break
                pts[slab]=(px,py)
            if not ok: continue
            add((r.exp,r.filt,vdet),dict(kind="vic",uid=int(r.uid),mapping=mname,pts=pts))
TG={int(r.uid):r for r in TARG.itertuples()}
CATG={}
for (exp,filt,det),g in CATS.groupby(["exp","filt","det"]):
    CATG[(exp,filt,int(det))]=(g.x.values,g.y.values,g.aper04.values,g.aper04_err.values)
OUTV=W+"victim_rows.csv"; OUTS=W+"source_flux.csv"; DONEF=W+"measure_done.txt"
done=set()
if os.path.exists(DONEF):
    for line in open(DONEF):
        p=line.split()
        if len(p)==3: done.add((p[0],p[1],int(p[2])))
keys=sorted([k for k in jobs if k not in done])
print("images todo",len(keys),"of",len(jobs),"resume done",len(done),flush=True)
print("measurements todo",sum(len(jobs[k]) for k in keys),flush=True)
nskip_oob=0
for ik,key in enumerate(keys):
    L=gate(); exp,filt,det=key
    lkey="roman/public/1043/L2/%s_wfi%02d_%s_cal.asdf"%(exp,det,filt); t0=time.time()
    try:
        arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    except Exception as e:
        print("FAILED",key,repr(e)[:160],flush=True); continue
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    cx_,cy_,a04,a04e=CATG.get(key,(np.array([]),np.array([]),np.array([]),np.array([])))
    tree=cKDTree(np.c_[cx_,cy_]) if len(cx_) else None
    srows=[]; vrows=[]
    for r in jobs[key]:
        t=TG[r["uid"]]
        if r["kind"]=="src":
            m=measure(data,dq,r["x"],r["y"],njy,tree)
            srows.append(dict(uid=r["uid"],exp=exp,filt=filt,epoch=t.epoch,src_det=det,sample=t.sample,
                              saturated_cat=bool(t.saturated_cat),kron=float(t.kron),ab_kron=float(t.ab_kron),
                              x=float(t.x),y=float(t.y),src_flux02=m["flux02"],src_err02=m["err02"],
                              src_flux04=m["flux04"],src_err04=m["err04"],src_ndq=m["ndq"],njy_per_pix=njy))
        else:
            row=dict(uid=r["uid"],exp=exp,filt=filt,epoch=t.epoch,src_det=int(t.src_det),victim_det=det,
                     mapping=r["mapping"],sample=t.sample,saturated_cat=bool(t.saturated_cat),
                     kron=float(t.kron),ab_kron=float(t.ab_kron),x_src=float(t.x),y_src=float(t.y))
            for lab in ("C","A","B"):
                px,py=r["pts"][lab]; m=measure(data,dq,px,py,njy,tree)
                d,a4,a4e,n3=nearinfo(tree,a04,a04e,px,py)
                row[f"x{lab}"]=px; row[f"y{lab}"]=py
                row[f"flux02{lab}"]=m["flux02"]; row[f"err02{lab}"]=m["err02"]
                row[f"flux04{lab}"]=m["flux04"]; row[f"err04{lab}"]=m["err04"]
                row[f"ndq{lab}"]=m["ndq"]; row[f"sky{lab}"]=m["sky"]
                row[f"near_d{lab}"]=d; row[f"near_aper04{lab}"]=a4; row[f"near_aper04err{lab}"]=a4e; row[f"nwithin3_{lab}"]=n3
            vrows.append(row)
    if srows: pd.DataFrame(srows).to_csv(OUTS,mode="a",header=not os.path.exists(OUTS),index=False)
    if vrows: pd.DataFrame(vrows).to_csv(OUTV,mode="a",header=not os.path.exists(OUTV),index=False)
    with open(DONEF,"a") as fh: fh.write("%s %s %d\n"%(exp,filt,det))
    print("%d/%d %s %s wfi%02d src=%d vic=%d %.1fs load=%.1f"%(ik+1,len(keys),exp,filt,det,len(srows),len(vrows),time.time()-t0,load1()),flush=True)
    del data,dq,arr
print("DONE measure",flush=True)
