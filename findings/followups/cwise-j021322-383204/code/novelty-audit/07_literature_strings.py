"""Designation searches in literature indexes that need no account: arXiv API (metadata) and OpenAlex (full text).

For each target and for controls with a known paper. NASA ADS full-text search needs an API token and was not run.
Writes literature_strings.tsv; an HTTP failure is written as 'error', not as zero hits.
"""
import json, os, re, sys, time, urllib.parse
from common import *
objs = load_objects()
ctrl = {"CWISE J120444.32-235927.3", "CWISE J223405.80+041910.1", "CWISE J214706.01-540407.6", "2MASSI J0415195-093506", "WISE J085510.83-071442.5"}
sel = [o for o in objs if o["role"] == "target" or o["name"] in ctrl]
out = open(os.path.join(HERE, "literature_strings.tsv"), "w")
out.write("object\trole\tindex\tquery\tstatus\tn_hits\tfirst_hits\n")
for o in sel:
    desig = o["name"].split()[-1]
    # arXiv: all fields (title, abstract, comments), exact phrase
    q = 'all:"%s"' % desig
    st, txt = http("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "max_results": 5}), timeout=60)
    n, first = "", ""
    if st == "ok":
        m = re.search(r"<opensearch:totalResults[^>]*>(\d+)<", txt)
        if m:
            n = m.group(1); first = "; ".join(re.findall(r"<id>http://arxiv.org/abs/([^<]+)</id>", txt)[:5])
        else: st = "error: no totalResults"
    out.write("\t".join([o["name"], o["role"], "arXiv API", q, st, n, first]) + "\n")
    time.sleep(3.2)
    for label, phrase in (("fulltext", desig), ("fulltext-name", o["name"])):
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": 'fulltext.search:"%s"' % phrase, "per-page": 5, "select": "id,title,publication_date,doi"})
        st, txt = http(url, timeout=60, tries=2)
        n, first = "", ""
        if st == "ok":
            try:
                j = json.loads(txt); n = str(j["meta"]["count"])
                first = "; ".join("%s (%s) %s" % ((w.get("title") or "")[:60], w.get("publication_date"), w.get("doi") or w.get("id")) for w in j["results"][:5])
            except Exception as e:
                st = "error: %s" % str(e)[:60]
        out.write("\t".join([o["name"], o["role"], "OpenAlex " + label, phrase, st, n, first]) + "\n")
        time.sleep(1.2)
    out.flush(); print(o["name"], "done", flush=True)
