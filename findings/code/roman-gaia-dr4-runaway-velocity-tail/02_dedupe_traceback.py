import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

M=pd.read_parquet("work/muse_hvsdr4/tables/match_all.parquet")
def nn_within(ra1,dec1,ra2,dec2,r):
    if len(ra2)==0: return np.zeros(len(ra1),bool),np.full(len(ra1),np.nan)
    dec0=np.radians(np.median(dec1))
    t=cKDTree(np.column_stack([ra2*np.cos(dec0),dec2]))
    d,i=t.query(np.column_stack([ra1*np.cos(dec0),dec1])); return d*3600<=r, d*3600

# runaway PR698 list
R6=pd.read_csv("work/muse_runaway/tables/candidates_ge250.csv")
ok,d6=nn_within(M.ra.values,M.dec.values,R6.ra.values,R6.dec.values,2.0)
M["in_runaway698"]=ok; M["runaway698_sep"]=d6
# gaia4pm candidates by (prog,rid)
G4=pd.read_csv("work/muse_gaia4pm/candidates.csv")
g4map={(str(r.prog),int(r.rid)):(r.label) for r in G4.itertuples()}
M["in_gaia4pm"]=[((str(p),int(r)) in g4map) for p,r in zip(M.prog.values,M.rid.values)]
M["gaia4pm_label"]=[g4map.get((str(p),int(r)),"") for p,r in zip(M.prog.values,M.rid.values)]
# pm lists (read-only, gaia4pm recipe)
pm_match=np.zeros(len(M),bool)
try:
    C=pd.read_csv("work/pm/cosmos/products/cosmos_candidates_final.csv")
    cra="ra_roman" if "ra_roman" in C else "ra"; cdc="dec_roman" if "dec_roman" in C else "dec"
    sel=M.prog.astype(str)=="1049"; o,_=nn_within(M.ra.values[sel],M.dec.values[sel],C[cra].values,C[cdc].values,2.0); pm_match[np.where(sel)[0][o]]=True
    print("cosmos pm list",len(C),flush=True)
except Exception as e: print("cosmos pm list FAIL",e,flush=True)
try:
    E=pd.read_csv("work/pm/edfs1062/products/edfs_candidates.csv",usecols=["ra_roman","dec_roman"])
    sel=M.prog.astype(str)=="1062"; o,_=nn_within(M.ra.values[sel],M.dec.values[sel],E.ra_roman.values,E.dec_roman.values,2.0); pm_match[np.where(sel)[0][o]]=True
    print("edfs pm list",len(E),flush=True)
except Exception as e: print("edfs pm list FAIL",e,flush=True)
try:
    K=pd.read_csv("work/pm/kepler1087/products/kepler_candidates.csv")
    kc=[c for c in K.columns if c.lower() in ("ra","ra_roman")]; kd=[c for c in K.columns if c.lower() in ("dec","dec_roman")]
    if kc and kd:
        o,_=nn_within(M.ra.values,M.dec.values,K[kc[0]].values,K[kd[0]].values,2.0); pm_match|=o
    print("kepler pm list",len(K),flush=True)
except Exception as e: print("kepler pm list FAIL/absent:",e,flush=True)
M["in_pm_lists"]=pm_match
M["known_any"]=M.in_runaway698|M.in_gaia4pm|M.in_pm_lists
M.to_parquet("work/muse_hvsdr4/tables/match_all.parquet",index=False)

# headline pre-pixel (frozen §6 minus pixels)
H=M[M.primary_pm&(M.plx_tier=="A_supported")&(M.vtan>=250)&(M.pm_snr>=5)&np.isfinite(M.g_ruwe)&(M.g_ruwe<=1.4)].copy()
H["robust2s"]=(H.vtan-2*H.vtan_err>=250)
H["hyper"]=H.vtan>=400
H=H.sort_values("vtan",ascending=False)
H.to_csv("work/muse_hvsdr4/tables/headline_prepixel.csv",index=False)
print("headline_prepixel",len(H),"robust",int(H.robust2s.sum()),"hyper",int(H.hyper.sum()),
      "in_gaia4pm",int(H.in_gaia4pm.sum()),"in698",int(H.in_runaway698.sum()),"in_pm",int(H.in_pm_lists.sum()),flush=True)
print(H.groupby("prog").size().to_string())

# Tier B >=250 and Tier A 200-250 margin tables
B=M[M.primary_pm&(M.plx_tier=="B_weak")&(M.vtan>=250)].sort_values("vtan",ascending=False)
B.to_csv("work/muse_hvsdr4/tables/tierB_ge250.csv",index=False)
MG=M[M.primary_pm&(M.plx_tier=="A_supported")&(M.vtan>=200)&(M.vtan<250)]
MG.to_csv("work/muse_hvsdr4/tables/tierA_200_250.csv",index=False)
print("tierB>=250",len(B),"tierA 200-250",len(MG),flush=True)

# traceback for headline (straight-line, labelled approximate)
GC=(266.405,-29.0078)
def unit(ra,dec):
    r,d=np.radians(ra),np.radians(dec); return np.array([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
rows=[]
ugen=unit(*GC)
for r in H.itertuples():
    u=unit(r.ra,r.dec); decr=np.radians(r.dec)
    east=np.array([-np.sin(np.radians(r.ra)),np.cos(np.radians(r.ra)),0.0])
    north=np.array([-np.cos(np.radians(r.ra))*np.sin(decr),-np.sin(np.radians(r.ra))*np.sin(decr),np.cos(decr)])
    # back-track unit vectors at t Myr ago: u - mu*t (tangent approx, normalised)
    out={}
    ts=np.linspace(0,100,1001)
    mus=np.radians((np.array([r.g_pmra,r.g_pmdec])/3.6e6))  # rad/yr in (east,north)
    pos=u[None,:]-np.outer(ts*1e6,mus[0])*east[None,:]-np.outer(ts*1e6,mus[1])*north[None,:]
    pos=pos/np.linalg.norm(pos,axis=1,keepdims=True)
    sep_gc=np.degrees(np.arccos(np.clip(pos@ugen,-1,1)))
    for t in (10,30,100):
        j=int(round(t/0.1))  # spherical separation now vs back-tracked unit vector (bounded; tangent-linear)
        out[f"offset_{t}Myr_deg"]=float(np.degrees(np.arccos(np.clip(pos[j]@u,-1,1))))
    rows.append(dict(prog=str(r.prog),rid=int(r.rid),ra=r.ra,dec=r.dec,vtan=r.vtan,dist_pc=r.dist_pc,
                     gc_sep_now_deg=float(np.degrees(np.arccos(np.clip(u@ugen,-1,1)))),
                     gc_sep_min_0_100Myr_deg=float(np.min(sep_gc)),gc_t_at_min_Myr=float(ts[np.argmin(sep_gc)]),
                     **out))
TB=pd.DataFrame(rows); TB.to_csv("work/muse_hvsdr4/tables/traceback_headline.csv",index=False)
print(TB.head(10).to_string(index=False))
print("min GC sep <2deg:",int((TB.gc_sep_min_0_100Myr_deg<2).sum()),"of",len(TB),flush=True)

# skydex query input: headline + tierB>=250
Q=pd.concat([H[["prog","rid","ra","dec"]],B[["prog","rid","ra","dec"]]],ignore_index=True)
Q["qid"]=Q.prog.astype(str)+"_"+Q.rid.astype(str)
Q.to_csv("work/muse_hvsdr4/tables/skydex_query.csv",index=False)
print("skydex query rows",len(Q),flush=True)
