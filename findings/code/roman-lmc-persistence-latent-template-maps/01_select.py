import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT="the project root"; W=ROOT+"/work/muse_lmcpersistencemap/"
os.makedirs(W+"targets_pairs", exist_ok=True)
rng=np.random.default_rng(20261214)
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if (line.startswith("roman/public/1006/L4/") or line.startswith("roman/public/1018/L4/")) and "_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
print("cat sizes",len(SIZES),flush=True)
PREDCOLS=["x_psf","y_psf","kron_flux","image_flags"]
SUCCCOLS=["x_psf","y_psf","aper04_flux","aper04_flux_err"]
_cache={}
def readcat(prog,exp,filt,det,cols):
    key=f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    ck=(key,tuple(cols))
    if ck not in _cache:
        out,meta,nb=read_remote_parquet_columns(key,SIZES[key],cols)
        _cache[ck]=out
    return _cache[ck]
def load1():
    return float(open("/proc/loadavg").read().split()[0])
PAIRS=pd.read_csv(W+"pairs_selected.csv",dtype={"rprog":str,"grp":str})
print("pairs",len(PAIRS),flush=True)
BINS=[(16,17),(17,18),(19,20),(20,21)]
for pi,pr in enumerate(PAIRS.itertuples()):
    outfn="%stargets_pairs/pair%02d.csv"%(W,pi)
    if os.path.exists(outfn):
        print("skip done pair",pi,pr.pair_id,flush=True); continue
    if load1()>=40:
        print("GATE WAIT load",load1(),"at pair",pi,flush=True); sys.exit(3)
    rows=[]
    for det in range(1,19):
        pred=readcat(str(pr.rprog),str(pr.pred_exp),str(pr.filt),det,PREDCOLS)
        x=pred["x_psf"].astype(float); y=pred["y_psf"].astype(float); kron=pred["kron_flux"].astype(float)
        ok=np.isfinite(x)&np.isfinite(y)&np.isfinite(kron)&(kron>0)
        ab=np.where(ok,31.4-2.5*np.log10(np.maximum(kron,1e-30)),np.nan)
        cand=np.where(ok&(x>25)&(x<4063)&(y>25)&(y<4063)&(ab>=16)&(ab<21))[0]
        if len(cand)==0: continue
        allidx=np.where(ok)[0]
        tree=cKDTree(np.c_[x[allidx],y[allidx]])
        pos={v:i for i,v in enumerate(allidx)}
        neigh=tree.query_ball_point(np.c_[x[cand],y[cand]],12.0)
        iso=np.ones(len(cand),bool)
        for k,m in enumerate(neigh):
            tk=kron[cand[k]]
            for j in m:
                if j!=pos[cand[k]] and kron[allidx[j]]>0.01*tk: iso[k]=False; break
        cand=cand[iso]
        if len(cand)==0: continue
        px,py,pk,pa=x[cand],y[cand],kron[cand],ab[cand]
        succ=readcat(str(pr.rprog),str(pr.succ_exp),str(pr.filt),det,SUCCCOLS)
        sx=succ["x_psf"].astype(float); sy=succ["y_psf"].astype(float)
        sok=np.isfinite(sx)&np.isfinite(sy)
        contam=np.zeros(len(cand),bool)
        if sok.any():
            stree=cKDTree(np.c_[sx[sok],sy[sok]])
            d,j=stree.query(np.c_[px,py],distance_upper_bound=2.5)
            hit=np.isfinite(d)
            if hit.any():
                sidx=np.where(sok)[0][j[hit]]
                ap=succ["aper04_flux"].astype(float)[sidx]; er=succ["aper04_flux_err"].astype(float)[sidx]
                bad=(ap>0.005*pk[hit])&(ap>10*np.maximum(er,0))
                ii=np.nonzero(hit)[0]; contam[ii[bad]]=True
        keep=~contam
        px,py,pk,pa,flags=x[cand][keep],y[cand][keep],kron[cand][keep],ab[cand][keep],pred["image_flags"].astype(int)[cand][keep]
        sat=(flags&2)!=0
        chosen=[]
        for lo,hi in BINS:
            q=np.where((pa>=lo)&(pa<hi))[0]
            if len(q): chosen.append(q[rng.permutation(len(q))[:25]])
        if not chosen: continue
        ch=np.concatenate(chosen)
        for ii in ch:
            smp="primary" if (sat[ii] and 16<=pa[ii]<18) else ("nullpop_candidate" if ((not sat[ii]) and 19<=pa[ii]<21) else None)
            if smp is None: continue
            rows.append(dict(grp=str(pr.grp),rprog=str(pr.rprog),filt=str(pr.filt),det=int(det),x=float(px[ii]),y=float(py[ii]),
                kron=float(pk[ii]),ab=float(pa[ii]),sat=bool(sat[ii]),sample=smp,
                pred_exp=str(pr.pred_exp),succ_exp=str(pr.succ_exp),pair_id=str(pr.pair_id)))
    R=pd.DataFrame(rows)
    R.to_csv(outfn,index=False)
    print("pair",pi,pr.pair_id,"rows",len(R),"load",load1(),flush=True)
# concat + null cap 30 per (grp,filt,det)
parts=[pd.read_csv("%stargets_pairs/pair%02d.csv"%(W,i),dtype={"rprog":str,"grp":str}) for i in range(len(PAIRS))]
A=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
prim=A[A["sample"]=="primary"].copy()
nu=A[A["sample"]=="nullpop_candidate"].copy()
keep=[]
for k,g in nu.groupby(["grp","filt","det"]):
    keep.append(g.iloc[rng.permutation(len(g))[:30]])
nu=pd.concat(keep,ignore_index=True) if keep else nu.iloc[0:0]
nu["sample"]="nullpop"
T=pd.concat([prim,nu],ignore_index=True)
T.to_csv(W+"targets_all.csv",index=False)
print("TOTAL",len(T))
print(T.groupby(["grp","sample"]).size().to_string())
print(T.groupby(["grp","filt","sample"]).size().to_string())
print("unique succ det-images",T.drop_duplicates(["rprog","succ_exp","det"]).shape[0])
g=T[T["sample"]=="primary"].groupby(["grp","filt","det"]).size()
print("primary per (grp,filt,det): min",g.min(),"max",g.max(),"groups",len(g),"n>=15:",int((g>=15).sum()))
gd=T[T["sample"]=="primary"].groupby(["det"]).size()
print("primary per det (1006 only):")
print(T[(T["sample"]=="primary")&(T.grp=="1006")].groupby("det").size().to_string())
