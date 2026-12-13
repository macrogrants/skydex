import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

def col(G,name):
    return G[name].values if name in G else np.full(len(G),np.nan)

def match_field(S,G,dra=0.0,ddec=0.0):
    """gaiaorphans-03 recipe: propagate Gaia PM sources from ref_epoch to the
    field-median Roman epoch; 2p sources stay at catalogue position (so their
    propagated distance equals catalogue distance, as in gaiaorphans)."""
    ra=S.ra.values.copy(); dec=S.dec.values.copy()
    tmjd=S["mjd"].values if "mjd" in S else np.full(len(S),np.nan)
    if np.all(~np.isfinite(tmjd)): tmjd=np.full(len(S),61340.0)
    yr=2016.0+(tmjd-51544.5)/365.25
    dec0=np.radians(np.median(dec))
    ra_s=ra+dra/3600.0/np.cos(dec0); dec_s=dec+ddec/3600.0
    medyr=float(np.nanmedian(yr))
    haspm=np.isfinite(col(G,"pmra"))&np.isfinite(col(G,"pmdec"))
    refe=col(G,"ref_epoch").astype(float) if "ref_epoch" in G else np.full(len(G),2016.0)
    refe=np.where(np.isfinite(refe),refe,2016.0)
    dt=medyr-refe
    gra=G.ra.values.copy(); gdec=G.dec.values.copy()
    gra[haspm]+=(col(G,"pmra")[haspm]*dt[haspm]/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    gdec[haspm]+=col(G,"pmdec")[haspm]*dt[haspm]/3.6e6
    def nn(qra,qdec,cra,cdec):
        tree=cKDTree(np.column_stack([cra*np.cos(dec0),cdec]))
        d,i=tree.query(np.column_stack([qra*np.cos(dec0),qdec]))
        return d*3600.0,i
    d_prop,i_prop=nn(ra_s,dec_s,gra,gdec)
    d_cat,i_cat=nn(ra_s,dec_s,G.ra.values,G.dec.values)
    pmra=col(G,"pmra"); pmdec=col(G,"pmdec"); pmrae=col(G,"pmra_error"); pmdece=col(G,"pmdec_error")
    plx=col(G,"parallax"); plxe=col(G,"parallax_error")
    with np.errstate(divide="ignore",invalid="ignore"):
        pmsnr=np.sqrt((pmra/pmrae)**2+(pmdec/pmdece)**2)
        plxsnr=np.where((plx>0)&(plxe>0),plx/plxe,np.nan)
    out=pd.DataFrame({"rid":S.rid.values,"ra":ra,"dec":dec,
        "d_prop_arcsec":d_prop,"d_cat_arcsec":d_cat,"d_prop2":d_prop,
        "g_id_prop":G.source_id.values[i_prop],"g_id_cat":G.source_id.values[i_cat],
        "g_haspm_prop":haspm[i_prop],"g_haspm_cat":haspm[i_cat],
        "gmag_prop":col(G,"phot_g_mean_mag")[i_prop],
        "g_bp_rp":col(G,"phot_bp_mean_mag")[i_prop]-col(G,"phot_rp_mean_mag")[i_prop],
        "g_pmra":pmra[i_prop],"g_pmdec":pmdec[i_prop],
        "g_pmra_err":pmrae[i_prop],"g_pmdec_err":pmdece[i_prop],
        "g_parallax":plx[i_prop],"g_parallax_err":plxe[i_prop],
        "g_pm_snr":pmsnr[i_prop],"g_plx_snr":plxsnr[i_prop],
        "g_ruwe":col(G,"ruwe")[i_prop] if "ruwe" in G else np.nan,
        "g_aps":col(G,"astrometric_params_solved")[i_prop] if "astrometric_params_solved" in G else np.nan,
        "field_yr_used":medyr})
    return out

def nn_within(ra1,dec1,ra2,dec2,r):
    dec0=np.radians(np.median(dec1))
    t=cKDTree(np.column_stack([ra2*np.cos(dec0),dec2]))
    d,i=t.query(np.column_stack([ra1*np.cos(dec0),dec1]))
    return (d<=r/3600.0),d*3600.0

# pm mover lists (read-only)
pm={}
pm["1049"]=pd.read_csv("work/pm/cosmos/products/cosmos_candidates_final.csv",usecols=["ra","dec"])
pm["1062"]=pd.read_csv("work/pm/edfs1062/products/edfs_candidates.csv",usecols=["ra_roman","dec_roman"]).rename(columns={"ra_roman":"ra","dec_roman":"dec"})

rows=[]; stats=[]
import glob
for prog in ("1049","1062","1084"):
    S=pd.read_parquet(f"work/muse_gaiaorphans/sample_{prog}.parquet")
    D3=pd.read_csv(f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv")
    f4=f"work/muse_gaia4new/gaia/gaia4_{prog}.csv"
    if os.path.exists(f4):
        D4=pd.read_csv(f4); mode="DR4_REAL"
    else:
        D4=D3.copy(); mode="DR4_UNAVAILABLE_FALLBACK_DR3_AS_BOTH_SIDES"
    print(prog,"sample",len(S),"DR3",len(D3),"DR4",len(D4),mode,flush=True)
    R4=match_field(S,D4); R3=match_field(S,D3)
    R=pd.DataFrame({"rid":S.rid.values,"ra":S.ra.values,"dec":S.dec.values,"prog":prog,"dr_mode":mode})
    R["mag_f158"]=S.mag_f158.values
    R["tier_mag"]=np.where(R.mag_f158<=19.0,"T1_le19","T2_19_20")
    for pre,Q in (("dr4",R4),("dr3",R3)):
        R[f"{pre}_d_prop"]=Q.d_prop_arcsec.values; R[f"{pre}_d_cat"]=Q.d_cat_arcsec.values
        R[f"{pre}_matched1"]=Q.d_prop_arcsec.values<=1.0
        R[f"{pre}_extended1_5"]=(Q.d_prop_arcsec.values>1.0)&(Q.d_cat_arcsec.values<=5.0)
        R[f"{pre}_id"]=Q.g_id_prop.values; R[f"{pre}_haspm"]=Q.g_haspm_prop.values
        R[f"{pre}_gmag"]=Q.gmag_prop.values; R[f"{pre}_bp_rp"]=Q.g_bp_rp.values
        R[f"{pre}_pmra"]=Q.g_pmra.values; R[f"{pre}_pmdec"]=Q.g_pmdec.values
        R[f"{pre}_pmra_err"]=Q.g_pmra_err.values; R[f"{pre}_pmdec_err"]=Q.g_pmdec_err.values
        R[f"{pre}_parallax"]=Q.g_parallax.values; R[f"{pre}_parallax_err"]=Q.g_parallax_err.values
        R[f"{pre}_pm_snr"]=Q.g_pm_snr.values; R[f"{pre}_plx_snr"]=Q.g_plx_snr.values
        R[f"{pre}_ruwe"]=Q.g_ruwe.values
    R["dr4_supported"]=(np.isfinite(R.dr4_plx_snr)&(R.dr4_plx_snr>=3))|(np.isfinite(R.dr4_pm_snr)&(R.dr4_pm_snr>=3))
    # material improvement (recorded, not part of frozen new definition): matched in both, DR4 plx/pm snr >=3x DR3 or crosses 3
    def snr3(pre): return np.maximum(np.nan_to_num(R[f"{pre}_plx_snr"].values),np.nan_to_num(R[f"{pre}_pm_snr"].values))
    R["dr4_snr_max"]=snr3("dr4"); R["dr3_snr_max"]=snr3("dr3")
    R["materially_improved"]=(R.dr4_matched1&R.dr3_matched1&(R.dr4_snr_max>=3)&(R.dr3_snr_max<3))
    # pm-list flag within 2 arcsec
    R["pm_list_match"]=False; R["pm_list_d"]=np.nan
    if prog in pm:
        ok,d=nn_within(R.ra.values,R.dec.values,pm[prog].ra.values,pm[prog].dec.values,2.0)
        R["pm_list_match"]=ok; R["pm_list_d"]=d
    # gaiaorphans prior triage (read-only): orphan rids + final classes if available
    R["gaiaorphan_prior"]=""
    for cand in (f"work/muse_gaiaorphans/orphans_final_{prog}.csv",):
        if os.path.exists(cand):
            O=pd.read_csv(cand)
            print(prog,"prior orphans_final cols",list(O.columns)[:20],"rows",len(O),flush=True)
            idc="rid" if "rid" in O else None; clc=[c for c in O.columns if "class" in c.lower() or c in ("tri_class","final_class")]
            if idc:
                m=dict(zip(O[idc].values,O[clc[0]].astype(str).values if clc else ["orphan"]*len(O)))
                R["gaiaorphan_prior"]=R.rid.map(m).fillna("").astype(str)
    cols=[c for c in S.columns if c not in ("ra","dec","rid","prog")]
    R=R.merge(S[["rid"]+cols],on="rid",how="left",suffixes=("","_s"))
    R["is_new_candidate"]=R.dr4_matched1&R.dr4_supported&(~R.dr3_matched1)&(~R.pm_list_match)
    R["is_new_nosnr"]=R.dr4_matched1&(~R.dr4_supported)&(~R.dr3_matched1)
    R.to_parquet(f"work/muse_gaia4new/match_{prog}.parquet",index=False)
    print(prog,"new candidates:",int(R.is_new_candidate.sum()),"new-nosnr:",int(R.is_new_nosnr.sum()),
          "materially_improved(both-matched):",int(R.materially_improved.sum()),flush=True)
    # stats: real + shifted (shifts recompute both DR3/DR4 identically)
    for name,dra,ddec in [("real",0,0),("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]:
        if name=="real": Q=R; m4=R.dr4_matched1.values; m3=R.dr3_matched1.values; sup=R.dr4_supported.values; pmf=R.pm_list_match.values
        else:
            Q4=match_field(S,D4,dra,ddec); Q3=match_field(S,D3,dra,ddec)
            m4=Q4.d_prop_arcsec.values<=1.0; m3=Q3.d_prop_arcsec.values<=1.0
            sup=(np.isfinite(Q4.g_plx_snr.values)&(Q4.g_plx_snr.values>=3))|(np.isfinite(Q4.g_pm_snr.values)&(Q4.g_pm_snr.values>=3))
            pmf=np.zeros(len(S),bool)
        new=m4&sup&(~m3)&(~pmf)
        for tm in ("ALL","T1_le19","T2_19_20"):
            sel=np.ones(len(S),bool) if tm=="ALL" else (R.tier_mag.values==tm)
            stats.append(dict(prog=prog,shift=name,tier=tm,n=int(sel.sum()),
                dr4_matched1=int((m4&sel).sum()),dr3_matched1=int((m3&sel).sum()),
                dr4_supported_new=int((new&sel).sum()),
                dr4_matched_nosnr_new=int(((m4&(~sup)&(~m3))&sel).sum()),
                both_matched=int(((m4&m3)&sel).sum())))
        print(prog,name,"new=",int(new.sum()),"dr4m=",int(m4.sum()),"dr3m=",int(m3.sum()),flush=True)
ST=pd.DataFrame(stats); ST.to_csv("work/muse_gaia4new/match_stats.csv",index=False)
print(ST.to_string(index=False))
