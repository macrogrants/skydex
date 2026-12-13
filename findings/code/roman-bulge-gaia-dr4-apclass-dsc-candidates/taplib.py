import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import time, io, requests, pandas as pd
URL = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "sky-bulgeapclass/1.0"}
def tap(adql, tries=2):
    for k in range(tries):
        try:
            r = requests.post(URL, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, headers=UA, timeout=600)
            if r.status_code == 200 and r.text.strip():
                time.sleep(0.6); return r.text
            print(f"TAP http {r.status_code} try{k}: {r.text[:200]}", flush=True)
        except Exception as e:
            print(f"TAP err try{k}: {e!r}", flush=True)
        time.sleep(2)
    return None
def tapdf(adql, dtype=None):
    txt = tap(adql)
    if txt is None: return None
    try: return pd.read_csv(io.StringIO(txt), dtype=dtype or {})
    except Exception as e: print("parse err", e, flush=True); return None
