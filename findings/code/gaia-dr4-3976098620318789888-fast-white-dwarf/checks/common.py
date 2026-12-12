"""Shared helpers for the halo white dwarf checks.

Everything here is read-only and anonymous: public archive queries with a
generic client name, a small on-disk cache, and the kinematics used by every
check. No path, account or token is stored in any output.
"""
import hashlib
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "halo-wd-checks/1.0 (anonymous research audit)"}
K = 4.740470463533  # km/s per (mas/yr x kpc)

# name, Gaia DR4 source_id. Astrometry is always read from the archive, never typed in.
TARGETS = [
    ("WD1", 3757501346346401664),
    ("WD2", 3976098620318789888),
    ("WD3", 5175101619318967424),
    ("WD4", 6225158760266652416),
    ("WD5", 5042336140021918464),
]

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_MIRRORS = [
    "https://vizier.idia.ac.za",
    "https://vizier.cfa.harvard.edu",
    "https://vizier.cds.unistra.fr",
]
SIMBAD_MIRRORS = [
    "https://simbad.harvard.edu/simbad/sim-tap/sync",
    "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",
    "https://simbad.cds.unistra.fr/simbad/sim-tap/sync",
]


def http(url, data=None, timeout=90, tries=3, pause=4.0, headers=None):
    """GET (or POST when data is given). Raises RuntimeError after `tries` failures."""
    last = None
    for i in range(tries):
        try:
            body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
            req = urllib.request.Request(url, data=body, headers=dict(UA, **(headers or {})))
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # recorded by the caller as "not checked"
            last = f"{type(e).__name__}: {e}"
            time.sleep(pause * (i + 1))
    raise RuntimeError(last)


def cached(cache_dir, key, fetch):
    """Return bytes for `key`, fetching once. The cache is a convenience, not an output."""
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, hashlib.sha1(key.encode()).hexdigest()[:20] + ".bin")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read()
    blob = fetch()
    with open(path, "wb") as f:
        f.write(blob)
    return blob


def gaia_tap(adql, cache_dir=None, fmt="csv", timeout=120):
    """Synchronous anonymous query to the ESA Gaia archive. Returns text."""
    def fetch():
        return http(GAIA_TAP, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": adql},
                    timeout=timeout)
    blob = cached(cache_dir, "gaia:" + adql, fetch) if cache_dir else fetch()
    return blob.decode("utf-8", "replace")


def csv_rows(text):
    import csv
    import io
    return list(csv.DictReader(io.StringIO(text)))


def fnum(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def vizier_tsv(params, cache_dir=None, timeout=60):
    """Query VizieR's ASU interface on the first mirror that answers.

    Returns (mirror, rows) where rows is a list of dicts per table:
    [{"table": name, "rows": [dict, ...]}]. Raises RuntimeError if no mirror answers.
    """
    q = urllib.parse.urlencode(params, safe="/,:+")
    key = "vizier:" + q
    path = os.path.join(cache_dir, hashlib.sha1(key.encode()).hexdigest()[:20] + ".bin") if cache_dir else None
    if path and os.path.exists(path):
        text = open(path, "rb").read().decode("utf-8", "replace")
        if vizier_answer_ok(text):
            return "cache", parse_vizier_tsv(text)
    err = None
    for base in VIZIER_MIRRORS:
        url = f"{base}/viz-bin/asu-tsv?{q}"
        try:
            text = http(url, timeout=timeout, tries=1).decode("utf-8", "replace")
            if not vizier_answer_ok(text):
                raise RuntimeError("VizieR error answer: " + " ".join(
                    ln for ln in text.splitlines() if "Error=" in ln)[:160])
            if path:
                os.makedirs(cache_dir, exist_ok=True)
                with open(path, "wb") as f:
                    f.write(text.encode("utf-8"))
            return base, parse_vizier_tsv(text)
        except Exception as e:
            err = f"{base}: {e}"
    raise RuntimeError(err)


def vizier_answer_ok(text):
    """A mirror can answer HTTP 200 with 'database not reachable'. That is a failure, not an empty result."""
    if "QUERY_STATUS=ERROR" in text or "#INFO\tError=" in text:
        return False
    return any(ln.startswith("#Name:") and ln.split(":", 1)[1].strip() for ln in text.splitlines())


def parse_vizier_tsv(text):
    tables, cur, header, state = [], None, None, 0
    for line in text.splitlines():
        if line.startswith("#Table") or line.startswith("#Name:"):
            name = line.split(":", 1)[1].strip() if ":" in line else line
            if line.startswith("#Name:"):
                cur = {"table": name, "rows": []}
                tables.append(cur)
                header, state = None, 0
            continue
        if line.startswith("#") or cur is None:
            continue
        if line == "":   # a units row made only of tabs is not a blank line
            header, state = None, 0
            continue
        cells = line.split("\t")
        if state == 0:
            header, state = cells, 1
        elif state == 1:
            state = 2  # units row
        elif state == 2:
            state = 3  # dashes row
        else:
            cur["rows"].append({h: c.strip() for h, c in zip(header, cells)})
    return [t for t in tables if t["rows"]]


def simbad_adql(adql, timeout=60):
    err = None
    for base in SIMBAD_MIRRORS:
        try:
            blob = http(base, {"request": "doQuery", "lang": "adql", "format": "json", "query": adql},
                        timeout=timeout, tries=2)
            d = json.loads(blob)
            cols = [c["name"] for c in d.get("metadata", [])]
            return base, [dict(zip(cols, r)) for r in d.get("data", [])]
        except Exception as e:
            err = f"{base}: {e}"
    raise RuntimeError(err)


def propagate(ra, dec, pmra, pmdec, epoch_from, epoch_to):
    """Linear tangent-plane propagation, good to well under 0.1 arcsec here. PMs in mas/yr."""
    dt = epoch_to - epoch_from
    dec2 = dec + pmdec * dt / 3.6e6
    ra2 = ra + pmra * dt / 3.6e6 / math.cos(math.radians(dec))
    return ra2, dec2


def sep_arcsec(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    a = math.sin((d2 - d1) / 2) ** 2 + math.cos(d1) * math.cos(d2) * math.sin((r2 - r1) / 2) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(a)))) * 3600.0


def write_json(path, obj):
    text = json.dumps(obj, indent=1, default=str) + "\n"
    for attempt in range(6):       # a file scanner can hold a just-written file for a moment
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            return
        except OSError:
            if attempt == 5:
                raise
            time.sleep(1.0)


DATALAB = "https://datalab.noirlab.edu/query/query"


def datalab_sql(sql, cache_dir=None, timeout=150):
    """NOIRLab Astro Data Lab query service with its public anonymous token. Returns CSV rows."""
    def fetch():
        blob = http(DATALAB + "?" + urllib.parse.urlencode({"sql": sql, "ofmt": "csv", "async": "false"}),
                    timeout=timeout, tries=3, pause=8.0, headers={"X-DL-AuthToken": "anonymous.0.0.anon_access"})
        head = blob[:300].decode("utf-8", "replace")
        if head.startswith("Error") or "<html" in head.lower() or "FATAL" in head:
            raise RuntimeError("Data Lab error: " + head[:120])
        return blob
    blob = cached(cache_dir, "datalab:" + sql, fetch) if cache_dir else fetch()
    return csv_rows(blob.decode("utf-8", "replace"))


def jyear(mjd):
    return 2000.0 + (mjd - 51544.5) / 365.25
