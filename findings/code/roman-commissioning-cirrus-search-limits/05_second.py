import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS, key_for, fetch_native, catalogue_mask, bin_native, background_large, detect, pix2world, SPX
os.makedirs("work/muse_cirrus/binned2",exist_ok=True)
pix=pd.read_csv("work/muse_cirrus/results/pixel_classifications.csv")
sel=pix[(pix.class_op=="CIR")&(pix.C1_pass==True)].copy()
print("provisional CIR candidates:",len(sel),flush=True)
out=[]
for (prog,cell),grp in sel.groupby(["prog","cell"]):
    prog=str(prog)
    B=BLOCKS[prog]; filt=B["second_filt"]
    path=f"work/muse_cirrus/binned2/{prog}_{filt}_{cell}.npz"
    if not os.path.exists(path):
        _s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","fl158","m158"])
        _mg=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
        merged=pd.concat([_s2,_mg[_mg.m158<17]],ignore_index=True)
        img,W,meta=fetch_native(key_for(prog,B["second_visit"],cell,filt))
        ra_c=float(pix2world([2499.5],[2499.5],W)[0][0]); dec_c=float(pix2world([2499.5],[2499.5],W)[1][0])
        mask,rt,nsrc=catalogue_mask(img.shape,W,merged,ra_c,dec_c)
        sb,w,fin=bin_native(img,mask)
        np.savez_compressed(path,sb=sb,w=w,fin=fin,ra_c=ra_c,dec_c=dec_c,W=np.array(W),roundtrip=rt,nsrc=nsrc)
        del img,mask
        print("binned second",prog,cell,filt,flush=True)
    z=np.load(path); sb,w=z["sb"],z["w"]
    bg,resid,_=background_large(sb,w); kernels,peaks=detect(resid,w)
    for _,r in grp.iterrows():
        xi,yi=int(round(r.x_sp)),int(round(r.y_sp)); sig=float(r.best_kernel_ge6); rad=int(np.ceil(max(10.0,sig)/SPX))
        snsub=kernels[sig]["sn"][max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1]
        smsub=kernels[sig]["sm"][max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1]
        best_sn=float(snsub.max()) if snsub.size else 0.0
        # smoothed SB at primary peak pixel in second filter at same kernel (colour test)
        sb2=float(kernels[sig]["sm"][yi,xi]); sb1=float(r.sb_best)
        mu2=float(31.4-2.5*np.log10(sb2)) if sb2>0 else np.nan
        colour=float(mu2-r.mu_best) if np.isfinite(mu2) else np.nan  # m_second - m_F158 at peak
        c5=bool(best_sn>=3.5 and np.isfinite(colour) and abs(colour)<=0.75)
        out.append(dict(sid=r.sid,prog=prog,cell=cell,ra=r.ra,dec=r.dec,second_filt=filt,kernel=sig,second_sn_max=best_sn,sb_second_peak=sb2,mu_second=mu2,colour_2minus158=colour,C5_pass=c5))
        print(r.sid,"second sn",round(best_sn,2),"colour",round(colour,2) if colour==colour else None,"C5",c5,flush=True)
pd.DataFrame(out).to_csv("work/muse_cirrus/results/second_filter.csv",index=False)
print("done",len(out))
