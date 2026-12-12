"""Adapted latent/predecessor test (RULES) + epoch summary for pixel passers.
Sky-cell L3 products have no detector id: multi-date => not applicable (dates listed);
single-date => preceding 1-2 visits in same cell (any filter) checked for a bright
(aper02 AB<=17.5) catalogue source within 6 cell px of the candidate pixel."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import glob, numpy as np, pandas as pd
EE=dict(f062=0.80,f087=0.79,f106=0.78,f129=0.71,f158=0.62,f184=0.52)
inp="work/muse_carbonstars/pixel_passed_carbon.csv"
if not os.path.exists(inp): inp="work/muse_carbonstars/candidates_carbon.csv"; print("using",inp)
D=pd.read_csv(inp,dtype={"prog":str})
metas={}
def get_meta(prog):
    if prog not in metas:
        m=pd.concat([pd.read_csv(f,dtype={"visit":str}) for f in glob.glob(f"work/muse_redcompact/cat_links/{prog}/meta_*.csv")],ignore_index=True).drop_duplicates(["cell","visit","filt"])
        m["mjd"]=pd.to_datetime(m.t_mean).map(lambda t:t.to_julian_date()-2400000.5)
        metas[prog]=m
    return metas[prog]
rows=[]
for i,r in D.iterrows():
    prog,cell,x,y=str(r.prog),r.cell,float(r.x),float(r.y)
    cat=pd.read_parquet(f"work/muse_redcompact/cat_links/{prog}/{cell}.parquet")
    cat["visit"]=cat.visit.astype(str); cat["filt"]=cat.filt.astype(str)
    near=cat[np.hypot(cat.x_centroid-x,cat.y_centroid-y)<=4.5].copy()
    m=get_meta(prog); mm=m[m.cell==cell].copy()
    mj={(row.visit,row.filt):row.mjd for row in mm.itertuples()}
    near["mjd"]=[mj.get((v,f),np.nan) for v,f in zip(near.visit,near.filt)]
    dates=sorted(set(np.floor(near.mjd.dropna()).astype(int)))
    rec=dict(ra=float(r.ra),dec=float(r.dec),prog=prog,cell=cell,ndistinct_dates=len(dates),dates_mjd=";".join(map(str,dates)))
    if len(dates)>1:
        rec.update(latent="not applicable (multi-date)",latent_pass=True)
        rows.append(rec); print(rec,flush=True); continue
    # single-date: predecessors in cell visit order (meta time)
    mm=mm.sort_values("mjd").reset_index(drop=True)
    det_filts=["f087","f106","f158","f184","f062","f129"]
    worst=np.nan; details=[]
    used_visits=sorted(set(zip(near.visit,near.filt)))
    for (v,f) in used_visits:
        idx=np.where(((mm.visit==v)&(mm.filt==f)).to_numpy())[0]
        if not len(idx): continue
        k=int(idx[0])
        for back in (1,2):
            if k-back<0: continue
            p=mm.iloc[k-back]
            g=cat[(cat.visit==str(p.visit))&(cat.filt==str(p.filt))]
            if not len(g): continue
            d=np.hypot(g.x_centroid-x,g.y_centroid-y)
            gg=g[d<6.0]
            if len(gg):
                ab=float(31.4-2.5*np.log10(max((gg.aper02_flux/EE.get(str(p.filt),1)).max(),1e-3)))
                worst=ab if np.isfinite(worst) else worst
                worst=min(worst,ab) if np.isfinite(worst) else ab
                details.append(f"prev {p.visit}/{p.filt} brightestAB={ab:.2f} n={len(gg)}")
            else: details.append(f"prev {p.visit}/{p.filt} none within 6px")
    rec.update(latent_prev_brightest_ab=worst,latent_detail="; ".join(details),latent="adapted predecessor test (sky-cell, no detector id)")
    rec["latent_pass"]=bool((not np.isfinite(worst)) or worst>17.5)
    if len(dates)<=1 and not details: rec["latent"]="NOT CHECKED (no predecessor visit in cell)"; rec["latent_pass"]=False
    rows.append(rec); print(rec,flush=True)
pd.DataFrame(rows).to_csv("work/muse_carbonstars/latent_carbon.csv",index=False)
