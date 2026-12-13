import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Tier B visit test (all fields) per RULES sec.7B: highz L3 visit catalogues, real + shifted +10RA control.
import glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_gaia4var/results")
def collect(prog,ras,decs,lab):
    cosd=np.cos(np.radians(float(np.median(decs)))); tree_pts=np.column_stack([np.asarray(ras)*cosd,np.asarray(decs)])
    cells=[]
    files=sorted(glob.glob(os.path.join(ROOT,f"work/highz/cat/{prog}/*.parquet")))
    cols=["ra","dec","psf_flux","psf_flux_err","visit","filt"]
    for fi,f in enumerate(files):
        try: d=pd.read_parquet(f,columns=cols)
        except Exception: continue
        d=d[np.isfinite(d.psf_flux)&np.isfinite(d.psf_flux_err)&(d.psf_flux_err>0)&(d.psf_flux>0)]
        if not len(d): continue
        tr=cKDTree(np.column_stack([d.ra.values*cosd,d.dec.values]))
        # ball query: a tile file stacks many (visit,filt) coadds; collect ALL rows within 0.6arcsec, not just nearest
        hits=tr.query_ball_point(tree_pts,r=0.6/3600.0)
        rows_idx=[]; star_idx=[]
        for si,hl in enumerate(hits):
            rows_idx.extend(hl); star_idx.extend([si]*len(hl))
        if not rows_idx: continue
        sub=d.iloc[rows_idx].copy(); sub["star_idx"]=star_idx
        sub["sep"]=np.hypot((sub.ra.values-np.asarray(ras)[star_idx])*cosd,(sub.dec.values-np.asarray(decs)[star_idx]))*3600.0
        cells.append(sub)
        if fi%200==0: print(prog,lab,"file",fi,flush=True)
    if not cells: return pd.DataFrame(columns=cols+["star_idx","sep"])
    C=pd.concat(cells,ignore_index=True)
    # per (star,visit,filt) cell: median flux, median err (of rows), n
    agg=C.groupby(["star_idx","visit","filt"],observed=True).agg(flux=("psf_flux","median"),err=("psf_flux_err","median"),n=("psf_flux","size"),sep=("sep","median")).reset_index()
    agg=agg[np.isfinite(agg.flux)&np.isfinite(agg.err)&(agg.flux>0)&(agg.err>0)]
    return agg
def tierb(stars,agg,apply_offsets=True):
    # ensemble offsets per (visit,filt) on real stars only computed outside; here agg already corrected if requested via closure dict OFF
    rows=[]
    for i,(sid,sub0) in enumerate(stars):
        for filt,sub in sub0.groupby("filt",observed=True):
            s=sub.copy()
            if apply_offsets:
                offv=np.array([OFF.get((str(v),str(filt)),0.0) for v in s.visit])
                keep=~(np.isfinite(offv)&(np.abs(offv)>=0.10))
                s=s[keep]
                if len(s):
                    o=np.array([OFF.get((str(v),str(filt)),0.0) for v in s.visit]); m=np.isfinite(o)&(np.abs(o)>=0.02)
                    s=s.assign(flux=np.where(m,s.flux.values/(1.0+o),s.flux.values),err=np.where(m,s.err.values/(1.0+o),s.err.values))
            if len(s)<3: continue
            fl=s.flux.values; er=s.err.values; med=np.median(fl)
            if med<=0: continue
            rngv=fl.max()-fl.min(); imx=int(np.argmax(fl)); imn=int(np.argmin(fl))
            sig=np.sqrt(er[imx]**2+er[imn]**2); w=1.0/er**2; mean=np.sum(w*fl)/np.sum(w); chi2=np.sum(w*(fl-mean)**2); dof=max(len(fl)-1,1)
            rows.append(dict(source_id=sid,filt=str(filt),nvisit=len(s),frac_range=float(rngv/med),range_sig=float(rngv/sig if sig>0 else np.nan),chi2dof=float(chi2/dof),medflux=float(med),pass_tierb=bool(rngv/med>=0.15 and rngv/sig>=4 and chi2/dof>=5)))
    return pd.DataFrame(rows)

allrows=[]
for prog in ("1049","1062","1084"):
    G=pd.read_csv(os.path.join(OUT,f"deduped_{prog}.csv"),dtype={"source_id":str})
    base=G[G.tier.isin(["primary_pm","secondary_nopm_cat"])].copy().reset_index(drop=True)
    cosd=np.cos(np.radians(float(np.median(base.dec_prop.values))))
    for lab,dra in [("real",0.0),("shift_ra10",10.0)]:
        ras=base.ra_prop.values+dra/3600.0/cosd; decs=base.dec_prop.values
        agg=collect(prog,ras,decs,lab)
        agg.to_csv(os.path.join(OUT,f"tierB_cells_{prog}_{lab}.csv"),index=False)
        print(prog,lab,f"cells rows={len(agg)} stars_with_cells={agg.star_idx.nunique() if len(agg) else 0}",flush=True)
        if lab=="real":
            # ensemble offsets from real cells
            global OFF; OFF={}
            meds=agg.groupby(["star_idx","filt"],observed=True).flux.transform("median"); agg2=agg.assign(ratio=agg.flux.values/meds.values)
            agg2=agg2[np.isfinite(agg2.ratio)]
            for (v,f),ss in agg2.groupby(["visit","filt"],observed=True):
                if len(ss)>=5: OFF[(str(v),str(f))]=float(ss.ratio.median()-1.0)
            pd.DataFrame([dict(visit=k[0],filt=k[1],offset=v) for k,v in OFF.items()]).to_csv(os.path.join(OUT,f"tierB_offsets_{prog}.csv"),index=False)
            print(prog,"offset cells",len(OFF),"maxabs",max([abs(v) for v in OFF.values()],default=0))
        stars=[]
        for i,row in base.iterrows():
            sub=agg[agg.star_idx==i] if len(agg) else agg
            stars.append((str(row.source_id),sub))
        R=tierb(stars,agg,apply_offsets=True)
        Rraw=tierb(stars,agg,apply_offsets=False)
        R=R.merge(Rraw[["source_id","filt","pass_tierb"]].rename(columns={"pass_tierb":"pass_raw"}),on=["source_id","filt"],how="left") if len(R) and len(Rraw) else R
        if not len(R): R=pd.DataFrame(columns=["source_id","filt","nvisit","frac_range","range_sig","chi2dof","medflux","pass_tierb","pass_raw"])
        for c in ["prog","control"]: R[c]=prog if c=="prog" else lab
        # attach novel/prior flags
        fmap=dict(zip(base.source_id.astype(str),base.novel_dr4)); R["novel_dr4"]=R.source_id.map(fmap)
        allrows.append(R)
        print(prog,lab,f"tierB filter-passes={int(R.pass_tierb.sum()) if len(R) else 0} stars>=1filter={R.loc[R.pass_tierb,'source_id'].nunique() if len(R) else 0}",flush=True)
T=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
T.to_csv(os.path.join(OUT,"tierB_results.csv"),index=False)
print(T.groupby(["prog","control"]).pass_tierb.agg(["sum","count"]) if len(T) else "empty")
