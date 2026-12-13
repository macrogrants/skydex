import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_radiocounter"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def angdist_deg(ra,dec,ra2,dec2):
    return np.degrees(2*np.arcsin(np.clip(np.linalg.norm(unit(ra,dec)-unit(ra2,dec2),axis=-1)/2,0,1))) if np.ndim(ra) else float(np.degrees(2*np.arcsin(np.clip(np.linalg.norm(unit(ra,dec)-unit(ra2,dec2))/2,0,1))))
summary={}
for prog in ["1062","1084"]:
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv").drop_duplicates("cell")
    rc=meta.ra_c.values.astype(float); dc=meta.dec_c.values.astype(float)
    tree=cKDTree(unit(rc,dc))
    def in_foot(ra,dec):
        ra=np.asarray(ra,float); dec=np.asarray(dec,float)
        if prog=="1062":
            side=0.07330368973235579; ins=np.zeros(len(ra),bool)
            for i in range(0,len(ra),1000):
                half_ra=(side/2)/np.cos(np.deg2rad(dec[i:i+1000]))[:,None]
                ins[i:i+1000]=((np.abs(ra[i:i+1000,None]-rc[None,:])<=half_ra)&(np.abs(dec[i:i+1000,None]-dc[None,:])<=side/2)).any(axis=1)
            return ins
        else:
            dist,_=tree.query(unit(ra,dec),k=1)
            ang=np.degrees(2*np.arcsin(np.clip(dist/2,0,1)))
            return ang<=0.055
    # area on correct metric
    gx,gy=np.meshgrid(np.arange(rc.min()-0.1,rc.max()+0.1,0.005),np.arange(dc.min()-0.1,dc.max()+0.1,0.005))
    inside=in_foot(gx.ravel(),gy.ravel()).reshape(gx.shape)
    area=float(inside.sum()*(0.005**2)*np.cos(np.deg2rad(dc.mean())))
    print(prog,"area_deg2",round(area,3),"cells",len(meta))
    summary[prog]=dict(area_deg2=area,n_cells=int(len(meta)))
    cats=[]
    if prog=="1084": cats=[("vlass","radio_raw_1084_vlass.csv"),("first","radio_raw_1084_first.csv")]
    else: cats=[("vlass","radio_raw_1062_vlass.csv"),("first","radio_raw_1062_first.csv"),("racs_low","radio_raw_1062_racs_low_grid.csv")]
    for cat,fname in cats:
        try: d=pd.read_csv(f"{OUT}/{fname}")
        except Exception as e: print(prog,cat,"missing",e); continue
        if len(d)==0:
            d.to_csv(f"{OUT}/radio_clean_{prog}_{cat}.csv",index=False); summary[prog][cat]=dict(n_raw=0,n_foot=0,n_clean=0); print(prog,cat,"raw0"); continue
        if cat=="vlass":
            d["ra_deg"]=d["_RAJ2000"].astype(float); d["dec_deg"]=d["_DEJ2000"].astype(float); d["radio_id"]=d["CompName"].astype(str)
            d["flux_mJy"]=np.where(d["Ftot"].astype(float)>0,d["Ftot"].astype(float),d["Fpeak"].astype(float)); d["fluxpeak_mJy"]=d["Fpeak"].astype(float)
            d["clean"]=(d["QualFlag"].astype(float)==0)&(d["MainSample"].astype(float)==1)&(d["Fpeak"].astype(float)>0)
        elif cat=="first":
            d["ra_deg"]=d["_RAJ2000"].astype(float); d["dec_deg"]=d["_DEJ2000"].astype(float); d["radio_id"]=d["FIRST"].astype(str)
            d["flux_mJy"]=d["Fint"].astype(float); d["fluxpeak_mJy"]=d["Fpeak"].astype(float)
            d["clean"]=(d["p(S)"].astype(float)<0.05)&(d["Fpeak"].astype(float)>0)
        else:
            d["ra_deg"]=d["ra"].astype(float); d["dec_deg"]=d["dec"].astype(float); d["radio_id"]=d["source_name"].astype(str)
            d["flux_mJy"]=d["total_flux_source"].astype(float); d["fluxpeak_mJy"]=d["peak_flux"].astype(float)
            d["clean"]=(d["total_flux_source"].astype(float)>0)&(d["peak_flux"].astype(float)>0)
        d["in_footprint"]=in_foot(d.ra_deg.values,d.dec_deg.values)
        foot=d[d.in_footprint].copy(); clean=foot[foot.clean].copy()
        clean.to_csv(f"{OUT}/radio_clean_{prog}_{cat}.csv",index=False)
        foot.to_csv(f"{OUT}/radio_foot_{prog}_{cat}.csv",index=False)
        summary[prog][cat]=dict(n_raw=int(len(d)),n_foot=int(len(foot)),n_clean=int(len(clean)))
        print(prog,cat,"raw",len(d),"foot",len(foot),"clean",len(clean),"flux med",float(clean.flux_mJy.median()) if len(clean) else None,"max",float(clean.flux_mJy.max()) if len(clean) else None)
json.dump(summary,open(f"{OUT}/02_clean_summary.json","w"),indent=1)
print("DONE")
