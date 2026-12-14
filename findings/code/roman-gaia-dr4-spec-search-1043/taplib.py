import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# TAP client: ESA sync first, Gaia@AIP partner async TAP fallback (frozen RULES
# endpoint rule; pattern from muse_gaiadr4eclipticxp taplib A2 / muse_gaiadr41061xp A4).
# HTML/non-CSV bodies are failures, never parsed. Sequential only.
import time, io, requests, pandas as pd
ESA = "https://gea.esac.esa.int/tap-server/tap/sync"
AIP = "https://gaia.aip.de/tap/async"
UA = {"User-Agent": "sky-gaiadr41043spec/1.0"}
_S = requests.Session(); _S.headers.update(UA)
MODE = [None]  # 'esa' or 'aip'; one endpoint per run once chosen (switch logged)

def _is_csv200(r):
    if r.status_code != 200:
        return False
    body = (r.text or "").strip()
    return bool(body) and not body.startswith("<") and "html" not in (r.headers.get("Content-Type") or "").lower()

def _esa(q, timeout=600):
    try:
        r = _S.post(ESA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=timeout)
        if _is_csv200(r):
            time.sleep(0.6); return r.text
        print(f"ESA TAP http {r.status_code} non-CSV head: {r.text[:120]!r}", flush=True)
    except Exception as e:
        print(f"ESA TAP err: {e!r}", flush=True)
    return None

def _aip(q, timeout=600):
    try:
        r = _S.post(AIP, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", PHASE="RUN", QUERY=q), timeout=180, allow_redirects=False)
        job = r.headers.get("Location")
        if r.status_code not in (200, 303) or not job:
            print(f"AIP TAP submit http {r.status_code}: {r.text[:200]!r}", flush=True); return None
        done = False
        for _ in range(180):
            time.sleep(2)
            g = _S.get(job, timeout=180)
            if "COMPLETED" in g.text:
                done = True; break
            if "ERROR" in g.text or "ABORTED" in g.text:
                print(f"AIP TAP job ERROR: {g.text[:300]!r}", flush=True); return None
        if not done:
            print("AIP TAP job timeout after 360s poll", flush=True); return None
        res = job.rstrip("/") + "/results/result"
        g = _S.get(res, params={"FORMAT": "csv"}, timeout=timeout)
        if _is_csv200(g):
            time.sleep(0.6); return g.text
        print(f"AIP TAP result http {g.status_code}: {g.text[:200]!r}", flush=True)
    except Exception as e:
        print(f"AIP TAP err: {e!r}", flush=True)
    return None

def tap(q, tries=4):
    for k in range(tries):
        if MODE[0] != "aip":
            txt = _esa(q)
            if txt is not None:
                if MODE[0] is None:
                    print("TAP endpoint: ESA sync", flush=True)
                MODE[0] = "esa"; return txt
            MODE[0] = "aip"
            print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (frozen endpoint rule)", flush=True)
        txt = _aip(q)
        if txt is not None:
            return txt
        print(f"TAP/AIP try{k} failed", flush=True)
        time.sleep([2, 8, 20, 45][min(k, 3)])
    return None

def tapdf(q, dtype=None):
    txt = tap(q)
    if txt is None:
        return None
    try:
        # Amendment A1 (2026-12-14): preserve source_id exactly as string.
        # Default float64 parsing corrupted >2^53 ids (C4 round-trip failure).
        dt = {"source_id": str}
        if dtype:
            dt.update(dtype)
        return pd.read_csv(io.StringIO(txt), dtype=dt)
    except Exception as e:
        print("parse err", e, flush=True); return None
