import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="."; W=ROOT+"/work/muse_agnexpoch"
DEC0=-49.4; cosd=np.cos(np.radians(DEC0))
def xy(ra,dec): return np.column_stack([np.asarray(ra,dtype=float)*3600*cosd,np.asarray(dec,dtype=float)*3600])
meta=pd.read_csv(ROOT+"/work/highz/cat/1062/meta_0.csv",usecols=["visit","filt","t_mean","cell","ra_c","dec_c"],dtype={"visit":str,"cell":str})
meta["visit"]=meta["visit"].str.zfill(13)
vmap=meta.drop_duplicates("visit").set_index("visit")["t_mean"].to_dict()
def epoch_of(v):
    d=str(vmap.get(str(v).zfill(13),""))
    return 0 if d.startswith("2026-09-29") else (1 if d.startswith("2026-10-11") else -1)
cells=meta.drop_duplicates("cell")[["cell","ra_c","dec_c"]].reset_index(drop=True)
ctree=cKDTree(xy(cells.ra_c,cells.dec_c))
def own_cell(ra,dec):
    _,idx=ctree.query(xy([ra],[dec]),k=1); return str(cells.cell.iloc[int(idx[0])])
samples={}
agn=pd.read_csv(W+"/agn_targets_infield.csv"); samples["agn"]=(agn.ra_roman.values,agn.dec_roman.values)
dw=pd.read_csv(W+"/dwarf_catalogue.csv"); samples["dwarf"]=(dw.ra_roman.values,dw.dec_roman.values)
st=pd.read_csv(W+"/ensemble_stars.csv"); samples["star"]=(st.ra.values,st.dec.values)
cols=["ra","dec","psf_flux","psf_flux_err","image_flags","visit","filt"]
for name,(ra,dec) in samples.items():
    # backup pooled
    import shutil; shutil.copy(W+"/points_"+name+".parquet",W+"/points_"+name+"_pooledbak.parquet")
    cell_of=[own_cell(r,d) for r,d in zip(ra,dec)]
    out=[]
    bycell={}
    for i,c in enumerate(cell_of): bycell.setdefault(c,[]).append(i)
    print(name,"cells needed",len(bycell),flush=True)
    for cell,idxs in sorted(bycell.items()):
        D=pd.read_parquet(ROOT+"/work/highz/cat/1062/"+cell+".parquet",columns=cols)
        D["visit"]=D["visit"].astype(str).str.zfill(13)
        tra=ra[idxs]; tdec=dec[idxs]; txy=xy(tra,tdec)
        for (visit,filt),grp in D.groupby(["visit","filt"],sort=True):
            ep=epoch_of(visit)
            if ep<0: continue
            tr=cKDTree(xy(grp.ra.values,grp.dec.values))
            d,ix=tr.query(txy,k=1); okm=d<1.0
            if not okm.any(): continue
            sub=grp.iloc[ix[okm]]; flux=sub.psf_flux.values; err=sub.psf_flux_err.values
            good=np.isfinite(flux)&np.isfinite(err)&(err>0)&(flux/np.where(err==0,np.nan,err)>=3)
            tids_local=np.where(okm)[0][good]
            for j,tl in enumerate(tids_local):
                r=sub.iloc[j]
                out.append((int(idxs[tl]),str(visit),str(filt),int(ep),float(d[tl]),float(r.psf_flux),float(r.psf_flux_err),int(r.image_flags)))
    P=pd.DataFrame(out,columns=["tid","visit","filt","epoch","sep_arcsec","psf_flux","psf_flux_err","image_flags"])
    P.insert(1,"sample",name)
    P.to_parquet(W+"/points_"+name+".parquet",index=False)
    print(name,"points",len(P),"targets",P.tid.nunique() if len(P) else 0,flush=True)
print("DONE01B")
