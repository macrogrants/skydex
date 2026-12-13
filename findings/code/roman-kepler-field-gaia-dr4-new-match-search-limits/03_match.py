import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, numpy as np, pandas as pd
from scipy.spatial import cKDTree

def col(G,name,fill=np.nan):
    return G[name].values if name in G else np.full(len(G),fill)

def match_field(S,G,dra=0.0,ddec=0.0,ref_fb=2016.0):
    ra=S.ra.values.copy(); dec=S.dec.values.copy()
    medyr=float(2000.0+(np.nanmedian(S.epoch_mjd.values)-51544.5)/365.25)  # A0: correct MJD->yr (gaia4new used 2016.0 base)
    dec0=np.radians(np.median(dec))
    ra_s=ra+dra/3600.0/np.cos(dec0); dec_s=dec+ddec/3600.0
    haspm=np.isfinite(col(G,"pmra"))&np.isfinite(col(G,"pmdec"))
    refe=col(G,"ref_epoch").astype(float) if "ref_epoch" in G else np.full(len(G),ref_fb)
    refe=np.where(np.isfinite(refe),refe,ref_fb)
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
        "d_prop_arcsec":d_prop,"d_cat_arcsec":d_cat,
        "g_id_prop":G.source_id.values[i_prop],"g_id_cat":G.source_id.values[i_cat],
        "g_haspm_prop":haspm[i_prop],
        "gmag_prop":col(G,"phot_g_mean_mag")[i_prop],
        "g_bp_rp":col(G,"phot_bp_mean_mag")[i_prop]-col(G,"phot_rp_mean_mag")[i_prop] if "phot_bp_mean_mag" in G else col(G,"bp_rp")[i_prop],
        "g_pmra":pmra[i_prop],"g_pmdec":pmdec[i_prop],
        "g_pmra_err":pmrae[i_prop],"g_pmdec_err":pmdece[i_prop],
        "g_parallax":plx[i_prop],"g_parallax_err":plxe[i_prop],
        "g_pm_snr":pmsnr[i_prop],"g_plx_snr":plxsnr[i_prop],
        "g_ruwe":col(G,"ruwe")[i_prop],
        "field_yr_used":medyr})
    return out

def nn_within(ra1,dec1,ra2,dec2):
    dec0=np.radians(np.median(dec1))
    t=cKDTree(np.column_stack([ra2*np.cos(dec0),dec2]))
    d,i=t.query(np.column_stack([ra1*np.cos(dec0),dec1]))
    return d*3600.0

S=pd.read_parquet("work/muse_kepgaia4new/sample_1087.parquet")
print("sample",len(S),flush=True)
# DR3: pm cached cones read-only
d3cache="work/muse_kepgaia4new/gaia/gaia3_1087_pmcache.csv"
if os.path.exists(d3cache):
    D3=pd.read_csv(d3cache)
else:
    parts=[pd.read_parquet(f) for f in sorted(glob.glob("work/pm/kepler1087/gaia/cone_*.parquet"))]
    D3=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
    D3.to_csv(d3cache,index=False)
print("DR3 rows",len(D3),flush=True)
f4="work/muse_kepgaia4new/gaia/gaia4_1087.csv"
if os.path.exists(f4):
    D4=pd.read_csv(f4); mode="DR4_REAL"
else:
    D4=D3.copy(); mode="DR4_UNAVAILABLE_FALLBACK_DR3_AS_BOTH_SIDES"
print("DR4 rows",len(D4),mode,flush=True)

R4=match_field(S,D4,ref_fb=2017.5); R3=match_field(S,D3,ref_fb=2016.0)
R=S.copy(); R["dr_mode"]=mode
for pre,Q in (("dr4",R4),("dr3",R3)):
    R[f"{pre}_d_prop"]=Q.d_prop_arcsec.values; R[f"{pre}_d_cat"]=Q.d_cat_arcsec.values
    R[f"{pre}_matched1"]=Q.d_prop_arcsec.values<=1.0
    R[f"{pre}_extended1_5"]=(Q.d_prop_arcsec.values>1.0)&(Q.d_cat_arcsec.values<=5.0)
    R[f"{pre}_d2"]=(Q.d_prop_arcsec.values<=2.0)
    R[f"{pre}_id"]=Q.g_id_prop.values; R[f"{pre}_haspm"]=Q.g_haspm_prop.values
    R[f"{pre}_gmag"]=Q.gmag_prop.values; R[f"{pre}_bp_rp"]=Q.g_bp_rp.values
    R[f"{pre}_pmra"]=Q.g_pmra.values; R[f"{pre}_pmdec"]=Q.g_pmdec.values
    R[f"{pre}_pmra_err"]=Q.g_pmra_err.values; R[f"{pre}_pmdec_err"]=Q.g_pmdec_err.values
    R[f"{pre}_parallax"]=Q.g_parallax.values; R[f"{pre}_parallax_err"]=Q.g_parallax_err.values
    R[f"{pre}_pm_snr"]=Q.g_pm_snr.values; R[f"{pre}_plx_snr"]=Q.g_plx_snr.values
    R[f"{pre}_ruwe"]=Q.g_ruwe.values
R["dr4_supported"]=(np.isfinite(R.dr4_plx_snr)&(R.dr4_plx_snr>=3))|(np.isfinite(R.dr4_pm_snr)&(R.dr4_pm_snr>=3))
R["dr4_plx_tier"]=np.isfinite(R.dr4_plx_snr)&(R.dr4_plx_snr>=3)
def snrmax(df,pre): return np.maximum(np.nan_to_num(df[f"{pre}_plx_snr"].values),np.nan_to_num(df[f"{pre}_pm_snr"].values))
R["dr4_snr_max"]=snrmax(R,"dr4"); R["dr3_snr_max"]=snrmax(R,"dr3")
R["materially_improved"]=(R.dr4_matched1&R.dr3_matched1&(R.dr4_snr_max>=3)&(R.dr3_snr_max<3))
R["pm_tot_masyr"]=np.hypot(R.dr4_pmra.values,R.dr4_pmdec.values)
R["plx_dist_pc"]=np.where(np.isfinite(R.dr4_plx_snr)&(R.dr4_plx_snr>=3)&(R.dr4_parallax.values>0),1000.0/np.where(R.dr4_parallax.values>0,R.dr4_parallax.values,np.nan),np.nan)

# dedupe lists (frozen (d))
lists={}
c=pd.read_csv("work/pm/kepler1087/products/kepler_candidates.csv",usecols=["rra","rdec"]); lists["pm_kepler_candidates804"]=(c.rra.values,c.rdec.values)
c=pd.read_csv("work/pm/kepler1087/products/kepler_confirmed_all.csv",usecols=["rra","rdec"]); lists["pm_kepler_confirmed"]=(c.rra.values,c.rdec.values)
try:
    c=pd.read_csv("work/pm/kepler1087/list_known.csv"); c=c[np.isfinite(c.ra)&np.isfinite(c.dec)]
    lists["pm_list_known"]=(c.ra.values,c.dec.values)
except Exception as e: print("list_known skip",e)
lists["skydex_gaia_dr4_2080412755816404224"]=(np.array([295.602784]),np.array([46.336754]))
try:
    c=pd.read_csv("work/muse_gaia4new/new_candidates.csv",usecols=["ra","dec"]); lists["gaia4new_PR1210"]=(c.ra.values,c.dec.values)
except Exception as e: print("gaia4new skip",e)
R["dedupe_match"]=""; R["dedupe_d"]=np.nan
for name,(la,ld) in lists.items():
    d=nn_within(R.ra.values,R.dec.values,la,ld)
    hit=(d<=2.0)&(R.dedupe_match.values=="")
    R.loc[hit,"dedupe_match"]=name; R.loc[hit,"dedupe_d"]=d[hit]
    print("dedupe",name,"within2as:",int(hit.sum()),flush=True)
R["pmgain"]=(R.dr4_matched1&R.dr4_supported&(~R.dr3_matched1))&(R.dedupe_match.str.startswith("pm_"))
R["is_new_candidate"]=R.dr4_matched1&R.dr4_supported&(~R.dr3_matched1)&(R.dedupe_match=="")
R["is_new_nosnr"]=R.dr4_matched1&(~R.dr4_supported)&(~R.dr3_matched1)&(R.dedupe_match=="")
R.to_parquet("work/muse_kepgaia4new/match_1087.parquet",index=False)
print("new:",int(R.is_new_candidate.sum()),"new-nosnr:",int(R.is_new_nosnr.sum()),"pmgain:",int(R.pmgain.sum()),
      "materially_improved:",int(R.materially_improved.sum()),flush=True)
print("plx tier among new:",int((R.is_new_candidate&R.dr4_plx_tier).sum()),flush=True)

stats=[]
for name,dra,ddec in [("real",0,0),("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]:
    if name=="real":
        m4=R.dr4_matched1.values; m3=R.dr3_matched1.values; sup=R.dr4_supported.values; dd=(R.dedupe_match.values=="")
    else:
        Q4=match_field(S,D4,dra,ddec,ref_fb=2017.5); Q3=match_field(S,D3,dra,ddec,ref_fb=2016.0)
        m4=Q4.d_prop_arcsec.values<=1.0; m3=Q3.d_prop_arcsec.values<=1.0
        sup=(np.isfinite(Q4.g_plx_snr.values)&(Q4.g_plx_snr.values>=3))|(np.isfinite(Q4.g_pm_snr.values)&(Q4.g_pm_snr.values>=3))
        dd=np.ones(len(S),bool)  # dedupe lists are position-based Kepler objects; shifted controls count chance new before dedupe
    new=m4&sup&(~m3)&dd
    for tm in ("ALL","T1_le19","T2_19_20"):
        sel=np.ones(len(S),bool) if tm=="ALL" else (R.tier_mag.values==tm)
        stats.append(dict(shift=name,tier=tm,n=int(sel.sum()),dr4_matched1=int((m4&sel).sum()),
            dr3_matched1=int((m3&sel).sum()),both=int(((m4&m3)&sel).sum()),
            dr4_supported_new=int((new&sel).sum()),
            dr4_matched_nosnr_new=int(((m4&(~sup)&(~m3))&sel).sum()),
            plx_tier_new=int(((new&(np.isfinite(R4.g_plx_snr.values)&(R4.g_plx_snr.values>=3)))&sel).sum()) if name=="real" else np.nan))
    print(name,"new=",int(new.sum()),"dr4m=",int(m4.sum()),"dr3m=",int(m3.sum()),flush=True)
ST=pd.DataFrame(stats); ST.to_csv("work/muse_kepgaia4new/match_stats.csv",index=False)
print(ST.to_string(index=False))
