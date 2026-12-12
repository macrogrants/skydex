"""Field C: small closing tables. (1) Overlap of the list with the fields of the ultracool-dwarf colour search (work/ucd/fields.csv and
its pointing lists, read-only); (2) counts of the outside queries of this field by service, from the query log.
usage: 59_kepler_wrapup.py     out: work/pm/kepler1087/ucd_overlap.txt, queries_summary.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
OUT = W + "/kepler1087"; C = pd.read_csv(OUT + "/products/kepler_candidates.csv"); cones = pd.read_csv(OUT + "/cones.csv"); txt = []
def sep(ra1, dec1, ra2, dec2): return np.degrees(np.arccos(np.clip(np.sin(np.radians(dec1)) * np.sin(np.radians(dec2)) + np.cos(np.radians(dec1)) * np.cos(np.radians(dec2)) * np.cos(np.radians(ra1 - ra2)), -1, 1)))
F = pd.read_csv(ROOT + "/work/ucd/fields.csv"); ov = [r.field for _, r in F.iterrows() if (sep(r.ra, r.dec, cones.ra.values, cones.dec.values) < r.radius_deg + 0.5).any()]
txt.append("ultracool-dwarf colour search, field list (work/ucd/fields.csv, %d fields, programs %s), read %s UTC: fields overlapping the 314 cones of field C: %d %s; program 1087 is not in it" %
           (len(F), sorted(set(F.prog.astype(str))), time.strftime("%Y-%m-%d %H:%M", time.gmtime()), len(ov), ov))
for f in sorted(glob.glob(ROOT + "/work/ucd/lists/*_pointings.csv")):
    P = pd.read_csv(f)
    for _, r in P.iterrows():
        d = sep(r.ra, r.dec, cones.ra.values, cones.dec.values)
        if d.min() < 0.5 + 0.45:
            n = (sep(r.ra, r.dec, C.rra.values, C.rdec.values) < 0.45).sum(); inf = r.field in set(F.field)
            txt.append("pointing %s of %s (RA %.4f, Dec %+.4f; %s exposures; filters %s) lies inside field C; %s its field list; objects of this list within 0.45 deg of it: %d%s" %
                       (r.field, os.path.basename(f), r.ra, r.dec, r.get("nexp", "?"), r.get("filters", "?"), "it is in" if inf else "it is NOT in", n,
                        (" (" + ", ".join(C.name[sep(r.ra, r.dec, C.rra.values, C.rdec.values) < 0.45].head(12)) + ")") if n else ""))
open(OUT + "/ucd_overlap.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
# query log
rows = []
for l in open(W + "/queries.log"):
    p = [x.strip() for x in l.split("|")]
    if len(p) >= 5 and p[0] >= "2026-12-12T00:30": rows.append((__import__("re").sub(r"[\s_]*[\d.+-]+$", "", p[1]), p[2].split("/")[2] if "//" in p[2] else p[2], p[-3]))
Q = pd.DataFrame(rows, columns=["what", "host", "status"]); g = Q.groupby(["what", "host"]).agg(n=("status", "size"), ok=("status", lambda s: (s == "200").sum())).reset_index()
out = ["outside queries logged for field C since 2026-12-12 00:30 UTC (client name pm-search/1.0; read-only; at most 4 at a time per host, 10 for the Roman bucket)"] + ["%-28s %-34s %6d requests, %6d answered 200" % (r.what, r.host, r.n, r.ok) for _, r in g.iterrows()]
open(OUT + "/queries_summary.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out[:3]))
