"""Merge all result tables into audit_summary.tsv (one line per audited object) and control_recall.tsv."""
import csv, os, re, collections
from common import *
def T(fn): 
    p = os.path.join(HERE, fn)
    return list(csv.DictReader(open(p), delimiter="\t")) if os.path.exists(p) else []
objs = load_objects()
sim, lst, viz, cov, lit = T("simbad_results.tsv"), T("list_matches.tsv"), T("vizier_matches.tsv"), T("vizier_coverage.tsv"), T("literature_strings.tsv")
served = {r["catalogue"]: r for r in T("vizier_served.tsv")}
gaia = {r["object"]: r for r in T("gaia_results.tsv")}
def summarise(o):
    n = o["name"]; d = collections.OrderedDict(object=n, role=o["role"], parent=o["parent"])
    s = [r for r in sim if r["object"] == n and r["query"] == "cone"]
    d["simbad_cone"] = ("error" if any(not r["status"].startswith("ok") for r in s) else
                        "; ".join("%s [%s %s] %s\"" % (r["main_id"], r["otype"], r["sp_type"], r["min_track_sep_arcsec"]) for r in s if r["main_id"]) or "no object within 5\" of track")
    s = [r for r in sim if r["object"] == n and r["query"] == "ident"]
    d["simbad_ident"] = "error" if any(not r["status"].startswith("ok") for r in s) else ("; ".join(r["main_id"] for r in s if r["main_id"]) or "not an identifier")
    c = [r for r in cov if r["object"] == n]
    d["vizier_catalogues_answered"] = c[0]["catalogues_answered"] if c else "0 (no answer from any mirror)"
    d["vizier_fixed_list_answered"] = c[0][[k for k in c[0] if k.startswith("fixed_list_answered_of")][0]] if c else "0"
    v = [r for r in viz if r["object"] == n]
    d["vizier_literature_tables"] = "; ".join(sorted(set(r["table"] for r in v if r["kind"] == "literature"))) or ("none in the catalogues answered" if c else "NOT SEARCHED (lookup failed)")
    d["vizier_survey_tables"] = "; ".join(sorted(set(r["table"] for r in v if r["kind"] == "survey"))) or ("none" if c else "NOT SEARCHED (lookup failed)")
    g = gaia.get(n)
    d["gaia_dr3_within_3arcsec_2016"] = ("error" if not g["status"].startswith("ok") else g["n_within_3arcsec_of_2016_position"]) if g else "not run"
    for key, pat in (("ultracoolsheet", "UltracoolSheet Main"), ("car26_catalogue", "CA&R26 catalogue"), ("car26_known", "CA&R26 known dwarfs"),
                     ("honaker26", "Honaker+26 object"), ("schneider26_table1", "Schneider+26 Table 1")):
        r = [x for x in lst if x["object"] == n and x["source"].startswith(pat) and x["result"] == "FOUND"]
        d[key] = "; ".join("%s (%s)" % (x["matched_name"], x["details"][:160]) for x in r) or "not found"
    r = [x for x in lst if x["object"] == n and x["source"].startswith("arXiv:") and x["result"] == "FOUND"]
    d["arxiv_sources_with_designation"] = "; ".join(x["source"].split()[0] for x in r) or "none of 12"
    r = [x for x in lit if x["object"] == n]
    d["openalex_fulltext"] = "; ".join("%s: %s hits%s" % (x["index"], x["n_hits"] if x["status"] == "ok" else "ERROR", (" [" + x["first_hits"][:120] + "]") if x["first_hits"] else "") for x in r) or "not run"
    return d
rows = [summarise(o) for o in objs]
with open(os.path.join(HERE, "audit_summary.tsv"), "w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t"); w.writeheader(); w.writerows(rows)
# control recall: was each control found where the parent's own data file says it was published?
EXP = [("Kirkpatrick et al. 2024", "vizier", "J/ApJS/271/55"), ("Karpov", "vizier", "J/A+A/695/A195"), ("Brooks", "vizier", "J/AJ/168/211"),
       ("Griffith", "vizier", "J/AJ/144/148"), ("Meisner", "vizier", "J/ApJ/889/74"), ("Carnero Rosell", "vizier", "J/MNRAS/489/5301"),
       ("Schneider and al. 2026", "list", "Schneider+26 Table 1"), ("Burgasser", "list", "arXiv:2411.01378"),
       ("Karpov", "list", "arXiv:2408.15067"), ("Brooks", "list", "arXiv:2408.14447"), ("Griffith", "list", "arXiv:1209.1855"),
       ("Luhman 2014", "vizier", "J/ApJS/253/7"), ("Burgasser et al. 2002", "vizier", "J/ApJS/253/7")]
out = open(os.path.join(HERE, "control_recall.tsv"), "w")
out.write("expected_in\tquery_path\tn_controls_expected\tn_answered\tn_found\tmissed_or_unanswered\n")
covd = {r["object"]: r for r in cov}
for key, path, src in EXP:
    cs = [o for o in objs if o["role"] == "control" and key in o["parent_note"]]
    found, missed, answered = 0, [], 0
    for o in cs:
        if path == "vizier":
            ok = any(r["object"] == o["name"] and r["table"].startswith(src) for r in viz)
            a = o["name"] in covd and src in covd[o["name"]]["fixed_list_catalogues_answered"].split()
        else:
            ok = any(r["object"] == o["name"] and r["source"].startswith(src) and r["result"] == "FOUND" for r in lst)
            a = True
        found += ok; answered += a
        if not ok: missed.append(o["name"] + ("" if a else " (no answer)"))
    out.write("%s (%s)\t%s\t%d\t%d\t%d\t%s\n" % (key, src, path, len(cs), answered, found, "; ".join(missed)))
cs = [o for o in objs if o["role"] == "control"]
for lab, fn in (("SIMBAD cone (any object within 5\" of track)", lambda o: any(r["object"] == o["name"] and r["query"] == "cone" and r["main_id"] for r in sim)),
                ("VizieR, any literature table", lambda o: any(r["object"] == o["name"] and r["kind"] == "literature" for r in viz)),
                ("Cepeda-Arroita & Rebolo catalogue or known-dwarf table", lambda o: any(r["object"] == o["name"] and r["source"].startswith("CA&R26") and r["result"] == "FOUND" for r in lst)),
                ("any path", lambda o: any(r["object"] == o["name"] and r["query"] == "cone" and r["main_id"] for r in sim) or any(r["object"] == o["name"] and r["kind"] == "literature" for r in viz) or any(r["object"] == o["name"] and r["result"] == "FOUND" for r in lst))):
    f = [o["name"] for o in cs if fn(o)]
    out.write("%s\tall controls\t%d\t\t%d\t%s\n" % (lab, len(cs), len(f), "; ".join(o["name"] for o in cs if o["name"] not in f)))
out.close()
print(open(os.path.join(HERE, "control_recall.tsv")).read())
for r in rows:
    if r["role"] == "target": print(r["object"], "| SIMBAD:", r["simbad_cone"], "| VizieR lit:", r["vizier_literature_tables"], "| CAR26:", r["car26_catalogue"][:70], "| H26:", r["honaker26"][:60])
