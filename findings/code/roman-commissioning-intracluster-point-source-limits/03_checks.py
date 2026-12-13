import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, urllib.parse, numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree
warnings.simplefilter("ignore"); Z=pd.read_csv("work/muse_intrastars/results/zone_sources.csv")
cf=pd.read_csv("work/muse_intrastars/results/clusters_frozen.csv")
Z=Z.sort_values("m158").reset_index(drop=True)
top=Z.head(20).copy()
def xy(ra,dec,ra0,dec0): return (np.asarray(ra)-ra0)*np.cos(np.radians(dec0))*3600,(np.asarray(dec)-dec0)*3600
rows=[]
for _,r in top.iterrows():
    cl=cf[cf.cluster_id.astype(str)==str(r.cluster_id)].iloc[0]; prog=int(cl.prog)
    s2=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","m158","C1"])
    sx,sy=xy(s2.ra.values,s2.dec.values,r.ra,r.dec)
    d=np.hypot(sx,sy); j=int(np.argmin(d))
    rs=np.abs(s2.C1.values-float(cl.C1c))<=0.20
    d_rs=np.min(np.hypot(sx[rs],sy[rs])) if rs.sum() else np.nan
    rows.append(dict(cluster_id=r.cluster_id,prog=prog,ra=r.ra,dec=r.dec,m158=r.m158,sep_centre=r.sep_centre_arcsec,
        sep_nearest_member=r.sep_nearest_member_arcsec,
        sep_nearest_sample2=float(d[j]),mag_nearest_sample2=float(s2.m158.values[j]),
        sep_nearest_RS_sample2=float(d_rs),shred_proxy_2arcsec_RS=bool(d_rs<=2.0)))
B=pd.DataFrame(rows)
# SIMBAD TAP cone 2 arcsec (dated 2026-12-13, generic UA, Harvard mirror as in muse_clusterLF)
import io
sess=requests.Session(); sess.headers.update({"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"})
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    r=sess.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=120)
    if r.status_code!=200 or r.text.lstrip().startswith("<"): return None
    try: return pd.read_csv(io.StringIO(r.text))
    except Exception: return None
ctrl=tap("SELECT main_id FROM basic WHERE main_id LIKE "+chr(39)+"%ACO 3128%"+chr(39))
print("SIMBAD control Abell3128 rows", 0 if ctrl is None else len(ctrl),flush=True)
names=[]
for _,r in B.iterrows():
    if ctrl is None: names.append("NOT_CHECKED:control_failed"); continue
    q=(f"SELECT TOP 3 main_id,otype,ra,dec FROM basic WHERE "
       f"CONTAINS(POINT({chr(39)}ICRS{chr(39)},ra,dec),CIRCLE({chr(39)}ICRS{chr(39)},{r.ra},{r.dec},0.000556))=1")
    d=tap(q)
    if d is None: names.append("NOT_CHECKED:tapfail")
    elif len(d)==0: names.append("NONE")
    else: names.append(";".join(d.main_id.astype(str)))
B["simbad_cone2arcsec"]=names
B.to_csv("work/muse_intrastars/results/bright20.csv",index=False)
print(B.to_string(),flush=True)
# skydex matches all centres
inp=cf[["ra_used","dec_used"]].rename(columns={"ra_used":"ra","dec_used":"dec"}); inp["id"]=cf.cluster_id.values
inp.to_csv("work/muse_intrastars/results/skydex_input.csv",index=False)
import subprocess
r=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv","work/muse_intrastars/results/skydex_input.csv","--ra-col","ra","--dec-col","dec","--id-col","id","--radius","120","--out","work/muse_intrastars/results/skydex_matches.txt"],capture_output=True,text=True)
open("work/muse_intrastars/results/skydex_match.log","w").write(r.stdout+r.stderr)
print("match rc",r.returncode,flush=True)
print("wrote bright20 + skydex_input",flush=True)
