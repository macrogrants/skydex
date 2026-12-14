import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, math
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from aplib import measure
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); W=ROOT+"/work/muse_m13crosstalk/"
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
A=pd.read_csv(W+"aggressors.csv",dtype={"exp":str})
def inb(x,y): return (25<=x<=4062) and (25<=y<=4062)
def seg_of(sx):
    rx=sx+4.0; c=int(math.floor(rx/128.0)); return c, rx-128*c
def intra_x(sx,v,primary):
    c,o=seg_of(sx)
    same_parity=((v-c)%2==0)
    use_same = same_parity if primary else (not same_parity)
    rxv=128*v+(o if use_same else 127.0-o)
    return rxv-4.0
jobs={}
def add(exp,det,job): jobs.setdefault((exp,det),[]).append(job)
nskip=dict(edge=0,near_agg=0)
for r in A.itertuples():
    base=dict(agg_id=int(r.agg_id),exp=str(r.exp),block=str(r.block),block_idx=int(r.block_idx),mosaic=bool(r.mosaic),
              det_agg=int(r.det_agg),agg_x=float(r.x),agg_y=float(r.y),ab=float(r.ab),ab_bin=str(r.ab_bin),
              kron=float(r.kron),core_arcsec=float(r.core_arcsec),sat=bool(r.sat))
    c,o=seg_of(float(r.x))
    base["seg_agg"]=int(c)
    # aggressor self-measurement
    j=dict(base); j.update(family="aggressor",kind="centre",det_vic=int(r.det_agg),seg_vic=int(c),x=float(r.x),y=float(r.y)); add(str(r.exp),int(r.det_agg),j)
    def victim(fam,detv,xv,yv,segv,kinds):
        for kind,dx,dy in kinds:
            xx,yy=xv+dx,yv+dy
            if not inb(xx,yy): nskip["edge"]+=1; continue
            if fam.startswith("intra") and math.hypot(xx-float(r.x),yy-float(r.y))<25.0: nskip["near_agg"]+=1; continue
            j=dict(base); j.update(family=fam,kind=kind,det_vic=int(detv),seg_vic=int(segv),x=float(xx),y=float(yy)); add(str(r.exp),int(detv),j)
    ctr=[("centre",0,0)]; diag=[("centre",0,0),("diagA",37,-29),("diagB",-29,41)]
    for v in range(32):
        if v==c: continue
        xv=intra_x(float(r.x),v,True)
        victim("intra_primary",int(r.det_agg),xv,float(r.y),v,diag+[("row",0,61)])
        xa=intra_x(float(r.x),v,False)
        victim("intra_alt",int(r.det_agg),xa,float(r.y),v,ctr)
    for dv in range(1,19):
        if dv==int(r.det_agg): continue
        victim("inter_primary",dv,float(r.x),float(r.y),-1,diag)
        victim("inter_mx",dv,4087.0-float(r.x),float(r.y),-1,ctr)
        victim("inter_my",dv,float(r.x),4087.0-float(r.y),-1,ctr)
        victim("inter_mxy",dv,4087.0-float(r.x),4087.0-float(r.y),-1,ctr)
print("victim position drop counts",nskip,flush=True)
print("images todo jobs",len(jobs),sum(len(v) for v in jobs.values()),flush=True)
OUT=W+"measurements.csv"
done=set()
if os.path.exists(OUT):
    d=pd.read_csv(OUT,usecols=["exp","det_vic"]); done=set(zip(d.exp.astype(str),d.det_vic.astype(int)))
    print("resume: %d images already done"%len(done),flush=True)
keys=sorted([k for k in jobs if k not in done])
for ik,(exp,det) in enumerate(keys):
    gate()
    fxy=f"{W}catxy/1055_{exp}_f146_wfi{det:02d}_xy.npy"; fap=f"{W}catxy/1055_{exp}_f146_wfi{det:02d}_aper04.npy"
    cxy=np.load(fxy).astype(float); cap=np.load(fap).astype(float)
    tree=cKDTree(cxy) if len(cxy) else None
    lkey=f"roman/public/1055/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
    t0=time.time()
    try:
        arr,meta=read_cal(lkey,names=("data","dq"),nchunk=3)
    except Exception as e:
        print("FAILED",exp,det,repr(e)[:160],flush=True); continue
    data=arr["data"].astype(float); dq=arr["dq"]; njy=float(meta["njy_per_pix"])
    rows=[]
    for r in jobs[(exp,det)]:
        mm=measure(data,dq,r["x"],r["y"],njy,tree)
        if tree is not None and len(cxy):
            dd,jj=tree.query([r["x"],r["y"]],k=1)
            ndist=float(dd); nap=float(cap[jj]); n16=len(tree.query_ball_point([r["x"],r["y"]],16.0))
        else:
            ndist=np.nan; nap=np.nan; n16=0
        rows.append(dict(**r,flux02=mm["flux02"],err02=mm["err02"],flux04=mm["flux04"],err04=mm["err04"],ndq=mm["ndq"],sky=mm["sky"],nearest_dist=ndist,nearest_aper04=nap,n16=int(n16)))
    pd.DataFrame(rows).to_csv(OUT,mode="a",header=not os.path.exists(OUT),index=False)
    print("%d/%d %s wfi%02d n=%d %.1fs load=%s"%(ik+1,len(keys),exp,det,len(rows),time.time()-t0,load1()),flush=True)
    del data,dq,arr
print("DONE measure",flush=True)
