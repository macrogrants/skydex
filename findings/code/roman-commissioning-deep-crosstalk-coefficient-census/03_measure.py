import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep; os.makedirs(W,exist_ok=True)
sys.path.insert(0, os.path.join(ROOT,"code","muse_commissioningcrosstalk"))
import calio, ap
from scipy.spatial import cKDTree
def load1():
    try: return float(os.getloadavg()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        if load1()>=48.0: raise SystemExit("load>=48 never start")
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
gate()
S=pd.read_csv(W+"exposures_sample.csv"); T=pd.read_csv(W+"targets.csv")
T["tid"]=np.arange(len(T))
CATS=pd.read_csv(W+"cats.csv.gz")
CATD={(str(k[0]),int(k[1])):v for k,v in CATS.groupby(["exp","det"],sort=False)}
EMPTYCAT=CATS.iloc[0:0]
if os.path.exists(W+"measurements_partial.csv"):
    try:
        prev=pd.read_csv(W+"measurements_partial.csv")
        done_exps=sorted(prev.exp.unique().tolist())
    except Exception:
        prev=pd.DataFrame(); done_exps=[]
else:
    prev=pd.DataFrame(); done_exps=[]
if done_exps:
    S=S[~S.exp.isin(done_exps)].reset_index(drop=True)
    print(f"RESUME skipping {len(done_exps)} exposures already in partial",flush=True)
MAPPINGS={"same":lambda x,y:(x,y),"xmirror":lambda x,y:(4087-x,y),"ymirror":lambda x,y:(x,4087-y),"both":lambda x,y:(4087-x,4087-y)}
SHIFTS=[(37.0,-29.0),(-29.0,41.0)]
def dq_counts(dqimg,cx,cy):
    st,ox,oy=ap.stamp_at(dqimg,cx,cy)
    st=np.nan_to_num(st,nan=1).astype(np.uint32)
    yy,xx=np.mgrid[0:45,0:45]; r=np.hypot(xx-ox,yy-oy)
    m2=r<=1.818; m4=r<=3.636
    return int((st[m2]!=0).sum()),int((st[m4]!=0).sum()),int(((st[m4]&2)>0).sum())
def measure_at(img,dqimg,cx,cy,tree,catxy):
    st,ox,oy=ap.stamp_at(img,cx,cy)
    excl=[]
    if tree is not None:
        for j in tree.query_ball_point([cx,cy],25.0):
            ex,ey=catxy[j]; excl.append((ex-(round(cx)-22),ey-(round(cy)-22),3.0))
    f=ap.apflux(st,ox,oy,excl)
    n2,n4,ns=dq_counts(dqimg,cx,cy)
    f.update(dq02=n2,dq04=n4,dq_sat04=ns)
    return f
allrows=prev.to_dict("records") if len(prev) else []
for ei,er in enumerate(S.itertuples()):
    gate()
    prog=str(er.prog)
    texp=T[T.exp==er.exp]
    trees={}
    for det in range(1,19):
        c=CATD.get((str(er.exp),det),EMPTYCAT)
        if len(c):
            xy=np.c_[c.x.values,c.y.values]
            trees[det]=(cKDTree(xy),xy,c)
        else: trees[det]=(None,None,c)
    exp_rows=[]; exp_src={}
    for det in range(1,19):
        key=f"roman/public/{prog}/L2/{er.exp}_wfi{det:02d}_{str(er.filt).lower()}_cal.asdf"
        try:
            arr,meta=calio.read_cal(key,names=("data","dq"),nchunk=4)
        except Exception as e:
            print("FAIL",key,repr(e)[:120],flush=True); continue
        img=arr["data"].astype(np.float64)*meta["njy_per_pix"]; dq=arr["dq"]
        tree,catxy,catdf=trees[det]
        for t in texp[texp.src_det==det].itertuples():
            f=measure_at(img,dq,t.x,t.y,tree,catxy)
            f.update(src_sat_pix=bool(f["dq_sat04"]>0))
            exp_src[int(t.tid)]=f
        for t in texp[texp.src_det!=det].itertuples():
            for mname,mfun in MAPPINGS.items():
                xv,yv=mfun(t.x,t.y)
                rec=dict(tid=int(t.tid),prog=prog,exp=er.exp,filt=er.filt,
                    src_det=int(t.src_det),vic_det=det,mapping=mname,sample=t.sample,ab_kron=float(t.ab_kron),
                    kron=float(t.kron),x=float(t.x),y=float(t.y),xv=float(xv),yv=float(yv),saturated_cat=bool(t.saturated_cat))
                inb=(64<=xv<=4024 and 64<=yv<=4024 and all(24<=xv+dx<=4064 and 24<=yv+dy<=4064 for dx,dy in SHIFTS))
                rec["inbounds"]=bool(inb)
                if inb:
                    fc=measure_at(img,dq,xv,yv,tree,catxy)
                    fa=measure_at(img,dq,xv+SHIFTS[0][0],yv+SHIFTS[0][1],tree,catxy)
                    fb=measure_at(img,dq,xv+SHIFTS[1][0],yv+SHIFTS[1][1],tree,catxy)
                    rec.update(vic02=fc["flux02"],vic04=fc["flux04"],vic02_err=fc["err02"],vic04_err=fc["err04"],vic_peak=fc["peak"],
                        vic_dq02=fc["dq02"],vic_dq04=fc["dq04"],shA02=fa["flux02"],shA04=fa["flux04"],shA_dq02=fa["dq02"],
                        shB02=fb["flux02"],shB04=fb["flux04"],shB_dq02=fb["dq02"],
                        shA02_err=fa["err02"],shB02_err=fb["err02"])
                    for lab,(px,py) in (("cen",(xv,yv)),("shA",(xv+SHIFTS[0][0],yv+SHIFTS[0][1])),("shB",(xv+SHIFTS[1][0],yv+SHIFTS[1][1]))):
                        if tree is not None:
                            d,j=tree.query([px,py],k=1)
                            rec[f"vic_{lab}_dist"]=float(d); rec[f"vic_{lab}_aper04"]=float(catdf.aper04.values[j]); rec[f"vic_{lab}_aper04_err"]=float(catdf.aper04_err.values[j])
                        else:
                            rec[f"vic_{lab}_dist"]=np.nan; rec[f"vic_{lab}_aper04"]=np.nan; rec[f"vic_{lab}_aper04_err"]=np.nan
                exp_rows.append(rec)
        del img,dq,arr
    for r in exp_rows:
        sf=exp_src.get(r["tid"],{})
        r.update(src02=sf.get("flux02",np.nan),src04=sf.get("flux04",np.nan),src_peak=sf.get("peak",np.nan),
                 src02_err=sf.get("err02",np.nan),src_sat_pix=sf.get("src_sat_pix",False),src_dq02=sf.get("dq02",np.nan))
    allrows.extend(exp_rows)
    pd.DataFrame(allrows).to_csv(W+"measurements_partial.csv",index=False)
    print(f"exp {ei+1}/{len(S)} {prog} {er.exp} {er.filt} rows={len(allrows)} load={load1():.1f}",flush=True)
M=pd.DataFrame(allrows); M.to_csv(W+"measurements.csv",index=False)
print(f"DONE measure rows={len(M)} targets={len(T)} load={load1():.1f}")
