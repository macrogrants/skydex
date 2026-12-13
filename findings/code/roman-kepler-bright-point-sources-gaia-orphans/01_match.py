import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen matching (RULES.md 2026-12-13, A1): PM-propagated Gaia DR3+DR4 vs
# bright Kepler-tile Roman parent; primary radius 1.0"; sensitivities
# 0.5"/2.0"; nearest to 5"; catalogue-position distances; 4 shifted
# controls (+-30" Dec, +-30" RA). Faint control stratum identical.
# Read-only sibling caches; one worker.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
import pyarrow.parquet as pq

OUT="work/muse_keporphanx"; os.makedirs(OUT, exist_ok=True)
ARCSEC=206264.80624709636

def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])
def chord_to_arcsec(c):
    return 2*np.arcsin(np.clip(c/2,0,1))*ARCSEC
def mjd_year(mjd): return 2000.0+(np.asarray(mjd,float)-51544.0)/365.25
def propagate(ra,dec,pmra,pmdec,dt):
    ra=np.asarray(ra,float).copy(); dec=np.asarray(dec,float).copy()
    m=np.isfinite(pmra)&np.isfinite(pmdec)&np.isfinite(dt)
    ra[m]+=(pmra[m]*dt[m]/3.6e6)/np.cos(np.radians(dec[m]))
    dec[m]+=pmdec[m]*dt[m]/3.6e6
    return ra,dec

# ---- parents ----
S=pd.read_parquet("work/muse_kepgaia4new/sample_1087.parquet")
S=S.rename(columns={"mag_f146":"mag"})[["rid","ra","dec","mag","epoch_mjd","n_det","n_dates","sharp_med","nn_arcsec","best_exp","best_det","best_x","best_y"]]
S["parent"]="bright"
C=pq.read_table("work/muse_keppmroman/clusters.parquet",
                columns=["cluster","ra_med","dec_med","mag_med","n","mjd_med","sharp_med","nn_arcsec"]).to_pandas()
C=C[(C.mag_med>20)&(C.mag_med<=21.5)&(C.n>=3)].reset_index(drop=True)
F=pd.DataFrame(dict(rid=-1-C.cluster.values, ra=C.ra_med.values, dec=C.dec_med.values,
                    mag=C.mag_med.values, epoch_mjd=C.mjd_med.values, n_det=C.n.values,
                    n_dates=np.nan, sharp_med=C.sharp_med.values, nn_arcsec=C.nn_arcsec.values,
                    best_exp="", best_det=-1, best_x=np.nan, best_y=np.nan))
F["parent"]="faint"
P=pd.concat([S,F], ignore_index=True); del S,C,F
print("parents", len(P), P.parent.value_counts().to_dict(), flush=True)

# epoch groups (A1)
P["egrp"]=(P.epoch_mjd>61330.0).astype(int)
gyear={g: float(mjd_year(P.loc[P.egrp==g,"epoch_mjd"].median())) for g in (0,1)}
print("group years", gyear, flush=True)

# ---- Gaia catalogues ----
log={}
D4=pd.read_csv("work/muse_kepgaia4new/gaia/gaia4_1087.csv",
               usecols=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag","ref_epoch"], low_memory=False)
n4raw=len(D4); D4=D4.drop_duplicates("source_id"); log["dr4_raw"]=int(n4raw); log["dr4_dedup"]=int(len(D4))
D3=pq.read_table("work/pm/kepler1087/gaia_all.parquet",
                 columns=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag"]).to_pandas()
n3raw=len(D3); D3=D3.drop_duplicates("source_id"); log["dr3_raw"]=int(n3raw); log["dr3_dedup"]=int(len(D3))
D3["ref_epoch"]=2016.0
for D in (D3,D4):
    for c in ("ra","dec","pmra","pmdec","phot_g_mean_mag","ref_epoch"):
        D[c]=pd.to_numeric(D[c], errors="coerce")
print(log, flush=True)

def build(D, year):
    dt=np.where(np.isfinite(D.ref_epoch.values), year-D.ref_epoch.values, np.nan)
    # per-row ref epoch: group-wise dt approximated by row ref_epoch (all 2017.5 DR4 / 2016.0 DR3)
    pra,pdec=propagate(D.ra.values, D.dec.values, D.pmra.values, D.pmdec.values, dt)
    ok=np.isfinite(pra)&np.isfinite(pdec)
    return (cKDTree(unit(pra[ok],pdec[ok])), D.source_id.values[ok], D.phot_g_mean_mag.values[ok],
            cKDTree(unit(D.ra.values[ok],D.dec.values[ok])))

trees={}
for name,D in (("dr3",D3),("dr4",D4)):
    for g in (0,1):
        trees[(name,g)]=build(D, gyear[g])
    print("built",name,flush=True)

def query(tree_pack, ra, dec, rmax=5.0):
    tree,sid,gmag,ctree=tree_pack
    chord=2*np.sin((rmax/ARCSEC)/2)
    d,i=tree.query(unit(ra,dec), distance_upper_bound=chord, workers=1)
    sep=np.where(np.isfinite(d), chord_to_arcsec(np.where(np.isfinite(d),d,0)), np.inf)
    ok=np.isfinite(d)&(i<len(sid)); out_sid=np.where(ok, sid[np.where(ok,i,0)], -1)
    out_g=np.where(ok, gmag[np.where(ok,i,0)], np.nan)
    dc,ic=ctree.query(unit(ra,dec), distance_upper_bound=chord, workers=1)
    sepc=np.where(np.isfinite(dc), chord_to_arcsec(np.where(np.isfinite(dc),dc,0)), np.inf)
    okc=np.isfinite(dc)&(ic<len(sid)); out_sidc=np.where(okc, sid[np.where(okc,ic,0)], -1)
    return sep,out_sid,out_g,sepc,out_sidc

res={}
shifts={"real":(0.0,0.0),"dec_p30":(0.0,30.0),"dec_m30":(0.0,-30.0),
        "ra_p30":(30.0,0.0),"ra_m30":(-30.0,0.0)}
for sname,(dra_arcsec,ddec_arcsec) in shifts.items():
    dra=dra_arcsec/np.cos(np.radians(P.dec.values))/3600.0; ddec=ddec_arcsec/3600.0
    qra=(P.ra.values+dra)%360.0; qdec=P.dec.values+ddec
    cols={}
    for cat in ("dr3","dr4"):
        sep=np.full(len(P),np.inf); sid=np.full(len(P),-1,dtype=np.int64); gm=np.full(len(P),np.nan)
        sepc=np.full(len(P),np.inf); sidc=np.full(len(P),-1,dtype=np.int64)
        for g in (0,1):
            m=(P.egrp.values==g)
            a,b,c,dd,e=query(trees[(cat,g)], qra[m], qdec[m])
            sep[m]=a; sid[m]=b; gm[m]=c; sepc[m]=dd; sidc[m]=e
        cols[f"{cat}_dprop"]=sep; cols[f"{cat}_id"]=sid; cols[f"{cat}_g"]=gm
        cols[f"{cat}_dcat"]=sepc; cols[f"{cat}_idcat"]=sidc
    if sname=="real":
        R=P.copy()
        for k,v in cols.items(): R[k]=v
    else:
        M=pd.DataFrame({"rid":P.rid.values,"parent":P.parent.values})
        for k,v in cols.items(): M[k]=v
        M.to_parquet(f"{OUT}/match_shift_{sname}.parquet", compression="zstd")
    print("shift done",sname,flush=True); del cols

R.to_parquet(f"{OUT}/match_real.parquet", compression="zstd")
json.dump(log, open(f"{OUT}/match_log.json","w"), indent=2)
print("saved", len(R), log)
