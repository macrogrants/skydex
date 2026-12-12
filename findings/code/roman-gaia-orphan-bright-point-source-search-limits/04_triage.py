import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def nn_within(ra1,dec1,ra2,dec2,r_arcsec):
    dec0=np.radians(np.median(dec1))
    t=cKDTree(np.column_stack([ra2*np.cos(dec0),dec2]))
    d,i=t.query(np.column_stack([ra1*np.cos(dec0),dec1]))
    ok=d<=r_arcsec/3600.0
    return ok, np.where(ok,i,0), d*3600.0

# pm mover lists (read-only)
pm={}
c=pd.read_csv("work/pm/cosmos/products/cosmos_candidates_final.csv",usecols=["name","ra","dec","pm","F158"])
pm["1049_cosmo_final"]=c
e=pd.read_csv("work/pm/edfs1062/products/edfs_candidates.csv",usecols=["name","ra_roman","dec_roman","pm","F158"])
pm["1062_edfs_final"]=e.rename(columns={"ra_roman":"ra","dec_roman":"dec"})
print({k:len(v) for k,v in pm.items()},flush=True)

# 1084 latent sky positions (read-only screen)
lat=None
try:
    lat=pd.read_csv("work/transients2/p1084_x/pop_sky.csv")
    print("pop_sky cols",list(lat.columns),len(lat),flush=True)
    print(lat.head(3).to_string(),flush=True)
except Exception as ex:
    print("pop_sky read fail",ex,flush=True)

allout=[]
for prog in ("1049","1062","1084"):
    R=pd.read_parquet(f"work/muse_gaiaorphans/match_{prog}.parquet")
    S=R.copy()
    # colour calibration from matched
    if prog in ("1049","1062"): S["colour"]=S.mag_f062-S.mag_f158
    else: S["colour"]=S.mag_f106-S.mag_f158
    M=S[(S.tier=="matched_prop1")&np.isfinite(S.colour)&np.isfinite(S.gmag_prop)].copy()
    M["off"]=M.gmag_prop-M.mag_f158
    bins=np.quantile(M.colour,np.linspace(0,1,21)); bins=np.unique(bins)
    cen=[]; med=[]
    for lo,hi in zip(bins[:-1],bins[1:]):
        m=(M.colour>=lo)&(M.colour<=hi)
        if m.sum()>=20: cen.append(M.colour[m].median()); med.append(M.off[m].median())
    cen=np.array(cen); med=np.array(med)
    print(prog,"calib colour range",cen.min(),cen.max(),"offset",med.min(),med.max(),flush=True)
    # interp inside range; linear extrapolation beyond last bin (top-3-bin slope); NaN colour -> NaN pred
    off=np.full(len(S),np.nan)
    cc=S.colour.values; okc=np.isfinite(cc)
    off[okc]=np.interp(cc[okc],cen,med)
    hi=cc>cen[-1]
    slope=(med[-1]-med[-3])/(cen[-1]-cen[-3]) if len(cen)>=3 else 0.0
    off[hi]=med[-1]+slope*(cc[hi]-cen[-1])
    lo=cc<cen[0]
    slope0=(med[2]-med[0])/(cen[2]-cen[0]) if len(cen)>=3 else 0.0
    off[lo]=med[0]+slope0*(cc[lo]-cen[0])
    S["pred_G"]=S.mag_f158.values+off
    # pm-list match within 2 arcsec
    S["pm_list"]=""
    lists=[]
    if prog=="1049": lists=[("cosmos_final",pm["1049_cosmo_final"])]
    if prog=="1062": lists=[("edfs_final",pm["1062_edfs_final"])]
    for nm,L in lists:
        ok,idx,d=nn_within(S.ra.values,S.dec.values,L.ra.values,L.dec.values,2.0)
        S.loc[ok,"pm_list"]=nm
        print(prog,nm,"matches in sample",int(ok.sum()),"among orphans",int((ok&(S.tier=="orphan_clean")).sum()),flush=True)
    # single visit
    if prog in ("1049","1062"): S["single_visit"]=(S.nep==1)
    else: S["single_visit"]=(S.nvis==1)
    # artefact edge (1049/1062 only; 1084 edge unknown from L3)
    S["edge_bad"]=False
    if "edge_med" in S: S["edge_bad"]=S.edge_med<20
    # 1084 latent-sky screen
    S["latent_sky_match"]=False
    if prog=="1084" and lat is not None:
        rac=[c for c in lat.columns if c.lower() in ("ra","ra_sky","sky_ra")]
        decc=[c for c in lat.columns if c.lower() in ("dec","dec_sky","sky_dec")]
        if rac and decc:
            ok,idx,d=nn_within(S.ra.values,S.dec.values,lat[rac[0]].values,lat[decc[0]].values,1.0)
            S["latent_sky_match"]=ok
            print("1084 latent-sky matches (sample)",int(ok.sum()),"orphans",int((ok&(S.tier=="orphan_clean")).sum()),flush=True)
    # Roman-epoch motion (filled by 05 script join later; placeholder columns)
    S.to_parquet(f"work/muse_gaiaorphans/triage_base_{prog}.parquet",index=False)
    O=S[S.tier=="orphan_clean"]
    print(prog,"orphans",len(O),"pm_list",int((O.pm_list!="").sum()),"single_visit",int(O.single_visit.sum()),
          "predG>=21.5",int((O.pred_G>=21.5).sum()),"latent_sky",int(O.latent_sky_match.sum()),"edge_bad",int(O.edge_bad.sum()),flush=True)

# roman motion from roman_det (1049/1062) and pervisit (1084)
for prog,detf,expf in [("1049","work/pm/cosmos/roman_det.parquet","work/pm/cosmos/exposures.csv"),
                       ("1062","work/pm/edfs1062/roman_det.parquet","work/pm/edfs1062/exposures.csv")]:
    T=pd.read_parquet(f"work/muse_gaiaorphans/triage_base_{prog}.parquet")
    O=T[T.tier=="orphan_clean"]
    D=pd.read_parquet(detf,columns=["lab","ie","det","filt","epoch","xi","eta"])
    D=D[D.lab.isin(set(O.rid))]
    E=pd.read_csv(expf)
    em=E.groupby("epoch").mjd.mean()
    rows=[]
    for rid,g in D.groupby("lab"):
        ep=g.groupby("epoch").agg(xi=("xi","median"),eta=("eta","median"),n=("xi","size"))
        if len(ep)>=2:
            keys=sorted(ep.index)
            dx=(ep.xi.iloc[-1]-ep.xi.iloc[0]); dy=(ep.eta.iloc[-1]-ep.eta.iloc[0])  # xi/eta already arcsec (pm tan_project)
            dt=(em.get(keys[-1],np.nan)-em.get(keys[0],np.nan))/365.25
            rows.append(dict(rid=rid,rom_disp_arcsec=float(np.hypot(dx,dy)),rom_dt_yr=float(dt) if dt==dt else np.nan,
                             rom_pm_masyr=float(np.hypot(dx,dy)/dt*1000) if dt and dt>0 else np.nan, rom_nepoch=len(ep)))
        else:
            rows.append(dict(rid=rid,rom_disp_arcsec=0.0,rom_dt_yr=0.0,rom_pm_masyr=np.nan,rom_nepoch=len(ep)))
    Mo=pd.DataFrame(rows)
    T=T.merge(Mo,on="rid",how="left")
    T.to_parquet(f"work/muse_gaiaorphans/triage_{prog}.parquet",index=False)
    print(prog,"motion rows",len(Mo),"disp>=0.3:",int((Mo.rom_disp_arcsec>=0.3).sum()),flush=True)
    print(Mo.sort_values("rom_disp_arcsec",ascending=False).head(10).to_string(index=False),flush=True)

prog="1084"
T=pd.read_parquet(f"work/muse_gaiaorphans/triage_base_{prog}.parquet")
O=T[T.tier=="orphan_clean"]
pv=pd.read_parquet("work/muse_gaiaorphans/pervisit_1084.parquet")
pv=pv[pv.lab.isin(set(O.rid))].copy()
dec0=np.radians(np.median(pv.dec))
pv["dx"]=(pv.ra-pv.groupby("lab").ra.transform("median"))*np.cos(dec0)*3600
pv["dy"]=(pv.dec-pv.groupby("lab").dec.transform("median"))*3600
rows=[]
for lab,g in pv.groupby("lab"):
    # max pairwise-ish: range in each axis
    rows.append(dict(rid=lab,rom_disp_arcsec=float(np.hypot(g.dx.max()-g.dx.min(),g.dy.max()-g.dy.min())),
                     rom_nepoch=int(g.visit.nunique())))
Mo=pd.DataFrame(rows)
T=T.merge(Mo,on="rid",how="left")
T.to_parquet(f"work/muse_gaiaorphans/triage_{prog}.parquet",index=False)
print("1084 motion rows",len(Mo),"disp>=0.3:",int((Mo.rom_disp_arcsec>=0.3).sum()),flush=True)
print(Mo.sort_values("rom_disp_arcsec",ascending=False).head(10).to_string(index=False),flush=True)

# final classification in frozen order
for prog in ("1049","1062","1084"):
    T=pd.read_parquet(f"work/muse_gaiaorphans/triage_{prog}.parquet")
    O=T[T.tier=="orphan_clean"].copy()
    def cls(r):
        if r.pm_list: return "known-pm-mover"
        if pd.notna(r.get("rom_disp_arcsec")) and r.rom_disp_arcsec>=0.3 and not r.single_visit: return "likely-high-PM"
        if r.single_visit: return "transient-like-single-visit"
        if r.edge_bad: return "artefact-edge"
        if r.latent_sky_match: return "artefact-latent-sky"
        if r.pred_G>=21.5: return "faint-below-Gaia"
        return "unexplained"
    # latent-sky should outrank single-visit labelling for 1084: reorder check
    def cls2(r):
        if r.pm_list: return "known-pm-mover"
        if (not r.single_visit) and pd.notna(r.rom_disp_arcsec) and r.rom_disp_arcsec>=0.3: return "likely-high-PM"
        if r.latent_sky_match: return "artefact-latent-sky"
        if r.single_visit: return "transient-like-single-visit"
        if r.edge_bad: return "artefact-edge"
        if r.pred_G>=21.5: return "faint-below-Gaia"
        return "unexplained"
    O["tri_class"]=[cls2(r) for r in O.itertuples()]
    O.to_parquet(f"work/muse_gaiaorphans/orphans_triaged_{prog}.parquet",index=False)
    O.to_csv(f"work/muse_gaiaorphans/orphans_triaged_{prog}.csv",index=False)
    print("\n",prog,"orphan triage counts:")
    print(O.tri_class.value_counts().to_string(),flush=True)
    print("unexplained brightest:")
    u=O[O.tri_class=="unexplained"].sort_values("mag_f158")
    if len(u): print(u[["rid","ra","dec","mag_f158","colour","pred_G","rom_disp_arcsec"]].head(25).to_string(index=False),flush=True)
    print("likely-high-PM:")
    u=O[O.tri_class=="likely-high-PM"].sort_values("mag_f158")
    if len(u): print(u[["rid","ra","dec","mag_f158","rom_disp_arcsec","pred_G"]].head(25).to_string(index=False),flush=True)
