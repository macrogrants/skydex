#!/usr/bin/env python3
"""Merge the prior-report lookups run from two hosts into one table.  A lookup counts as CHECKED for a candidate only
if, on the same host and in the same run, its positive control returned a match and the candidate query completed.
Otherwise it is NOT CHECKED (failed or unvalidated), which is not the same as 'no match'.
Usage: 17_novelty_log.py <out.md> <out.json> <hostA.json> [<hostB.json>]"""
import sys, json
out_md, out_json, files = sys.argv[1], sys.argv[2], sys.argv[3:]
runs = [(f.split("_")[-1].replace(".json", ""), json.load(open(f))) for f in files]
paths = []
for _, j in runs:
    for c in j["controls"]:
        p = c.split(":")[0]
        if p not in paths: paths.append(p)
cands = []
for _, j in runs:
    for c in j["candidates"]:
        if c not in cands: cands.append(c)
def short(v):
    s = json.dumps(v, default=str)
    return s if len(s) < 260 else s[:257] + "..."
res = {c: {} for c in cands}; L = ["# Prior-report check, 2026-12-09", "",
     "Every lookup was run with a positive control in the same run. `CHECKED n` = control matched and the query completed, with n matches; `NOT CHECKED` = the control or the query failed on every host (this is not a non-match).", ""]
L += ["## Controls", "", "| Lookup | " + " | ".join(h for h, _ in runs) + " |", "|---|" + "---|" * len(runs)]
ctrl_ok = {}
for p in paths:
    row = []
    for h, j in runs:
        k = [c for c in j["controls"] if c.split(":")[0] == p]
        if not k: row.append("not run"); continue
        st = j["controls"][k[0]]; ok = st[0] == "ok" and (st[1] or 0) >= 1; ctrl_ok[(p, h)] = ok
        row.append((f"pass ({st[1]} match)" if ok else f"FAIL ({st[0]} {st[1]})") + f" [{k[0].split(':',1)[1].strip()}]")
    L.append(f"| {p} | " + " | ".join(row) + " |")
for c in cands:
    L += ["", f"## Gaia DR3 {c[1:]}", "", "| Lookup | Status | Matches |", "|---|---|---|"]
    for p in paths:
        best = None
        for h, j in runs:
            cc = j["candidates"].get(c, {}); k = [q for q in cc if q.startswith(p)]
            if not k: continue
            st = cc[k[0]]
            if st[0] == "ok" and ctrl_ok.get((p, h)): best = (k[0], h, st); break
            if best is None: best = (k[0], h, None if st[0] != "ok" or not ctrl_ok.get((p, h)) else st, st)
        if best is None: L.append(f"| {p} | NOT CHECKED (not run) | |"); res[c][p] = dict(status="not checked"); continue
        if best[2] is None:
            why = "query failed" if best[3][0] != "ok" else "control failed"
            L.append(f"| {best[0]} | NOT CHECKED ({why}, {best[1]}) | {short(best[3][2])[:120]} |"); res[c][p] = dict(status="not checked", why=why)
        else:
            st = best[2]; L.append(f"| {best[0]} | CHECKED {st[1]} ({best[1]}) | {short(st[2]) if st[1] else ''} |"); res[c][p] = dict(status="checked", n=st[1], host=best[1], matches=st[2])
open(out_md, "w").write("\n".join(L) + "\n"); json.dump(res, open(out_json, "w"), indent=1, default=str)
for c in cands: print(c, {p: (v.get("n") if v["status"] == "checked" else "NC") for p, v in res[c].items()})
