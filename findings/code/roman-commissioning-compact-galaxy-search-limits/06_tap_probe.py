import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io,time,warnings; warnings.simplefilter("ignore")
import pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
def tap(url,q,timeout=300):
    t=time.time()
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=timeout)
        el=time.time()-t
        print(" status",r.status_code,"elapsed %.1fs"%el,"bytes",len(r.content),flush=True)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): print(r.text[:300]); return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception as e:
        print(" FAIL",repr(e)[:200]); return None
print("SIMBAD control Abell3128 600as",flush=True)
q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 52.725, -52.39, %.3f)) = 1"%(600/3600)
d=tap("https://simbad.harvard.edu/simbad/sim-tap/sync",q); print(" rows",0 if d is None else len(d)); print(d.head(3).to_string() if d is not None and len(d) else "")
print("NED control NGC1316",flush=True)
q="SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 50.6738, -37.2082, 0.01)) = 1"
d=tap("https://ned.ipac.caltech.edu/tap/sync",q); print(" rows",0 if d is None else len(d)); print(d.head(3).to_string() if d is not None and len(d) else "")
print("SIMBAD box 1084 test ra 261-267 dec 71.5-74.5 (TOP 200000)",flush=True)
q="SELECT TOP 200000 main_id, ra, dec, otype FROM basic WHERE ra BETWEEN 261 AND 267 AND dec BETWEEN 71.5 AND 74.5"
d=tap("https://simbad.harvard.edu/simbad/sim-tap/sync",q); print(" rows",0 if d is None else len(d))
print("NED box 1084 test (TOP 200000)",flush=True)
q="SELECT TOP 200000 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE ra BETWEEN 261 AND 267 AND dec BETWEEN 71.5 AND 74.5"
d=tap("https://ned.ipac.caltech.edu/tap/sync",q); print(" rows",0 if d is None else len(d))
