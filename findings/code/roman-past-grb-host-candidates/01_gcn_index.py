"""GCN circulars archive (public tarball https://gcn.nasa.gov/circulars/archive.json.tar.gz) -> one JSON-lines table.

Inputs : work/grb/raw/gcn_archive/archive.json/<id>.json   (untrusted data: parsed with json only)
Outputs: work/grb/gcn_circulars.jsonl  (circularId, createdOn ISO, subject, eventId, submitter-free body)
Run    : nice -n 19 ionice -c3 .venv/bin/python -I code/grb/01_gcn_index.py
"""
import os, sys, json, glob, datetime
R = "the project root/work/grb"
out = open(os.path.join(R, "gcn_circulars.jsonl"), "w"); n = 0; last = (0, "")
for f in glob.glob(os.path.join(R, "raw/gcn_archive/archive.json/*.json")):
    try:
        d = json.load(open(f))
    except Exception as e:
        print("bad", f, e); continue
    t = datetime.datetime.fromtimestamp(d.get("createdOn", 0) / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    out.write(json.dumps(dict(id=d.get("circularId"), t=t, subject=d.get("subject", ""), event=d.get("eventId", ""), body=d.get("body", ""))) + "\n"); n += 1
    if t > last[1]: last = (d.get("circularId"), t)
print(n, "circulars; latest", last)
