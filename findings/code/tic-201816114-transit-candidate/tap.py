"""Minimal TAP sync helper (generic User-Agent)."""
import requests, io, time
from astropy.table import Table
UA={"User-Agent":"python-requests (tess-eb-search)"}
GAIA="https://gea.esac.esa.int/tap-server/tap/sync"
VIZ="https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
SIMBAD="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
def tap(url,q,upload=None,maxrec=2000000,tries=3,fmt="csv"):
    data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":fmt,"QUERY":q,"MAXREC":str(maxrec)}
    files=None
    if upload is not None:
        name,tab=upload
        b=io.BytesIO(); tab.write(b,format="votable"); b.seek(0)
        data["UPLOAD"]=f"{name},param:{name}"
        files={name:(name+".xml",b.getvalue())}
    for i in range(tries):
        try:
            r=requests.post(url,data=data,files=files,headers=UA,timeout=600)
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return Table.read(r.text,format="ascii.csv") if r.text.strip() else Table()
            err=f"HTTP {r.status_code}: {r.text[:400]}"
        except Exception as e:
            err=repr(e)
        time.sleep(5*(i+1))
    raise RuntimeError(err)

def tap_async(url_sync, q, poll=5, maxwait=1800):
    """TAP async job via plain HTTP; returns an astropy Table."""
    import re
    base = url_sync.rsplit("/sync", 1)[0] + "/async"
    r = requests.post(base, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q, "PHASE": "RUN"},
                      headers=UA, timeout=120, allow_redirects=True)
    job = r.url
    t0 = time.time()
    while time.time() - t0 < maxwait:
        ph = requests.get(job + "/phase", headers=UA, timeout=60).text.strip()
        if ph == "COMPLETED":
            res = requests.get(job + "/results/result", headers=UA, timeout=600)
            return Table.read(res.text, format="ascii.csv")
        if ph in ("ERROR", "ABORTED"):
            raise RuntimeError(ph + " " + requests.get(job + "/error", headers=UA, timeout=60).text[:400])
        time.sleep(poll)
    raise RuntimeError("timeout")
