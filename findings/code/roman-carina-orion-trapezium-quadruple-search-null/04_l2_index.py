"""Index of every calibrated (L2) detector-exposure of a Roman program (default 1059, the data behind the release image):
downloads the 51 KB `_wcs.asdf` companion of each `_cal.asdf` and records filter, detector, times and the sky
polygon (wcsinfo.s_region).  Used to find which calibrated images contain a given star.

Inputs : data/index/keys.tsv (bucket listing made by the project), public bucket stpubdata/roman/public/1059/L2/
Outputs: work/trapezium/images/l2wcs/*.asdf (134 MB for 1059), work/trapezium/l2_index_<program>.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/04_l2_index.py [program=1059] [visit-prefix]
"""
import os, sys, csv, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import requests, asdf
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
B = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "astro-research-script/1.0"}
D = os.path.join(W, "images/l2wcs"); os.makedirs(D, exist_ok=True)
PROG = sys.argv[1] if len(sys.argv) > 1 else "1059"
PREFIX = sys.argv[2] if len(sys.argv) > 2 else ""
keys = []
for line in open(os.path.join(ROOT, "data/index/keys.tsv")):
    k = line.split("\t")[0]
    if k.startswith("roman/public/%s/L2/" % PROG) and k.endswith("_wcs.asdf") and os.path.basename(k).startswith(PREFIX):
        keys.append(k)
print(len(keys), "wcs files")


def one(k):
    dest = os.path.join(D, os.path.basename(k))
    if not (os.path.exists(dest) and os.path.getsize(dest) > 1000):
        for a in range(5):
            try:
                r = requests.get(B + k, headers=UA, timeout=120); r.raise_for_status()
                open(dest + ".part", "wb").write(r.content); os.replace(dest + ".part", dest); break
            except Exception:
                if a == 4: raise
    with asdf.open(dest) as af:
        m = af["roman"]["meta"]
        return dict(file=os.path.basename(k).replace("_wcs.asdf", ""), key_cal=k.replace("_wcs.asdf", "_cal.asdf"),
                    filt=str(m["instrument"]["optical_element"]).lower(), det=str(m["instrument"]["detector"]).lower(),
                    start=str(m["exposure"]["start_time"]), end=str(m["exposure"]["end_time"]),
                    exptime=float(m["exposure"]["effective_exposure_time"]), ma_table=str(m["exposure"]["ma_table_name"]),
                    quality=str(m["exposure"]["engineering_quality"]),
                    ra_ref=float(m["wcsinfo"]["ra_ref"]), dec_ref=float(m["wcsinfo"]["dec_ref"]), roll_ref=float(m["wcsinfo"]["roll_ref"]),
                    s_region=str(m["wcsinfo"]["s_region"]))


with ThreadPoolExecutor(6) as ex:
    rows = list(ex.map(one, keys))
rows.sort(key=lambda r: (r["start"], r["det"]))
with open(os.path.join(W, "l2_index_%s.csv" % PROG), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), "rows;", collections.Counter(r["filt"] for r in rows), collections.Counter(r["quality"] for r in rows))
print("time range", rows[0]["start"], rows[-1]["end"])
