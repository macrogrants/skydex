"""Exposure list of every imaging visit from the bucket key listing (L4 per-exposure catalogues) -> work/wd/exposures.parquet
(prog, visit, exp, filt, det, size). Also lists the visits whose first and last exposure point > 2 arcsec apart (dithered within the visit)."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, re
rx = re.compile(r"roman/public/(\d+)/L4/((r\d{19})_(\d{4}))_wfi(\d\d)_(f\d{3})_cat\.parquet\t[^\t]*\t(\d+)")
rows = []
for line in open("data/index/keys.tsv"):
    if "_cat.parquet" not in line or "/L4/r" not in line: continue
    m = rx.match(line)
    if m: rows.append((int(m.group(1)), m.group(3), m.group(2), m.group(6), int(m.group(5)), int(m.group(7))))
e = pd.DataFrame(rows, columns=["prog", "visit", "exp", "filt", "det", "size"]); e.to_parquet(W + "/exposures.parquet")
print("detector-exposure catalogues", len(e), "exposures", e.exp.nunique(), "visits", e.visit.nunique())
v = pd.read_csv(W + "/visits.csv"); g = v.groupby("visit"); mv = [k for k, t in g if sep_arcsec(t.ra_ref.values[0], t.dec_ref.values[0], t.ra_ref.values[-1], t.dec_ref.values[-1]) > 2]
ne = e[e.visit.isin(mv)].exp.nunique(); print("visits moving > 2 arcsec:", len(mv), "exposures in them:", ne)
print("visits in index without L4 catalogues:", len(set(v.visit) - set(e.visit)), "; visits with catalogues not in index:", len(set(e.visit) - set(v.visit)))
print(e[e.visit.isin(mv)].groupby("prog").exp.nunique())
open(W + "/moving_visits.txt", "w").write("\n".join(mv))
