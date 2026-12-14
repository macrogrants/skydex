import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen matching (RULES.md 2026-12-13): PM-propagated Gaia DR3(+DR4 if the
# box was fetched) vs 1026 bright+faint parents; primary radius 1.0";
# sensitivities 0.5"/2.0"; nearest to 5"; catalogue-position distances;
# 4 shifted controls (+-30" Dec, +-30" RA). Single Roman epoch MJD
# 61336.17006 -> decimal year via 51544.0 convention.
import json, os.path, numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT="work/muse_1026orphan"; ARCSEC=206264.80624709636
ROMAN_YEAR=2000.0+(61336.17006-51544.0)/365.25
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)])
def chord_to_arcsec(c): return 2*np.arcsin(np.clip(c/2,0,1))*ARCSEC
def propagate(ra,dec,pmra,pmdec,ref):
    ra=np.asarray(ra,float).copy(); dec=np.asarray(dec,float).copy()
    dt=ROMAN_YEAR-np.asarray(ref,float)
    m=np.isfinite(pmra)&np.isfinite(pmdec)&np.isfinite(dt)
    ra[m]+=(pmra[m]*dt[m]/3.6e6)/np.cos(np.radians(dec[m])); dec[m]+=pmdec[m]*dt[m]/3.6e6
    return ra,dec

P=pd.read_parquet(f"{OUT}/parent.parquet")
print("parents",len(P),P.parent.value_counts().to_dict(),"roman_year",ROMAN_YEAR,flush=True)
log={}
cats={}
for name,f in (("dr3","gaia/gaiadr3_box1026.csv"),("dr4","gaia/gaiadr4_box1026.csv")):
    path=f"{OUT}/{f}"
    if not os.path.exists(path):
        log[name]="NOT_FETCHED (see gaia_log.txt)"; print(name,"missing -> treated as no catalogue rows; verdicts must say NOT CHECKED"); continue
    D=pd.read_csv(path,low_memory=False); nraw=len(D); D=D.drop_duplicates("source_id")
    for c in ("ra","dec","pmra","pmdec","phot_g_mean_mag","ref_epoch"): D[c]=pd.to_numeric(D[c],errors="coerce")
    if name=="dr3": D["ref_epoch"]=D["ref_epoch"].fillna(2016.0)
    log[name]={"raw":int(nraw),"dedup":int(len(D))}
    pra,pdec=propagate(D.ra.values,D.dec.values,D.pmra.values,D.pmdec.values,D.ref_epoch.values)
    ok=np.isfinite(pra)&np.isfinite(pdec)&np.isfinite(D.ra.values)&np.isfinite(D.dec.values)
    cats[name]=(cKDTree(unit(pra[ok],pdec[ok])),D.source_id.values[ok],D.phot_g_mean_mag.values[ok],
                cKDTree(unit(D.ra.values[ok],D.dec.values[ok])))
    print(name,log[name],flush=True)

def query(pack,ra,dec,rmax=5.0):
    tree,sid,gmag,ctree=pack
    chord=2*np.sin(np.radians(rmax/ARCSEC)/2)
    d,i=tree.query(unit(ra,dec),distance_upper_bound=chord,workers=1)
    sep=np.where(np.isfinite(d),chord_to_arcsec(np.where(np.isfinite(d),d,0)),np.inf)
    ii=np.where(np.isfinite(d)&np.isfinite(i)&(i<len(sid)),i,0).astype(int)
    out_sid=np.where(np.isfinite(d),sid[ii],-1); out_g=np.where(np.isfinite(d),gmag[ii],np.nan)
    dc,ic=ctree.query(unit(ra,dec),distance_upper_bound=chord,workers=1)
    sepc=np.where(np.isfinite(dc),chord_to_arcsec(np.where(np.isfinite(dc),dc,0)),np.inf)
    icc=np.where(np.isfinite(dc)&np.isfinite(ic)&(ic<len(sid)),ic,0).astype(int)
    out_sidc=np.where(np.isfinite(dc),sid[icc],-1)
    return sep,out_sid,out_g,sepc,out_sidc

shifts={"real":(0.0,0.0),"dec_p30":(0.0,30.0),"dec_m30":(0.0,-30.0),"ra_p30":(30.0,0.0),"ra_m30":(-30.0,0.0)}
for sname,(dra_as,ddec_as) in shifts.items():
    dra=dra_as/np.cos(np.radians(P.dec.values))/3600.0; ddec=ddec_as/3600.0
    qra=(P.ra.values+dra)%360.0; qdec=P.dec.values+ddec
    cols={}
    for cat in ("dr3","dr4"):
        if cat not in cats:
            cols[f"{cat}_dprop"]=np.full(len(P),np.inf); cols[f"{cat}_id"]=np.full(len(P),-1)
            cols[f"{cat}_g"]=np.full(len(P),np.nan); cols[f"{cat}_dcat"]=np.full(len(P),np.inf); cols[f"{cat}_idcat"]=np.full(len(P),-1)
            continue
        a,b,c,dd,e=query(cats[cat],qra,qdec)
        cols[f"{cat}_dprop"]=a; cols[f"{cat}_id"]=b; cols[f"{cat}_g"]=c; cols[f"{cat}_dcat"]=dd; cols[f"{cat}_idcat"]=e
    if sname=="real":
        R=P.copy()
        for k,v in cols.items(): R[k]=v
    else:
        M=pd.DataFrame({"rid":P.rid.values,"parent":P.parent.values,"stratum":P.stratum.values})
        for k,v in cols.items(): M[k]=v
        M.to_parquet(f"{OUT}/match_shift_{sname}.parquet",compression="zstd")
    print("shift done",sname,flush=True)
R.to_parquet(f"{OUT}/match_real.parquet",compression="zstd")
json.dump(log,open(f"{OUT}/match_log.json","w"),indent=2)
print("saved",len(R),log)
