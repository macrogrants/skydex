"""Literature and candidate lists used for the novelty match, and the track-based positional match.
Lists: UltracoolSheet v2.1.0 (Main, In Progress), Cepeda-Arroita & Rebolo 2026 data release (catalogue, known dwarfs),
Schneider+ 2026 Table 1, Honaker+ 2026 object catalogue, the two Skydex brown-dwarf entries, and whole VizieR tables
(Kirkpatrick+ 2019/2021/2024, Meisner+ 2020a/b, Best+ 2018/2020/2021, Schneider+ 2023, Mace+ 2013, Kirkpatrick+ 2011/2012,
Brooks+ 2024, Karpov+ 2025, Rothermich+ 2024, Carnero Rosell+ 2019, Sarro+ 2023, Smart+ 2019, Luhman 2014, Schneider+ 2016, Kirkpatrick+ 2016)."""
import csv, glob, math, os, re
from common import fl, sep_arcsec, track

def load(LST, verbose=False):
    def print_(*a):
        if verbose: print(*a)
    def rd(fn):
        return list(csv.DictReader(open(fn, encoding="utf-8", errors="replace")))

    def desig_radec(d):
        m = re.match(r"J(\d\d)(\d\d)(\d\d\.\d+)([+-])(\d\d)(\d\d)(\d\d\.\d+)", d)
        if not m: return None
        ra = 15 * (int(m[1]) + int(m[2]) / 60 + float(m[3]) / 3600)
        dec = (int(m[5]) + int(m[6]) / 60 + float(m[7]) / 3600) * (-1 if m[4] == "-" else 1)
        return ra, dec

    # ---------- literature lists: (tag, name, ra, dec, extra) ----------
    L = []
    for tag, fn in (("UltracoolSheet v2.1.0 Main", "ucs_main.csv"), ("UltracoolSheet v2.1.0 In Progress", "ucs_inprogress.csv")):
        for r in rd(os.path.join(LST, fn)):
            a, d = fl(r.get("ra_j2000_formula")), fl(r.get("dec_j2000_formula"))
            if a is not None and d is not None:
                L.append((tag, r["name"], a, d, "spt %s/%s disc %s" % (r.get("spt_opt"), r.get("spt_ir"), r.get("ref_discovery"))))
    for r in rd(os.path.join(LST, "car26_catalogue.csv")):
        L.append(("Cepeda-Arroita & Rebolo 2026 catalogue (arXiv:2611.37777)", r["designation"], fl(r["ra_catwise"]), fl(r["dec_catwise"]), "spt %s status %s" % (r["spt"], r["status"])))
    for r in rd(os.path.join(LST, "car26_known_dwarfs.csv")):
        if fl(r["sx_ra"]) is not None:
            L.append(("Cepeda-Arroita & Rebolo 2026 known dwarfs", r["name"], fl(r["sx_ra"]), fl(r["sx_dec"]), "lit %s (%s)" % (r["lit_type"], r["lit_type_ref"])))
    for l in open(os.path.join(LST, "schneider26_table1.mrt"), encoding="utf-8", errors="replace"):
        if re.match(r"^J\d{6}\.\d{2}[+-]\d{6}\.\d", l):
            p = desig_radec(l.split()[0])
            L.append(("Schneider+ 2026 Backyard Worlds Table 1 (arXiv:2604.01323)", "CWISE " + l.split()[0], p[0], p[1], "phot type %s" % l[356:362].strip()))
    for l in open(os.path.join(LST, "honaker26_objects.mrt"), encoding="utf-8", errors="replace"):
        if re.match(r"^\d{4}[+-]\d{4}", l) and fl(l[32:43]) is not None:
            L.append(("Honaker+ 2026 (arXiv:2612.08216)", "CWISE " + l[11:31].strip(), fl(l[32:43]), fl(l[44:55]), "spt %s" % l[277:285].strip()))
    for r in rd(os.path.join(LST, "skydex_spherex.csv")):
        k = {c.lower(): c for c in r}
        a = fl(r.get(k.get("ra", "ra"))) if "ra" in k else None
        if a is None:
            for c in r:
                if c.lower().startswith("ra"): a = fl(r[c])
                if c.lower().startswith("dec"): d = fl(r[c])
        else:
            d = fl(r[k["dec"]])
        L.append(("Skydex spherex-cold-dwarf-candidates", list(r.values())[0], a, d, ""))
    # whole literature tables downloaded from the VizieR mirror (see NOTES): every row with a position
    for fn in sorted(glob.glob(os.path.join(LST, "vizier", "*.tsv"))):
        cur, hdr, nrow = None, None, 0
        for l in open(fn, encoding="utf-8", errors="replace"):
            l = l.rstrip("\n")
            if l.startswith("#Name:"): cur = l[6:].strip(); hdr = None; continue
            if l.startswith("#") or not l.strip(): continue
            p = l.split("\t")
            if hdr is None:
                if "_RAJ2000" in p: hdr = p
                continue
            if len(p) != len(hdr) or set(l.strip()) <= set("-\t "): continue
            d = dict(zip(hdr, p)); a, dd = fl(d.get("_RAJ2000")), fl(d.get("_DEJ2000"))
            if a is None or dd is None: continue
            nm = next((d[k].strip() for k in ("Name", "CWISE", "WISEA", "WISE", "Object", "ID", "SimbadName", "Seq") if k in d and d[k].strip()), "row")
            sp = next((d[k].strip() for k in ("SpT", "SpType", "SpW", "SpTn", "PhotSpT") if k in d and d[k].strip()), "")
            L.append(("VizieR " + cur, nm, a, dd, "spt " + sp)); nrow += 1
        print_(os.path.basename(fn), nrow, "rows with positions")
    L.append(("Skydex cwise-j021322-383204", "CWISE J021322.97+383204.1", 33.3455909, 38.5346065, ""))
    print_("literature list rows:", len(L))
    # coarse index by integer degree cell
    idx = {}
    for i, e in enumerate(L):
        idx.setdefault((int(e[2]), int(math.floor(e[3]))), []).append(i)

    def lit_match(ra0, dec0, pmra, pmdec, rad=5.0):
        """Entries within `rad` arcsec of the source's CatWISE track at any epoch from 1995.0 to 2027.0."""
        out = []
        cells = set()
        for da in (-1, 0, 1):
            for dd in (-1, 0, 1):
                cells.add(((int(ra0) + da) % 360, int(math.floor(dec0)) + dd))
        for c in cells:
            for i in idx.get(c, []):
                tag, nm, a, d, ex = L[i]
                if sep_arcsec(ra0, dec0, a, d) > 60: continue
                best = min(sep_arcsec(*track(ra0, dec0, pmra, pmdec, 51544.5 + 365.25 * (y - 2000.0)), a, d) for y in [1995 + 0.25 * k for k in range(129)])
                if best <= rad: out.append("%s: %s [%s] (%.1f arcsec)" % (tag, nm, ex, best))
        return out

    return L, lit_match
