"""D10 helpers: Data Lab direct-SQL client (anonymous), geometry. numpy/requests only."""
import csv, io, math, time, requests
UA = "python-astro-client"
DL = "https://datalab.noirlab.edu/query/query"
HDR = {"User-Agent": UA, "X-DL-AuthToken": "anonymous.0.0.anon_access",
       "X-DL-TimeoutRequest": "600", "X-DL-ClientVersion": "2.20.1"}
EPOCH0 = 57170.0   # MJD of CatWISE2020 ra_pm/dec_pm

def dlq(sql, timeout=620, tries=7):
    """Return (status, rows). Errors are never an empty result."""
    last = ""
    for i in range(tries):
        try:
            r = requests.post(DL, data={"sql": sql, "ofmt": "csv", "out": "None", "async": "False"}, headers=HDR, timeout=timeout)
            t = r.text
            if r.status_code == 200 and not t.startswith("Error") and not t.lstrip().startswith("<"):
                return "ok", list(csv.DictReader(io.StringIO(t)))
            last = "HTTP %d %s" % (r.status_code, t[:200].replace("\n", " "))
        except Exception as e:
            last = "%s %s" % (type(e).__name__, str(e)[:150])
        time.sleep(45 * (i + 1))
    return "error: " + last, []

def fl(x):
    try:
        v = float(x); return v if v == v else None
    except Exception:
        return None

def sep(ra1, dec1, ra2, dec2):
    d1, d2 = math.radians(dec1), math.radians(dec2); dra = math.radians(ra1 - ra2)
    a = math.sin((d1 - d2) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(dra / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0

def prop(ra, dec, pmra, pmdec, mjd_from, mjd_to):
    """pm in arcsec/yr (pmra includes cos dec)."""
    dt = (mjd_to - mjd_from) / 365.25
    return ra + pmra * dt / 3600.0 / math.cos(math.radians(dec)), dec + pmdec * dt / 3600.0

def offs(ra1, dec1, ra0, dec0):
    """(dE, dN) arcsec of 1 relative to 0."""
    return ((ra1 - ra0 + 540) % 360 - 180) * 3600.0 * math.cos(math.radians(dec0)), (dec1 - dec0) * 3600.0

# aliases used by litlists.py (literature-list matcher written for the earlier CatWISE cold-dwarf search)
sep_arcsec = sep
def track(ra0, dec0, pmra, pmdec, mjd):
    return prop(ra0, dec0, pmra, pmdec, EPOCH0, mjd)
