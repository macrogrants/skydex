import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# TAP inventory (RULES frozen 2026-12-14): list gaiadr4 tables + columns, cached.
import io,time,requests,pandas as pd
UA={"User-Agent":"muse-gaiadr41026pm/1.0"}
OUT="work/muse_gaiadr41026pm/gaia"; LOG=open("work/muse_gaiadr41026pm/tap_log.txt","a")
Q=chr(39)

ESA_EP="https://gea.esac.esa.int/tap-server/tap/sync"
AIP_EP="https://gaia.aip.de/tap/async"
MODE=[None]
def _aip_text(adql,timeout=180):
    try:
        r=requests.post(AIP_EP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="50000",QUERY=adql),headers=UA,timeout=timeout,allow_redirects=False)
        job=r.headers.get("Location")
        if r.status_code not in (200,303) or not job:
            print(f"AIP submit http {r.status_code}: {r.text[:200]!r}",flush=True); return None
        for _ in range(180):
            time.sleep(2); g=requests.get(job,headers=UA,timeout=timeout)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                print(f"AIP job ERROR: {g.text[:300]!r}",flush=True); return None
        else:
            print("AIP job timeout 360s",flush=True); return None
        res=job.rstrip("/")+"/results/result"
        g=requests.get(res,params={"FORMAT":"csv"},headers=UA,timeout=600)
        if g.status_code==200 and g.text.strip() and not g.text.lstrip().startswith("<"):
            return g.text
        print(f"AIP result http {g.status_code}: {g.text[:200]!r}",flush=True)
    except Exception as e:
        print(f"AIP err: {e!r}",flush=True)
    return None
def _esa_text(adql,timeout=180):
    try:
        r=requests.get(ESA_EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
        if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
            return r.text
        print(f"ESA non-CSV http {r.status_code} len {len(r.text)} head {r.text[:120]!r}",flush=True)
    except Exception as e:
        print(f"ESA err {e!r}",flush=True)
    return None
def fetch_text(adql):
    if MODE[0]!="aip":
        txt=_esa_text(adql)
        if txt is not None:
            if MODE[0] is None: print("TAP endpoint: ESA sync",flush=True)
            MODE[0]="esa"; return txt
        MODE[0]="aip"; print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (Amendment A3)",flush=True)
    return _aip_text(adql)
def lm(m):
    print(m,flush=True); LOG.write(m+"\n"); LOG.flush()
def tap(name,adql,tries=4,timeout=180):
    open(f"{OUT}/{name}.adql.txt","w").write(adql+"\n"); last="none"
    for a in range(1,tries+1):
        txt=fetch_text(adql)
        lm(f"{name} att{a} endpoint={MODE[0]} len {0 if txt is None else len(txt)}")
        if txt is not None:
            try:
                df=pd.read_csv(io.StringIO(txt)); df.to_csv(f"{OUT}/{name}.csv",index=False); lm(f"{name} OK n={len(df)} cols={list(df.columns)}"); return df
            except Exception as e:
                last=repr(e); lm(f"{name} att{a} PARSEFAIL {last}")
        else:
            last="fetch failed (see endpoint log above)"
        if a<tries: time.sleep([5,15,30][a-1])
    lm(f"{name} FAILED {last}"); return None
tap("inventory_schemas","SELECT schema_name FROM TAP_SCHEMA.schemas")
tap("inventory_tables","SELECT schema_name, table_name FROM TAP_SCHEMA.tables WHERE schema_name = "+Q+"gaiadr4"+Q)
for tbl in ["gaiadr4.gaia_source","gaiadr4.all_source_astrometry"]:
    tap("columns_"+tbl.replace(".","_"),"SELECT TOP 1000 column_name FROM TAP_SCHEMA.columns WHERE table_name = "+Q+tbl+Q)
lm("INVENTORY DONE")
