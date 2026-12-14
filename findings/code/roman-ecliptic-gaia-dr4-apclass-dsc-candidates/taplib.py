import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# TAP client adapted from muse_gaiadr4eclipticspec/taplib.py (declared there
# from muse_gaiadr4eclipticxp): ESA sync once per run, then AIP partner async
# TAP for the rest of the run (RULES AIP precedent). Sequential only,
# generic UA, bounded retries.
import time, io, requests, pandas as pd
ESA = "https://gea.esac.esa.int/tap-server/tap/sync"
AIP = "https://gaia.aip.de/tap/async"
UA = {"User-Agent": "sky-gaiadr4eclipticapclass/1.0"}
_S = requests.Session(); _S.headers.update(UA)
MODE = [None]
STATE = {"endpoint": None, "switched": False}
LOG = []
def _esa(q):
    try:
        r = _S.post(ESA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=600)
        if r.status_code == 200 and r.text.strip() and not r.text.lstrip().startswith("<"):
            time.sleep(0.6); return r.text
        print(f"ESA TAP http {r.status_code} non-CSV head: {r.text[:120]!r}", flush=True)
        LOG.append(f"ESA http={r.status_code} head={r.text[:120]!r}")
    except Exception as e:
        print(f"ESA TAP err: {e!r}", flush=True); LOG.append(f"ESA err {e!r}")
    return None
def _aip(q):
    try:
        r = _S.post(AIP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", PHASE="RUN", MAXREC="20000", QUERY=q), timeout=180, allow_redirects=False)
        job = r.headers.get("Location")
        if r.status_code not in (200, 303) or not job:
            print(f"AIP TAP submit http {r.status_code}: {r.text[:200]!r}", flush=True); LOG.append("AIP submit fail"); return None
        for _ in range(180):
            time.sleep(2)
            g = _S.get(job, timeout=180)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                print(f"AIP TAP job ERROR: {g.text[:300]!r}", flush=True); LOG.append("AIP job ERROR"); return None
        else:
            print("AIP TAP job timeout after 360s poll", flush=True); LOG.append("AIP timeout"); return None
        res = job.rstrip("/") + "/results/result"
        g = _S.get(res, params={"FORMAT": "csv"}, timeout=600)
        if g.status_code == 200 and g.text.strip() and not g.text.lstrip().startswith("<"):
            time.sleep(0.6); return g.text
        print(f"AIP TAP result http {g.status_code}: {g.text[:200]!r}", flush=True); LOG.append(f"AIP result http={g.status_code}")
    except Exception as e:
        print(f"AIP TAP err: {e!r}", flush=True); LOG.append(f"AIP err {e!r}")
    return None
def tap(adql, tries=3):
    for k in range(tries):
        if MODE[0] != "aip":
            txt = _esa(adql)
            if txt is not None:
                if MODE[0] is None: print("TAP endpoint: ESA sync", flush=True)
                MODE[0] = "esa"; STATE["endpoint"] = "esa"; return txt
            MODE[0] = "aip"; STATE["endpoint"] = "aip"; STATE["switched"] = True
            print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (frozen AIP precedent)", flush=True)
        txt = _aip(adql)
        if txt is not None:
            STATE["endpoint"] = "aip"; return txt
        print(f"TAP/AIP try{k} failed", flush=True)
        time.sleep([5, 15, 30][min(k, 2)])
    return None
def tapdf(adql, dtype=None):
    txt = tap(adql)
    if txt is None: return None
    try: return pd.read_csv(io.StringIO(txt), dtype=dtype or {})
    except Exception as e: print("parse err", e, flush=True); return None
