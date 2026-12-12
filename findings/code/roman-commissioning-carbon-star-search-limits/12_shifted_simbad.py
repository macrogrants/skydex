"""K3 shifted-position control: SIMBAD cones at dec+60as for pixel passers."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, requests, pandas as pd
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"
def q(adql):
    try:
        r=S.post(EP,data=dict(request="doQuery",lang="adql",format="csv",query=adql),timeout=60)
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text))
    except Exception:
        pass
    return None
inp="work/muse_carbonstars/pixel_passed_carbon.csv"
if not os.path.exists(inp):
    inp="work/muse_carbonstars/candidates_carbon.csv"
D=pd.read_csv(inp,dtype={"prog":str})
ctrl=q("SELECT main_id,ra,dec,otype FROM basic WHERE main_id='3C 273' OR main_id='IRC +10216'")
print("control rows",0 if ctrl is None else len(ctrl))
rows=[]
R=10/3600
for i,r in D.iterrows():
    d=q(f"SELECT main_id,ra,dec,otype,sp_type FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra},{r.dec+60/3600},{R}))=1")
    rows.append(dict(ra=float(r.ra),dec=float(r.dec),shifted_n=(-1 if d is None else len(d)),shifted_ids=("" if d is None or len(d)==0 else ";".join(d.main_id.astype(str)))))
pd.DataFrame(rows).to_csv("work/muse_carbonstars/simbad_shifted_carbon.csv",index=False)
print("done",len(rows))
