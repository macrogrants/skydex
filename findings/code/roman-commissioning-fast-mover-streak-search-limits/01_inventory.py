import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import csv, json, glob
W="work/muse_streaks"; os.makedirs(W,exist_ok=True)
def load(p): return list(csv.DictReader(open(f"data/index/exposures_{p}.csv")))
inv={}
r1020=[r for r in load("1020") if r["quality"]=="OK"]
files=sorted(glob.glob("work/movers/cat/1020/*.parquet"))
keys1020=set()
for r in r1020: keys1020.add(f"{r["exp"]}_{r["filt"]}".lower())
have=set()
for f in files:
    b=os.path.basename(f)[:-8]; have.add(b.lower())
inv["1020"]={"n_ok":len(r1020),"cat_files_cached":len(files),"missing":[k for k in sorted(keys1020) if k not in have],
 "dates":sorted(set(r["start"][:10] for r in r1020)),"filters":sorted(set(r["filt"] for r in r1020)),
 "exptimes":sorted(set(r["exptime"] for r in r1020))}
with open(f"{W}/exposures_1020_all.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(r1020[0])); w.writeheader(); w.writerows(r1020)
r1084=load("1084")
sub=[r for r in r1084 if r["quality"]=="OK" and r["filt"]!="PRISM" and (r["start"][:10]=="2026-10-01" or (r["start"][:10]=="2026-12-01" and r["filt"]=="F158"))]
inv["1084"]={"n_ok_total":len([r for r in r1084 if r["quality"]=="OK"]),"n_subset":len(sub),
 "subset_dates_filters":{d:sorted(set(r["filt"] for r in sub if r["start"][:10]==d)) for d in sorted(set(r["start"][:10] for r in sub))},
 "exptimes_subset":sorted(set(r["exptime"] for r in sub)),
 "all_dates_filters":{d:sorted(set(r["filt"] for r in r1084 if r["start"][:10]==d)) for d in sorted(set(r["start"][:10] for r in r1084))}}
with open(f"{W}/exposures_1084_subset.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(r1084[0])); w.writeheader(); w.writerows(sub)
json.dump(inv,open(f"{W}/inventory.json","w"),indent=1)
print(json.dumps(inv,indent=1))
