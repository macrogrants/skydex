import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, io, requests, pandas as pd
ESA="https://gea.esac.esa.int/tap-server/tap/sync"
AIP="https://gaia.aip.de/tap/async"
UA={"User-Agent":"sky-gaiadr41061qso/1.0"}
_S=requests.Session(); _S.headers.update(UA)
MODE=[None]  # 'esa' sync or 'aip' async; one Gaia endpoint per run once chosen (switch logged)
def _is_csv200(r):
    # Frozen acceptance (RULES): HTTP 200, non-empty body not starting with '<', non-HTML
    # content-type. No substring tests on the body (parallax_error etc. must not trip).
    body=(r.text or "").strip()
    ct=(r.headers.get("Content-Type") or "").lower()
    return r.status_code==200 and bool(body) and not body.startswith("<") and "html" not in ct
def _esa(q):
    try:
        r=_S.post(ESA,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","MAXREC":"1000000","QUERY":q},timeout=600)
        if _is_csv200(r):
            time.sleep(0.6); return r.text
        print(f"ESA TAP http {r.status_code} non-CSV head: {r.text[:120]!r}",flush=True)
    except Exception as e:
        print(f"ESA TAP err: {e!r}",flush=True)
    return None
def _aip(q):
    # AIP partner async TAP fallback when ESA is unavailable (frozen endpoint rule;
    # precedent muse_gaiadr4eclipticxp A2 / muse_gaiadr41061spec taplib).
    try:
        r=_S.post(AIP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="1000000",QUERY=q),timeout=180,allow_redirects=False)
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
        if _is_csv200(g):
            time.sleep(0.6); return g.text
        print(f"AIP TAP result http {g.status_code}: {g.text[:200]!r}",flush=True)
    except Exception as e:
        print(f"AIP TAP err: {e!r}",flush=True)
    return None
def tap_text(adql, url=ESA, tries=4):
    """Gaia queries (url==ESA): ESA sync, AIP async fallback once per run. Other hosts: plain POST. None on failure (never fabricated)."""
    if url!=ESA:
        for k in range(tries):
            try:
                r=_S.post(url,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},timeout=600)
                if _is_csv200(r):
                    time.sleep(0.6); return r.text
                print(f"TAP http {r.status_code} try{k}: {r.text[:200]}",flush=True)
            except Exception as e:
                print(f"TAP err try{k}: {e!r}",flush=True)
            if k < tries-1: time.sleep([2,8,20,45][min(k,3)])
        return None
    for k in range(tries):
        if MODE[0]!="aip":
            txt=_esa(adql)
            if txt is not None:
                if MODE[0] is None: print("TAP endpoint: ESA sync",flush=True)
                MODE[0]="esa"; return txt
            MODE[0]="aip"; print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (frozen endpoint rule)",flush=True)
        txt=_aip(adql)
        if txt is not None: return txt
        print(f"TAP/AIP try{k} failed",flush=True)
        time.sleep([2,8,20,45][min(k,3)])
    return None
def tapdf(adql, url=ESA, tries=4, dtype=None):
    txt=tap_text(adql,url=url,tries=tries)
    if txt is None: return None
    try: return pd.read_csv(io.StringIO(txt),dtype=dtype or {})
    except Exception as e: print("parse err",e,flush=True); return None
