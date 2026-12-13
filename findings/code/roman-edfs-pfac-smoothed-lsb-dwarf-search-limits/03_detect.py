import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_smoothdwarfs")
from sd_lib import BLOCKS, background, detect, dedup, ring_means, conn_radius, pix2world, SPX, SIGMAS, mask_radius
from scipy.spatial import cKDTree
TH=[4,5,6,7,8,10]
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
survivors=[]; counts=[]; cellstats=[]
for prog,B in BLOCKS.items():
    merged=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
    m=merged[merged.fl158>0].reset_index(drop=True)
    tree=cKDTree(unit(m.ra.values,m.dec.values))
    mmag=m.m158.values; mra=m.ra.values; mdec=m.dec.values
    for cell in B["cells"]:
        path=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"
        if not os.path.exists(path):
            cellstats.append(dict(prog=prog,cell=cell,status="missing binned")); continue
        z=np.load(path); sb,w,fin=z["sb"],z["w"],z["fin"]; W=tuple(z["W"])
        bg,resid,resid_nan=background(sb,w)
        finres=resid_nan[np.isfinite(resid_nan)]
        cs=dict(prog=prog,cell=cell,status="ok",valid_area_deg2=float((((w>=0.3)&(fin>0.5)).sum()*SPX**2)/3600**2),fin_frac=float(fin.mean()),usable_frac=float((w>=0.3).mean()),resid_robust_sigma=float(1.4826*np.median(np.abs(finres-np.median(finres)))) if finres.size else np.nan)
        cellstats.append(cs)
        modes={"real":(resid,w),"rot180":(np.rot90(resid,2).copy(),np.rot90(w,2).copy()),"invert":(-resid,w)}
        for mode,(r_,w_) in modes.items():
            kernels,peaks=detect(r_,w_)
            for sig in SIGMAS:
                for t in TH: counts.append(dict(prog=prog,cell=cell,mode=mode,kernel=sig,thresh=t,n=int(sum(1 for p in peaks if p["sigma"]==sig and p["sn"]>=t))))
            for t in TH: counts.append(dict(prog=prog,cell=cell,mode=mode,kernel="dedup",thresh=t,n=len(dedup(peaks,t))))
            if mode=="real":
                for sig in SIGMAS: cs[f"sigmaSN_{sig}"]=kernels[sig]["sigma_sn"]
                np.savez_compressed(f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}_sn.npz",**{f"sn_{sig}":kernels[sig]["sn"] for sig in SIGMAS},resid=resid,resid_nan=resid_nan,bg=bg)
                surv=dedup(peaks,6.0)
                sn_by={sig:kernels[sig]["sn"] for sig in SIGMAS}
                for p in surv:
                    x,y=p["x"],p["y"]; xi,yi=int(round(x)),int(round(y))
                    edge_ok = x>=27 and y>=27 and x<500-27 and y<500-27
                    w3=float(kernels[3.0]["den"][yi,xi])
                    ra,dec=[float(v[0]) for v in pix2world([x*10+4.5],[y*10+4.5],W)]
                    idx=tree.query_ball_point(unit([ra],[dec])[0],2*np.sin(np.radians(30/3600)/2))
                    near=[]
                    for j in idx:
                        sep=float(np.hypot((mra[j]-ra)*np.cos(np.radians(dec)),mdec[j]-dec)*3600)
                        near.append((sep,float(mmag[j])))
                    near.sort()
                    rings=ring_means(resid_nan,x,y)
                    best_sig=max(SIGMAS,key=lambda s: float(sn_by[s][yi,xi]))
                    s15=float(sn_by[1.5][yi,xi]); s3=float(sn_by[3.0][yi,xi]); s6=float(sn_by[6.0][yi,xi])
                    wing=any(mg<22 and sep<mask_radius(mg)+5 for sep,mg in near) or any(mg<24 and sep<3 for sep,mg in near)
                    rec=dict(prog=prog,cell=cell,x_sp=x,y_sp=y,ra=ra,dec=dec,sn_dedup=p["sn"],best_kernel=p["sigma"],sn15=s15,sn3=s3,sn6=s6,edge_ok=bool(edge_ok),w3=w3,w_peak=float(w[yi,xi]),conn_r_best=float(conn_radius(sn_by[best_sig],x,y)),nearest_sep=near[0][0] if near else np.nan,nearest_mag=near[0][1] if near else np.nan,n_src_30as=len(near),C3_wing_reject=bool(wing),**rings)
                    rec["C1_pass"]=bool(max(s15,s3,s6)>=7 and sum(v>=5 for v in (s15,s3,s6))>=2 and edge_ok and w3>=0.5 and rec["w_peak"]>=0.3)
                    survivors.append(rec)
        print(prog,cell,"done",flush=True)
os.makedirs("work/muse_smoothdwarfs/results",exist_ok=True)
pd.DataFrame(counts).to_csv("work/muse_smoothdwarfs/results/counts.csv",index=False)
pd.DataFrame(cellstats).to_csv("work/muse_smoothdwarfs/results/cells.csv",index=False)
pd.DataFrame(survivors).to_csv("work/muse_smoothdwarfs/results/survivors.csv",index=False)
print("survivors>=6",len(survivors))
