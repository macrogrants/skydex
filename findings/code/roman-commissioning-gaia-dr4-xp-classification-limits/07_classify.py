import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pathlib
OUT=pathlib.Path("work/muse_gaia4xp")
ap=pd.read_csv(OUT/"apxp_matched.csv",dtype={"source_id":str}) if (OUT/"apxp_matched.csv").exists() else pd.DataFrame(columns=["source_id"])
cl=pd.read_csv(OUT/"apclass_matched.csv",dtype={"source_id":str}) if (OUT/"apclass_matched.csv").exists() else pd.DataFrame(columns=["source_id"])
print("apxp rows",len(ap),"apclass rows",len(cl),flush=True)
apd=ap.drop_duplicates("source_id").set_index("source_id"); cld=cl.drop_duplicates("source_id").set_index("source_id")
def classify(df):
    sid=df.gaia_source_id.astype(str)
    has=sid.isin(apd.index)
    T=np.where(has, sid.map(apd.teff_gspphot), np.nan).astype(float)
    g=np.where(has, sid.map(apd.logg_gspphot), np.nan).astype(float)
    df=df.copy(); df["xp_teff"]=T; df["xp_logg"]=g
    df["xp_mh"]=np.where(has, sid.map(apd.mh_gspphot), np.nan)
    df["xp_feh"]=np.where(has, sid.map(apd.feh_gspphot), np.nan)
    df["xp_absmag_g"]=np.where(has, sid.map(apd.absmag_g_gspphot), np.nan)
    df["xp_radius"]=np.where(has, sid.map(apd.radius_gspphot), np.nan)
    df["xp_distance"]=np.where(has, sid.map(apd.distance_gspphot), np.nan)
    df["xp_has_apxp"]=has.values
    df["cl_star"]=np.where(sid.isin(cld.index), sid.map(cld.classprob_dsc_combmod_star), np.nan)
    df["cl_galaxy"]=np.where(sid.isin(cld.index), sid.map(cld.classprob_dsc_combmod_galaxy), np.nan)
    df["cl_quasar"]=np.where(sid.isin(cld.index), sid.map(cld.classprob_dsc_combmod_quasar), np.nan)
    G=df.gaia_phot_g_mean_mag.values.astype(float); plx=df.gaia_parallax.values.astype(float); ple=df.gaia_parallax_error.values.astype(float)
    with np.errstate(invalid="ignore",divide="ignore"): plxsn=plx/ple; MG=G+5*np.log10(np.where(plx>0,plx,np.nan)/1000.0)+5
    df["plxsn"]=plxsn; df["MG_plx"]=MG
    bp=df.gaia_bp_rp.values.astype(float)
    P3=np.isfinite(plxsn)&(plxsn>=3)&np.isfinite(MG)
    xp_ok=np.isfinite(T)&np.isfinite(g)
    cls=np.full(len(df),"unclassified",dtype=object)
    # order WD, Giant, Subdwarf, Dwarf (frozen, first wins) - apply reverse so earlier overwrite
    dwarf = xp_ok & ((P3&(MG>=2.5)&(MG<5.5)) | (~P3&(g>3.5)&(g<=5.0)))
    subd  = xp_ok & ((P3&(MG>=5.5)&(MG<7.0)&(bp>=0.7)) | (~P3&(g>=5.0)&(g<6.5)&(T<=7500)&(bp>=0.7)))
    giant = xp_ok & ((g<=3.5) | (P3&(MG<=-0.5)&(bp>=0.7)))
    wd    = xp_ok & ((g>=7.0) | (P3&(MG>=7.0)&(bp<1.5)&(g>=6.0)))
    cls[dwarf]="dwarf-like"; cls[subd]="subdwarf-like"; cls[giant]="giant-like"; cls[wd]="WD-like"
    df["xp_class"]=cls; df["plx_tier"]=np.where(P3,"P3","noP3")
    # Roman consistency
    prog=df.prog.iloc[0] if "prog" in df and len(df) else None
    if "c_f062_f158" in df: col=df.c_f062_f158.values.astype(float)
    elif "c_f087_f158" in df: col=df.c_f087_f158.values.astype(float)
    else: col=np.full(len(df),np.nan)
    df["roman_colour"]=col
    if str(prog)=="1084": blue=col<0.3; red=col>0.7
    else: blue=col<0.5; red=col>1.0
    consist = (~blue&~red) | (blue&(bp<1.5)) | (red&(bp>0.6))
    df["roman_consistent"]=consist & np.isfinite(bp) | (~np.isfinite(col))  # no colour -> neutral? frozen: intermediate always; missing colour treated consistent-neutral flagged separately
    df["roman_discrepant"]=~df["roman_consistent"].values
    badcl = (np.nan_to_num(df.cl_galaxy.values)>0.5)|(np.nan_to_num(df.cl_quasar.values)>0.5)
    df["claimed_unusual"]=df.xp_class.isin(["WD-like","subdwarf-like","giant-like"]).values & df.roman_consistent.values & (~badcl) & xp_ok
    # Amendment A3 supplementary diagnostic (NOT the frozen class): HR-diagram WD region from parallax+colour alone.
    # Added because frozen logg_gspphot clauses cannot fire (max logg 5.43 in sample; GSP-Phot normal-star libraries).
    df["hr_wd_candidate"]=P3&(MG>=7.0)&(bp<1.5)
    df["hr_subdwarf_candidate"]=P3&(MG>=5.5)&(MG<7.0)&(bp>=0.7)
    return df

summary=[]
allout=[]
for prog in [1049,1062,1084]:
    m=pd.read_parquet(OUT/f"matched_real_{prog}.parquet")
    if "prog" not in m: m["prog"]=prog
    c=classify(m); allout.append(c)
    n=len(m); matched=int((c.gaia_source_id.astype(str)!="").sum())
    print(f"\n{prog} roman {n} matched {matched} apxp {int(c.xp_has_apxp.sum())} xp_ok {int((np.isfinite(c.xp_teff)&np.isfinite(c.xp_logg)).sum())}")
    print(c.xp_class.value_counts().to_dict())
    print(" claimed_unusual(pre-dedupe/pixel)",int(c.claimed_unusual.sum()), c.loc[c.claimed_unusual,"xp_class"].value_counts().to_dict())
    print(" discrepant",int(c.roman_discrepant.sum()))
    # G coverage of apxp
    mm=c[c.gaia_source_id.astype(str)!=""]
    if len(mm):
        for lo,hi in [(0,15),(15,17),(17,18),(18,19),(19,20),(20,21),(21,23)]:
            q=mm[(mm.gaia_phot_g_mean_mag>=lo)&(mm.gaia_phot_g_mean_mag<hi)]
            if len(q): print(f"  G {lo}-{hi}: n={len(q)} apxp_frac={q.xp_has_apxp.mean():.3f}")
    summary.append(dict(prog=prog,roman=n,matched=matched,apxp=int(c.xp_has_apxp.sum())))
    # shifted controls class counts: need control matched sets - recompute from ids files using gaia boxes? simpler: report in summary via separate script later; here store real
O=pd.concat(allout,ignore_index=True)
O.to_parquet(OUT/"classified_real.parquet",index=False)
O.to_csv(OUT/"classified_real.csv",index=False)
pd.DataFrame(summary).to_csv(OUT/"classify_summary.csv",index=False)
print("\nTOTAL classes",O.xp_class.value_counts().to_dict())
print("claimed unusual total",int(O.claimed_unusual.sum()))
print(O.groupby(["prog","xp_class"]).size().to_string())
