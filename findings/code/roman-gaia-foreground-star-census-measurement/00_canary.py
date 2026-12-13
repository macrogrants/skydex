import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, datetime, sys
import pandas as pd, requests
LOG="work/muse_fgstars/canary_log.txt"
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
HDR={"User-Agent":"sky-fgstars/1.0"}
def log(msg):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+msg
    print(line, flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
def tap(adql, tries=3):
    last="FAILED not attempted"
    for a in range(tries):
        try:
            r=requests.post(TAP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="1000", QUERY=adql), headers=HDR, timeout=110)
            if r.status_code!=200 or r.text.lstrip().startswith("<"):
                last=f"FAILED HTTP {r.status_code} bodyhead={r.text[:200]!r}"; log(adql[:90]+" :: "+last); continue
            return pd.read_csv(io.StringIO(r.text), dtype={"source_id": str}), "OK"
        except Exception as e:
            last=f"FAILED {type(e).__name__} {e}"; log(adql[:90]+" :: "+last)
        time.sleep(3*(a+1))
    return None, last
# Canary A: TOP 5 in 0.1 deg cone must return exactly 5
df,st=tap("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1")
log(f"CANARY-A cone TOP5 {st} n={0 if df is None else len(df)}")
if df is None or len(df)!=5:
    log("CANARY-A FAILED stop"); sys.exit(2)
sid=str(df.iloc[0]["source_id"]).strip(); ra0=float(df.iloc[0]["ra"]); dec0=float(df.iloc[0]["dec"])
# Canary B: by-id round trip must return exactly 1 row within 1 arcsec
df2,st2=tap(f"SELECT source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE source_id={sid}")
log(f"CANARY-B by-id {sid} {st2} n={0 if df2 is None else len(df2)}")
if df2 is None or len(df2)!=1:
    log("CANARY-B FAILED stop"); sys.exit(2)
import math
sep=math.hypot((float(df2.iloc[0]["ra"])-ra0)*math.cos(math.radians(dec0)), float(df2.iloc[0]["dec"])-dec0)*3600.0
log(f"CANARY-B round-trip separation {sep:.4f} arcsec (limit 1.0)")
if sep>1.0:
    log("CANARY-B FAILED stop"); sys.exit(2)
log("CANARIES PASSED")
