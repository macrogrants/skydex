"""Published radio-survey catalogue rows within 3' of the host (VizieR mirror), written verbatim to tables/radio_survey_rows/.
Looks for any catalogued compact component at the two NE-peak galaxies. Each catalogue is validated by a cone on 3C 236
(or, for southern/limited catalogues, flagged)."""
import sys, os, csv, json, numpy as np
from astroquery.vizier import Vizier
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
server = sys.argv[1]
os.makedirs("tables/radio_survey_rows", exist_ok=True)
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
A = SkyCoord(168.7938003732498*u.deg, 20.83534368834301*u.deg); B = SkyCoord(168.7921111137939*u.deg, 20.83472503623826*u.deg)
ctl = SkyCoord(151.5071*u.deg, 34.9029*u.deg)
CATS = {"VIII/92/first14": "FIRST 14Dec17", "VIII/65/nvss": "NVSS", "J/ApJS/255/30/comp": "VLASS QL epoch 1 components (Gordon+ 2021)", "J/ApJS/255/30/host": "VLASS QL epoch 1 hosts",
        "J/A+A/598/A78/table3": "TGSS ADR1", "VIII/42/txs": "Texas 365 MHz", "VIII/97/gb6": "GB6", "J/other/PASA/38.58/galcut": "RACS-low", "J/other/PASA/38.58/gausscut": "RACS-low gaussians",
        "J/MNRAS/282/779/7c": "7C (Waldram+ 1996)", "VIII/79/vlssr": "VLSSr", "J/A+A/707/A198": "LoTSS DR3 (VizieR copy)", "J/ApJS/267/37/table5": "VLASS epoch 2 single components (Gordon+ 2023)"}
v = Vizier(vizier_server=server, timeout=300, row_limit=-1, columns=["**", "_RAJ2000", "_DEJ2000", "_r"])
out = []
for cat, label in CATS.items():
    r = dict(catalogue=cat, label=label)
    try:
        c = v.query_region(ctl, radius=3*u.arcmin, catalog=cat); r["control_3C236_rows"] = sum(len(x) for x in c)
        t = v.query_region(host, radius=3*u.arcmin, catalog=cat); r["status"] = "OK"; r["rows_3arcmin"] = sum(len(x) for x in t)
        mins = []
        for k in t.keys():
            tb = t[k]; cc = SkyCoord(np.array(tb["_RAJ2000"], float), np.array(tb["_DEJ2000"], float), unit="deg")
            tb["sep_host_arcsec"] = np.round(cc.separation(host).arcsec, 1); tb["sep_galA_arcsec"] = np.round(cc.separation(A).arcsec, 1); tb["sep_galB_arcsec"] = np.round(cc.separation(B).arcsec, 1)
            tb.write(f"tables/radio_survey_rows/{k.replace('/', '_')}.csv", overwrite=True); mins.append((float(tb["sep_galA_arcsec"].min()), float(tb["sep_galB_arcsec"].min())))
            print("==", k); tb.pprint(max_lines=40, max_width=250)
        r["min_sep_galA_arcsec"] = min(m[0] for m in mins) if mins else ""; r["min_sep_galB_arcsec"] = min(m[1] for m in mins) if mins else ""
    except Exception as e:
        r["status"] = "FAIL"; r["note"] = repr(e)[:200]
    out.append(r); print(r)
keys = ["catalogue", "label", "status", "control_3C236_rows", "rows_3arcmin", "min_sep_galA_arcsec", "min_sep_galB_arcsec", "note"]
with open("tables/radio_survey_catalogue_summary.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); [w.writerow({k: x.get(k, "") for k in keys}) for x in out]
