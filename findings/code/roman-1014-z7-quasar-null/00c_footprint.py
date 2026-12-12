import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, re, requests
from concurrent.futures import ThreadPoolExecutor
B = "https://stpubdata.s3.amazonaws.com/"
S = requests.Session(); S.headers["User-Agent"] = "astro-catalog-client/1.0"
keys = []
with open("data/index/keys.tsv") as f:
    for l in f:
        if not l.startswith("roman/public/1014/L3/"): continue
        if "_asn.json" not in l: continue
        keys.append(l.strip().split("\t")[0])
print(len(keys), "L3 asn.json files")
def fetch(k):
    try:
        r = S.get(B + k, timeout=60); r.raise_for_status(); return k, r.json()
    except Exception as e:
        return k, None
rows = []
with ThreadPoolExecutor(10) as ex:
    for k, j in ex.map(fetch, keys):
        if not j: continue
        sc = j.get("skycell_wcs_info", {})
        rows.append(dict(cell=j.get("skycell_wcs_info", {}).get("name"), ra=sc.get("ra_center"), dec=sc.get("dec_center"),
                         nx=sc.get("nx"), ny=sc.get("ny"), filt=k.split("_")[-1].replace(".json","")))
rows = [r for r in rows if r["ra"] is not None]
print("parsed:", len(rows))
ra = [r["ra"] for r in rows]; dec = [r["dec"] for r in rows]
print("RA range", round(min(ra),3), round(max(ra),3), "Dec range", round(min(dec),3), round(max(dec),3))
print("min dec span (deg):", round(max(dec)-min(dec),3), "max RA span (deg):", round(max(ra)-min(ra),3))
import pandas as pd
pd.DataFrame(rows).to_csv("./footprint_1014.csv", index=False)
# patches without ra
