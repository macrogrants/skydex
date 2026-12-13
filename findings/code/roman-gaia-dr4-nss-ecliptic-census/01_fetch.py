import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 01 fetch (RULES sec2): NSS2 in 0.5deg Dec strips per subfield box; NSS2S/NSSM/NSSMS
# single box per subfield; BH/EXO reused read-only from gaia4nss cache (copied here).
# Sequential ESA TAP, timeout 180 x3, backoff 5/10/15. Failed strip = NOT CHECKED cell.
import io, time, datetime, json, shutil
import pandas as pd, requests
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss"); RAW=os.path.join(W,"raw"); os.makedirs(RAW,exist_ok=True)
LOG=os.path.join(RAW,"fetch_log.txt")
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-eclipticnss/1.0 public-data research read-only TAP"}
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True); open(LOG,"a").write(line+"\n")
def tap(name,adql,tries=3,timeout=180):
    p=os.path.join(RAW,name+".csv")
    if os.path.exists(p):
        log(name+" SKIP cached"); return pd.read_csv(p,dtype={"source_id":str})
    with open(os.path.join(RAW,name+".adql.txt"),"w") as f: f.write(adql+"\n")
    last="not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="2000000",QUERY=adql),headers=HDR,timeout=timeout)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last="HTTP %d head=%r"%(r.status_code,r.text[:200]); log(name+" att%d "%(a+1)+last); time.sleep(5*(a+1)); continue
            df=pd.read_csv(io.StringIO(r.text),dtype={"source_id":str})
            df.to_csv(p,index=False)
            log("%s OK n=%d"%(name,len(df))); return df
        except Exception as e:
            last="%s: %s"%(type(e).__name__,e); log(name+" att%d FAIL "%(a+1)+last); time.sleep(5*(a+1))
    log(name+" UNAVAILABLE :: %s"%last); return None

summary={}
# reused BH/EXO (copies; provenance sha in 00_audit novelty_audit.json)
for src,dst in [("work/muse_gaia4nss/raw/bh_all.csv","bh_all_reused.csv"),
                ("work/muse_gaia4nss/raw/exo_joined_all.csv","exo_joined_all_reused.csv")]:
    d=os.path.join(RAW,dst)
    if not os.path.exists(d): shutil.copyfile(os.path.join(ROOT,src),d)
    summary[dst]=int(len(pd.read_csv(d,usecols=["source_id"])))
    log("%s reused n=%d"%(dst,summary[dst]))

boxes=pd.read_csv(os.path.join(W,"boxes.csv"))
BASE="source_id,solution_id,solution_type,subtype,ra,dec,pmra,pmdec,parallax,period,eccentricity,mass_function,significance,gof"
TABLES={
 "nss2":("gaiadr4.nss_two_body_orbit",BASE,True),
 "nss2s":("gaiadr4.nss_two_body_orbit_supp",BASE,False),
 "nssm":("gaiadr4.nss_multiple_orbits",BASE+",period2",False),
 "nssms":("gaiadr4.nss_multiple_orbits_supp",BASE+",period2",False),
}
for key,(table,cols,strip) in TABLES.items():
    parts_all=[]; cells={}
    for _,b in boxes.iterrows():
        field=b.field; ra1,ra2,dec1,dec2=float(b.ra1),float(b.ra2),float(b.dec1),float(b.dec2)
        edges=[]
        if strip:
            x=dec1
            while x<dec2-1e-9: edges.append((x,min(x+0.5,dec2))); x+=0.5
        else:
            edges=[(dec1,dec2)]
        parts=[]; ok=True; ncell=0
        for lo,hi in edges:
            name="%s_%s_dec%.2f"%(key,field,lo)
            q=("SELECT %s FROM %s WHERE ra BETWEEN %r AND %r AND dec BETWEEN %r AND %r"%(cols,table,ra1,ra2,lo,hi))
            d=tap(name,q)
            if d is None: ok=False; continue
            if len(d): d=d.copy(); d["field"]=field; parts.append(d); ncell+=len(d)
        cells[field]={"ok":ok,"n":ncell,"strips":len(edges)}
        parts_all+=parts
        log("%s %s n=%d ok=%s"%(key,field,ncell,ok))
    if parts_all:
        allp=pd.concat(parts_all,ignore_index=True)
        ndup=0
        if "solution_id" in allp.columns:
            ndup=len(allp)-allp.drop_duplicates(subset=["source_id","solution_id","field"]).shape[0]
            allp=allp.drop_duplicates(subset=["source_id","solution_id","field"],keep="first")
        allp.to_csv(os.path.join(RAW,"%s_allfields.csv"%key),index=False)
        summary[key]={"n_rows":len(allp),"boundary_dupes_removed":int(ndup),"cells":cells}
    else:
        summary[key]={"n_rows":0,"cells":cells}
    json.dump(summary,open(os.path.join(RAW,"fetch_summary.json"),"w"),indent=1,default=str)
log("FETCH DONE")
print(json.dumps({k:(v if not isinstance(v,dict) else v.get("n_rows",v)) for k,v in summary.items()},indent=1,default=str))
