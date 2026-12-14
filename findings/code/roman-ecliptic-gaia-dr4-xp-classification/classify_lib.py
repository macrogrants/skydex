import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp")
def load_ap():
    ap=pd.read_csv(OUT/"apxp_matched.csv",dtype={"source_id":str}) if (OUT/"apxp_matched.csv").exists() else pd.DataFrame(columns=["source_id"])
    cl=pd.read_csv(OUT/"apclass_matched.csv",dtype={"source_id":str}) if (OUT/"apclass_matched.csv").exists() else pd.DataFrame(columns=["source_id"])
    return ap.drop_duplicates("source_id").set_index("source_id"), cl.drop_duplicates("source_id").set_index("source_id")
APD,CLD=None,None
def classify(df):
    global APD,CLD
    if APD is None: APD,CLD=load_ap()
    apd,cld=APD,CLD
    sid=df.gaia_source_id.astype(str); has=sid.isin(apd.index)
    def mp(d,col):
        if col not in d.columns: return np.full(len(df),np.nan)
        return np.where(sid.isin(d.index),sid.map(d[col]),np.nan).astype(float)
    df=df.copy()
    df["xp_teff"]=mp(apd,"teff_gspphot"); df["xp_logg"]=mp(apd,"logg_gspphot")
    df["xp_mh"]=mp(apd,"mh_gspphot"); df["xp_feh"]=mp(apd,"feh_gspphot")
    df["xp_absmag_g"]=mp(apd,"absmag_g_gspphot"); df["xp_radius"]=mp(apd,"radius_gspphot"); df["xp_distance"]=mp(apd,"distance_gspphot")
    df["xp_has_apxp"]=has.values
    df["cl_star"]=mp(cld,"classprob_dsc_combmod_star"); df["cl_galaxy"]=mp(cld,"classprob_dsc_combmod_galaxy"); df["cl_quasar"]=mp(cld,"classprob_dsc_combmod_quasar")
    if "gaia_bp_rp" not in df: df["gaia_bp_rp"]=df.gaia_phot_bp_mean_mag-df.gaia_phot_rp_mean_mag
    G=df.gaia_phot_g_mean_mag.values.astype(float); plx=df.gaia_parallax.values.astype(float); ple=df.gaia_parallax_error.values.astype(float)
    with np.errstate(invalid="ignore",divide="ignore"): plxsn=plx/ple; MG=G+5*np.log10(np.where(plx>0,plx,np.nan)/1000.0)+5
    df["plxsn"]=plxsn; df["MG_plx"]=MG
    bp=df.gaia_bp_rp.values.astype(float); T=df.xp_teff.values.astype(float); g=df.xp_logg.values.astype(float)
    P3=np.isfinite(plxsn)&(plxsn>=3)&np.isfinite(MG); xp_ok=np.isfinite(T)&np.isfinite(g)
    cls=np.full(len(df),"unclassified",dtype=object)
    dwarf=xp_ok&((P3&(MG>=2.5)&(MG<5.5))|(~P3&(g>3.5)&(g<=5.0)))
    subd=xp_ok&((P3&(MG>=5.5)&(MG<7.0)&(bp>=0.7))|(~P3&(g>=5.0)&(g<6.5)&(T<=7500)&(bp>=0.7)))
    giant=xp_ok&((g<=3.5)|(P3&(MG<=-0.5)&(bp>=0.7)))
    wd=xp_ok&((g>=7.0)|(P3&(MG>=7.0)&(bp<1.5)&(g>=6.0)))
    cls[dwarf]="dwarf-like"; cls[subd]="subdwarf-like"; cls[giant]="giant-like"; cls[wd]="WD-like"
    df["xp_class"]=cls; df["plx_tier"]=np.where(P3,"P3","noP3")
    # Roman colour consistency (frozen: gaia4xp clauses; c062_158 vs c106_158 thresholds)
    col=df.c_roman.values.astype(float) if "c_roman" in df else np.full(len(df),np.nan)
    kind=df.colour_kind.astype(str).values if "colour_kind" in df else np.array(["c062_158"]*len(df))
    is303=(kind=="c106_158")
    blue=np.where(is303, col<0.3, col<0.5)
    red=np.where(is303, col>0.7, col>1.0)
    finite=np.isfinite(col)
    consistent=np.ones(len(df),bool)
    consistent[finite&blue]=bp[finite&blue]<1.5
    consistent[finite&red]=bp[finite&red]>0.6
    df["roman_colour"]=col; df["colour_finite"]=finite
    df["roman_consistent"]=consistent; df["roman_discrepant"]=finite&(~consistent)
    badcl=(np.nan_to_num(df.cl_galaxy.values)>0.5)|(np.nan_to_num(df.cl_quasar.values)>0.5)
    df["claimed_unusual"]=df.xp_class.isin(["WD-like","subdwarf-like","giant-like"]).values&consistent&(~badcl)&xp_ok
    df["hr_wd_candidate"]=P3&(MG>=7.0)&(bp<1.5)
    df["hr_subdwarf_candidate"]=P3&(MG>=5.5)&(MG<7.0)&(bp>=0.7)
    df["xp_ok"]=xp_ok
    return df
