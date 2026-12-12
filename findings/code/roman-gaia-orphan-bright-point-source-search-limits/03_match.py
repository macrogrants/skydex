import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def match_field(prog, S, G, dra=0.0, ddec=0.0):
    """Return per-source nearest distances (arcsec) for tiers. Positions shifted by dra/ddec arcsec if given."""
    ra=S.ra.values.copy(); dec=S.dec.values.copy()
    # roman epoch per source: mjd column if present else field median fixed below
    tmjd=S["mjd"].values if "mjd" in S else np.full(len(S), np.nan)
    if np.all(~np.isfinite(tmjd)): tmjd=np.full(len(S), 61340.0)  # ~2026.8 fallback, recorded
    yr=2016.0+(tmjd-51544.5)/365.25
    # apply shift in tangent plane about field centre
    dec0=np.radians(np.median(dec))
    ra_s=ra+dra/3600.0/np.cos(dec0); dec_s=dec+ddec/3600.0
    # Gaia propagated positions: per Gaia source use median roman yr of field for catalogue build,
    # then per-source exact propagation computed in xy relative to source epoch is second-order;
    # we propagate Gaia catalogue to FIELD median epoch, and also store catalogue positions.
    medyr=np.nanmedian(yr)
    dt=medyr-2016.0
    haspm=np.isfinite(G.pmra.values)&np.isfinite(G.pmdec.values)
    gra=G.ra.values.copy(); gdec=G.dec.values.copy()
    gra[haspm]+= (G.pmra.values[haspm]*dt/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    gdec[haspm]+= G.pmdec.values[haspm]*dt/3.6e6
    def nn(qra,qdec,cra,cdec):
        tree=cKDTree(np.column_stack([cra*np.cos(dec0),cdec]))
        d,i=tree.query(np.column_stack([qra*np.cos(dec0),qdec]))
        return d*3600.0, i
    # propagated tier: only 5p sources at propagated pos; 2p at catalogue pos (tier cat)
    d_prop,i_prop=nn(ra_s,dec_s,gra,gdec)
    d_cat,i_cat=nn(ra_s,dec_s,G.ra.values,G.dec.values)
    # for sources whose nearest propagated is a 2p source, d_prop==d_cat by construction
    out=pd.DataFrame({"rid":S.rid.values,"ra":ra,"dec":dec,"d_prop_arcsec":d_prop,"d_cat_arcsec":d_cat,
                      "g_id_prop":G.source_id.values[i_prop],"g_id_cat":G.source_id.values[i_cat],
                      "g_haspm_prop":haspm[i_prop],"g_haspm_cat":haspm[i_cat],
                      "gmag_prop":G.phot_g_mean_mag.values[i_prop],"gmag_cat":G.phot_g_mean_mag.values[i_cat],
                      "g_pmra":G.pmra.values[i_prop],"g_pmdec":G.pmdec.values[i_prop],
                      "g_bprp":(G.phot_bp_mean_mag.values[i_prop]-G.phot_rp_mean_mag.values[i_prop]),
                      "g_aps":G.astrometric_params_solved.values[i_prop],
                      "field_yr_used":medyr})
    return out

rows=[]; stats=[]
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    G=pd.read_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv")
    print(prog,"sample",len(S),"gaia",len(G),flush=True)
    R=match_field(prog,S,G)
    # clean orphan: no prop<=1 and no cat<=1 (any) ; extended: cat<=5 with haspm False nearest cat, or cat 1-5 any
    R["tier"]="orphan_clean"
    R.loc[R.d_prop_arcsec<=1.0,"tier"]="matched_prop1"
    ext=(R.tier=="orphan_clean")&(R.d_cat_arcsec<=5.0)
    R.loc[ext,"tier"]="extended_cat5"
    keep=[c for c in ["prog"] ] 
    R["prog"]=prog
    # merge sample info
    cols=[c for c in S.columns if c not in ("ra","dec","rid")]
    R=R.merge(S[["rid"]+cols],on="rid",how="left")
    R.to_parquet(f"work/muse_gaiaorphans/match_{prog}.parquet",index=False)
    for name,dra,ddec in [("real",0,0),("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]:
        if name=="real": Q=R
        else: Q=match_field(prog,S,G,dra,ddec)
        stats.append(dict(prog=prog,shift=name,n=len(Q),
            matched_prop1=int((Q.d_prop_arcsec<=1).sum()),
            orphan_clean=int(((Q.d_prop_arcsec>1)&(Q.d_cat_arcsec>5)).sum()) if name!="real" else int((R.tier=="orphan_clean").sum()),
            extended_cat5=int(((Q.d_prop_arcsec>1)&(Q.d_cat_arcsec<=5)).sum()) if name!="real" else int((R.tier=="extended_cat5").sum()),
            matched_cat1=int((Q.d_cat_arcsec<=1).sum()),
            med_d_prop=float(np.median(Q.d_prop_arcsec))))
        print(prog,name,stats[-1],flush=True)
    orph=R[R.tier=="orphan_clean"]
    print(prog,"CLEAN ORPHANS",len(orph),flush=True)
    if len(orph):
        print(orph[["rid","ra","dec","mag_f158","d_prop_arcsec","d_cat_arcsec","gmag_prop"]].sort_values("mag_f158").head(30).to_string(index=False),flush=True)
pd.DataFrame(stats).to_csv("work/muse_gaiaorphans/match_stats.csv",index=False)
print(pd.DataFrame(stats).to_string(index=False))
