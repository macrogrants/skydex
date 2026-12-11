"""Zenodo + arXiv prior-art search for every batch system (added 11 Dec 2026 after two Zenodo misses).
Terms per system: every member's Gaia source_id, each SIMBAD name of the brightest members (HD/BD/CD/CPD/TYC/HIP)
and WDS discoverer codes. Zenodo: records API full metadata search. arXiv: API (title/abstract/comments only).
Writes ~/data/star-multiples/lit/priorart.json and prints hits."""
import csv, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
NAMES = Path.home() / "data/star-multiples/lit/simbad_names.csv"
OUT = Path.home() / "data/star-multiples/lit/priorart.json"
CAT = re.compile(r"^(HD|HIP|BD|CD|CPD|TYC|\*\*)\s")
def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "star-multiples-priorart/1.0"}), timeout=60) as r:
                return r.read().decode()
        except Exception as e:
            if k == 3: return f"ERROR {e}"
            time.sleep(5 * (k + 1))
terms = {}
for r in csv.DictReader(open(NAMES)):
    t = terms.setdefault(r["system"], set())
    t.add(r["source_id"])
    for i in r["ids"].split(" | "):
        i = re.sub(r"\s+", " ", i.strip())
        if CAT.match(i) and not i.startswith("TYC") or i.startswith("TYC"):
            if CAT.match(i): t.add(i.replace("** ", ""))
res = {}
for sysid, ts in sorted(terms.items()):
    for term in sorted(ts):
        z = get("https://zenodo.org/api/records?" + urllib.parse.urlencode(dict(q=f'"{term}"', size=20)))
        try:
            hits = [dict(doi=h.get("doi"), title=h["metadata"].get("title"), created=h.get("created"),
                         creators=[c.get("name") for c in h["metadata"].get("creators", [])]) for h in json.loads(z)["hits"]["hits"]]
        except Exception:
            hits = [dict(error=z[:200])]
        a = get("http://export.arxiv.org/api/query?" + urllib.parse.urlencode(dict(search_query=f'all:"{term}"', max_results=20)))
        ax = [dict(id=m[0], title=re.sub(r"\s+", " ", m[1]), published=m[2]) for m in
              re.findall(r"<entry>.*?<id>(.*?)</id>.*?<title>(.*?)</title>.*?<published>(.*?)</published>", a, re.S)]
        if a.startswith("ERROR"): ax = [dict(error=a[:200])]
        res.setdefault(sysid, {})[term] = dict(zenodo=hits, arxiv=ax)
        if hits or ax: print(sysid, term, "zenodo:", [(h.get("doi"), h.get("title"), h.get("created", "")[:10]) for h in hits], "arxiv:", [(x.get("id"), x.get("title"), x.get("published", "")[:10]) for x in ax], flush=True)
        time.sleep(3.2)
    OUT.write_text(json.dumps(res, indent=1))
n = sum(len(v) for v in res.values())
print(f"done: {n} terms over {len(res)} systems -> {OUT}")
