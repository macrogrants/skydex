import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, datetime, pathlib, math
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import pandas as pd, numpy as np
from taplib import tapdf, MODE
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/"work/muse_gaiadr41061spec"; RAW=OUT/"raw"; RAW.mkdir(parents=True,exist_ok=True)
LOG=RAW/"tiles_log.txt"; open(LOG,"w").close()
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
CRA,CDEC,RAD=52.67917,-52.53056,1.3
canary=(OUT/"canary_verdict.txt").read_text().strip() if (OUT/"canary_verdict.txt").exists() else "MISSING"
if canary!="PASS":
    log(f"canary={canary} != PASS -> NOT_CHECKED path: no tile queries, no rows fabricated")
    (OUT/"failed_tiles.txt").write_text("ALL TILES NOT CHECKED (canary NOT_CHECKED)\n")
    for nm in ("spec_galaxy_union.csv","spec_qso_union.csv","spec_gumgalaxy.csv","spec_gumqso.csv","spec_gravlens.csv"):
        pd.DataFrame().to_csv(OUT/nm,index=False)
    (OUT/"endpoint.txt").write_text("NOT_CHECKED canary failed\n")
    raise SystemExit(0)
def hav(ra,dec):
    r1,d1=np.radians([CRA,CDEC]); r2=np.radians(np.asarray(ra)); d2=np.radians(np.asarray(dec))
    a=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arctan2(np.sqrt(a),np.sqrt(1-a)))
GALCOLS="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,gc.classlabel_dsc_joint,gc.classprob_dsc_combmod_galaxy,gc.classprob_dsc_combmod_quasar,gc.redshift_ugc,gc.redshift_ugc_lower,gc.redshift_ugc_upper,gc.vari_best_class_name,gc.flags_dsc"
QSOCOlS="g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.parallax,g.phot_g_mean_mag,q.classlabel_dsc_joint,q.classprob_dsc_combmod_quasar,q.classprob_dsc_combmod_galaxy,q.redshift_qsoc,q.redshift_qsoc_lower,q.redshift_qsoc_upper,q.redshift_qsoc_prob,q.redshiftalt_qsoc,q.vari_best_class_name,q.flags_dsc"
tiles=[]
cosd=math.cos(math.radians(CDEC))
for dx in (-1.2,-0.6,0.0,0.6,1.2):
    for dy in (-1.2,-0.6,0.0,0.6,1.2):
        if math.hypot(dx,dy)<=RAD+1e-9:
            tiles.append((CRA+dx/cosd, CDEC+dy))
log(f"tiles={len(tiles)} centres={tiles}")
failed=[]
def run_tile(kind,idx,ra,dec):
    name=f"tile_{kind}_{idx:02d}"
    cache=RAW/(name+".csv")
    if cache.exists():
        df=pd.read_csv(cache); log(f"{name} cached n={len(df)}"); return df
    if kind=="gal":
        q=f"SELECT {GALCOLS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.galaxy_candidates AS gc ON g.source_id=gc.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra!r},{dec!r},0.42))"
    elif kind=="qso":
        q=f"SELECT {QSOCOlS} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra!r},{dec!r},0.42))"
    elif kind=="gravlens":
        q=f"SELECT g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.phot_g_mean_mag,gl.redshift_ugc,gl.redshift_qsoc,gl.redshift_qsoc_prob FROM gaiadr4.gaia_source AS g JOIN gaiadr4.grav_lens_redshift AS gl ON g.source_id=gl.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra!r},{dec!r},0.42))"
    elif kind=="gumgalaxy":
        q=f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec FROM gaiadr4.gum_galaxy WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra!r},{dec!r},0.42))"
    else:
        q=f"SELECT source_id,ra,dec,redshift,mag_g,mag_bp,mag_rp,pmra,pmdec FROM gaiadr4.gum_qso WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra!r},{dec!r},0.42))"
    df=tapdf(q,tries=3)
    if df is None:
        failed.append(name); log(f"{name} FAILED :: NOT CHECKED for this tile"); return None
    df.to_csv(cache,index=False); log(f"{name} OK n={len(df)} endpoint={MODE[0]}")
    return df
unions={}
for kind,outname in [("gal","spec_galaxy_union.csv"),("qso","spec_qso_union.csv"),("gravlens","spec_gravlens.csv"),("gumgalaxy","spec_gumgalaxy.csv"),("gumqso","spec_gumqso.csv")]:
    parts=[]
    for i,(ra,dec) in enumerate(tiles,1):
        df=run_tile(kind,i,ra,dec)
        if df is not None and len(df): parts.append(df)
    if parts:
        u=pd.concat(parts,ignore_index=True).drop_duplicates(subset=["source_id"],keep="first")
        u["cone_sep_deg"]=hav(u.ra.values,u.dec.values)
        u=u[u.cone_sep_deg<=RAD].copy()
    else:
        u=pd.DataFrame()
    u.to_csv(OUT/outname,index=False)
    unions[kind]=len(u)
    log(f"UNION {kind} clipped n={len(u)}")
(OUT/"failed_tiles.txt").write_text(("\n".join(failed)+"\n") if failed else "none\n")
(OUT/"endpoint.txt").write_text(f"{MODE[0]}\n")
log(f"TILES DONE unions={unions} failed={failed}")
