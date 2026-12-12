import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, os, re, pandas as pd, requests
import pyarrow as pa, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
B = "https://stpubdata.s3.amazonaws.com/"
OUT = "./imaging_cat"
os.makedirs(OUT, exist_ok=True)
keys = [l.strip().split("\t")[0] for l in open("data/index/keys.tsv") if l.startswith("roman/public/1014/L4/r0101401001001001001_0001_") and "_cat.parquet" in l]
print(len(keys), "per-detector imaging cat parquets")
S = requests.Session(); S.headers["User-Agent"] = "astro-catalog-client/1.0"
def fetch(k):
    if os.path.exists(OUT + "/" + k.split("/")[-1]): return k, True
    r = S.get(B + k, timeout=300); r.raise_for_status(); open(OUT + "/" + k.split("/")[-1], "wb").write(r.content); return k, True
with ThreadPoolExecutor(8) as ex:
    for k, ok in ex.map(fetch, keys): print(k.split("/")[-1], "OK")
