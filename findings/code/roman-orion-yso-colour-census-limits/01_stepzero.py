import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, glob, urllib.parse, urllib.request, time
OUT="./work/muse_orionyso"
res={}
# 1083 exposures from orionvars read-only index (2160 det-exposures)
ix=pd.read_csv("./work/muse_orionvars/orion_exposures_index.csv")
res["n1083_detexp"]=int(len(ix))
res["per_filter_detexp"]={str(k):int(v) for k,v in ix.groupby("filt").size().items()}
res["per_filter_subexp"]={str(k):int(v) for k,v in ix.groupby(["filt","subexp"]).size().items()}
res["unique_exposures_per_filter"]={}
for f,g in ix.groupby("filt"):
    res["unique_exposures_per_filter"][str(f)]=int(g.file.str.replace(r"_wfi\d+.*","",regex=True).nunique())
res["time_range"]=[str(ix["exposure.start_time"].min()),str(ix["exposure.start_time"].max())]
res["ra_ref_range"]=[float(ix["wcsinfo.ra_ref"].min()),float(ix["wcsinfo.ra_ref"].max())]
res["dec_ref_range"]=[float(ix["wcsinfo.dec_ref"].min()),float(ix["wcsinfo.dec_ref"].max())]
# 1028 files in orionvars l4_1028 (read-only listing)
f1028=sorted(glob.glob("./work/muse_orionvars/l4_1028/*.parquet"))
res["n1028_l4_files"]=int(len(f1028))
res["n1028_exposures"]=int(len(set(x.split("_wfi")[0] for x in f1028)))
# master availability aggregates ONLY (no fluxes/colours): columns cid,ra,dec,n_*,cov_*
cols=["cid","ra","dec"]+[f"n_{f}" for f in ["f062","f106","f146","f158","f213"]]+[f"cov_{f}" for f in ["f062","f106","f146","f158","f213"]]
m=pd.read_parquet("./work/irvar/master/orion_master.parquet",columns=cols)
res["master_rows"]=int(len(m))
for f in ["f062","f106","f146","f158","f213"]:
    res[f"n_{f}_ge1"]=int((m[f"n_{f}"]>=1).sum()); res[f"n_{f}_ge3"]=int((m[f"n_{f}"]>=3).sum()); res[f"cov_{f}_ge1"]=int((m[f"cov_{f}"]>=1).sum())
all5=np.ones(len(m),bool); all5b=np.ones(len(m),bool)
for f in ["f062","f106","f146","f158","f213"]:
    all5 &= (m[f"n_{f}"]>=1).values; all5b &= (m[f"n_{f}"]>=3).values
res["all5_n_ge1"]=int(all5.sum()); res["all5_n_ge3"]=int(all5b.sum())
res["ra_range"]=[float(m.ra.min()),float(m.ra.max())]; res["dec_range"]=[float(m.dec.min()),float(m.dec.max())]
del m
# SIMBAD TAP path test on two known controls (path confirmation only, no Roman colours)
def tap(q):
    import requests
    r=requests.post("https://simbad.harvard.edu/simbad/sim-tap/sync",data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers={"User-Agent":"astro-research-script/1.0"},timeout=120)
    if r.status_code!=200: raise IOError(f"HTTP {r.status_code} {r.text[:200]}")
    return r.text
    time.sleep(0.2)
tests={}
for nm in ["2MASS J05345802-0537587","V2455 Ori"]:
    try:
        q=f"SELECT main_id, otype, ra, dec FROM basic WHERE main_id=\x27{nm}\x27"
        out=tap(q); tests[nm]=out.strip().splitlines()[:3]
    except Exception as e: tests[nm]=[f"ERROR {e}"]
res["simbad_name_tests"]=tests
# otype codes present in a tiny 0.05deg cone at ONC (defines codes, not the control sample)
try:
    q="SELECT otype, COUNT(*) AS n FROM basic WHERE CONTAINS(POINT(\x27ICRS\x27,ra,dec),CIRCLE(\x27ICRS\x27,83.81875,-5.387224,0.05))=1 GROUP BY otype ORDER BY n DESC"
    res["simbad_onc_tiny_cone_otypes"]=tap(q).strip().splitlines()[:40]
except Exception as e: res["simbad_onc_tiny_cone_otypes"]=[f"ERROR {e}"]
json.dump(res,open(os.path.join(OUT,"stepzero.json"),"w"),indent=1)
print(json.dumps(res,indent=1)[:6000]); print("DONE")
