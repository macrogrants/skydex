"""Render work/trapezium/queries/QUERY_LOG.jsonl (written by qlog.py) as a readable Markdown log.

Inputs : work/trapezium/queries/QUERY_LOG.jsonl
Outputs: work/trapezium/queries/QUERY_LOG.md and a copy in deliverables/QUERY_LOG.md
Run    : .venv/bin/python code/trapezium/00_render_query_log.py
"""
import os, json, shutil
Q = "the project root/work/trapezium/queries"
recs = [json.loads(l) for l in open(os.path.join(Q, "QUERY_LOG.jsonl")) if l.strip()]
out = ["# Query log (every outside request made for the Trapezium search)", "",
       "All requests were read-only, anonymous, with the generic User-Agent `astro-research-script/1.0`. Times are UTC.",
       "Raw responses are under `work/trapezium/queries/` (paths relative to the project root).", "",
       "%d records." % len(recs), ""]
for i, r in enumerate(recs, 1):
    q = r.get("query", "")
    out.append("## %d. %s  `%s`" % (i, r.get("utc", ""), r.get("tag", "")))
    out.append("- service: %s" % r.get("service", ""))
    out.append("- status: %s%s" % (r.get("status", ""), "" if r.get("ok", True) else "  (FAILED)"))
    out.append("- rows: %s" % ("n/a" if r.get("rows") is None else r.get("rows")))
    out.append("- saved: %s" % (r.get("file") or "(nothing saved)"))
    if r.get("error"):
        out.append("- error: `%s`" % str(r["error"]).replace("\n", " ")[-300:])
    out.append("- query / URL:")
    out.append("```"); out.append(q); out.append("```"); out.append("")
open(os.path.join(Q, "QUERY_LOG.md"), "w").write("\n".join(out))
shutil.copy(os.path.join(Q, "QUERY_LOG.md"), "the project root/work/trapezium/deliverables/QUERY_LOG.md")
print(len(recs), "records")
