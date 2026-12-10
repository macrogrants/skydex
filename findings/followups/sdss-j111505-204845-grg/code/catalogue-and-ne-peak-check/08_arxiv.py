"""arXiv listing search (titles/abstracts; NOT full text) for giant-radio-galaxy papers, newest first.
Writes tables/arxiv_grg.csv. 3 s pause between requests."""
import requests, time, csv, re, sys
import xml.etree.ElementTree as ET
UA = {"User-Agent": "astro-catalogue-check/1.0"}
Q = ['abs:"giant radio galaxies"', 'abs:"giant radio galaxy"', 'abs:"giant radio sources"', 'abs:"giant radio quasars"', 'ti:"giant radio"',
     'abs:"LoTSS-DR3"', 'abs:"LoTSS DR3"', 'abs:"megaparsec-scale" AND abs:radio', 'all:"J1115+2048"', 'all:"7C 1112+2104"', 'all:"J111505.90+204845.1"',
     'all:"NVSS J111504+204818"', 'all:"NVSS J111509+204957"']
ns = {"a": "http://www.w3.org/2005/Atom"}
seen = {}; log = []
for q in Q:
    for start in (0, 200):
        try:
            r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "start": start, "max_results": 200, "sortBy": "submittedDate", "sortOrder": "descending"}, headers=UA, timeout=120)
            r.raise_for_status(); root = ET.fromstring(r.text)
            es = root.findall("a:entry", ns)
            tot = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text
            log.append(f"OK\t{q}\tstart={start}\ttotal={tot}\treturned={len(es)}")
            for e in es:
                i = e.find("a:id", ns).text.split("/abs/")[-1]
                seen.setdefault(i, dict(id=i, published=e.find("a:published", ns).text[:10], title=" ".join(e.find("a:title", ns).text.split()),
                                        authors="; ".join(x.find("a:name", ns).text for x in e.findall("a:author", ns)[:3]), abstract=" ".join(e.find("a:summary", ns).text.split()), queries=[]))["queries"].append(q)
            if len(es) < 200: time.sleep(3); break
        except Exception as ex:
            log.append(f"FAIL\t{q}\tstart={start}\t{ex!r}")
        time.sleep(3)
open("tables/arxiv_query_log.txt", "w").write("\n".join(log) + "\n"); print("\n".join(log))
rows = sorted(seen.values(), key=lambda x: x["published"], reverse=True)
with open("tables/arxiv_grg.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "published", "authors", "title", "queries"])     # abstracts left out to keep the file small
    for x in rows: w.writerow([x["id"], x["published"], x["authors"], x["title"], " || ".join(x["queries"])])
for x in rows:
    if x["published"] >= "2025-06-01": print(x["published"], x["id"], x["authors"][:40], "|", x["title"][:120])
