import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import io, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
Q=chr(39)
UA={"User-Agent":"sky-research-client/1.0 (public-data research; read-only)"}
URL="https://simbad.harvard.edu/simbad/sim-tap/sync"
def tap(q):
    r=requests.post(URL,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=180)
    if r.status_code!=200 or r.text.lstrip().startswith("<"):
        print("TAPFAIL",r.status_code,r.text[:200],flush=True); return None
    return pd.read_csv(io.StringIO(r.text))
ctrl=tap("SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE "+Q+"%Abell 3128%"+Q)
print("CONTROL Abell3128 rows", 0 if ctrl is None else len(ctrl), flush=True)
if ctrl is not None: print(ctrl.to_string(),flush=True)
cl=pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv")
rows=[]
for _,r in cl.iterrows():
    name=str(r["name"])
    d=tap("SELECT top 20 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id = "+Q+name+Q)
    time.sleep(0.3)
    if d is None or len(d)==0:
        tok=name.split()[-1]
        d=tap("SELECT top 20 main_id, ra, dec, otype, rvz_redshift FROM basic WHERE main_id LIKE "+Q+"%"+tok+"%"+Q+" AND otype LIKE "+Q+"%ClG%"+Q)
        time.sleep(0.3)
    if d is None or len(d)==0:
        rows.append(dict(cluster_id=r.cluster_id,prog=r.prog,name=name,ra=r.ra,dec=r.dec,match_id="",match_ra=np.nan,match_dec=np.nan,otype="",rvz=np.nan,sep_arcsec=np.nan,n_returned=0))
        print(r.cluster_id,"NO MATCH",flush=True); continue
    sep=np.hypot((d.ra.values-r.ra)*np.cos(np.radians(r.dec)),d.dec.values-r.dec)*3600
    j=int(np.argmin(sep)); m=d.iloc[j]
    rv=m.get("rvz_redshift",np.nan)
    rows.append(dict(cluster_id=r.cluster_id,prog=r.prog,name=name,ra=r.ra,dec=r.dec,match_id=str(m.main_id),match_ra=float(m.ra),match_dec=float(m.dec),otype=str(m.otype),rvz=float(rv) if pd.notna(rv) else np.nan,sep_arcsec=float(sep[j]),n_returned=len(d)))
    print(r.cluster_id,m.main_id,"rvz",rv,"sep",round(float(sep[j]),1),flush=True)
out=pd.DataFrame(rows)
out.to_csv("work/muse_clusterLF/results/simbad_byname.csv",index=False)
print(out.to_string(),flush=True)
for prog in ["1049","1061","1062","1084"]:
    s=pd.read_parquet("work/muse_clusters/cat/sample2_"+prog+".parquet")
    print("PROG",prog,"cols",list(s.columns),"n",len(s),flush=True)
    h,edges=np.histogram(s.m158.values,bins=np.arange(17,27.01,0.5))
    print("MAGHIST",prog,list(zip([round(x,1) for x in edges[:-1]],h.tolist())),flush=True)
    print("C1finite",float(np.isfinite(s.C1.values).mean()),flush=True)
    mg=pd.read_parquet("work/muse_clusters/cat/merged_"+prog+".parquet",columns=["ra","dec","fl158"])
    print("MERGED",prog,len(mg),"flpos",int((mg.fl158>0).sum()),flush=True)
