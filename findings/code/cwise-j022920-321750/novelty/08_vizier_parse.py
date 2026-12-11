"""Parse the saved VizieR answers and keep rows within 5" of each object's proper-motion track.

Writes vizier_matches.tsv (one line per matched row) and vizier_coverage.tsv (per object: chunks answered / failed,
tables answered). Usage: python3 08_vizier_parse.py <rawdir>
"""
import csv, glob, os, re, sys, collections
from common import *
RAW = os.path.join(sys.argv[1], "vz")
objs = {o["name"].split()[-1]: o for o in load_objects()}
titles = {r["catalogue"]: r["title"] for r in csv.DictReader(open(os.path.join(HERE, "vizier_catalogues.tsv")), delimiter="\t")}
SURVEY = re.compile(r"^(II/365|II/328|II/363|II/349|I/355|II/246|V/154|II/367|II/319|II/343|II/371|II/311|II/359|II/357|II/368|I/3\d\d|II/3\d\d)(/|$)")
logs = {}
for which in ("targets", "fixed", "controls"):
    fn = os.path.join(HERE, "vizier_query_log_%s.tsv" % which)
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn), delimiter="\t"):
            logs[(which[0], r["object"].split()[-1], int(r["chunk"]))] = r
out = open(os.path.join(HERE, "vizier_matches.tsv"), "w")
out.write("object\trole\ttable\tcatalogue_title\tkind\tmin_track_sep_arcsec\tat_epoch\trow\n")
cov = collections.defaultdict(lambda: dict(files=0, tables=set(), tables_with_rows=set()))
for fn in sorted(glob.glob(os.path.join(RAW, "*.tsv"))):
    w, key, ci = os.path.basename(fn)[:-4].split("_")
    o = objs[key]; c = cov[(o["name"], o["role"])]; c["files"] += 1
    L = open(fn, encoding="utf-8", errors="replace").read().split("\n")
    table, i = None, 0
    while i < len(L):
        l = L[i]
        if l.startswith("#Name:"):
            table = l.split(":", 1)[1].strip(); c["tables"].add(table); i += 1; continue
        if l and not l.startswith("#") and table and i + 2 < len(L) and L[i + 2].startswith("---"):
            head = l.split("\t"); i += 3
            while i < len(L) and L[i].strip() and not L[i].startswith("#"):
                v = L[i].split("\t"); row = dict(zip(head, [x.strip() for x in v])); i += 1
                try: ra, dec = float(row["_RAJ2000"]), float(row["_DEJ2000"])
                except Exception: continue
                c["tables_with_rows"].add(table)
                s, e = min_track_sep(o, ra, dec)
                if s <= 5.0:
                    cat = "/".join(table.split("/")[:4] if table.startswith("J/") else table.split("/")[:2])
                    kind = "survey" if SURVEY.match(table) else "literature"
                    keep = "; ".join("%s=%s" % (k, x) for k, x in row.items() if x and k not in ("_RAJ2000", "_DEJ2000"))[:600]
                    out.write("\t".join([o["name"], o["role"], table, titles.get(cat, ""), kind, "%.2f" % s, "%.1f" % e, keep]) + "\n")
            continue
        i += 1
out.close()
with open(os.path.join(HERE, "vizier_coverage.tsv"), "w") as f:
    fx = open(os.path.join(HERE, "02_vizier_catalogue_set.py")).read().split("EXTRA = {")[1].split("}")[0]
    fixed = [c for c in titles if '"%s"' % c in fx]
    def catid(t): return "/".join(t.split("/")[:4] if t.startswith("J/") else t.split("/")[:2])
    f.write("object\trole\tchunks_answered\tchunks_failed\ttables_in_answers\ttables_with_rows_in_cone\tcatalogues_answered\tfixed_list_answered_of_%d\tfixed_list_catalogues_answered\n" % len(fixed))
    for (n, role), c in sorted(cov.items(), key=lambda x: (x[0][1], x[0][0])):
        fail = sum(1 for k, r in logs.items() if k[1] == n.split()[-1] and not r["status"].startswith("ok")
                   and not os.path.exists(os.path.join(RAW, "%s_%s_%02d.tsv" % (k[0], k[1], k[2]))))
        cats_a = set(catid(t) for t in c["tables"]); fa = sorted(x for x in fixed if x in cats_a)
        f.write("%s\t%s\t%d\t%d\t%d\t%d\t%d\t%d\t%s\n" % (n, role, c["files"], fail, len(c["tables"]), len(c["tables_with_rows"]), len(cats_a), len(fa), " ".join(fa)))
R = list(csv.DictReader(open(os.path.join(HERE, "vizier_matches.tsv")), delimiter="\t"))
for role in ("target", "control"):
    lit = collections.defaultdict(set)
    for r in R:
        if r["role"] == role and r["kind"] == "literature": lit[r["object"]].add(r["table"])
    print(role, "objects with a literature-table match:", len(lit))
    for n in sorted(lit): print("  ", n, sorted(lit[n]))
