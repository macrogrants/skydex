import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pathlib
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaia4xp")
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def match(roman, gaia, shift_ra_as=0.0, shift_dec_as=0.0):
    # propagate gaia per-source to roman t0_f158 (fallback median epoch)
    t0=roman.t0_f158.values.astype(float)
    med=np.nanmedian(t0); t0=np.where(np.isfinite(t0),t0,med)
    dt=(t0-57388.5)/365.25  # years since J2016.0 approx for ref_epoch handling per-source below
    # per-gaia ref_epoch: dt_g = (t0_mjd - (ref_epoch-2000?) ) -> use yr = 2000+(mjd-51544.5)/365.25; dt = yr - ref_epoch
    yr = 2000.0 + (t0-51544.5)/365.25
    # first pass with median dt per gaia using ref_epoch median propagation to a common epoch (median yr)
    medyr=np.median(yr)
    dmed = medyr - gaia.ref_epoch.values.astype(float)
    ra_p = gaia.ra.values + (np.nan_to_num(gaia.pmra.values)*dmed/3.6e6)/np.cos(np.radians(gaia.dec.values))
    dec_p = gaia.dec.values + np.nan_to_num(gaia.pmdec.values)*dmed/3.6e6
    tree=cKDTree(sph(ra_p,dec_p))
    qra = roman.ra.values + shift_ra_as/3600.0/np.cos(np.radians(roman.dec.values))
    qdec = roman.dec.values + shift_dec_as/3600.0
    dist,idx=tree.query(sph(qra,qdec),k=1); sep0=dist*206265.0
    gg=gaia.iloc[idx].reset_index(drop=True)
    dt_s = yr - gg.ref_epoch.values.astype(float)
    gra = gg.ra.values + (np.nan_to_num(gg.pmra.values)*dt_s/3.6e6)/np.cos(np.radians(gg.dec.values))
    gdec = gg.dec.values + np.nan_to_num(gg.pmdec.values)*dt_s/3.6e6
    sep=np.hypot((gra-qra)*np.cos(np.radians(qdec)), gdec-qdec)*3600.0
    sep=np.where(np.isfinite(sep),sep,sep0)
    hit=(sep0<5.0)&(sep<2.0)
    return hit, sep, gg

for prog in [1049,1062,1084]:
    roman=pd.read_parquet(OUT/f"roman_bright_{prog}.parquet")
    gaia=pd.read_csv(OUT/f"gaia_dr4_box_{prog}.csv", dtype={"source_id":str})
    print(prog,"roman",len(roman),"gaia box",len(gaia),flush=True)
    for label,(dra,ddec) in [("real",(0,0)),("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
        hit,sep,gg=match(roman,gaia,dra,ddec)
        print(f"  {label}: matched {int(hit.sum())}",flush=True)
        if label=="real":
            r=roman.copy()
            r["gaia_sep"]=np.where(hit,sep,np.nan)
            r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
            for c in ["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ref_epoch","teff","logg","mh"]:
                r[f"gaia_{c}"]=np.where(hit,gg[c].values,np.nan)
            r.to_parquet(OUT/f"matched_real_{prog}.parquet",index=False)
            ids=sorted(set(r.loc[hit,"gaia_source_id"].astype(str)))
            print(f"  unique gaia ids {len(ids)}",flush=True)
            pathlib.Path(OUT/f"matched_ids_{prog}.txt").write_text("\n".join(ids))
        else:
            # control counts only; also save control matched ids for class-count comparison later via apxP join in classify (controls classified from same ap_xp table)
            ids=sorted(set(gg.loc[hit,"source_id"].astype(str)))
            pathlib.Path(OUT/f"matched_ids_{prog}_{label}.txt").write_text("\n".join(ids))
            print(f"  unique gaia ids {len(ids)}",flush=True)
print("done")
