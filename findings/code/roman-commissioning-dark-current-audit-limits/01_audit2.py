import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import warnings; warnings.filterwarnings("ignore")
import sys, csv, json, re, collections
sys.path.insert(0,"code")
from s3util import get
PROGS=["1049","1062","1084","1087","1054","1055"]
OUT="work/muse_darkcensus"
lines=[]; rows=[]
dark_sub=collections.Counter(); dark_exp=collections.defaultdict(set); allkey=collections.Counter()
unparsed=collections.Counter()
for line in open("data/index/keys.tsv"):
    key=line.split("\t")[0]
    m=re.match(r"roman/public/(\d+)/([^/]+)/(.+)$",key)
    if not m: continue
    prog,lvl,b=m.group(1),m.group(2),m.group(3)
    if prog in PROGS:
        allkey[prog]+=1
        if "dark" in key.lower():
            dark_sub[prog]+=1
            parts=b.split("_")
            if len(parts)>=2: dark_exp[prog].add(parts[0]+"_"+parts[1])
        parts=b.split("_")
        ok=len(parts)>=5 and parts[0].startswith("r") and parts[2].startswith("wfi")
        if not ok:
            sig=re.sub(r"\d+","N",b)
            unparsed[(prog,lvl,sig)]+=1
    if "dark" in key.lower():
        mm=re.match(r"roman/public/(\d+)/",key)
        if mm and mm.group(1) not in PROGS:
            parts=b.split("_")
            if len(parts)>=2: dark_exp[mm.group(1)].add(parts[0]+"_"+parts[1])
for p in PROGS:
    rows.append(dict(prog=p,total_keys=allkey[p],dark_substring_keys=dark_sub[p],dark_distinct_exposures=len(dark_exp[p])))
    lines.append(f"TARGET prog={p} total_keys={allkey[p]} dark_substring_keys={dark_sub[p]} dark_distinct_exposures={len(dark_exp[p])}")
lines.append("POSITIVE-CONTROL dark programs (substring dark, whole release): "+json.dumps({p:len(v) for p,v in sorted(dark_exp.items()) if v}))
# unparsed summary: levels only
up=collections.Counter()
for (prog,lvl,sig),n in unparsed.items(): up[(lvl,sig.rsplit("_",1)[-1])]+=n
for k,v in sorted(up.items()): lines.append(f"UNPARSED-BY-PRODUCT level={k[0]} prod={k[1]} n={v} (sky-tile names, filter token embedded, no detector token)")
# visit index census
import pandas as pd
d=pd.read_csv("work/transients/followup/third/roman_visit_index.csv",dtype=str)
s=d[d.prog.isin(PROGS)]
for c in ("filt","exposure_type"):
    lines.append(f"VISIT_INDEX {c}: "+json.dumps({str(k):int(v) for k,v in s.groupby(['prog',c]).size().items()}))
lines.append("VISIT_INDEX note: header-derived index (first/last exposure header per visit per code/transients/41_roman_visit_index.py); target rows=%d; no dark filt, no DARK exposure_type" % len(s))
# positive-control dark header (1025, wfi01 dark wcs, headers only)
key="roman/public/1025/L2/r0102501001001003001_0004_wfi01_dark_wcs.asdf"
dest=OUT+"/headers/poscontrol_1025_dark_wcs.asdf"
try:
    get(key,dest)
    import asdf
    with asdf.open(dest) as af: meta=af["roman"]["meta"]
    def g(path):
        cur=meta
        for x in path: cur=cur[x]
        return cur
    info={}
    for path in (["exposure","type"],["exposure","effective_exposure_time"],["exposure","start_time"],["exposure","end_time"],["instrument","optical_element"],["program","program_id"],["program","title"],["observation","visit_id"],["visit","nexposures"]):
        try: info["/".join(path)]=str(g(path))
        except Exception as e: info["/".join(path)]="ABSENT"
    lines.append("HEADER poscontrol dark 1025: "+json.dumps(info))
except Exception as e:
    lines.append(f"HEADER poscontrol dark 1025 FAILED {type(e).__name__} {e}")
with open(OUT+"/audit2_counts.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=["prog","total_keys","dark_substring_keys","dark_distinct_exposures"]); w.writeheader(); w.writerows(rows)
open(OUT+"/audit2.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines),flush=True)
print("AUDIT2 DONE",flush=True)
