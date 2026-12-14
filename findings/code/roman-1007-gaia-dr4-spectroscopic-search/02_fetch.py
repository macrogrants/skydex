import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import datetime, sys
sys.path.insert(0,"code/muse_gaiadr41007spec")
import taplib
RAW="work/muse_gaiadr41007spec/raw"; LOG=RAW+"/fetch_log.txt"; open(LOG,"w").close()
def log(m):
    s="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(s,flush=True); open(LOG,"a").write(s+"\n")
def save(name,q,tries=3):
    if os.path.exists(RAW+f"/{name}.csv"):
        log(f"{name} cached skip"); return True
    open(RAW+f"/{name}.adql.txt","w").write(q+"\n")
    df=taplib.tapdf(q)
    # taplib already retries; one extra pass handled by caller rerun (cache)
    if df is None: log(f"{name} FAILED -> NOT CHECKED"); return False
    df.to_csv(RAW+f"/{name}.csv",index=False); log(f"{name} OK n={len(df)} mode={taplib.MODE[0]}"); return True
GAL="g.source_id,g.ra,g.dec,g.ref_epoch,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,gc.classlabel_dsc_joint,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar,gc.redshift_ugc,gc.redshift_ugc_lower,gc.redshift_ugc_upper,gc.vari_best_class_name,gc.flags_dsc"
QSO="g.source_id,g.ra,g.dec,g.ref_epoch,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,q.classlabel_dsc_joint,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy,q.redshift_qsoc,q.redshift_qsoc_lower,q.redshift_qsoc_upper,q.redshift_qsoc_prob,q.redshiftalt_qsoc,q.vari_best_class_name,q.flags_dsc"
def cone(ra,dec,rdeg): return "1=CONTAINS(POINT(\x27ICRS\x27,g.ra,g.dec),CIRCLE(\x27ICRS\x27,%r,%r,%r))"%(ra,dec,rdeg)
idx=0; ok={}
for cra in (293.75,294.35,294.95):
    for cdec in (46.0,46.6):
        idx+=1
        ok[f"gal{idx}"]=save(f"tile_gal_{idx:02d}",f"SELECT {GAL} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE {cone(cra,cdec,0.4)}")
        ok[f"qso{idx}"]=save(f"tile_qso_{idx:02d}",f"SELECT {QSO} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE {cone(cra,cdec,0.4)}")
ok["gumgal"]=save("foot_gumgalaxy","SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,shape,hubble_type FROM gaiadr4.gum_galaxy WHERE ra BETWEEN 293.55 AND 295.30 AND dec BETWEEN 45.80 AND 46.90")
ok["gumqso"]=save("foot_gumqso","SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,slope,w FROM gaiadr4.gum_qso WHERE ra BETWEEN 293.55 AND 295.30 AND dec BETWEEN 45.80 AND 46.90")
log(f"FETCH DONE mode={taplib.MODE[0]} ok={ok}")
