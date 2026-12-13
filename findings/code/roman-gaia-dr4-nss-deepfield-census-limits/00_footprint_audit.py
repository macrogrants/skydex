import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pandas as pd, numpy as np, json
out={}
files={"1049":"work/pm/cosmos/roman_master.parquet","1062":"work/pm/edfs1062/roman_master.parquet","1084":"work/ucd/p1084_p00/master.parquet"}
for prog,path in files.items():
    df=pd.read_parquet(path)
    cols=list(df.columns)
    rac=[c for c in cols if c.lower() in ("ra","ra_psf","ra_mean") or c.lower().startswith("ra")]
    decc=[c for c in cols if c.lower() in ("dec","dec_psf","dec_mean") or c.lower().startswith("dec")]
    info={"n":len(df),"columns":cols,"ra_candidates":rac,"dec_candidates":decc}
    if rac and decc:
        ra=df[rac[0]].dropna(); dec=df[decc[0]].dropna()
        info["ra_min"],info["ra_max"],info["dec_min"],info["dec_max"]=map(float,[ra.min(),ra.max(),dec.min(),dec.max()])
        info["ra_median"],info["dec_median"]=float(ra.median()),float(dec.median())
        # 0.1/99.9 percentiles to see outliers
        info["ra_p01"],info["ra_p999"],info["dec_p01"],info["dec_p999"]=map(float,[ra.quantile(0.001),ra.quantile(0.999),dec.quantile(0.001),dec.quantile(0.999)])
    out[prog]=info
    print(prog, json.dumps(info)[:1200], flush=True)
with open("work/muse_gaia4nss/footprint_audit.json","w") as f: json.dump(out,f,indent=1)
print("DONE")
