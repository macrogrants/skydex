import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, key_for, fetch_native, catalogue_mask, bin_native, pix2world
prog=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else "primary"
B=BLOCKS[prog]
visit,filt=(B["visit"],B["filt"]) if mode=="primary" else (B["second_visit"],B["second_filt"])
_s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","fl158","m158"])
_mg=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
merged=pd.concat([_s2,_mg[_mg.m158<17]],ignore_index=True)  # Amendment 2 mask catalogue
print(prog,mode,"catalogue rows",len(merged),flush=True)
os.makedirs("work/muse_smoothdwarfs/binned",exist_ok=True)
rows=[]; t0=time.time()
only=sys.argv[3].split(",") if len(sys.argv)>3 and sys.argv[3] else None
for cell in B["cells"]:
    if only and cell not in only: continue
    out=f"work/muse_smoothdwarfs/binned/{prog}_{filt}_{cell}.npz"
    key=key_for(prog,visit,cell,filt)
    if os.path.exists(out):
        z=np.load(out); rows.append(dict(prog=prog,filt=filt,cell=cell,status="cached",fin_frac=float(z["fin"].mean()),w_frac=float((z["w"]>=0.3).mean()),roundtrip_arcsec=float(z["roundtrip"]),nsrc=int(z["nsrc"]))); print("cached",cell,flush=True); continue
    try:
        img,W,meta=fetch_native(key)
        assert img.shape==(5000,5000), img.shape
        ra_c=float(pix2world([2499.5],[2499.5],W)[0][0]); dec_c=float(pix2world([2499.5],[2499.5],W)[1][0])
        mask,rt,nsrc=catalogue_mask(img.shape,W,merged,ra_c,dec_c)
        sb,w,fin=bin_native(img,mask)
        np.savez_compressed(out,sb=sb,w=w,fin=fin,ra_c=ra_c,dec_c=dec_c,W=np.array(W),roundtrip=rt,nsrc=nsrc)
        rows.append(dict(prog=prog,filt=filt,cell=cell,status="ok",fin_frac=float(fin.mean()),w_frac=float((w>=0.3).mean()),roundtrip_arcsec=float(rt),nsrc=int(nsrc),sb_median=float(np.nanmedian(sb[w>=0.3])) if (w>=0.3).any() else np.nan))
        print(prog,cell,"ok rt",round(float(rt),3),"nsrc",nsrc,"fin",round(float(fin.mean()),3),"w03",round(float((w>=0.3).mean()),3),"elapsed",round(time.time()-t0,1),flush=True)
        del img,mask,sb,w,fin
    except Exception as e:
        rows.append(dict(prog=prog,filt=filt,cell=cell,status=f"FAIL {type(e).__name__}: {str(e)[:120]}"))
        print(prog,cell,"FAIL",type(e).__name__,str(e)[:150],flush=True)
pd.DataFrame(rows).to_csv(f"work/muse_smoothdwarfs/results/binning_{prog}_{mode}.csv",index=False)
print("done",prog,mode,round(time.time()-t0,1),flush=True)
