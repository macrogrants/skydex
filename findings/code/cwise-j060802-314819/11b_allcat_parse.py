"""Tables with at least one data row in each VizieR all-catalogue cone answer. Usage: 11b_allcat_parse.py novdir"""
import sys, os, glob, json
out = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "allcat_J*.tsv"))):
    cur = None; n = {}; state = 0
    for l in open(f, encoding="utf-8", errors="replace"):
        l = l.rstrip("\n")
        if l.startswith("#Name:"): cur = l[6:].strip(); state = 0; continue
        if l.startswith("#") or cur is None: continue
        if not l.strip(): continue
        if set(l.strip()) <= set("-\t "): state = 2; continue      # dashed line under the header
        if state == 2 and "/" in cur and cur.count("/") >= 1: n[cur] = n.get(cur, 0) + 1
    name = os.path.basename(f)[7:-4]; out[name] = n
    print(name, "tables with rows:", len(n)); print("   ", ", ".join("%s(%d)" % kv for kv in sorted(n.items())))
json.dump(out, open(os.path.join(sys.argv[1], "allcat_matches.json"), "w"), indent=1)
