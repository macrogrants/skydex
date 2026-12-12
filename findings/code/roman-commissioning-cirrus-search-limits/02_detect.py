import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS, background_large, detect, dedup, morphology, pix2world, mask_radius, SPX, SIGMAS
from scipy.spatial import cKDTree
TH=[4,5,6,7,8,10]
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float)); return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
os.makedirs("work/muse_cirrus/results",exist_ok=True); os.makedirs("work/muse_cirrus/maps",exist_ok=True)
counts=[]; survivors=[]; cellstats=[]
for prog,B in BLOCKS.items():
    merged=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","fl158","m158"])
    m=merged[merged.fl158>0].reset_index(drop=True); tree=cKDTree(unit(m.ra.values,m.dec.values)); mmag=m.m158.values; mra=m.ra.values; mdec=m.dec.values
    for cell in B["cells"]:
        path=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"
        if not os.path.exists(path): cellstats.append(dict(prog=prog,cell=cell,status="missing")); continue
        z=np.load(path); sb,w,fin=z["sb"],z["w"],z["fin"]; W=tuple(z["W"])
        bg,resid,resid_nan=background_large(sb,w)
        finres=resid_nan[np.isfinite(resid_nan)]
        wt=w.copy(); wt[:110,:]=0; wt[-110:,:]=0; wt[:,:110]=0; wt[:,-110:]=0
        cs=dict(prog=prog,cell=cell,status="ok",ra_c=float(z["ra_c"]),dec_c=float(z["dec_c"]),valid_area_deg2=float(((w>=0.3).sum()*SPX**2)/3600**2),area_trimmed_deg2=float(((wt>=0.3).sum()*SPX**2)/3600**2),fin_frac=float(fin.mean()),usable_frac=float((w>=0.3).mean()),resid_robust_sigma_nJy_as2=float(1.4826*np.median(np.abs(finres-np.median(finres)))) if finres.size else np.nan)
        modes={"real":(resid,w),"invert":(-resid,w),"rot180":(np.rot90(resid,2).copy(),w),"roll":(np.roll(resid,shift=(137,-89),axis=(0,1)).copy(),w)}
        for mode,(r_,w_) in modes.items():
            kernels,peaks=detect(r_,w_)
            for sig in SIGMAS:
                if mode=="real": cs[f"real_sigmaSN_{sig}"]=kernels[sig]["sigma_sn"]
                for t in TH: counts.append(dict(prog=prog,cell=cell,mode=mode,kernel=sig,thresh=t,n=int(sum(1 for p in peaks if p["sigma"]==sig and p["sn"]>=t))))
            for t in TH: counts.append(dict(prog=prog,cell=cell,mode=mode,kernel="dedup",thresh=t,n=len(dedup(peaks,t))))
            if mode=="real":
                np.savez_compressed(f"work/muse_cirrus/maps/{prog}_f158_{cell}_sn.npz",**{f"sn_{sig}":kernels[sig]["sn"] for sig in SIGMAS},**{f"sm_{sig}":kernels[sig]["sm"] for sig in SIGMAS},resid=resid,bg=bg)
                for p in dedup(peaks,6.0):
                    x,y=p["x"],p["y"]; xi,yi=int(round(x)),int(round(y))
                    edge_ok = x>=110 and y>=110 and x<500-110 and y<500-110
                    w12=float(kernels[12.0]["den"][yi,xi])
                    ra,dec=[float(v[0]) for v in pix2world([x*10+4.5],[y*10+4.5],W)]
                    idx=tree.query_ball_point(unit([ra],[dec])[0],2*np.sin(np.radians(60/3600)/2))
                    near=[]
                    for j in idx:
                        sep=float(np.hypot((mra[j]-ra)*np.cos(np.radians(dec)),mdec[j]-dec)*3600); near.append((sep,float(mmag[j]),float(mra[j]),float(mdec[j])))
                    near.sort()
                    sn_by={sig:kernels[sig]["sn"] for sig in SIGMAS}; sm_by={sig:kernels[sig]["sm"] for sig in SIGMAS}
                    best_sig=max([s for s in SIGMAS if s>=6],key=lambda s: float(sn_by[s][yi,xi]))
                    morph=morphology(sn_by[best_sig],resid_nan,x,y)
                    wing_bright=any(mg<22 and sep<mask_radius(mg)+10 for sep,mg,_,_ in near)
                    wing_faint=any(mg<24 and sep<10 for sep,mg,_,_ in near)
                    req=max(morph["equiv_r_as"],10.0)
                    def cnt(rlo,rhi):
                        return sum(1 for sep,mg,_,_ in near if mg<24 and sep>=rlo and sep<rhi)
                    nin=cnt(0,req); nann=cnt(req,3*req) if req<=20 else cnt(req,60)
                    area_in=np.pi*req**2; area_ann=np.pi*((min(3*req,60))**2-req**2) if req<60 else 1.0
                    dens_ratio=float((nin/area_in)/(nann/area_ann)) if nann>0 and area_ann>0 else np.nan
                    sb_best=float(sm_by[best_sig][yi,xi]); mu_best=float(31.4-2.5*np.log10(sb_best)) if sb_best>0 else np.nan
                    rec=dict(prog=prog,cell=cell,x_sp=x,y_sp=y,ra=ra,dec=dec,sn_dedup=p["sn"],best_kernel_dedup=p["sigma"],best_kernel_ge6=float(best_sig),
                             sn3=float(sn_by[3.0][yi,xi]),sn6=float(sn_by[6.0][yi,xi]),sn12=float(sn_by[12.0][yi,xi]),sn24=float(sn_by[24.0][yi,xi]),
                             sb_best_nJy_as2=sb_best,mu_best=mu_best,edge_ok=bool(edge_ok),w12=w12,w_peak=float(w[yi,xi]),
                             nearest_sep=near[0][0] if near else np.nan,nearest_mag=near[0][1] if near else np.nan,nearest_ra=near[0][2] if near else np.nan,nearest_dec=near[0][3] if near else np.nan,
                             n_src_60as=len(near),wing_bright=bool(wing_bright),wing_faint=bool(wing_faint),dens_n_in=nin,dens_ratio=dens_ratio,
                             **morph)
                    rec["C1_pass"]=bool(edge_ok and w12>=0.5 and rec["w_peak"]>=0.3 and max(rec["sn6"],rec["sn12"],rec["sn24"])>=7 and sum(v>=5 for v in (rec["sn3"],rec["sn6"],rec["sn12"],rec["sn24"]))>=2)
                    rec["C2_pass"]=bool(morph["major_as"]>=60 and morph["ratio"]>=1.8 and morph["equiv_r_as"]>=10 and (not np.isfinite(morph["cross_flank_ratio"]) or morph["cross_flank_ratio"]<0.5))
                    rec["C3_wing_reject"]=bool(wing_bright or wing_faint)
                    rec["C3_density_reject"]=bool(nin>=5 and np.isfinite(dens_ratio) and dens_ratio>3)
                    survivors.append(rec)
        cellstats.append(cs); print(prog,cell,"done",flush=True)
pd.DataFrame(counts).to_csv("work/muse_cirrus/results/counts.csv",index=False)
pd.DataFrame(cellstats).to_csv("work/muse_cirrus/results/cells.csv",index=False)
pd.DataFrame(survivors).to_csv("work/muse_cirrus/results/survivors.csv",index=False)
print("survivors>=6 deduped",len(survivors))
