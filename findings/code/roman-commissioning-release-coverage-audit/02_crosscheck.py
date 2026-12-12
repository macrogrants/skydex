#!/usr/bin/env python3
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import csv, glob, json
from collections import defaultdict

per={r["program"]:r for r in csv.DictReader(open("work/muse_coverage/per_program.csv"))}
# CT1 visit index
ct=defaultdict(lambda: dict(visits=set(), starts=[], rows=0, exps=set()))
with open("work/transients/followup/CT1_third_roman_visits.csv") as fh:
    for r in csv.DictReader(fh):
        d=ct[r["prog"]]; d["visits"].add(r["visit"]); d["exps"].add(r["exp"]); d["rows"]+=1
        if r.get("start"): d["starts"].append(r["start"])
# exposures csvs
expinfo={}
for fn in sorted(glob.glob("data/index/exposures_*.csv")):
    prog=fn.split("_")[-1].replace(".csv","")
    rows=list(csv.DictReader(open(fn)))
    expinfo[prog]=dict(rows=len(rows), distinct_exp=len({r["exp"] for r in rows}),
        start_min=min(r["start"] for r in rows) if rows else "", start_max=max(r["start"] for r in rows) if rows else "",
        filters=",".join(sorted({r["filt"].upper() for r in rows})))
out=[]
for prog in sorted(per, key=lambda x:int(x)):
    r=per[prog]; c=ct.get(prog); e=expinfo.get(prog)
    out.append(dict(program=prog,
        L2_exposures_keys=int(r["L2_exposures"]), L2_visits_keys=int(r["L2_visits_keys"]),
        CT1_rows=c["rows"] if c else 0, CT1_distinct_visits=len(c["visits"]) if c else 0, CT1_distinct_exps=len(c["exps"]) if c else 0,
        CT1_start_min=min(c["starts"]) if c and c["starts"] else "", CT1_start_max=max(c["starts"]) if c and c["starts"] else "",
        EXPCSV_rows=e["rows"] if e else "", EXPCSV_distinct_exp=e["distinct_exp"] if e else "",
        EXPCSV_start_min=e["start_min"] if e else "", EXPCSV_start_max=e["start_max"] if e else "",
        EXPCSV_filters=e["filters"] if e else "",
        L2_filters=r["L2_filters"],
        visit_diff_keys_minus_CT1=int(r["L2_visits_keys"])-(len(c["visits"]) if c else 0),
        exp_diff_keys_minus_EXPCSV=(int(r["L2_exposures"])-e["distinct_exp"]) if e else "",
    ))
with open("work/muse_coverage/crosscheck.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
with open("work/muse_coverage/crosscheck_summary.json","w") as fh: json.dump(dict(expinfo=expinfo, ct_programs=sorted(ct)),fh,indent=1)
for r in out:
    print(r["program"], "keysExp",r["L2_exposures_keys"],"keysVis",r["L2_visits_keys"],"CT1vis",r["CT1_distinct_visits"],"CT1range",r["CT1_start_min"][:10],r["CT1_start_max"][:10],"EXPCSV",r["EXPCSV_rows"],r["EXPCSV_start_min"][:10],r["EXPCSV_start_max"][:10],"vdiff",r["visit_diff_keys_minus_CT1"],"ediff",r["exp_diff_keys_minus_EXPCSV"])
