import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import warnings; warnings.filterwarnings("ignore")
import sys, csv, json, re, collections
sys.path.insert(0,"code")
from s3util import get
PROGS=["1049","1062","1084","1087","1054","1055"]
OUT="work/muse_darkcensus"; os.makedirs(OUT+"/headers",exist_ok=True)
def parse(key):
    b=key.strip().split("\t")[0].rsplit("/",1)[-1]
    parts=b.split("_")
    if len(parts)<5 or not parts[0].startswith("r") or not parts[2].startswith("wfi"):
        return None
    lvl=key.split("/")[3] if len(key.split("/"))>3 else "?"
    return dict(base=b,exp=parts[0]+"_"+parts[1],det=parts[2],token=parts[3],prod="_".join(parts[4:]),level=lvl)
counts=collections.Counter(); expmap=collections.defaultdict(set); bytesum=collections.Counter()
dark_exps=collections.defaultdict(set); dark_keys=collections.defaultdict(list)
imaging_first={}
allkeys=0
for line in open("data/index/keys.tsv"):
    f=line.rstrip("\n").split("\t")
    if len(f)<3: continue
    key=f[0]
    m=re.match(r"roman/public/(\d+)/",key)
    if not m or m.group(1) not in PROGS: continue
    allkeys+=1
    p=parse(key)
    if p is None:
        counts[(m.group(1),p["level"] if p else "?","UNPARSED")]+=1; continue
    prog=m.group(1)
    counts[(prog,p["level"],p["token"])]+=1
    expmap[(prog,p["level"],p["token"])].add(p["exp"])
    try: bytesum[(prog,p["level"],p["token"])]+=int(f[2])
    except Exception: pass
    if p["token"].lower()=="dark":
        dark_exps[prog].add(p["exp"]); dark_keys[prog].append((key,p))
    if p["token"].lower()!="dark" and p["level"]=="L2" and p["prod"].startswith("wcs"):
        imaging_first.setdefault(prog,[]).append((p["exp"],key))
rows=[]
for (prog,lvl,tok),n in sorted(counts.items()):
    rows.append(dict(prog=prog,level=lvl,token=tok,nkeys=n,nexposures=len(expmap[(prog,lvl,tok)]),bytes=bytesum[(prog,lvl,tok)]))
with open(OUT+"/audit_keys.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=["prog","level","token","nkeys","nexposures","bytes"]); w.writeheader(); w.writerows(rows)
lines=[]
lines.append(f"target-program keys parsed in keys.tsv: {allkeys}")
for r in rows: lines.append(str(r))
# existing per-exposure indexes cross-check (metadata only)
for prog in PROGS:
    fn=f"data/index/exposures_{prog}.csv"
    if os.path.exists(fn):
        try:
            import pandas as pd
            d=pd.read_csv(fn,dtype=str)
            cols=[c for c in d.columns if any(s in c.lower() for s in ("filt","optical","type","purpose","token"))]
            info={"file":fn,"nrows":len(d),"cols_considered":cols}
            for c in cols:
                info[c]=d[c].value_counts(dropna=False).head(20).to_dict()
            lines.append("EXPOSURES_INDEX "+json.dumps(info,default=str)[:3000])
        except Exception as e: lines.append(f"EXPOSURES_INDEX {prog} failed {type(e).__name__} {e}")
    else:
        lines.append(f"EXPOSURES_INDEX {prog} ABSENT (no data/index/exposures_{prog}.csv)")
# header helper
def flatten(d,prefix="",out=None):
    if out is None: out={}
    if isinstance(d,dict):
        for k,v in d.items(): flatten(v,prefix+"/"+str(k),out)
    else:
        out[prefix]=d
    return out
def header_for(key,tag):
    dest=OUT+"/headers/"+tag+"_"+os.path.basename(key)
    try:
        get(key,dest)
        import asdf
        with asdf.open(dest) as af:
            meta=af["roman"]["meta"]
            flat=flatten(meta)
        keep={}
        for path,val in flat.items():
            lp=path.lower()
            if any(s in lp for s in ("optical_element","exposure_time","start_time","end_time","program/title","program/program_id","exposure/type","type","purpose","dark","visit","target")):
                keep[path]=str(val)[:200]
        return keep,flat
    except Exception as e:
        return {"ERROR":f"{type(e).__name__} {e}"[:300]}, {}
hrows=[]
# dark candidates: header for det01 (or first) wcs per distinct dark exposure; if no wcs key, use any key of that exposure wfi01
seen=set()
for prog in PROGS:
    for exp in sorted(dark_exps.get(prog,[])):
        cands=[k for k,p in dark_keys[prog] if p["exp"]==exp]
        wcs=[k for k in cands if k.endswith("_wcs.asdf")]
        pick=sorted(wcs or cands)[0] if (wcs or cands) else None
        if not pick: continue
        if pick in seen: continue
        seen.add(pick)
        keep,flat=header_for(pick,f"dark_{prog}_{exp}")
        hrows.append(dict(kind="dark_candidate",prog=prog,exp=exp,key=pick,header=json.dumps(keep,default=str)))
        lines.append(f"HEADER dark prog={prog} exp={exp} key={pick} {keep}")
# positive controls: first imaging L2 wcs exposure per program
for prog in PROGS:
    lst=sorted(imaging_first.get(prog,[]))
    if not lst: lines.append(f"HEADER control prog={prog} NO imaging wcs exposure found in keys.tsv"); continue
    exp,key=lst[0]
    keep,flat=header_for(key,f"control_{prog}_{exp}")
    hrows.append(dict(kind="imaging_control",prog=prog,exp=exp,key=key,header=json.dumps(keep,default=str)))
    lines.append(f"HEADER control prog={prog} exp={exp} key={key} {keep}")
with open(OUT+"/audit_headers.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=["kind","prog","exp","key","header"]); w.writeheader(); w.writerows(hrows)
ndark={p:len(dark_exps.get(p,[])) for p in PROGS}
lines.append(f"DARK distinct exposures by filename token: {ndark}")
lines.append("BRANCH "+("DARK-EXISTS" if any(ndark.values()) else "DARK-ABSENT"))
open(OUT+"/audit.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines[-6:]),flush=True)
print("AUDIT DONE",flush=True)
