#!/usr/bin/env python3
"""Fresh prior-report check for Gaia DR4 2025509879656895616 by exact source_id.

Usage:  python3 -I prior_check.py --cache <dir outside Git> --baseline <sprint/baseline dir> --out prior-check.json

Checks (each records query, UTC time, HTTP status and result; a failed lookup is recorded as an
error, never as "no match"):
  1. Gaia TAP: gaiadr4.bh_two_body_orbit, gaiadr3.nss_two_body_orbit, gaiadr3.gaia_source,
     gaiadr4.dr3_neighbourhood (DR3 identity), gaiadr3.dr2_neighbourhood (DR2 identity).
  2. The sprint baseline lists (exact ID): all-prior-source-ids.csv, dr4-papers-source-ids-2026-12-09.csv,
     rematch-2026-12-09.csv, Culpan+2022 hot subdwarfs, Gentile Fusillo+2021 WDs.
  3. SIMBAD TAP (CDS, then the CfA mirror): ident table by Gaia DR2/DR3/DR4 name, 60" cone, and a
     positive control (HD 241325 must be found).
  4. AAVSO VSX (VizieR B/vsx/vsx, CfA mirror then CDS): 60" cone plus a 300" control cone.
  5. arXiv: the sprint's 12 Gaia queries for submissions from 2026-12-08 onward; every paper not in
     the 9 Dec full-text scan is downloaded as LaTeX source (in memory) and searched for the
     source_id, its first 10 digits, and the J1925 coordinate designations.
  6. OpenAlex full-text/title search for the source_id and the 2MASS designation.
  7. Zenodo: every Gaia-related record created since 2026-12-02 (DR4 release day); text-like files
     (PDF via pdftotext, zip members) are searched for the exact source_ids of the ns-lane shortlist.
"""
import argparse
import csv
import gzip
import io
import json
import re
import tarfile
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SID = "2025509879656895616"
RA, DEC = 291.3204164, 26.3317696
NAMES = [SID, "2025509879", "19251690+2619545", "J192516.90+261954.4", "J1925+2619", "TIC 110209002", "110209002", "582-080224"]
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "research-script"}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url, data=None, timeout=90, tries=3):
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            last = (e.code, e.read()[:300])
        except Exception as e:  # noqa: BLE001
            last = (None, repr(e).encode())
        time.sleep(4 * (k + 1))
    return last


def gaia(q):
    st, body = get(TAP, urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode())
    rows = list(csv.DictReader(io.StringIO(body.decode()))) if st == 200 else None
    return {"query": q, "utc": now(), "http": st, "rows": rows}


def simbad(q):
    out = None
    for base in ("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"):
        st, body = get(base, urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "tsv", "QUERY": q}).encode(), tries=2)
        txt = body.decode(errors="replace")
        ok = st == 200 and not txt.lstrip().startswith("<")
        out = {"query": q, "host": base.split("/")[2], "utc": now(), "http": st,
               "rows": [l.split("\t") for l in txt.strip().splitlines()[1:]] if ok else None}
        if ok:
            return out
    return out


def vizier(params):
    for base in ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?", "https://vizier.cds.unistra.fr/viz-bin/asu-tsv?"):
        st, body = get(base + urllib.parse.urlencode(params), tries=2)
        txt = body.decode(errors="replace")
        if st == 200 and not txt.lstrip().startswith("<"):
            lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
            rows = [l.split("\t") for l in lines[3:]] if len(lines) > 2 else []
            return {"params": params, "host": base.split("/")[2], "utc": now(), "http": st, "rows": rows}
    return {"params": params, "utc": now(), "http": st, "rows": None}


def exact_id_in_file(path, col_candidates=("source_id", "source_id_dr4", "GaiaDR3", "gaia_source_id")):
    p = Path(path)
    if not p.exists():
        return {"file": p.name, "error": "missing"}
    op = gzip.open if p.suffix == ".gz" else open
    n = 0
    hits = []
    with op(p, "rt", newline="") as fh:
        for line in fh:
            n += 1
            if SID in line:
                hits.append(line.strip()[:400])
    return {"file": p.name, "lines_scanned": n, "hits": hits}


def arxiv_sweep(cache, scanned_before):
    ns = {"a": "http://www.w3.org/2005/Atom"}
    D = "submittedDate:[202612080000 TO 202612112359]"
    Q = ['all:"Gaia DR4"', 'all:"Gaia Data Release 4"', 'abs:Gaia AND abs:neutron', 'abs:Gaia AND abs:"dark companion"',
         'abs:Gaia AND abs:"white dwarf"', 'abs:Gaia AND abs:"compact object"', 'abs:Gaia AND abs:"black hole"',
         'abs:DR4 AND abs:Gaia', 'all:Gaia AND (all:binary OR all:binaries)', 'abs:Gaia AND abs:"hot subdwarf"',
         'abs:Gaia AND abs:astrometric', 'abs:Gaia AND abs:orbit']
    seen = {}
    qlog = []
    for q in Q:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
            {"search_query": f"({q}) AND {D}", "max_results": 200, "sortBy": "submittedDate", "sortOrder": "descending"})
        st, body = get(url, timeout=90, tries=4)
        n = 0
        if st == 200:
            for e in ET.fromstring(body).findall("a:entry", ns):
                aid = e.find("a:id", ns).text.split("/abs/")[1]
                k = re.sub(r"v\d+$", "", aid)
                n += 1
                seen.setdefault(k, {"id": aid, "published": e.find("a:published", ns).text[:10],
                                    "title": " ".join(e.find("a:title", ns).text.split()), "queries": []})["queries"].append(q)
        qlog.append({"query": q, "date_range": D, "utc": now(), "http": st, "n": n})
        time.sleep(3)
    results = []
    for k, v in sorted(seen.items()):
        rec = dict(v, arxiv=k, in_9dec_scan=k in scanned_before)
        if k in scanned_before:
            results.append(rec)
            continue
        src = cache / "arxiv" / f"{k}.src"
        src.parent.mkdir(parents=True, exist_ok=True)
        if not src.exists():
            st, body = get(f"https://arxiv.org/e-print/{k}", timeout=120, tries=3)
            time.sleep(3)
            if st == 200:
                src.write_bytes(body)
            else:
                rec["source_status"] = f"http {st}"
                results.append(rec)
                continue
        texts = []
        raw = src.read_bytes()
        try:
            with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
                for m in tf.getmembers():
                    if m.isfile() and re.search(r"\.(tex|bbl|txt|csv|tsv|dat|json)$", m.name, re.I):
                        texts.append(tf.extractfile(m).read().decode(errors="replace"))
        except tarfile.TarError:
            try:
                texts.append(gzip.decompress(raw).decode(errors="replace"))
            except OSError:
                texts.append(raw.decode(errors="replace"))
        full = "\n".join(texts)
        rec["source_status"] = "ok" if full.strip() else "empty"
        rec["chars"] = len(full)
        rec["hits"] = {n: len(re.findall(re.escape(n), full)) for n in NAMES}
        results.append(rec)
    return qlog, results


def openalex(term):
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": f'"{term}"', "per-page": 25})
    st, body = get(url, timeout=60)
    res = json.loads(body) if st == 200 else None
    return {"search": term, "utc": now(), "http": st,
            "count": res["meta"]["count"] if res else None,
            "titles": [w.get("display_name") for w in res["results"]] if res else None}


SHORTLIST = ["2025509879656895616", "1850894135919411840", "2834109972144324864", "6129796948571405824",
             "3723361785181985280", "585288662443369344", "3111880075709466624", "1044678677957912576",
             "4062934264819076480", "5898109610723284096"]


def zenodo_sweep(cache, since="2026-12-02"):
    """Zenodo records mentioning Gaia created since `since`: download text-like files (PDF via pdftotext,
    zips member by member) and search them for the exact source_ids of the ns-lane battery shortlist."""
    import subprocess
    # One date-bounded query, paged to the end (the earlier keyword queries hit a page cap before
    # reaching 2 Dec and missed records). Only records whose title/description mention a compact-companion
    # topic have their files downloaded.
    queries = [f"created:[{since} TO *] AND Gaia"]
    topic = re.compile(r"neutron|dark|compact|black hole|white dwarf|companion|binar|orbit|astrometr|candidate|mass gap", re.I)
    recs, qlog, total = {}, [], None
    for q in queries:
        for page in range(1, 61):
            url = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": q, "size": 25, "page": page, "sort": "newest"})
            st, body = get(url, timeout=60)
            time.sleep(1.5)
            if st != 200:
                qlog.append({"query": q, "page": page, "http": st})
                break
            js = json.loads(body)
            total = js["hits"]["total"]
            hits = js["hits"]["hits"]
            new = [h for h in hits if h["created"][:10] >= since]
            for h in new:
                txt = (h["metadata"].get("title", "") + " " + h["metadata"].get("description", "")).lower()
                if "gaia" in txt and topic.search(txt):
                    recs[h["id"]] = h
            qlog.append({"query": q, "page": page, "http": st, "n_hits": len(hits), "n_since": len(new), "utc": now()})
            if len(hits) < 25:
                break
    out = []
    for rid, h in sorted(recs.items()):
        rec = {"id": rid, "doi": h.get("doi"), "created": h["created"], "title": h["metadata"]["title"],
               "creators": [c["name"] for c in h["metadata"].get("creators", [])], "files": [], "hits": {}}
        d = cache / "zenodo" / str(rid)
        d.mkdir(parents=True, exist_ok=True)
        text = (h["metadata"].get("title", "") + "\n" + h["metadata"].get("description", ""))
        for fobj in h.get("files", []):
            key, size = fobj["key"], fobj.get("size", 0)
            ext = key.lower().rsplit(".", 1)[-1]
            if ext not in ("pdf", "csv", "txt", "md", "tex", "json", "tsv", "ecsv", "zip", "dat", "html") or size > 30e6:
                rec["files"].append({"key": key, "size": size, "read": False})
                continue
            p = d / key.replace("/", "_")
            if not p.exists():
                st, body = get(fobj["links"]["self"], timeout=180)
                time.sleep(1.0)
                if st != 200:
                    rec["files"].append({"key": key, "size": size, "read": False, "http": st})
                    continue
                p.write_bytes(body)
            try:
                if ext == "pdf":
                    t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, timeout=120).stdout.decode(errors="replace")
                elif ext == "zip":
                    t = ""
                    with zipfile.ZipFile(p) as z:
                        for n in z.namelist():
                            if re.search(r"\.(py|csv|txt|md|tex|json|tsv|ecsv|dat|ipynb|html)$", n, re.I) and z.getinfo(n).file_size < 50e6:
                                t += z.read(n).decode(errors="replace") + "\n"
                else:
                    t = p.read_text(errors="replace")
            except Exception as exc:  # noqa: BLE001
                rec["files"].append({"key": key, "size": size, "read": False, "error": repr(exc)})
                continue
            text += "\n" + t
            rec["files"].append({"key": key, "size": size, "read": True, "chars": len(t)})
        rec["hits"] = {s: text.count(s) for s in SHORTLIST if s in text}
        out.append(rec)
    return {"since": since, "queries": qlog, "total_reported": total, "n_records": len(out), "records": out,
            "records_with_target": [r["id"] for r in out if SID in r["hits"]],
            "records_with_any_shortlist_id": {r["id"]: r["hits"] for r in out if r["hits"]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cache = Path(a.cache)
    cache.mkdir(parents=True, exist_ok=True)
    base = Path(a.baseline)
    R = {"source_id": SID, "run_started_utc": now()}

    # 1. Gaia
    R["gaia"] = {
        "dr4_bh_two_body_orbit": gaia(f"SELECT source_id FROM gaiadr4.bh_two_body_orbit WHERE source_id = {SID}"),
        "dr3_nss_two_body_orbit": gaia(f"SELECT source_id, nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id = {SID}"),
        "dr3_gaia_source": gaia(f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax, parallax_error, ruwe, radial_velocity, "
                                f"radial_velocity_error, rv_nb_transits, non_single_star FROM gaiadr3.gaia_source WHERE source_id = {SID}"),
        "dr4_dr3_neighbourhood": gaia(f"SELECT * FROM gaiadr4.dr3_neighbourhood WHERE source_id = {SID}"),
        "dr3_dr2_neighbourhood": gaia(f"SELECT dr2_source_id, dr3_source_id, angular_distance, magnitude_difference "
                                      f"FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id = {SID}"),
        "dr3_binary_masses": gaia(f"SELECT * FROM gaiadr3.binary_masses WHERE source_id = {SID}"),
    }
    # 2. baseline lists
    R["baseline"] = [exact_id_in_file(base / f) for f in (
        "all-prior-source-ids.csv", "dr4-papers-source-ids-2026-12-09.csv", "dr4-papers-source-ids.csv",
        "rematch-2026-12-09.csv", "culpan2022-hotsd-candidates.csv.gz", "culpan2022-known-hotsd.csv",
        "gentilefusillo2021-wd-pwd-gt-0.75.csv.gz", "arxiv-watch.csv")]
    # 3. SIMBAD
    R["simbad"] = {
        "ident": simbad(f"SELECT id, oidref FROM ident WHERE id IN ('Gaia DR2 {SID}','Gaia DR3 {SID}','Gaia DR4 {SID}')"),
        "cone_60arcsec": simbad("SELECT main_id, otype, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.7f,%.7f))*3600 AS sep "
                                "FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.7f,%.7f,60./3600))=1 ORDER BY sep"
                                % (RA, DEC, RA, DEC)),
        "control_hd241325": simbad("SELECT main_id FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),"
                                   "CIRCLE('ICRS',77.9225486,31.6452033,10./3600))=1"),
    }
    # 4. VSX
    R["vsx"] = {"cone_60arcsec": vizier({"-source": "B/vsx/vsx", "-c": f"{RA} {DEC}", "-c.rs": 60, "-out": "Name,Type,_r",
                                         "-out.add": "_r", "-out.max": 50}),
                "control_cone_300arcsec": vizier({"-source": "B/vsx/vsx", "-c": f"{RA} {DEC}", "-c.rs": 300, "-out": "Name,Type,_r",
                                                  "-out.add": "_r", "-out.max": 50})}
    # 5. arXiv
    scanned = set()
    with open(base / "arxiv-scan-2026-12-09.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            scanned.add(r["arxiv_id"])
    qlog, papers = arxiv_sweep(cache, scanned)
    R["arxiv"] = {"queries": qlog, "papers": papers,
                  "n_found": len(papers), "n_new_since_9dec_scan": sum(not p["in_9dec_scan"] for p in papers),
                  "n_new_with_source": sum(p.get("source_status") == "ok" for p in papers),
                  "papers_with_hits": [p["arxiv"] for p in papers if any(p.get("hits", {}).values())]}
    # 6. OpenAlex
    R["openalex"] = [openalex(t) for t in (SID, "2MASS J19251690+2619545", "TIC 110209002", "J1925+2619")]
    # 7. Zenodo: every Gaia-related record created since DR4 release day, files read in full
    R["zenodo"] = zenodo_sweep(cache)
    R["run_finished_utc"] = now()
    Path(a.out).write_text(json.dumps(R, indent=1))
    print(json.dumps({k: R["arxiv"][k] for k in ("n_found", "n_new_since_9dec_scan", "n_new_with_source", "papers_with_hits")}))


if __name__ == "__main__":
    main()
