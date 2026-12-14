import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("03_match")
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaiadr41043xp")
ROMAN_YR=2026.82
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def match(roman,gaia,shift_ra_as=0.0,shift_dec_as=0.0):
    dmed=ROMAN_YR-gaia.ref_epoch.values.astype(float)
    ra_p=gaia.ra.values+(np.nan_to_num(gaia.pmra.values)*dmed/3.6e6)/np.cos(np.radians(gaia.dec.values))
    dec_p=gaia.dec.values+np.nan_to_num(gaia.pmdec.values)*dmed/3.6e6
    tree=cKDTree(sph(ra_p,dec_p))
    qra=roman.ra.values+shift_ra_as/3600.0/np.cos(np.radians(roman.dec.values))
    qdec=roman.dec.values+shift_dec_as/3600.0
    dist,idx=tree.query(sph(qra,qdec),k=1); sep0=dist*206265.0
    gg=gaia.iloc[idx].reset_index(drop=True)
    dt_s=ROMAN_YR-gg.ref_epoch.values.astype(float)
    gra=gg.ra.values+(np.nan_to_num(gg.pmra.values)*dt_s/3.6e6)/np.cos(np.radians(gg.dec.values))
    gdec=gg.dec.values+np.nan_to_num(gg.pmdec.values)*dt_s/3.6e6
    sep=np.hypot((gra-qra)*np.cos(np.radians(qdec)),gdec-qdec)*3600.0
    sep=np.where(np.isfinite(sep),sep,sep0)
    hit=(sep0<5.0)&(sep<2.0)
    return hit,sep,gg
if __name__=="__main__":
    roman=pd.read_parquet(OUT/"roman_bright_1043.parquet")
    gaia=pd.read_csv(OUT/"gaia_union.csv",dtype={"source_id":str})
    print("roman",len(roman),"gaia union",len(gaia),flush=True)
    gcols=["phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ref_epoch","ruwe"]
    for label,(dra,ddec) in [("real",(0,0)),("shift_ra60",(60,0)),("shift_dec_60",(0,-60))]:
        hit,sep,gg=match(roman,gaia,dra,ddec)
        print(f" {label}: matched {int(hit.sum())}",flush=True)
        ids=sorted(set(gg.loc[hit,"source_id"].astype(str)))
        (OUT/f"matched_ids_1043_{label}.txt").write_text("\n".join(ids))
        print(f"  unique gaia ids {len(ids)}",flush=True)
        if label=="real":
            r=roman.copy(); r["prog"]="1043"
            r["gaia_sep"]=np.where(hit,sep,np.nan)
            r["gaia_source_id"]=np.where(hit,gg.source_id.values,"")
            r["gaia_ra_prop"]=np.where(hit,gg.ra.values+(np.nan_to_num(gg.pmra.values)*(ROMAN_YR-gg.ref_epoch.values.astype(float))/3.6e6)/np.cos(np.radians(gg.dec.values)),np.nan)
            r["gaia_dec_prop"]=np.where(hit,gg.dec.values+np.nan_to_num(gg.pmdec.values)*(ROMAN_YR-gg.ref_epoch.values.astype(float))/3.6e6,np.nan)
            for c in gcols: r[f"gaia_{c}"]=np.where(hit,gg[c].values,np.nan)
            r.to_parquet(OUT/"matched_real_1043.parquet",index=False)
    print("done")
