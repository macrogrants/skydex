import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_1007crosstalk")+os.sep; os.makedirs(W,exist_ok=True)
sys.path.insert(0, os.path.join(ROOT,"code","muse_1007crosstalk"))
import calio, ap
from scipy.spatial import cKDTree
S=pd.read_csv(W+"exposures_sample.csv"); T=pd.read_csv(W+"targets.csv"); CATS=pd.read_csv(W+"cats.csv.gz")
er=S.iloc[0]
src=T[(T.exp==er.exp)&(T['sample']=='bright')].sort_values("kron",ascending=False).iloc[0]
print("source star",src.exp,src.src_det,src.x,src.y,src.kron)
arr,meta=calio.read_cal(f"roman/public/1007/L2/{er.exp}_wfi{int(src.src_det):02d}_{er.filt}_cal.asdf",names=("data","dq"),nchunk=4)
simg=arr["data"].astype(np.float64)*meta["njy_per_pix"]
sdq=arr["dq"]
st,ox,oy=ap.stamp_at(simg,src.x,src.y)
sf=ap.apflux(st,ox,oy,[])
stamp21=st[12:33,12:33].copy()
# sky-subtract stamp using annulus sky of source
stamp21=stamp21-sf["sky"]
src02_stamp=sf["flux02"]
vicdet=1 if int(src.src_det)!=1 else 2
arr2,meta2=calio.read_cal(f"roman/public/1007/L2/{er.exp}_wfi{vicdet:02d}_{er.filt}_cal.asdf",names=("data","dq"),nchunk=4)
vimg0=arr2["data"].astype(np.float64)*meta2["njy_per_pix"]; vdq=arr2["dq"]
cat=CATS[(CATS.exp==er.exp)&(CATS.det==vicdet)]
tree=cKDTree(np.c_[cat.x.values,cat.y.values]); catxy=np.c_[cat.x.values,cat.y.values]
rng=np.random.default_rng(20261214)
SHIFTS=[(37.0,-29.0),(-29.0,41.0)]
def measure(img,cx,cy):
    def one(px,py):
        s,a,b=ap.stamp_at(img,px,py)
        excl=[]
        for j in tree.query_ball_point([px,py],25.0):
            ex,ey=catxy[j]; excl.append((ex-(round(px)-22),ey-(round(py)-22),3.0))
        return ap.apflux(s,a,b,excl)
    c=one(cx,cy); a=one(cx+SHIFTS[0][0],cy+SHIFTS[0][1]); b=one(cx+SHIFTS[1][0],cy+SHIFTS[1][1])
    return c["flux02"]-(a["flux02"]+b["flux02"])/2
rows=[]
positions=[]
while len(positions)<12:
    cx,cy=rng.uniform(300,3800,2)
    d,_=tree.query([cx,cy],k=1)
    if d<30: continue
    if any(np.hypot(cx-p[0],cy-p[1])<120 for p in positions): continue
    # dq clean check via vdq stamp
    xi,yi=int(round(cx)),int(round(cy))
    if (vdq[yi-5:yi+6,xi-5:xi+6]!=0).any(): continue
    positions.append((cx,cy))
coeffs=[0.0,0.0,0.0,0.0,5e-5,5e-5,5e-5,5e-5,2e-4,2e-4,2e-4,2e-4]
for (cx,cy),cf in zip(positions,coeffs):
    img=vimg0.copy()
    xi,yi=int(round(cx)),int(round(cy))
    img[yi-10:yi+11,xi-10:xi+11]+=cf*stamp21
    e=measure(img,cx,cy)
    e0=measure(vimg0,cx,cy)
    rec_ratio=(e-e0)/(cf*src02_stamp) if cf>0 else np.nan
    rows.append(dict(x=cx,y=cy,planted_coeff=cf,excess=e,excess_unplanted=e0,recovered_ratio=rec_ratio,src02=src02_stamp))
R=pd.DataFrame(rows); R.to_csv(W+"planted_proof.csv",index=False)
def med(cf): 
    v=R[R.planted_coeff==cf].recovered_ratio; return float(np.nanmedian(v))
nz=R[R.planted_coeff>0]
summ=dict(n=len(R),src02=float(src02_stamp),med_2e4=med(2e-4),med_5e5=med(5e-5),med_pooled_nonzero=float(np.nanmedian(nz.recovered_ratio)),
    med_zero_excess=float(np.median(R[R.planted_coeff==0].excess-R[R.planted_coeff==0].excess_unplanted)),
    pass_2e4=bool(0.7<=med(2e-4)<=1.3),pass_pooled=bool(0.5<=np.nanmedian(nz.recovered_ratio)<=1.5),
    monotonic=bool(med(2e-4)>med(5e-5)>0))
summ["PASS"]=bool(summ["pass_2e4"] and summ["pass_pooled"] and summ["monotonic"])
json.dump(summ,open(W+"planted_summary.json","w"),indent=1)
print(R.to_string(index=False)); print("PLANTED",summ)
