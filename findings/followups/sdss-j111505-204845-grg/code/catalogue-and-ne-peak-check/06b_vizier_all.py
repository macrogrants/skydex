"""All-VizieR cone at the host (radius 4'): every table on the mirror with at least one row. Usage: 06b_vizier_all.py <server>"""
import sys, csv
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
va = Vizier(vizier_server=sys.argv[1], timeout=1200, row_limit=3, columns=["_r"])
r = va.query_region(host, radius=4*u.arcmin)
with open("tables/vizier_all_catalogues_4arcmin.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["table", "description", "rows_returned_capped_at_3", "min_r_arcmin"])
    for k in r.keys():
        t = r[k]; w.writerow([k, (t.meta.get("description") or "")[:160], len(t), float(min(t["_r"])) if "_r" in t.colnames else ""])
print("tables with rows:", len(r.keys()), "server", sys.argv[1])
