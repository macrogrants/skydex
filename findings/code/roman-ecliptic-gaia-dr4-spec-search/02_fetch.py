import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen own-cone retrieval (Amendment A4 final strategy): tiled
# galaxy/qso candidate cones joined to gaia_source + direct gum boxes,
# per ecliptic subfield. Cached per tile, resume-safe. Failed tiles
# logged NOT CHECKED for that tile.
import sys, pathlib, json, math, time
sys.path.insert(0,"code/muse_gaiadr4eclipticspec")
from taplib import tapdf
import pandas as pd, numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"; RAW=W/"raw"; RAW.mkdir(parents=True,exist_ok=True)
can=json.loads((W/"canary.json").read_text())
foot=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/footprint_audit.csv")
name_map={"1083_orion_irvar":"1083_orion","1083_303stare":"1083_303"}
def tiles(ramin,ramax,decmin,decmax):
    ramin-=0.1; ramax+=0.1; decmin=max(-89.9,decmin-0.1); decmax=min(89.9,decmax+0.1)
    out=[]; dec=decmin+0.3
    while dec<=decmax+1e-9:
        step=0.6/max(0.05,math.cos(math.radians(dec)))
        ra=ramin+0.3
        while ra<=ramax+1e-9:
            out.append((round(ra,6),round(dec,6))); ra+=step
        dec+=0.6
    return out
log=[]
def run_tile(kind,field,idx,ra0,dec0):
    fn=RAW/f"spec_{kind}_{field}_tile{idx:02d}.csv"
    if fn.exists(): return "cached",len(pd.read_csv(fn,dtype={"source_id":str})) if fn.stat().st_size>10 else 0
    if kind=="gal":
        extra="gc.classprob_dsc_combmod_galaxy AS prob_gal,gc.classprob_dsc_combmod_quasar AS prob_qso,gc.redshift_ugc AS z_ugc,gc.redshift_ugc_lower AS z_ugc_lo,gc.redshift_ugc_upper AS z_ugc_hi,gc.classlabel_dsc AS label_dsc"
        tbl="galaxy_candidates"
    else:
        extra="gc.classprob_dsc_combmod_galaxy AS prob_gal,gc.classprob_dsc_combmod_quasar AS prob_qso,gc.redshift_qsoc AS z_qsoc,gc.redshift_qsoc_lower AS z_qsoc_lo,gc.redshift_qsoc_upper AS z_qsoc_hi,gc.redshift_qsoc_prob AS z_qsoc_prob,gc.redshiftalt_qsoc AS z_qsoc_alt,gc.classlabel_dsc AS label_dsc"
        tbl="qso_candidates"
    q=(f"SELECT TOP 10000 gs.source_id,gs.ra,gs.dec,gs.ref_epoch,gs.pmra,gs.pmdec,gs.parallax,gs.phot_g_mean_mag,{extra} "
       f"FROM gaiadr4.gaia_source gs JOIN gaiadr4.{tbl} gc ON gc.source_id=gs.source_id "
       f"WHERE 1=CONTAINS(POINT('ICRS',gs.ra,gs.dec),CIRCLE('ICRS',{ra0},{dec0},0.5))")
    df=tapdf(q,dtype={"source_id":str},tries=2)
    if df is None:
        fn.with_suffix(".csv.fail").write_text("FAIL\n"); return "FAIL",0
    df.to_csv(fn,index=False)
    return "ok",len(df)
summary={}
for _,r in foot.iterrows():
    field=name_map.get(r.field,r.field)
    tl=tiles(float(r.ra_min),float(r.ra_max),float(r.dec_min),float(r.dec_max))
    for kind,ready in [("gal",can["table_ready"].get("galaxy_candidates",False)),("qso",can["table_ready"].get("qso_candidates",False))]:
        if not ready:
            log.append(dict(field=field,kind=kind,status="NOT_CHECKED_TABLE",n=0)); continue
        nok=nfail=ntot=0
        for i,(ra0,dec0) in enumerate(tl):
            st,n=run_tile(kind,field,i,ra0,dec0)
            log.append(dict(field=field,kind=kind,tile=i,ra0=ra0,dec0=dec0,status=st,n=n))
            print(field,kind,i,st,n,flush=True)
            nok+= st in ("ok","cached"); nfail+= st=="FAIL"; ntot+=n
        summary[f"{field}_{kind}"]={"tiles":len(tl),"ok":nok,"fail":nfail,"rows":ntot}
    for kind,tbl,readyk in [("gumgal","gum_galaxy","gum_galaxy"),("gumqso","gum_qso","gum_qso")]:
        fn=RAW/f"spec_{kind}_{field}.csv"
        if fn.exists(): continue
        if not can["table_ready"].get(readyk,False):
            log.append(dict(field=field,kind=kind,status="NOT_CHECKED_TABLE",n=0)); continue
        q=(f"SELECT TOP 20000 source_id,ra,dec,pmra,pmdec,redshift,mag_g FROM gaiadr4.{tbl} "
            f"WHERE ra BETWEEN {float(r.ra_min)-0.1} AND {float(r.ra_max)+0.1} AND dec BETWEEN {float(r.dec_min)-0.1} AND {float(r.dec_max)+0.1}")
        df=tapdf(q,dtype={"source_id":str},tries=2)
        if df is None:
            log.append(dict(field=field,kind=kind,status="FAIL",n=0)); print(field,kind,"FAIL",flush=True)
        else:
            df.to_csv(fn,index=False); log.append(dict(field=field,kind=kind,status="ok",n=len(df))); print(field,kind,"ok",len(df),flush=True)
pd.DataFrame(log).to_csv(W/"fetch_log.csv",index=False)
(W/"fetch_summary.json").write_text(json.dumps(summary,indent=1))
print("FETCH_DONE",json.dumps(summary)[:3000],flush=True)
