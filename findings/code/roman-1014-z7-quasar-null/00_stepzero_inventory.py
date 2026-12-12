import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, re, sys, warnings
warnings.simplefilter("ignore")
import requests
import asdf
B = "https://stpubdata.s3.amazonaws.com/"
S = requests.Session(); S.headers["User-Agent"] = "astro-catalog-client/1.0"
WD = "./step0"
os.makedirs(WD, exist_ok=True)

programs = ["1012","1013","1014","1015","1016","1017","1019","1028","1033","1034","1042","1047","1048","1061","1084","1088","1089"]
# grab one representative product (wcs) for each program
first = {}
with open("data/index/keys.tsv") as f:
    for l in f:
        if "_wcs.asdf" not in l: continue
        key = l.strip().split("\t")[0]
        prog = key.split("/")[2]
        if prog in programs and prog not in first: first[prog] = key

out = {}
for prog in programs:
    key = first[prog]
    r = S.get(B + key, timeout=120); r.raise_for_status()
    fname = WD + "/" + key.split("/")[-1]
    open(fname, "wb").write(r.content)
    t = asdf.open(fname)
    roman = t["roman"]
    meta = roman.get("meta", {})
    # collect timing/pointing info
    info = {"program": prog, "key": key, "keys_in_roman": list(roman.keys())}
    info["start_time"] = meta.get("start_time")
    info["exptime"] = meta.get("effective_exposure_time")
    info["optical_element"] = meta.get("optical_element")
    info["engineering_quality"] = meta.get("engineering_quality")
    info["disperser_element"] = meta.get("disperser_element")
    info["roll_ref"] = meta.get("roll_ref")
    # wcs info
    try:
        w = roman.get("wcs_l2") or roman["meta"]["wcs"]
        info["wcs_keys"] = list(w.keys())
        info["s_region"] = str(w.get("s_region"))
    except Exception as e:
        info["wcs_err"] = repr(e)[:200]
    # ephemeris / pointing
    try:
        ep = meta.get("ephemeris")
        if ep: info["ephemeris_keys"] = list(ep.keys())
    except Exception: pass
    # meta keys value sample
    info["meta_keys"] = list(meta.keys())
    out[prog] = info

json.dump(out, open(WD + "/inventory.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str)[:8000])
