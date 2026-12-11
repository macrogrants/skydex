# Minimal async TAP (UWS) client with retries; generic User-Agent.
import requests, time, io, re
from astropy.table import Table
S = requests.Session(); S.headers["User-Agent"] = "python-astro-client"
def tap_async(base, query, uploads=None, fmt="csv", maxrec=None, tries=4, poll=3, timeout=3600, lang="ADQL"):
    last=None
    for k in range(tries):
        try:
            data = {"REQUEST":"doQuery","LANG":lang,"FORMAT":fmt,"QUERY":query,"PHASE":"RUN"}
            if maxrec: data["MAXREC"]=str(maxrec)
            files=None
            if uploads:
                data["UPLOAD"]=";".join(f"{n},param:{n}" for n in uploads)
                files={n:(n+".xml",b,"application/x-votable+xml") for n,b in uploads.items()}
            r = S.post(base+"/async", data=data, files=files, allow_redirects=False, timeout=300)
            url = r.headers.get("Location") or r.url
            if r.status_code not in (200,303,302): raise RuntimeError(f"submit {r.status_code} {r.text[:300]}")
            t0=time.time()
            while True:
                ph = S.get(url+"/phase", timeout=120).text.strip()
                if ph in ("COMPLETED","ERROR","ABORTED"): break
                if time.time()-t0>timeout: raise RuntimeError("timeout")
                time.sleep(poll)
            if ph!="COMPLETED":
                err = S.get(url+"/error", timeout=120).text[:500]
                raise RuntimeError(f"job {ph}: {err}")
            res = S.get(url+"/results/result", timeout=1800)
            res.raise_for_status()
            if fmt=="csv": return Table.read(io.BytesIO(res.content), format="csv")
            return Table.read(io.BytesIO(res.content), format="votable")
        except Exception as e:
            last=e; print("  retry",k,repr(e)[:300],flush=True); time.sleep(10*(k+1))
    raise last
def votable_bytes(tab):
    b=io.BytesIO(); tab.write(b, format="votable"); return b.getvalue()
