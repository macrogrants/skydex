import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
"""Tier-1 dwarf-candidate rates in frozen muse_voids void union vs control area.
RULES.md frozen 2026-12-13 before this script was run. Read-only inputs:
work/muse_mergers/parent_<prog>.parquet, work/muse_voids/centres_<prog>.csv,
work/muse_voids/regions_all.csv, work/muse_clusters/cat/sample2_<prog>.parquet,
work/muse_photoz/sample_photoz.parquet (1084 descriptive only)."""
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree

PROGS=[1049,1062,1084]
def unit(ra,dec):
    ra,dec=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def sep_arcsec(ra1,dec1,ra2,dec2):
    return np.degrees(2*np.arcsin(np.minimum(1,np.linalg.norm(unit(ra1,dec1)-unit(ra2,dec2),axis=1)/2)))*3600

regions=pd.read_csv("work/muse_voids/regions_all.csv",dtype={"prog":int})
regions=regions[regions.limit=="full"].copy()
assert len(regions)==20, len(regions)

counts={}; area_rows=[]; region_rows=[]; tier2_all=[]
pz_note="not checked (no wave-3 table for 1049/1062)"
for prog in PROGS:
    cen=pd.read_csv(f"work/muse_voids/centres_{prog}.csv")
    elig=cen[cen.eligible==True]; void=cen[(cen.eligible==True)&(cen.void_full==True)]
    # --- area on 0.25 arcmin grid in tangent degrees (x,y of centres file are deg offsets)
    step=0.25/60.0; R=4.0/60.0
    x0,x1=elig.x.min()-R,elig.x.max()+R; y0,y1=elig.y.min()-R,elig.y.max()+R
    xs=np.arange(x0,x1,step); ys=np.arange(y0,y1,step)
    gx,gy=np.meshgrid(xs,ys); pts=np.c_[gx.ravel(),gy.ravel()]
    d_elig,_=cKDTree(elig[["x","y"]].values).query(pts,k=1)
    d_void,_=cKDTree(void[["x","y"]].values).query(pts,k=1)
    searched=d_elig<=R; in_void_area_mask=searched&(d_void<=R)
    cell_area_arcmin2=(0.25)**2
    area_void=float(in_void_area_mask.sum()*cell_area_arcmin2); area_ctrl=float((searched&~in_void_area_mask).sum()*cell_area_arcmin2)
    area_rows.append(dict(prog=prog,n_eligible_centres=len(elig),n_void_centres=len(void),
                          area_void_arcmin2=area_void,area_ctrl_arcmin2=area_ctrl,
                          area_void_deg2=area_void/3600,area_ctrl_deg2=area_ctrl/3600))
    # void centres in tangent coords for source membership: use ra/dec directly
    vtree=cKDTree(unit(void.ra,void.dec))
    chord=2*np.sin(np.radians(4.0/60/2))
    parent=pd.read_parquet(f"work/muse_mergers/parent_{prog}.parquet")
    # colour match to sample2 within 0.6 arcsec
    s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","C1","m158"])
    stree=cKDTree(unit(s2.ra,s2.dec)); ch06=2*np.sin(np.radians(0.6/3600/2))
    dist,idx=stree.query(unit(parent.ra,parent.dec),k=1)
    parent["C1_match"]=np.where(dist<=ch06, s2.C1.values[np.clip(idx,0,len(s2)-1)], np.nan)
    parent["colour_ok"]=np.isfinite(parent.C1_match)&(parent.C1_match>=-0.5)&(parent.C1_match<=2.5)
    tier1=parent[(parent.m158>=22.0)&(parent.m158<=24.0)&(parent.r50>=0.20)&(parent.r50<=1.00)
                 &(parent.semimajor>=0.20)&(parent.semimajor<=1.50)&(parent.ellipticity<=0.75)
                 &(parent.nn_distance>=2.0)&(parent.colour_ok)].copy()
    # in-void?
    hits=vtree.query_ball_point(unit(tier1.ra,tier1.dec),r=chord)
    tier1["in_void"]=[len(h)>0 for h in hits]
    # also parent in-void (for per-galaxy fractions): all parent rows
    phits=vtree.query_ball_point(unit(parent.ra,parent.dec),r=chord)
    parent_invoid=np.array([len(h)>0 for h in phits])
    # region assignment (nearest region centre, same field)
    reg=regions[regions.prog==prog]
    def assign(df):
        out=np.full(len(df),-1,int); best=np.full(len(df),1e18)
        for _,r in reg.iterrows():
            s=sep_arcsec(df.ra.values,df.dec.values,np.full(len(df),r.centre_ra),np.full(len(df),r.centre_dec))
            m=s<best; out[m]=int(r.region_id); best[m]=s[m]
        return out
    tier1["region_id"]=assign(tier1)
    # mu_r50 proxy
    tier1["mu_r50"]=tier1.m158+2.5*np.log10(np.pi*tier1.r50.values**2)
    # bright-neighbour guard for Tier2: parent m<20 within 20 arcsec (excluding self handled by m<20 vs tier1 m>=22)
    bright=parent[parent.m158<20.0]
    btree=cKDTree(unit(bright.ra,bright.dec)); ch20=2*np.sin(np.radians(20/3600/2))
    bhits=btree.query_ball_point(unit(tier1.ra,tier1.dec),r=ch20)
    tier1["bright20_n"]=[len(h) for h in bhits]
    tier1.to_parquet(f"work/muse_voiddwarfs/tier1_{prog}.parquet",index=False)
    # counts
    nv=int(tier1.in_void.sum()); nc=int((~tier1.in_void).sum())
    npar_v=int(parent_invoid.sum()); npar_c=int((~parent_invoid).sum())
    rv=nv/(area_void/3600) if area_void>0 else np.nan; rc=nc/(area_ctrl/3600) if area_ctrl>0 else np.nan
    ev=np.sqrt(nv)/(area_void/3600) if area_void>0 else np.nan; ec=np.sqrt(nc)/(area_ctrl/3600) if area_ctrl>0 else np.nan
    ratio=rv/rc if rc>0 else np.nan
    ratio_err=ratio*np.sqrt((1/nv if nv>0 else np.nan)+(1/nc if nc>0 else np.nan)) if nv>0 and nc>0 else np.nan
    c=dict(prog=prog,n_parent=len(parent),n_parent_invoid=npar_v,n_parent_ctrl=npar_c,
           n_tier1=nv+nc,n_tier1_void=nv,n_tier1_ctrl=nc,
           area_void_deg2=area_void/3600,area_ctrl_deg2=area_ctrl/3600,
           rate_void_per_deg2=rv,rate_void_err=ev,rate_ctrl_per_deg2=rc,rate_ctrl_err=ec,
           rate_ratio=ratio,rate_ratio_err=ratio_err,
           frac_tier1_of_parent_void=(nv/npar_v if npar_v else np.nan),
           frac_tier1_of_parent_ctrl=(nc/npar_c if npar_c else np.nan),
           n_tier1_colour_matched=int(tier1.C1_match.notna().sum()))
    if prog==1084:
        try:
            pz=pd.read_parquet("work/muse_photoz/sample_photoz.parquet")
            zc=[c for c in pz.columns if "z" in c.lower()][:8]
            # tier as in muse_voids A2: finite z_phot, 0.05<=z<0.5, not outlier (columns inspected at runtime)
            zt=pz[np.isfinite(pz.z_phot.values)&(pz.z_phot.values>=0.05)&(pz.z_phot.values<0.5)&(pz.is_outlier.values==False)] if ("z_phot" in pz.columns and "is_outlier" in pz.columns) else pz.iloc[0:0]
            if len(zt):
                t=cKDTree(unit(zt.ra,zt.dec)); ch1=2*np.sin(np.radians(1/3600/2))
                d,ii=t.query(unit(tier1.ra,tier1.dec),k=1)
                zm=np.where(d<=ch1, zt.z_phot.values[np.clip(ii,0,len(zt)-1)], np.nan)
                tier1["z_phot"]=zm; tier1.to_parquet(f"work/muse_voiddwarfs/tier1_{prog}.parquet",index=False)
                c["photoz_matched_void"]=int(np.nansum(tier1.in_void.values&np.isfinite(zm)))
                c["photoz_matched_ctrl"]=int(np.nansum((~tier1.in_void.values)&np.isfinite(zm)))
                c["photoz_median_void"]=float(np.nanmedian(zm[tier1.in_void.values])) if np.any(np.isfinite(zm[tier1.in_void.values])) else None
                c["photoz_median_ctrl"]=float(np.nanmedian(zm[~tier1.in_void.values])) if np.any(np.isfinite(zm[~tier1.in_void.values])) else None
                pz_note="1084 descriptive only: wave-3 NMAD 0.086 valid z<0.5, slope 0.24 (inherited); 1049/1062 not checked"
            else:
                c["photoz_note"]="1084 wave-3 table present but tier columns/rows empty; not checked"
        except Exception as e:
            c["photoz_note"]=f"1084 photoz match failed ({e!r}); not checked"
    else:
        c["photoz_note"]=pz_note
    counts[str(prog)]=c
    # per-region
    for _,r in reg.iterrows():
        sub=tier1[(tier1.region_id==int(r.region_id))]
        region_rows.append(dict(prog=prog,region_id=int(r.region_id),centre_ra=r.centre_ra,centre_dec=r.centre_dec,
                                n_cells=int(r.n_cells),n_tier1_assigned=len(sub),n_tier1_invoid=int(sub.in_void.sum())))
    # Tier-2: in-void, nn>=3, bright20_n==0; up to 3 per region by mu_r50 desc, nn desc, ra asc
    cand=tier1[tier1.in_void&(tier1.nn_distance>=3.0)&(tier1.bright20_n==0)].copy()
    cand=cand.sort_values(["region_id","mu_r50","nn_distance","ra"],ascending=[True,False,False,True])
    t2=cand.groupby("region_id").head(3).copy()
    t2["prog"]=prog; t2["tid"]=[f"VD-{prog}-R{int(rr):02d}-{k+1}" for k,rr in enumerate(t2.region_id.values)]
    # re-rank ids within region properly
    t2=t2.sort_values(["region_id","mu_r50","nn_distance","ra"],ascending=[True,False,False,True]).reset_index(drop=True)
    seen={}
    ids=[]
    for rr in t2.region_id.values:
        seen[rr]=seen.get(rr,0)+1; ids.append(f"VD-{prog}-R{int(rr):02d}-{seen[rr]}")
    t2["tid"]=ids
    tier2_all.append(t2)
    print(prog,"tier1",nv+nc,"void",nv,"ctrl",nc,"area_deg2 void/ctrl",area_void/3600,area_ctrl/3600,"tier2",len(t2),flush=True)

T2=pd.concat(tier2_all,ignore_index=True) if tier2_all else pd.DataFrame()
cols=["tid","prog","region_id","ra","dec","m158","r50","semimajor","semiminor","ellipticity","nn_distance","C1_match","mu_r50","bright20_n","rep_cell","rep_x","rep_y","rep_visit","nvis","sn08","z_phot"] if "z_phot" in T2.columns else ["tid","prog","region_id","ra","dec","m158","r50","semimajor","semiminor","ellipticity","nn_distance","C1_match","mu_r50","bright20_n","rep_cell","rep_x","rep_y","rep_visit","nvis","sn08"]
cols=[c for c in cols if c in T2.columns]
T2[cols].to_csv("work/muse_voiddwarfs/tier2_targets.csv",index=False)
pd.DataFrame(area_rows).to_csv("work/muse_voiddwarfs/areas.csv",index=False)
pd.DataFrame(region_rows).to_csv("work/muse_voiddwarfs/per_region.csv",index=False)
# pooled rates
nv=sum(c["n_tier1_void"] for c in counts.values()); nc=sum(c["n_tier1_ctrl"] for c in counts.values())
av=sum(c["area_void_deg2"] for c in counts.values()); ac=sum(c["area_ctrl_deg2"] for c in counts.values())
pooled=dict(n_tier1_void=nv,n_tier1_ctrl=nc,area_void_deg2=av,area_ctrl_deg2=ac,
            rate_void=nv/av,rate_ctrl=nc/ac,rate_ratio=(nv/av)/(nc/ac) if nc and ac else None,
            rate_ratio_err=((nv/av)/(nc/ac))*np.sqrt(1/nv+1/nc) if nv and nc else None)
out=dict(per_field=counts,pooled=pooled,photoz_note=pz_note,n_regions=len(regions),n_tier2=len(T2))
json.dump(out,open("work/muse_voiddwarfs/counts.json","w"),indent=2,default=str)
print(json.dumps(out,indent=2,default=str)[:4000],flush=True)
print("tier2\n",T2[cols].to_string(index=False) if len(T2) else "(none)",flush=True)
