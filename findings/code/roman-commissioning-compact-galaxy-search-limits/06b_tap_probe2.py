import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io,time,warnings; warnings.simplefilter("ignore")
import pandas as pd, requests
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
def tap(url,q):
    t=time.time()
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=300)
        print("status",r.status_code,"elapsed %.1f"%(time.time()-t),"bytes",len(r.content),flush=True)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): print(r.text[:200]); return None
        return pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
    except Exception as e: print("FAIL",repr(e)[:150]); return None
for label,ra,dec,half in [("1049 cluster box 0.06deg",150.09,2.42,0.06),("1061 Abell box 0.22deg",52.725,-52.39,0.22)]:
    print(label,flush=True)
    q="SELECT TOP 200000 prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE ra BETWEEN %.4f AND %.4f AND dec BETWEEN %.4f AND %.4f"%(ra-half,ra+half,dec-half,dec+half)
    d=tap("https://ned.ipac.caltech.edu/tap/sync",q); print(" rows",0 if d is None else len(d),flush=True)
