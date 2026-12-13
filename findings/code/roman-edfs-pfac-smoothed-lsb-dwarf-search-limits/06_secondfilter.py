import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, key_for, fetch_native, catalogue_mask, bin_native, background, detect, SPX
pix=pd.read_csv("work/muse_smoothdwarfs/results/pixel_classifications.csv",dtype={"prog":str})
sel=pix[(pix.class_op=="D")&(pix.C1_pass==True)].copy()
_surv=pd.read_csv("work/muse_smoothdwarfs/results/survivors.csv",dtype={"prog":str})
_surv["sid"]=[f"S{i:03d}" for i in range(len(_surv))]
sel=sel.merge(_surv[["sid","x_sp","y_sp"]],on="sid",how="left")
print("provisional D candidates:",len(sel),flush=True)
out=[]
for (prog,cell),grp in sel.groupby(["prog","cell"]):
    B=BLOCKS[prog]; filt=B["second_filt"]
    path=f"work/muse_smoothdwarfs/binned/{prog}_{filt}_{cell}.npz"
    if not os.path.exists(path):
        _s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","fl158","m158"])
        _mg=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
        merged=pd.concat([_s2,_mg[_mg.m158<17]],ignore_index=True)
        img,W,meta=fetch_native(key_for(prog,B["second_visit"],cell,filt))
        from sd_lib import pix2world
        ra_c=float(pix2world([2499.5],[2499.5],W)[0][0]); dec_c=float(pix2world([2499.5],[2499.5],W)[1][0])
        mask,rt,nsrc=catalogue_mask(img.shape,W,merged,ra_c,dec_c)
        sb,w,fin=bin_native(img,mask)
        np.savez_compressed(path,sb=sb,w=w,fin=fin,ra_c=ra_c,dec_c=dec_c,W=np.array(W),roundtrip=rt,nsrc=nsrc)
        del img,mask
        print("binned second",prog,cell,flush=True)
    z=np.load(path); sb,w=z["sb"],z["w"]
    bg,resid,_=background(sb,w); kernels,peaks=detect(resid,w)
    for _,r in grp.iterrows():
        xi,yi=int(round(r.x_sp)),int(round(r.y_sp)); rad=int(np.ceil(3.0/SPX))
        best=0.0; bestsig=None
        for sig in (1.5,3.0,6.0):
            sub=kernels[sig]["sn"][max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1]
            v=float(sub.max()) if sub.size else 0.0
            if v>best: best=v; bestsig=sig
        out.append(dict(sid=r.sid,prog=prog,cell=cell,ra=r.ra,dec=r.dec,second_filt=filt,second_sn_max3as=best,second_best_kernel=bestsig,C5_pass=bool(best>=3.5)))
        print(r.sid,"second sn",round(best,2),bestsig,flush=True)
pd.DataFrame(out).to_csv("work/muse_smoothdwarfs/results/second_filter.csv",index=False)
print("done",len(out))
