import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, requests, io, sys

RA0, DEC0 = 52.7352, -52.4706   # FA3128-1 strand centroid (arcs features.csv)
CELL="054m53x63y40"
VISITS={  # from keys.tsv grep for this cell (frozen in RULES.md)
 "f213":"r01061_p_v01001001003001_054m53x63y40_f213_cat.parquet",
 "f062":"r01061_p_v01001001004001_054m53x63y40_f062_cat.parquet",
 "f106":"r01061_p_v01001001005001_054m53x63y40_f106_cat.parquet",
 "f158":"r01061_p_v01001001006001_054m53x63y40_f158_cat.parquet",
 "f146":"r01061_p_v01001001007001_054m53x63y40_f146_cat.parquet",
}
BASE="https://stpubdata.s3.amazonaws.com/roman/public/1061/L4/"
s=requests.Session(); s.headers["User-Agent"]="python-requests"
os.makedirs("work/muse_bcglens/results",exist_ok=True)
os.makedirs("work/muse_bcglens/tmp",exist_ok=True)

def sep_as(ra,dec):
    return np.hypot((ra-RA0)*np.cos(np.radians(DEC0)), dec-DEC0)*3600.0

allrows=[]
for filt,fn in VISITS.items():
    path=f"work/muse_bcglens/tmp/{fn}"
    r=s.get(BASE+fn,timeout=300); r.raise_for_status()
    open(path,"wb").write(r.content)
    print(filt,"downloaded",len(r.content),flush=True)
    df=pd.read_parquet(path)
    print(filt,"schema cols:",list(df.columns),"nrows",len(df),flush=True)
    # metadata exposure time if present
    try:
        import pyarrow.parquet as pq
        md=pq.read_metadata(path).metadata
        print(filt,"parquet kv meta:",{k.decode():v.decode()[:200] for k,v in (md or {}).items()},flush=True)
    except Exception as e:
        print(filt,"meta fail",e,flush=True)
    ra=df["ra"].values if "ra" in df else df["ra_psf"].values
    dec=df["dec"].values if "dec" in df else df["dec_psf"].values
    d=sep_as(ra,dec)
    keep=df[d<150].copy()
    keep["_filter"]=filt; keep["_sep_from_strandcentroid"]=d[d<150]
    allrows.append(keep)
    os.remove(path)
    print(filt,"rows<150as:",len(keep),flush=True)

big=pd.concat(allrows,ignore_index=True)
big.to_csv("work/muse_bcglens/results/l4_rows_within150as.csv",index=False)
print("saved l4 rows, total",len(big),flush=True)

# sample2 (read-only L4-derived merged catalogue, provenance: muse_clusters)
s2=pd.read_parquet("work/muse_clusters/cat/sample2_1061.parquet")
print("sample2 cols:",list(s2.columns),flush=True)
d2=sep_as(s2.ra.values,s2.dec.values)
near=s2[d2<150].copy(); near["_sep"]=d2[d2<150]
near=near.sort_values("_sep")
near.to_csv("work/muse_bcglens/results/sample2_within150as.csv",index=False)
print("sample2 rows<150as:",len(near),flush=True)
pd.set_option("display.width",250); pd.set_option("display.max_columns",60)
print(near.head(30).to_string(),flush=True)
print("DONE")
