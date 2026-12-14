import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen matching (RULES): PM-propagated Gaia DR3+DR4 vs 1007 F146 parents;
# primary 1.0as, sensitivities 0.5/2.0as, nearest to 5as; catalogue-position
# distances; 4 shifted controls (+-30as); coverage guard vs DR4 cone centres;
# C3 planted-source test. One epoch group (median Roman epoch).
# Method adapted from muse_keporphanx/01_match.py (credited there to its own
# pattern); radii/propagation identical, footprint and parent are 1007-only.
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_1007orphan"; os.makedirs(OUT,exist_ok=True)
ARCSEC=206264.80624709636
def unit(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def chord_to_arcsec(c): return 2*np.arcsin(np.clip(c/2,0,1))*ARCSEC
def mjd_year(mjd): return 2000.0+(float(mjd)-51544.0)/365.25
def propagate(ra,dec,pmra,pmdec,dt):
    ra=np.asarray(ra,float).copy(); dec=np.asarray(dec,float).copy()
    m=np.isfinite(pmra)&np.isfinite(pmdec)&np.isfinite(dt)
    ra[m]+=(pmra[m]*dt[m]/3.6e6)/np.cos(np.radians(dec[m])); dec[m]+=pmdec[m]*dt[m]/3.6e6
    return ra,dec
S=pd.read_parquet(f"{OUT}/sample_1007.parquet")
B=S[S.mag<=20.0].copy(); B["parent"]="bright"
F=S[(S.mag>20.0)&(S.mag<=21.5)].copy(); F["parent"]="faint"
P=pd.concat([B,F],ignore_index=True); del S,B,F
roman_year=mjd_year(P.epoch_mjd.median())
print("parents",len(P),P.parent.value_counts().to_dict(),"roman_year %.5f"%roman_year,flush=True)
# coverage guard: distance to nearest DR4 cone centre (deg, tangent approx)
cones=pd.read_csv("work/pm/kepler1087/cones.csv")
cra,cdec=cones.ra.values,cones.dec.values
dra=(P.ra.values[:,None]-cra[None,:])*np.cos(np.radians(46.4)); ddec=P.dec.values[:,None]-cdec[None,:]
P["cone_dist_deg"]=np.sqrt(dra**2+ddec**2).min(axis=1)
P["coverage_edge"]=P.cone_dist_deg.values>0.49
print("coverage_edge parents",int(P.coverage_edge.sum()),flush=True)
log={"roman_year":roman_year,"n_parents":int(len(P)),"coverage_edge_n":int(P.coverage_edge.sum())}
D4=pd.read_csv("work/muse_kepgaia4new/gaia/gaia4_1087.csv",usecols=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag","ref_epoch"],low_memory=False)
n=len(D4); D4=D4.drop_duplicates("source_id"); log["dr4_raw"]=int(n); log["dr4_dedup"]=int(len(D4))
import pyarrow.parquet as pq
D3=pq.read_table("work/pm/kepler1087/gaia_all.parquet",columns=["source_id","ra","dec","pmra","pmdec","phot_g_mean_mag"]).to_pandas()
n=len(D3); D3=D3.drop_duplicates("source_id"); log["dr3_raw"]=int(n); log["dr3_dedup"]=int(len(D3)); D3["ref_epoch"]=2016.0
for D in (D3,D4):
    for c in ("ra","dec","pmra","pmdec","phot_g_mean_mag","ref_epoch"): D[c]=pd.to_numeric(D[c],errors="coerce")
    inb=(D.ra.values>=293.5)&(D.ra.values<=295.3)&(D.dec.values>=45.8)&(D.dec.values<=47.0)
    log[("dr4" if D is D4 else "dr3")+"_in_box"]=int(inb.sum())
def build(D):
    dt=np.where(np.isfinite(D.ref_epoch.values),roman_year-D.ref_epoch.values,np.nan)
    pra,pdec=propagate(D.ra.values,D.dec.values,D.pmra.values,D.pmdec.values,dt)
    ok=np.isfinite(pra)&np.isfinite(pdec)
    return (cKDTree(unit(pra[ok],pdec[ok])),D.source_id.values[ok],D.phot_g_mean_mag.values[ok],
            cKDTree(unit(D.ra.values[ok],D.dec.values[ok])),(pra[ok],pdec[ok]))
trees={}
for name,D in (("dr3",D3),("dr4",D4)):
    trees[name]=build(D); print("built",name,flush=True)
def query(pack,ra,dec,rmax=5.0):
    tree,sid,gmag,ctree,_=pack
    chord=2*np.sin((rmax/ARCSEC)/2)
    d,i=tree.query(unit(ra,dec),distance_upper_bound=chord,workers=1)
    sep=np.where(np.isfinite(d),chord_to_arcsec(np.where(np.isfinite(d),d,0)),np.inf)
    ok=np.isfinite(d)&(i<len(sid)); osid=np.where(ok,sid[np.where(ok,i,0)],-1); og=np.where(ok,gmag[np.where(ok,i,0)],np.nan)
    dc,ic=ctree.query(unit(ra,dec),distance_upper_bound=chord,workers=1)
    sepc=np.where(np.isfinite(dc),chord_to_arcsec(np.where(np.isfinite(dc),dc,0)),np.inf)
    okc=np.isfinite(dc)&(ic<len(sid)); osidc=np.where(okc,sid[np.where(okc,ic,0)],-1)
    return sep,osid,og,sepc,osidc
# ---- C3 planted-source test (frozen; must pass before counts are used) ----
rng=np.random.default_rng(20261213)
D4b=D4[(D4.ra>=293.7)&(D4.ra<=295.05)&(D4.dec>=46.0)&(D4.dec<=46.75)&np.isfinite(D4.pmra)&np.isfinite(D4.pmdec)]
samp=D4b.sample(n=min(500,len(D4b)),random_state=20261213)
pra,pdec=propagate(samp.ra.values,samp.dec.values,samp.pmra.values,samp.pmdec.values,roman_year-np.where(np.isfinite(samp.ref_epoch.values),samp.ref_epoch.values,2017.5))
a=trees["dr4"]; chord=2*np.sin((5.0/ARCSEC)/2)
d,i=a[0].query(unit(pra,pdec),distance_upper_bound=chord,workers=1)
sep_hit=chord_to_arcsec(np.where(np.isfinite(d),d,0))
plant_a_ok=int(((sep_hit<=0.05)&np.isfinite(d)).sum())
d2,i2=a[0].query(unit(pra,pdec+3.0/3600),distance_upper_bound=chord,workers=1)
sep_off=chord_to_arcsec(np.where(np.isfinite(d2),d2,0))
plant_b_orphan1=int(((sep_off>1.0)|~np.isfinite(d2)).sum()); plant_b_near2=int((((sep_off>1.0)&(sep_off<=2.0))|(~np.isfinite(d2)&False)).sum())
log["planted"]={"n":int(len(samp)),"a_at_propagated_match_le0.05":plant_a_ok,"b_offset3as_orphan_gt1":plant_b_orphan1,"b_offset3as_between1_and2":plant_b_near2}
print("PLANTED",log["planted"],flush=True)
if plant_a_ok < 0.98*len(samp):
    raise SystemExit("PLANTED TEST A FAILED - stopping before any count is used")
# ---- real + shifts ----
shifts={"real":(0.0,0.0),"dec_p30":(0.0,30.0),"dec_m30":(0.0,-30.0),"ra_p30":(30.0,0.0),"ra_m30":(-30.0,0.0)}
for sname,(dra_as,ddec_as) in shifts.items():
    dra=dra_as/np.cos(np.radians(P.dec.values))/3600.0; ddec=ddec_as/3600.0
    qra=(P.ra.values+dra)%360.0; qdec=P.dec.values+ddec
    cols={}
    for cat in ("dr3","dr4"):
        sep,sid,gm,sepc,sidc=query(trees[cat],qra,qdec)
        cols[f"{cat}_dprop"]=sep; cols[f"{cat}_id"]=sid; cols[f"{cat}_g"]=gm
        cols[f"{cat}_dcat"]=sepc; cols[f"{cat}_idcat"]=sidc
    if sname=="real":
        R=P.copy()
        for k,v in cols.items(): R[k]=v
    else:
        M=pd.DataFrame({"rid":P.rid.values,"parent":P.parent.values})
        for k,v in cols.items(): M[k]=v
        M.to_parquet(f"{OUT}/match_shift_{sname}.parquet",compression="zstd")
    print("done",sname,flush=True); del cols
R.to_parquet(f"{OUT}/match_real.parquet",compression="zstd")
json.dump(log,open(f"{OUT}/match_log.json","w"),indent=2)
print("saved",len(R),log)
