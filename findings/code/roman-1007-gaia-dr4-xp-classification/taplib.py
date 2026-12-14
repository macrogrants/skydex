import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd
# ESA sync primary; on ESA maintenance page, switch (once per process, logged) to the
# Gaia@AIP partner async TAP for the same gaiadr4 tables (method copied from
# muse_gaiadr4eclipticxp/taplib.py, Amendment A4). Identical canary row gates use.
ESA="https://gea.esac.esa.int/tap-server/tap/sync"
AIP="https://gaia.aip.de/tap/async"
UA={"User-Agent":"sky-gaiadr41007xp/1.0"}
_S=requests.Session(); _S.headers.update(UA)
MODE=[None]
def _esa(q):
    try:
        r=_S.post(ESA,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},timeout=600)
        if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
            time.sleep(0.6); return r.text
        print(f"ESA TAP http {r.status_code} non-CSV head: {r.text[:120]!r}",flush=True)
    except Exception as e:
        print(f"ESA TAP err: {e!r}",flush=True)
    return None
def _aip(q):
    try:
        r=_S.post(AIP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="10000",QUERY=q),timeout=180,allow_redirects=False)
        job=r.headers.get("Location")
        if r.status_code not in (200,303) or not job:
            print(f"AIP TAP submit http {r.status_code}: {r.text[:200]!r}",flush=True); return None
        for _ in range(180):
            time.sleep(2)
            g=_S.get(job,timeout=180)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                print(f"AIP TAP job ERROR: {g.text[:300]!r}",flush=True); return None
        else:
            print("AIP TAP job timeout after 360s poll",flush=True); return None
        res=job.rstrip("/")+"/results/result"
        g=_S.get(res,params={"FORMAT":"csv"},timeout=600)
        if g.status_code==200 and g.text.strip() and not g.text.lstrip().startswith("<"):
            time.sleep(0.6); return g.text
        print(f"AIP TAP result http {g.status_code}: {g.text[:200]!r}",flush=True)
    except Exception as e:
        print(f"AIP TAP err: {e!r}",flush=True)
    return None
def tap(adql, tries=4):
    for k in range(tries):
        if MODE[0]!="aip":
            txt=_esa(adql)
            if txt is not None:
                if MODE[0] is None: print("TAP endpoint: ESA sync",flush=True)
                MODE[0]="esa"; return txt
            MODE[0]="aip"; print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (Amendment A4)",flush=True)
        txt=_aip(adql)
        if txt is not None: return txt
        print(f"TAP/AIP try{k} failed",flush=True)
        time.sleep([2,8,20,45][min(k,3)])
    return None
def tapdf(adql, dtype=None):
    txt=tap(adql)
    if txt is None: return None
    try: return pd.read_csv(io.StringIO(txt),dtype=dtype or {})
    except Exception as e: print("parse err",e,flush=True); return None
