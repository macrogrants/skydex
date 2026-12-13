import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1 implementation: per-object 70arcsec cones (galaxy+qso) for A/B/B2, then gum boxes, then PFAC tiles for list C.
import io, time, datetime, re
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4spec/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"cones_log.txt"); open(LOG,"w").close()
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4spec/1.0"}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=2,timeout=100):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="FAILED HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" :: "+last); time.sleep(3*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text))
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="FAILED %r"%e; log(name+" :: "+last); time.sleep(3*(a+1))
    log(name+" "+last+" :: NOT CHECKED"); return None
def cone(ra,dec,rad_arcsec): return "1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%r,%r,%r))"%(ra,dec,rad_arcsec/3600.0)
def cone_g(ra,dec,rad_arcsec): return "1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',%r,%r,%r))"%(ra,dec,rad_arcsec/3600.0)

objs=[]
A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv"))
for _,r in A.iterrows(): objs.append(("A",str(r.cid),float(r.ra),float(r.dec)))
B=[("B_suspect",262.722032,73.269039),("B",263.436398,73.139771),("B",263.648652,72.905626),("B",263.733944,72.830769),("B",263.763170,73.238024),("B",264.471109,72.836680),("B",264.576706,73.436100),("B",265.465982,73.342036),("B",265.691478,72.911537),("B",265.806330,73.122971)]
for i,(_,ra,dec) in enumerate(B): objs.append(("B","B%02d"%(i+1),ra,dec))
rc=pd.read_csv(os.path.join(ROOT,"work/muse_redcompact/pixel_passed_unique.csv"),usecols=["cid","prog","ra","dec"])
b2=rc[rc.prog==1049].drop_duplicates(subset=["ra","dec"]).reset_index(drop=True)
for i,r in b2.iterrows(): objs.append(("B2",str(r.cid),float(r.ra),float(r.dec)))
log("objects A=%d B=%d B2=%d"%(len(A),len(B),len(b2)))
GALCOLS="g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,gc.classlabel_dsc_joint,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar,gc.redshift_ugc,gc.redshift_ugc_lower,gc.redshift_ugc_upper,gc.vari_best_class_name,gc.flags_dsc"
QSOCOlS="g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,q.classlabel_dsc_joint,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy,q.redshift_qsoc,q.redshift_qsoc_lower,q.redshift_qsoc_upper,q.redshift_qsoc_prob,q.redshiftalt_qsoc,q.vari_best_class_name,q.flags_dsc"
for lst,cid,ra,dec in objs:
    safe=re.sub(r"[^A-Za-z0-9_.-]","_",cid)
    tap(f"cone_{lst}_{safe}_gal70",f"SELECT {GALCOLS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE {cone_g(ra,dec,70)}")
    tap(f"cone_{lst}_{safe}_qso70",f"SELECT {QSOCOlS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE {cone_g(ra,dec,70)}")
# gum direct boxes for COSMOS/EDFS (PFAC already cached from 02)
for box,(ra0,ra1,de0,de1) in {"cosmos1049":(149.0,153.0,1.5,3.0),"edfs1062":(57.5,60.5,-49.8,-48.2)}.items():
    tap(f"foot_{box}_gumgalaxy",f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,shape,hubble_type FROM gaiadr4.gum_galaxy WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {de0} AND {de1}",tries=3)
    tap(f"foot_{box}_gumqso",f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec,slope,w FROM gaiadr4.gum_qso WHERE ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {de0} AND {de1}",tries=3)
    tap(f"foot_{box}_apclass",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec,g.parallax,a.classlabel_dsc_joint,a.classprob_dsc_combmod_star,a.classprob_dsc_combmod_galaxy,a.classprob_dsc_combmod_quasar FROM gaiadr4.gaia_source AS g JOIN gaiadr4.ap_class AS a ON g.source_id=a.source_id WHERE g.ra BETWEEN {ra0} AND {ra1} AND g.dec BETWEEN {de0} AND {de1}",tries=2)
    tap(f"foot_{box}_gravlens",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,gl.redshift_ugc,gl.redshift_qsoc,gl.redshift_qsoc_prob FROM gaiadr4.gaia_source AS g JOIN gaiadr4.grav_lens_redshift AS gl ON g.source_id=gl.source_id WHERE g.ra BETWEEN {ra0} AND {ra1} AND g.dec BETWEEN {de0} AND {de1}",tries=2)
# PFAC tiles for list C (galaxy+qso), radius 0.4deg centres spaced 0.6deg
idx=0
for cra in [262.2,262.8,263.4,264.0,264.6,265.2,265.8]:
    for cdec in [72.7,73.3]:
        idx+=1
        tap(f"tile_pfac_gal_{idx:02d}",f"SELECT {GALCOLS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE {cone_g(cra,cdec,0.4*3600)}")
        tap(f"tile_pfac_qso_{idx:02d}",f"SELECT {QSOCOlS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE {cone_g(cra,cdec,0.4*3600)}")
log("CONES+TILES DONE")
