"""Sky-cell inventory of a program's L3 visit coadds: geometry and number of member exposures per (cell, visit, filter).
usage: 01_cells.py <prog> [<prog> ...]   -> work/lens/cells_<prog>.csv
Only small _asn.json files are fetched (I/O threads only)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re, json, subprocess, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
B = "https://stpubdata.s3.amazonaws.com/"
S = requests.Session(); S.headers["User-Agent"] = "python-requests"
pat = re.compile(r"L3/r(\d{5})_p_v(\d+)_(\d{3}[mp]\d{2}x\d+y\d+)_(f\d{3})_asn.json")


def get(k):
    for t in range(5):
        try:
            return S.get(B + k, timeout=60).json()
        except Exception:
            if t == 4:
                return None


for prog in sys.argv[1:]:
    out = "work/lens/cells_%s.csv" % prog
    if os.path.exists(out):
        continue
    lines = subprocess.run("grep -P '^roman/public/%s/L3/.*_asn.json' data/index/keys.tsv" % prog, shell=True, capture_output=True, text=True).stdout.splitlines()
    sizes = {}
    for l in subprocess.run("grep -P '^roman/public/%s/L3/.*_coadd.asdf' data/index/keys.tsv" % prog, shell=True, capture_output=True, text=True).stdout.splitlines():
        k, _, s = l.split("\t"); sizes[k] = int(s)
    keys = [l.split("\t")[0] for l in lines]
    with ThreadPoolExecutor(8) as ex:
        J = list(ex.map(get, keys))
    rows = []
    for k, j in zip(keys, J):
        m = pat.search(k)
        if not m or j is None:
            continue
        w = j["skycell_wcs_info"]
        mem = [x["expname"] for x in j["products"][0]["members"]]
        ck = k.replace("_asn.json", "_coadd.asdf")
        rows.append(dict(prog=prog, visit=m.group(2), cell=m.group(3), filt=m.group(4), nmem=len(mem), key=ck, size=sizes.get(ck, 0),
                         ra_center=w["ra_center"], dec_center=w["dec_center"], ra_proj=w["ra_projection_center"], dec_proj=w["dec_projection_center"],
                         x0=w["x0_projection"], y0=w["y0_projection"], nx=w["nx"], ny=w["ny"], orientat=w["orientat"], vparity=w.get("vparity"),
                         pixel_scale=w["pixel_scale"], members=";".join(x.replace("_cal.asdf", "") for x in mem)))
    d = pd.DataFrame(rows); d.to_csv(out, index=False)
    print(prog, len(d), "coadds;", d.cell.nunique(), "cells; filters", sorted(d.filt.unique()), "; visits", d.visit.nunique())
    print(d.groupby("filt").agg(n=("cell", "size"), cells=("cell", "nunique"), nmem_med=("nmem", "median"), nmem_max=("nmem", "max")))
