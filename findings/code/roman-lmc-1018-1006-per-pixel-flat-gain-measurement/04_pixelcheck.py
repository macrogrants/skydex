"""muse_lmcflatpix 04_pixelcheck: median-stack verification for groups passing
all frozen gates (RULES threshold frozen before results: corr>=0.5).
Re-stacks each passer with per-pixel MEDIAN over frames (same masks/clips/
plane) and also its mean stack in the same pass; corr over primary-valid."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys
sys.path.insert(0,"code/muse_lmcflatpix")
import numpy as np, pandas as pd
import importlib.util
spec=importlib.util.spec_from_file_location("st01","code/muse_lmcflatpix/01_stack.py")
st=importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
os.chdir(st.ROOT)
g=pd.read_csv("work/muse_lmcflatpix/groups.csv")
passers=g[g.verdict=="REPRODUCIBLE-PIXEL-GAIN"]
man=pd.read_csv("work/muse_lmcflatpix/sample_flatpix.csv",dtype={"exp":str})
rows=[]
for r in passers.itertuples():
    prog=int(r.prog); filt=str(r.filt); det=str(r.det)
    gg=man[(man.prog==prog)&(man.filt==filt)].sort_values("start")
    H=W=4088; stack=[]; ssum=np.zeros((H,W),dtype=np.float32); scnt=np.zeros((H,W),dtype=np.int16)
    for rr in gg.to_dict("records"):
        exp=str(rr["exp"])
        a,bx,by,status,bq=st.plane_lookup(exp,det,filt)
        if status!="OK" or (bq not in ("","nan","NaN")): continue
        f,frac0,frac_clip,ncat=st.load_f(prog,exp,det,filt)
        if frac0<0.10: del f; continue
        stack.append(f.copy()); v=np.isfinite(f); ssum+=np.where(v,f,0.0).astype(np.float32); scnt+=v; del f,v
    if not stack:
        rows.append(dict(prog=prog,filt=filt,det=det,n_frames=0,corr=np.nan,verdict="FAIL")); continue
    arr=np.stack(stack); del stack
    med=np.nanmedian(arr,axis=0); del arr
    mean=np.full((H,W),np.nan,dtype=np.float32); np.divide(ssum,scnt,out=mean,where=scnt>0)
    thresh=4 if prog==1018 else 3
    mask=scnt>=thresh
    mv=med[mask].astype(np.float64); av=mean[mask].astype(np.float64)
    ok=np.isfinite(mv)&np.isfinite(av); mv,av=mv[ok],av[ok]
    corr=float(np.corrcoef(mv,av)[0,1]) if len(mv)>2 else np.nan
    # Amendment H1: also record high-pass corr (gates nothing)
    medh,medv=st.H8(med,scnt>0); meanh,meanv=st.H8(mean,scnt>0)
    mh=medh[mask&medv&meanv].astype(np.float64); ah=meanh[mask&medv&meanv].astype(np.float64)
    okh=np.isfinite(mh)&np.isfinite(ah); mh,ah=mh[okh],ah[okh]
    corr_hp=float(np.corrcoef(mh,ah)[0,1]) if len(mh)>2 else np.nan
    rows.append(dict(prog=prog,filt=filt,det=det,n_frames=int(scnt.max()) if scnt.size else 0,
                     n_valid=int(ok.sum()),corr=corr,corr_hp=corr_hp,verdict="PASS" if (np.isfinite(corr) and corr>=0.5) else "FAIL"))
    print(rows[-1],flush=True)
    del med,mean,ssum,scnt
cols=["prog","filt","det","n_frames","n_valid","corr","corr_hp","verdict"]
pd.DataFrame(rows,columns=cols).to_csv("work/muse_lmcflatpix/pixelcheck.csv",index=False)
txt=f"pixelcheck finalists {len(rows)} pass {sum(1 for x in rows if x['verdict']=='PASS')}\n"+"\n".join(str(x) for x in rows)+"\n"
open("work/muse_lmcflatpix/pixelcheck_report.txt","w").write(txt); print(txt)
