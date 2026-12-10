"""Build the per-target archive-holdings table from ../out (status OK/FAIL kept separate from row counts)."""
import json, glob, os, csv
X="../out/xmatch"
rows=[]
for f in sorted(glob.glob(X+"/*.json")):
    svc=os.path.basename(f)[:-5]; d=json.load(open(f))
    for name,v in d.items():
        if isinstance(v,dict) and 'status' in v: v={'any':v}
        for k,x in v.items():
            n=len(x["rows"]); 
            if svc=="sdss_valis": n=sum(1 for r in x["rows"] if r.get("has_been_observed"))
            rows.append(dict(target=name,service=svc,table=k,status="OK" if x["status"]=="OK" else "FAIL",n=n,detail="" if x["status"]=="OK" else x["status"][:120],when=x.get("when","")))
L="../out/lamost/summary.json"
if os.path.exists(L):
    for x in json.load(open(L)):
        if x["radius"]==3.0: rows.append(dict(target=x["target"],service="lamost_"+x["release"].replace("/","_"),table=x["res"],status="OK" if x["status"]=="OK" else "FAIL",n=x["n"],detail="" if x["status"]=="OK" else x["status"][:120],when=""))
w=csv.DictWriter(open("../out/archive_holdings.csv","w",newline=""),fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
targets=[]; [targets.append(r["target"]) for r in rows if r["target"] not in targets]
keys=[]; [keys.append((r["service"],r["table"])) for r in rows if (r["service"],r["table"]) not in keys]
idx={(r["target"],r["service"],r["table"]):r for r in rows}
print("%-42s"%"service.table"+"".join("%-11s"%t[:10] for t in targets))
for s,t in keys:
    line="%-42s"%(s+"."+t)[:42]
    for tg in targets:
        r=idx.get((tg,s,t)); line+="%-11s"%("-" if r is None else (str(r["n"]) if r["status"]=="OK" else "FAIL"))
    print(line)
