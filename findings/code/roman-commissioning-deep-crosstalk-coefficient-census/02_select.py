import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time
import numpy as np, pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work","muse_commissioningcrosstalk")+os.sep; os.makedirs(W,exist_ok=True)
sys.path.insert(0, os.path.join(ROOT,"code","muse_commissioningcrosstalk"))
import catread
from scipy.spatial import cKDTree
B="https://stpubdata.s3.amazonaws.com/"
def load1():
    try: return float(os.getloadavg()[0])
    except Exception: return 0.0
def gate():
    while load1()>=40.0:
        if load1()>=48.0: raise SystemExit("load>=48 never start")
        print("GATE WAIT load",load1(),flush=True); time.sleep(15)
S=pd.read_csv(W+"exposures_sample.csv")
COLS=["x_psf","y_psf","kron_flux","psf_flux","aper02_flux","aper04_flux","aper04_flux_err","image_flags","ra_psf","dec_psf"]
targets=[]; catrows=[]; log=[]
rng=np.random.default_rng(20261214)
for ei,er in enumerate(S.itertuples()):
    prog=str(er.prog)
    for det in range(1,19):
        key=f"roman/public/{prog}/L4/{er.exp}_wfi{det:02d}_{str(er.filt).lower()}_cat.parquet"
        try:
            size=int(requests.head(B+key,timeout=60).headers["Content-Length"])
            out,meta,nb=catread.read_remote_parquet_columns(key,size,COLS)
        except Exception as e:
            log.append(f"FAIL {key} {e!r}"); print(log[-1],flush=True); continue
        x=np.asarray(out["x_psf"],float); y=np.asarray(out["y_psf"],float)
        kron=np.asarray(out["kron_flux"],float); flags=np.asarray(out["image_flags"])
        ok=np.isfinite(x)&np.isfinite(y)&np.isfinite(kron)&(kron>0)
        idx=np.flatnonzero(ok)
        catrows.append(pd.DataFrame(dict(prog=prog,exp=er.exp,det=det,x=x[idx],y=y[idx],kron=kron[idx],
            aper04=np.asarray(out["aper04_flux"],float)[idx],aper04_err=np.asarray(out["aper04_flux_err"],float)[idx])))
        ab=31.4-2.5*np.log10(np.where(kron>0,kron,np.nan))
        tree=cKDTree(np.c_[x[ok],y[ok]]); okidx=np.flatnonzero(ok)
        neigh=tree.query_ball_point(np.c_[x[ok],y[ok]],12.0)
        iso=np.ones(len(okidx),bool)
        for j,nb_ in enumerate(neigh):
            others=[t for t in nb_ if t!=j]
            if others and np.nanmax(kron[okidx[others]])>0.01*kron[okidx[j]]: iso[j]=False
        def pick(mask_local,cap,brightest):
            cand=np.flatnonzero(mask_local & iso)
            if brightest: cand=cand[np.argsort(-kron[okidx[cand]])][:cap]
            else: cand=rng.permutation(cand)[:cap]
            return cand
        m_in=(x[ok]>=80)&(x[ok]<=4008)&(y[ok]>=80)&(y[ok]<=4008)
        specs=[("bright", m_in&(ab[ok]<17.0),6,True),
               ("mid", m_in&(ab[ok]>=18.0)&(ab[ok]<19.0),2,False),
               ("faint", m_in&(ab[ok]>=19.0)&(ab[ok]<20.0),2,False)]
        for samp,mask,cap,br in specs:
            for j in pick(mask,cap,br):
                gi=okidx[j]
                targets.append(dict(prog=prog,exp=er.exp,filt=er.filt,
                    src_det=det,sample=samp,x=float(x[gi]),y=float(y[gi]),kron=float(kron[gi]),ab_kron=float(ab[gi]),
                    psf_flux=float(out["psf_flux"][gi]),aper02=float(out["aper02_flux"][gi]),aper04=float(out["aper04_flux"][gi]),
                    image_flags=int(flags[gi]),saturated_cat=bool(int(flags[gi])&2),ra=float(out["ra_psf"][gi]),dec=float(out["dec_psf"][gi])))
    if ei%4==3: gate()
    print(f"exp {ei+1}/{len(S)} targets_so_far={len(targets)} load={load1():.1f}",flush=True)
T=pd.DataFrame(targets); T.to_csv(W+"targets.csv",index=False)
C=pd.concat(catrows,ignore_index=True); C.to_csv(W+"cats.csv.gz",index=False)
lines=[f"n_targets={len(T)} by_sample={T.groupby('sample').size().to_dict()}",
 f"by_prog_sample={ {str(k):int(v) for k,v in T.groupby(['prog','sample']).size().items()} }",
 f"by_filter={ {str(k):int(v) for k,v in T.groupby(['filt','sample']).size().items()} }",
 f"bright_by_prog_det={ {str(k):int(v) for k,v in T[T["sample"]=='bright'].groupby(['prog','src_det']).size().items()} }",
 f"bright_saturated_cat={int(T[T["sample"]=='bright'].saturated_cat.sum())} of {int((T["sample"]=='bright').sum())}",
 f"cat_rows={len(C)} failures={len(log)}"]
open(W+"select_summary.txt","w").write("\n".join(lines+log)+"\n")
print("\n".join(lines)); print("DONE select")
