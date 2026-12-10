"""Cone-match the host and both LoTSS lobe peaks against giant-radio-galaxy (and related double-source) catalogues in VizieR.
CDS Strasbourg returned a 'page unavailable' fallback on 2026-12-10 UTC, so a mirror is used (argv[1]).
For every table:
  * cone query (radius CONE arcmin) at the host through the server  -> rows_cone
  * VALIDATION of that same query path: take a member row of the same table (unconstrained query, first row with a position),
    cone-query at its position, require >= 1 row back -> path_ok
  * if the table is small, download it whole and compute the nearest row to host / NE peak / SW peak locally (independent of the
    server cone), and scan every string column for the designation fragments.
Failures are logged as FAIL and never counted as non-matches.
Usage: 05_grg_catalogues.py <vizier-mirror-host> <catalogue-list.txt> <out.csv> [cone-only]"""
import sys, json, re, time, numpy as np
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
from astropy.table import Table
import astropy.units as u
from common import *
server = sys.argv[1]
CONE = 5.0
CONE_ONLY = len(sys.argv) > 4 and sys.argv[4] == "cone-only"
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]
NE = SkyCoord(pk["NE"]["ra"]*u.deg, pk["NE"]["dec"]*u.deg); SW = SkyCoord(pk["SW"]["ra"]*u.deg, pk["SW"]["dec"]*u.deg)
CATS = [l.split("\t")[0].strip() for l in open(sys.argv[2]) if l.strip() and not l.startswith("#")]
FRAG = re.compile(r"1115[0-9.]*\+20[45]|J?111505|168\.77")
def viz(**kw):
    return Vizier(vizier_server=server, timeout=300, columns=["**", "_RAJ2000", "_DEJ2000", "_r"], **kw)
def retry(f, n=3):
    err = None
    for i in range(n):
        try: return f()
        except Exception as e:
            err = e; time.sleep(5*(i+1))
    raise err
rows = []
for cat in CATS:
    try:
        meta = retry(lambda: viz(row_limit=1).get_catalogs(cat))
    except Exception as e:
        rows.append(dict(catalogue=cat, table="", status="FAIL", note=f"metadata: {e!r}"[:200])); print("FAIL", cat, repr(e)[:150]); continue
    try:
        probe = retry(lambda: viz(row_limit=50).query_constraints(catalog=cat))
    except Exception as e:
        rows.append(dict(catalogue=cat, table="", status="FAIL", note=f"probe: {e!r}"[:200])); print("FAIL", cat, repr(e)[:150]); continue
    try:
        cone = retry(lambda: viz(row_limit=-1).query_region(host, radius=CONE*u.arcmin, catalog=cat))
        cone_ok = True
    except Exception as e:
        cone, cone_ok = None, False; print("FAIL cone", cat, repr(e)[:150])
    names = list(probe.keys())
    for tn in names:
        pt = probe[tn]
        r = dict(catalogue=cat, table=tn, status="OK" if cone_ok else "FAIL", note="")
        haspos = "_RAJ2000" in pt.colnames and np.isfinite(np.array(pt["_RAJ2000"], float)).any()
        r["has_position"] = bool(haspos)
        r["rows_cone_5arcmin"] = (len(cone[tn]) if (cone_ok and tn in cone.keys()) else (0 if cone_ok else None))
        if cone_ok and tn in cone.keys():
            cone[tn].write(f"tables/vizier_hits/{tn.replace('/', '_')}.csv", overwrite=True)
        # validation with a member of the same table
        r["path_ok"] = None; r["validation_object"] = ""
        if haspos:
            j = int(np.where(np.isfinite(np.array(pt["_RAJ2000"], float)))[0][0])
            c = SkyCoord(float(pt["_RAJ2000"][j])*u.deg, float(pt["_DEJ2000"][j])*u.deg)
            try:
                v = retry(lambda: viz(row_limit=-1).query_region(c, radius=CONE*u.arcmin, catalog=tn))
                r["path_ok"] = bool(len(v) and len(v[0]) >= 1)
                r["validation_object"] = f"row {j+1} at {c.ra.deg:.5f} {c.dec.deg:+.5f}: {len(v[0]) if len(v) else 0} row(s)"
            except Exception as e:
                r["status"] = "FAIL"; r["note"] += f"validation: {e!r}"[:150]
        # whole-table local match
        r["n_rows_table"] = None; r["nearest_host_arcmin"] = None; r["nearest_NE_arcmin"] = None; r["nearest_SW_arcmin"] = None; r["name_fragment_hits"] = None
        try:
            if CONE_ONLY: raise RuntimeError("cone-only mode: whole-table download skipped (large survey catalogue)")
            full = retry(lambda: viz(row_limit=300000).query_constraints(catalog=tn))
            if len(full):
                ft = full[0]; r["n_rows_table"] = len(ft)
                if len(ft) >= 300000: r["note"] += "table truncated at 300000 rows; local match incomplete, cone only. "
                if haspos:
                    ra = np.array(ft["_RAJ2000"], float); de = np.array(ft["_DEJ2000"], float); ok = np.isfinite(ra) & np.isfinite(de)
                    r["n_rows_with_position"] = int(ok.sum())
                    cc = SkyCoord(ra[ok]*u.deg, de[ok]*u.deg)
                    for nm, c0 in [("host", host), ("NE", NE), ("SW", SW)]:
                        s = cc.separation(c0).arcmin; k = int(np.argmin(s)); r[f"nearest_{nm}_arcmin"] = round(float(s[k]), 3)
                        if nm == "host": r["nearest_host_row"] = " | ".join(str(ft[np.where(ok)[0][k]][c]) for c in ft.colnames[:6])[:160]
                hits = 0
                for cn in ft.colnames:
                    if ft[cn].dtype.kind in "US":
                        hits += sum(1 for x in ft[cn] if FRAG.search(str(x)) and str(x).startswith(("J1115", "ILTJ1115", "GRG J1115", "1115", "J111505", "SDSS J1115", "RACS J1115", "NVSS J1115")))
                r["name_fragment_hits"] = hits
        except Exception as e:
            r["note"] += f"full-table download failed: {e!r}"[:150]
        rows.append(r); print(r); sys.stdout.flush()
t = Table(rows=[{k: ("" if v is None else v) for k, v in r.items()} for r in rows],
          names=["catalogue", "table", "status", "has_position", "path_ok", "validation_object", "rows_cone_5arcmin", "n_rows_table", "n_rows_with_position",
                 "nearest_host_arcmin", "nearest_NE_arcmin", "nearest_SW_arcmin", "nearest_host_row", "name_fragment_hits", "note"]) if False else None
import csv
keys = ["catalogue", "table", "status", "has_position", "path_ok", "validation_object", "rows_cone_5arcmin", "n_rows_table", "n_rows_with_position",
        "nearest_host_arcmin", "nearest_NE_arcmin", "nearest_SW_arcmin", "nearest_host_row", "name_fragment_hits", "note"]
with open(sys.argv[3], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
    for r in rows: w.writerow({k: r.get(k, "") for k in keys})
