import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Gaia DR4 primary DSC qso_candidates TAP x 1061 cone (frozen RULES). Sequential, cached.
# Endpoint: ESA sync -> AIP async once per run (frozen AIP mirror precedent, taplib).
import datetime, sys
import pandas as pd, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taplib import tapdf
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); RAW=os.path.join(ROOT,"work/muse_gaiadr41061qso/raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"tap_log.txt")
if not os.path.exists(LOG): open(LOG,"w").close()
QC=chr(39)
CRA, CDEC, RAD = 52.67917, -52.53056, 1.3
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+str(m)
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(name,adql,tries=3):
    out=os.path.join(RAW,name+".csv")
    if os.path.exists(out) and os.path.getsize(out)>10:
        try:
            df=pd.read_csv(out,dtype={"source_id":str}); log("%s EXISTS reuse n=%d"%(name,len(df))); return df
        except Exception: pass
    open(os.path.join(RAW,name+".adql.txt"),"w").write(adql+"\n")
    df=tapdf(adql,tries=tries,dtype={"source_id":str})
    if df is None:
        log(name+" FAILED :: NOT CHECKED"); return None
    df.to_csv(out,index=False); log("%s OK n=%d"%(name,len(df))); return df
GSEL=("g.source_id,g.ra,g.dec,g.ref_epoch,g.pmra,g.pmdec,g.pmra_error,g.pmdec_error,"
      "g.parallax,g.parallax_error,g.phot_g_mean_mag,g.phot_bp_mean_mag,g.phot_rp_mean_mag,g.bp_rp,g.ruwe,g.ra_error,g.dec_error")
VSEL=("v.classprob_dsc_combmod_quasar,v.classprob_dsc_combmod_galaxy,v.classlabel_dsc_joint,"
      "v.redshift_qsoc,v.redshift_qsoc_lower,v.redshift_qsoc_upper,v.redshift_qsoc_prob,v.redshiftalt_qsoc,"
      "v.vari_agn_membership_score,v.qso_variability,v.non_qso_variability,v.fractional_variability_g,"
      "v.host_galaxy_detected,v.flags_dsc")
def joinq(where):
    return "SELECT "+GSEL+","+VSEL+" FROM gaiadr4.gaia_source AS g JOIN gaiadr4.qso_candidates AS v ON g.source_id=v.source_id WHERE "+where
# --- canaries (before any main count) ---
t=tap("canary_schema_tables","SELECT table_name FROM TAP_SCHEMA.tables WHERE schema_name="+QC+"gaiadr4"+QC,tries=4)
if t is None:
    log("GAIA TAP SERVICE DOWN (ESA+AIP) after canary retries :: DSC counts NOT CHECKED (no tile query sent)")
    hdr="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc"
    open(os.path.join(RAW,"qso_tileunion.csv"),"w").write(hdr+"\n")
    log("TAP DONE (NOT CHECKED path)")
    raise SystemExit(0)
names=t.table_name.astype(str).tolist()
log("CANARY gaiadr4 tables n=%d gaia_source=%s qso_candidates=%s galaxy_candidates=%s ap_class=%s vari_agn=%s"%(
    len(names),"gaiadr4.gaia_source" in names,"gaiadr4.qso_candidates" in names,
    "gaiadr4.galaxy_candidates" in names,"gaiadr4.ap_class" in names,"gaiadr4.vari_agn" in names))
tap("canary_cols_qso_candidates","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+QC+"gaiadr4.qso_candidates"+QC+" ORDER BY column_name")
tap("canary_cols_ap_class","SELECT column_name,datatype,unit,description FROM TAP_SCHEMA.columns WHERE table_name="+QC+"gaiadr4.ap_class"+QC+" ORDER BY column_name")
c=tap("canary_3c273_qso",joinq("1=CONTAINS(POINT("+QC+"ICRS"+QC+",g.ra,g.dec),CIRCLE("+QC+"ICRS"+QC+",187.277,2.052,0.1))"))
can_id=None
if c is not None and len(c):
    pq=pd.to_numeric(c.get("classprob_dsc_combmod_quasar"),errors="coerce")
    sel=c[pq>=0.5]
    log("CANARY 3C273 qso rows=%d probQ>=0.5 n=%d"%(len(c),len(sel)))
    if len(sel): can_id=str(sel.source_id.iloc[0])
else:
    log("CANARY 3C273 qso rows=%s"%(None if c is None else len(c)))
    log("3C273 CANARY FAILED :: DSC counts NOT CHECKED path taken (no tile query sent)")
    hdr="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc"
    open(os.path.join(RAW,"qso_tileunion.csv"),"w").write(hdr+"\n")
    raise SystemExit(0)
if can_id:
    a=tap("canary_apclass_byid","SELECT source_id,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_star,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id="+can_id)
    log("CANARY ap_class by-id n=%s for %s"%(None if a is None else len(a),can_id))
# --- main tiles: r=0.42deg, 0.6deg tangent-plane grid, clipped <=1.3deg (frozen) ---
def hav_sep_as(ra,dec):
    r1,d1=np.radians(CRA),np.radians(CDEC); r2,d2=np.radians(np.asarray(ra,float)),np.radians(np.asarray(dec,float))
    a=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(a,0,1))))
tiles=[]; k=0
for dx in (-1.2,-0.6,0.0,0.6,1.2):
    for dy in (-1.2,-0.6,0.0,0.6,1.2):
        cra=CRA+dx/np.cos(np.radians(CDEC)); cdec=CDEC+dy
        if float(hav_sep_as(cra,cdec))<=RAD:
            tiles.append(("t%02d_dx%+.1f_dy%+.1f"%(k,dx,dy),round(float(cra),5),round(float(cdec),5),0.42)); k+=1
log("tiles n=%d (r=0.42 step 0.6 grid, centres <=1.3deg)"%len(tiles))
parts=[]; fails=[]
for tag,cra,cdec,rad in tiles:
    df=tap("qso_"+tag,joinq("1=CONTAINS(POINT("+QC+"ICRS"+QC+",g.ra,g.dec),CIRCLE("+QC+"ICRS"+QC+",%r,%r,%r))"%(cra,cdec,rad)))
    if df is None: fails.append(tag)
    elif len(df): parts.append(df)
log("tiles fails=%s"%fails)
open(os.path.join(RAW,"failed_tiles.txt"),"w").write("\n".join(fails)+"\n" if fails else "none\n")
ids90=[]
if parts:
    m=pd.concat(parts,ignore_index=True).drop_duplicates(subset=["source_id"])
    sep=hav_sep_as(m.ra.values,m.dec.values)
    m=m[sep<=RAD].copy()
    log("tileunion clipped<=1.3deg unique n=%d tiles_ok=%d/%d"%(len(m),len(tiles)-len(fails),len(tiles)))
    m.to_csv(os.path.join(RAW,"qso_tileunion.csv"),index=False)
    pq=pd.to_numeric(m.get("classprob_dsc_combmod_quasar"),errors="coerce")
    pg=pd.to_numeric(m.get("classprob_dsc_combmod_galaxy"),errors="coerce")
    m90=m[(pq>=0.9)&(pq>pg)]
    ids90=sorted(m90.source_id.astype(str).tolist())
    log("DQ90 union from tiles n=%d (tier count; supporting by-id next)"%len(ids90))
else:
    log("ALL TILES FAILED :: DSC counts NOT CHECKED")
    hdr="source_id,ra,dec,ref_epoch,pmra,pmdec,pmra_error,pmdec_error,parallax,parallax_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,ruwe,ra_error,dec_error,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classlabel_dsc_joint,redshift_qsoc,redshift_qsoc_lower,redshift_qsoc_upper,redshift_qsoc_prob,redshiftalt_qsoc,vari_agn_membership_score,qso_variability,non_qso_variability,fractional_variability_g,host_galaxy_detected,flags_dsc"
    open(os.path.join(RAW,"qso_tileunion.csv"),"w").write(hdr+"\n")
# --- supporting by-id for DQ90 union, chunk 500 (frozen) ---
def byid(prefix,query_fmt,ids):
    parts=[]; fails=[]
    for i in range(0,len(ids),500):
        chunk=ids[i:i+500]
        df=tap("%s_%05d"%(prefix,i),query_fmt(",".join(chunk)))
        if df is None: fails.append(i)
        elif len(df): parts.append(df)
    log("%s byid fails=%s"%(prefix,fails))
    if parts:
        u=pd.concat(parts).drop_duplicates(subset=["source_id"])
        u.to_csv(os.path.join(RAW,prefix+"_all.csv"),index=False)
        log("%s by-id union n=%d of %d ids"%(prefix,len(u),len(ids)))
        return u
    if not fails:
        # Amendment A2: queries succeeded with zero rows (checked-empty), not a failure.
        # Write a header-only union so downstream loaders read n=0 instead of ABSENT.
        first=os.path.join(RAW,"%s_%05d.csv"%(prefix,0))
        hdr=""
        if os.path.exists(first):
            with open(first) as fh: hdr=fh.readline().strip()
        open(os.path.join(RAW,prefix+"_all.csv"),"w").write(hdr+"\n")
        log("%s by-id union n=0 of %d ids (queries OK, zero rows returned)"%(prefix,len(ids)))
        return pd.DataFrame()
    log("%s by-id ALL FAILED :: NOT CHECKED"%prefix); return None
if ids90:
    byid("apclass_dq90_byid",lambda s:"SELECT source_id,classprob_dsc_combmod_quasar,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_star,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id IN ("+s+")",ids90)
    byid("galcand_dq90_byid",lambda s:"SELECT source_id,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,redshift_ugc FROM gaiadr4.galaxy_candidates WHERE source_id IN ("+s+")",ids90)
    byid("variagn_dq90_byid",lambda s:"SELECT source_id FROM gaiadr4.vari_agn WHERE source_id IN ("+s+")",ids90)
log("TAP DONE")
