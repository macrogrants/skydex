import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, numpy as np, asdf, csv, time
sys.path.insert(0,"code/muse_cosmicrate"); import detect_fast as dm
rng=np.random.default_rng(20261212)
file="work/muse_cosmicrate/cal/r0108408002001001001_0001_wfi01.asdf"
with asdf.open(file,memmap=True) as af:
    r=af.tree["roman"]; sci0=np.asarray(r["data"],dtype=np.float64); err=np.asarray(r["err"],dtype=np.float64); dq=np.asarray(r["dq"])
med=np.nanmedian(sci0); pos=[]; tries=0
while len(pos)<40 and tries<300000:
    tries+=1; y=int(rng.integers(10,4078)); x=int(rng.integers(10,4078))
    if np.isfinite(sci0[y,x]) and sci0[y,x]<med+4*err[y,x] and (int(dq[y,x])&(2048|4096))==0 and np.all(np.isfinite(sci0[y-3:y+4,x-3:x+4])):
        if all(abs(y-y2)+abs(x-x2)>14 for y2,x2 in pos): pos.append((y,x))
print("positions",len(pos),flush=True)
rows=[]
for shape in ["single","pair_h","triple_L"]:
    for sig in [12,20,40]:
        sci=sci0.copy()
        for (y,x) in pos:
            a=sig*err[y,x]
            if shape=="single": sci[y,x]+=a
            elif shape=="pair_h": sci[y,x]+=a; sci[y,x+1]+=0.8*a
            else: sci[y,x]+=a; sci[y,x+1]+=0.7*a; sci[y+1,x]+=0.6*a
        t=time.time(); out=dm.detect(sci,err,dq,sign=+1); cl=out["clusters"]
        clean=[]
        for c in cl:
            if any((int(dq[yy,xx])&(2048|4096))!=0 for yy,xx in zip(c["ys"],c["xs"])): continue
            clean.append(c)
        rec=sum(1 for (y,x) in pos if any(abs(c["y"]-y)<=1 and abs(c["x"]-x)<=1 for c in clean))
        print(shape,sig,"rec",rec,"/",len(pos),"cleanclusters",len(clean),"sec",round(time.time()-t,1),flush=True)
        rows.append((shape,sig,rec,len(pos),len(clean)))
with open("work/muse_cosmicrate/planted.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["shape","sig","rec","n","clean_clusters_total"]); w.writerows(rows)
