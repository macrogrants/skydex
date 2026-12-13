"""Rule FA5 (a), RULES_followup 2026-12-12T21:15Z: XMM-Newton at F42_00075 by a second and third route.
HEASARC TAP (xmmmaster within 15 arcmin, xmmssc within 30 arcsec) and VizieR IX/69/xmm4d13s (30 arcsec).
Every query form is run first on a positive control (3C 273). Sequential, one request at a time, read-only.
usage: 32_xmm_check.py -> work/qsopair/sel/open_cases/f42_xmm/"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, json, time, datetime
import numpy as np, requests
from astropy.io.votable import parse_single_table
ROOT = "the project root"; OUT = ROOT + "/work/qsopair/sel/open_cases/f42_xmm"; os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "archive-coverage-check/1.0"}
POS = [("CONTROL_3C273", 187.27792, 2.05239), ("F42_00075_primary", 322.2138719, -25.0284847),
       ("F42_00075_companion", 322.2135273, -25.0286259)]
HEA = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
log = open(OUT + "/queries.log", "a")


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sep(ra1, de1, ra2, de2):
    r = np.radians; c = np.sin(r(de1)) * np.sin(r(de2)) + np.cos(r(de1)) * np.cos(r(de2)) * np.cos(r(ra1 - ra2))
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600)


def heasarc(table, ra, dec, rad):
    q = "SELECT * FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.7f,%.7f,%.5f))" % (table, ra, dec, rad)
    t0 = time.time(); r = requests.post(HEA, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": q}, headers=UA, timeout=180)
    log.write("%s | POST | %s | %s | %d | %d | %.1f\n" % (now(), HEA, q, r.status_code, len(r.content), time.time() - t0)); log.flush()
    r.raise_for_status()
    t = parse_single_table(io.BytesIO(r.content)).to_table()
    return [{k: (v.item() if hasattr(v, "item") else str(v)) for k, v in zip(t.colnames, row)} for row in t]


def vizier(ra, dec, rad_arcsec):
    url = "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"
    p = {"-source": "IX/69/xmm4d13s", "-c": "%.7f %+.7f" % (ra, dec), "-c.rs": str(rad_arcsec), "-out.max": "200", "-out.add": "_r", "-out": "**"}
    t0 = time.time(); r = requests.get(url, params=p, headers=UA, timeout=180)
    log.write("%s | GET | %s | %s | %d | %d | %.1f\n" % (now(), url, json.dumps(p), r.status_code, len(r.content), time.time() - t0)); log.flush()
    r.raise_for_status(); txt = r.text
    if "#INFO\tError" in txt or "#INFO Error" in txt or "Error=" in txt.split("\n#Table")[0]:
        raise RuntimeError("VizieR error inside answer")
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    if len(lines) < 3:
        return []
    hdr = lines[0].split("\t"); return [dict(zip(hdr, l.split("\t"))) for l in lines[3:]]


ROUTES = [("heasarc_xmmmaster", lambda ra, de: heasarc("xmmmaster", ra, de, 0.25)),
          ("heasarc_xmmssc", lambda ra, de: heasarc("xmmssc", ra, de, 30 / 3600.)),
          ("vizier_IX69", lambda ra, de: vizier(ra, de, 30))]
res = []; control = {}
for route, fn in ROUTES:
    for pid, ra, de in POS:
        if pid != "CONTROL_3C273" and not control.get(route):
            res.append(dict(route=route, pos=pid, status="not checked (control failed)", n=0, utc=now())); continue
        try:
            rows = fn(ra, de); st = "found" if rows else "none"
        except Exception as e:  # noqa
            rows = []; st = "failed: %s" % str(e)[:150]
        if pid == "CONTROL_3C273":
            control[route] = st == "found"
        det = []
        for d in rows:
            dra = d.get("ra", d.get("RA_ICRS", d.get("RAJ2000"))); dde = d.get("dec", d.get("DE_ICRS", d.get("DEJ2000")))
            try:
                s = sep(ra, de, float(dra), float(dde))
            except Exception:  # noqa
                s = None
            keep = {k: d[k] for k in d if k.lower() in ("obsid", "name", "iauname", "4xmm", "time", "duration", "error_radius", "poserr", "e_pos", "ep_8_flux", "flux8", "_r", "status", "pi_lname")}
            det.append(dict(sep_arcsec=None if s is None else round(s, 2), **{k: str(v) for k, v in keep.items()}))
        res.append(dict(route=route, pos=pid, status=st, n=len(rows), utc=now(), rows=det[:50]))
        print(route, pid, st, len(rows), flush=True)
        time.sleep(1)
json.dump(res, open(OUT + "/xmm_check.json", "w"), indent=1)
with open(OUT + "/summary.csv", "w") as f:
    f.write("route,pos,status,n,utc,nearest_sep_arcsec\n")
    for r in res:
        seps = [x["sep_arcsec"] for x in r.get("rows", []) if x.get("sep_arcsec") is not None]
        f.write("%s,%s,%s,%d,%s,%s\n" % (r["route"], r["pos"], r["status"].replace(",", ";"), r["n"], r["utc"], min(seps) if seps else ""))
print(open(OUT + "/summary.csv").read())
