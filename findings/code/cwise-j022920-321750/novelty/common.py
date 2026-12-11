"""Shared helpers for the novelty audit. Standard library only."""
import csv, io, json, math, os, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (generic research client)"
HERE = os.path.dirname(os.path.abspath(__file__))
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"      # Strasbourg was down on 2026-12-10 UTC
IRSA_TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
VIZIER = "http://vizier.idia.ac.za/viz-bin/asu-tsv"                 # mirror; CDS Strasbourg was down
VIZIER_MIRRORS = ["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", "http://vizier.idia.ac.za/viz-bin/asu-tsv"]

def vizier(params, timeout=75, rounds=2, pause=3.0):
    """Ask the mirrors in turn. Return (status, text, mirror). An answer counts only if it is a VizieR answer
    without a database error; the caller checks the cone echo."""
    last = ""
    for i in range(rounds):
        for m in VIZIER_MIRRORS:
            st, txt = http(m, params, timeout=timeout, tries=1, pause=0)
            if st == "ok" and ("not currently reachable" in txt or "VOTable Error" in txt):
                st = "error: mirror database not reachable"
            if st == "ok" and "#INFO" not in txt:
                st = "error: not a VizieR answer"
            if st == "ok":
                return "ok", txt, m.split("/")[2]
            last = "%s (%s)" % (st, m.split("/")[2])
            time.sleep(pause)
    return last, "", ""

def http(url, data=None, timeout=90, tries=3, pause=3.0):
    """Return (status, text). status is 'ok' or 'error: ...'. Never raises."""
    last = ""
    for i in range(tries):
        try:
            body = urllib.parse.urlencode(data).encode() if data else None
            req = urllib.request.Request(url, data=body, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                txt = r.read().decode("utf-8", "replace")
            if txt.strip() == "":
                last = "empty body"
            elif "<title>Page unavailable" in txt:
                last = "CDS page unavailable"
            else:
                return "ok", txt
        except Exception as e:  # noqa
            last = "%s: %s" % (type(e).__name__, e)
        time.sleep(pause * (i + 1))
    return "error: " + last, ""

def sep_arcsec(ra1, dec1, ra2, dec2):
    d1, d2 = math.radians(dec1), math.radians(dec2)
    dra = math.radians(ra1 - ra2)
    a = math.sin((d1 - d2) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(dra / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0

def track(obj, epoch):
    """Position (deg) of obj at a Julian-year epoch from its reference position and proper motion."""
    dt = epoch - obj["epoch0"]
    dec = obj["dec0"] + obj["pmdec"] * dt / 3600.0
    ra = obj["ra0"] + obj["pmra"] * dt / 3600.0 / math.cos(math.radians(obj["dec0"]))
    return ra, dec

def min_track_sep(obj, ra, dec, e1=1995.0, e2=2026.9, step=0.25):
    """Smallest separation between (ra,dec) and the object's track between epochs e1 and e2."""
    best = (1e9, None)
    e = e1
    while e <= e2 + 1e-9:
        r, d = track(obj, e)
        s = sep_arcsec(ra, dec, r, d)
        if s < best[0]:
            best = (s, e)
        e += step
    return best

def load_objects():
    return json.load(open(os.path.join(HERE, "objects.json")))
