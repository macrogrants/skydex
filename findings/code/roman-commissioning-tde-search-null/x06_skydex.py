"""Skydex duplicate check: the positions of every object above threshold against the Skydex index (30 arcsec), and a topic search of the index.
Run after code/skydex/build_index.py (refreshes work/skydex_index/).  usage: x06_skydex.py <field> [...]
Output in work/tde/skydex/: query_positions.csv, matches_30arcsec.csv (written by code/skydex/match.py), topic_matches.csv, index_version.txt"""
import os, sys, subprocess, tdelib as L
from tdelib import pd
O = L.WORK + "/skydex"; os.makedirs(O, exist_ok=True)
q = pd.concat([pd.read_csv(L.field_dir(f) + "/cand_positions.csv", dtype={"id": str})[["id", "ra", "dec"]] for f in sys.argv[1:]]).drop_duplicates("id"); q.to_csv(O + "/query_positions.csv", index=False)
subprocess.run([sys.executable, "code/skydex/match.py", "--csv", O + "/query_positions.csv", "--id-col", "id", "--radius", "30", "--out", O + "/matches_30arcsec.csv"], check=True, stdout=subprocess.DEVNULL)
open(O + "/index_version.txt", "w").write("\n".join(open("work/skydex_index/VERSION.txt").read().split("\n")[:2]) + "\n")
F = pd.read_csv("work/skydex_index/findings.csv", dtype=str); txt = F.apply(lambda r: " ".join(r.astype(str)).lower(), axis=1); rows = []
for t in ("tidal disruption", "tde", "nuclear transient", "agn flare", "changing-look", "changing look"):
    hit = F[txt.str.contains(r"\b%s\b" % t, regex=True)]
    rows += [dict(topic=t, finding_id=i) for i in hit.id] or [dict(topic=t, finding_id="none")]
pd.DataFrame(rows).to_csv(O + "/topic_matches.csv", index=False); m = pd.read_csv(O + "/matches_30arcsec.csv")
print(len(q), "positions;", len(m), "matches within 30 arcsec in", m.finding_id.nunique(), "findings; within 1 arcsec:"); print(m[m.sep_arcsec <= 1.0][["query", "sep_arcsec", "finding_id", "label"]].to_string(index=False)); print(pd.DataFrame(rows).to_string(index=False))
