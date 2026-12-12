"""Retry of the two catalogue identifiers from the task that did not resolve on the VizieR mirror used for everything
else (IDIA, South Africa): J/MNRAS/506/2269 (El-Badry, Rix & Heintz 2021 wide binaries) and V/44, on every VizieR host
known to this script.  Each attempt is logged with its HTTP status and the first line of the answer.

Inputs : none.   Outputs: work/trapezium/queries/idcheck/*.tsv, work/trapezium/catalogue_id_retry.json
Run    : .venv/bin/python code/trapezium/19_catalogue_id_retry.py
"""
import os, sys, json, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import qlog, vz

HOSTS = ["https://vizier.cds.unistra.fr/viz-bin/asu-tsv", "https://vizier.u-strasbg.fr/viz-bin/asu-tsv", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
         "https://vizier.nao.ac.jp/viz-bin/asu-tsv", "https://vizier.iucaa.in/viz-bin/asu-tsv", "https://vizier.china-vo.org/viz-bin/asu-tsv",
         "https://vizier.idia.ac.za/viz-bin/asu-tsv"]
os.makedirs(os.path.join(qlog.QDIR, "idcheck"), exist_ok=True)
out = {}
for src in ("J/MNRAS/506/2269", "V/44"):
    out[src] = {}
    for h in HOSTS:
        host = h.split("/")[2]
        tag = "idcheck/%s_%s" % (src.replace("/", "_"), host)
        try:
            p = qlog.http_get(h, tag, "tsv", params={"-source": src, "-meta.all": "1"}, timeout=40, force=True)
            t = open(p, errors="replace").read()
            titles = [l for l in t.split("\n") if l.startswith("#Title") or l.startswith("#Name") or "rror" in l][:4]
            ok = ("#Name" in t or "#Title" in t) and "rror=" not in t and "Page unavailable" not in t
            out[src][host] = dict(resolved=bool(ok), first_lines=titles or [t[:120].replace("\n", " ")])
        except Exception as ex:
            qlog.note("idcheck", "GET %s?-source=%s&-meta.all=1 failed: %s" % (h, src, repr(ex)[:150]))
            out[src][host] = dict(resolved=False, error=repr(ex)[:150])
        print(src, host, out[src][host], flush=True)
json.dump(out, open(os.path.join(W, "catalogue_id_retry.json"), "w"), indent=1)
