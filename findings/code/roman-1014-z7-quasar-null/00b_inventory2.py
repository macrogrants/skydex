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
first = {}
with open("data/index/keys.tsv") as f:
    for l in f:
        if "_wcs.asdf" not in l: continue
        key = l.strip().split("\t")[0]
        prog = key.split("/")[2]
        if prog not in first: first[prog] = key

def meta_of(t):
    roman = t["roman"]
    meta = roman.get("meta", {})
    def g(*path):
        o = meta
        for p in path:
            if o is None: return None
            o = o.get(p) if isinstance(o, dict) else None
        return o
    out = {"program": g("program"), "instrument": g("instrument"), "visit": g("visit"),
           "observation": g("observation"), "experiment": g("experiment"),
           "pointing": g("pointing"), "exposure": g("exposure"), "coordinates": g("coordinates"),
           "visit_timing": g("visit", "timing"), "wcsinfo": g("wcsinfo"),
           "file_date": g("file_date"), "product_type": g("product_type"),
           "origin": g("origin"), "model_type": g("model_type")}
    try: out["ephemeris_time"] = meta["ephemeris"]["time"]
    except Exception: pass
    try: out["wcsinfo"] = str(meta["wcsinfo"])[:400]
    except Exception: pass
    # aggregate structural keys
    subs = meta.get("exposure") or {}
    out["exposure_keys"] = list(subs.keys()) if isinstance(subs, dict) else str(subs)[:200]
    return out

out = {}
for prog, key in first.items():
    f = WD + "/" + key.split("/")[-1]
    if not os.path.exists(f):
        r = S.get(B + key, timeout=120); r.raise_for_status(); open(f, "wb").write(r.content)
    t = asdf.open(f)
    out[prog] = meta_of(t)

json.dump(out, open(WD + "/inventory2.json", "w"), indent=1, default=str)
for p, d in out.items():
    print("=" * 20, p, "::", d.get("program"), "::", d.get("instrument"), "::", str(d.get("pointing"))[:150])
    print("  visit:", str(d.get("visit"))[:200])
    print("  exposure:", str(d.get("exposure"))[:200])
    print("  coordinates:", str(d.get("coordinates"))[:200])
