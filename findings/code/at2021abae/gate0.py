#!/usr/bin/env python3
"""Prior-report check for AT2021abae: SIMBAD, VizieR (all catalogs, batched), arXiv, OpenAlex.

Every query records one of: found / not found / could not check, plus the result of a positive
control run through the same code path (AT2019dsg, a well-studied transient). A failed or
truncated query is "could not check", never "not found". Writes gate0.json next to this script.
CDS Strasbourg services are not used (they were unreachable on the run date); mirrors are used instead.

Usage: python -I gate0.py [--cache DIR]   (full run)
       python -I gate0.py --final --skydex-tree <extracted Skydex origin/main>   (re-run all live sources except VizieR)
"""
from __future__ import annotations

import argparse
import io
import json
import math
import pathlib
import re
import time
import xml.etree.ElementTree as ET

import pandas as pd
import requests

UA = {"User-Agent": "skydex-reproduce/1.0"}
TARGET = {"name": "AT2021abae", "ra": 166.31848, "dec": 32.62331}
NAMES = ["AT 2021abae", "SN 2021abae", "AT2021abae", "ZTF21achaksc", "Gaia21evo", "ATLAS21bmhe"]
LIT_NAMES = ["AT2021abae", "AT 2021abae", "2021abae", "ZTF21achaksc", "ATLAS21bmhe", "Gaia21evo",
             "SDSS J110516.51+323725.0", "WISEA J110516.50+323725.1", "J110516.51+323725.0"]
CONTROL = {"name": "AT2019dsg", "ra": 314.26237, "dec": 14.20446, "names": ["AT 2019dsg", "ZTF19aapreis"],
           "lit_names": ["AT2019dsg"]}
CONE_ARCSEC = 10.0
SIMBAD_TAP = "https://simbad.idia.ac.za/simbad/sim-tap/sync"
VIZIER_MIRRORS = ["https://vizier.cfa.harvard.edu", "https://vizier.idia.ac.za"]
FLAG_WORDS = re.compile(r"variab|transient|supernova|\bSNe?\b|outburst|flare|\bTDE|tidal|light ?curve|NEOWISE|"
                        r"mid-?infrared var|IR var|echo|alert|ZTF|ATLAS|Gaia ?alert|ASAS-SN|change", re.I)
# Checks run by hand (no API access without a personal token); recorded here verbatim as reported.
MANUAL_CHECKS = [{"source": "ADS full text (manual web UI)", "date": "2026-12-17", "by": "Andrew Montague (@montnyc)",
                  "query": 'full:"ZTF21achaksc" OR full:"2021abae" OR full:"ATLAS21bmhe" OR full:"Gaia21evo" OR full:"J110516.51+323725"',
                  "result": "only the TNS discovery report", "hits": ["2021TNSTR3462....1F (ALeRCE TNS discovery report, no analysis)"],
                  "status": "not found", "control": "AT2019dsg: many hits", "control_ok": True}]
ASTRO_WORDS = re.compile(r"supernova|\bSNe?\b|transient|galax|infrared|\bdust|star|stellar|astro|ZTF|NEOWISE|WISE|tidal|AGN|"
                         r"quasar|photometr|spectr|telescope|survey", re.I)
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
CACHE = pathlib.Path()


class CheckError(RuntimeError):
    pass


def post(url, data, timeout_s, retries=3):
    last = None
    for k in range(retries):
        try:
            r = requests.post(url, data=data, headers=UA, timeout=timeout_s)
            if r.status_code == 200:
                return r.content
            last = CheckError(f"HTTP {r.status_code}: {r.text[:200]}")
        except requests.RequestException as e:
            last = e
        time.sleep(4 * (k + 1))
    raise CheckError(f"{url}: {last}")


def get(url, params, timeout_s, retries=3, pause_s=0.0):
    last = None
    for k in range(retries):
        try:
            time.sleep(pause_s)
            r = requests.get(url, params=params, headers=UA, timeout=timeout_s)
            if r.status_code == 200:
                return r.content
            last = CheckError(f"HTTP {r.status_code}: {r.text[:200]}")
        except requests.RequestException as e:
            last = e
        time.sleep(4 * (k + 1))
    raise CheckError(f"{url}: {last}")


def save(source, name, b):
    d = CACHE / source
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_bytes(b)


# ---------------------------------------------------------------- SIMBAD
def simbad(adql, tag):
    b = post(SIMBAD_TAP, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, 90)
    save("simbad_idia", tag + ".csv", b)
    if b.lstrip().startswith(b"<"):
        raise CheckError(f"SIMBAD error: {b[:400]!r}")
    return pd.read_csv(io.BytesIO(b))


def simbad_block(obj, names, tag):
    out = {}
    try:
        ids = ",".join("'" + n.replace("'", "''") + "'" for n in names)
        t = simbad(f"SELECT i.id, b.main_id, b.otype, b.oid FROM ident AS i JOIN basic AS b ON b.oid=i.oidref WHERE i.id IN ({ids})",
                   tag + "_names")
        out["names"] = {"status": "found" if len(t) else "not found", "rows": t.to_dict("records"), "queried": names}
    except CheckError as e:
        out["names"] = {"status": "could not check", "error": str(e)[:300], "queried": names}
    try:
        r = CONE_ARCSEC / 3600
        t = simbad(f"SELECT b.oid, b.main_id, b.otype, b.nbref, DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',{obj['ra']},{obj['dec']}))*3600 AS sep "
                   f"FROM basic AS b WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',{obj['ra']},{obj['dec']},{r}))=1", tag + "_cone")
        refs = []
        for oid in t.oid.tolist():
            rr = simbad(f"SELECT r.bibcode, r.title FROM has_ref AS h JOIN ref AS r ON r.oidbib=h.oidbibref WHERE h.oidref={int(oid)}",
                        f"{tag}_refs_{int(oid)}")
            for x in rr.to_dict("records"):
                x["oid"] = int(oid)
                x["flag"] = bool(FLAG_WORDS.search(str(x.get("title", ""))))
                refs.append(x)
        out["cone"] = {"status": "found" if len(t) else "not found", "radius_arcsec": CONE_ARCSEC,
                       "objects": t.drop(columns=["oid"]).to_dict("records"), "n_objects": int(len(t)),
                       "refs": refs, "n_refs": len(refs), "n_refs_flagged": sum(r["flag"] for r in refs),
                       "otypes": sorted(set(t.otype.astype(str)))}
    except CheckError as e:
        out["cone"] = {"status": "could not check", "error": str(e)[:300]}
    return out


# ---------------------------------------------------------------- VizieR
# The mirrors stop any request at about 60-100 s, which an all-catalog cone exceeds. So this runs three layers:
#  (1) the full all-catalog cone on each mirror (recorded as could-not-check when it times out or truncates),
#  (2) the same cone split into catalog-category batches (-source=<prefix>*), run in parallel,
#  (3) a curated list of variability / transient / IR catalogs, each with a positive control.
VIZ_BATCHES = ["I/*", "II/*", "III/*", "IV/*", "V/*", "VI/*", "VII/*", "VIII/*", "IX/*", "B/*",
               "J/A+A/*", "J/ApJ/*", "J/ApJS/*", "J/AJ/*", "J/MNRAS/*", "J/PASP/*", "J/PASJ/*", "J/AcA/*",
               "J/other/*", "J/A+AS/*", "J/AZh/*", "J/PAZh/*", "J/ARep/*", "J/NewA/*", "J/Ap&SS/*", "J/RMxAA/*", "J/BaltA/*"]
RRLYR = {"name": "RR Lyr", "ra": 291.36633, "dec": 42.78436}
VIZ_CURATED = [("B/vsx", "AAVSO VSX", RRLYR), ("B/gcvs", "GCVS", RRLYR), ("II/366", "ASAS-SN variable stars", RRLYR),
               ("I/358", "Gaia DR3 variability", RRLYR), ("II/328", "AllWISE", CONTROL),
               ("J/ApJS/252/32", "MIRONG mid-IR outbursts in nearby galaxies", None)]


def vizier_query(base, obj, src, timeout_s, radius=CONE_ARCSEC):
    params = {"-c": f"{obj['ra']} {obj['dec']}", "-c.rs": str(radius), "-out.max": "1", "-out.form": "mini"}
    if src:
        params["-source"] = src
    b = get(base + "/viz-bin/votable", params, timeout_s, retries=1)
    txt = b.decode("utf-8", "replace")
    errs = re.findall(r'name="Error" value="([^"]*)"', txt)
    if "QUERY_STATUS\" value=\"ERROR" in txt or [e for e in errs if e.strip()]:
        raise CheckError("VizieR error: " + "; ".join(e for e in errs if e.strip())[:300])
    if "</VOTABLE>" not in txt:
        raise CheckError(f"VizieR output truncated ({len(b)} bytes, no </VOTABLE>)")
    tables = re.findall(r'<TABLE[^>]*name="([^"]+)"', txt)
    descr = {m.group(1): m.group(2).strip() for m in
             re.finditer(r'<RESOURCE[^>]*name="([^"]+)"[^>]*>\s*<DESCRIPTION>([^<]*)</DESCRIPTION>', txt)}
    return {"tables": tables, "n_tables": len(tables), "n_rows": len(re.findall(r"<TR>", txt)), "descriptions": descr}, b


def first_mirror(obj, src, timeout_s, tag):
    errs = []
    for base in VIZIER_MIRRORS:
        try:
            rec, b = vizier_query(base, obj, src, timeout_s)
            save("vizier_mirror", f"{tag}_{re.sub(r'[^A-Za-z0-9]+', '_', src or 'ALL')}.xml", b)
            rec.update({"status": "ok", "mirror": base})
            return rec
        except CheckError as e:
            errs.append(f"{base}: {str(e)[:200]}")
    return {"status": "could not check", "errors": errs}


def vizier_all(obj, tag):
    from concurrent.futures import ThreadPoolExecutor
    res = {"radius_arcsec": CONE_ARCSEC}
    res["all_catalog_single_query"] = first_mirror(obj, None, 150, tag)
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(lambda s: (s, first_mirror(obj, s, 150, tag)), VIZ_BATCHES))
    res["batches"] = dict(out)
    ok = [s for s, r in out if r["status"] == "ok"]
    if res["all_catalog_single_query"]["status"] == "ok":
        ok_all = res["all_catalog_single_query"]
        src_sets = [ok_all]
    else:
        src_sets = []
    src_sets += [res["batches"][s] for s in ok]
    res["n_batches"] = len(VIZ_BATCHES); res["n_batches_ok"] = len(ok)
    res["batches_failed"] = [s for s in VIZ_BATCHES if s not in ok]
    tabs = sorted({t for r in src_sets for t in r["tables"]})
    descr = {}
    for r in src_sets:
        descr.update(r["descriptions"])
    res["tables_with_rows"] = tabs; res["n_tables_with_rows"] = len(tabs)
    flagged = []
    for t in tabs:
        cat = "/".join(t.split("/")[:-1]) if t.count("/") >= 2 else t
        d = (descr.get(cat, "") + " " + descr.get(t, "")).strip()
        if FLAG_WORDS.search(d):
            flagged.append({"table": t, "description": d})
    res["descriptions"] = {t: (descr.get("/".join(t.split("/")[:-1]), "") or descr.get(t, "")) for t in tabs}
    res["flagged_variability_transient_ir"] = flagged
    complete = res["all_catalog_single_query"]["status"] == "ok" or not res["batches_failed"]
    res["complete"] = complete
    res["status"] = ("found" if flagged else ("not found" if complete else "could not check (partial)"))
    return res


def failure_reasons(errs):
    """Classify recorded mirror errors (strings) into short reasons; counts per reason."""
    out = {}
    for e in errs:
        if "HTTP 504" in e:
            k = "HTTP 504 gateway timeout"
        elif "HTTP 403" in e:
            k = "HTTP 403 refused"
        elif "timed out" in e:
            k = "read timeout"
        elif "interrupted" in e:
            k = "request interrupted by the server"
        elif "not found" in e:
            k = "catalog wildcard not accepted"
        elif "truncated" in e:
            k = "output truncated"
        else:
            k = "other error"
        out[k] = out.get(k, 0) + 1
    return out


def vizier_summary(V):
    t = V["target"]
    single = failure_reasons(t["all_catalog_single_query"].get("errors", []))
    batch = failure_reasons([e for b in t["batches_failed"] for e in t["batches"][b].get("errors", [])])
    V["all_catalog_failure"] = {"single_query_reasons": single, "batch_reasons": batch,
                                "n_batches_ok": t["n_batches_ok"], "n_batches": t["n_batches"],
                                "batches_failed": t["batches_failed"]}
    if t["all_catalog_single_query"]["status"] != "ok":
        V["status"] = "could not check (mirrors failed the all-catalog query)"
    return V


def vizier_curated():
    out = []
    for src, label, ctrl in VIZ_CURATED:
        t = first_mirror(TARGET, src, 120, "cur_target")
        c = first_mirror(ctrl, src, 120, "cur_control") if ctrl else None
        c_ok = bool(c and c["status"] == "ok" and c["n_tables"] > 0)
        st = "could not check" if t["status"] != "ok" else ("found" if t["n_tables"] > 0 else "not found")
        out.append({"catalog": src, "label": label, "status": st, "target_tables": t.get("tables"), "target_errors": t.get("errors"),
                    "control": ctrl["name"] if ctrl else None, "control_ok": c_ok if ctrl else None,
                    "control_tables": c.get("tables") if c else None})
    return out


# ---------------------------------------------------------------- arXiv
def arxiv(names, tag):
    out = []
    for n in names:
        q = f'all:"{n}"'
        try:
            b = get("https://export.arxiv.org/api/query", {"search_query": q, "start": "0", "max_results": "50",
                                                            "sortBy": "submittedDate", "sortOrder": "descending"}, 60, pause_s=3.2)
            save("arxiv_api", f"{tag}_{re.sub(r'[^A-Za-z0-9]+', '_', n)}.xml", b)
            root = ET.fromstring(b)
            ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}
            tot = root.find("o:totalResults", ns)
            if tot is None:
                raise CheckError("no totalResults in arXiv response")
            ids = [e.find("a:id", ns).text for e in root.findall("a:entry", ns)]
            titles = [e.find("a:title", ns).text.strip() for e in root.findall("a:entry", ns)]
            out.append({"query": q, "status": "found" if int(tot.text) else "not found", "n": int(tot.text),
                        "ids": ids[:10], "titles": titles[:10]})
        except (CheckError, ET.ParseError) as e:
            out.append({"query": q, "status": "could not check", "error": str(e)[:300]})
    return out


# ---------------------------------------------------------------- OpenAlex
def openalex(names, tag):
    out = []
    for n in names:
        try:
            b = get("https://api.openalex.org/works", {"search": f'"{n}"', "per-page": "25"}, 60, pause_s=0.3)
            save("openalex", f"{tag}_{re.sub(r'[^A-Za-z0-9]+', '_', n)}.json", b)
            j = json.loads(b)
            c = int(j["meta"]["count"])
            res = j.get("results", [])
            titles = [str(w.get("display_name")) for w in res]
            astro = [t for t in titles if ASTRO_WORDS.search(t)]
            if c > len(res) and not astro:
                raise CheckError(f"OpenAlex: {c} hits, first {len(res)} not astronomy-relevant; remaining pages not screened")
            out.append({"query": f'"{n}"', "status": "found" if astro else "not found", "n": c,
                        "n_astronomy_relevant": len(astro), "n_irrelevant": c - len(astro),
                        "titles": titles, "ids": [w.get("id") for w in res],
                        "rule": "a hit counts only if its title matches astronomy/transient words; irrelevant hits are listed"})
        except (CheckError, KeyError, ValueError) as e:
            out.append({"query": f'"{n}"', "status": "could not check", "error": str(e)[:300]})
    return out


# ---------------------------------------------------------------- Zenodo (data and software deposits)
ZENODO_NAMES = ["AT2021abae", "AT 2021abae", "ZTF21achaksc", "ATLAS21bmhe", "Gaia21evo", "J110516.51+323725.0"]
ZENODO_CONTROL = ["AT2019dsg"]


def zenodo(names, tag):
    """found = hits.total >= 1 for the exact quoted name (same rule for the control)."""
    out = []
    for n in names:
        try:
            b = get("https://zenodo.org/api/records", {"q": f'"{n}"', "size": "1"}, 60, pause_s=1.0)
            save("zenodo", f"{tag}_{re.sub(r'[^A-Za-z0-9]+', '_', n)}.json", b)
            j = json.loads(b)
            tot = j["hits"]["total"]
            tot = int(tot["value"] if isinstance(tot, dict) else tot)
            out.append({"query": f'"{n}"', "status": "found" if tot >= 1 else "not found", "n": tot,
                        "first_title": (j["hits"]["hits"][0]["metadata"].get("title") if j["hits"]["hits"] else None)})
        except (CheckError, KeyError, ValueError, TypeError) as e:
            out.append({"query": f'"{n}"', "status": "could not check", "error": str(e)[:300]})
    return out


def zenodo_block(G):
    G["zenodo"] = {"target": zenodo(ZENODO_NAMES, "target"), "control": zenodo(ZENODO_CONTROL, "control"),
                   "rule": "found = hits.total >= 1 for the exact quoted name (zenodo.org/api/records, q=\"<name>\", size=1); "
                           "control AT2019dsg must be found by the same rule"}
    G["zenodo"]["control_ok"] = all(x["status"] == "found" for x in G["zenodo"]["control"])
    G["zenodo"]["status"] = summarize(G["zenodo"]["target"]) if G["zenodo"]["control_ok"] else "could not check (control failed)"


# ---------------------------------------------------------------- NED and Skydex (main tree + open PRs)
def ned_block(obj, tag):
    q = (f"SELECT prefname, prefphytype, ra, dec, z, n_notes, n_class FROM NEDTAP.objdir WHERE "
         f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{obj['ra']},{obj['dec']},{CONE_ARCSEC / 3600}))=1")
    try:
        b = get("https://ned.ipac.caltech.edu/tap/sync", {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, 90)
        save("ned", tag + ".csv", b)
        if b.lstrip().startswith(b"<"):
            raise CheckError(f"NED error: {b[:300]!r}")
        t = pd.read_csv(io.BytesIO(b))
        types = sorted(set(t.prefphytype.astype(str).str.strip()))
        return {"status": "found" if any(x not in ("G", "GClstr", "GGroup", "GPair", "IrS", "UvS", "RadioS") for x in types) else "not found",
                "n_objects": int(len(t)), "objects": t.to_dict("records"), "types": types}
    except (CheckError, ValueError) as e:
        return {"status": "could not check", "error": str(e)[:300]}


SKYDEX_CONE_ARCSEC = 60.0
# Fixed before any search: an object added in an open Skydex PR (name and coordinates as written in its finding file).
# If that PR is merged or closed, the open-PR control fails and the open-PR check reports "could not check (control failed)".
PR_CONTROL = {"pr": 2176, "names": ["2193239588173870464"], "ra": 319.7752846, "dec": 63.1173974}
MAIN_CONTROL = {"names": ["FRB20200511C"], "ra": None, "dec": None}
RA_DEC = re.compile(r"ra_deg:\s*([-+]?[0-9]+(?:\.[0-9]+)?)\s*\n[+ ]?\s*dec_deg:\s*([-+]?[0-9]+(?:\.[0-9]+)?)")


def skydex_search(text, names, ra, dec):
    """The one search used for the target and both controls, in main-tree files and in PR diffs alike: any name
    (case-insensitive), or any ra_deg/dec_deg pair within SKYDEX_CONE_ARCSEC of (ra, dec)."""
    name_hit = bool(re.search("|".join(re.escape(n) for n in names), text, re.I))
    near = []
    if ra is not None:
        for m in RA_DEC.finditer(text):
            r_, d_ = float(m.group(1)), float(m.group(2))
            sep = math.hypot((r_ - ra) * math.cos(math.radians(dec)), d_ - dec) * 3600
            if sep < SKYDEX_CONE_ARCSEC:
                near.append(round(sep, 2))
    return {"name_hit": name_hit, "near_arcsec": near, "hit": name_hit or bool(near)}


def skydex_main(tree, names, obj):
    import pathlib as _p
    fd = _p.Path(tree) / "findings"
    files = sorted(fd.glob("*.md"))
    if len(files) < 10:
        return {"status": "could not check", "error": f"only {len(files)} findings in {tree}"}
    hits, ctrl = [], []
    for f_ in files:
        t = f_.read_text(errors="replace")
        h = skydex_search(t, names, obj["ra"], obj["dec"])
        if h["hit"]:
            hits.append({"file": f_.name, **h})
        if skydex_search(t, MAIN_CONTROL["names"], MAIN_CONTROL["ra"], MAIN_CONTROL["dec"])["hit"]:
            ctrl.append(f_.name)
    cok = len(ctrl) > 0
    return {"status": ("found" if hits else "not found") if cok else "could not check (control failed)",
            "n_findings": len(files), "hits": hits, "control": MAIN_CONTROL, "control_hits": ctrl, "control_ok": cok,
            "rule": f"skydex_search on every findings/*.md: any name, or any ra_deg/dec_deg within {SKYDEX_CONE_ARCSEC} arcsec"}


def skydex_prs(names, obj):
    import json as _j
    prs = []
    for page in (1, 2, 3):
        b = get("https://api.github.com/repos/macrogrants/skydex/pulls", {"state": "open", "per_page": "100", "page": str(page)}, 60)
        x = _j.loads(b)
        prs += [{"number": p["number"], "title": p["title"]} for p in x]
        if len(x) < 100:
            break
    else:
        raise CheckError("more than 300 open PRs; page limit reached")
    hits, failed, ok, ctrl_hits = [], [], 0, []
    for p in prs:
        try:
            b = get(f"https://github.com/macrogrants/skydex/pull/{p['number']}.diff", {}, 60, retries=4, pause_s=1.0)
            t = b.decode("utf-8", "replace")
            if "diff --git" not in t:
                raise CheckError("no diff header")
            ok += 1
            h = skydex_search(t, names, obj["ra"], obj["dec"])
            if h["hit"]:
                hits.append({**p, **h})
            if skydex_search(t, PR_CONTROL["names"], PR_CONTROL["ra"], PR_CONTROL["dec"])["hit"]:
                ctrl_hits.append(p["number"])
        except CheckError as e:
            failed.append({"number": p["number"], "error": str(e)[:120]})
    ctrl = {**PR_CONTROL, "found": len(ctrl_hits) > 0, "found_in_prs": ctrl_hits}
    cok = ctrl["found"]
    st = ("found" if hits else ("not found" if not failed else "could not check (partial)")) if cok else "could not check (control failed)"
    return {"status": st, "n_open_prs": len(prs), "n_diffs_read": ok, "failed": failed, "hits": hits, "control": ctrl, "control_ok": cok,
            "rule": f"skydex_search on every open PR diff (any name, or any ra_deg/dec_deg within {SKYDEX_CONE_ARCSEC} arcsec); "
                    "control = a fixed object from an open PR, searched with the same function"}


# ---------------------------------------------------------------- round 4: NED names, IR-transient catalogs, TNS, records
AGN_WORDS = re.compile(r"\bAGNs?\b|active galactic|Seyfert|quasar|QSO", re.I)
IR_CATALOGS = [  # (VizieR id or None, label, paper)
    ("J/ApJS/241/38", "Szalai et al. 2019 Spitzer SNe", "Szalai et al. 2019, ApJS 241, 38"),
    ("J/ApJS/252/32", "MIRONG (Jiang et al. 2021) mid-IR outbursts in nearby galaxies", "Jiang et al. 2021, ApJS 252, 32"),
    (None, "WISE Transient Pipeline (WTP) IR TDEs", "Masterson et al. 2024 (arXiv:2401.01403)"),
    (None, "BTS SNe Ia-CSM with NEOWISE", "Sharma et al. 2023, ApJ (doi:10.3847/1538-4357/acbc16; arXiv:2301.04637)"),
    (None, "Fox et al. 2011 Spitzer SNe IIn", "Fox et al. 2011, ApJ 741, 7"),
    (None, "Fox et al. 2013 WISE/Spitzer SNe IIn", "Fox et al. 2013, AJ 146, 2"),
    (None, "Tinyanont et al. 2016 SPIRITS SNe", "Tinyanont et al. 2016, ApJ 833, 231"),
    (None, "Sun et al. 2022 mid-IR SLSNe", "Sun et al. 2022, MNRAS (doi:10.1093/mnras/stac1121; arXiv:2204.09419)")]
NOT_IN_VIZIER_VOLUMES = {"Fox et al. 2011, ApJ 741, 7": "J/ApJ/741/*", "Fox et al. 2013, AJ 146, 2": "J/AJ/146/*",
                         "Tinyanont et al. 2016, ApJ 833, 231": "J/ApJ/833/*"}


def ned_names(names):
    out = []
    for n_ in names:
        try:
            b = post("https://ned.ipac.caltech.edu/srs/ObjectLookup", {"json": json.dumps({"name": {"v": n_}})}, 60)
            j = json.loads(b)
            pref = j.get("Preferred") or {}
            out.append({"name": n_, "result_code": j.get("ResultCode"), "resolved": j.get("ResultCode") == 3,
                        "preferred": pref.get("Name"), "type": (pref.get("ObjType") or {}).get("Value")})
        except (CheckError, ValueError) as e:
            out.append({"name": n_, "status": "could not check", "error": str(e)[:200]})
    return out


def viz_rows(cat, ra, dec, radius):
    errs = []
    for base in VIZIER_MIRRORS:
        try:
            b = get(base + "/viz-bin/asu-tsv", {"-c": f"{ra} {dec}", "-c.rs": str(radius), "-out.max": "50", "-source": cat}, 120, retries=2)
            t = b.decode("utf-8", "replace")
            if "not found" in t[:4000] and "Table or Catalog" in t[:4000]:
                raise CheckError("catalog not found on mirror")
            if not t.startswith("#"):
                raise CheckError("unexpected reply")
            lines = [l for l in t.splitlines() if l and not l.startswith("#")]
            n = max(len(lines) - 3, 0)  # header, units, dashes
            return {"n_rows": n, "mirror": base}
        except CheckError as e:
            errs.append(f"{base}: {str(e)[:150]}")
    return {"status": "could not check", "errors": errs}


def ir_catalogs():
    out = []
    for cat, label, paper in IR_CATALOGS:
        if cat is None and paper not in NOT_IN_VIZIER_VOLUMES:
            out.append({"catalog": None, "label": label, "paper": paper, "status": "could not check",
                        "reason": "journal volume not confirmed, so its VizieR id could not be identified (CDS search offline)"})
            continue
        if cat is None:
            vol = NOT_IN_VIZIER_VOLUMES[paper]
            ok = None
            for base in VIZIER_MIRRORS:
                try:
                    b = get(base + "/viz-bin/votable", {"-meta": "", "-out.max": "1", "-source": vol}, 120, retries=1)
                    num = paper.split(",")[-1].strip()
                    pref = vol[:-1] + num + "/"
                    names = re.findall(r'name="([^"]+)"', b.decode("utf-8", "replace"))
                    ok = {"volume": vol, "n_tables_in_volume": len(names), "article_present": any(x.startswith(pref) for x in names), "mirror": base}
                    break
                except CheckError:
                    continue
            out.append({"catalog": None, "label": label, "paper": paper, "status": "not in VizieR" if ok and not ok["article_present"]
                        else ("could not check" if not ok else "listed; query by id"), "volume_check": ok})
            continue
        # positive control: the catalog's own first position, queried with the same cone and found-rule
        ctl = None
        for base in VIZIER_MIRRORS:
            try:
                b = get(base + "/viz-bin/asu-tsv", {"-source": cat, "-out.max": "1", "-out.add": "_RAJ,_DEJ", "-oc.form": "d"}, 120, retries=1)
                l_ = [l for l in b.decode("utf-8", "replace").splitlines() if l and not l.startswith("#")]
                ctl = (float(l_[3].split("\t")[0]), float(l_[3].split("\t")[1]))
                break
            except (CheckError, ValueError, IndexError):
                continue
        tq = viz_rows(cat, TARGET["ra"], TARGET["dec"], CONE_ARCSEC)
        cq = viz_rows(cat, ctl[0], ctl[1], CONE_ARCSEC) if ctl else {"status": "could not check", "errors": ["no control position"]}
        found = lambda q: q.get("n_rows", 0) > 0
        cok = found(cq)
        st = ("could not check" if "n_rows" not in tq else ("found" if found(tq) else "not found")) if cok else "could not check (control failed)"
        out.append({"catalog": cat, "label": label, "paper": paper, "target": tq, "control_position": ctl, "control": cq,
                    "control_ok": cok, "status": st, "rule": f"found = at least one row within {CONE_ARCSEC} arcsec (same rule for the control)"})
    return out


def tns_page(obj_name):
    b = get(f"https://www.wis-tns.org/object/{obj_name}", {}, 60, retries=2)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace")))
    i = t.find("Classification Reports")
    seg = t[i:i + 200] if i >= 0 else ""
    j = t.find("Spectra")
    return {"classification_reports_no_data": "No Data" in seg[:60], "spectra_no_data": "No Data" in t[j:j + 60] if j >= 0 else None,
            "bytes": len(b), "astronotes_note": "AstroNotes are not parsed here; they are covered only by the manual ADS full-text search"}



def simbad_status(G):
    st, ct = G["simbad"]["target"], G["simbad"]["control"]
    ctrl_ok = ct["names"]["status"] == "found" and ct["cone"]["status"] == "found"
    tgt_transient = (st["names"]["status"] == "found") or (st["cone"].get("n_refs_flagged", 0) > 0) or \
                    any(o not in ("G", "GiC", "GiG", "GiP") for o in st["cone"].get("otypes", []))
    G["simbad"]["control_ok"] = ctrl_ok
    G["simbad"]["status"] = ("could not check" if "could not check" in (st["names"]["status"], st["cone"]["status"]) or not ctrl_ok
                             else ("found" if tgt_transient else "not found"))
    G["simbad"]["rule"] = ("found = any alias resolves, or any object in the cone has a non-galaxy otype, or any reference "
                           "title of a cone object matches variability/transient words")


def ned_names_block(G):
    tn = ned_names(NAMES); cn = ned_names(CONTROL["names"])
    G["ned_names"] = {"target": tn, "control": cn, "rule": "found = any alias resolves in NED ObjectLookup (ResultCode 3)",
                      "control_ok": any(x.get("resolved") for x in cn)}
    G["ned_names"]["status"] = ("could not check" if any("status" in x for x in tn) else
                                ("found" if any(x.get("resolved") for x in tn) else "not found")) if G["ned_names"]["control_ok"] \
        else "could not check (control failed)"
    G["ned"] = {"status": G["ned_names"]["status"], "control_ok": G["ned_names"]["control_ok"], "test": "ned_names"}


def tns_block(G):
    try:
        G["tns"] = {"target": tns_page("2021abae"), "control": tns_page("2019dsg")}
        G["tns"]["control_ok"] = not G["tns"]["control"]["classification_reports_no_data"]
        G["tns"]["status"] = ("not found" if G["tns"]["target"]["classification_reports_no_data"] and G["tns"]["target"]["spectra_no_data"]
                              else "found") if G["tns"]["control_ok"] else "could not check (control failed)"
        G["tns"]["rule"] = "found = the TNS page lists a classification report or a spectrum (control: AT2019dsg is classified)"
    except CheckError as e:
        G["tns"] = {"status": "could not check", "error": str(e)[:200]}


FINAL_SOURCES = ("simbad", "arxiv", "openalex", "zenodo", "vizier", "ned", "skydex_main", "skydex_prs", "tns")


def final_run(G, tree):
    """Re-run every live source except the VizieR all-catalog and IR-catalog queries, which keep their own dates."""
    G["vizier_and_ir_catalogs_utc"] = G.get("vizier_and_ir_catalogs_utc") or G["utc"]
    G["simbad"] = {"mirror": SIMBAD_TAP, "target": simbad_block(TARGET, NAMES, "target"), "control": simbad_block(CONTROL, CONTROL["names"], "control")}
    simbad_status(G)
    cone = G["simbad"]["target"]["cone"]
    for r_ in cone.get("refs", []):
        r_["flag_agn"] = bool(AGN_WORDS.search(str(r_.get("title", ""))))
    cone["n_refs_flagged_agn"] = sum(r_["flag_agn"] for r_ in cone.get("refs", []))
    G["simbad"]["agn_note"] = "references with AGN words are host context (see Toba 2014 in results.json), not transient reports"
    G["arxiv"] = {"target": arxiv(LIT_NAMES, "target"), "control": arxiv(CONTROL["lit_names"], "control")}
    G["arxiv"]["control_ok"] = all(x["status"] == "found" for x in G["arxiv"]["control"])
    G["arxiv"]["status"] = summarize(G["arxiv"]["target"]) if G["arxiv"]["control_ok"] else "could not check (control failed)"
    G["openalex"] = {"target": openalex(LIT_NAMES, "target"), "control": openalex(CONTROL["lit_names"], "control")}
    G["openalex"]["control_ok"] = all(x["status"] == "found" for x in G["openalex"]["control"])
    G["openalex"]["status"] = summarize(G["openalex"]["target"]) if G["openalex"]["control_ok"] else "could not check (control failed)"
    zenodo_block(G)
    ned_names_block(G)
    G["ned_cone_context"] = {"target": ned_block(TARGET, "target"), "control": ned_block(CONTROL, "control"), "control_ok": False,
                             "note": "the NED cone only shows the host galaxy (type G); its control cannot fail, so it is context only"}
    tns_block(G)
    nm = LIT_NAMES + ["2021abae"]
    G["skydex_main"] = skydex_main(tree, nm, TARGET) if tree else {"status": "could not check", "error": "no tree"}
    try:
        G["skydex_prs"] = skydex_prs(nm, TARGET)
    except CheckError as e:
        G["skydex_prs"] = {"status": "could not check", "error": str(e)[:300]}
    G["not_checked"] = [({**x, "status": "replaced by mirrors"} if x["source"].startswith("CDS") else x) for x in G["not_checked"]
                        if not x["source"].startswith("ExoFOP")]
    G["not_checked"].append({"source": "ExoFOP", "reason": "ExoFOP lists TESS exoplanet candidates; it does not cover extragalactic transients",
                             "status": "not applicable (TESS exoplanet candidates)"})
    G["earlier_checks"] = [({**x, "status": "searched, no control"} if x["source"].startswith("GitHub") else x) for x in G["earlier_checks"]]
    G["date"] = time.strftime("%Y-%m-%d", time.gmtime()); G["date_local"] = time.strftime("%Y-%m-%d")
    G["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    G["closed"] = {s_: G[s_]["status"] == "not found" for s_ in FINAL_SOURCES}
    G["any_found"] = any(G[s_]["status"] == "found" for s_ in FINAL_SOURCES) or G["ir_catalogs_status"] == "found"
    G["any_found_rule"] = "any of FINAL_SOURCES has status found, or any queried IR catalog has a row"


def summarize(items):
    st = [x["status"] for x in items]
    if any(s == "could not check" for s in st):
        return "could not check (partial)" if any(s != "could not check" for s in st) else "could not check"
    return "found" if any(s == "found" for s in st) else "not found"


def main():
    global CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(pathlib.Path.home() / ".cache" / "at2021abae-gate0"))
    ap.add_argument("--skip-vizier", action="store_true")
    ap.add_argument("--refresh-manual", action="store_true", help="only rewrite manual_checks/not_checked in an existing gate0.json")
    ap.add_argument("--only-openalex", action="store_true", help="re-run only the OpenAlex block and merge into an existing gate0.json")
    ap.add_argument("--only-extra", action="store_true", help="run only NED and Skydex (main tree + open PRs) and merge into gate0.json")
    ap.add_argument("--only-r4", action="store_true", help="round 4: NED name lookup, IR-transient catalogs, TNS, SIMBAD AGN flags, records")
    ap.add_argument("--final", action="store_true", help="re-run every live source except VizieR and the IR catalogs (kept with their date)")
    ap.add_argument("--skydex-tree", default=None, help="path to an extracted Skydex origin/main tree (for the main-branch check)")
    a = ap.parse_args()
    if a.refresh_manual:
        G = json.loads((SCRIPT_DIR / "gate0.json").read_text())
        G["manual_checks"] = MANUAL_CHECKS
        import datetime as _dt
        G["date_local"] = _dt.datetime.fromisoformat(G["utc"].replace("Z", "+00:00")).astimezone().date().isoformat()
        G["not_checked"] = [x for x in G["not_checked"] if not x["source"].startswith("ADS")]
        if "vizier" in G:
            vizier_summary(G["vizier"])
            G["not_checked"] = [x for x in G["not_checked"] if not x["source"].startswith("VizieR all-catalog")]
            if G["vizier"]["target"]["all_catalog_single_query"]["status"] != "ok":
                G["not_checked"].append({"source": "VizieR all-catalog cone", "reason": "CDS offline; both mirrors failed it",
                                         "observed": G["vizier"]["all_catalog_failure"]})
        (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
        print("manual checks refreshed")
        return
    CACHE = pathlib.Path(a.cache).expanduser() / time.strftime("%Y%m%dT%H%M%S")
    if a.final:
        G = json.loads((SCRIPT_DIR / "gate0.json").read_text())
        final_run(G, a.skydex_tree)
        (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
        print({s_: G[s_]["status"] for s_ in FINAL_SOURCES}, "any_found", G["any_found"])
        return
    if a.only_r4:
        G = json.loads((SCRIPT_DIR / "gate0.json").read_text())
        tn = ned_names(NAMES); cn = ned_names(CONTROL["names"])
        G["ned_names"] = {"target": tn, "control": cn, "rule": "found = any alias resolves in NED ObjectLookup (ResultCode 3)",
                          "control_ok": any(x.get("resolved") for x in cn)}
        G["ned_names"]["status"] = ("could not check" if any("status" in x for x in tn) else
                                    ("found" if any(x.get("resolved") for x in tn) else "not found")) if G["ned_names"]["control_ok"] \
            else "could not check (control failed)"
        cone = G.get("ned_cone_context") or {k: v for k, v in G["ned"].items() if k in ("target", "control")}
        G["ned_cone_context"] = {**cone, "control_ok": False,
                                 "note": "the NED cone only shows the host galaxy (type G); its control cannot fail, so it is context only"}
        G["ned"] = {"status": G["ned_names"]["status"], "control_ok": G["ned_names"]["control_ok"], "test": "ned_names"}
        G["ir_catalogs"] = ir_catalogs()
        q_ = [x for x in G["ir_catalogs"] if x["catalog"]]
        G["ir_catalogs_status"] = ("found" if any(x["status"] == "found" for x in q_) else
                                   ("not found" if all(x["status"] == "not found" for x in q_) else "could not check (partial)"))
        try:
            G["tns"] = {"target": tns_page("2021abae"), "control": tns_page("2019dsg")}
            G["tns"]["control_ok"] = not G["tns"]["control"]["classification_reports_no_data"]
            G["tns"]["status"] = ("not found" if G["tns"]["target"]["classification_reports_no_data"] and G["tns"]["target"]["spectra_no_data"]
                                  else "found") if G["tns"]["control_ok"] else "could not check (control failed)"
            G["tns"]["rule"] = "found = the TNS page lists a classification report or a spectrum (control: AT2019dsg is classified)"
        except CheckError as e:
            G["tns"] = {"status": "could not check", "error": str(e)[:200]}
        cone = G["simbad"]["target"]["cone"]
        for r_ in cone.get("refs", []):
            r_["flag_agn"] = bool(AGN_WORDS.search(str(r_.get("title", ""))))
        cone["n_refs_flagged_agn"] = sum(r_["flag_agn"] for r_ in cone.get("refs", []))
        G["simbad"]["agn_note"] = "references with AGN words are host context (see Toba 2014 in results.json), not transient reports"
        G["earlier_checks"] = [
            {"source": "GitHub code search (gh CLI, authenticated, by the author)", "date": "2026-12-17",
             "result": "only optical metadata dumps (ALeRCE discovery CSVs, ZTF ID lists, Open Supernova Catalog JSON); no IR analysis"},
            {"source": "Published WISE transient tables (Masterson+2024 WTP, MIRONG I and II, BTS Ia-CSM, NEOWISE SN papers)", "date": "2026-12-17",
             "result": "not found by name or position in the tables read"}]
        G["r4_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        srcs = [s_ for s_ in ("simbad", "arxiv", "openalex", "vizier", "ned", "skydex_main", "skydex_prs", "tns") if s_ in G]
        G["closed"] = {s_: G[s_]["status"] == "not found" for s_ in srcs}
        G["any_found"] = any(G[s_]["status"] == "found" for s_ in srcs) or G["ir_catalogs_status"] == "found"
        (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
        print({s_: G[s_]["status"] for s_ in srcs}, G["ir_catalogs_status"])
        return
    if a.only_extra:
        G = json.loads((SCRIPT_DIR / "gate0.json").read_text())
        G["ned_cone_context"] = {"target": ned_block(TARGET, "target"), "control": ned_block(CONTROL, "control"), "control_ok": False}
        nm = LIT_NAMES + ["2021abae"]
        G["skydex_main"] = skydex_main(a.skydex_tree, nm, TARGET) if a.skydex_tree else {"status": "could not check", "error": "no tree"}
        try:
            G["skydex_prs"] = skydex_prs(nm, TARGET)
        except CheckError as e:
            G["skydex_prs"] = {"status": "could not check", "error": str(e)[:300]}
        G["extra_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        srcs = [s_ for s_ in ("simbad", "arxiv", "openalex", "vizier", "ned", "skydex_main", "skydex_prs") if s_ in G]
        G["closed"] = {s_: G[s_]["status"] == "not found" for s_ in srcs}
        G["any_found"] = any(G[s_]["status"] == "found" for s_ in srcs)
        (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
        print({s_: G[s_]["status"] for s_ in srcs})
        return
    if a.only_openalex:
        G = json.loads((SCRIPT_DIR / "gate0.json").read_text())
        G["openalex"] = {"target": openalex(LIT_NAMES, "target"), "control": openalex(CONTROL["lit_names"], "control"),
                         "rerun_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        G["openalex"]["control_ok"] = all(x["status"] == "found" for x in G["openalex"]["control"])
        G["openalex"]["status"] = summarize(G["openalex"]["target"]) if G["openalex"]["control_ok"] else "could not check (control failed)"
        srcs = [s_ for s_ in ("simbad", "arxiv", "openalex", "vizier") if s_ in G]
        G["closed"] = {s_: G[s_]["status"] == "not found" for s_ in srcs}
        G["any_found"] = any(G[s_]["status"] == "found" for s_ in srcs)
        (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
        print({s_: G[s_]["status"] for s_ in srcs})
        return
    G = {"date": time.strftime("%Y-%m-%d", time.gmtime()), "date_local": time.strftime("%Y-%m-%d"),
         "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "target": TARGET, "control": {k: v for k, v in CONTROL.items()}, "cone_arcsec": CONE_ARCSEC,
         "manual_checks": MANUAL_CHECKS,
         "not_checked": [{"source": "CDS Strasbourg native services", "reason": "unreachable on the run date; mirrors used"}]}
    G["simbad"] = {"mirror": SIMBAD_TAP, "target": simbad_block(TARGET, NAMES, "target"),
                   "control": simbad_block(CONTROL, CONTROL["names"], "control")}
    st, ct = G["simbad"]["target"], G["simbad"]["control"]
    ctrl_ok = ct["names"]["status"] == "found" and ct["cone"]["status"] == "found"
    tgt_transient = (st["names"]["status"] == "found") or (st["cone"].get("n_refs_flagged", 0) > 0) or \
                    any(o not in ("G", "GiC", "GiG", "GiP") for o in st["cone"].get("otypes", []))
    if "could not check" in (st["names"]["status"], st["cone"]["status"]) or not ctrl_ok:
        G["simbad"]["status"] = "could not check"
    else:
        G["simbad"]["status"] = "found" if tgt_transient else "not found"
    G["simbad"]["control_ok"] = ctrl_ok
    G["simbad"]["rule"] = ("found = any alias resolves, or any object in the cone has a non-galaxy otype, or any reference "
                           "title of a cone object matches variability/transient words")
    if not a.skip_vizier:
        G["vizier"] = {"mirrors": VIZIER_MIRRORS, "target": vizier_all(TARGET, "target"), "control": vizier_all(CONTROL, "control"),
                       "curated": vizier_curated()}
        vc, vt = G["vizier"]["control"], G["vizier"]["target"]
        G["vizier"]["control_ok"] = vc["n_tables_with_rows"] > 0
        G["vizier"]["status"] = vt["status"] if G["vizier"]["control_ok"] else "could not check (control failed)"
        cur = G["vizier"]["curated"]
        vizier_summary(G["vizier"])
        if G["vizier"]["target"]["all_catalog_single_query"]["status"] != "ok":
            G["not_checked"].append({"source": "VizieR all-catalog cone", "reason": "CDS offline; both mirrors failed it",
                                     "observed": G["vizier"]["all_catalog_failure"]})
        G["vizier"]["curated_status"] = ("found" if any(x["status"] == "found" and x["catalog"] != "II/328" for x in cur) else
                                         ("not found" if all(x["status"] == "not found" or x["catalog"] == "II/328" for x in cur)
                                          and all(x["control_ok"] is not False for x in cur) else "could not check (partial)"))
    G["arxiv"] = {"target": arxiv(LIT_NAMES, "target"), "control": arxiv(CONTROL["lit_names"], "control")}
    G["arxiv"]["control_ok"] = all(x["status"] == "found" for x in G["arxiv"]["control"])
    G["arxiv"]["status"] = summarize(G["arxiv"]["target"]) if G["arxiv"]["control_ok"] else "could not check (control failed)"
    G["openalex"] = {"target": openalex(LIT_NAMES, "target"), "control": openalex(CONTROL["lit_names"], "control")}
    G["openalex"]["control_ok"] = all(x["status"] == "found" for x in G["openalex"]["control"])
    G["openalex"]["status"] = summarize(G["openalex"]["target"]) if G["openalex"]["control_ok"] else "could not check (control failed)"
    srcs = ["simbad", "arxiv", "openalex"] + ([] if a.skip_vizier else ["vizier"])
    G["closed"] = {s: G[s]["status"] == "not found" for s in srcs}
    G["any_found"] = any(G[s]["status"] == "found" for s in srcs)
    (SCRIPT_DIR / "gate0.json").write_text(json.dumps(G, indent=1, default=str))
    print({s: G[s]["status"] for s in srcs})


if __name__ == "__main__":
    main()
