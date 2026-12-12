import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json
import numpy as np, pandas as pd
OUT="work/muse_xray"
def sep(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.deg2rad(dec1))*3600,(np.asarray(dec1)-np.asarray(dec2))*3600)
def ab(f): return 31.4-2.5*np.log10(f) if f and f>0 else np.nan
summary={}
for prog in ["1049","1062"]:
    pos=pd.read_csv(f"{OUT}/target_positions_{prog}.csv")
    near=pd.read_parquet(f"{OUT}/roman_near_{prog}.parquet")
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv")
    cells=meta.drop_duplicates("cell"); side=0.07331 if prog=="1049" else 0.07332
    rc=cells.ra_c.values; dc=cells.dec_c.values
    def in_cells(ra,dec):
        ra=np.asarray(ra,float); dec=np.asarray(dec,float); ins=np.zeros(len(ra),bool)
        for i in range(0,len(ra),2000):
            ins[i:i+2000]=((np.abs(ra[i:i+2000,None]-rc[None,:])<=side/2)&(np.abs(dec[i:i+2000,None]-dc[None,:])<=side/2)).any(axis=1)
        return ins
    near["prim"]=(near.det_significance>=5)&(near.psf_flux>0)&(near.psf_flux/near.psf_flux_err>=3)
    prim=near[near.prim].copy()
    # dedup sources per filter on 1-arcsec grid: median position/flux
    prim["ra_r"]=(prim.ra*3600).round().astype(int); prim["dec_r"]=(prim.dec*3600).round().astype(int)
    src=prim.groupby(["filt","ra_r","dec_r"],observed=True).agg(ra=("ra","median"),dec=("dec","median"),flux=("psf_flux","median"),is_extended=("is_extended","max"),semimajor=("semimajor","median"),nrows=("ra","size")).reset_index()
    src.to_csv(f"{OUT}/roman_sources_dedup_{prog}.csv",index=False)
    print(prog,"dedup sources near targets (all filts)",len(src), src.groupby("filt").size().to_dict(),flush=True)
    vdate={(str(int(v)),str(f).lower()):t for (v,f),t in meta.groupby(["visit","filt"]).t_mean.first().items()}
    # per target (real+shifted) nearest dedup source any-filter and per filter
    out=[]
    for _,t in pos.iterrows():
        s=sep(t.ra,t.dec,src.ra.values,src.dec.values)
        rec=dict(xidx=int(t.xidx),shift=int(t["shift"]),main_id=t.main_id,xra=float(t.ra),xdec=float(t.dec),in_footprint=bool(in_cells([t.ra],[t.dec])[0]))
        j=int(np.argmin(s)); rec["sep_nearest"]=float(s[j]); rec["n_src_3"]=int((s<=3).sum()); rec["n_src_10"]=int((s<=10).sum())
        rec["match3"]=bool(s[j]<=3); rec["match10"]=bool(s[j]<=10)
        if int(t["shift"])==0:
            rec["roman_ra"]=float(src.ra.values[j]); rec["roman_dec"]=float(src.dec.values[j]); rec["roman_filt_nearest"]=str(src.filt.values[j])
            # per-filter nearest source within 3, photometry from rows within 1.5 arcsec of that source (per filter)
            filtinfo={}
            for ff,g in src.groupby("filt",observed=True):
                ss=sep(t.ra,t.dec,g.ra.values,g.dec.values); jj=int(np.argmin(ss))
                if ss[jj]<=3:
                    sra,sdec=float(g.ra.values[jj]),float(g.dec.values[jj])
                    rows=prim[(prim.filt==ff)]
                    rs=sep(sra,sdec,rows.ra.values,rows.dec.values); rows=rows[rs<=1.5].copy()
                    # dedup per visit incl duplicate cells: median flux/err
                    agg=rows.groupby("visit",observed=True).agg(flux=("psf_flux","median"),flux_err=("psf_flux_err","median"),ra=("ra","median"),dec=("dec","median")).reset_index()
                    agg["t_mean"]=[vdate.get((str(int(v)),str(ff).lower()),"") for v in agg.visit]
                    agg["filt"]=str(ff); agg.to_csv(f"{OUT}/epochs2_{prog}_x{int(t.xidx)}_{ff}.csv",index=False)
                    medflux=float(np.median(agg.flux)); 
                    var=None
                    if len(agg)>=2:
                        mags=np.array([ab(f) for f in agg.flux]); imax=np.nanargmax(mags); imin=np.nanargmin(mags)
                        dm=float(mags[imax]-mags[imin]); sig=float(np.hypot(1.0857*agg.flux_err.values[imax]/agg.flux.values[imax],1.0857*agg.flux_err.values[imin]/agg.flux.values[imin]))
                        var=dict(nvisits=int(len(agg)),dmag=round(dm,3),sig=round(sig,3),is_var=bool(dm>0.5 and dm>3*sig),dates=agg.t_mean.tolist(),flux=agg.flux.tolist())
                    filtinfo[str(ff)]=dict(flux=medflux,mag=round(float(ab(medflux)),3),sep=float(ss[jj]),ra=sra,dec=sdec,is_extended=bool(g.is_extended.values[jj]),semimajor=float(g.semimajor.values[jj]),var=var)
            rec["filtinfo_json"]=json.dumps(filtinfo)
            # any-row (no prim cut) nearest within extraction
            sa=sep(t.ra,t.dec,near.ra.values,near.dec.values); rec["sep_anyrow"]=float(sa.min()); rec["n_anyrow_10"]=int((sa<=10).sum())
        out.append(rec)
    O=pd.DataFrame(out); O.to_csv(f"{OUT}/match_dedup_all_{prog}.csv",index=False)
    R=O[O["shift"]==0].copy(); R.to_csv(f"{OUT}/match_dedup_real_{prog}.csv",index=False)
    ctrl={}; 
    for sh in range(5):
        sub=O[(O["shift"]==sh)&(O.in_footprint)]; ctrl[sh]=int(sub.match3.sum()); 
        if sh==0: n0=len(sub)
    seps=R.loc[R.match3,"sep_nearest"].values
    # shifted sep<=3 distribution for comparison (mean count)
    summ=dict(prog=prog,n_xray=len(R),n_match3_real=int(R.match3.sum()),n_match10_real=int(R.match10.sum()),
        shifted_match3_infp={str(k):v for k,v in ctrl.items()},
        sep_median_match3=float(np.median(seps)) if len(seps) else None,
        sep_hist_match3=dict(le1=int((seps<=1).sum()),m1_2=int(((seps>1)&(seps<=2)).sum()),m2_3=int(((seps>2)&(seps<=3)).sum())),
        sep_3_10=int(((R.sep_nearest>3)&(R.sep_nearest<=10)).sum()),
        n_no_src10=int((R.sep_nearest>10).sum()), n_anyrow10=int((R.n_anyrow_10>0).sum()) if "n_anyrow_10" in R else None,
        n_dedup_sources_near=len(src))
    summary[prog]=summ; print(json.dumps(summ,indent=1),flush=True)
json.dump(summary,open(f"{OUT}/match_dedup_summary.json","w"),indent=1)
print("DONE")
