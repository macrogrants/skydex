import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Box-strip queries per FROZEN RULES.md. Main RA 264.20-269.70 Dec -31.70..-26.70;
# shifted Dec+5.0 (Dec -26.70..-21.70). 0.5-deg Dec strips. Sequential, cached ADQL+CSV per strip.
# Tables: nss_two_body_orbit(+supp), nss_multiple_orbits(+supp) direct; rvs_two_body_orbit JOIN gaia_source.
# BH: no query (all 126 from gaia4nss cache, filtered locally in 03).
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RAW=os.path.join(W,"raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"query_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaiadr4bulgenss/1.0 public-data research read-only TAP"}
RA1,RA2=264.20,269.70
BOXES={"main":(-31.70,-26.70),"shift":(-26.70,-21.70)}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str,"solution_id":str})
            df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE tries=%d timeout=%ds :: %s"%(tries,timeout,last)); return None
cols2="source_id,solution_id,solution_type,subtype,ra,dec,parallax,pmra,pmdec,period,eccentricity,inclination,semi_major_axis,semi_amplitude_primary,semi_amplitude_secondary,mass_function,mass_ratio,g_luminosity_ratio,center_of_mass_velocity,significance,rv_used,temperature_primary"
colsm="source_id,solution_id,solution_type,subtype,ra,dec,parallax,pmra,pmdec,period,period2,eccentricity,eccentricity2,semi_major_axis,semi_major_axis2,semi_amplitude_primary,semi_amplitude_primary2,mass_function,significance"
TABLES=[("nss_two_body_orbit","gaiadr4.nss_two_body_orbit",cols2),
        ("nss_two_body_orbit_supp","gaiadr4.nss_two_body_orbit_supp",cols2),
        ("nss_multiple_orbits","gaiadr4.nss_multiple_orbits",colsm),
        ("nss_multiple_orbits_supp","gaiadr4.nss_multiple_orbits_supp",colsm)]
summary={}
for lab,table,cols in TABLES:
    for bname,(dec1,dec2) in BOXES.items():
        parts=[]; okstrips=[]; badstrips=[]
        edges=[]; x=dec1
        while x<dec2-1e-9: edges.append((round(x,2),round(min(x+0.5,dec2),2))); x+=0.5
        for lo,hi in edges:
            name="%s_%s_dec%.2f"%(lab,bname,lo)
            q="SELECT %s FROM %s WHERE ra BETWEEN %r AND %r AND dec BETWEEN %r AND %r"%(cols,table,RA1,RA2,lo,hi)
            d=tap(name,q)
            if d is None: badstrips.append(lo); continue
            okstrips.append(lo); parts.append(d)
        comb=None
        if parts:
            comb=pd.concat(parts,ignore_index=True)
            comb.to_csv(os.path.join(RAW,"%s_%s_%s.csv"%(("cone" if bname=="main" else "shift"),lab,bname)),index=False)
        summary["%s_%s"%(lab,bname)]={"n":(None if comb is None else int(len(comb))),"ok_strips":okstrips,"bad_strips":badstrips}
        log("%s %s TOTAL n=%s ok=%s bad=%s"%(lab,bname,summary["%s_%s"%(lab,bname)]["n"],okstrips,badstrips))
# rvs join strips (server-side join to gaia_source on g.ra/g.dec box)
rvcols=("r.source_id,r.solution_id,r.period,r.eccentricity,r.inclination,r.semi_amplitude_primary,r.center_of_mass_velocity,"
 "g.ra AS gaia_ra,g.dec AS gaia_dec,g.pmra AS gaia_pmra,g.pmdec AS gaia_pmdec,g.ref_epoch,g.phot_g_mean_mag,g.bp_rp,g.parallax AS gaia_parallax,g.ruwe AS gaia_ruwe")
for bname,(dec1,dec2) in BOXES.items():
    parts=[]; okstrips=[]; badstrips=[]
    edges=[]; x=dec1
    while x<dec2-1e-9: edges.append((round(x,2),round(min(x+0.5,dec2),2))); x+=0.5
    for lo,hi in edges:
        name="rvs_join_%s_dec%.2f"%(bname,lo)
        q=("SELECT %s FROM gaiadr4.rvs_two_body_orbit r JOIN gaiadr4.gaia_source g ON r.source_id=g.source_id "
           "WHERE g.ra BETWEEN %r AND %r AND g.dec BETWEEN %r AND %r"%(rvcols,RA1,RA2,lo,hi))
        d=tap(name,q)
        if d is None: badstrips.append(lo); continue
        okstrips.append(lo); parts.append(d)
    comb=None
    if parts:
        comb=pd.concat(parts,ignore_index=True)
        comb.to_csv(os.path.join(RAW,"%s_rvs_two_body_orbit_join_%s.csv"%("cone" if bname=="main" else "shift",bname)),index=False)
    summary["rvs_two_body_orbit_%s"%bname]={"n":(None if comb is None else int(len(comb))),"ok_strips":okstrips,"bad_strips":badstrips}
    log("rvs %s TOTAL n=%s ok=%s bad=%s"%(bname,summary["rvs_two_body_orbit_%s"%bname]["n"],okstrips,badstrips))
json.dump(summary,open(os.path.join(RAW,"box_summary.json"),"w"),indent=1,default=str)
log("BOX DONE "+json.dumps(summary,default=str)[:3000])
print("DONE02")
