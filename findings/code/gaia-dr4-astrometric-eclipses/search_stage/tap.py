"""ESA Gaia TAP helper (sync, with async fallback)."""
import requests, io, time, pandas as pd
TAP = "https://gea.esac.esa.int/tap-server/tap"
def q(adql, timeout=600):
    r = requests.post(TAP + "/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql), timeout=timeout)
    if r.status_code != 200 or r.text.lstrip().startswith("<"): raise RuntimeError(f"HTTP {r.status_code}: {r.text[:400]}")
    return pd.read_csv(io.StringIO(r.text))
def qa(adql, poll=5, maxwait=3600):
    r = requests.post(TAP + "/async", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=adql, PHASE="RUN"), timeout=120, allow_redirects=False)
    url = r.headers.get("Location") or r.url
    t0 = time.time()
    while time.time() - t0 < maxwait:
        ph = requests.get(url + "/phase", timeout=60).text.strip()
        if ph == "COMPLETED": break
        if ph in ("ERROR", "ABORTED"): raise RuntimeError(requests.get(url, timeout=60).text[:800])
        time.sleep(poll)
    res = requests.get(url + "/results/result", timeout=600)
    return pd.read_csv(io.StringIO(res.text))
