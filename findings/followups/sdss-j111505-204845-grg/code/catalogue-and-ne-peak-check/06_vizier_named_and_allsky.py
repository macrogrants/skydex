"""(a) Named validation: cone-query two well-known giants (3C 236; Alcyoneus) through the same path, per GRG catalogue.
(b) All-VizieR cone (every catalogue on the mirror) at the host, radius 4', listing each table with rows."""
import sys, csv, time
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
server = sys.argv[1]
CATS = [l.split("\t")[0].strip() for l in open(sys.argv[2]) if l.strip() and not l.startswith("#")]
known = {"3C 236": SkyCoord(151.5071*u.deg, 34.9029*u.deg), "Alcyoneus (ILT J081421.68+522410.0)": SkyCoord(123.59033*u.deg, 52.40278*u.deg)}
v = Vizier(vizier_server=server, timeout=300, row_limit=-1, columns=["**", "_r"])
with open("tables/grg_named_validation.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["catalogue", "known_object", "status", "tables_with_rows", "first_row"])
    for cat in CATS:
        for nm, c in known.items():
            try:
                r = v.query_region(c, radius=5*u.arcmin, catalog=cat)
                tabs = ";".join(f"{k}:{len(r[k])}" for k in r.keys())
                first = " | ".join(str(x) for x in list(r[0][0])[:8])[:200] if len(r) else ""
                w.writerow([cat, nm, "OK", tabs, first]); print(cat, nm, tabs)
            except Exception as e:
                w.writerow([cat, nm, "FAIL", "", repr(e)[:150]]); print("FAIL", cat, nm, repr(e)[:100])
            time.sleep(0.5)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
try:
    va = Vizier(vizier_server=server, timeout=900, row_limit=5, columns=["*", "_r"])
    r = va.query_region(host, radius=4*u.arcmin)
    with open("tables/vizier_all_catalogues_4arcmin.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["table", "description", "rows_returned_capped_at_5", "min_r_arcmin"])
        for k in r.keys():
            t = r[k]; w.writerow([k, (t.meta.get("description") or "")[:150], len(t), float(min(t["_r"])) if "_r" in t.colnames else ""])
    print("ALL-VIZIER tables with rows:", len(r.keys()))
except Exception as e:
    print("FAIL all-vizier cone", repr(e)[:300])
