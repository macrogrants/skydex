import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Footprint DR4 spec-table queries (frozen boxes in RULES). Sequential TAP, cached raw CSVs.
# Only tables whose controls passed (gaia_source/galaxy/qso) plus listed gum/lens/ap_class/vari_agn.
import io, time, datetime
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4spec/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"footprint_log.txt"); open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4spec/1.0"}; Q=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" :: "+last); time.sleep(4*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="FAILED %r"%e; log(name+" :: "+last); time.sleep(4*(a+1))
    log(name+" "+last+" :: NOT CHECKED"); return None

BOXES={"pfac1084":(262.0,266.0,72.5,73.7),"cosmos1049":(149.0,153.0,1.5,3.0),"edfs1062":(57.5,60.5,-49.8,-48.2)}
for box,(ra0,ra1,de0,de1) in BOXES.items():
    b="g.ra BETWEEN %r AND %r AND g.dec BETWEEN %r AND %r"%(ra0,ra1,de0,de1)
    tap(f"foot_{box}_galaxy",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,gc.classlabel_dsc_joint,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar,gc.redshift_ugc,gc.redshift_ugc_lower,gc.redshift_ugc_upper,gc.vari_best_class_name,gc.flags_dsc FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE {b}")
    tap(f"foot_{box}_qso",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,q.classlabel_dsc_joint,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy,q.redshift_qsoc,q.redshift_qsoc_lower,q.redshift_qsoc_upper,q.redshift_qsoc_prob,q.redshiftalt_qsoc,q.vari_best_class_name,q.flags_dsc FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE {b}")
    tap(f"foot_{box}_gumgalaxy",f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,shape,hubble_type FROM gaiadr4.gum_galaxy WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {de0} AND {de1}")
    tap(f"foot_{box}_gumqso",f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,slope,w FROM gaiadr4.gum_qso WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {de0} AND {de1}")
    tap(f"foot_{box}_gravlens",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gl.redshift_ugc,gl.redshift_qsoc,gl.redshift_qsoc_prob FROM gaiadr4.gaia_source AS g JOIN gaiadr4.grav_lens_redshift AS gl ON g.source_id=gl.source_id WHERE {b}")
    tap(f"foot_{box}_apclass",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,a.classlabel_dsc_joint,a.classprob_dsc_combmod_star,a.classprob_dsc_combmod_galaxy,a.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.ap_class AS a ON g.source_id=a.source_id WHERE {b}")
    tap(f"foot_{box}_variagn",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,v.qso_variability,v.non_qso_variability FROM gaiadr4.gaia_source AS g JOIN gaiadr4.vari_agn AS v ON g.source_id=v.source_id WHERE {b}")
log("FOOTPRINT DONE")
