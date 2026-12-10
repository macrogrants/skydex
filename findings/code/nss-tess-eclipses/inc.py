"""Incremental helper: inc.py todo <all.csv> <done.csv> <todo.csv>  -> rows of all.csv whose tic is not in done.csv
                       inc.py merge <done.csv> <new.csv>             -> append new rows to done.csv (union of columns)"""
import csv, sys, os
mode = sys.argv[1]
if mode == "todo":
    done = {r["tic"] for r in csv.DictReader(open(sys.argv[3]))} if os.path.exists(sys.argv[3]) else set()
    rows = [r for r in csv.DictReader(open(sys.argv[2])) if r["tic"] not in done]
    if rows:
        w = csv.DictWriter(open(sys.argv[4], "w"), fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    elif os.path.exists(sys.argv[4]): os.remove(sys.argv[4])
    print("todo", len(rows))
else:
    old = list(csv.DictReader(open(sys.argv[2]))) if os.path.exists(sys.argv[2]) else []
    new = list(csv.DictReader(open(sys.argv[3]))) if os.path.exists(sys.argv[3]) else []
    keys = []
    for r in old + new:
        for k in r:
            if k not in keys: keys.append(k)
    seen = set(); rows = []
    for r in new + old:
        if r["tic"] in seen: continue
        seen.add(r["tic"]); rows.append(r)
    w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=keys); w.writeheader(); w.writerows(rows)
    print("merged", len(rows))
