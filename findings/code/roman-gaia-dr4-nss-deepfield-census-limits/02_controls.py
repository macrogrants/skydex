import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Must-return controls per table BEFORE any box fetch / Roman matching.
# BH: TOP-1 row of bh_two_body_orbit itself (Gaia-BHOI-044, sid 2027584142692981504,
#     ra298.887 dec27.593 from cached top5b) must return by source_id and by cone.
#     NOTE (diagnosed 2026-12-13): Skydex gaia-dr4-mass-gap-bh-pair source
#     5270815309109405696 is explicitly "outside gaiadr4.bh_two_body_orbit" - its
#     by-id n=0 in that table is EXPECTED and recorded as a negative, not a failure.
# ESA TAP cone syntax is 1=CONTAINS(...) (plain WHERE CONTAINS -> HTTP400 parse error,
# diagnosed by the first control run; fixed here before any matching).
# Exoplanet/NSS(2body,supp,multiple): TOP-1 row round-trip cone must return it.
# Also: gaia_source ref_epoch/pm for the BH control source (DR4 epoch statement).
import io, time, datetime, json
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4nss/raw")
LOG=os.path.join(RAW,"controls_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-gaia4nss/1.0 public-data research read-only TAP"}
Q=chr(39)
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=120):
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="500000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:250]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text)); df.to_csv(os.path.join(RAW,name+".csv"),index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE/FAILED timeout=%ds tries=%d :: %s"%(timeout,tries,last)); return None

out={}
# BH by-id + cone + gaia_source epoch
bh_top=pd.read_csv(os.path.join(RAW,"top5b_bh_two_body_orbit.csv"))
bh_id=int(bh_top.source_id.iloc[0]); bh_ra,bh_dec=float(bh_top.ra.iloc[0]),float(bh_top.dec.iloc[0])
log("BH control = TOP1 %s sid=%d ra=%.6f dec=%.6f"%(bh_top.gaia_black_hole_candidate_id.iloc[0],bh_id,bh_ra,bh_dec))
d=tap("ctrl_bh_byid","SELECT source_id,gaia_black_hole_candidate_id,ra,dec,pmra,pmdec,period,phot_g_mean_mag FROM gaiadr4.bh_two_body_orbit WHERE source_id=%d"%bh_id)
out["bh_byid_n"]= 0 if d is None else len(d); out["bh_byid_pass"]= bool(d is not None and len(d)>=1 and int(d.source_id.iloc[0])==bh_id)
# documented negative: mass-gap pair source explicitly outside bh_two_body_orbit
dneg=tap("ctrl_bh_massgap_negative","SELECT source_id FROM gaiadr4.bh_two_body_orbit WHERE source_id=5270815309109405696")
out["bh_massgap_outside_table_n"]= 0 if dneg is None else len(dneg)
cone="1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,0.02))"% (bh_ra,bh_dec)
d2=tap("ctrl_bh_cone","SELECT source_id,ra,dec FROM gaiadr4.bh_two_body_orbit WHERE "+cone)
out["bh_cone_n"]= 0 if d2 is None else len(d2); out["bh_cone_pass"]= bool(d2 is not None and len(d2)>=1)
d3=tap("ctrl_bh_gaia_source_epoch","SELECT source_id,ra,dec,pmra,pmdec,ref_epoch,parallax,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id=%d"%bh_id)
out["bh_gaia_source_n"]= 0 if d3 is None else len(d3)
if d3 is not None and len(d3):
    out["ref_epoch_bh_control"]=float(d3.ref_epoch.iloc[0]); out["bh_pm"]=[float(d3.pmra.iloc[0]),float(d3.pmdec.iloc[0])]
    log("BH control gaia_source ref_epoch=%s pm=%s,%s"%(out["ref_epoch_bh_control"],d3.pmra.iloc[0],d3.pmdec.iloc[0]))
# ref_epoch distribution sample (TOP 1000 gaia_source in a box? use BH table join instead: simpler TOP 2000 gaia_source ref_epoch values)
d4=tap("ctrl_ref_epoch_sample","SELECT TOP 2000 ref_epoch FROM gaiadr4.gaia_source")
if d4 is not None and len(d4):
    out["ref_epoch_unique_sample"]=sorted([float(x) for x in d4.ref_epoch.dropna().unique()])[:10]
    log("ref_epoch unique in TOP2000 gaia_source: %s"%out["ref_epoch_unique_sample"])
# Round-trip cones from cached TOP5 rows
for short in ["nss_two_body_orbit","nss_two_body_orbit_supp","nss_multiple_orbits"]:
    top=pd.read_csv(os.path.join(RAW,"top5b_%s.csv"%short))
    ra0,dec0,sid=float(top.ra.iloc[0]),float(top.dec.iloc[0]),int(top.source_id.iloc[0])
    cone="1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%r,%r,%r))"%(ra0,dec0,2/3600)
    d=tap("ctrl_%s_roundtrip"%short,"SELECT TOP 5 source_id,ra,dec FROM gaiadr4.%s WHERE %s"%(short,cone))
    ok = d is not None and len(d)>=1 and sid in set(d.source_id.astype(int))
    out[short+"_roundtrip_pass"]=bool(ok); out[short+"_roundtrip_n"]= 0 if d is None else len(d)
    log("%s roundtrip sid=%d ra=%.6f dec=%.6f pass=%s n=%s"%(short,sid,ra0,dec0,ok,out[short+"_roundtrip_n"]))
# Exoplanet: join gaia_source for TOP1, round-trip cone on gaia_source, exoplanet by-id
top=pd.read_csv(os.path.join(RAW,"top5b_gaia_exoplanet_candidates.csv"))
sid=int(top.source_id.iloc[0])
d=tap("ctrl_exo_byid","SELECT source_id,gaia_candidate_id,known_system FROM gaiadr4.gaia_exoplanet_candidates WHERE source_id=%d"%sid)
out["exo_byid_pass"]=bool(d is not None and len(d)>=1)
d=tap("ctrl_exo_gaia_source","SELECT source_id,ra,dec,pmra,pmdec,ref_epoch FROM gaiadr4.gaia_source WHERE source_id=%d"%sid)
out["exo_gaia_source_pass"]=bool(d is not None and len(d)>=1)
if d is not None and len(d)>=1:
    ra0,dec0=float(d.ra.iloc[0]),float(d.dec.iloc[0])
    cone="1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%r,%r,%r))"%(ra0,dec0,2/3600)
    d2=tap("ctrl_exo_roundtrip","SELECT TOP 5 source_id,ra,dec FROM gaiadr4.gaia_source WHERE "+cone)
    out["exo_roundtrip_pass"]=bool(d2 is not None and len(d2)>=1 and sid in set(d2.source_id.astype(int)))
    log("exo roundtrip sid=%d pass=%s"%(sid,out.get("exo_roundtrip_pass")))
with open(os.path.join(RAW,"controls_summary.json"),"w") as f: json.dump(out,f,indent=1,default=str)
log("CONTROLS SUMMARY "+json.dumps(out,default=str))
print(json.dumps(out,indent=1,default=str))
