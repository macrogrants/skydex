"""Cross-match every object against downloaded lists, and search arXiv LaTeX sources for its designation.

Lists (positional, within 5" of the proper-motion track at some epoch 1995-2026.9, plus exact designation):
  - UltracoolSheet v2.1.0 Main and Main-In-Progress (Zenodo 10.5281/zenodo.15802304)
  - Cepeda-Arroita & Rebolo, arXiv:2611.37777 data release v1.0 (Zenodo 10.5281/zenodo.24527431):
    catalogue.csv (976 objects found by their search) and known_dwarfs.csv (596 recovered known dwarfs)
String search in the LaTeX sources (all text files) of the arXiv e-prints listed in ARXIV, for
  'Jhhmmss.ss' (full RA part), 'hhmmss.ss' with the Dec part, and the short form Jhhmm[+-]ddmm in common spellings.
Usage: python3 05_local_lists.py <ext dir> <arxiv dir>
"""
import csv, os, re, sys, glob
from common import *
EXT, ARX = sys.argv[1], sys.argv[2]
objs = load_objects()
ARXIV = {"2611.37777": "Cepeda-Arroita & Rebolo 2026 (SPHEREx blind search)", "2604.01323": "Schneider+ 2026 (Backyard Worlds, 3000 candidates)",
         "2411.01378": "Burgasser+ 2025 (cold subdwarfs)", "2112.11314": "Kota+ 2022", "2612.08216": "Honaker+ 2026 (Backyard Worlds)",
         "2612.00379": "Casewell+ 2026 (WD + substellar)", "2604.22012": "Gagne+ 2026 (SPIFF)", "2512.17494": "Kiwy+ 2025 (Euclid Q1)",
         "2408.15067": "Karpov+ 2025 (unTimely)", "2611.17519": "Lodieu+ 2026 (Euclid DR1 URLDs)",
         "2408.14447": "Brooks+ 2024 (118 machine-learning candidates)", "1209.1855": "Griffith+ 2012 (WISE colour candidates, Spitzer)"}

def fl(x):
    try: return float(x)
    except Exception: return None
lists = []
for tag, fn, rc, dc, nc, extra in [
    ("UltracoolSheet Main", "ucs/main.csv", "ra_j2000_formula", "dec_j2000_formula", "name", ["ref_discovery", "spt_opt", "spt_ir"]),
    ("UltracoolSheet In Progress", "ucs/inprogress.csv", "ra_j2000_formula", "dec_j2000_formula", "name", ["ref_discovery", "spt_opt", "spt_ir"]),
    ("CA&R26 catalogue", "cepeda/catalogue.csv", "ra_catwise", "dec_catwise", "designation", ["spt", "status", "classification", "ref", "literature", "snr", "w2_catwise", "pmra", "pmdec", "pm_err", "d_pc", "atlas_flag"]),
    ("CA&R26 known dwarfs", "cepeda/known_dwarfs.csv", "sx_ra", "sx_dec", "name", ["lit_type", "lit_type_ref", "type_spherex", "known_list"])]:
    rows = list(csv.DictReader(open(os.path.join(EXT, fn), encoding="utf-8", errors="replace")))
    rows = [r for r in rows if fl(r.get(rc)) is not None and fl(r.get(dc)) is not None]
    lists.append((tag, rows, rc, dc, nc, [e for e in extra if e in rows[0]]))
    print(tag, len(rows), "rows with positions")

# Honaker+ 2026 (arXiv:2612.08216) object catalogue: fixed-width machine-readable table, positions in bytes 33-55
hon = []
for l in open(os.path.join(ARX, "2612.08216", "x", "ObjectCatalog_corrected1203_final.mrt"), encoding="utf-8", errors="replace"):
    if re.match(r"^\d{4}[+-]\d{4}", l) and fl(l[32:43]) is not None:
        hon.append({"name": "CWISE " + l[11:31].strip(), "ra": l[32:43], "dec": l[44:55], "short": l[0:10].strip(),
                    "discovery": l[244:276].strip(), "spt": l[277:285].strip(), "spt_err": l[286:289].strip(), "pm_source": l[193:221].strip()})
spec = {l[0:10].strip(): (l[11:19].strip(), l[20:34].strip(), l[35:52].strip()) for l in open(os.path.join(ARX, "2612.08216", "x", "SpecObs.mrt"), encoding="utf-8", errors="replace") if re.match(r"^\d{4}[+-]\d{4}", l)}
for h in hon:
    h["spectrum"] = "%s %s %s" % spec[h["short"]] if h["short"] in spec else "none listed"
lists.append(("Honaker+26 object catalogue (arXiv:2612.08216)", hon, "ra", "dec", "name", ["short", "spt", "spt_err", "spectrum", "discovery", "pm_source"]))
print("Honaker+26", len(hon), "rows;", len(spec), "spectroscopic observations")
# Schneider+ 2026 (arXiv:2604.01323) Table 1: CatWISE2020 designations only (no coordinates) -> exact-name match
sch = set(l.split()[0] for l in open(os.path.join(ARX, "2604.01323", "x", "Table1.mrt"), encoding="utf-8", errors="replace") if re.match(r"^J\d{6}\.\d{2}[+-]\d{6}\.\d", l))
print("Schneider+26 Table 1:", len(sch), "designations")

texts = {}
for aid in ARXIV:
    buf = []
    for f in glob.glob(os.path.join(ARX, aid, "x", "**", "*"), recursive=True):
        if os.path.isfile(f) and f.rsplit(".", 1)[-1].lower() in ("tex", "txt", "csv", "dat", "bbl", "tbl", "mrt", "json"):
            buf.append(open(f, encoding="utf-8", errors="replace").read())
    texts[aid] = "\n".join(buf)
    print(aid, ARXIV[aid], len(texts[aid]), "characters of text")

def patterns(name):
    d = name.split()[-1]                       # J235953.52-280957.6
    m = re.match(r"J(\d{2})(\d{2})(\d{2}\.?\d*)([+-])(\d{2})(\d{2})(\d{2}\.?\d*)", d)
    if not m: return []
    hh, mm, ss, sg, dd, dm, ds = m.groups()
    sign = r"(?:\$?[+-]\$?|\$-\$|--|−|\{\\textminus\}|\\textminus\s*)" if sg == "-" else r"(?:\$?\+\$?)"
    return [("full", re.compile(re.escape(hh + mm + ss) + r"\s*" + sign + r"\s*" + re.escape(dd + dm + ds))),
            ("RA part", re.compile(r"J?" + re.escape(hh + mm + ss))),
            ("short", re.compile(r"J?" + hh + mm + r"\s*" + sign + r"\s*" + dd + dm + r"(?!\d)"))]

out = open(os.path.join(HERE, "list_matches.tsv"), "w")
out.write("object\trole\tsource\tresult\tsep_arcsec\tat_epoch\tmatched_name\tdetails\n")
for o in objs:
    for tag, rows, rc, dc, nc, extra in lists:
        hits = []
        for r in rows:
            ra, dec = fl(r[rc]), fl(r[dc])
            if abs(dec - o["dec0"]) > 0.02: continue
            s, e = min_track_sep(o, ra, dec)
            if s <= 5.0 or r[nc].strip() == o["name"]:
                hits.append((s, e, r))
        if not hits:
            near = min((sep_arcsec(o["ra0"], o["dec0"], fl(r[rc]), fl(r[dc])) for r in rows))
            out.write("\t".join([o["name"], o["role"], tag, "not found", "", "", "", "nearest entry %.2f deg" % (near / 3600)]) + "\n")
        for s, e, r in sorted(hits, key=lambda h: h[0]):
            out.write("\t".join([o["name"], o["role"], tag, "FOUND", "%.2f" % s, "%.1f" % e, r[nc], "; ".join("%s=%s" % (k, r[k]) for k in extra)]) + "\n")
    d = o["name"].split()[-1]
    # designations within 1 arcmin in RA/Dec digits are not attempted; exact CatWISE2020 designation only
    out.write("\t".join([o["name"], o["role"], "Schneider+26 Table 1 (arXiv:2604.01323), exact designation, %d rows" % len(sch), "FOUND" if d in sch else "not found", "", "", d if d in sch else "", ""]) + "\n")
    for aid, txt in texts.items():
        res = []
        for lab, p in patterns(o["name"]):
            n = len(p.findall(txt))
            if n: res.append("%s x%d" % (lab, n))
        st = "no text extracted" if len(txt) < 1000 else ("FOUND" if res else "not found")
        out.write("\t".join([o["name"], o["role"], "arXiv:%s source text (%s)" % (aid, ARXIV[aid]), st, "", "", "", ", ".join(res)]) + "\n")
out.close()
