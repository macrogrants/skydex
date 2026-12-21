"""Finish the OpenAlex lookups that failed on the daily budget: claimed stars first, Gaia id before name, and stop at the
first refusal so the budget is not burned on retries. Rewrites results/a3_zenodo_openalex.csv.
Usage: uv run --project ../pn-binaries python -I scripts/h16c_openalex_priority.py
Optional arguments: highest verdict rank to look up (0 = no published period only, default 2) and "id" to skip name lookups.
"""
import sys, time
from pathlib import Path
import pandas as pd, requests
ROOT = Path(__file__).resolve().parents[1]
o = pd.read_csv(ROOT / "results/a3_zenodo_openalex.csv", dtype={"source_id": "int64"}, keep_default_na=False)
f = pd.read_csv(ROOT / "results/a3_final.csv", dtype={"source_id": "int64"}, keep_default_na=False).set_index("source_id")
rank = {"no published period found": 0, "reported variable, no period": 1, "published period": 2}
MAXRANK = int(sys.argv[1]) if len(sys.argv) > 1 else 2; IDONLY = len(sys.argv) > 2 and sys.argv[2] == "id"
order = sorted(o.index, key=lambda i: rank.get(f.verdict.get(o.at[i, "source_id"], ""), 3))
def oa(q):
    r = requests.get("https://api.openalex.org/works", params={"filter": f'fulltext.search:"{q}"', "per-page": 5}, timeout=60)
    if r.status_code != 200:
        return None
    return " || ".join(f"{x.get('publication_year')}: {(x.get('title') or '')[:90]}" for x in r.json()["results"])
done = 0; stop = False
for col, key in (("openalex_id", lambda i: str(o.at[i, "source_id"])), ("openalex_name", lambda i: f.simbad_id.get(o.at[i, "source_id"], ""))):
    if IDONLY and col == "openalex_name":
        continue
    for i in order:
        if o.at[i, col] != "?" or stop or rank.get(f.verdict.get(o.at[i, "source_id"], ""), 3) > MAXRANK:
            continue
        q = key(i)
        if not q or q.startswith("Gaia"):
            o.at[i, col] = ""; continue
        v = oa(q)
        if v is None:
            stop = True; break
        o.at[i, col] = v; done += 1; time.sleep(1.5)
o.to_csv(ROOT / "results/a3_zenodo_openalex.csv", index=False)
print("lookups done now:", done, "| stopped on refusal:", stop, "| id errors left:", int((o.openalex_id == "?").sum()), "| name errors left:", int((o.openalex_name == "?").sum()))
