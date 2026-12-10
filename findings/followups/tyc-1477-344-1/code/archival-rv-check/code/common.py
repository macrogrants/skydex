"""Shared helpers: TAP sync queries with plain requests (no astropy needed)."""
import requests, io, csv, time, sys, json, warnings
warnings.filterwarnings("ignore")
UA = {"User-Agent": "archival-rv-check/1.0 (python-requests)"}

TARGETS = {
 "hd-241325":                      dict(ra=77.9225485639441, dec=31.645203318443578, gaia=180549365585406848),
 "gaia-bh-4041396":                dict(ra=265.862, dec=-34.6132, gaia=4041396206419566464),
 "tyc-5538-1204-1":                dict(ra=192.19809, dec=-11.49642, gaia=3529644118588281344),
 "gaia-dr4-5805568321200905728":   dict(ra=249.0200447, dec=-73.6468471, gaia=5805568321200905728),
 "tyc-1477-344-1":                 dict(ra=219.12307, dec=15.95801, gaia=1234430539252391168),
 "desi-2305843022006328308":       dict(ra=180.1961692, dec=78.7947139, gaia=1717410430709663616),
}
# Known spectroscopic binaries used as positive controls
CONTROLS = {
 "Gaia BH1":   dict(ra=262.17120, dec=-0.58109, gaia=4373465352415301632),
 "Gaia BH2":   dict(ra=207.56972, dec=-59.23901, gaia=5870569352746779008),
 "Gaia BH3":   dict(ra=294.82785, dec=14.93092, gaia=4318465066420528000),
 "2M05215658+4359220": dict(ra=80.48579, dec=43.98945, gaia=207628584632757632),
 # Gaia DR3 NSS SB1 (P=4.596 d, K=32.2 km/s) with six RAVE DR6 epochs: control for RAVE
 "RAVE-SB1 G3530821802917546496": dict(ra=191.2754118645626, dec=-9.626295079212095, gaia=3530821802917546496),
 # SDSS J121258.25-012310.1, eclipsing WD+dM binary with SDSS optical spectra: control for SDSS optical
 "SDSS J1212-0123": dict(ra=183.24271, dec=-1.38614, gaia=0),
}

def tap(url, adql, fmt="csv", timeout=180, lang="ADQL", extra=None):
    """Synchronous TAP query. Returns (status, rows:list[dict]) ; status 'OK' or 'FAIL: ...'."""
    data = {"REQUEST": "doQuery", "LANG": lang, "FORMAT": fmt, "QUERY": adql}
    if extra: data.update(extra)
    try:
        r = requests.post(url.rstrip("/") + "/sync", data=data, headers=UA, timeout=timeout)
    except Exception as e:
        return "FAIL: %s" % type(e).__name__ + " " + str(e)[:150], []
    if r.status_code != 200:
        return "FAIL: HTTP %d %s" % (r.status_code, r.text[:300].replace("\n", " ")), []
    txt = r.text
    if txt.lstrip().startswith("<"):
        return "FAIL: non-CSV response " + txt[:300].replace("\n", " "), []
    rows = list(csv.DictReader(io.StringIO(txt)))
    return "OK", rows

def show(tag, status, rows, cols=None, maxrows=40):
    print("## %s -> %s, %d rows" % (tag, status, len(rows)))
    for r in rows[:maxrows]:
        if cols: r = {k: r.get(k) for k in cols}
        print("   ", json.dumps(r))
    sys.stdout.flush()

import xml.etree.ElementTree as ET
def votable_rows(text):
    """Minimal VOTable TABLEDATA parser -> list of dicts (first TABLE)."""
    root = ET.fromstring(text)
    def strip(t): return t.split('}')[-1]
    fields, rows = [], []
    for el in root.iter():
        tg = strip(el.tag)
        if tg == "FIELD": fields.append(el.attrib.get("name") or el.attrib.get("ID"))
        elif tg == "TR":
            vals = [(td.text or "").strip() for td in el if strip(td.tag) == "TD"]
            rows.append(dict(zip(fields, vals)))
    infos = [(el.attrib.get("name"), el.attrib.get("value")) for el in root.iter() if strip(el.tag) == "INFO"]
    return fields, rows, infos

def lamost_cone(release, ra, dec, sr_arcsec=3.0, med=False):
    svc = "medvoservice" if med else "voservice"
    u = f"https://www.lamost.org/{release}/{svc}/conesearch?ra={ra}&dec={dec}&sr={sr_arcsec/3600.0:.6f}"
    try:
        r = requests.get(u, headers=UA, timeout=90)
    except Exception as e:
        return "FAIL: " + str(e)[:120], [], u
    if r.status_code != 200 or "VOTABLE" not in r.text[:300]:
        return f"FAIL: HTTP {r.status_code} {r.text[:120]!r}", [], u
    try:
        f, rows, infos = votable_rows(r.text)
    except Exception as e:
        return "FAIL: parse " + str(e)[:100], [], u
    err = [v for k, v in infos if k and k.upper() in ("ERROR", "QUERY_STATUS") and v and v.upper() not in ("OK",)]
    return ("OK" if not err else "FAIL: " + str(err)), rows, u

def skyserver(dr, sql, timeout=60, tries=3):
    u = f"https://skyserver.sdss.org/{dr}/SkyServerWS/SearchTools/SqlSearch"
    last = ""
    for i in range(tries):
        try:
            r = requests.get(u, params={"cmd": sql, "format": "csv"}, headers=UA, timeout=timeout)
            if r.status_code == 200 and r.text.startswith("#Table1"):
                body = r.text.split("\n", 1)[1]
                return "OK", list(csv.DictReader(io.StringIO(body)))
            last = f"HTTP {r.status_code} {r.text[:200]!r}"
            if r.status_code == 200 and "No objects have been found" in r.text: return "OK", []
        except Exception as e:
            last = type(e).__name__ + " " + str(e)[:100]
        time.sleep(3)
    return "FAIL: " + last, []
