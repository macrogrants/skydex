"""Known-object check for the four stars: SIMBAD objects within 5 arcsec, every VizieR table with a row within
3 arcsec, and arXiv entries naming the AllWISE designation or the Gaia DR3 source_id.

usage: python3 known_check.py [RUN]    needs RUN/excess.json; writes RUN/known_check.json
"""
import csv
import datetime as dt
import io
import json
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

import inputs

OUT = inputs.run_dir()
excess = json.loads((OUT / "excess.json").read_text())


def simbad(ra, dec):
    q = ("SELECT b.main_id, b.otype, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', %f, %f)) * 3600 "
         "AS sep FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', %f, %f, %f)) = 1"
         % (ra, dec, ra, dec, 5 / 3600))
    errors = []
    for url in ("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.u-strasbg.fr/simbad/sim-tap/sync"):
        try:
            r = inputs.get(url, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, tries=2)
            return list(csv.DictReader(io.StringIO(r.text)))
        except RuntimeError as exc:
            errors.append(str(exc))
    return {"failed": errors}


def vizier(ra, dec):
    errors = []
    for attempt in range(2):
        for server in inputs.VIZIER:
            try:
                v = Vizier(columns=["_r"], row_limit=1, timeout=300, vizier_server=server)
                res = v.query_region(SkyCoord(ra * u.deg, dec * u.deg), radius=3 * u.arcsec)
                return {"server": server, "tables": {k: str(res[k].meta.get("description", "")) for k in res.keys()}}
            except Exception as exc:
                errors.append(f"{server}: {exc}"[:160])
        time.sleep(60)
    return {"failed": errors}


def arxiv(terms):
    hits = []
    for t in terms:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": f'all:"{t}"',
                                                                             "max_results": 20})
        hits.append({"term": t, "entries": inputs.get(url).text.count("<entry>")})
        time.sleep(5)
    return hits


out = {"date_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "stars": {}}
for sid in inputs.STARS:
    g = excess[sid]["gaia_dr3"]
    out["stars"][sid] = {"label": excess[sid]["label"], "allwise": excess[sid]["allwise"]["designation"],
                         "simbad_5as": simbad(g["ra"], g["dec"]), "vizier_tables_3as": vizier(g["ra"], g["dec"]),
                         "arxiv": arxiv([excess[sid]["allwise"]["designation"], sid])}
    print(sid, json.dumps(out["stars"][sid])[:400], flush=True)
(OUT / "known_check.json").write_text(json.dumps(out, indent=1))
