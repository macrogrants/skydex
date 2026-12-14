import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, math
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catread import read_remote_parquet_columns
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..")); W=ROOT+"/work/muse_m13crosstalk/"; os.makedirs(W+"catxy", exist_ok=True)
def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
RA0, DEC0 = 250.42341, 36.46154
SAMPLE=[("oct",1),("oct",3),("oct",5),("oct",7),("oct",200),("nov",100),("nov",300),("nov",600)]
SIZES={}
for line in open(ROOT+"/data/index/keys.tsv"):
    if line.startswith("roman/public/1055/L4/r01055") and "_f146_cat.parquet" in line and "_p_v" not in line:
        p=line.rstrip("\n").split("\t"); SIZES[p[0]]=int(p[2])
print("1055 F146 L4 cat keys",len(SIZES),flush=True)
F=pd.read_csv(ROOT+"/data/index/exposures_1055.csv",parse_dates=["start"]).sort_values("mjd_mid").reset_index(drop=True)
F=F[F.filt=="F146"].copy(); F["block"]=np.where(F.start>="2026-11-01","nov","oct"); F=F.reset_index(drop=True)
blocks={}
for b,g in F.groupby("block"):
    blocks[b]=g.reset_index(drop=True)
    print(b, len(g), "first", g.exp.iloc[0], g.start.iloc[0], "last", g.exp.iloc[-1], g.start.iloc[-1], flush=True)
exps=[]
for block,idx in SAMPLE:
    g=blocks[block]; r=g.iloc[idx]
    exps.append(dict(block=block,block_idx=int(idx),exp=str(r.exp),start=str(r.start),mjd_mid=float(r.mjd_mid),filt=str(r.filt),exptime=float(r.exptime),ra_ref=float(r.ra_ref),dec_ref=float(r.dec_ref)))
    print("sample",block,idx,r.exp,r.start,r.filt,flush=True)
pd.DataFrame(exps).to_csv(W+"sampled_exposures.csv",index=False)
COLS=["x_psf","y_psf","ra","dec","kron_flux","psf_flux","aper02_flux","aper04_flux","aper04_flux_err","image_flags"]
BINS=[("lt15",-99,15),("15-16",15,16),("16-17",16,17),("17-18",17,18)]
aggrows=[]; agg_id=0
for e in exps:
    for det in range(1,19):
        gate()
        key=f"roman/public/1055/L4/{e["exp"]}_wfi{det:02d}_f146_cat.parquet"
        cat,meta,nb=read_remote_parquet_columns(key,SIZES[key],COLS)
        x=cat["x_psf"].astype(float); y=cat["y_psf"].astype(float); kron=cat["kron_flux"].astype(float)
        ok=np.isfinite(x)&np.isfinite(y)
        np.save(f"{W}catxy/1055_{e["exp"]}_f146_wfi{det:02d}_xy.npy", np.c_[x[ok],y[ok]].astype("f4"))
        np.save(f"{W}catxy/1055_{e["exp"]}_f146_wfi{det:02d}_aper04.npy", cat["aper04_flux"][ok].astype("f4"))
        ab=np.where(ok&(kron>0),31.4-2.5*np.log10(np.maximum(kron,1e-30)),np.nan)
        cand=np.where(ok&(kron>0)&(x>=25)&(x<=4062)&(y>=25)&(y<=4062)&(ab<18))[0]
        allidx=np.where(ok&(kron>0))[0]
        if len(cand) and len(allidx):
            tree=cKDTree(np.c_[x[allidx],y[allidx]]); pos={v:i for i,v in enumerate(allidx)}
            neigh=tree.query_ball_point(np.c_[x[cand],y[cand]],12.0)
            iso=np.ones(len(cand),bool)
            for k,m in enumerate(neigh):
                tk=kron[cand[k]]
                for j in m:
                    if j!=pos[cand[k]] and kron[allidx[j]]>0.01*tk: iso[k]=False; break
            cand=cand[iso]
        ndet=0
        for lab,lo,hi in BINS:
            sel=cand[(ab[cand]>=lo)&(ab[cand]<hi)]
            if len(sel)==0: continue
            sel=sel[np.lexsort((x[sel],-kron[sel]))][:3]
            for ci in sel:
                sep=math.degrees(math.acos(max(-1,min(1,math.sin(math.radians(DEC0))*math.sin(math.radians(float(cat["dec"][ci])))+math.cos(math.radians(DEC0))*math.cos(math.radians(float(cat["dec"][ci])))*math.cos(math.radians(float(cat["ra"][ci])-RA0))))))*3600.0
                aggrows.append(dict(agg_id=agg_id,exp=e["exp"],block=e["block"],block_idx=e["block_idx"],start=e["start"],
                    det_agg=det,x=float(x[ci]),y=float(y[ci]),ra=float(cat["ra"][ci]),dec=float(cat["dec"][ci]),
                    kron=float(kron[ci]),psf_flux=float(cat["psf_flux"][ci]),cat_aper02=float(cat["aper02_flux"][ci]),
                    cat_aper04=float(cat["aper04_flux"][ci]),ab=float(ab[ci]),ab_bin=lab,
                    sat=bool(int(cat["image_flags"][ci])&2),image_flags=int(cat["image_flags"][ci]),
                    core_arcsec=float(sep),mosaic=bool(e["block_idx"] in (1,3,5,7) and e["block"]=="oct")))
                agg_id+=1; ndet+=1
        print(e["block"],e["block_idx"],e["exp"],"wfi%02d"%det,"cat",int(ok.sum()),"agg this det",ndet,"load",load1(),flush=True)
A=pd.DataFrame(aggrows); A.to_csv(W+"aggressors.csv",index=False)
print("TOTAL aggressor instances",len(A))
print(A.groupby(["block","ab_bin"]).size().to_string())
print(A.groupby("det_agg").size().to_string())
