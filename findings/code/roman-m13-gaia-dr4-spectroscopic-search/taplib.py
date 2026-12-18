import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import time, requests
UA={"User-Agent":"sky-gaiadr4m13spec/1.0"}
def tap_query(endpoint, adql, timeout=120, tries=3):
    """Return CSV text or raise. HTML maintenance pages are failures (ESA outage precedent)."""
    last=None
    for i in range(tries):
        try:
            r=requests.post(endpoint,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
            txt=r.text
            if r.status_code==200 and txt and not txt.lstrip().lower().startswith("<!doctype") and not txt.lstrip().lower().startswith("<html"):
                return txt
            last=f"status={r.status_code} html={txt[:80]!r}"
        except Exception as e:
            last=repr(e)
        if i<tries-1: time.sleep([2,8,20][min(i,2)])
    raise RuntimeError(f"TAP failed after {tries}: {last}")
ESA="https://gea.esac.esa.int/tap-server/tap/sync"
def cone(ra,dec,rad_deg,cols,join=None):
    sel=",".join(cols)
    if join:
        q=f"SELECT TOP 500000 {sel} FROM gaiadr4.gaia_source AS g JOIN gaiadr4.{join} AS s ON g.source_id=s.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{dec},{rad_deg}))"
    else:
        q=f"SELECT TOP 500000 {sel} FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad_deg}))"
    return tap_query(ESA,q)
